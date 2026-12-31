#!/usr/bin/env python3
"""EXEGP (A89J): ROM-only battle-effect sprite decoder.

Two tile formats exist in this ROM:

  record   a 20-byte descriptor record (same shape as the navi records).
           tile_offset, tile_bytes, chunk word, palette_offset, palette_bytes.
  blocks   a list of raw ROM blocks.  Each block is copied to one VRAM tile run.

This tool decodes both formats from the ROM only.  The OAM entry list for a
frame is data (see docs/exegp/samples/battle-assets/effect_frames.json); the
tile bytes and the palette always come from the ROM.

  python3 scripts/exegp_battle_assets_effects.py --rom ROM --check
  python3 scripts/exegp_battle_assets_effects.py --rom ROM --list-records
"""
import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exegp_battle_assets_decode as D  # noqa: E402

BASE = 0x08000000
FRAMES = HERE.parent / "docs" / "exegp" / "samples" / "battle-assets" / "effect_frames.json"


def u32(rom, at):
    return struct.unpack_from("<I", rom, at - BASE)[0]


def u16(rom, at):
    return struct.unpack_from("<H", rom, at - BASE)[0]


def record_fields(rom, rec):
    if not 0 <= rec - BASE <= len(rom) - 20:
        raise ValueError("descriptor outside ROM")
    f = struct.unpack_from("<5I", rom, rec - BASE)
    chunk = f[2] & 0xFFFF
    flags = f[2] >> 16
    step = ((flags >> 3) & 0x1F) << 8
    return {"tile_off": f[0], "tile_bytes": f[1] & 0x3FFFFF, "chunk": chunk, "flags": flags,
            "step": step, "pal_off": f[3], "pal_bytes": f[4]}


