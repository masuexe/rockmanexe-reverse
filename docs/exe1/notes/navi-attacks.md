# EXE1 dimmed attacks and Navi timing

Verified on AREE and AREJ on 2026-12-12. Addresses are given in US / JP order. Measurements below use mGBA 0.10.2 and a temporary RAM encounter with MegaMan at (2, 2) and one target at (5, 2). The clock starts at the first frame of the summoned actor. Captures record the actor, attack and effect pools after each video frame. Adjacent object slots can initialize in the same frame. A child allocated behind the iterator waits a frame.

## QuickBox and PanelHitbox wait for dimming to end

The attack dispatcher at `080036D4` / `080036C4` tests active bit 0. At `080036F0` / `080036E0` it reads `gDimController[7]`. An active dim skips objects without bit 2. `SpawnAtk18_QuickBox` stores `09h` at `08071904` / `08071668`. `SpawnAtk19_PanelHitbox` uses the same flags at `080719C8` / `0807172C`. Their visual parents can run while the hitboxes stay at lifecycle zero. This gate is distinct from `IsBattleFrozen`.

Actor and attack pool records use byte 1 for the kind (`0800337C` / `0800336C` and `080036A4` / `08003694`). Byte 3 is the slot. The dispatcher reads byte 1 to index the jump table.

### ShadoMan

All three throws pick the opposing player in a link battle. The clones enter for 6 ticks, then throw at offsets 26, 36 and 46. A hitbox appears on the target at offsets 41, 51 and 61. The first clone finishes at 112. All three boxes remain in init until the dim clears at 161. The next intake sees one combined Null bucket. Mercy starts on that intake.

To verify the player intake separately, redirect the three waiting boxes to the local player's panel, set the attacking side to 1 and the mask to `88h`. The results below use 1,000 initial HP, normal armor and no shield. The IronBody run sets bit `40h` at actor offset `6Ch`. Both ROMs gave the same result.

| Chip | Null bucket | HP after intake | Mercy timer | HP with IronBody |
| --- | ---: | ---: | ---: | ---: |
| ShadoMan | 240 | 760 | 78 | 970 |
| ShadoMn2 | 270 | 730 | 78 | 966 |
| ShadoMn3 | 300 | 700 | 78 | 962 |

## NumbrMan and TimeBom

`PickFrontEnemyTile` at `08001454` / `08001444` is called by NumbrMan at `0805FCD6` / `0805FA7E` and by TimeBom. It fixes the first column with a solid opposing tile. Rows are collected from 3 to 1. The first pass rejects occupied panels (exclude `0C30h` or `0C32h` by side). With no matches it repeats in the same column with only the solid and owner predicates. `GetPositiveSignedRNG() % count` chooses a row, even for a single candidate. With no eligible column the routine returns zero.

The die appears at offset 60 and waits 30 ticks before its roll. `08073E42..08073E70` / `08073B9E..08073BCC` start three Eff11 chains, one per row at the selected column. The effects advance horizontally in the caller's direction. The initial value 8 at `0807DD62` / `0807DABE` is unused for propagation. The animation-end flag test at `0807DE0C` / `0807DB68` controls the next spawn at `0807DE24` / `0807DB80`. Sprite 206 animation 0 has 17 ticks. The next effect is created on the last tick. In one trace columns 4, 5 and 6 were allocated at offsets 293, 309 and 325, with the last column initializing one tick later.

## StoneMan

The counter at offset `1Eh` starts at 4 (`08061CEC` / `08061A94`) and is decremented before each potential cycle at `08061D2E` / `08061AD6`. A zero exits, so exactly three volleys drop at offsets 101, 262 and 423. The size of each is at most 3, 4 or 5 by tier. The one summed strike per occupied tile is queued at offset 485. The counter index is `60h + (row - 1) * 8 + col` at `08061E1A` / `08061BC2`.

`SpawnAtk26_StoneRock` sets height to 80 px (`08073A3C` / `08073798`). The fall starts with zero vertical velocity at `0807393C` / `08073698`. Each tick subtracts 2400h from the 16.16 velocity before integrating it. Height reaches the 18 px threshold on tick 30. Four fragments each draw an animation with `(GetRNG() & 3) + 1`. The four velocity pairs are at `080739FC` / `08073758`.

## Other summon timings

- ProtoMan writes destination row 2 at `0806A302` / `0806A07E` after subtracting one facing step from the front target's column. Intermediate warps can keep the caller's row.
- PharoMan retreats at 1 px per tick until both endpoints at x ± 15 are outside the viewport. `08001898` / `08001888` accepts either endpoint in the interval [-120, 119]. From column 2 on the left the first coffin appears at offset 110. Successive coffins are 60 ticks apart.
- MagicMan casts the orb at offset 22 and starts the circle at 52. In the sample, circles appear at offsets 52, 66 and 80. The timer includes the first update. The normal strike is queued 36 ticks after the last circle appears.
- BombMan releases at offset 76. The parabolic step at `0807AAF0` / `0807A84C` returns 54 ticks for initial velocity `28000h` and gravity `-1800h`. The bomb lands at offset 131. The 60-tick fuse reaches zero at 191. The first four branches appear at 198 on update 8.
- Bass picks one of four 16-byte records via `GetPositiveSignedRNG() & 3` at `0806E1A6` / `0806DF22`. Each of indices 0 through 14 supplies one literal row at `0806E1CE` / `0806DF4A`. A value of 3 selects the bottom row. The first wave starts at offset 108 and the last at 280, following 8, 12 and 16 tick waits five times. Segments propagate on update 7. The single 200-damage sweep is queued at offset 345.

