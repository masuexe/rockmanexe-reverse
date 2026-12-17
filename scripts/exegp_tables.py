#!/usr/bin/env python3
"""EXEGP (A89J): the chip table overview checks for docs/exegp/chips.md.

The per table detail lives in notes/names.md, notes/chip-descriptions.md and
notes/chip-data.md, which have their own scripts. This script asserts the links
between the tables: the chip name pointer array, the description master, the
16-byte chip data record, and the description text block.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
NAME_PTR = 0x082A6248
NAME_PTR_COUNT = 249
DESC_MASTER = 0x082A6A18
DESC_GROUPS = 0x082A6DFC
CHIP_DATA = 0x082A1AE0
CHIP_COUNT = 249
CHIP_STRIDE = 16
DESC_TEXT = 0x08148700
HIT_MARK = (0x01EC, 0x016F, 0x01ED)
TEXT_LO, TEXT_HI = 0x08140000, 0x08180000
TABLE_LO, TABLE_HI = 0x082A0000, 0x082B0000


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

    # 1. The chip name pointer array is one pointer per chip id, in text order.
    names = [rom.u32(NAME_PTR + 4 * i) for i in range(NAME_PTR_COUNT)]
    assert len(set(names)) == NAME_PTR_COUNT, "the chip name array has repeats"
    assert names == sorted(names), "the chip name array is not sorted"
    assert all(TEXT_LO <= p < TEXT_HI for p in names), "a name pointer leaves the text"
    assert names[0] == 0x08146764 and names[-1] == 0x0814759A, "the name array ends moved"
    said.append(
        "The chip name pointer array at 0x082A6248 holds %d pointers, one per chip id, in "
        "text order." % NAME_PTR_COUNT
    )

    # 2. The description master points at the description group starts.
    starts = [DESC_GROUPS]
    at = DESC_GROUPS
    while at < 0x082A7C44:
        if rom.u32(at) == 0:
            starts.append(at + 4)
        at += 4
    master = [rom.u32(DESC_MASTER + 4 * i) for i in range(CHIP_COUNT)]
    assert master == starts[:CHIP_COUNT], "the description master moved"
    said.append(
        "The description master at 0x082A6A18 holds %d pointers to the description group "
        "starts." % CHIP_COUNT
    )

    # 3. The chip data record table covers chip 0 to 248 and record 0 is all zero.
    assert CHIP_DATA + CHIP_COUNT * CHIP_STRIDE == 0x082A2A70, "the chip data size moved"
    zero = bytes(10) + bytes((1, 2, 0, 0, 0, 0))
    assert rom.data[CHIP_DATA - BASE:CHIP_DATA - BASE + CHIP_STRIDE] == zero, "record 0 changed"
    said.append(
        "The chip data table at 0x082A1AE0 holds %d records of %d bytes, and record 0 is the "
        "empty chip." % (CHIP_COUNT, CHIP_STRIDE)
    )

    # 4. The description text block starts with the 命中率 code run.
    got = tuple(rom.u16(DESC_TEXT + 2 * i) for i in range(3))
    assert got == HIT_MARK, "the description text block moved: %r" % (got,)
    count = 0
    at = DESC_TEXT
    while at < 0x0814D400:
        if tuple(rom.u16(at + 2 * i) for i in range(3)) == HIT_MARK:
            count += 1
        at += 2
    assert count == 241, "the hit mark count changed: %d" % count
    said.append(
        "The description text block at 0x08148700 holds %d 命中率 code marks over the range "
        "0x08148700 to 0x0814D400." % count
    )
    return said


def main():
    ap = argparse.ArgumentParser(description="Check the chip table overview")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check(Rom())
    for line in said:
        print("  OK  " + line.split(".")[0][:108])
    print("[OK] exegp_tables: %d assertions held" % len(said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
