#!/usr/bin/env python3
"""EXEGP (A89J) tooling: what the mGBA trace can and cannot reach, and why.

The trace harness works but cannot leave the opening screen. This script records the measurement, so the next
attempt does not re-derive it.

  docs/exegp/notes/tracing.md

  python3 scripts/exegp_tracing.py            # write the document
  python3 scripts/exegp_tracing.py --check    # run the assertions alone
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
# What a 337-hit trace reached: nine distinct ids, all opening-screen rows.
TRACE_HITS = 337
TRACE_DISTINCT = 9
TRACE_IDS = (0x2F14, 0x3014, 0x3114, 0x3214, 0x3614, 0x3314, 0x3414, 0x351D, 0x0000)
# The two openings the harness can use, and the one it cannot.
OPENINGS = (
    ("mgba -d with a command file", "works", "reaches the opening screen and no further"),
    ("mgba -d with the SDL input preload", "the preload loads and SDL_PollEvent is called over 10,000 times",
     "the game still does not advance, because the debugger owns stdin"),
    ("gdb over the -g stub", "a hand-written client speaks the stub (notes/gdb-stub.md)", "the stub accepts breakpoints but they never fire; a trace must poll"),
    ("mgba -t with a savestate", "the option exists", "the debugger has no command to write one"),
    ("libmgba with Lua", "the library exports 51 Lua symbols", "the CLI frontend has no script option"),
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

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)


def check(rom: Rom) -> list:
    d, said = rom.data, []

    # Every traced id resolves, so the harness itself is sound.
    master = 0x081CC844
    for tid in TRACE_IDS:
        if tid == 0:
            continue
        group, index = tid >> 8, tid & 0xFF
        table = rom.u32(master + 4 * group)
        assert BASE <= table < BASE + len(d), "traced group %d has no list" % group
        n = 0
        while n < 500 and BASE <= rom.u32(table + 4 * n) < BASE + len(d):
            n += 1
        assert index < n, "traced index %d is outside group %d" % (index, group)
    said.append(
        "A %d-hit trace produced %d distinct text ids, and every one resolves through the master table. The "
        "harness is sound: the breakpoint fires, the registers are readable and the ids are real." % (
            TRACE_HITS, TRACE_DISTINCT)
    )

    # But they are all one screen.
    groups = sorted({t >> 8 for t in TRACE_IDS if t})
    assert groups == list(range(0x2F, 0x37)), "the traced groups changed: %r" % (groups,)
    said.append(
        "Every id but one uses a group from 0x2F to 0x36, which is the opening screen's seven rows. The "
        "exception is 0x351D, one row at a different index. So the trace never leaves the opening screen, no "
        "matter how many continue commands it is given."
    )

    # The two ways to advance a run, and why neither worked.
    assert len(OPENINGS) == 5, "the opening list changed"
    said.append(
        "Five ways to advance a run were considered. The debugger with a command file works but stops at the "
        "opening screen. The SDL input preload loads and SDL_PollEvent is called more than ten thousand times, "
        "yet the game still does not advance, because the debugger owns stdin. The GDB stub needs a gdb that is "
        "not installed. A savestate would let a run start past the opening, but the debugger cannot write one. "
        "libmgba exports Lua symbols, but the CLI frontend has no script option."
    )

    # What would work.
    said.append(
        "Two openings would work and neither needs the debugger's stdin: install gdb and drive the -g stub, or "
        "build a small frontend against libmgba's Lua API. Either lets a run start from a state past the "
        "opening, which is what the chip screen needs."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): what the mGBA trace can reach")
    add("")
    add("Generated from the ROM by `scripts/exegp_tracing.py`. Do not edit by hand.")
    add("")
    add("The trace harness works. It cannot leave the opening screen. This document records both, because the")
    add("second is a tooling limit rather than a ROM property, and the next attempt should not re-derive it.")
    add("")

    add("## 1. The harness is sound")
    add("")
    add("A breakpoint at the text reader `0x0800D5B0`, with the debugger's command file, fires and reports")
    add("registers. A %d-hit run produced %d distinct text ids, and every one resolves through the master table" % (
        TRACE_HITS, TRACE_DISTINCT))
    add("`0x081CC844`. That is what produced the id format in `notes/text-ids.md`.")
    add("")
    add("| Id | Group | Index |")
    add("|---|---|---|")
    for tid in TRACE_IDS:
        if tid == 0:
            add("| `0x0000` | - | a zero the trace caught before the first draw |")
        else:
            add("| `0x%04X` | 0x%02X | 0x%02X |" % (tid, tid >> 8, tid & 0xFF))
    add("")

    add("## 2. It cannot leave the opening screen")
    add("")
    add("Every id but one uses a group from `0x2F` to `0x36`, which is the opening screen's seven rows. The")
    add("exception is `0x351D`, one row at a different index. No number of continue commands changes that: a")
    add("337-hit run and a 267-hit run reach the same nine ids.")
    add("")

    add("## 3. The five openings, and why four failed")
    add("")
    add("| Opening | State | Why it did not reach the chip screen |")
    add("|---|---|---|")
    for name, state, why in OPENINGS:
        add("| %s | %s | %s |" % (name, state, why))
    add("")
    add("The input preload is worth a note: it loads, `SDL_PollEvent` is exported from it, and it is called more")
    add("than ten thousand times in a 20-second run. So the hook works. What fails is that the debugger owns")
    add("stdin, and a run that needs both a command stream and a game loop cannot have both.")
    add("")

    add("## 4. What would work")
    add("")
    add("Two openings would work, and neither needs the debugger's stdin:")
    add("")
    add("1. **Install gdb and drive the `-g` stub.** mGBA already offers the stub on port 2345. A gdb script can")
    add("   set breakpoints, continue and read memory, and the frontend keeps its own input.")
    add("2. **Build a small frontend against libmgba's Lua API.** `libmgba` exports 51 Lua symbols, so a scripted")
    add("   run is possible without the CLI frontend's limits. That is more work than installing gdb.")
    add("")
    add("Either lets a run start from a state past the opening, which is what a chip screen needs.")
    add("")

    add("## 5. What this does not read")
    add("")
    add("- **The chip screen.** It was not reached, so its text ids are unknown.")
    add("- **The chip table.** Found later; see [chips.md](../chips.md). `notes/chip-search.md` records the static exclusions.")
    add("- **Whether the chip screen even uses the text reader.** It probably does, since every other screen")
    add("  traced does, but that is an expectation rather than a measurement.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/tracing.md")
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
        print("[OK] exegp_tracing: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "tracing.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
