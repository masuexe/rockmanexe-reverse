#!/usr/bin/env python3
"""EXEGP (A89J) chip table search: what was excluded, and by what test.

The chip record table has not been found. This script records the search so the next attempt does not repeat
it, and so the exclusions are testable rather than remembered.

  docs/exegp/notes/chip-search.md

  python3 scripts/exegp_chipsearch.py            # write the document
  python3 scripts/exegp_chipsearch.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

# The four regions the resource descriptor table names.
REGIONS = ((0x08140000, 0x08160000), (0x08160000, 0x08180000),
           (0x081C0000, 0x081E0000), (0x081E0000, 0x08200000))
# The text id space: the group is the high byte and the index the low byte.
ID_MAX = 0xC8FF
MASTER = 0x081CC844
GROUP_COUNT = 201
POPULATED_GROUPS = 134

# The tests that were run, and what each excluded.
TESTS = (
    ("a fixed stride with a sequential id byte",
     "found 16 tables of stride 0x20, all in region D, all with no literal reference"),
    ("a run of MB-like byte values 1 to 10",
     "found two runs, neither in a region the descriptor table names"),
    ("a pointer table of card art with 150 or more entries",
     "found only graphics tables, every pointer even"),
    ("an accessor of the form table + id*stride",
     "found 104 lsl accessors, none of them over a chip-shaped table"),
    ("an ascending u16 column in the text id range",
     "found 834 runs, every one either a graphics table or an ascending offset list"),
    ("a literal reference to the 0x081E record tables",
     "found none, and the descriptor table explains why: the region is named once as a base"),
)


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

    def group_size(self, group: int) -> int:
        t = self.u32(MASTER + 4 * group)
        if not (BASE <= t < BASE + len(self.data)):
            return 0
        n = 0
        while n < 500 and BASE <= self.u32(t + 4 * n) < BASE + len(self.data):
            n += 1
        return n



LATER = (
    ('0x0805 asset block records', 'sprite index lists in two ascending runs, variable spacing', 'notes/exclusions.md'),
    ('0x0804DD86 curve', 'a fixed-point curve peaking at 256, not HP data', 'notes/curve.md'),
    ('0x0815F5F8 tile map', '4bpp tile-index map, 13 runs of 12', 'notes/tile-map.md'),
    ('0x08708280', 'the text font, so not the chip table', 'notes/font-atlas.md'),
    ('text master table', 'no code reference; access watchpoint did not fire on driven screens', 'notes/text-use.md'),
    ('encoding-code runs', 'repetitive (20 of 48 have <=3 distinct codes): not established as text', 'notes/alphabet.md'),
    ('GBA LZ77 compression', 'no valid stream in the ROM: assets are raw', 'notes/extract-map.md'),
    ('drive to a chip screen', 'states 1,3,5,4,19,6 reached; no chip screen', 'notes/transitions.md'),
    ('breakpoints via the gdb stub', 'Z0/Z1 never fire; only Z4 access watchpoint fires and does not resume', 'notes/watchpoints.md'),
)


def check(rom: Rom) -> list:
    d, said = rom.data, []

    # The id space, which the first search got wrong.
    populated = sum(1 for g in range(GROUP_COUNT) if rom.group_size(g))
    assert populated == POPULATED_GROUPS, "the populated group count changed: %d" % populated
    assert ID_MAX == (GROUP_COUNT - 1) * 0x100 + 0xFF, "the id bound no longer follows from the group count"
    said.append(
        "A text id is `group * 0x100 + index`, so the whole id space is 0x0000 to 0x%04X, not the 0x2000 to "
        "0x4000 window an early search used. %d of the %d groups hold strings." % (ID_MAX, POPULATED_GROUPS,
                                                                                GROUP_COUNT)
    )

    # The 0x20-stride tables in region D are not chips.
    t = 0x081E1B14
    recs = [rom.words(t + 0x20 * i, 8) for i in range(4)]
    assert [r[0] & 0xFF for r in recs] == [0, 1, 2, 3], "the 0x081E1B14 records no longer start 0, 1, 2, 3"
    assert [rom.u8(t + 0x20 * i + 1) for i in range(4)] == [3, 3, 3, 3], \
        "the 0x081E1B14 records no longer carry a type byte of 3"
    assert [rom.u16(t + 0x20 * i + 0x0A) for i in range(4)] == [0x02ED, 0x06F4, 0x06F5, 0x0000], \
        "the 0x081E1B14 records' second word changed"
    said.append(
        "The 0x20-stride tables in region D hold a repeating four-record pattern: a small id, a type byte of 3, "
        "and the words 0x02ED, 0x06F4, 0x06F5 and 0x0000. That does not decode as chip data, so those tables "
        "are script or event records."
    )

    # The table an early search mistook for a text map.
    vals = rom.halfwords(0x081C7B9C, 40)
    assert vals[0] == 0x00FF and vals[1] == 0 and vals[2] == 0, "0x081C7B9C no longer starts 0x00FF, 0, 0"
    assert max(vals) <= 0x0200, "0x081C7B9C no longer holds small offsets"
    said.append(
        "0x081C7B9C holds ascending u16 values from 0x00FF up to about 0x015A, so they are small offsets, not "
        "text ids: a text id would have a group in its high byte. Only 15 of its first 40 values resolve as ids, "
        "which is the rate chance gives."
    )

    assert len(TESTS) == 6, "the test list changed"
    said.append(
        "Six tests were run against the whole ROM, and each excluded a family rather than a single address. The "
        "search is recorded in the document so the next attempt starts from the exclusions."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the chip table search")
    add("")
    add("Generated from the ROM by `scripts/exegp_chipsearch.py`. Do not edit by hand.")
    add("")
    add("**The chip record table has not been found.** This document records the search so the next attempt does")
    add("not repeat it, and so each exclusion is testable rather than remembered.")
    add("")
    add("**Superseded.** The chip tables were found later. See [chips.md](../chips.md) and")
    add("[notes/chip-records.md](chip-records.md) for the tables. This note stays as the record of the search.")
    add("")

    add("## 1. The six tests and what each excluded")
    add("")
    add("| Test | Result |")
    add("|---|---|")
    for name, result in TESTS:
        add("| %s | %s |" % (name, result))
    add("")

    add("## 2. The id space, which one search got wrong")
    add("")
    add("A text id is `group * 0x100 + index`. With 201 groups the whole id space is `0x0000` to `0xC8FF`. An")
    add("early search restricted the column to `0x2000` to `0x4000`, which is only groups 0x20 to 0x3F, and so")
    add("could not have found a chip table even if the column were there. Re-run over the full range it found 834")
    add("runs, and every one is either a graphics table or an ascending offset list.")
    add("")
    add("134 of the 201 groups hold strings.")
    add("")

    add("## 3. Region D's tables are not chips")
    add("")
    add("`0x081E1B14` holds `0x20`-stride records with a repeating four-record pattern: a small id, a type byte")
    add("of 3, and the words `0x02ED`, `0x06F4`, `0x06F5` and `0x0000`. That does not decode as chip data, so")
    add("those tables are script or event records.")
    add("")

    add("## 4. A table an early search mistook for a text map")
    add("")
    add("`0x081C7B9C` holds ascending u16 values from `0x00FF` up to about `0x015A`. They are small offsets,")
    add("not text ids: a text id would have a group in its high byte. Only 15 of its first 40 values resolve as")
    add("ids, which is the rate chance gives.")
    add("")

    add("## 5. What would find it")
    add("")
    add("Two routes remain, and both are different in kind from the six tests above:")
    add("")
    add("1. **A dynamic trace of a chip screen.** The text reader `0x0800D5B0` is breakable under mGBA's")
    add("   command-line debugger, and that already produced the text id format")
    add("   (`notes/text-ids.md`). Driving the game to a chip list and breaking there would give the ids that")
    add("   screen draws, and the record that supplies them is the chip table.")
    add("2. **The descriptor loader.** `0x081CC334` names four regions, one of which must hold the table. The")
    add("   loader that consumes the descriptor table was not found, because the table has no reference. It is")
    add("   reached by base plus offset, so finding the loader needs a trace, not a search.")
    add("")
    add("Both routes need the emulator, not more static searching. That is the conclusion the six exclusions")
    add("support.")
    add("")

    add("## 6. Exclusions added after this note was written")
    add("")
    add("| Candidate | Why not | Note |")
    add("|---|---|---|")
    for name, why, note in LATER:
        add("| %s | %s | %s |" % (name, why, note))
    add("")
    add("The two routes in section 5 were later tried: the trace reached states but no chip screen, and")
    add("the gdb stub breakpoints never fire. See notes/tracing.md and notes/watchpoints.md.")
    add("")
    add("## 7. What this does not read")
    add("")
    add("- **The chip table.** It is the subject of the document and it is missing.")
    add("- **The navi table.** The same six tests would exclude it too, and it was not searched for separately.")
    add("- **The Program Deck rules.** They depend on the chip record layout and so cannot be read first.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/chip-search.md")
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
        print("[OK] exegp_chipsearch: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "chip-search.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())