# EXE3: Style Change, Starting Barriers & Invis FX

- **Verified ROM**: `A6BE` (White US)
- **Audit date**: 2026-11-29 ~ 2026-11-30
- **Key addresses (`A6BE`)**:
  - `0x0804735E` — `NaviStatsInit`
  - `0x080B048C..0x080B04B2` — `BattleMegaManInit` (starting barrier setup)
  - `0x080B1FB6` (`0x080B1FF4`) — Shared Invis chip & Shadow Style Invis charge-shot handler
  - `0x080EDB88` / `0x080EDCD8` — `Effect 0x00` (`SimpleEffectSpriteTable` + `Effect00_SimpleFx`)
  - `0x080EDFF4` / `0x080EE198..0x080EE1D4` — Barrier visual table & update (`0x080EE1C0` instant despawn)

## 1. Shield Style vs `FirstBar` Starting Barrier (`0x080B048C..0x080B04B2`)

- **Shield Style alone (`0x080B04A2..0x080B04B0`)**: Starts battle with a **10 HP green `Barrier`** (`ID = 1`, `palette = 0`), **NOT** a 100 HP `FirstBar`.
- **`FirstBar` / `HubBatc` (`0x080B048C`)**: Upgrades/sets the starting barrier to **100 HP blue barrier** (`ID = 8`).

## 2. Barrier Visual `0c-04` Animation & Break (`0x080EDFF4` / `0x080EE198`)

- Sprite archive `0c-04` has only **5 animations (`0..4`)** — there is **no `anim 5`**.
- `anim 4` (used by `Barrier` / `Barr100` / `Barr200`) has an appear/loop period of **22 frames** (`up_steps = 22`).
- In `BarrierVisualTable` (`0x080EDFF4`), `anim 4` has break-animation field `+0x04 = 0` (`down_steps = 0`).
- At `0x080EE1C0`, when barrier HP drops to 0 and `+0x04 == 0`, the game **immediately frees/destroys the visual object** rather than switching to a shatter animation.

## 3. Shadow Style Invis Charge Shot & Invis Chip FX (`0x080B1FB6`)

- Both the `Invis` chip and Shadow Style's Invis charge shot share `0x080B1FB6`.
- At `0x080B1FF4`, it spawns `Effect 0x00` (`0x080EDCD8`) with table index `0x13` from `0x080EDB88`:
  - Sprite: **`0c-06`** (green vertical rising light beams, same archive as heal effect), `anim = 0`, `palette = 0`.
  - Duration: 8 frames × 2 ticks = **16 ticks**.
  - (Not `14-02` `small-puff` smoke!)

## 4. Aura Timers Do NOT Stop During Dimming Time-Freeze (`0x080AD890`)

- **Verified ROMs**: `A6BE` (`0x080AD890`), `A3XE` (`0x080AD988`), `A6BJ` (`0x080AE1B8`), `A3XJ` (`0x080AE2B0`) — byte-for-byte identical across all 4 versions (audit date: 2026-12-02).
- **Dispatch chain (`A6BE`)**:
  1. `BattleObjUpdateLoop` (`0x08002F10`):
     - When paused (`[[r10+0x8]+0x9] != 0`, e.g. Custom Screen), skips objects lacking `obj[0] & 0x04`. Pool 1 Actors default to `obj[0] = 0x19` (`0x0800300C`), so Actors pause during Custom Screen.
     - When dimming time-freeze is active (`IsTimeFreeze` `0x080149BE`, `[[r10+0xC]+0x16] & 1`, set by `DimmingEffectDispatch` `0x08008E6C`), runs all objects with `obj[0] & 0x10 != 0`. Because Pool 1 Actors have `0x19` (bit `0x10` set), `BattleMegaManUpdate` (`0x080B04EC`) runs every frame during dimming.
  2. `BattleMegaManUpdate` (`0x080B04EC`) calls `BattleMegaMan_HitIntake` (`0x080B4BF0`, at `0x080B0514`) and `BattleMegaMan_SyncBarrierVisual` (`0x080B4F84` → `0x080B5478`, at `0x080B0518`) **before** checking `IsTimeFreeze` at `0x080B051C` (which skips status timers `0x080B5390` and mercy/Invis timers `0x080B5270`; Shadow/Mole `0x080B52E8` separately skips decrement via `obj+0x2E & 0x4`).
  3. Inside `BattleMegaMan_HitIntake` (`0x080B4BF0`), after only checking `IsBattleOver` (`0x0801493A`, `[[r10+0xC]+0x10]`) and active collision (`[coll+0x01] != 0 && [coll+0x38] != 0`), it calls `BattleMegaMan_ProcessDamageAndBarrier` (`0x080B4DB8`), which runs panel intake (`0x080AF22A`, which *does* check `IsTimeFreeze` at `0x080AF240` to skip lava/poison/grass), sums element damage, and calls `BarrierHandler` (`0x080AD890`) with **no `IsTimeFreeze` check**.
     - Note: Navi-summon hiding (`0x0800137E`) only clears sprite visibility bit `0x02`, leaving `[coll+0x01]` active, so even the summoning MegaMan's own Aura continues ticking during their own Navi summon.
     - Enemy/Boss hit intake (`0x080AD476` → `0x080AD4AE`) calls the same `BarrierHandler` (`0x080AD890`) without an `IsTimeFreeze` guard.
- **`BarrierHandlerTable` (`0x080AD8B0`, indexed by `coll+0x06` in steps of 4)**:
  - `0x00` (`0x080AD8D8`): None.
  - `0x04`–`0x10` (`0x080AD8DA`): Plain HP barriers (`Barrier` 10, `Barr100`/`FirstBarrier` 100, `Barr200` 200, `500Barr` 500) — no timer; `coll+0x16` stores HP only.
  - `0x14` (`0x080AD900`): Bubble barrier (enemy/BubbleMan only; no timer in `BarrierHandler`).
  - `0x18` (`0x080AD928`): **`Aura`** (100 threshold, `3000f` = 50s from `ChipDataTable+0x0C`). If `dmg < 100`, unconditionally decrements `coll+0x16` by 1 (`0x080AD946..0x080AD94C`) and clears `coll+0x06` on 0.
  - `0x1C` (`0x080AD956`): **`LifeAura`** (200 threshold, `3000f` = 50s). Unconditionally decrements `coll+0x16` by 1 (`0x080AD974..0x080AD97A`).
  - `0x20` (`0x080AD984`): **`DarkAura`** (300 threshold, `3000f` = 50s). Unconditionally decrements `coll+0x16` by 1 (`0x080AD9A6..0x080AD9AC`).
  - `0x24` (`0x080AD9B6`): Absorb/heal barrier (heals attacker's damage via `0x080ADA0C`).
- **Wind strip (`0x080AD892..0x080AD89E`)**: Tested before table dispatch via `coll+0x2C & 0x40`; immediately clears `coll+0x06 = 0`.

## 5. Related Verified Combat Details (Style / Hit Timing)
- **Guts Machine Gun**, **mercy white flash**, and **non-restarting flinch** were verified against `A6BE`.
- **HUD & Custom Screen White vs Black versions** (`A6BE`/`A6BJ` vs `A3XE`/`A3XJ`):
  - Black/Blue (`A3XE`/`A3XJ`) uses green banner + gold-white text + orange digits, dark-gray HP/gauge frame palettes, monochrome Custom Screen frame palettes, and `A3XJ` pointed `<===>` banner endcaps.
