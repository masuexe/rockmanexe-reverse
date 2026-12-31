#!/usr/bin/env python3
"""EXEGP (A89J): ROM-only decoder for the R4-S01 navi sprite layer.

The decoder uses the ROM, a navi id (200 Rockman, 239 Normal Navi), a frame
index (the 20-byte descriptor record), and the recovered OAM part list.  It
does not read an emulator state, a VRAM dump, or a screenshot.

  python3 scripts/exegp_battle_assets_decode.py --rom ROM --navi 200 --out rockman_0.png
  python3 scripts/exegp_battle_assets_decode.py --rom ROM --navi 239 --out normal_0.png
  python3 scripts/exegp_battle_assets_decode.py --rom ROM --check
"""
import argparse
import json
import struct
import zlib
from pathlib import Path

BASE = 0x08000000

# Navi ids, descriptor table bases, record counts, and destination tile bases.
NAVI = {
    200: {"name": "ロックマン", "table": 0x084576E4, "count": 32, "tile_base": 0x00,
          "palette_bank": 0},
    239: {"name": "ノーマルナビ", "table": 0x08563E34, "count": 23, "tile_base": 0x10,
          "palette_bank": 1},
}
RECORD_SIZE = 20

# OAM records (attr0, attr1, attr2) for the settled R4-S01 idle state.  These
# are the 10 visible entries, in OAM index order.  The same list is in
# docs/exegp/samples/battle-assets/r4s01_frames.json.
OAM = {
    200: [
        (0x102C, 0x0035, 0x04C3),
        (0x104C, 0x0025, 0x04C2),
        (0x1024, 0x403D, 0x04C0),
        (0x1034, 0x802D, 0x0400),
        (0x5048, 0x802A, 0x0480),
    ],
    239: [
        (0x5045, 0x90A7, 0x1454),
        (0x104C, 0x10C4, 0x1494),
        (0x5044, 0x90A4, 0x1414),
        (0x1024, 0x90A4, 0x1410),
        (0x5046, 0x90A5, 0x1490),
    ],
}

SIZES = {
    (0, 0): (8, 8), (0, 1): (16, 16), (0, 2): (32, 32), (0, 3): (64, 64),
    (1, 0): (16, 8), (1, 1): (32, 8), (1, 2): (32, 16), (1, 3): (64, 32),
    (2, 0): (8, 16), (2, 1): (8, 32), (2, 2): (16, 32), (2, 3): (32, 64),
}


def u16(rom, at):
    return struct.unpack_from("<H", rom, at - BASE)[0]


def u32(rom, at):
    return struct.unpack_from("<I", rom, at - BASE)[0]


def record(rom, navi_id, frame_index):
    """Return the five fields of one navi-frame descriptor."""
    info = NAVI[navi_id]
    if not (0 <= frame_index < info["count"]):
        raise IndexError("frame index %d outside 0..%d" % (frame_index, info["count"] - 1))
    rec = info["table"] + RECORD_SIZE * frame_index
    vals = struct.unpack_from("<5I", rom, rec - BASE)
    f0, f1, f2, f3, f4 = vals
    assert f1 & 0x3FFFFF and f0 < 0x400000 and f3 < 0x400000
    return {"record": rec, "tile_off": f0, "tile_bytes": f1,
            "chunk_bytes": f2 & 0xFFFF, "copy_flags": (f2 >> 16) & 0xFFFF,
            "palette_off": f3, "palette_bytes": f4}


