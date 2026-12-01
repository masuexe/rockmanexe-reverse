# EXE3 Timing Guard (`タイミングガード`) Mechanics

Verified against `A6BE` (White US) and cross-checked against `A6BJ` (White JP, byte-identical at `0x080B11B2..0x080B1296`).

## Overview

Rockman EXE 3 / Mega Man Battle Network 3 has no screen-dimming Cut-In (TFC) mechanic. Instead, during any screen-dimming attack (`IsDimmed()` `0x080149BE != 0`), Battle MegaMan runs `BattleMegaMan_DimmedUpdate` (`0x080B089C`), which implements **Timing Guard**: pressing Back (`LEFT` for Side 0, `RIGHT` for Side 1 after the link-battle side-1 horizontal input mirror in `0x0800710C`) opens a **3-tick active guard window** that ceiling-halves incoming damage, followed by a **30-tick cooldown**.

## Verified Addresses (`A6BE`)

| Address | Symbol | Role |
| :--- | :--- | :--- |
| `0x080B089C` | `BattleMegaMan_DimmedUpdate` | Dimmed-state update dispatched from `0x080B54EE` (`obj+0x2E & 0x04`); ticks Timing Guard timer, handles dimming shake & hit flag clear, runs Timing Guard input poll, and clears Timing Guard state on undim |
| `0x080B0932` | `BattleMegaMan_TimingGuardInput` | Reads newly pressed dimmed joypad (`[ai+0x3E]`) against `TimingGuardKeyTable[side]` (`0x080B095C`: `[0x20, 0x10]`); when `[ai+0x12] == 0`, sets `[ai+0x12] = 3` and sets collision flag `0x10` (`coll[+0x05] |= 0x10`) |
| `0x080B095C` | `TimingGuardKeyTable` | 2-byte table `[0x20, 0x10]` (`LEFT` for side 0, `RIGHT` for side 1 — player-perspective Back after `0x0800710C` mirrors side 1's `LEFT`/`RIGHT`) |
| `0x080B095E` | `BattleMegaMan_TimingGuardTick` | Ticks signed `i8` timer at `[ai+0x12]`: if `> 0`, decrements and on reaching `0` sets `-30` (`0xE2`) and clears `coll[+0x05] & 0x10`; if `< 0`, increments toward `0` |
| `0x080B4BF0` | `BattleMegaMan_HitIntake` | Tests `coll[+0x05] & 0x18` (`0x08` Block \| `0x10` Timing Guard) right after hit collection (`0x080AF0C8`) and before traps/barriers/weakness; calls `0x080B55B8` to halve damage; when `coll[+0x05] & 0x10` is set and halved sum `!= 0`, spawns `SimpleFx[0x20]` (`14-05` anim `10`, pal `0`, `z = 0`, 5 frames × 2t = `10t`, `r4 = (side << 15) + 0x20`) and plays SFX `0x109` |
| `0x080B55B8` | `BattleMegaMan_HalveElementDamage` | Ceiling-halves all 6 element damage halfwords (`coll+0x1A..+0x24`) via `(d + 1) >> 1` and stores their sum into `coll+0x18` |

## Frame-Exact Execution Order

Within `BattleMegaManUpdate` (`0x080B04EC`) each tick while dimmed:

1. **Hit Intake (`0x080B4BF0`)**:
   - Collects hits (`0x080AF0C8`) and spawns normal hit sparks (`0x080AF36C`).
   - Tests `coll[+0x05] & 0x18` (`0x08` = Block, `0x10` = Timing Guard).
   - If set, calls `BattleMegaMan_HalveElementDamage` (`0x080B55B8`): each of the 6 element buckets (`+0x1A`..`+0x24`) becomes `(d + 1) >> 1`, summed into `coll[+0x18]`.
   - If specifically `coll[+0x05] & 0x10` (Timing Guard) is set and `coll[+0x18] != 0`:
     - Spawns `SimpleFx[0x20]` (`0x080EDB88 + 0x20*4` → sprite `14-05`, anim `10`, palette `0`, 10 ticks) at `(obj.x, obj.y, z = 0)` with `r4 = (side << 15) + 0x20`.
     - Plays SFX `0x109` (`0x080B4C34..0x080B4C38`).
   - Proceeds to traps (`0x080B4FCC`), barriers (`0x080B4DB8` → `0x080AD890`), and weakness/final sum (`0x080AD806`). Thus Timing Guard applies **before** barriers and stacks with Holy Panel halving.
2. **Dimmed Update (`0x080B089C`)**:
   - Calls `BattleMegaMan_TimingGuardTick` (`0x080B095E`) on signed `i8` `[ai+0x12]`:
     - `timer > 0`: `timer -= 1`; if `timer == 0`, sets `timer = -30` and clears `coll[+0x05] &= ~0x10`.
     - `timer < 0`: `timer += 1` (cooldown counting back up toward `0`).
   - Checks `coll[+0x18] != 0` (dimming hit taken this tick):
     - Starts 30-tick dimming shake (`obj+0x18 = 4`, `obj+0x19 = 30`).
     - Clears `coll[+0x05] &= ~0x10` immediately (`0x080B08BA`) so subsequent hit ticks cannot reuse the same guard press.
     - *Quirk (present in both `A6BE` `0x080B08B4` and `A6BJ` `0x080B11CA`)*: writes `0` to `[r7 + 0x12]` where `r7` still holds `coll` (`[r5 + 0x50]`) rather than `ai` (`[r5 + 0x68]`), leaving `[ai+0x12]` untouched so the remaining window ticks still expire into the `-30`-tick cooldown.
   - Runs substate (`0` idle or `4` shaking) — **both** call `BattleMegaMan_TimingGuardInput` (`0x080B0932`):
     - If `[ai+0x3E]` (`dimmed_pad.pressed`) has `TimingGuardKeyTable[side]` and `[ai+0x12] == 0`, sets `[ai+0x12] = 3` and `coll[+0x05] |= 0x10`.
   - When `IsDimmed()` becomes `0` (`0x080B08C8..0x080B08EA`), clears `[ai+0x12] = 0` and `coll[+0x05] &= ~0x10`.
