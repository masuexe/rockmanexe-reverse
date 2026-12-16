# EXEGP (A89J): the text tables

Generated from the ROM by `scripts/exegp_texttables.py`. Do not edit by hand.

A text is addressed by **two indices**: one into the master table and one into that entry's list. This
document records the three levels. `docs/exegp/notes/text.md` covers the glyph tables the codes resolve
against.

## 1. The master table

`0x081CC844` holds **201** pointers. The first two are the same address, `0x08440644`, and the third is
`0x083B9364`.

| Level | Address | What it holds |
|---|---|---|
| 1 | `0x081CC844` | 201 pointers, one per text group |
| 2 | the entry's target | a list of ascending pointers, one per string |
| 3 | the string's target | one pointer word, two header bytes, u16 codes, `0xFF00` |

## 2. The second level

A master entry points at a list of ascending pointers. Entry 2's list starts `0x083B94D4`, `0x083B9500`,
`0x083B951C`, `0x083B9534` and `0x083B9550`. Each string is addressed individually and the list length is
not stored, so the second level is walked until a word that is not a pointer.

## 3. A string

A string is:

1. one pointer word,
2. two header bytes,
3. a run of u16 glyph codes,
4. the word `0xFF00`.

The first string at `0x083B94D4` has the header bytes `0x0B` and `0x05` and the codes `0x0103`, `0x0104`,
`0x0105`, `0x0106`, `0x0107`, `0x0108`, `0x0109`, `0x010A` and on. The high byte of a code selects an
encoding page and the low byte an entry.

Across `0x083B0000` to `0x08460000` the word `0xFF00` appears 1,692 times and `0xFE00` 347 times. The
two terminators are different: **`0xFF00` ends a string and `0xFE00` ends an encoding list**.

## 4. The reader

`0x0800D5F0` takes an index, scales it by 4, adds it to a master entry, loads the second-level pointer,
scales a second index by 4, loads the string pointer, and calls `0x08004238` with it. So the two indices
are the text group and the string within it.

## 5. What this does not read

- **Which group is which.** The 201 groups are addressed but not named. Which group holds the chip names,
  which the navi names and which the battle messages was not determined.
- **The two header bytes.** They are recorded for the first string only; their meaning was not decoded.
- **The encoding pages themselves.** `notes/text.md` records the tables; which page a chip name uses was
  not mapped.