def record_tiles(rom, rec, tile_base):
    """Build {tile_index: 32 bytes} from a 20-byte descriptor record."""
    r = record_fields(rom, rec)
    start = rec - BASE + r["tile_off"]
    if (not r["flags"] & 1 or not r["step"] or not r["chunk"] or r["chunk"] % 32
            or not r["tile_bytes"] or r["tile_bytes"] % r["chunk"]
            or start + r["tile_bytes"] > len(rom)):
        raise ValueError("invalid effect descriptor or tile span")
    end = tile_base + (r["tile_bytes"] // r["chunk"] - 1) * (r["step"] // 32) + r["chunk"] // 32
    if tile_base < 0 or end > 1024:
        raise ValueError("effect outside OBJ memory")
    out = {}
    for k in range(0, r["tile_bytes"], r["chunk"]):
        dest = tile_base + (k // r["chunk"]) * (r["step"] // 32)
        block = rom[rec + r["tile_off"] - BASE + k:rec + r["tile_off"] - BASE + k + r["chunk"]]
        for j in range(0, r["chunk"], 32):
            out[dest + j // 32] = block[j:j + 32]
    return out


def block_tiles(rom, uploads, tile_base):
    """Build {tile_index: 32 bytes} from raw upload blocks.

    uploads is a list of [source_address, dest_address, byte_count].
    """
    out = {}
    for src, dest, size in uploads:
        if (src < BASE or size <= 0 or size % 32 or src - BASE + size > len(rom)
                or dest % 32 or dest < 0x06010000 or dest + size > 0x06018000):
            raise ValueError("invalid effect upload")
        first = (dest - 0x06000000 - 0x10000) // 32
        for j in range(0, size, 32):
            out[first + j // 32] = rom[src - BASE + j:src - BASE + j + 32]
    return out


def palette_bytes(rom, at, size):
    if size <= 0 or not 0 <= at - BASE <= len(rom) - size:
        raise ValueError("invalid palette span")
    return rom[at - BASE:at - BASE + size]


def render(rom, frame):
    """Return {(x, y): (r, g, b)} for one effect frame."""
    if frame["format"] == "record":
        tiles = record_tiles(rom, int(frame["record"], 16), frame["tile_base"])
    elif frame["format"] == "blocks":
        tiles = block_tiles(rom, [[int(a, 16), int(b, 16), int(c)]
                                  for a, b, c in frame["uploads"]], frame["tile_base"])
    else:
        raise ValueError(frame["format"])
    skip = frame.get("palette_skip", 0)
    if skip < 0 or skip % 2 or frame["palette_size"] < 32:
        raise ValueError("invalid palette offset or size")
    pal = palette_bytes(rom, int(frame["palette"], 16) + skip, 32)
    out = {}
    # the lowest OAM index wins an overlap at equal priority
    for a0, a1, a2 in reversed(frame["oam"]):
        if (a2 >> 12) != frame["palette_bank"]:
            raise ValueError("unexpected OBJ palette bank")
        shape = (a0 >> 14) & 3
        size = (a1 >> 14) & 3
        w, h = D.SIZES[(shape, size)]
        tile = a2 & 0x3FF
        hf = (a1 >> 12) & 1
        vf = (a1 >> 13) & 1
        x = a1 & 0x1FF
        y = a0 & 0xFF
        if x >= 256:
            x -= 512
        if y >= 160:
            y -= 256
        for yy in range(h):
            for xx in range(w):
                sx, sy = xx // 8, yy // 8
                px, py = xx % 8, yy % 8
                if hf:
                    sx = w // 8 - 1 - sx
                    px = 7 - px
                if vf:
                    sy = h // 8 - 1 - sy
                    py = 7 - py
                tb = tiles.get(tile + sx + sy * 32)
                if tb is None:
                    raise ValueError("missing tile for effect OAM entry")
                if not (0 <= x + xx < 240 and 0 <= y + yy < 160):
                    continue
                ci = (tb[py * 4 + px // 2] >> (4 * (px & 1))) & 15
                if ci == 0:
                    continue
                c = struct.unpack_from("<H", pal, ci * 2)[0]
                out[(x + xx, y + yy)] = ((c & 31) << 3 | (c & 31) >> 2,
                                         ((c >> 5) & 31) << 3 | ((c >> 5) & 31) >> 2,
                                         ((c >> 10) & 31) << 3 | ((c >> 10) & 31) >> 2)
    return out


def load_frames():
    return json.loads(FRAMES.read_text(encoding="utf-8"))


def list_records(rom, min_bytes=0x40, max_bytes=0x1000):
    """Enumerate 20-byte records with the effect shape and group them."""
    hits = []
    for i in range(0, len(rom) - 20, 4):
        f = struct.unpack_from("<5I", rom, i)
        if min_bytes <= f[1] <= max_bytes and (f[2] & 0xFF0000) == 0x210000 \
                and 0 < f[4] <= 0x40 and f[0] < 0x100000 and f[3] < 0x100000:
            hits.append(BASE + i)
    groups = []
    for a in hits:
        if groups and a - groups[-1][-1] == 20:
            groups[-1].append(a)
        else:
            groups.append([a])
    return groups


def check(rom):
    data = load_frames()
    said = []
    for fr in data["frames"]:
        px = render(rom, fr)
        want = fr["expected_opaque"]
        if len(px) != want:
            raise AssertionError("%s paints %d pixels, expected %d" % (fr["name"], len(px), want))
        said.append("%s paints %d pixels from ROM tiles" % (fr["name"], len(px)))
    groups = list_records(rom)
    if len(groups) < 100:
        raise AssertionError("effect record clusters not found")
    said.append("%d effect record clusters found in the ROM" % len(groups))
    return said


def main():
    ap = argparse.ArgumentParser(description="EXEGP battle-effect ROM decoder")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list-records", action="store_true")
    ap.add_argument("--frame")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.list_records:
        groups = list_records(rom)
        for g in groups:
            r = record_fields(rom, g[0])
            print("%08X..%08X %2d records chunk=%04X flags=%04X"
                  % (g[0], g[-1], len(g), r["chunk"], r["flags"]))
        print("%d clusters" % len(groups))
        return 0
    if a.frame:
        for fr in load_frames()["frames"]:
            if fr["name"] == a.frame:
                px = render(rom, fr)
                print("%s: %d opaque pixels" % (fr["name"], len(px)))
                xs = [p[0] for p in px]
                ys = [p[1] for p in px]
                print("bbox %d..%d x %d..%d" % (min(xs), max(xs), min(ys), max(ys)))
                return 0
        print("no such frame", file=sys.stderr)
        return 2
    checks = check(rom)
    for line in checks:
        print("  OK  " + line)
    print("[OK] exegp_battle_assets_effects: %d assertions held" % len(checks))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
