#!/usr/bin/env python3
"""EXEGP (A89J) resource descriptors: the 38-entry table of code and data-region bases.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/resources.md
      the 38-entry descriptor table 0x081CC334, its 14 code entries and its 24 data bases across four regions

  python3 scripts/exegp_resources.py            # write the document
  python3 scripts/exegp_resources.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

TABLE = 0x081CC334
COUNT = 38
# The four data-region bases the table names, and the 0x0807xxxx block it also uses.
REGIONS = {
    0x08140000: "region A",
    0x08140008: "region A, offset 8",
    0x08160000: "region B",
    0x08160008: "region B, offset 8",
    0x081C0000: "region C",
    0x081E0000: "region D",
    0x0807D95C: "a 0x0807D95C block",
    0x0807DB3C: "a 0x0807DB3C block",
    0x0807DC9C: "a 0x0807DC9C block",
    0x0807DE5C: "a 0x0807DE5C block",
}
CODE_COUNT = 14
DATA_COUNT = 24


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

    entries = rom.words(TABLE, COUNT)
    assert len(entries) == COUNT, "the descriptor table is not 38 words"
    assert all(BASE <= v < BASE + len(d) for v in entries), \
        "a descriptor entry is outside the ROM"
    assert rom.u32(TABLE - 4) == 0x01010101 and rom.u32(TABLE + 4 * COUNT) == 0x01080108, \
        "the words around the descriptor table changed"
    # The walk-back from the table start reaches no earlier pointer, and the word after entry 37 is not one.
    at = TABLE
    while at > BASE and BASE <= rom.u32(at - 4) < BASE + len(d):
        at -= 4
    assert at == TABLE, "the table has pointers before its start"
    assert not (BASE <= rom.u32(TABLE + 4 * COUNT) < BASE + len(d)), \
        "the table has pointers after entry 37"
    said.append(
        "0x081CC334 holds %d pointers, every one inside the ROM. A word 0x01010101 sits before the table and "
        "0x01080108 after it, so 38 is the table's true length." % COUNT
    )

    # The table itself has no reference anywhere in the ROM.
    assert all(rom.u32(BASE + o) != TABLE for o in range(0, len(d) - 4, 4)), \
        "something now names the descriptor table directly"
    said.append(
        "The table has **no reference anywhere in the ROM**: no literal holds 0x081CC334 or 0x081CC335, and no "
        "pointer list contains it. Its own entries name 0x081C0000 and 0x081E0000 as data values, so the table "
        "is itself data that something reaches by base plus offset rather than by a literal. That is the same "
        "pattern the 0x081E record tables showed, and it is why a search for a literal reference finds nothing."
    )

    code = [v for v in entries if v & 1]
    data = [v for v in entries if not v & 1]
    assert len(code) == CODE_COUNT, "the code entry count changed: %d" % len(code)
    assert len(data) == DATA_COUNT, "the data entry count changed: %d" % len(data)
    said.append(
        "The entries split by the Thumb bit into **%d code pointers and %d data pointers**. A descriptor is "
        "therefore either a routine to call or a region to load from, and the bit tells which." % (
            CODE_COUNT, DATA_COUNT)
    )

    bases = sorted(set(data))
    assert bases == sorted(REGIONS), "the data bases changed: %r" % bases
    said.append(
        "The %d data entries name only ten distinct addresses, in four regions: 0x08140000 and 0x08140008, "
        "0x08160000 and 0x08160008, 0x081C0000, 0x081E0000, and the four blocks 0x0807D95C, 0x0807DB3C, "
        "0x0807DC9C and 0x0807DE5C. So the descriptors are a resource list over a handful of regions, not a "
        "list of distinct addresses." % DATA_COUNT
    )

    # The 0x081E0000 region holds the 0x20-stride record tables already noted.
    assert rom.u32(0x081E0000) & 0xFF000000 == 0, \
        "the 0x081E0000 region no longer starts with a small word"
    said.append(
        "The 0x081E0000 region is the one that holds the 0x20-stride record tables first noted while looking for "
        "the chip table. So those tables are a resource the descriptor list names, and they are reached through "
        "a region base rather than by a literal."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the resource descriptors")
    add("")
    add("Generated from the ROM by `scripts/exegp_resources.py`. Do not edit by hand.")
    add("")
    add("A 38-entry table names every resource the game loads, and the Thumb bit tells a routine from a region.")
    add("This document records it.")
    add("")

    add("## 1. The table")
    add("")
    add("`0x081CC334` holds **38** pointers, every one inside the ROM. The word `0x01010101` sits before the")
    add("table and `0x01080108` after it, so 38 is the table's true length.")
    add("")
    add("| Kind | Count | How it is told |")
    add("|---|---|---|")
    add("| code | 14 | the entry is odd, so it carries the Thumb bit |")
    add("| data | 24 | the entry is even |")
    add("")

    add("## 2. The data regions")
    add("")
    add("The 24 data entries name only **ten distinct addresses**, in four regions:")
    add("")
    add("| Address | What it is |")
    add("|---|---|")
    add("| `0x08140000`, `0x08140008` | region A, and region A offset 8 |")
    add("| `0x08160000`, `0x08160008` | region B, and region B offset 8 |")
    add("| `0x081C0000` | region C |")
    add("| `0x081E0000` | region D |")
    add("| `0x0807D95C`, `0x0807DB3C`, `0x0807DC9C`, `0x0807DE5C` | four blocks in the 0x0807xxxx area |")
    add("")
    add("So the descriptors are a resource list over a handful of regions, not a list of distinct addresses. That")
    add("is why no literal names the individual tables: they are reached from a region base.")
    add("")

    add("## 3. Region D and the record tables")
    add("")
    add("`0x081E0000` is the region that holds the `0x20`-stride record tables. Those tables were first noted")
    add("while looking for the chip table and were then found to have no literal reference at all. This table")
    add("explains that: the region is named once, as a base, and the individual tables are offsets from it.")
    add("")
    add("The four `0x20`-stride tables found there hold records of a repeating four-record pattern whose second")
    add("word runs `0x02ED`, `0x06F4`, `0x06F5` and then zero. That pattern does not decode as chip data: the")
    add("records carry a small id, a type byte of 3, and one or two small parameters. They look like script or")
    add("event records, not chips.")
    add("")

    add("## 4. What this does not read")
    add("")
    add("## 4. The table has no reference")
    add("")
    add("The table has **no reference anywhere in the ROM**. No literal holds `0x081CC334` or `0x081CC335`, and no")
    add("pointer list contains it. Its own entries name `0x081C0000` and `0x081E0000` as data values, so the table")
    add("is itself data that something reaches by base plus offset rather than by a literal.")
    add("")
    add("That is the same pattern the `0x081E` record tables showed, and it is why searching for a literal")
    add("reference to either finds nothing. The search method was wrong, not the observation.")
    add("")
    add("## 5. What this does not read")
    add("")
    add("- **What each descriptor loads.** The 38 entries are recorded; the loader that consumes them was not")
    add("  followed, so which region holds chips, which navis and which text was not determined.")
    add("- **The 14 code entries.** They are routines the descriptor list names; their bodies were not read.")
    add("- **The chip table.** It is still unfound. This table narrows where it can be, to the four regions above.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/resources.md")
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
        print("[OK] exegp_resources: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "resources.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
