# EXE1 field summons, lock-on and contact effects

Checked on AREE and AREJ on 2026-12-12. All addresses below are ROM addresses in hex.

## Replacement

`ClearSideFieldSummon` at `08057294` / `0805703C` reads the side's stats at `[r10+20h]+side*70h`. If the pointer at `+50h` is present it sets the old object's byte at `+5` to one, enables its dimmed updates (bit 2 at `+0`), and clears that pointer. This runs **before** placement, even when the new summon cannot find a suitable panel. The four obstacle entries for cubes and mines are independent.

| Chip family | AREE call | AREJ call | Wait then hold in frames |
| --- | --- | --- | --- |
| TimeBom | 08099070 | 08098DAC | 21 + 60 |
| Cloud | 08099730 | 08099464 | 21 + 48 |
| Anubis | 08099A58 | 0809978C | 21 + 96 |
| Candle | 08099D24 | 08099A58 | 0 + 60 |
| Remobit | 08099F40 | 08099C74 | 21 + 96 |
| Snakegg | 0809AE96 | 0809AB9A | 48 + 60 |
| Dynamyt | 0809AFEE | 0809ACF2 | 48 + 60 |
| Lockon | 0809B798 | 0809B49C | 21 + 96 |

## Remobit patrol and strike

`Atk39_RemobitDrone` starts in the far column in row 1 at height 40. It descends one pixel per frame. The route check at `080765E4` / `08076340` accepts a column with any enemy-owned panel, even if a particular panel along that path cannot be struck. The strike check at `08076632` / `0807638E` requires bit 0 (solid), enemy ownership by bit 1 and a clear mask of `0810h` for side 0 or `0820h` for side 1. No enemy body is required. Empty ground can therefore be targeted and broken. There are 30 frames of windup and 30 frames of recovery.

## Lockon moving target

`Atk53` moves 2 px per tick for 20 ticks per column on entry. The field scan lasts up to 300 ticks and uses the first byte of each pair of `LockonReticleStepTable`, giving 15, 12 and 9 ticks per hop. The scan reverses its horizontal direction at the ends and attempts a row change. After lock, `0807A24C` / `08079FA8` keeps copying the tracked object's two panel bytes at `+18h` to the cursor.

`Atk59` waits 60 frames, rises for 16 and holds for 30. At `0807B024` / `0807AD80` it snapshots the cursor coordinates into its own `+6,+7`. The shooting routine at `0807B04C` / `0807ADA8` fires every ten frames at this stored position. **After** spawning the shot, it samples the cursor again at `0807B092` / `0807ADEE`. A target moving during that interval can dodge a shot without escaping the rest of the ten-shot burst.

## Snakegg2 and IceMan

The Snakegg attribute bytes at `0807974F` / `080794AB` are 25, 48 and 25 in decimal. `ColAttr[48]` is `00800050h` / `008000A0h` by side in both games. Bit `00800000h` calls `Act00_SetDrain` at `08056FD4` / `08056D7C`. Snakegg2 therefore inflicts the same 600-frame, 10-HP-per-step Drain as the electric orbs.

IceMan uses `ColAttr[22]` with bit `00200000h`. This sets the mashable lock flag `obj[+6Ch] |= 20h`. The handler at `08056914` / `080566D4` sets a ten-frame transition, then writes `150 << 2` (600) to the halfword at `+1Ch` at `08056968` / `08056728`. In phase 8, `080568C6` / `08056686` decrements that signed timer by `1 + 10 * popcount(navi[+20h] & F3h)`. The mask includes A, B and all four directions.

## Placement and drain counters (AREE)

- TimeBom draws its row at `080014D8`. The generator at `080018D0` returns the updated state shifted right by one. The remainder indexes the rows collected from bottom to top.
- Mine at `08075874` uses the row-major scanner `08000EE8` (rows 3, 2, 1 and columns 1 through 6 on either side). It swaps 20 pairs via `08000B2C`, including equal indices. The initial coordinate comes from entry zero. At `08075912` the low two counter bits give two visible ticks followed by two hidden ticks. After four ticks the next index is the stop count modulo the list size. Stop 15 arms the mine on the last tile. There is no extra visible placement during the controller's 30-tick hold.
- Remobit loads the three 16.16 steps from `08077110`. The first drone update sets height 40, the next 40 subtract one each, and `0807654C` loads the 30-tick windup on a separate update. The controller retains the looping Eff00[40] handle at offset 68h and frees it at `08077174`.
- Anubis calls `080562BC` at `08076A20`. Incrementing the counter and shifting it right sets carry on **odd** counts. The carry-clear branch skips the poison signal on even counts. At count 16 the mist routine shuffles enemy solid panels with one pair swap per candidate, then takes the first entry.
