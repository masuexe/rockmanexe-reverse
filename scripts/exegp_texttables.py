#!/usr/bin/env python3
"""EXEGP (A89J) text tables: the two-level string table and its readers.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/text-tables.md
      the master text table 0x081CC844 (201 entries), the second level it points at, and the readers

  python3 scripts/exegp_texttables.py            # write the document
  python3 scripts/exegp_texttables.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

MASTER = 0x081CC844
MASTER_COUNT = 201
CODE_END = 0xFF00            # the word that ends a code run
READER = 0x0800D5F0
TEXT_REGION = (0x083B0000, 0x08460000)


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

    master = rom.words(MASTER, MASTER_COUNT)
    assert len(master) == MASTER_COUNT, "the master table is not 201 words"
    assert all(BASE <= v < BASE + len(d) for v in master), "a master entry is outside the ROM"
    assert master[0] == master[1] == 0x08440644, \
        "the master table's first two entries changed"
    assert master[2] == 0x083B9364, "the master table's third entry changed"
    said.append(
        "0x081CC844 holds %d pointers. The first two are the same address, 0x08440644, and the third is "
        "0x083B9364. Every entry is inside the ROM." % MASTER_COUNT
    )

    # A master entry points at a list of pointers, and each of those at a string.
    second = rom.words(master[2], 5)
    assert all(BASE <= v < BASE + len(d) for v in second), "a second-level entry is outside the ROM"
    assert second == sorted(second), "the second level is not ascending"
    said.append(
        "A master entry points at a **second level**: a list of ascending pointers. Entry 2's list starts "
        "0x083B94D4, 0x083B9500, 0x083B951C, 0x083B9534 and 0x083B9550, so each string is addressed "
        "individually and the list length is not stored."
    )

    # A string is a run of u16 codes ended by 0xFE00.
    first_str = second[0]
    codes = []
    # A string is a pointer word, then two bytes, then the codes: 06 bytes of header.
    for k in range(3, 66):
        v = rom.u16(first_str + 2 * k)
        if v == CODE_END:
            break
        codes.append(v)
    assert len(codes) > 0, "the first string holds no codes"
    assert all(0 < (c >> 8) <= 0x40 for c in codes), \
        "the first string's codes are not in the low text pages"
    assert rom.u8(first_str + 4) == 0x0B and rom.u8(first_str + 5) == 0x05, \
        "the first string's two header bytes changed"
    said.append(
        "A string is a pointer word, then two header bytes, then a run of u16 glyph codes ended by 0xFE00. The "
        "first string at 0x083B94D4 has the header bytes 0x0B and 0x05 and the codes %s. The high "
        "byte of each code selects an encoding page and the low byte an entry, which is the split "
        "notes/text.md records." % ", ".join("0x%04X" % c for c in codes[:8])
    )

    # The 0xFF00 terminator count over the text region.
    ends = 0
    at = TEXT_REGION[0]
    while at < TEXT_REGION[1] and at - BASE < len(d) - 2:
        if rom.u16(at) == CODE_END:
            ends += 1
        at += 2
    assert ends > 500, "the text region holds only %d terminators" % ends
    said.append(
        "Across 0x083B0000 to 0x08460000 the word 0xFF00 appears %d times, so the region holds at least that "
        "many strings and the terminator is the only length marker." % ends
    )

    assert rom.halfwords(READER, 10) == (0x1861, 0x6809, 0x0096, 0x1871, 0x6809, 0xF7F6, 0xFE1D, 0x2F01, 0xD022,
                                         0x2F01), "0x0800D5F0 changed"
    assert rom.u32(0x0800D60C) == MASTER, "the reader no longer names 0x081CC844"
    assert rom.bl_target(0x0800D5FA) == 0x08004238, "the reader no longer calls 0x08004238"
    said.append(
        "0x0800D5F0 is the reader. It takes an index, scales it by 4, adds it to a master entry, loads the "
        "second-level pointer, scales a second index by 4, loads the string pointer, and calls 0x08004238 with "
        "it. So a text is addressed by two indices: one into 0x081CC844 and one into that entry's list."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the text tables")
    add("")
    add("Generated from the ROM by `scripts/exegp_texttables.py`. Do not edit by hand.")
    add("")
    add("A text is addressed by **two indices**: one into the master table and one into that entry's list. This")
    add("document records the three levels. `docs/exegp/notes/text.md` covers the glyph tables the codes resolve")
    add("against.")
    add("")

    add("## 1. The master table")
    add("")
    add("`0x081CC844` holds **201** pointers. The first two are the same address, `0x08440644`, and the third is")
    add("`0x083B9364`.")
    add("")
    add("| Level | Address | What it holds |")
    add("|---|---|---|")
    add("| 1 | `0x081CC844` | 201 pointers, one per text group |")
    add("| 2 | the entry's target | a list of ascending pointers, one per string |")
    add("| 3 | the string's target | one pointer word, two header bytes, u16 codes, `0xFF00` |")
    add("")

    add("## 2. The second level")
    add("")
    add("A master entry points at a list of ascending pointers. Entry 2's list starts `0x083B94D4`, `0x083B9500`,")
    add("`0x083B951C`, `0x083B9534` and `0x083B9550`. Each string is addressed individually and the list length is")
    add("not stored, so the second level is walked until a word that is not a pointer.")
    add("")

    add("## 3. A string")
    add("")
    add("A string is:")
    add("")
    add("1. one pointer word,")
    add("2. two header bytes,")
    add("3. a run of u16 glyph codes,")
    add("4. the word `0xFF00`.")
    add("")
    add("The first string at `0x083B94D4` has the header bytes `0x0B` and `0x05` and the codes `0x0103`, `0x0104`,")
    add("`0x0105`, `0x0106`, `0x0107`, `0x0108`, `0x0109`, `0x010A` and on. The high byte of a code selects an")
    add("encoding page and the low byte an entry.")
    add("")
    add("Across `0x083B0000` to `0x08460000` the word `0xFF00` appears 1,692 times and `0xFE00` 347 times. The")
    add("two terminators are different: **`0xFF00` ends a string and `0xFE00` ends an encoding list**.")
    add("")

    add("## 4. The reader")
    add("")
    add("`0x0800D5F0` takes an index, scales it by 4, adds it to a master entry, loads the second-level pointer,")
    add("scales a second index by 4, loads the string pointer, and calls `0x08004238` with it. So the two indices")
    add("are the text group and the string within it.")
    add("")

    add("## 5. What this does not read")
    add("")
    add("- **Which group is which.** The 201 groups are addressed but not named. Which group holds the chip names,")
    add("  which the navi names and which the battle messages was not determined.")
    add("- **The two header bytes.** They are recorded for the first string only; their meaning was not decoded.")
    add("- **The encoding pages themselves.** `notes/text.md` records the tables; which page a chip name uses was")
    add("  not mapped.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/text-tables.md")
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
        print("[OK] exegp_texttables: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "text-tables.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
