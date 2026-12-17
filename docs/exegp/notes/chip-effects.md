# EXEGP (A89J): chip effect handlers — first leads

This is a lead note. The table below is not yet proved to be the chip effect dispatch.
`scripts/exegp_chipfx.py --check` asserts the numbers in this note.

## 1. A 255-entry code pointer table at 0x080309C4

The word at 0x080309C0 holds 0x080309C4 and is the only reference to the table. From
0x080309C4 come 255 words, all Thumb addresses, ending at 0x08030DC0. They hold 94
distinct values, so several ids share one handler.

| Item | Value |
|---|---|
| Header word | `0x080309C0` -> `0x080309C4` |
| Table start | `0x080309C4` |
| Entries | 255 |
| First entry | `0x08030DC0` |
| Last entry | `0x080335CC` |
| Distinct entries | 94 |

The four words at 0x080309C0..0x080309CC read as `080309C4 08030DC0 08030DF8 08030E2E`.
Every word after the first is a Thumb address inside 0x08030DC0..0x080335CC, and the
code there decodes as valid Thumb.

## 2. A candidate key: chip data field +14

The 16-byte chip data record (see [chip-data.md](chip-data.md)) has a byte field at
+0x0E. Its 249 values are exactly the range 0 to 173, with each value present, and 174
distinct values. That is the shape of an id column for a 174-entry table.

No other chip data field is a complete range: +10 is 1 to 5, +11 is 0 to 6, +15 is 0 to
9. So +14 is the only field that could index a table of effect ids.

## 3. Cross check

`scripts/exegp_chipfx.py --check` asserts these three facts. The 174 used ids map to 93
distinct handlers of the 94 in the table. No used id maps to the unused handler.

## 4. What is not proved

- **The link.** No code that reads 0x080309C4 was found. The one dword reference is the
  header word at 0x080309C0.
- **The handler meanings.** No handler was disassembled and named.
- **The count.** 255 table entries against 174 used ids leaves 81 entries unused.