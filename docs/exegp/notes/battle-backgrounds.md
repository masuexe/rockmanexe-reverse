# Battle Chip GP battle backgrounds and music

Verified on A89J on 2026-12-14 by Thumb disassembly, checking the ROM tables
and observing BG2 and the music player in mGBA. IDs below are decimal.

## Descriptor and frame timing

`0x0800C714` uses the object's ID at +0x14 to index 57 eight-byte rows at
`0x081CC4DC`. Rows 0–56 reference 51 different map and graphics banks.

| Offset | Type | Meaning |
| --- | --- | --- |
| +0 | u8 | Shared index into both bank tables |
| +1 | u8 | Sequence index at `0x081CC748`, each entry a byte-array pointer and a u32 length |
| +2 | u8 | Countdown reload |
| +3 | s8 | Nonnegative values are passed to `0x0800BFDC` |
| +4 | u16 | Height in pixels, also used to set up vertical wrapping below 160 |
| +6, +7 | s8, s8 | Horizontal and vertical steps in half pixels |

Initialization selects the first sequence byte. Each update at `0x0800C7C0`
subtracts the signed steps from the halfword counters at +0x16 and +0x18,
masking each to 9 bits. The routine at `0x0800C848` shifts the counters
right by one to generate per-line offsets. An update that begins with a
zero countdown advances the sequence, wraps at its length and reloads the
counter. Otherwise the counter decreases by one. A reload of 8 therefore
gives 9 updates per sequence position. Sequence lengths can differ from
frame counts, for example bank 12 runs forward and back.

## Maps and graphics

Both tables store offsets relative to each individual word. For table T
and bank k, use `slot = T + 4*k` and `base = slot + u32(slot)`.

- Maps at `0x087566EC` have width and height in tiles at base +4 and +6.
  The row-major text-mode map starts at +8.
- Graphics at `0x0875E318` use 20-byte frame records. For frame address F,
  tile bytes start at `F + u32(F)` and have size `u32(F+4)`. The palette is
  at `F+12 + u32(F+12)` with byte size at +16. All frames of a bank share
  palette contents. The frame upload path is at `0x0800C920`.

| ID | Bank | Motif | Map | Sequence length | Steps |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | Soccer balls | 8 × 8 | 8 | +1, +1 |
| 16 | 16 | Bears | 8 × 8 | 8 | +1, +1 |
| 31 | 31 | Waves | 30 × 2 | 2 | 0, +1 |
| 56 | 50 | Grid | 32 × 16 | 1 | −1, 0 |

The first tournament battle showed bank 0, with tiles at `0x0600CA20`
and map at `0x06003000`. The tutorial used bank 50. ID 32 reuses bank 23,
and IDs 45 and 46 share bank 9 with ID 9 but use a longer frame sequence.

## M4A

The player table at `0x08160604` has seven 12-byte records. The song table
at `0x08160658` has 170 eight-byte records. Music uses player 0. Its
nonempty songs are 1 (title, ends) and 3–17 (looping). The title and
battle selections can be checked against the current song pointer at
the start of the player state pointed to by the first player record.
