# EXE4.5 buster stats (`BR4J`)

Verified in BR4J on 2026-12-14 and 2026-12-18. NaviStats bytes `+5`, `+6`
and `+7` hold attack, rapid and charge. The work block cleared by
`0x0800E27E` has zeroes here. Link battles copy the selected navi's stored
stats over it, including attack.

## Link attack and BusterUPs

All three battle entries converge at `0x08006A48`, which calls
`0x080305C0`. This reads inventory item `0x22` through `0x080302F8`
and passes its count to `0x0800E374` as the value for byte 5.
The inventory uses 0x30-byte blocks at [r10+0x54] indexed by the current
navi number (byte 1 of [r10+0x40]). The reader returns zero if its check
at `0x080302FC` fails. The status menu also calls the update at `0x0803C18A`.

The write targets [r10+0x78] + navi * 0x40 via `0x0800E334`. It does not
go through the battle-side NaviStats_SetByte. `0x08008E4A..0x08008E5A`
copies this whole block into the outgoing link data. `0x08008EEC` installs
the received blocks for both sides, including [HP](navi-hp.md) and attack.

The map directory at `0x080739B0` has null gaps and a word 1 terminator.
Its non-null pointers lead to null-terminated arrays of map pointers.
Each map is a list of 12-byte entries ending with a zero type. See
`0x08073A94` for the traversal and `0x08073D0A` for the pickup lookup.
For type 3, byte 1 shifted right by three must match the navi ID.
The halfword at +2 identifies the pickup. The pointer at +8 leads to
an 8-byte reward with type 4 and word +4 equal to 0x22 for BusterUP.
The 44 fixed BusterUP entries are distributed as follows.

| Navi IDs (decimal) | Pickups |
|---|---|
| 1, 19 | 1 each |
| 2, 17 | 4 each |
| 0, 3–12, 15, 16, 18, 20–22 | 2 each |

MegaMan's records are `0x080710AC` and `0x08073630` (flags 0x1B9C and
0x1D09, map pairs A1/03 and B2/02). With 0, 1 or 2 pickups his
Controller-3 buster (`0x08023936`) deals 1, 2 or 3 and the charge shot
(`0x080239C4`) deals 10, 20 or 30 before modifiers. The pickup does
not set rapid or charge. `0x080280F0` loads the slot delay from the
[command table](controller3-navis.md), 60 ticks for MegaMan's charge shot.
Action 0x24 (`0x080B5FF4`) fires projectile row 6 when its phase timer
equals 1, using the attack block damage halfword directly. After five
ticks the recovery phase counts down the result of `0x0800BE9C`.

## 1. Attack, `+0x05`

`WeaponBuster` (`0x0800D7F2`) stores `+0x05 + 1` as the damage halfword and returns action 8. `WeaponChargedShot` (`0x0800D818`) stores that sum times 10 and returns action `0x24`. With `+0x05` at 0 the buster deals 1 and the charged shot deals 10.

`0x08023936` is the other buster fill, used from `0x080237B0` and `0x080237DC`. It passes 0 and `+0x05 + 1` to `0x08024270`. That routine reads NaviStats `+0x2B`. When `+0x2B` is 0 it returns the second argument. When `+0x2B` is not 0 and the first argument is 0 it returns 8. The result is the damage halfword, and the routine then requests action 8.

## 2. Rapid, `+0x06`

`0x0800BE9C` reads `+0x06` and passes it to `0x0800C044`, which walks with `0x0800A2E2` and counts steps, not past 5. The byte it returns is `0x08019C78 + rapid * 6 + count`. The caller at `0x080B4A64` stores that byte at its object's `+0x12`. Rows 0 to 4, the values a rapid of 0 to 4 names:

| Rapid | count 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 0 | 4 | 8 | 12 | 16 | 20 | 24 |
| 1 | 3 | 7 | 10 | 14 | 17 | 20 |
| 2 | 3 | 6 | 9 | 12 | 15 | 17 |
| 3 | 2 | 5 | 7 | 10 | 13 | 15 |
| 4 | 2 | 4 | 6 | 8 | 10 | 12 |

A new block's rapid is 0, so the row is the first.

## 3. Charge, `+0x07`

`0x0800C65E` returns at once when flag `0x1E30` is clear. When the flag is set, and AIData `+0x0E` is not `0xFF`, it stores a halfword at AIData `+0x34`. The same with `+0x0F` and `+0x36`. The halfword is at `0x08019800 + row * 10 + charge * 2`, the row being `+0x0E` or `+0x0F` and the column `+0x07`. Its callers are `0x0800E638` and `0x0800F1F8`.

Rows 0 to 6, five columns. A charge of 0 is the left column. Rows 7 through 19 are five copies of one number each, so the column does not change them: 120, 50, 60, 100, 40, 40, 70, 90, 30, 80, 120, 120, 80.

## 4. `+0x2B`

A new block leaves `+0x2B` at 0, with `+0x05`, `+0x06` and `+0x07`. The one store of the constant `0x2B` as a NaviStats offset is `0x08091064`, which writes 1. The same call also writes `+0x06` = 4, `+0x07` = 4 and `+0x0E` = 6.

That store is the second state of the routine at `0x08090F24`. A table of 23 such routines begins at `0x080033F4`, a zero word before it, one a navi in the roster order of navis.md. Navi 7, ブルース, is this one. Its first state counts `+0x20` down from `0x3C` and then sets `[r5 + 0x0A]` to 4. The second state finds that halfword already below 0 and writes the four bytes at once. It does not write them back to 0.

`0x0800E62C` is a general store: the byte at `[r5 + 0x54] + 0x48`, when it is neither 0 nor `0xFF`, is the offset, and the byte at `+0x49` is the value. Nothing in that routine forces the offset to `0x2B`.

While `+0x2B` is 0, a command keeps its damage halfword, and the buster fill `0x08023936` keeps `+0x05 + 1`. `OperatedCommand` (`0x080232A4`) reads `+0x2B` after the command routine returns. When that return is 2 and `+0x2B` is not 0, the damage halfword becomes 10. When the return is not 2, the halfword is shifted left by `+0x2B`. `0x08024270` returns 8 when `+0x2B` is not 0 and its first argument is 0, and returns its second argument otherwise.

| Row | col 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 120 | 100 | 85 | 70 | 60 |
| 2 | 180 | 160 | 140 | 120 | 100 |
| 3 | 160 | 140 | 120 | 100 | 80 |
| 4 | 210 | 190 | 170 | 150 | 130 |
| 5 | 180 | 160 | 140 | 120 | 100 |
| 6 | 170 | 150 | 130 | 110 | 90 |
