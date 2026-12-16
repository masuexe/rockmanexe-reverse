# EXE4.5 (BR4J): the battle stages

Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.

A battle picks one background ID and one music track. This document records where the two come from and
the tables they index. `notes/battle-backgrounds.md` decodes the graphics; this one covers the selection.

## 1. The background ID

`0x08064AE0` picks it. It reads the byte at `[r10+0x40]+0x0F`. When that is `0xFF` it reads
`[[r10+0x18]+0x3C]+5`, and when that is also `0xFF` it calls `0x08065578`. The result in r4 indexes
three tables of 35 entries.

| Table | Stride | Meaning |
|---|---|---|
| `0x08064B48` | 16 | the scroll callback at +4 and the display flags |
| `0x08064D7C` | 4 | a pointer to the load descriptors for `0x08029BD6` |
| `0x080652D0` | 4 | a pointer to the animation list for `0x08001E40` |

So a battle's stage is one ID out of 35, chosen by the setup rather than by the battle type. The random
field pool, if there is one, is above this routine: nothing in `0x08064AE0` picks at random.

## 2. The music

The M4A song table is at `0x08135214` with 499 eight-byte records, and the player table at
`0x08160604`. Player 31 carries the battle songs, including 89, 98 and 99.

| Table | Records | Meaning |
|---|---|---|
| `0x08160604` | 7 x 12 bytes | the M4A players; player 31 is the last |
| `0x08135214` | 499 x 8 bytes | the songs, by player and index |

## 3. What this does not read

- **The panel layout and the initial obstacles.** No table of panel layouts was located. The battle code
  reads its panels from a grid in EWRAM, and what fills that grid was not followed.
- **A random field pool.** `0x08064AE0` picks the background from the setup, not at random, so a random
  pool, if it exists, is decided before the battle.
- **The battle settings record.** Its address was not found.

