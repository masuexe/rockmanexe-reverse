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
