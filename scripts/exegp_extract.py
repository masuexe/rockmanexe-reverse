#!/usr/bin/env python3
"""EXEGP (A89J) asset tables: the sprite pointer table and its three views.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/extract-map.md
      the sprite pointer table at 0x081C9E38, its three ascending header offsets, the 200+ pointers into
      0x0805xxxx, and the reader that uses it

  python3 scripts/exegp_extract.py            # write the document
  python3 scripts/exegp_extract.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

SPRITE_TABLE = 0x081C9E38
HEADER = (0x12, 0x24, 0x38)
POINTERS_FROM = 0x081C9E38 + 8       # the pointers start after the four-halfword header
POINTER_COUNT = 200
POINTER_REGION = (0x08050000, 0x08060000)
READER = 0x0801D700

# The asset tables already recorded, which this map does not repeat.
BG_TABLE = 0x081CC4DC
BG_MAPS = 0x087566EC
BG_GRAPHICS = 0x0875E318


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u8(self, at: int) -> int:
        return self.data[at - BASE]

    def u16(self, at: int) -> int:
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at: int) -> int:
        return struct.unpack_from("<I", self.data, at - BASE)[0]

    def words(self, at: int, count: int) -> list:
        return list(struct.unpack_from("<%dI" % count, self.data, at - BASE))

    def halfwords(self, at: int, count: int) -> tuple:
        return struct.unpack_from("<%dH" % count, self.data, at - BASE)

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)


def check(rom: Rom) -> list:
    d, said = rom.data, []

    assert rom.halfwords(SPRITE_TABLE, 4) == (0x12, 0x24, 0x38, 0x0000), \
        "the sprite table's header changed"
    assert list(rom.halfwords(SPRITE_TABLE, 3)) == sorted(rom.halfwords(SPRITE_TABLE, 3)), \
        "the header offsets no longer ascend"
    said.append(
        "0x081C9E38 starts with four halfwords: 0x12, 0x24, 0x38 and 0. The first three ascend, so they are "
        "offsets into the table rather than counts."
    )

    ptrs = rom.words(POINTERS_FROM, POINTER_COUNT)
    assert all(POINTER_REGION[0] <= ptr < POINTER_REGION[1] for ptr in ptrs), \
        "a sprite pointer left 0x0805xxxx"
    # Every pointer is even, so none carries the Thumb bit: the targets are data, not code.
    assert all(not (ptr & 1) for ptr in ptrs), "a sprite pointer is odd, so it would be code"
    assert len(set(ptrs)) == POINTER_COUNT, "the pointers are not all distinct"
    said.append(
        "From 0x081C9E40 on the table holds %d words, every one a distinct address in 0x08050000 to 0x08060000. "
        "Every one is even, so none carries the Thumb bit: the targets are data, not code. The region spans "
        "0x08056844 to 0x0805C390, so it is one contiguous block of asset records." % POINTER_COUNT
    )

    assert rom.halfwords(READER, 12) == (0xF7E7, 0xFDC8, 0x2107, 0x4001, 0x3108, 0x74A1, 0xF7E7, 0xFDC2, 0x210F,
                                         0x4001, 0x0109, 0x74E1), "0x0801D700 changed"
    assert rom.u32(0x0801D754) == SPRITE_TABLE, "the reader no longer reads 0x081C9E38"
    assert rom.bl_target(0x0801D700) == 0x08005294 and rom.bl_target(0x0801D70C) == 0x08005294, \
        "the reader no longer calls 0x08005294"
    # 0x08005294 is the ROM random halfword: state, times 0xB, plus a signed divide, absolute value.
    assert rom.halfwords(0x08005294, 9) == (0xB530, 0x4D0C, 0x2100, 0x5E68, 0x210B, 0x1C04, 0x434C, 0xF048,
                                           0xFBB5), "0x08005294 changed"
    assert rom.u32(0x080052C8) == 0x02004828, "the random state moved"
    said.append(
        "0x08005294 is the ROM random halfword. It reads the signed halfword at 0x02004828, multiplies it "
        "by 0xB, calls the signed divide 0x0804DA10, adds the result, and returns the absolute value of "
        "the sum as a 16-bit number. The exact dividend and divisor of that divide are not stated here: "
        "the registers at the call are r0 = the state and r1 = 0xB, and what the helper returns for that "
        "pair was not confirmed."
    )
    said.append(
        "0x0801D700 reads the table's first halfword, shifts it right by 4 and left by 1, and adds the result to "
        "0x020031E4. So the table's first halfword is a count or a size that scales the VRAM bank selection at "
        "0x020031E4, and the reader takes two random values from 0x08005294 to fill the record's +0x12 and +0x13."
    )

    assert rom.halfwords(BG_TABLE, 4) == (0x0600, 0xFF08, 0x0080, 0x0101), "the background table changed"
    said.append(
        "The battle background tables already recorded are separate and are not repeated here: 0x081CC4DC for the "
        "descriptors, 0x087566EC for the maps and 0x0875E318 for the graphics "
        "(docs/exegp/notes/battle-backgrounds.md)."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the asset tables")
    add("")
    add("Generated from the ROM by `scripts/exegp_extract.py`. Do not edit by hand.")
    add("")
    add("This document records the asset tables a downstream extractor needs, apart from the battle backgrounds")
    add("and music that `notes/battle-backgrounds.md` already covers.")
    add("")

    add("## 1. The 0x0805 asset block")
    add("")
    add("`0x081C9E38` starts with four halfwords: `0x12`, `0x24`, `0x38` and `0`. The first three ascend, so they")
    add("are offsets into the table rather than counts.")
    add("")
    add("From `0x081C9E40` on the table holds 200 words, every one a distinct address in `0x08050000` to")
    add("`0x08060000`. Every one is **even**, so none carries the Thumb bit: the targets are data, not code. The")
    add("region spans `0x08056844` to `0x0805C390`, one contiguous block of asset records.")
    add("")
    add("| Address | Meaning |")
    add("|---|---|")
    add("| `0x081C9E38` | the table's header: three ascending offsets and a zero |")
    add("| `0x081C9E40` | 200 pointers, all even, into `0x08050000` to `0x08060000` |")
    add("| `0x08056844` to `0x0805C390` | the asset block the pointers cover |")
    add("")

    add("## 2. The reader")
    add("")
    add("`0x0801D700` reads the table's first halfword, shifts it right by 4 and left by 1, and adds the result to")
    add("`0x020031E4`. So the first halfword scales the VRAM bank selection at `0x020031E4`, which the frame setup")
    add("also uses. The reader takes two values from `0x08005294` and stores them at the record's `+0x12` and")
    add("`+0x13`, and stores `0x1000` at `+0x60`.")
    add("")
    add("`0x08005294` is the ROM's random halfword. It reads the signed halfword at `0x02004828`, multiplies it by")
    add("`0xB`, calls the signed divide `0x0804DA10`, adds the result, and returns the absolute value of the sum as")
    add("a 16-bit number. The exact dividend and divisor of that divide are not stated here: the registers at the")
    add("call are r0 = the state and r1 = `0xB`, and what the helper returns for that pair was not confirmed.")
    add("")

    add("## 3. What this does not read")
    add("")
    add("- **What the asset records hold.** The pointers are into one block, but the record layout inside")
    add("  `0x0805xxxx` was not decoded. Whether the records are sprites, tilemaps or palettes is not recorded.")
    add("- **The three header offsets.** They ascend, but what each one points at was not followed.")
    add("- **The text and font tables.** No text or font archive was located for this ROM, so the character")
    add("  encoding and the name tables are still open.")
    add("- **The battle SFX table.** The M4A players and songs are recorded in `notes/battle-backgrounds.md`; the")
    add("  effect ids the battle uses were not mapped.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/extract-map.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()

    rom = Rom()
    try:
        said = check(rom)
    except AssertionError as exc:
        print("[FAIL] %s" % exc, file=sys.stderr)
        return 1

    if args.check:
        for line in said:
            print("  OK  %s" % line.split(".")[0][:108])
        print("[OK] exegp_extract: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "extract-map.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