def tile_bank(rom, navi_id, frame_index):
    """Rebuild the 32-byte tile bank exactly as the 0x080022F4 uploader does.

    Each chunk reads chunk_bytes from the linear source and writes it to a
    destination OBJ tile index.  The step is ((copy_flags >> 3) & 31) << 8
    bytes, or 32 tiles for both records used here.
    """
    r = record(rom, navi_id, frame_index)
    f0, f1 = r["tile_off"], r["tile_bytes"]
    chunk, flags = r["chunk_bytes"], r["copy_flags"]
    total = f1 & 0x3FFFFF
    if chunk == 0 or not (flags & 1) or chunk % 32:
        raise ValueError("unsupported descriptor copy flags: %r" % r)
    step = ((flags >> 3) & 0x1F) << 8
    if step == 0 or step % 32:
        raise ValueError("bad destination step: %r" % step)
    src = r["record"] + f0
    if src < BASE or src + total > BASE + len(rom):
        raise ValueError("tile source outside the ROM")
    tiles = {}
    for k in range(0, total, chunk):
        dest = NAVI[navi_id]["tile_base"] + (k // chunk) * (step // 32)
        block = rom[src - BASE + k: src - BASE + min(k + chunk, total)]
        for j in range(0, len(block) - 31, 32):
            tiles[dest + j // 32] = block[j:j + 32]
    return tiles


def draw(navi_id, frame_index, rom):
    """Return an RGBA 240x160 layer.  Alpha is 0 or 255.

    The OBJ 2-D tile addressing used by the hardware is tile + sx + sy*32.
    Smaller OAM index wins among equal priority entries: iterate in reverse
    and let a lower index overwrite a higher index.  Index 0 is transparent.
    """
    tiles = tile_bank(rom, navi_id, frame_index)
    out = bytearray(240 * 160 * 4)
    # reverse index so a lower OAM index wins (we write high index first)
    for a0, a1, a2 in reversed(OAM[navi_id]):
        shape = (a0 >> 14) & 3
        size = (a1 >> 14) & 3
        w, h = SIZES[(shape, size)]
        base_tile = a2 & 0x3FF
        pal = (a2 >> 12) & 15
        hf = (a1 >> 12) & 1
        vf = (a1 >> 13) & 1
        x = a1 & 0x1FF
        if x >= 256:
            x -= 512
        y = a0 & 0xFF
        for yy in range(h):
            for xx in range(w):
                sx0, sy0 = xx // 8, yy // 8
                px, py = xx % 8, yy % 8
                if hf:
                    sx0 = w // 8 - 1 - sx0
                    px = 7 - px
                if vf:
                    sy0 = h // 8 - 1 - sy0
                    py = 7 - py
                t = base_tile + sx0 + sy0 * 32
                tb = tiles.get(t)
                if tb is None:
                    continue
                ci = (tb[py * 4 + px // 2] >> (4 * (px & 1))) & 15
                if ci == 0:
                    continue
                # The descriptor palette block starts after its 12-byte prefix.
                # Its first palette is the screen OBJ palette bank named by
                # NAVI[palette_bank]: 0 for Rockman and 1 for Normal Navi.
                pal_index = pal - NAVI[navi_id]["palette_bank"]
                if pal_index < 0:
                    continue
                rr = record(rom, navi_id, frame_index)
                start = rr["record"] + rr["palette_off"] + 12 + pal_index * 32 + ci * 2
                c = u16(rom, start)
                r = (c & 31) << 3 | (c & 31) >> 2
                g = ((c >> 5) & 31) << 3 | ((c >> 5) & 31) >> 2
                b = ((c >> 10) & 31) << 3 | ((c >> 10) & 31) >> 2
                X, Y = x + xx, y + yy
                if 0 <= X < 240 and 0 <= Y < 160:
                    i = (Y * 240 + X) * 4
                    out[i:i + 4] = bytes((r, g, b, 255))
    return out


def write_rgba(path, rgba):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + rgba[y * 960:(y + 1) * 960] for y in range(160))
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 240, 160, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    Path(path).write_bytes(data)


def expected_rgba(rom, navi_id, frame_index=0):
    return draw(navi_id, frame_index, rom)


def check(rom):
    # descriptor values that the pixel test fixes
    a = record(rom, 200, 0)
    assert (a["tile_off"], a["tile_bytes"], a["chunk_bytes"], a["copy_flags"],
            a["palette_off"], a["palette_bytes"]) == (0x280, 0x400, 0x80, 0x21, 0x674, 0x100)
    b = record(rom, 239, 0)
    assert (b["tile_off"], b["tile_bytes"], b["chunk_bytes"], b["copy_flags"],
            b["palette_off"], b["palette_bytes"]) == (0x1CC, 0x600, 0x100, 0x21, 0x7C0, 0x140)
    for nid in (200, 239):
        im = draw(nid, 0, rom)
        assert sum(1 for i in range(3, len(im), 4) if im[i]) > 500
    return ["descriptor 0 values match the two frame tables", "the decoder paints both navi layers"]


def main():
    ap = argparse.ArgumentParser(description="EXEGP navi sprite decoder (ROM only)")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--navi", type=int, choices=sorted(NAVI))
    ap.add_argument("--frame", type=int, default=0)
    ap.add_argument("--out", help="write an RGBA PNG sprite layer")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.check:
        for s in check(rom):
            print("  OK  " + s)
        print("[OK] exegp_battle_assets_decode: %d assertions held" % len(check(rom)))
        return 0
    if a.navi is None:
        ap.error("--navi is required")
    im = draw(a.navi, a.frame, rom)
    if a.out:
        write_rgba(a.out, im)
        print("[OK] wrote %s: %d opaque pixels" % (a.out, sum(1 for i in range(3, len(im), 4) if im[i])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
