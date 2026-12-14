# Battle backgrounds and music

Verified on BR4J on 2026-12-14. IDs below are decimal.

## Background selection and drawing

At `0x08064AE0` the engine reads the byte at `[r10+0x40]+0x0F`. A value of
`0xFF` selects the byte at `[[r10+0x18]+0x3C]+5`. If that is also `0xFF`,
`0x08065578` supplies the ID. The result in r4 indexes three tables.

| Address | Stride | Meaning |
| --- | --- | --- |
| `0x08064B48` | 16 | Three arguments to `0x08001790` including a Thumb scroll callback at +4, followed by display flags |
| `0x08064D7C` | 4 | Pointer to the load descriptors passed to `0x08029BD6` |
| `0x080652D0` | 4 | Pointer to the animation list passed to `0x08001E40` in the path at `0x08064AC0` |

There are 35 graphics entries. The descriptors give source pointers for tiles
(+0), map (+12) and palette (+24). The tile header holds a word count and a
relative offset to LZ77 data. The first map screenblock has 32 by 32 entries
at the start of the data decompressed from map +12. The palette starts at
palette +4. Animation command 4 copies indexed tiles, including flip flags.
Command 0 uses byte counts for palette copies into the buffer at `0x03002A50`.

Comparing BR4J with Japanese EXE4 at `0x08085688` gives identical decoded
graphics for IDs 0–26. The comparison included tile and map data, palette,
relative scroll callback offsets, frame contents, order and durations.
IDs 30 and 31 also give the same result within BR4J. IDs 32–34 use distinct
tournament colors. For the last eight IDs the callbacks, with the Thumb bit
cleared, give the following steps in sixteenths of a pixel per tick.

| IDs | Callback | X, Y |
| --- | --- | --- |
| 27, 29, 32–34 | `0x080017E6` | −8, −4 |
| 28 | `0x08001878` | −8, 0 |
| 30, 31 | `0x080017E4` | 0, 0 |

## M4A

The song table at `0x08135214` contains 499 eight-byte entries. The nonempty
headers on player 31 are 9, 14, 24–27, 30–31, 40–68 and 89–99. The first
eight reprise the corresponding EXE4 sequences. Comparing note and wait
events identifies reprises even when the underlying bytes differ. ID 68 is
a short opening cue. IDs 89, 98 and 99 are looping battle tracks. In
particular, 99 is a valid song with five tracks. Entry 0 has no tracks.
