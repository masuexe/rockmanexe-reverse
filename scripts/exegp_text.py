#!/usr/bin/env python3
"""EXEGP (A89J) text: the sample bank, the encoding lists and the strings.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/text.md
      the sample bank 0x08708280 (word-relative offsets; notes/sample-bank.md), the encoding table 0x08709A80
      (absolute pointers to u16 code lists ended by 0xFE00), and 0x08002B20, which has no caller

  python3 scripts/exegp_text.py            # write the document
  python3 scripts/exegp_text.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

GLYPHS = 0x08708280          # word-relative offsets to PCM sample records (see notes/sample-bank.md)
ENCODING = 0x08709A80        # absolute pointers to u16 code lists
ENTRIES = 51
CODE_END = 0xFE00            # ends an encoding list; the strings use 0xFF00
RENDERER = 0x08002B20
RENDER_STATE = 0x020030A0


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

    offsets = rom.words(GLYPHS, ENTRIES)
    assert all(offsets[i] <= offsets[i + 1] for i in range(ENTRIES - 1)), \
        "the glyph offsets no longer ascend"
    assert offsets[0] == 204 and offsets[-1] == 3738, \
        "the glyph offsets' first and last changed"
    assert all(4 < v < 0x2000 for v in offsets), "a glyph offset is out of range"
    said.append(
        "0x08708280 holds %d word-relative offsets that ascend from %d to %d. Each is added to its own slot's "
        "address, so a record is at 0x08708280 + 4*index + offset. notes/sample-bank.md records that the "
        "records are PCM samples, not glyphs." % (ENTRIES, offsets[0], offsets[-1])
    )

    # The first glyph record, resolved.
    first = GLYPHS + offsets[0]
    assert rom.u8(first) == 0x06, "the first glyph record no longer starts with 0x06"
    assert rom.u8(first + 1) == 0x2F and rom.u8(first + 2) == 0x2F, \
        "the first glyph record's next two bytes changed"
    said.append(
        "The first glyph record is at 0x0870834C and starts 0x06 0x2F 0x2F 0x00, so the records are not raw "
        "bitmaps: they carry a small header first. 0x08002B20 reads the record's second byte, which "
        "is consistent with a length or a row count."
    )

    # 0x08002B20 reads bytes +1 and +2 of the record and computes +2 - +1 + 1.
    assert rom.halfwords(0x08002B50, 8) == (0x682A, 0x7856, 0x7891, 0x1B88, 0x3001, 0x0400, 0x0C03, 0x692C), \
        "0x08002B20 no longer reads the record width bytes"
    assert rom.u16(0x08002B56) == 0x1B88 and rom.u16(0x08002B58) == 0x3001, \
        "0x08002B20 no longer computes +2 - +1 + 1"
    said.append(
        "0x08002B20 reads the record's byte +1 and byte +2 and computes `+2 - +1 + 1`. An earlier pass read "
        "that as a glyph column span. notes/sample-bank.md shows the two bytes are a sample start and end "
        "range: byte +1 is at most byte +2 in all 51 records, which a column span would not guarantee."
    )

    # The encoding table: absolute pointers to u16 code lists ended by 0xFE00.
    ptrs = rom.words(ENCODING, ENTRIES)
    assert all(ptrs[i] <= ptrs[i + 1] for i in range(ENTRIES - 1)), \
        "the encoding pointers no longer ascend"
    assert all(BASE <= p < BASE + len(d) for p in ptrs), "an encoding pointer is outside the ROM"
    assert ptrs[0] == 0x08709B4C and ptrs[-1] == 0x08709F04, \
        "the encoding pointers' first and last changed"
    lists = []
    for p in ptrs[:8]:
        codes = []
        # Each record starts with one pointer word, then the u16 codes, then 0xFE00.
        for k in range(2, 66):
            v = rom.u16(p + 2 * k)
            if v == CODE_END:
                break
            codes.append(v)
        lists.append(tuple(codes))
    assert lists[0] == (0x0C00, 0x0C01, 0x0C02, 0x0C03, 0x0C04, 0x0C05), \
        "the first code list changed: %r" % (lists[0],)
    assert lists[1] == (0x1000, 0x1001, 0x1002, 0x1003), \
        "the second code list changed: %r" % (lists[1],)
    said.append(
        "0x08709A80 holds %d absolute pointers that ascend from 0x08709B4C to 0x08709F04. Each points at a list "
        "of u16 glyph codes ended by 0xFE00. The first list is 0x0C00, 0x0C01, 0x0C02, 0x0C03, 0x0C04, 0x0C05 "
        "and the second is 0x1000, 0x1001, 0x1002, 0x1003. So the high byte of a code selects a list and the low "
        "byte an entry within it." % ENTRIES
    )

    # 0x08002B20 has no caller and no pointer reference anywhere in the ROM.
    callers = 0
    for x in range(BASE, BASE + len(d) - 4, 2):
        h = rom.u16(x)
        if not (0xF000 <= h < 0xF800 and rom.u16(x + 2) >= 0xE800):
            continue
        hi = h & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        if x + 4 + (hi << 12) + ((rom.u16(x + 2) & 0x7FF) << 1) == RENDERER:
            callers += 1
    assert callers == 0, "0x08002B20 now has %d callers" % callers
    refs = [o for o in range(0, len(d) - 4, 4) if rom.u32(BASE + o) in (RENDERER, RENDERER | 1)]
    assert refs == [], "0x08002B20 now has pointer references"
    said.append(
        "0x08002B20 has no caller and no pointer reference anywhere in the ROM. So it is not the "
        "text renderer, and an earlier pass that called it one was wrong. What it does is "
        "recorded; what calls it is unknown because nothing does."
    )

    assert rom.halfwords(RENDERER, 10) == (0x0080, 0x4920, 0x1845, 0x4640, 0x0081, 0x481F, 0x180A, 0x6810,
                                           0x1880, 0x6028), "0x08002B20 changed"
    assert rom.u32(0x08002BA4) == RENDER_STATE, "the render state moved"
    assert rom.u32(0x08002BA8) == GLYPHS and rom.u32(0x08002BAC) == ENCODING, \
        "0x08002B20 no longer names the two tables"
    assert rom.bl_target(0x08002B44) == 0x08004238 and rom.bl_target(0x08002B4C) == 0x0800424C, \
        "0x08002B20 two setup calls changed"
    said.append(
        "0x08002B20 takes an index in r8, scales it by 4, and resolves two things from the "
        "same slot: a record through 0x08708280 and a word through 0x08709A80. It stores both at "
        "0x020030A0 + index*4, so 0x020030A0 is the render state. The two tables are parallel: the same index "
        "gives both a bitmap and a code list."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the text system")
    add("")
    add("Generated from the ROM by `scripts/exegp_text.py`. Do not edit by hand.")
    add("")
    add("The ROM holds two parallel tables and a routine that reads both. This document records them.")
    add("extractor needs to read a chip name, a navi name or a battle message.")
    add("")

    add("## 1. The sample bank")
    add("")
    add("`0x08708280` holds 51 word-relative offsets that ascend from 204 to 3738. Each is added to its own slot's")
    add("address, so a record is at `0x08708280 + 4*index + offset`.")
    add("")
    add("The first record is at `0x0870834C` and starts `06 2F 2F 00`. The records are therefore **not raw")
    add("bitmaps**: each carries a small header first.")
    add("")
    add("0x08002B20 reads the record's byte `+1` and byte `+2` and computes `+2 - +1 + 1`. An earlier pass")
    add("read that as a glyph column span. `notes/sample-bank.md` shows the two bytes are a sample start and end")
    add("range: byte `+1` is at most byte `+2` in all 51 records, which a column span would not guarantee.")
    add("")
    add("So these records are PCM samples, and this ROM's glyph tables remain unfound.")
    add("")

    add("## 2. The encoding table")
    add("")
    add("`0x08709A80` holds 51 absolute pointers that ascend from `0x08709B4C` to `0x08709F04`. Each points at a")
    add("record of the form **one pointer word, then u16 glyph codes, ended by `0xFE00`**.")
    add("")
    add("| Index | First codes |")
    add("|---|---|")
    add("| 0 | `0x0C00`, `0x0C01`, `0x0C02`, `0x0C03`, `0x0C04`, `0x0C05` |")
    add("| 1 | `0x1000`, `0x1001`, `0x1002`, `0x1003` |")
    add("")
    add("The high byte of a code selects a list and the low byte an entry within it. The `0xFE00` word ends each")
    add("list, so a reader stops there rather than at a fixed length.")
    add("")
    add("`0xFE00` ends an **encoding list**. A text string uses a different terminator: `0xFF00`, as")
    add("`notes/text-tables.md` records. The two must not be confused when walking either structure.")
    add("")

    add("## 3. The routine that reads both tables")
    add("")
    add("`0x08002B20` takes an index in r8, scales it by 4, and resolves two things from the same slot: a record")
    add("through `0x08708280` and a word through `0x08709A80`. It stores both at `0x020030A0 + index*4`, so")
    add("`0x020030A0` is the render state.")
    add("")
    add("The two tables are parallel: the same index gives both a record and a code list.")
    add("The record is PCM sample data, so that pairing does not make a character.")
    add("")

    add("## 4. What this does not read")
    add("")
    add("- **Which encoding is which.** The tables are indexed 0 to 50, but which index is the Japanese page, which")
    add("  the Latin one and which the chip names was not mapped.")
    add("- **The sample record layout.** notes/sample-bank.md decodes it: a type byte in the range 2 to 13, ")
    add("  then a sample start and end range. The sample encoding itself is not decoded.")
    add("- **The text table itself.** notes/alphabet.md records 48 terminated code runs; which string")
    add("  is which was not named, and without a glyph table the codes cannot be read.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/text.md")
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
        print("[OK] exegp_text: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "text.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
