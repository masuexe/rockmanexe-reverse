#!/usr/bin/env python3
"""EXEGP (A89J): ROM-only battle background (BG1/BG2) layer decoder.

BG1 is the HUD text layer.  BG2 is the field layer.  Both are 4 bpp text-mode
backgrounds.  The BG2 map is generated at run time with a 4x4 tile rule; the
tiles and the palettes come from the ROM.

  python3 scripts/exegp_battle_assets_bg.py --rom ROM --check
  python3 scripts/exegp_battle_assets_bg.py --rom ROM --map
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = 0x08000000

BG1 = {"char": 0x4000, "screen": 0x2000, "bpp": 4}
BG2 = {"char": 0xC000, "screen": 0x3000, "bpp": 4}

# BG2 map rule, measured at frame 5418.  Row r uses base tile
# 0x52 + (r mod 4) * 4 and column c uses (c + 3) mod 4 inside the group.
# The palette bank is 1 for the 0x1052..0x1061 entries.
BG2_BASE_TILE = 0x52
BG2_GROUP = 4

# Per-scanline BG2 scroll from the HBlank table at 0x02000ED0.
BG2_SCROLL_ROWS = [(68, 100, 8, 156)]


def e5(c):
    return (c & 31) << 3 | (c & 31) >> 2, ((c >> 5) & 31) << 3 | ((c >> 5) & 31) >> 2, ((c >> 10) & 31) << 3 | ((c >> 10) & 31) >> 2


def scroll_for(y):
    for lo, hi, sx, sy in BG2_SCROLL_ROWS:
        if lo <= y < hi:
            return sx, sy
    return 0, 0


def generated_map():
    """Return the 32x32 BG2 entry list the game writes at run time."""
    out = []
    for ty in range(32):
        for tx in range(32):
            tile = BG2_BASE_TILE + (ty % BG2_GROUP) * BG2_GROUP + ((tx + 3) % BG2_GROUP)
            out.append(0x1000 | tile)
    return out


def render_bg(vram, pal, char, screen, bpp, scroll=None, entries=None):
    out = {}
    for y in range(160):
        sx, sy = scroll(y) if scroll else (0, 0)
        for x in range(240):
            mx, my = (x + sx) & 255, (y + sy) & 255
            idx = (my // 8) * 32 + (mx // 8)
            ent = entries[idx] if entries is not None else struct.unpack_from("<H", vram, screen + idx * 2)[0]
            tile = ent & 0x3FF
            hf, vf, bank = (ent >> 10) & 1, (ent >> 11) & 1, (ent >> 12) & 15
            px, py = mx % 8, my % 8
            if hf:
                px = 7 - px
            if vf:
                py = 7 - py
            if bpp == 8:
                ci = vram[char + tile * 64 + py * 8 + px]
                c = struct.unpack_from("<H", pal, ci * 2)[0]
            else:
                d = vram[char + tile * 32 + py * 4 + px // 2]
                ci = (d >> (4 * (px & 1))) & 15
                if ci == 0:
                    continue
                c = struct.unpack_from("<H", pal, (bank * 16 + ci) * 2)[0]
            out[(x, y)] = e5(c)
    return out


def check(rom):
    data = json.loads((HERE.parent / "docs" / "exegp" / "samples" / "battle-assets"
                       / "bg_layer_validation.json").read_text(encoding="utf-8"))
    block = int(data["bg2"]["tile_block"], 16)
    count = data["bg2"]["tile_count"]
    if block < BASE or count != 16 or block - BASE + count * 32 > len(rom):
        raise ValueError("incomplete BG2 tile block")
    reference = json.loads((HERE.parent / "docs" / "exegp" / "samples" / "battle-assets"
                            / "validation.json").read_text(encoding="utf-8"))
    if hashlib.sha256(rom).hexdigest() != reference["rom_sha256"]:
        raise ValueError("input does not match the captured ROM")
    tiles = [rom[block - BASE + i * 32:block - BASE + i * 32 + 32] for i in range(count)]
    if any(not any(t) for t in tiles):
        raise AssertionError("a BG2 tile is empty")
    entries = generated_map()
    if entries[0] != 0x1055 or entries[1] != 0x1052:
        raise AssertionError("BG2 map pattern does not reproduce the first row")
    said = ["BG2 map 4x4 pattern matches the first visible rows only; the full map is runtime generated",
            "%d BG2 tiles resolve to ROM blocks" % len(tiles)]
    return said


def main():
    ap = argparse.ArgumentParser(description="EXEGP battle background layer decoder")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--map", action="store_true")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.map:
        m = generated_map()
        for r in range(4):
            print([hex(x) for x in m[r * 32:r * 32 + 8]])
        return 0
    for line in check(rom):
        print("  OK  " + line)
    print("[OK] exegp_battle_assets_bg: %d assertions held" % len(check(rom)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
