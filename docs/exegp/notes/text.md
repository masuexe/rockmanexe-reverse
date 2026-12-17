# EXEGP (A89J): the text system

Generated from the ROM by `scripts/exegp_text.py`. Do not edit by hand.

The ROM holds two parallel tables and a routine that reads both. This document records them.
extractor needs to read a chip name, a navi name or a battle message.

## 1. The sample bank

`0x08708280` holds 51 word-relative offsets that ascend from 204 to 3738. Each is added to its own slot's
address, so a record is at `0x08708280 + 4*index + offset`.

The first record is at `0x0870834C` and starts `06 2F 2F 00`. The records are therefore **not raw
bitmaps**: each carries a small header first.

0x08002B20 reads the record's byte `+1` and byte `+2` and computes `+2 - +1 + 1`. An earlier pass
read that as a glyph column span. `notes/sample-bank.md` shows the two bytes are a sample start and end
range: byte `+1` is at most byte `+2` in all 51 records, which a column span would not guarantee.

So these records are PCM samples, and this ROM's glyph tables remain unfound.

## 2. The encoding table

`0x08709A80` holds 51 absolute pointers that ascend from `0x08709B4C` to `0x08709F04`. Each points at a
record of the form **one pointer word, then u16 glyph codes, ended by `0xFE00`**.

| Index | First codes |
|---|---|
| 0 | `0x0C00`, `0x0C01`, `0x0C02`, `0x0C03`, `0x0C04`, `0x0C05` |
| 1 | `0x1000`, `0x1001`, `0x1002`, `0x1003` |

The high byte of a code selects a list and the low byte an entry within it. The `0xFE00` word ends each
list, so a reader stops there rather than at a fixed length.

`0xFE00` ends an **encoding list**. A text string uses a different terminator: `0xFF00`, as
`notes/text-tables.md` records. The two must not be confused when walking either structure.

## 3. The routine that reads both tables

`0x08002B20` takes an index in r8, scales it by 4, and resolves two things from the same slot: a record
through `0x08708280` and a word through `0x08709A80`. It stores both at `0x020030A0 + index*4`, so
`0x020030A0` is the render state.

The two tables are parallel: the same index gives both a record and a code list.
The record is PCM sample data, so that pairing does not make a character.

## 4. What this does not read

- **Which encoding is which.** The tables are indexed 0 to 50, but which index is the Japanese page, which
  the Latin one and which the chip names was not mapped.
- **The sample record layout.** notes/sample-bank.md decodes it: a type byte in the range 2 to 13, 
  then a sample start and end range. The sample encoding itself is not decoded.
- **The text table itself.** notes/alphabet.md records 48 terminated code runs; which string
  is which was not named, and without a glyph table the codes cannot be read.

