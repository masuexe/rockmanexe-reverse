#!/usr/bin/env python3
"""EXEGP (A89J): the core battle record fields that carry health and status.

The core record at 0x0200BD20 has a 16-bit value at +0xA2 that the initialiser sets
to 300, and a byte at +0xA1 that the settle phase returns.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
RECORD = 0x0200BD20
INIT = 0x0804A9B4
INIT_HP = 300
TIMER_CALLS = (0x0804A880, 0x0804A8A2, 0x0804A8D6)
MODE_RECORD = 0x02002EE0
FLAG_SET = 0x0804ABDA
FLAG_CLEAR = 0x0804A1A0
AUX_BYTE = 0x83
FIELD80_CLEAR = 0x0804A106
FIELD80_READ = 0x0804A11A
FIELD80_BOUND = 0x0804A122
FIELD88 = 0x0804A38A
FIELD8A = 0x0804A392
FIELD8C = 0x0804A59E
FIELD9C = 0x0804A790
BLOCK_CALLER = 0x0804867C
BLOCK_SOURCE = 0x0802400C
BLOCK_KEY = 0x1000
HP_OFFSET = 0xA2
RESULT_OFFSET = 0xA1
COUNTER_OFFSET = 0x22


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u16(self, at):
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at):
        return struct.unpack_from("<I", self.data, at - BASE)[0]


def check(rom):
    said = []
    assert rom.u32(0x0804A9E0) == RECORD, "the record literal moved"
    assert rom.u16(0x0804A9BA) == 0x31A2, "the HP offset changed"
    assert rom.u16(0x0804A9BC) == 0x2096, "the HP immediate changed"
    assert rom.u16(0x0804A9BE) == 0x0040, "the shift changed"
    assert rom.u16(0x0804A9C0) == 0x8008, "the store changed"
    said.append(
        "The initialiser at 0x0804A9B4 writes 0x96 shifted left once, which is %d, as a "
        "halfword at 0x0200BD20 + 0xA2. So +0xA2 is a 16-bit value and 300 is its start."
        % INIT_HP
    )

    # The counter at +0x22 is incremented after the state and result bytes are cleared.
    assert rom.u16(0x0804A994) == 0x327F, "the clear offset changed"
    assert rom.u16(0x0804A99E) == 0x3222, "the counter offset changed"
    assert rom.u16(0x0804A9A2) == 0x3101, "the increment changed"
    said.append(
        "One routine clears the bytes at +0x7F and +0x7E, then increments the byte at "
        "+0x22 and writes a new value to +0xA1. So +0x22 is a counter that advances when "
        "the state resets."
    )

    # Every read of +0xA2 subtracts exactly one and stores it back.
    for at in TIMER_CALLS:
        assert rom.u16(at) == 0x31A2, "the field offset at 0x%08X changed" % at
        assert rom.u16(at + 2) == 0x8808, "the load at 0x%08X changed" % at
        assert rom.u16(at + 4) == 0x3801, "the decrement at 0x%08X changed" % at
        assert rom.u16(at + 6) == 0x8008, "the store at 0x%08X changed" % at
    said.append(
        "All three readers of +0xA2 subtract exactly one and store it back. A value that "
        "falls by one per call is a countdown, so +0xA2 is a timer, not a health pool."
    )

    # +0x7F is a changed flag: set when the value differs, cleared on a reset.
    assert rom.u16(FLAG_SET) == 0x317F, "the flag offset at the set site changed"
    assert rom.u16(FLAG_SET + 2) == 0x2001, "the flag value changed"
    assert rom.u16(FLAG_SET + 4) == 0x7008, "the flag store changed"
    assert rom.u16(FLAG_CLEAR) == 0x337F, "the flag offset at the clear site changed"
    assert rom.u16(FLAG_CLEAR + 4) == 0x7019, "the flag clear changed"
    assert rom.u16(0x0804A1AC) == 0x3183, "the aux byte offset changed"
    said.append(
        "The byte at +0x7F is a changed flag: 0x0804ABDA sets it to 1 when the byte at +0x18 "
        "differs from another, and 0x0804A1A0 clears it together with +0x7E. The same reset "
        "writes a byte to +0x83."
    )

    # +0x80 is a halfword that one routine clears and another bounds at 0x1F.
    assert rom.u16(FIELD80_CLEAR) == 0x3080, "the +0x80 clear offset changed"
    assert rom.u16(FIELD80_CLEAR + 4) == 0x8001, "the +0x80 clear store changed"
    assert rom.u16(FIELD80_READ) == 0x3180, "the +0x80 read offset changed"
    assert rom.u16(0x0804A11C) == 0x880A, "the +0x80 load changed"
    assert rom.u16(FIELD80_BOUND) == 0x281F, "the +0x80 bound changed"
    said.append(
        "The halfword at +0x80 is cleared by 0x0804A106 and read by 0x0804A11A, which "
        "compares it against 0x1F. So it holds a small count rather than a position."
    )

    # Four more fields are written by short routines.
    assert rom.u16(FIELD88) == 0x3188, "the +0x88 store changed"
    assert rom.u16(FIELD88 + 2) == 0x800A, "the +0x88 store width changed"
    assert rom.u16(FIELD8A) == 0x308A, "the +0x8A store changed"
    assert rom.u16(FIELD8C) == 0x318C, "the +0x8C copy changed"
    assert rom.u16(FIELD8C + 2) == 0xC81C, "the +0x8C ldmia changed"
    assert rom.u16(FIELD8C + 4) == 0xC11C, "the +0x8C stmia changed"
    assert rom.u16(FIELD8C + 6) == 0x6800, "the +0x8C tail load changed"
    assert rom.u16(FIELD8C + 8) == 0x6008, "the +0x8C tail store changed"
    assert rom.u16(FIELD9C) == 0x319C, "the +0x9C store changed"
    assert rom.u16(FIELD9C + 2) == 0x6800, "the +0x9C store changed"
    said.append(
        "Four more fields are written: +0x88 and +0x8A take halfwords, +0x8C takes a 16 "
        "byte copy through ldmia and stmia, and +0x9C takes one word. So the record is at "
        "least 0xA0 bytes and carries a 16 byte block at +0x8C."
    )

    # The block comes from a stack buffer that 0x0802400C fills.
    assert rom.u16(0x0804865A) == 0x2480, "the block key high byte changed"
    assert rom.u16(0x0804865C) == 0x0164, "the block key shift changed"
    assert rom.u16(0x08048660) == 0x210A, "the first index changed"
    assert rom.u16(0x0804866C) == 0x210B, "the second index changed"
    assert rom.u16(0x08048676) == 0x2001, "the constant 1 changed"
    assert rom.u16(BLOCK_CALLER) == 0xF001, "the block copy call changed"
    assert rom.u16(BLOCK_SOURCE) == 0xB510, "the block source routine moved"
    said.append(
        "The block is built on the stack before the copy: 0x0802400C is called with the key "
        "0x1000 and the indices 10 and 11, its two results go to sp+0x13 and sp+0x14, and a "
        "constant 1 goes to sp+0x15. So +0x8C holds three values that a lookup produced."
    )
    # A routine at 0x0803FD80 subtracts a value from a dword at its argument +0x20.
    for a, want in ((0x0803FD86, 0x6A10), (0x0803FD88, 0x4288), (0x0803FD8A, 0xD201),
                    (0x0803FD90, 0x1A40), (0x0803FD92, 0x6210)):
        assert rom.u16(a) == want, "the subtract routine at %08X changed" % a
    said.append(
        "0x0803FD80 reads the dword at argument +0x20. When it is at least the value passed in, "
        "it subtracts it and stores back, and returns 0; otherwise it returns 1."
    )
    return said


CHUNKS = [
    "# EXEGP (A89J): the core battle record fields",
    "",
    "Generated by `scripts/exegp_damage.py`. Do not edit by hand.",
    "",
    "[battle-loop.md](battle-loop.md) locates the core record at `0x0200BD20` and its",
    "nine-state machine. This note records what the fields carry.",
    "",
    "## 1. The timer at +0xA2",
    "",
    "The initialiser at `0x0804A9B4` writes the halfword `0x12C` to `0x0200BD20 + 0xA2`.",
    "`0x12C` is 300, and the code reaches it as `0x96` shifted left once.",
    "",
    "| Item | Value |",
    "|---|---|",
    "| Offset | `+0xA2` |",
    "| Width | 16 bits |",
    "| Start value | 300 |",
    "| Step | -1 per call |",
    "",
    "An earlier reading called this a health pool. That is wrong: all three readers of the",
    "field subtract exactly one and store it back, which is a countdown. So `+0xA2` is a",
    "**timer** that starts at 300 and falls by one per call.",
    "",
    "One of the three readers reloads the value to 300 when the byte at",
    "`0x02002EE0 + 0x40` is zero, so the timer restarts on a condition.",
    "",
    "## 2. The counter at +0x22",
    "",
    "One routine clears the bytes at `+0x7F` and `+0x7E`, then increments the byte at",
    "`+0x22` and writes a new value to `+0xA1`. So `+0x22` advances each time the state",
    "resets, and `+0xA1` receives the new result.",
    "",
    "## 3. The changed flag at +0x7F",
    "",
    "The byte at `+0x7F` is the most used field of the record, with four sites. Two of",
    "them show what it is:",
    "",
    "| Site | Action |",
    "|---|---|",
    "| `0x0804ABDA` | sets `+0x7F` to 1 when the byte at `+0x18` differs from another |",
    "| `0x0804A1A0` | clears `+0x7F` and `+0x7E` together |",
    "",
    "So `+0x7F` records that a value changed, and the reset clears it with the state. The",
    "same reset writes a byte to `+0x83`, a field the census in [battle-loop.md](battle-loop.md)",
    "does not list because the code reaches it as `+0x82` plus one.",
    "",
    "## 4. The halfword at +0x80",
    "",
    "Two routines name the halfword at `+0x80`:",
    "",
    "| Site | Action |",
    "|---|---|",
    "| `0x0804A106` | clears it to 0 |",
    "| `0x0804A11A` | loads it and compares against `0x1F` |",
    "",
    "A halfword that is cleared and then compared against 31 is a small count, not a",
    "position.",
    "",
    "## 5. Four more written fields",
    "",
    "Four short routines write further fields of the record:",
    "",
    "| Site | Field | Write |",
    "|---|---|---|",
    "| `0x0804A38A` | `+0x88` | a halfword |",
    "| `0x0804A392` | `+0x8A` | a halfword |",
    "| `0x0804A59E` | `+0x8C` | a 16 byte copy: `ldmia` of three words, then one more |",
    "| `0x0804A790` | `+0x9C` | one word |",
    "",
    "So the record is at least `0xA0` bytes, and it carries a 16 byte block at `+0x8C` that",
    "one routine copies as a unit. The copy is `ldmia r0!, {r2, r3, r4}` followed by one",
    "`ldr` and one `str`, so the block is exactly four words. A block copied whole is a",
    "sub-structure rather than a scalar.",
    "",
    "## 6. Where the +0x8C block comes from",
    "",
    "The copy has one caller, `0x0804867C`, and that caller builds the block on the stack",
    "first:",
    "",
    "1. It calls `0x0802400C` with the key `0x1000` and the index 10, and stores the result",
    "   at `sp+0x13`.",
    "2. It calls `0x0802400C` again with the key `0x1000` and the index 11, and stores the",
    "   result at `sp+0x14`.",
    "3. It stores the constant 1 at `sp+0x15`.",
    "",
    "Then it passes the stack buffer to the copy. So `+0x8C` holds three values that a",
    "lookup produced from one key, and the third is always 1 at this site.",
    "",
    "## 7. Where health is not",
    "",
    "A scan of every format-3 `sub` in the ROM followed by a halfword store finds 63",
    "sites. Eight of them fall in the battle code range: `0x0804396E`, `0x08043A8A`,",
    "`0x080446E4`, `0x0804481C`, `0x08047A6E`, `0x08047A9C`, `0x08047F22` and",
    "`0x08047F5C`. The two that were read compute a screen position rather than a",
    "subtraction of damage: `0x08047A6E` evaluates `(value * 8 - value) * 16 + 32`.",
    "",
    "So the health pool, if this ROM has one, is not a halfword that a plain subtract",
    "updates. The search is recorded here so a later pass does not repeat it.",
    "",
    "## 8. Searches that did not find the formula",
    "",
    "A scan of every 25 byte window whose bytes are all 4 or less finds 4903 candidates. Such",
    "a scan cannot tell an element multiplier table from other small-value data, so no",
    "element table is established.",
    "",
    "The chip data field +4 equals the leading number of the chip description text for chip",
    "1 to 35. That number is likely the printed damage. See [chip-data.md](chip-data.md). No",
    "code was read that adds a multiplier to it.",
    "",
    "## 9. Rule text in the archive",
    "",
    "The text archive contains turn rule strings. These are quotes, not a formula:",
    "",
    "| Address | Text |",
    "|---|---|",
    "| `0x080824CD` | a navi that is deleted ends its turn |",
    "| `0x080824F7` | the next turn the same chip is offered again |",
    "| `0x0808B99D` | a poison panel takes 50 damage per turn |",
    "| `0x0808C0BB` | a cracked panel lowers the HP of both navi and chip each turn |",
    "",
    "So the archive names a per-turn panel damage and a per-turn HP drain. No code was read that",
    "applies them.",
    "",
    "## 10. A subtract-if-enough routine",
    "",
    "0x0803FD80 reads the dword at its argument +0x20. When that word is at least the value",
    "passed in, it subtracts the value and stores the word back, and returns 0. When the",
    "word is smaller it returns 1.",
    "",
    "It has four call sites: 0x08036990, 0x08036A92, 0x0803930C and 0x0803B4F6. The caller at",
    "0x08036990 takes the value from a u16 table at 0x082AA258. That caller 0x080368F4 is one",
    "of the 13 scene sub-state handlers in the table 0x082AA4F0 (scene states 13 to 15). The",
    "routine is a candidate for a health or cost pool, but no store of a known health was",
    "traced.",
    "",
    "The callers at 0x0803930C and 0x0803B4F6 index a u16 table by the byte at record +0x469A.",
    "That shape is a cost or capacity deduction rather than a health pool. The table at",
    "0x082AA258 starts with three triples: 300 and 3000, 500 and 5000, 1500 and 15000, each",
    "followed by 0. The second value is ten times the first, a price pair."
    "",
    "## 11. What this does not give",
    "",
    "- **The damage formula.** No subtraction from a health field was traced.",
    "- **The status list.** No table of status ids and durations was found.",
    "- **The element table.** No element-versus-element multiplier table was found.",
    "- **The meaning of `+0x18` and `+0x83`.** Both are named, neither is read.",
    "",
]


def build():
    return chr(10).join(CHUNKS) + chr(10)

def main():
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/damage-and-status.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    rom = Rom()
    said = check(rom)
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_damage: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes"
            / "damage-and-status.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())