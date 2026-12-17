# EXEGP (A89J): the asset tables

Generated from the ROM by `scripts/exegp_extract.py`. Do not edit by hand.

This document records the asset tables a downstream extractor needs, apart from the battle backgrounds
and music that `notes/battle-backgrounds.md` already covers.

## 1. The 0x0805 asset block

`0x081C9E38` starts with four halfwords: `0x12`, `0x24`, `0x38` and `0`. The first three ascend, so they
are offsets into the table rather than counts.

From `0x081C9E40` on the table holds 200 words, every one a distinct address in `0x08050000` to
`0x08060000`. Every one is **even**, so none carries the Thumb bit: the targets are data, not code. The
region spans `0x08056844` to `0x0805C390`, one contiguous block of asset records.

| Address | Meaning |
|---|---|
| `0x081C9E38` | the table's header: three ascending offsets and a zero |
| `0x081C9E40` | 200 pointers, all even, into `0x08050000` to `0x08060000` |
| `0x08056844` to `0x0805C390` | the asset block the pointers cover |

## 2. The reader

`0x0801D700` reads the table's first halfword, shifts it right by 4 and left by 1, and adds the result to
`0x020031E4`. So the first halfword scales the VRAM bank selection at `0x020031E4`, which the frame setup
also uses. The reader takes two values from `0x08005294` and stores them at the record's `+0x12` and
`+0x13`, and stores `0x1000` at `+0x60`.

`0x08005294` is the ROM's random halfword. It reads the signed halfword at `0x02004828`, multiplies it by
`0xB`, calls the signed divide `0x0804DA10`, adds the result, and returns the absolute value of the sum as
a 16-bit number. The exact dividend and divisor of that divide are not stated here: the registers at the
call are r0 = the state and r1 = `0xB`, and what the helper returns for that pair was not confirmed.

## 3. No compression

The ROM holds **no valid GBA LZ77 stream**. A strict decompressor run over every offset returns zero
streams of 0x400 bytes or more. Counting only the 0x10 header byte suggests thousands, but those are
byte-frequency noise: none of them decompress. So an extractor must read the assets raw.

## 4. The tables recorded elsewhere

Four further tables have their own notes and are cross-referenced here rather than repeated:

| Table | Address | Note |
|---|---|---|
| PCM sample bank | `0x08708280` | `notes/sample-bank.md` |
| encoding table | `0x08709A80` | `notes/text.md` |
| text master table | `0x081CC844` | `notes/text-tables.md` |
| M4A songs, ids 100 to 169 the SFX block | `0x08160658` | `notes/sfx.md` |

## 5. What this does not read

- **What the asset records hold.** The pointers are into one block, but the record layout inside
  `0x0805xxxx` was not decoded. Whether the records are sprites, tilemaps or palettes is not recorded.
- **The three header offsets.** They ascend, but what each one points at was not followed.
- **The battle HUD tables.** The HP bar, cursor, damage digits and banner tables were not located.
- **Which sound a battle event plays.** `notes/sfx.md` records which player carries a song, not which
  song a given action plays.

