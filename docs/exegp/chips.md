# EXEGP (A89J): the chip tables

This page ties the chip tables together. Each table has its own note with the detail.

## 1. The tables

| Table | Address | Shape | Note |
|---|---|---|---|
| Name pointer array | `0x082A6094` | 609 pointers in 3 groups | [notes/names.md](notes/names.md) |
| Chip name pointer array | `0x082A6248` | 249 pointers, one per chip id | [notes/names.md](notes/names.md) |
| Chip description master | `0x082A6A18` | 249 pointers, one per chip id | [notes/chip-descriptions.md](notes/chip-descriptions.md) |
| Chip description groups | `0x082A6DFC` | 1062 pointers in 250 groups | [notes/chip-descriptions.md](notes/chip-descriptions.md) |
| Chip data records | `0x082A1AE0` | 249 records of 16 bytes | [notes/chip-data.md](notes/chip-data.md) |
| Chip text | `0x08140000` | 16-bit codes, bytes swapped | [notes/text-archive.md](notes/text-archive.md) |
| 20-byte chip record table | `0x082A3FC4` | 249 records of 20 bytes | [notes/chip-records.md](notes/chip-records.md) |
| Chip card art table | `0x08334380` | 174 records of 20 bytes, indexed by +0x0E (+0x0F palette idx) | [notes/chip-card-art.md](notes/chip-card-art.md) / [notes/chip-effect-table.md](notes/chip-effect-table.md) |

## 2. The chip id space

The chip id runs from 0 to 248. Id 0 is the placeholder `データなし`.

| Id range | Count | Contents |
|---|---|---|
| 0 | 1 | `データなし` |
| 1 to 199 | 199 | Chip names |
| 200 to 248 | 49 | Navi names |

The last id is `ノーマルナビX`. The getter at `0x08026464` returns 1 when the chip id is
over 199, which is the same boundary. See [notes/names.md](notes/names.md) for the full
name list.

## 3. The 16-byte chip data record

Each chip id has one record of 16 bytes at `0x082A1AE0`. Twelve getter functions read a
field by chip id. The +4 field is the number in the chip description text for chip 1 to
chip 35. The other field names are not established. See [notes/chip-data.md](notes/chip-data.md)
for the field list and the ranges.

## 4. The description text

The description groups at `0x082A6DFC` hold the description parts for each chip id.
A group has one to three parts: an element, a name and a description. See
[notes/chip-descriptions.md](notes/chip-descriptions.md).

The block at `0x08148700` holds 240 description records. Each record starts with
`命中率` and then a letter, and some also hold `かいひ率` and a letter. The block is not
indexed by chip id: the first 35 records match chip 1 to chip 35, and the match stops
there.

## 5. What is not found yet

- **Field names.** Only the +4 field is tied to text.
- **The cost and the rarity.** No field holds a plausible cost for every chip.
- **A chip icon or palette table.** No such pointer table is known.