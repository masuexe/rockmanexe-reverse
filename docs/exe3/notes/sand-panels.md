# EXE3 Sand Panels (`type 10`, Flag `0x00010210`)

Verified against `A6BE` (Mega Man Battle Network 3 White US, 2026-12-03).

## Overview & Common Myths

Unlike EXE4's `pitfall` panel (which shares panel slot `10` / flag bit `0x0200` and traps grounded Navis until the panel crumbles after 190t), EXE3 Sand panels **never** permanently trap a Navi and **never** expire on a timer:

- `PanelUpdateTick` (`0x0800B218..0x0800B24A`): only `Broken` (`kind = 1`) and `Cracked` (`kind = 3`) auto-mutate on timers; `Sand` (`kind = 10`) resets `[panel+0x0C] = 0x258` and stays Sand indefinitely unless cleared by panel-changing effects or Wind gusts (`AttackObj 0x1E` `0x080D9078`).
- `Object_CanMove` (`0x080ADA34`): checks `[obj+0x2E] & 0x020A` only (`0x08` Immobilized plus moving/sliding flags). It does **not** test the panel under the Navi, so spawning on a Sand panel lets the Navi step away immediately.

## Landing Hold (`BattleMegaMan_CheckPushSlide`, `0x080AD5D8`)

Sand only immobilizes a Navi on **move/slide completion** (`[obj+0x2E] & 0x40`, set at normal step arrival `0x080B0D4A` and slide step arrival `0x080B084E`), gated by `!IsTimeFreeze` (`0x080149BE` at `0x080AD5DA`):

1. **Pre-checks (`0x080AD5E2..0x080AD5F4`)**:
   - Aborts if `[obj+0x2E] & 0x0208 != 0` or `[obj+0x2E] & 0x2E28 != 0`.
2. **Immunities (`0x080AD5FC..0x080AD60C`)**:
   - `[obj+0x2E] & 0x90 != 0`: `FlotShoe` (`0x10`, set when `NaviStats[0x02] > 1` at `0x080B03C8..0x080B03DE`) or `Invulnerable` (`0x80`).
   - `[coll+0x34] & 0x00200000 != 0`: floating collision self-bit, set in `CollisionSetup` (`0x080ACA38`) using `BattleMegaMan` collision row `0x61` (`0x080AF824` = `0x20A00000` / `0x10600000`) whenever `NaviStats[0x02] != 0` (`0x080B03C8..0x080B03E4`). This covers **both `ShdwShoe` (`ns[0x02] = 1`) and `FlotShoe` (`ns[0x02] = 2`)**.
   - **`AirShoes` (`[obj+0x2E] |= 0x4000`, `0x080B03F2`) is NOT immune** to Sand hold.
3. **Existing-status guard (`0x080AD60E..0x080AD612`)**:
   - Skips if `[obj+0x2E] & 0x1C08 != 0` (already Paralyzed / Frozen / Confused / Immobilized), so a longer pre-existing `IMMOBILIZED` timer is never overwritten down to 14t.
4. **Sand flag check & hold application (`0x080AD614..0x080AD63C`)**:
   - Tests `[obj+0x80] & 0x0200` (cached panel flags at current tile from `0x080B4C3C..0x080B4C46`).
   - Sets `[obj+0x2E] |= 0x08` (`IMMOBILIZED`) and `[obj+0x32] = 0x0E` (**14 ticks**).
   - Calls `SpawnSimpleEffect` (`0x080EDD90`) at `obj.pos` with `r4 = 0x0401`:
     - Row `0x01` of `SimpleEffectSpriteTable` (`0x080EDB88`) = sprite `14-02`, `anim = 1` (8 frames × 2t = **16 ticks**).
     - High byte `0x04` selects **palette `4`** (golden sand puff) via `0x080EDD1A..0x080EDD20`.
   - Branches past Ice slide (`0x080AD63C -> 0x080AD666`), interrupting slides on Sand.

## Immobilize Timer Countdown (`MegaMan_TickImmobilize`, `0x080B542E`)

- Dispatched from `0x080B5390 -> 0x080B539A` when `[obj+0x2E] & 0x08 != 0` outside time-freeze.
- Decrements `[obj+0x32]` strictly by `1` per tick (unlike Freeze `0x080B53E2` and Bubble `0x080B5414`, which check `[ai+0x22]` button-mashing).
- When `[obj+0x32] <= 0`, clears `[obj+0x2E] &= ~0x08` and resets `[obj+0x32] = 0`.

## Obstacles (`ObstacleSlideFullRow`, `0x080AFED2` / `0x080AFF5C`)

- Both initial slide check (`0x080AFF22..0x080AFF28`) and continuation (`0x080AFFA8..0x080AFFAE`) call `0x0800BF06` with `req = 0x00000010` (solid) and `forbid = 0x08000000` (neutral obstacle) only.
- Cubes and other sliding obstacles pass across Sand panels without stopping or spawning Sand dust.
