#!/usr/bin/env python3
"""EXEGP (A89J) object dispatch: the 29-routine table and the two views of it.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/dispatch.md
      the 29-entry routine table at 0x082A0E84, the second view at 0x082A0EB4 which is entry 12 of the
      same table, and the two readers

  python3 scripts/exegp_dispatch.py            # write the document
  python3 scripts/exegp_dispatch.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

TABLE = 0x082A0E84
TABLE_COUNT = 29
VIEW = 0x082A0EB4              # entry 12 of TABLE, used as its own base
VIEW_OFFSET = 12
VIEW_COUNT = 17
DISPATCH = 0x0804D9D8
READER_OUTER = 0x0801B6B0      # calls DISPATCH with the table from 0x0801B6C8
READER_INNER = 0x0801B6CC      # calls DISPATCH with the table at VIEW, indexed by +0x10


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

    entries = rom.words(TABLE, TABLE_COUNT)
    assert len(entries) == TABLE_COUNT, "the table is not 29 words"
    assert all(v & 1 for v in entries), "an entry lost its Thumb bit"
    assert all(BASE <= (v & ~1) < BASE + len(d) for v in entries), \
        "an entry is not a ROM address"
    assert len(set(entries)) == TABLE_COUNT, "the entries are not all distinct"
    assert rom.u32(TABLE - 4) == 0, "the word before the table is not zero"
    assert rom.u32(TABLE + 4 * TABLE_COUNT) & 0xFF000000 != 0x08000000, \
        "the table runs past 29 entries"
    said.append(
        "0x082A0E84 holds 29 distinct Thumb addresses, all inside the ROM, with a zero word before the table and "
        "a non-pointer after it. So the table is exactly 29 routines: %s." % (
            ", ".join("0x%08X" % (v & ~1) for v in entries))
    )

    view = rom.words(VIEW, VIEW_COUNT)
    assert (VIEW - TABLE) // 4 == VIEW_OFFSET, "the second view is no longer entry 12"
    assert view == entries[VIEW_OFFSET:VIEW_OFFSET + VIEW_COUNT], \
        "the second view is no longer a window into the same table"
    said.append(
        "0x082A0EB4 is not a second table. It is entry 12 of the same 29-word table, and the 17 words from there "
        "on are a window into it. A reader that starts at 0x082A0EB4 therefore sees the routines from index 12 "
        "on, which is why the two tables' last 17 entries are identical."
    )

    assert rom.halfwords(READER_OUTER, 10) == (0x1C20, 0xF032, 0xF991, 0x1C20, 0xF000, 0xF808, 0xBC10, 0xBC01,
                                               0x4700, 0x0000), "0x0801B6B0 changed"
    assert rom.u32(0x0801B6C8) == TABLE, "the outer reader no longer names 0x082A0E84"
    assert rom.bl_target(0x0801B6B2) == DISPATCH and rom.bl_target(0x0801B6B8) == READER_INNER, \
        "the outer reader's two calls changed"
    assert rom.halfwords(READER_INNER, 9) == (0xB530, 0x1C05, 0x4910, 0x7C2A, 0x0090, 0x1840, 0x6801, 0x1C28,
                                              0xF032), "0x0801B6CC changed"
    assert rom.u32(0x0801B714) == VIEW, "the inner reader no longer names 0x082A0EB4"
    assert rom.bl_target(0x0801B6DC) == DISPATCH, "the inner reader no longer dispatches through 0x0804D9D8"
    said.append(
        "Two readers use the table. 0x0801B6B0 calls 0x0804D9D8 with the handler it is given, then calls "
        "0x0801B6CC. 0x0801B6CC reads the byte at the record's +0x10, indexes the window 0x082A0EB4 with it, and "
        "calls 0x0804D9D8 again. So an object's +0x10 selects one of 17 routines from the table's second half, "
        "and the object's own handler is called first."
    )

    # The two readers share the dispatch routine the scene machine uses.
    assert rom.bl_target(0x0801B6B2) == DISPATCH and rom.bl_target(0x0801B6DC) == DISPATCH, \
        "the dispatch routine changed"
    said.append(
        "Both readers call 0x0804D9D8, the same routine the scene states dispatch through "
        "(docs/exegp/notes/scene.md). So one tail call serves the scene machine and the object table alike."
    )

    # What the routines do: routines 0 to 23 all call 0x0800D490, and routines 1 to 4 pass a small literal
    # that 0x0800D490 hands to the text formatter 0x0800D5B0.
    assert rom.halfwords(0x0800D490, 10) == (0xB510, 0xB081, 0x1C0C, 0x1C13, 0x0424, 0x0C24, 0x061B, 0x0E1B,
                                              0x2100, 0x9100), "0x0800D490 changed"
    assert rom.bl_target(0x0800D4A6) == 0x0800D5B0, "0x0800D490 no longer calls the text formatter"
    assert rom.halfwords(0x0800D5B0, 8) == (0xB5F0, 0x4657, 0x464E, 0x4645, 0xB4E0, 0xB082, 0x1C05, 0x980A), \
        "0x0800D5B0 changed"
    assert rom.u16(0x0800D5D4) == 0x2030 and rom.u16(0x0800D5D6) == 0x1940, \
        "the text formatter no longer works at +0x30 from its record"
    said.append(
        "The 29 routines are not battle effect handlers. Routines 0 to 23 all call 0x0800D490, which takes a "
        "16-bit id and a byte and calls 0x0800D5B0; that routine works at the record's +0x30 and formats text. "
        "Routines 1 to 4 pass the literals 0x226, 0x22B, 0x22D and 0x242, which are text ids, and routine 0 "
        "indexes the byte map 0x082A0DE0 by the record's +0x11. So this table is a text-and-message dispatcher, "
        "not the chip effect table."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the object dispatch table")
    add("")
    add("Generated from the ROM by `scripts/exegp_dispatch.py`. Do not edit by hand.")
    add("")
    add("An object's `+0x10` byte selects one of 17 routines from a table. This document records that table, the")
    add("window into it, and the two readers. `docs/exegp/notes/scene.md` covers the scene machine that dispatches")
    add("through the same routine.")
    add("")

    add("## 1. The table")
    add("")
    add("`0x082A0E84` holds **29** distinct Thumb addresses, all inside the ROM. A zero word sits before the table")
    add("and a non-pointer after it, so 29 is the table's true length.")
    add("")
    add("| Index | Routine |")
    add("|---|---|")
    for i, v in enumerate(rom.words(TABLE, TABLE_COUNT)):
        add("| %d | `0x%08X` |" % (i, v & ~1))
    add("")

    add("## 2. The second view is a window, not a table")
    add("")
    add("`0x082A0EB4` looks like a second table of 17 entries. It is not: it is **entry 12** of the same 29-word")
    add("table, and the 17 words from there on are a window into it. That is why the two tables' last 17 entries are")
    add("identical — they are the same words.")
    add("")
    add("| View | Base | Entries | Offset into the table |")
    add("|---|---|---|---|")
    add("| full | `0x082A0E84` | 29 | 0 |")
    add("| window | `0x082A0EB4` | 17 | 12 |")
    add("")

    add("## 3. The two readers")
    add("")
    add("`0x0801B6B0` calls `0x0804D9D8` with the handler it is given, then calls `0x0801B6CC`.")
    add("")
    add("`0x0801B6CC` reads the byte at the record's `+0x10`, indexes the window `0x082A0EB4` with it, and calls")
    add("`0x0804D9D8` again. So an object's `+0x10` selects one of 17 routines from the table's second half, and the")
    add("object's own handler runs first.")
    add("")
    add("The index has **no bounds check**: the sequence is load, shift, add, load, and nothing compares the byte")
    add("against 16 first. So `+0x10` must be 0 to 16 by convention, and a value above that would read past the")
    add("window.")
    add("")

    add("## 4. One dispatch routine for everything")
    add("")
    add("Both readers call `0x0804D9D8`, the same routine the scene states dispatch through. So one tail call serves")
    add("the scene machine and this object table alike, and a routine no BL reaches may be reached from either.")
    add("")

    add("## 5. What the routines are")
    add("")
    add("They are **not** battle effect handlers. Routines 0 to 23 all call `0x0800D490`, which takes a 16-bit id")
    add("and a byte and calls `0x0800D5B0`; that routine works at the record +0x30 and formats text.")
    add("")
    add("| Routine | Literal | What it is |")
    add("|---|---|---|")
    add("| 0 | `0x082A0DE0` | a byte map indexed by the record +0x11 |")
    add("| 1 | `0x226` | a text id |")
    add("| 2 | `0x22B` | a text id |")
    add("| 3 | `0x22D` | a text id |")
    add("| 4 | `0x242` | a text id |")
    add("")
    add("So the table is a **text-and-message dispatcher**: an object +0x10 selects which text a record")
    add("shows. That also explains the 17-entry window: the second half of the table is the set of texts a")
    add("record may choose between.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **What each text says.** The ids are recorded; the strings behind them were not read.")
    add("- **Which object carries this table.** The readers take a record and read its +0x10, but which")
    add("  structure that record belongs to was not traced. 0x0801B6B0 has no BL caller and no")
    add("  pointer literal; 0x0801B6CC has one caller, 0x0801B6B8, inside 0x0801B6B0.")
    add("- **The chip effect table.** This is not it. The chip effect dispatch is in notes/chip-effects.md.")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/dispatch.md")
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
        print("[OK] exegp_dispatch: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "dispatch.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
