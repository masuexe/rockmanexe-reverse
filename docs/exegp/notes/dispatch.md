# EXEGP (A89J): the object dispatch table

Generated from the ROM by `scripts/exegp_dispatch.py`. Do not edit by hand.

An object's `+0x10` byte selects one of 17 routines from a table. This document records that table, the
window into it, and the two readers. `docs/exegp/notes/scene.md` covers the scene machine that dispatches
through the same routine.

## 1. The table

`0x082A0E84` holds **29** distinct Thumb addresses, all inside the ROM. A zero word sits before the table
and a non-pointer after it, so 29 is the table's true length.

| Index | Routine |
|---|---|
| 0 | `0x0801A994` |
| 1 | `0x0801AAA4` |
| 2 | `0x0801ABB0` |
| 3 | `0x0801ACA4` |
| 4 | `0x0801AD94` |
| 5 | `0x0801AE8C` |
| 6 | `0x0801AFF4` |
| 7 | `0x0801B15C` |
| 8 | `0x0801B22C` |
| 9 | `0x0801B324` |
| 10 | `0x0801B474` |
| 11 | `0x0801B5CC` |
| 12 | `0x0801AA08` |
| 13 | `0x0801AB10` |
| 14 | `0x0801AC20` |
| 15 | `0x0801AD08` |
| 16 | `0x0801ADFC` |
| 17 | `0x0801AF68` |
| 18 | `0x0801B080` |
| 19 | `0x0801B1D8` |
| 20 | `0x0801B2D0` |
| 21 | `0x0801B3E0` |
| 22 | `0x0801B4D8` |
| 23 | `0x0801B630` |
| 24 | `0x0801B798` |
| 25 | `0x0801B844` |
| 26 | `0x0801B944` |
| 27 | `0x08016E34` |
| 28 | `0x080044E8` |

## 2. The second view is a window, not a table

`0x082A0EB4` looks like a second table of 17 entries. It is not: it is **entry 12** of the same 29-word
table, and the 17 words from there on are a window into it. That is why the two tables' last 17 entries are
identical — they are the same words.

| View | Base | Entries | Offset into the table |
|---|---|---|---|
| full | `0x082A0E84` | 29 | 0 |
| window | `0x082A0EB4` | 17 | 12 |

## 3. The two readers

`0x0801B6B0` calls `0x0804D9D8` with the handler it is given, then calls `0x0801B6CC`.

`0x0801B6CC` reads the byte at the record's `+0x10`, indexes the window `0x082A0EB4` with it, and calls
`0x0804D9D8` again. So an object's `+0x10` selects one of 17 routines from the table's second half, and the
object's own handler runs first.

The index has **no bounds check**: the sequence is load, shift, add, load, and nothing compares the byte
against 16 first. So `+0x10` must be 0 to 16 by convention, and a value above that would read past the
window.

## 4. One dispatch routine for everything

Both readers call `0x0804D9D8`, the same routine the scene states dispatch through. So one tail call serves
the scene machine and this object table alike, and a routine no BL reaches may be reached from either.

## 5. What this does not read

- **What the 29 routines do.** They are recorded by address. Their bodies were not read, so what the
  table dispatches on is not named.
- **Which object carries this table.** The readers take a record and read its `+0x10`, but which structure
  that record belongs to was not traced.
- **Whether this is the chip table.** It is a routine table, not a record table, so it is not the chip
  table itself. It may be the table that runs chip effects.

