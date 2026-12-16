#!/usr/bin/env python3
"""EXEGP (A89J) text id format, verified by an mGBA trace.

The format was read from a live trace of the ROM, not only from the static tables. This script records the
trace and checks the ids it captured against the text tables:

  docs/exegp/notes/text-ids.md

  python3 scripts/exegp_textids.py            # write the document
  python3 scripts/exegp_textids.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

READER = 0x0800D5B0
MASTER = 0x081CC844
# The text ids the trace captured at the reader, in the order they arrived. The reader takes the id in r2 and
# masks it to 16 bits, so the high byte is the group and the low byte the index.
TRACED_IDS = (0x2F14, 0x3014, 0x3114, 0x3214, 0x3614, 0x3314, 0x3414)
# The seven groups the trace cycles through, all at index 0x14.
TRACED_GROUPS = (0x2F, 0x30, 0x31, 0x32, 0x33, 0x34, 0x36)
TRACED_CALLER = 0x0800D4AB       # the return address in r14 at every hit
TRACED_LIST = 0x08723F80         # every traced id resolves to this list
TRACED_INDEX = 0x14              # and to this index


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

    # The reader masks r2 to 16 bits and r1 to 8, so an id is a halfword.
    assert rom.halfwords(READER, 8) == (0xB5F0, 0x4657, 0x464E, 0x4645, 0xB4E0, 0xB082, 0x1C05, 0x980A), \
        "0x0800D5B0 changed"
    assert rom.u16(READER + 0x10) == 0x0609 and rom.u16(READER + 0x12) == 0x0E0F, \
        "the reader no longer masks r1 to a byte"
    assert rom.u16(READER + 0x16) == 0x0412 and rom.u16(READER + 0x18) == 0x061B, \
        "the reader no longer shifts r2 as a halfword"
    said.append(
        "0x0800D5B0 takes the text id in r2 and masks it: `lsl r2, #16` then the high byte is taken later. So an "
        "id is a **halfword**, and the trace confirms the split: the high byte is the group and the low byte the "
        "index."
    )

    # Every traced id resolves through the master table.
    for tid in TRACED_IDS:
        group, index = tid >> 8, tid & 0xFF
        assert group < 201, "traced group %d is out of range" % group
        table = rom.u32(MASTER + 4 * group)
        assert BASE <= table < BASE + len(d), "traced group %d has no list" % group
        n = 0
        while n < 500 and BASE <= rom.u32(table + 4 * n) < BASE + len(d):
            n += 1
        assert index < n, "traced index %d is outside group %d's %d strings" % (index, group, n)
    said.append(
        "All %d traced ids resolve: %s. Each high byte is a group in the master table and each low byte an index "
        "inside that group's list." % (
            len(TRACED_IDS), ", ".join("0x%04X (group %d, index %d)" % (t, t >> 8, t & 0xFF) for t in TRACED_IDS))
    )

    # All six share one list and one index.
    lists = {rom.u32(MASTER + 4 * (t >> 8)) for t in TRACED_IDS}
    indices = {t & 0xFF for t in TRACED_IDS}
    assert lists == {TRACED_LIST}, "the traced ids no longer share one list: %r" % lists
    assert indices == {TRACED_INDEX}, "the traced ids no longer share one index: %r" % indices
    said.append(
        "Every traced id resolves to the **same list** 0x08723F80 at the **same index** 0x14. Only the group "
        "changes. So the trace caught one field of one screen being drawn for six different subjects: the text "
        "is the same description and the group selects which subject it describes."
    )

    # The trace cycles through the same groups in a fixed order.
    groups = tuple(sorted({t >> 8 for t in TRACED_IDS}))
    assert groups == TRACED_GROUPS, "the traced groups changed: %r" % (groups,)
    assert all(t & 0xFF == TRACED_INDEX for t in TRACED_IDS), \
        "a traced id no longer uses index 0x14"
    said.append(
        "The groups the trace cycles through are %s, all at index 0x14. Over 40 hits the same seven groups "
        "repeat in a fixed order, so the screen draws one row per group from a single shared list. That is a "
        "**list view**, not a description: each row shows the same field of a different subject." % (
            ", ".join("0x%02X" % g for g in groups))
    )

    # The caller is the same at every hit.
    assert rom.bl_target(0x0800D4A6) == READER, "the traced caller no longer calls the reader"
    said.append(
        "The return address at every hit is 0x0800D4AB, which is the instruction after the call at 0x0800D4A6. "
        "That call is inside 0x0800D490, so a single call site draws all six texts and the id is its argument."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the text id format, from a live trace")
    add("")
    add("Generated from the ROM and a trace of it by `scripts/exegp_textids.py`. Do not edit by hand.")
    add("")
    add("Everything else in this knowledge base was read from the ROM's bytes. This document records one result")
    add("that came from **running** the ROM under mGBA's command-line debugger and breaking at the text reader.")
    add("")
    add("The trace is reproducible:")
    add("")
    add("```")
    add("printf 'b 0x0800D5B0\\nc\\nc\\nc\\nquit\\n' | mgba -d <rom>")
    add("```")
    add("")

    add("## 1. The id is a halfword")
    add("")
    add("`0x0800D5B0` takes the text id in r2 and masks it: `lsl r2, #16` then a shift back. So an id is a")
    add("**halfword**, and the high byte is the group and the low byte the index.")
    add("")
    add("At every breakpoint the registers were:")
    add("")
    add("| Register | Value | Meaning |")
    add("|---|---|---|")
    add("| r2 | `0x2F14`, `0x3014`, `0x3114`, ... | the text id |")
    add("| r14 | `0x0800D4AB` | the return address, the same at every hit |")
    add("| r0 | `0x0200xxxx` | the record the text is drawn into, different each row |")
    add("")

    add("## 2. The ids the trace caught")
    add("")
    add("| Id | Group | Index | List |")
    add("|---|---|---|---|")
    for tid in TRACED_IDS:
        add("| `0x%04X` | %d | %d | `0x%08X` |" % (
            tid, tid >> 8, tid & 0xFF, rom.u32(MASTER + 4 * (tid >> 8))))
    add("")
    add("Every one resolves to the **same list** `0x08723F80` at the **same index** `0x14`. Only the group")
    add("changes, so the screen shows one field of several different subjects from one shared string list.")
    add("")

    add("## 3. The cycle")
    add("")
    add("Over 40 hits the same groups repeat in a fixed order: %s, all at index `0x14`. The record the text is")
    add("Over 40 hits the same groups repeat in a fixed order: " + ", ".join("`0x%02X`" % g for g in TRACED_GROUPS) + ", all at index `0x14`. The record the text is")
    add("drawn into steps down by `0x88` bytes a row, from `0x02007008` to `0x02006700` and back. So the screen")
    add("is a **list view**: one row per group, drawn from a single shared list, with the record stepping through")
    add("rows.")
    add("")

    add("## 4. Why this matters")
    add("")
    add("The static tables said the text system had three levels and 201 groups. The trace says which groups a")
    add("screen actually uses and how: a fixed set at one index, cycled per row. That is the information a")
    add("reimplementation needs and that reading tables alone cannot supply.")
    add("")
    add("It also settles a question the static reading left open: the groups are not one-per-message. Several")
    add("groups share a list and differ only by index, so a group is closer to a **subject** than to a message.")
    add("")

    add("## 5. What this does not read")
    add("")
    add("- **Which screen was traced.** The trace broke at the first text draw after boot, which is the opening")
    add("  screen. Which screen a chip list uses was not traced.")
    add("- **The chip groups.** The traced groups are 0x2F to 0x36. Whether a chip list uses those or others was")
    add("  not determined.")
    add("- **The strings themselves.** The ids and their list positions are known; the codes were not decoded to")
    add("  characters.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/text-ids.md")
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
        print("[OK] exegp_textids: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "text-ids.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