## Dimming Attacks vs Obstacles (`Atk25`)

`ColAttr[9]` (actors) sets `0x00080010` / `0x00100020`, whereas `ColAttr[16]` (`Atk25` cubes/arena rocks) sets `0x00008800` on both sides (obstacle bit `0x0800`, no `0x00080000` / `0x00100000` actor bits). Before spawning `Atk18` / `Atk19`, EXE1 dimming attacks pre-filter panel flags with actor-only masks, so they never damage cubes or arena rocks:

- `[0x00100000, 0x00080000]` (opposing actor only): `WoodMan` (`Atk02` `0x0806FA64`), `GutsMan` (`Atk0E` `0x080708D2`), `StoneMan` (`StoneMan_ApplyHits` `0x08061EF0`), `NumbrMan` (`Eff11` `0x0807DDE0`), `PharoMan` (`Atk54` `0x0807A618`), `BombMan` (`Eff4A` `0x08081C08`), `Bass` (`Atk58` `0x0807AD50`), `GtsShoot` (`Act33` `0x08068368`), `Storm` & `2xHero` (`0x08001840`), `BloodSuk` (`Atk5A` `0x0807B330`), and `MagicMan` (`Atk56`).
- `0x00180000` (any actor, no obstacle): `FireMan` (`Atk11` `0x0807106C`), `ColorMan` (`Atk10` `0x08070E98`), `BgStrait` (`Act31` `0x0806807A`, `Atk41` `0x080774F8`).
- `[0x00100020, 0x00080010]` (opposing actor only): `IceMan` (`Atk2B` `0x080742B8`).
- `SharkMan` (`Act3D` `0x0806A57E` + `0x0806A5C4`) explicitly terminates a fin on obstacle bit `0x0800` (`bne 0x0806A5B0`) and tests `[0x00100000, 0x00080000]` before striking.

## Navi summon positions and broken panels

Verified on AREE and AREJ on 2026-12-28.

- **Unconditional summon / warp onto holes (no `panel_flags & 1` check)**:
  - `ColorMan` (`Dim23_ColorMan` `0x0809A84E` / `0x0809A572`): spawns `Act3A` at `([1, 6][field^side], 2)` and both `Act3B` ColorBalls at rows `3` and `1` without testing solidity.
  - `Roll` (`Roll_FindFrontTarget` `0x08067F16` / `0x08067C92`) and `ProtoMan` (`ProtoMan_FindFrontTarget` `0x0806A2E6` / `0x0806A062`): warp to `(enemy_col - dir, enemy_row)` or `(enemy_col - dir, 2)` via `Panel_GetEnemyFront` without testing solidity.
  - `ShadoMan` (`Dim2B_ShadoMan` `0x0809B27A` / `0x0809AF7E`): spawns all three clones at `(edge_col, 1..3, z=24)` without testing solidity.
- **Solid-panel checks on summon or attack**:
  - `ColorMan` `Atk10` (`0x08070E82` / `0x08070BEA`): bit 7 (`0x84` Fire, `0x85` Aqua) skips the standard-tower solid check (`0x08070EC0` / `0x08070C28`) and tests only `1 <= col <= 6 && 1 <= row <= 3` (`0x08000E8C` / `0x08000E7C` -> `0x08000E88`), so **both ColorMan towers cross holes**.
  - `GutsMan` (`Dim07` `0x08098B8A` / `0x080988D6`): requires a solid caster-owned panel on the caster's row for spawn, and requires `(col + dir, row)` to be solid on slam (`0x080604D2` / `0x0806027A`); once launched, `Atk0E` sub `0` waves cross holes.
  - `SharkMan` (`Dim25` / `Act3D`): extra fins require `flags & 1` and `!(flags & 0x800)` at spawn, and all fins sink on broken panels or obstacles.
  - `WoodMan` (`Atk02`), `IceMan` (`Atk2B`), `StoneMan` (`StoneMan_EnemyMask`), `NumbrMan` (`PickFrontEnemyTile`), `PharoMan` (`PharoMan_PanelMask`), and `BombMan` (`Atk57` landing + `Eff4A` spread) require `flags & 1`; `FireMan` (`Atk11`), `MagicMan` (`Atk56`), `Bass` (`Atk58`), `PharoMan` laser, and `NumbrMan` `Eff11` waves cross holes.
