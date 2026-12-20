# BR4J per-navi visual & attack offset tables

Verified 2026-12-19 from the JP ROM (`BR4J`).

All playable navis use `NaviStats +0x23` (indices `0..22`, with `13..14` reserved/unused) to index
23-entry signed `(dx, dz)` or `(dx, dy)` offset tables. Horizontal `dx` is multiplied by
`ActorSideSign` (`0x0800B3E4`, `1 - 2 * alliance`, independent of sprite flip) unless noted.

## 1. Barrier & aura visual offsets (Effect 7, `0x080AB428`)

At `0x080AB4FE..0x080AB54A`, Effect 7 copies the owner's `(x, y, z)`, subtracts `2` pixels from both
`y` and `z`, then indexes one of two 23-entry `(s8 dx, s8 dz)` tables by `NaviStats +0x23`:

- **`0x080AB56C`** (`gAuraVisualOffsets`): barrier type `>= 6` (auras such as LifeAura)
- **`0x080AB59A`** (`gBarrierVisualOffsets`): barrier type `< 6` (Barrier, Barr100, Barr200, BlakBarr)

At `0x080AB48A..0x080AB49A`, `NaviStats +0x23 == 0` (RockMan) loads `hidden_parts` from the barrier
look table `0x080AB3E8[type]+4`, whereas any other navi (`!= 0`) stores `0x02000000` (part 6).

| idx | Navi | Aura `0x080AB56C` `(dx, dz)` | Barrier `0x080AB59A` `(dx, dz)` |
|---:|---|---:|---:|
| 0 | RockMan | `(0, 0)` | `(0, 0)` |
| 1 | Roll | `(0, 8)` | `(0, 8)` |
| 2 | GutsMan | `(0, 0)` | `(0, 0)` |
| 3 | WindMan | `(0, 16)` | `(0, 16)` |
| 4 | SearchMan | `(0, 6)` | `(0, 0)` |
| 5 | FireMan | `(0, 8)` | `(0, 8)` |
| 6 | ThunderMan | `(0, 8)` | `(0, 8)` |
| 7 | Blues | `(0, 0)` | `(0, 0)` |
| 8 | NumberMan | `(0, 8)` | `(0, 8)` |
| 9 | MetalMan | `(0, 16)` | `(0, 12)` |
| 10 | JunkMan | `(3, 8)` | `(3, 0)` |
| 11 | AquaMan | `(0, 0)` | `(0, 0)` |
| 12 | WoodMan | `(0, 10)` | `(0, 10)` |
| 13 | *(unused)* | `(0, 0)` | `(0, 0)` |
| 14 | *(unused)* | `(0, 0)` | `(0, 0)` |
| 15 | StarMan | `(0, 12)` | `(0, 12)` |
| 16 | ShadowMan | `(0, 32)` | `(0, 20)` |
| 17 | KnightMan | `(0, 24)` | `(0, 24)` |
| 18 | NapalmMan | `(0, 14)` | `(0, 10)` |
| 19 | IceMan | `(3, 0)` | `(3, -3)` |
| 20 | ElecMan | `(0, 16)` | `(0, 16)` |
| 21 | PlantMan | `(0, 14)` | `(0, 12)` |
| 22 | Forte | `(0, 13)` | `(0, 13)` |

## 2. Status visual offsets (Effect 6, `0x080AB288`)

At `0x080AB338..0x080AB362`, Effect 6 (confusion/blindness mark over a navi) reads
`gStatusVisualOffsets` (`0x080AB394`, 23 × `(s8 dx, s8 dz)`):

| idx | `(dx, dz)` | idx | `(dx, dz)` | idx | `(dx, dz)` |
|---:|---:|---:|---:|---:|---:|
| 0 | `(8, 50)` | 8 | `(0, 56)` | 16 | `(0, 84)` |
| 1 | `(0, 56)` | 9 | `(0, 64)` | 17 | `(0, 75)` |
| 2 | `(0, 48)` | 10 | `(8, 48)` | 18 | `(0, 64)` |
| 3 | `(-4, 74)` | 11 | `(0, 40)` | 19 | `(4, 41)` |
| 4 | `(8, 56)` | 12 | `(0, 72)` | 20 | `(0, 72)` |
| 5 | `(0, 64)` | 13 | `(0, 0)` | 21 | `(0, 64)` |
| 6 | `(0, 56)` | 14 | `(0, 0)` | 22 | `(10, 64)` |
| 7 | `(4, 48)` | 15 | `(0, 64)` | | |

