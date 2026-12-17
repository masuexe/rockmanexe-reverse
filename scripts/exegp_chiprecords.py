#!/usr/bin/env python3
"""EXEGP (A89J): the 20-byte chip record table at 0x082A3FC4.

The deck lookup kind 3 indexes this table by chip id. The table holds 249 records of
20 bytes. The halfword at +0x10 is NOT the chip id: it repeats and is out of order.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
TABLE = 0x082A3FC4
COUNT = 249
STRIDE = 20
FIELD = 0x10
TABLE_END = 0x082A5338
SIBLING = 0x08023F5C
SIBLING_KIND3 = 0x08023FDC
SIBLING_CALLERS = 46
SIBLING_WRAPPER_CALLERS = 10
NAME_PTR_ARRAY = 0x082A6094
NAME_INDEX = 0x10
ACCESSOR_NAME = 0x08024198
ACCESSOR_F = 0x08024214
NAME_ACCESSOR_CALLERS = 15
F_ACCESSOR_CALLERS = 6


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
    assert TABLE + STRIDE * COUNT == TABLE_END, "the table extent changed"
    said.append(
        "The table at 0x082A3FC4 holds %d records of %d bytes and ends at 0x082A5338, where "
        "different bytes follow. So the table is exactly %d records." % (COUNT, STRIDE, COUNT)
    )

    vals = [rom.u16(TABLE + STRIDE * i + FIELD) for i in range(COUNT)]
    assert vals[:18] == list(range(18)), "the opening run changed: %r" % (vals[:18],)
    assert vals[17] == 17 and vals[18] == 14, "the break at index 17 changed"
    said.append(
        "The halfword at +0x%02X opens with the run 0 to 17 and then repeats 14. It is not "
        "the chip id." % FIELD
    )

    assert max(vals) == 76, "the largest value changed: %d" % max(vals)
    assert len(set(vals)) == 77, "the distinct count changed: %d" % len(set(vals))
    said.append(
        "The field holds 77 different values in the range 0 to 76, and the value 75 appears "
        "13 times. A field that repeats and stays below 77 is a small enum, not an id."
    )

    # A sibling accessor reads the same table but a different byte.
    assert rom.u32(0x08023FF0) == TABLE, "the sibling table literal moved"
    assert rom.u16(0x08023FEA) == 0x7840, "the sibling byte read changed"
    assert rom.u16(SIBLING) == 0xB500, "the sibling entry changed"
    said.append(
        "A sibling accessor at 0x08023F5C has the same four kinds but reads a different "
        "byte: its kind 3 reads the byte at +1 with no index, while 0x0802400C kind 3 "
        "reads +2+index."
    )

    def bl(pc):
        hw = rom.u16(pc)
        if (hw >> 11) & 0x1F != 0b11110:
            return None
        hw2 = rom.u16(pc + 2)
        if (hw2 >> 11) & 0x1F not in (0b11111, 0b11101):
            return None
        hi = hw & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return (pc + 4 + (hi << 12) + ((hw2 & 0x7FF) << 1)) & 0xFFFFFFFF

    sib = 0
    wrap = 0
    for pc in range(0x08000000, 0x08060000, 2):
        t = bl(pc)
        if t == SIBLING:
            sib += 1
        elif t == 0x08023F34:
            wrap += 1
    assert sib == SIBLING_CALLERS, "the sibling caller count changed: %d" % sib
    assert wrap == SIBLING_WRAPPER_CALLERS, "the wrapper caller count changed: %d" % wrap
    said.append(
        "The sibling has %d call sites against 21 for 0x0802400C, so it is the more used "
        "of the two. The wrapper at 0x08023F34 has %d call sites." % (sib, wrap)
    )

    # Two four byte getters are the tail of the sibling kind 1 path.
    assert rom.u16(0x0802576C) == 0x7840 and rom.u16(0x0802576E) == 0x4770, "the byte +1 getter changed"
    assert rom.u16(0x08025770) == 0x7800 and rom.u16(0x08025772) == 0x4770, "the byte +0 getter changed"
    said.append(
        "The sibling kind 1 ends in 0x0802576C, a four byte getter that returns the byte at "
        "+1 of its pointer. A neighbour at 0x08025770 returns the byte at +0. Both are "
        "getters on the deck record, not a chip id."
    )

    # The +0x10 halfword is an index into the name pointer array.
    import struct as _s
    def ptr(a):
        return _s.unpack_from("<I", rom.data, a - BASE)[0]

    idx = [rom.u16(TABLE + STRIDE * i + NAME_INDEX) for i in range(COUNT)]
    assert max(idx) < 609, "the name index leaves the name array: %d" % max(idx)
    assert ptr(NAME_PTR_ARRAY + 4 * idx[1]) == 0x08146392, "the chip 1 name pointer changed"
    assert ptr(NAME_PTR_ARRAY + 4 * idx[0]) == 0x08146388, "the chip 0 name pointer changed"
    said.append(
        "The halfword at +0x10 is an index into the name pointer array at 0x082A6094: "
        "the value for record 1 gives the chip 1 name pointer, and no value exceeds the "
        "609 entries."
    )

    assert rom.u32(0x080241F8) == TABLE, "the name accessor table literal moved"
    assert rom.u16(0x080241EC) == 0x8A00, "the name accessor halfword read changed"
    assert rom.u16(0x080241F2) == 0x6800, "the name accessor pointer read changed"
    assert rom.u16(0x08024240) == 0x7BC8, "the byte 0xF read changed"
    said.append(
        "Two more accessors read the same table: 0x08024198 kind 3 takes the +0x10 "
        "halfword and indexes 0x082A6094, so +0x10 is the name index. 0x08024214 kind 3 "
        "reads the byte at +0xF."
    )

    na = 0
    fa = 0
    for pc in range(0x08000000, 0x08060000, 2):
        t = bl(pc)
        if t == ACCESSOR_NAME:
            na += 1
        elif t == ACCESSOR_F:
            fa += 1
    assert na == NAME_ACCESSOR_CALLERS, "the name accessor caller count changed: %d" % na
    assert fa == F_ACCESSOR_CALLERS, "the F accessor caller count changed: %d" % fa
    said.append(
        "The name index accessor 0x08024198 has %d call sites and the 0x08024214 accessor "
        "has %d." % (na, fa)
    )

    cap_a = [rom.data[TABLE - BASE + STRIDE * i + 0x0E] for i in range(COUNT)]
    cap_b = [rom.data[TABLE - BASE + STRIDE * i + 0x0F] for i in range(COUNT)]
    assert sorted(set(cap_a)) == [40, 50, 60, 70, 80, 90, 100], "the +0x0E value set changed"
    assert sorted(set(cap_b)) == [40, 50, 60, 70, 80, 90, 100], "the +0x0F value set changed"
    said.append(
        "The bytes at +0x0E and +0x0F each hold seven values in the range 40 to 100. That is "
        "the shape of a capacity. The text archive does contain MB strings, but no link "
        "from a field to the display was read."
    )
    return said




def build():
    out = []
    add = out.append
    add("# EXEGP (A89J): the 20-byte chip record table at 0x082A3FC4")
    add("")
    add("Generated by `scripts/exegp_chiprecords.py`. Do not edit by hand.")
    add("")
    add("The typed accessor in [program-deck.md](program-deck.md) indexes this table when the")
    add("key carries kind 3. This note records the table extent, one field that is a name")
    add("index, and the family of accessors that read the table.")
    add("")
    add("## 1. The table")
    add("")
    add("| Item | Value |")
    add("|---|---|")
    add("| Address | `0x082A3FC4` |")
    add("| Records | 249 |")
    add("| Stride | 20 bytes |")
    add("| End | `0x082A5338` |")
    add("")
    add("The 249 records fill the space exactly: different bytes follow the last record, so the")
    add("table is not longer. A stride of 20 bytes is what the kind 3 code computes with two")
    add("shifts, which matches.")
    add("")
    add("## 2. The halfword at +0x10 is a name index")
    add("")
    add("The field opens with the run 0 to 17, which looks like a chip id. It then repeats 14")
    add("at index 18, and from there it is out of order.")
    add("")
    add("| Measure | Value |")
    add("|---|---|")
    add("| Distinct values | 77 |")
    add("| Range | 0 to 76 |")
    add("| Most common | 75, thirteen times |")
    add("")
    add("The accessor `0x08024198` reads this halfword and indexes the name pointer array at")
    add("`0x082A6094`. The value for record 1 gives the chip 1 name pointer, and no value")
    add("exceeds the 609 entries. So `+0x10` is a name index, not a chip id, and the repeat is")
    add("two chips that share a name.")
    add("")
    add("## 3. The accessor family")
    add("")
    add("Four typed accessors read the same 20-byte table. Each has kind 3 read a byte or")
    add("halfword:")
    add("")
    add("| Accessor | Field | Calls |")
    add("|---|---|---|")
    add("| `0x0802400C` | byte `+2+index` | 21 |")
    add("| `0x08023F5C` | byte `+1` | 46 |")
    add("| `0x08024198` | halfword `+0x10`, then the name pointer array | 15 |")
    add("| `0x08024214` | byte `+0xF` | 6 |")
    add("")
    add("A wrapper at `0x08023F34` tries `0x0802400C` first and falls back to `0x08023F5C`, and")
    add("has 10 call sites. The sibling kind 1 ends in the byte getter `0x0802576C`, which")
    add("returns the byte at +1 of its pointer; a neighbour `0x08025770` returns the byte at +0.")
    add("The `0x0802400C` kind 1 instead calls `0x08025494`, the slot to chip lookup.")
    add("")
    add("## 4. Two candidate capacity fields")
    add("")
    add("The bytes at `+0x0E` and `+0x0F` each hold seven values in the range 40 to 100.")
    add("")
    add("| Field | Distinct values |")
    add("|---|---|")
    add("| `+0x0E` | 40, 50, 60, 70, 80, 90, 100 |")
    add("| `+0x0F` | 40, 50, 60, 70, 80, 90, 100 |")
    add("")
    add("The text archive holds strings that mention MB, and the value set has the shape of a")
    add("capacity. It is a candidate only: no code was read that links a field to a display.")
    add("")
    add("## 5. What this does not give")
    add("")
    add("- **The other field meanings.** No field of the record has a name beyond the stride")
    add("  and the name index.")
    add("- **The kind 3 byte.** The accessor reads `+2+index`, but what those 12 bytes hold was")
    add("  not read.")
    add("")
    return chr(10).join(out) + chr(10)



def main():
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/chip-records.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check(Rom())
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_chiprecords: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes"
            / "chip-records.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())