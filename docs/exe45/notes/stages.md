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

## 3. The panel grid

The panel grid is at `0x020386F0`. The lookup `0x0800AC34` takes a column in r0 and a row
in r1, rejects a column outside 1 to 6 and a row outside 1 to 3, and returns
`0x020386F0 + ((row << 3) + column) << 5`. So a cell is `0x20` bytes and the grid holds
3 rows of 7 column slots.

`0x0800A2E2` calls `0x0800A318`, which jumps to `0x0800AC34`, and returns the dword at
cell + 4 as the panel word.

## 4. The panel word masks

The battle code tests panel words with fixed bit masks. `notes/chip-use.md` records them at the
call sites; they are collected here because a stage layout has to set the same bits.

| Mask | Meaning |
|---|---|
| `0x01800000` | the side 0 panel marker |
| `0x02800000` | the side 1 panel marker |
| `0x0F8800A0` | the side 0 forbidden set |
| `0x0F880080` | the side 1 forbidden set |
| `0x0F800000` | the forbidden panel set |
| `0x00010000` | a panel that is on the field |
| `0x00000010` | a panel that is broken or cracked |
| `0x04000000` | a side 0 cell test |
| `0x08000000` | a side 1 cell test |

`0x0800CF28` holds the two words that `0x0800A708` tests a panel against.

## 5. The battle SFX ids the notes already record

These ids are recorded at their call sites in `notes/controller3-battle.md` and
`notes/tactics-menu.md`. They are collected here so an extractor has one list.

| SFX | Meaning |
|---|---|
| `0x69` | refused: the gauge flash on a failed chip use, and the tactics refused sound |
| `0x7A` | the tactics window opens |
| `0x7D` | a tactics menu move |
| `0x7F` | a tactics menu cancel |
| `0x80` | a tactics menu confirm |
| `0x11B` | the chip info panel |
| `0x1C2` | a chip use succeeds |
| `0x1D2` | one step of the deck shuffle (5 steps) |

## 6. What this does not read

- **The panel layout and the initial obstacles.** The grid address is known (0x020386F0), but
  the table that fills it was not found. The grid address has only 7 dword literals, and a
  scan of the addresses 0x02038600 to 0x02038900 finds no store to the grid: every site
  that holds one of those literals decodes as data, not as code.
- **A computed grid base.** The neighbour addresses 0x02038690 and 0x020386A0 have 5 and 3
  literals, and all of them also decode as data. So the writer reaches the grid through a
  register, not through a literal.
- **A second 0x20 stride.** The 5 `lsl #5` sites in the panel code range index two ROM tables
  of 0x20 byte records, `0x0871EADC` and `0x0871F3FC`. Both hold u16 pairs that read as
  tile ids, so they are graphics records, not the panel grid.
- **A random field pool.** `0x08064AE0` picks the background from the setup, not at random, so a random
  pool, if it exists, is decided before the battle.
- **The battle settings record.** Its address was not found.

