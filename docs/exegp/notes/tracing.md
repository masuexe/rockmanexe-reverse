# EXEGP (A89J): what the mGBA trace can reach

Generated from the ROM by `scripts/exegp_tracing.py`. Do not edit by hand.

The trace harness works. It cannot leave the opening screen. This document records both, because the
second is a tooling limit rather than a ROM property, and the next attempt should not re-derive it.

## 1. The harness is sound

A breakpoint at the text reader `0x0800D5B0`, with the debugger's command file, fires and reports
registers. A 337-hit run produced 9 distinct text ids, and every one resolves through the master table
`0x081CC844`. That is what produced the id format in `notes/text-ids.md`.

| Id | Group | Index |
|---|---|---|
| `0x2F14` | 0x2F | 0x14 |
| `0x3014` | 0x30 | 0x14 |
| `0x3114` | 0x31 | 0x14 |
| `0x3214` | 0x32 | 0x14 |
| `0x3614` | 0x36 | 0x14 |
| `0x3314` | 0x33 | 0x14 |
| `0x3414` | 0x34 | 0x14 |
| `0x351D` | 0x35 | 0x1D |
| `0x0000` | - | a zero the trace caught before the first draw |

## 2. It cannot leave the opening screen

Every id but one uses a group from `0x2F` to `0x36`, which is the opening screen's seven rows. The
exception is `0x351D`, one row at a different index. No number of continue commands changes that: a
337-hit run and a 267-hit run reach the same nine ids.

## 3. The five openings, and why four failed

| Opening | State | Why it did not reach the chip screen |
|---|---|---|
| mgba -d with a command file | works | reaches the opening screen and no further |
| mgba -d with the SDL input preload | the preload loads and SDL_PollEvent is called over 10,000 times | the game still does not advance, because the debugger owns stdin |
| gdb over the -g stub | a hand-written client speaks the stub (notes/gdb-stub.md) | the stub accepts breakpoints but they never fire; a trace must poll |
| mgba -t with a savestate | the option exists | the debugger has no command to write one |
| libmgba with Lua | the library exports 51 Lua symbols | the CLI frontend has no script option |

The input preload is worth a note: it loads, `SDL_PollEvent` is exported from it, and it is called more
than ten thousand times in a 20-second run. So the hook works. What fails is that the debugger owns
stdin, and a run that needs both a command stream and a game loop cannot have both.

## 4. What would work

Two openings would work, and neither needs the debugger's stdin:

1. **Install gdb and drive the `-g` stub.** mGBA already offers the stub on port 2345. A gdb script can
   set breakpoints, continue and read memory, and the frontend keeps its own input.
2. **Build a small frontend against libmgba's Lua API.** `libmgba` exports 51 Lua symbols, so a scripted
   run is possible without the CLI frontend's limits. That is more work than installing gdb.

Either lets a run start from a state past the opening, which is what a chip screen needs.

## 5. What this does not read

- **The chip screen.** It was not reached, so its text ids are unknown.
- **The chip table.** Found later; see [chips.md](../chips.md). `notes/chip-search.md` records the static exclusions.
- **Whether the chip screen even uses the text reader.** It probably does, since every other screen
  traced does, but that is an expectation rather than a measurement.