## 3. BugChain mark (`0x080AF9F4`) and BugCurse (`0x080A427C`)

- **BugChain mark** (Effect `0x40`, sprite `0C-32`, `0x080AF9C4` -> `gBugChainOffsets` `0x080AF9F4`):
  23 × `(s8 dx, s8 dz)` indexed by the target navi's `NaviStats +0x23`.
- **BugCurse** (Attack `0x80`, sprite `0C-3F`, `0x080A4244` -> `gBugCurseOffsets` `0x080A427C`):
  23 × `(s8 dx, s8 dz)` indexed by the opposing navi's `NaviStats +0x23`.

| idx | BugChain `0x080AF9F4` `(dx, dz)` | BugCurse `0x080A427C` `(dx, dz)` |
|---:|---:|---:|
| 0 | `(0, 0)` | `(0, 0)` |
| 1 | `(-2, 12)` | `(0, 10)` |
| 2 | `(-4, 3)` | `(0, 0)` |
| 3 | `(-5, 21)` | `(-4, 24)` |
| 4 | `(0, 6)` | `(0, 8)` |
| 5 | `(0, 12)` | `(0, 16)` |
| 6 | `(-2, 8)` | `(0, 10)` |
| 7 | `(0, 3)` | `(0, 4)` |
| 8 | `(0, 3)` | `(0, 4)` |
| 9 | `(-3, 18)` | `(0, 18)` |
| 10 | `(0, 0)` | `(0, 0)` |
| 11 | `(0, -5)` | `(0, -8)` |
| 12 | `(-2, 13)` | `(-2, 13)` |
| 13 | `(0, 0)` | `(0, 0)` |
| 14 | `(0, 0)` | `(0, 0)` |
| 15 | `(0, 10)` | `(0, 10)` |
| 16 | `(4, 26)` | `(0, 18)` |
| 17 | `(0, 16)` | `(0, 10)` |
| 18 | `(0, 13)` | `(0, 10)` |
| 19 | `(0, -6)` | `(0, -5)` |
| 20 | `(20, 9)` | `(0, 10)` |
| 21 | `(0, 13)` | `(0, 13)` |
| 22 | `(9, 20)` | `(0, 10)` |

## 4. Elem chips (`0x080B77EC`) & FireSoul flame (`0x080B58B4`)

Action `0x60` (`0x080B7720`, ElemFlar/ElemIce/ElemLeaf/ElemSand/ElemDark) and Action `0x19`
(`0x080B581C`, FireSoul flame) share the same 23-entry `(s8 forward_offset, u8 z_height)` table:

- `0x080B77EC` (`gElemFlameOffsets`) and `0x080B58B4` (`gFireSoulFlameOffsets`):
  - `0`: `(-4, 26)`, `1`: `(-13, 36)`, `2`: `(-4, 27)`, `3`: `(-10, 34)`, `4`: `(-4, 32)`,
    `5`: `(-10, 30)`, `6`: `(-10, 32)`, `7`: `(-7, 27)`, `8`: `(-10, 25)`, `9`: `(-7, 34)`,
    `10`: `(-3, 16)`, `11`: `(-13, 12)`, `12`: `(-3, 36)`, `13..14`: `(0, 0)`,
    `15`: `(-17, 35)`, `16`: `(-7, 57)`, `17`: `(-8, 45)`, `18`: `(-4, 40)`,
    `19`: `(-10, 16)`, `20`: `(-10, 46)`, `21`: `(-10, 42)`, `22`: `(-7, 42)`.

## 5. Other per-navi offset tables

- **Charge glow** (`0x080AB220`, Effect 5): see [charge-glow.md](charge-glow.md).
- **Guard shield** (`0x080B61D4`, Action `0x25`): see [navi-weapon-actions.md](navi-weapon-actions.md).
- **Chip icons** (`0x0800C3F4`), **Controller-3 plus label** (`0x08016620`), and **Real Operation reticle** (`0x080B40FC`):
  note that `0x080B40FC` differs from `0x0800C3F4` on ThunderMan (`-60` vs `-72`) and StarMan (`-60` vs `-65`),
  and `0x08016620` has its own per-navi `(dx, dy)` rather than a constant `-8` shift from `0x0800C3F4`.
