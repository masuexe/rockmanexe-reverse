# Playable navi HP (BR4J, checked 2026-12-18)

At `0x08030350`, the current navi number from `0x08000CEC` indexes the words at
`0x0803038C`. The result plus ten times the value returned by `0x080302F8(0x21)`
is written to [r10+0x44] fields 0x14 and 0x16, [r10+0x40] fields 0x20 and
0x22 and NaviStats halfwords 0x32 and 0x34.

`0x08000F88` reads the halfword for r0 at `0x08000F94`. The check at
`0x08000FC2` returns 1 when [r10+0x44] field 0x16 is already at or above
that value. The recomputation itself does not clamp. The two unused IDs have
a zero limit. These tables are distinct from the fallback at `0x0800EEF0`.

| ID | Base | Limit |
|---|---|---|
| 0 | 100 | 1000 |
| 1 | 100 | 900 |
| 2 | 200 | 1300 |
| 3 | 100 | 1000 |
| 4 | 200 | 1200 |
| 5 | 300 | 1400 |
| 6 | 200 | 1400 |
| 7 | 200 | 1000 |
| 8 | 100 | 1000 |
| 9 | 300 | 1300 |
| 10 | 100 | 1100 |
| 11 | 100 | 1000 |
| 12 | 300 | 1500 |
| 13 | 100 | 0 |
| 14 | 100 | 0 |
| 15 | 100 | 900 |
| 16 | 200 | 1200 |
| 17 | 300 | 1300 |
| 18 | 300 | 1300 |
| 19 | 100 | 900 |
| 20 | 100 | 1400 |
| 21 | 100 | 1500 |
| 22 | 300 | 1300 |
