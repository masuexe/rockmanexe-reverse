# Regional name and graphics tables

Audited 2026-12-23 on A89J and A89E, both 8 MiB. Addresses below are
GBA addresses. The pointers and their targets move by different amounts.
See the [regional table comparison](../regions.md) for chip records.

## Names and cards

The 249-entry name pointer tables at `082A6248` and `0822BB8C` use the
same ID index. The US strings for IDs 1–190 and 200–248 use little-endian
16-bit glyphs. A terminator is `8000` plus the preceding glyph count.
Decimal digits start at `0001`, uppercase Latin letters at `005E` and
lowercase at `00EB`. The lowercase range ends at `0104`, so a low-byte
read corrupts the end of the alphabet. Plus is `007D` and hyphen is
`0109`. All 239 names decode with a matching length.

| Resource | A89J pointer location → target | A89E pointer location → target |
|---|---|---|
| Icon map | `081CA764 → 08063E5C` | `08170EDC → 08064154` |
| Icon tiles | `081CB3B8 → 080646C4` | `081720BC → 080649BC` |
| Illustration records | `0802321C → 08334380` | `08007C88 → 0832B6C0` |

The icon map has four u16 indices per ID. Each indexes one 32-byte
4bpp tile. The 249 map entries and the 160 bytes immediately before
the tile sheet match between regions. For the 64×56 illustration, bytes
14 and 15 of the 16-byte chip record select the 20-byte descriptor and
32-byte palette variant. The offsets at descriptor +0 and +12 are
relative to their own fields. All 239 illustrations resolve in both ROMs.

## Navi objects

| ID | Region | Script pointers | Tokens | Graphics descriptors |
|---|---|---|---|---|
| 200 | A89J | `084406E4` | `084436E4` | `084576E4` |
| 200 | A89E | `0842F06C` | `08431C9C` | `08444C10` |
| 239 | A89J | `08443168` | `08455E08` | `08563E34` |
| 239 | A89E | `08431AF0` | `084443C0` | `08551360` |

For each ID, follow the first 23 pointers and compare pairs of token ID
and duration through the aligned `00 FF` terminator. All 46 streams match.
Each 8-byte token has a part pointer at +0, a part count at +4 and a
graphics index at +5. Comparing those counts, indices and pointed
12-byte parts gives 37 matches for 200 and 30 for 239. The associated
20-byte descriptor arrays match over 32 and 23 records respectively.

| OBJ resource | A89J | A89E |
|---|---|---|
| Shot descriptor | `083C7CE0` | `083B7328` |
| Shot and charge palette | `083C7D30` | `083B7378` |
| Needles descriptor | `083DDA84` | `083CD0CC` |
| Charge descriptor | `083FB7A4` | `083EADEC` |
| Satellite tiles, 8 rows of 0x160 bytes | `084273C8` | `08415D50` |
| Satellite palette block, colors at +12 | `08427EBC` | `08416844` |

## Background sequences

For a descriptor at `081CC4DC` (JP) or `081731E0` (US) plus 8 × ID, byte
+1 indexes an 8-byte sequence table at `081CC748` or `0817344C`.
The first word is an absolute frame-order pointer and the second is its
length. IDs 16, 31 and 56 have lengths 8, 2 and 1 in both versions.
The map and graphics banks use offsets relative to each pointer slot.

These checks cover static data. The two cartridges' combat behavior and
save compatibility require independent runtime checks.
