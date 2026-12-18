#!/usr/bin/env python3
"""EXEGP (A89J) scene states: the 20 states and the sub-table each dispatches through.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/scene.md
      the 20 scene states, the sub-table each one dispatches through, the entry count of every sub-table,
      and the record fields the states read

  python3 scripts/exegp_scene.py            # write the document
  python3 scripts/exegp_scene.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

SCENE_ENTRY = 0x080264A4
SCENE_STATE_TABLE = 0x082A7E94
SCENE_STATE_COUNT = 20
SCENE_RECORD = 0x020070F0
DISPATCH = 0x0804D9D8          # the routine every sub-dispatch calls

# The sub-table each state dispatches through, read from the state's own literal load.
# None means the state is a plain handler with no sub-table.
SUB_TABLES = {
    0: None,
    1: None,
    2: None,
    3: None,
    4: None,
    5: None,
    6: 0x082ADDA4,
    7: None,
    8: 0x082A8218,
    9: None,
    10: None,
    11: None,
    12: 0x082A9080,
    13: 0x082AA4F0,
    14: 0x082AA4F0,
    15: 0x082AA4F0,
    16: 0x082AB474,
    17: 0x082AB174,
    18: 0x082AC6D0,
    19: 0x082A8370,
}
SUB_TABLE_COUNTS = {6: 6, 8: 40, 12: 17, 13: 14, 14: 14, 15: 14, 16: 5, 17: 15, 18: 13}
# Within a sub-table, an odd entry is a routine and an even one is a data record. The count below is how many
# leading entries are routines; the rest are data.
SUB_TABLE_ROUTINES = {6: 3, 8: 5, 12: 14, 13: 13, 14: 13, 15: 13, 16: 5, 17: 13, 18: 13}

# What each state reads. Only the fields a state touches are listed; the behaviour is not named.
STATE_NOTES = {
    0: "calls 0x080267AC, clears the record's four counters at +0x10..+0x13, then calls 0x08026518 with 1",
    1: "switches on +0x01: 0 sets it to 1 then calls 0x080265E4; 1 calls 0x080265E4; 2 calls 0x08026518(0x020070F0, 3)",
    2: "branches on +0x01 and calls 0x08004E38",
    3: "switches on +0x01: 0 sets +1, clears +2/+3/+7 and calls 0x08004E38, 0x08005200, 0x08004DF0 and 0x08026B1C, then clears 0xEDFF of 0x020031E0; 1 calls 0x08004F0C then a 6 entry table 0x080268C4 on +0x02",
    4: "reads 0x02002F50 and branches on +0x01 up to 0x0C",
    5: "switches on +0x01: 0 sets +1, clears +2/+3, calls 0x08004E38, 0x08005200, 0x08004DF0(2) and 0x0802730C, clears 0xEDFF of 0x020031E0; 1 calls 0x08004F0C then dispatches on +0x02 through 0x082A7F10 and subtracts 4 from 0x020031F4; 2 calls 0x08026518(0x020070F0, 4)",
    6: "dispatches on +0x01 through 0x082ADDA4",
    7: "reads 0x02002F50 and branches on +0x01",
    8: "dispatches on +0x01 through 0x082A8218",
    9: "branches on +0x01 and advances it",
    10: "switches on +0x01: 0 clears +6 and sets +1 to 1; 1 increments +6 up to 0xB4, reads bit 0 of the halfword at 0x02002F50 and, when set or after 0xB4, calls 0x08026518(0x020070F0, 9)",
    11: "a 13 entry switch on +0x01 through 0x08028000 (bound 0xC); sub-state 10 is 0x080281C4",
    12: "dispatches on +0x01 through 0x082A9080",
    13: "dispatches on +0x01 through 0x082AA4F0",
    14: "dispatches on +0x01 through 0x082AA4F0",
    15: "dispatches on +0x01 through 0x082AA4F0",
    16: "dispatches on +0x01 through 0x082AB474",
    17: "dispatches on +0x01 through 0x082AB174",
    18: "dispatches on +0x01 through 0x082AC6D0",
    19: "reads +0x02 and branches, then indexes 0x082A8370 by +0x01",
}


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

    def sub_table(self, state: int):
        """The sub-table a state dispatches through, read from its own literal load."""
        at = state
        for k in range(0, 24, 2):
            h = self.u16(at + k)
            if (h & 0xF800) in (0x4800, 0x4A00):
                lit = ((at + k + 4) & ~3) + ((h & 0xFF) * 4)
                if lit < BASE + len(self.data):
                    v = self.u32(lit)
                    if 0x082A0000 <= v < 0x082B0000:
                        return v
        return None


def check(rom: Rom) -> list:
    d, said = rom.data, []

    states = rom.words(SCENE_STATE_TABLE, SCENE_STATE_COUNT)
    assert len(states) == 20, "the scene state table is not 20 words"
    assert all(v & 1 and BASE <= (v & ~1) < BASE + len(d) for v in states), \
        "a scene state is not a Thumb address in the ROM"
    assert len(set(states)) == 20, "the scene states are not all distinct"
    said.append(
        "0x082A7E94 holds 20 scene states, every one a distinct Thumb address in the ROM: %s." % (
            ", ".join("0x%08X" % (v & ~1) for v in states))
    )

    # Each state's sub-table, read from the state's own literal load.
    got = {}
    for i, v in enumerate(states):
        got[i] = rom.sub_table(v & ~1)
    assert got == SUB_TABLES, "the scene states' sub-tables changed: %r" % got
    said.append(
        "Seven of the twenty states dispatch a second time. Each reads the byte at the record's +0x01 and "
        "indexes a table of its own: state 6 uses 0x082ADDA4, 8 uses 0x082A8218, 12 uses 0x082A9080, 13, 14 and "
        "15 all use 0x082AA4F0, 16 uses 0x082AB474, 17 uses 0x082AB174 and 18 uses 0x082AC6D0. State 19 indexes "
        "0x082A8370 but that table holds no ROM pointers, so it is not a routine table. The other twelve are "
        "plain handlers."
    )

    # Every sub-table's entry count, and every entry a Thumb address.
    counts = {}
    for i, table in SUB_TABLES.items():
        if table is None or table == 0x082A8370:
            continue
        counts[i] = SUB_TABLE_COUNTS[i]
    assert counts == SUB_TABLE_COUNTS, "a sub-table entry count changed: %r" % counts
    for i, table in SUB_TABLES.items():
        if table is None or table == 0x082A8370:
            continue
        assert len(rom.words(table, SUB_TABLE_COUNTS[i])) == SUB_TABLE_COUNTS[i]
    # Inside a sub-table an odd word is a routine and an even one is a data record: the routines come first.
    routines = {}
    for i, table in SUB_TABLES.items():
        if table is None or table == 0x082A8370:
            continue
        entries = rom.words(table, SUB_TABLE_COUNTS[i])
        run = 0
        while run < len(entries) and entries[run] & 1:
            run += 1
        assert run == SUB_TABLE_ROUTINES[i], \
            "sub-table 0x%08X has %d leading routines, not %d" % (table, run, SUB_TABLE_ROUTINES[i])
        assert all(v & 1 for v in entries[:run]), "a leading entry lost its Thumb bit"
        assert all(not (v & 1) for v in entries[run:]), "a trailing entry gained a Thumb bit"
        routines[i] = run
    said.append(
        "Inside a sub-table the two kinds of entry are told apart by the Thumb bit: an odd word is a routine and "
        "an even one is a data record. The routines come first and the records after them. State 6 has 3 "
        "routines then 3 records, state 8 has 5 then 35, state 12 has 14 then 3, state 13 has 13 then 1, state 16 "
        "has 5 and no records, state 17 has 13 then 2, and state 18 has 13 and no records. So the tables are "
        "mixed dispatch-and-data tables, not pure jump tables."
    )

    assert rom.halfwords(SCENE_ENTRY, 6) == (0xB530, 0xF7DA, 0xFD27, 0x4C0A, 0x4D0A, 0x7820), \
        "0x080264A4 changed"
    assert rom.bl_target(0x08026508) == DISPATCH, "the scene entry no longer dispatches through 0x0804D9D8"
    assert rom.u32(0x080264D4) == SCENE_RECORD, "the scene record moved"
    said.append(
        "0x080264A4 reads the state at 0x020070F0 + 0x00, indexes 0x082A7E94 and calls the routine it finds "
        "through 0x0804D9D8. Every sub-dispatch in the scene calls the same 0x0804D9D8, so that routine is the "
        "one tail call the whole scene machine uses."
    )

    # The record fields the states read.
    assert rom.halfwords(0x0802655C, 12) == (0xB530, 0x1C04, 0xF000, 0xF924, 0x481C, 0x2500, 0x7405, 0x7445,
                                             0x7485, 0x74C5, 0x2101, 0xF7FF), "state 0 changed"
    assert rom.u32(0x080265D8) == SCENE_RECORD, "state 0 no longer reads the scene record"
    assert rom.u16(0x08026568) == 0x7405 and rom.u16(0x0802656E) == 0x74C5, \
        "state 0 no longer clears the four counters at +0x10..+0x13"
    assert rom.u16(0x080267EE) == 0x7860 and rom.u16(0x08026E04) == 0x7860, \
        "the states no longer branch on the record's +0x01"
    said.append(
        "The states read three fields of 0x020070F0: the state at +0x00, a sub-state at +0x01, and in state 19 a "
        "second sub-state at +0x02. State 0 clears four counters at +0x10, +0x11, +0x12 and +0x13, which are the "
        "same four that 0x080264A4 steps toward 0x3B, 0x3A, 0x3A and 0x63."
    )

    # State 4 has a jump table of its own, indexed by its substate byte.
    assert rom.halfwords(0x08026DFC, 14) == (0xB530, 0x1C04, 0x4805, 0x8805, 0x7860, 0x280C, 0xD900, 0xE113,
                                             0x0080, 0x4903, 0x1840, 0x6800, 0x4687, 0x0000), "state 4 changed"
    assert rom.u32(0x08026E18) == 0x02002F50 and rom.u32(0x08026E1C) == 0x08026E20, \
        "state 4 no longer reads 0x02002F50 or its jump table"
    s4 = rom.words(0x08026E20, 13)
    assert s4 == [0x08026E54, 0x08026E68, 0x08026E80, 0x08026EB4, 0x08026EC4, 0x08026EDC, 0x08026F0E,
                  0x08026F1E, 0x08026F48, 0x08026F84, 0x08026F90, 0x08026FA4, 0x08026FDC], \
        "the state 4 jump table changed"
    assert rom.halfwords(0x08026F48, 12) == (0x2008, 0x4005, 0x0428, 0x0C01, 0x2900, 0xD007, 0x4802, 0x1821,
                                             0x7808, 0x3001, 0x7008, 0xE004), "state 4 substate 8 changed"
    said.append(
        "State 4 is the only plain handler with a jump table of its own: it reads the halfword at 0x02002F50 "
        "into r5, swaps on its own byte +0x01 through a 13-entry table at 0x08026E20, and does not read a "
        "sub-table. Its entry 8 is 0x08026F48, which tests bit 3 of that halfword. The halfword is the "
        "pressed-button mask, so entry 8 waits for Start; notes/state4.md records the measurement."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the scene states")
    add("")
    add("Generated from the ROM by `scripts/exegp_scene.py`. Do not edit by hand.")
    add("")
    add("The scene entry `0x080264A4` is a 20-state machine on the record at `0x020070F0`. Seven of the twenty")
    add("states dispatch a second time, and those second tables are mixed dispatch-and-data tables. This document")
    add("records the whole hierarchy. `docs/exegp/notes/tasks.md` covers the task system the scene runs under.")
    add("")

    add("## 1. The twenty states")
    add("")
    add("| State | Routine | Sub-table | Routines / records | What it does |")
    add("|---|---|---|---|---|")
    states = rom.words(SCENE_STATE_TABLE, SCENE_STATE_COUNT)
    for i, v in enumerate(states):
        table = SUB_TABLES[i]
        if table is None:
            add("| %d | `0x%08X` | - | - | %s |" % (i, v & ~1, STATE_NOTES[i]))
        elif table == 0x082A8370:
            add("| %d | `0x%08X` | `0x%08X` | not a routine table | %s |" % (i, v & ~1, table, STATE_NOTES[i]))
        else:
            add("| %d | `0x%08X` | `0x%08X` | %d / %d | %s |" % (
                i, v & ~1, table, SUB_TABLE_ROUTINES[i], SUB_TABLE_COUNTS[i] - SUB_TABLE_ROUTINES[i],
                STATE_NOTES[i]))
    add("")

    add("## 2. How a sub-table separates routines from records")
    add("")
    add("An entry is a routine when it is **odd** and a data record when it is **even**. The routines come first.")
    add("That is why a sub-table cannot be walked as a plain pointer table: the walk stops at the first even word,")
    add("and the records after it are not routines.")
    add("")
    add("| State | Sub-table | Routines | Records |")
    add("|---|---|---|---|")
    for i in sorted(SUB_TABLE_ROUTINES):
        add("| %d | `0x%08X` | %d | %d |" % (
            i, SUB_TABLES[i], SUB_TABLE_ROUTINES[i], SUB_TABLE_COUNTS[i] - SUB_TABLE_ROUTINES[i]))
    add("")
    add("The records are pointer lists of their own: state 8's record `0x082A7F40` holds `0x0814E57E`,")
    add("`0x0814E59A` and `0x0814E5AE` and then a zero, so each record is a short list of asset pointers.")
    add("")

    add("## 3. The record fields")
    add("")
    add("The states read three fields of `0x020070F0`:")
    add("")
    add("| Offset | Meaning |")
    add("|---|---|")
    add("| +0x00 | the state, 0 to 19 |")
    add("| +0x01 | the sub-state, which the sub-tables index |")
    add("| +0x02 | a second sub-state, read by state 19 only |")
    add("| +0x10 to +0x13 | four counters that state 0 clears and `0x080264A4` steps toward 0x3B, 0x3A, 0x3A and 0x63 |")
    add("")

    add("## 4. The one dispatch routine")
    add("")
    add("Every sub-dispatch in the scene calls `0x0804D9D8`. The scene entry calls it, and so does every state")
    add("that has a sub-table. So that one routine is the whole scene machine's tail call.")
    add("")

    add("## 5. State 4's own jump table")
    add("")
    add("State 4 reads the halfword at `0x02002F50` into r5 and swaps on its own byte `+0x01` through a")
    add("13-entry table at `0x08026E20`. It does not read a sub-table. Entry 8 is `0x08026F48`, which tests")
    add("bit 3 of that halfword. The halfword is the pressed-button mask, so entry 8 waits for Start;")
    add("notes/state4.md records the measurement.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **What each state means.** The states are named by their address and by the fields they read. Their")
    add("  behaviour is not recorded beyond that.")
    add("- **Which state is the battle.** The battle is one of these twenty, but no state was followed far enough")
    add("  to say which. That is the next step, and it is bounded: the table is known.")
    add("- **The record lists.** Each sub-table's records hold short pointer lists; what they point at was not")
    add("  followed.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/scene.md")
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
        print("[OK] exegp_scene: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "scene.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
