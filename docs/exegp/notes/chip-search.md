# EXEGP (A89J): the chip table search

Generated from the ROM by `scripts/exegp_chipsearch.py`. Do not edit by hand.

**The chip record table has not been found.** This document records the search so the next attempt does
not repeat it, and so each exclusion is testable rather than remembered.

**Superseded.** The chip tables were found later. See [chips.md](../chips.md) and
[notes/chip-records.md](chip-records.md) for the tables. This note stays as the record of the search.

## 1. The six tests and what each excluded

| Test | Result |
|---|---|
| a fixed stride with a sequential id byte | found 16 tables of stride 0x20, all in region D, all with no literal reference |
| a run of MB-like byte values 1 to 10 | found two runs, neither in a region the descriptor table names |
| a pointer table of card art with 150 or more entries | found only graphics tables, every pointer even |
| an accessor of the form table + id*stride | found 104 lsl accessors, none of them over a chip-shaped table |
| an ascending u16 column in the text id range | found 834 runs, every one either a graphics table or an ascending offset list |
| a literal reference to the 0x081E record tables | found none, and the descriptor table explains why: the region is named once as a base |

## 2. The id space, which one search got wrong

A text id is `group * 0x100 + index`. With 201 groups the whole id space is `0x0000` to `0xC8FF`. An
early search restricted the column to `0x2000` to `0x4000`, which is only groups 0x20 to 0x3F, and so
could not have found a chip table even if the column were there. Re-run over the full range it found 834
runs, and every one is either a graphics table or an ascending offset list.

134 of the 201 groups hold strings.

## 3. Region D's tables are not chips

`0x081E1B14` holds `0x20`-stride records with a repeating four-record pattern: a small id, a type byte
of 3, and the words `0x02ED`, `0x06F4`, `0x06F5` and `0x0000`. That does not decode as chip data, so
those tables are script or event records.

## 4. A table an early search mistook for a text map

`0x081C7B9C` holds ascending u16 values from `0x00FF` up to about `0x015A`. They are small offsets,
not text ids: a text id would have a group in its high byte. Only 15 of its first 40 values resolve as
ids, which is the rate chance gives.

## 5. What would find it

Two routes remain, and both are different in kind from the six tests above:

1. **A dynamic trace of a chip screen.** The text reader `0x0800D5B0` is breakable under mGBA's
   command-line debugger, and that already produced the text id format
   (`notes/text-ids.md`). Driving the game to a chip list and breaking there would give the ids that
   screen draws, and the record that supplies them is the chip table.
2. **The descriptor loader.** `0x081CC334` names four regions, one of which must hold the table. The
   loader that consumes the descriptor table was not found, because the table has no reference. It is
   reached by base plus offset, so finding the loader needs a trace, not a search.

Both routes need the emulator, not more static searching. That is the conclusion the six exclusions
support.

## 6. Exclusions added after this note was written

| Candidate | Why not | Note |
|---|---|---|
| 0x0805 asset block records | sprite index lists in two ascending runs, variable spacing | notes/exclusions.md |
| 0x0804DD86 curve | a fixed-point curve peaking at 256, not HP data | notes/curve.md |
| 0x0815F5F8 tile map | 4bpp tile-index map, 13 runs of 12 | notes/tile-map.md |
| 0x08708280 | the text font, so not the chip table | notes/font-atlas.md |
| text master table | no code reference; access watchpoint did not fire on driven screens | notes/text-use.md |
| encoding-code runs | repetitive (20 of 48 have <=3 distinct codes): not established as text | notes/alphabet.md |
| GBA LZ77 compression | no valid stream in the ROM: assets are raw | notes/extract-map.md |
| drive to a chip screen | states 1,3,5,4,19,6 reached; no chip screen | notes/transitions.md |
| breakpoints via the gdb stub | Z0/Z1 never fire; only Z4 access watchpoint fires and does not resume | notes/watchpoints.md |

The two routes in section 5 were later tried: the trace reached states but no chip screen, and
the gdb stub breakpoints never fire. See notes/tracing.md and notes/watchpoints.md.

## 7. What this does not read

- **The chip table.** It is the subject of the document and it is missing.
- **The navi table.** The same six tests would exclude it too, and it was not searched for separately.
- **The Program Deck rules.** They depend on the chip record layout and so cannot be read first.

