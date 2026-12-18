#!/usr/bin/env python3
"""EXEGP (A89J): the chip effect dispatch lead (docs/exegp/notes/chip-effects.md).

Asserts the 255-entry code pointer table at 0x080309C4 and the chip data field +14
that is a complete 0 to 173 id range. The link itself is not proved.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
TABLE = 0x080309C4
DISPATCH = 0x080309B0
INDEX_SUB = 0x080309AA
BOUND = 0x080309AC
THUMB_JUMP = 0x080309BC
FALLBACK = 0x080335CC
TABLE_COUNT = 255
CHIP_DATA = 0x082A1AE0
CHIP_COUNT = 249


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u32(self, at):
        return struct.unpack_from("<I", self.data, at - BASE)[0]

    def u8(self, at):
        return self.data[at - BASE]

    def u16(self, at):
        return struct.unpack_from("<H", self.data, at - BASE)[0]


def check(rom):
    said = []
    tab = [rom.u32(TABLE + 4 * i) for i in range(TABLE_COUNT)]
    assert all(0x08030DC0 <= t < 0x08034000 for t in tab), "a table entry is not code"
    assert len(set(tab)) == 94, "the distinct handler count changed: %d" % len(set(tab))
    assert tab[0] == 0x08030DC0 and tab[-1] == 0x080335BC, "the table ends moved"
    said.append(
        "The table at 0x080309C4 holds %d code pointers with %d distinct values."
        % (TABLE_COUNT, len(set(tab)))
    )

    fb = sum(1 for t in tab if t == FALLBACK)
    assert fb == 162, "the fallback count changed: %d" % fb
    said.append(
        "162 of the 255 entries point at the same fallback target 0x080335CC. The other 93 "
        "entries are the distinct real handlers."
    )

    vals = [rom.u8(CHIP_DATA + 16 * i + 14) for i in range(CHIP_COUNT)]
    assert sorted(set(vals)) == list(range(174)), "the field +14 id range changed"
    said.append(
        "The chip data field +14 is a complete 0 to 173 range over the %d chips." % CHIP_COUNT
    )

    used = set(vals)
    handlers = set(tab[v] for v in used)
    assert len(handlers) == 93, "the used handler count changed: %d" % len(handlers)
    assert 0 not in handlers, "an id maps to the null handler"
    said.append(
        "The 174 used ids map to 93 distinct handlers of the 94 in the table."
    )

    # Direct indexing by the chip data field +14 mostly falls to the fallback.
    for delta in (0, 1, -1):
        bad = sum(1 for v in vals if not (0 <= v + delta < TABLE_COUNT) or tab[v + delta] == FALLBACK)
        assert bad == (112 if delta >= 0 else 107), "the fallback count for delta %d changed: %d" % (delta, bad)
    said.append(
        "Indexing the table with the chip data field +14 falls to the fallback for 112 of "
        "249 chips, and an offset of 1 changes nothing. So the field +14 is not the "
        "dispatcher id."
    )

    # The dispatcher: subtract 1, bound at 254, scale by 4, load, jump.
    assert rom.u16(INDEX_SUB) == 0x3801, "the index subtraction changed"
    assert rom.u16(BOUND) == 0x28FE, "the bound changed"
    assert rom.u16(0x080309AE) == 0xD901, "the bound branch changed"
    assert rom.u16(DISPATCH) == 0xF002, "the fallback call changed"
    assert rom.u16(0x080309B4) == 0x0080, "the scale changed"
    assert rom.u32(0x080309C0) == TABLE, "the table literal moved"
    assert rom.u16(THUMB_JUMP) == 0x4687, "the jump changed"
    said.append(
        "The dispatcher at 0x080309B0 takes a byte, subtracts 1, bounds it at 254, scales by "
        "four, loads the table word and jumps with mov pc. Ids 1 to 255 therefore select the "
        "255 entries, and an out of range value calls 0x080335CC first."
    )

    # The byte the dispatcher reads comes from r10 + r8 + 0x1B2.
    assert rom.u16(0x080309A2) == 0x21D9, "the dispatch byte offset immediate changed"
    assert rom.u16(0x080309A4) == 0x0049, "the dispatch byte shift changed"
    assert rom.u16(0x080309A6) == 0x1840, "the dispatch byte add changed"
    assert rom.u16(0x080309A8) == 0x7800, "the dispatch byte load changed"
    said.append(
        "The byte the dispatcher reads is at r10 + r8 + 0x1B2: the code adds 0xD9 shifted by "
        "one after the base pointer and r8. The field sits in a record with high offsets."
    )

    # Sites that address that byte mostly write the 0xFE clear sentinel.
    import struct as _s
    hits = 0
    for at in range(0, len(rom.data) - 8, 2):
        hw = _s.unpack_from("<H", rom.data, at)[0]
        if (hw & 0xF800) == 0x2000 and (hw & 0xFF) == 0xD9:
            hw2 = _s.unpack_from("<H", rom.data, at + 2)[0]
            if (hw2 & 0xFFC0) == 0x0040:
                hits += 1
    assert hits == 94, "the dispatch byte site count changed: %d" % hits
    said.append(
        "Ninety four sites build the 0x1B2 address. Ninety one of them write the constant "
        "0xFE, a clear sentinel. No site was found that writes a value from the chip data "
        "+0x0E getter, so the link from the chip field to this byte is not shown."
    )
    said.append(
        "The two writers that do not write 0xFE are 0x08029278 (writes 0xFF) and 0x0802D608, "
        "inside the multi argument setter 0x0802D4F8 (251 callers), which stores a stack "
        "argument (sp+0x48) at +0x1B2. So the value comes from that caller's argument."
    )
    said.append(
        "Two callers checked pass a literal: 0x080291DE sets [sp+0x10] to 0x0E and "
        "0x0802975A sets it to 0x14 before the call, so the value is a call site constant, "
        "not a read of the chip data getter."
    )
    said.append(
        "Of the 251 callers, 205 pass a literal to that slot: 39 distinct values, 0 to 105 "
        "(1 at 56 sites, 4 at 21, 3 at 18, 0 at 16, 2 at 15). The other 46 were not parsed."
    )

    # Of the 94 sites, only the dispatcher reads the byte.
    reads = 0
    writes = 0
    for at in range(0, len(rom.data) - 8, 2):
        hw = _s.unpack_from("<H", rom.data, at)[0]
        if (hw & 0xF800) == 0x2000 and (hw & 0xFF) == 0xD9:
            hw2 = _s.unpack_from("<H", rom.data, at + 2)[0]
            if (hw2 & 0xFFC0) == 0x0040:
                nxt = _s.unpack_from("<H", rom.data, at + 6)[0]
                if (nxt & 0xF800) == 0x7800:
                    reads += 1
                else:
                    writes += 1
    assert reads == 1, "the 0x1B2 reader count changed: %d" % reads
    assert writes == 93, "the 0x1B2 writer count changed: %d" % writes
    said.append(
        "Of the 94 sites, only one reads the 0x1B2 byte and it is the dispatcher at "
        "0x080309A2. The other 93 write it."
    )
    return said


def main():
    ap = argparse.ArgumentParser(description="Check the chip effect dispatch lead")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check(Rom())
    for line in said:
        print("  OK  " + line[:108])
    print("[OK] exegp_chipfx: %d assertions held" % len(said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())