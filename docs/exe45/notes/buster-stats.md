# EXE4.5 buster stats (`BR4J`)

Read 2026-12-14 from `BR4J`. NaviStats `+0x05`, `+0x06` and `+0x07` are the buster's attack, its rapid and its charge. A new block from `0x0800E27E` is cleared for `0x40` bytes and the stores that follow do not touch these three, so they stay 0. None of the 35 calls of `NaviStats_SetByte` has `mov r1, #5`, `#6` or `#7` in the eight halfwords before the call. The per-navi bytes that do differ are `gNaviBusterLevel` (navis.md), not these three.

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

| Row | col 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 |
| 1 | 120 | 100 | 85 | 70 | 60 |
| 2 | 180 | 160 | 140 | 120 | 100 |
| 3 | 160 | 140 | 120 | 100 | 80 |
| 4 | 210 | 190 | 170 | 150 | 130 |
| 5 | 180 | 160 | 140 | 120 | 100 |
| 6 | 170 | 150 | 130 | 110 | 90 |
