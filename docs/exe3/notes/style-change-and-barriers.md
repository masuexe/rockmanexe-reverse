# EXE3: Style Change, Starting Barriers & Invis FX

- **Verified ROM**: `A6BE` (White US)
- **Audit date**: 2026-11-29 ~ 2026-11-30
- **Key addresses (`A6BE`)**:
  - `0x0804735E` — `NaviStatsInit`
  - `0x080B048C..0x080B04B2` — `BattleMegaManInit` (starting barrier setup)
  - `0x080B1FB6` (`0x080B1FF4`) — Shared Invis chip & Shadow Style Invis charge-shot handler
  - `0x080EDB88` / `0x080EDCD8` — `Effect 0x00` (`SimpleEffectSpriteTable` + `Effect00_SimpleFx`)
  - `0x080EDFF4` / `0x080EE198..0x080EE1D4` — Barrier visual table & update (`0x080EE1C0` instant despawn)

## 1. Shield Style, Bug Style `FirstBarrier` & `HubBatc` (`0x080B048C` / `0x0803CC90`)

- **Shield Style alone (`0x080B04A2..0x080B04B0`)**: Starts battle with a **10 HP cyan `Barrier`** (`coll+0x06 = 4`, `0c-04` anim 4 pal `0 + 6 = 6`), **NOT** a 100 HP `FirstBar`.
- **Bug Style `FirstBarrier` (`0x0800763E` → `0x080B048C`)**: NaviStats byte `0x2A` is **only** set by Bug Style's battle-start positive perk roll (`0x0800763E`), NOT by any NaviCust program (EXE3 has no `FirstBar` NCP). When set, `BattleMegaManInit` grants a **100 HP green `Barr100`** (`coll+0x06 = 8`, `0c-04` anim 4 pal `1 + 6 = 7`).
- **`HubBatc` (`0x0803CC90`, `NaviCustEffectTable[49]` at `0x0803C7F8`)**: Grants exactly 9 NaviStats effects — `BrakBust` (`0x06=1`), `BrakChrg` (`0x0E=1`), `SprArmor` (`0x01=1`), `FlotShoe` (`0x02=2`), `AirShoes` (`0x03=1`), `UnderSht` (`0x04=1`), `Shield` (`0x0F=4`), `Custom+1` (`0x13+=1`), `MegFldr+1` (`0x14=min(+1,10)`). It does **NOT** grant `FirstBarrier` (`0x2A`).

## 2. Barrier Visual `0c-04` Layer, Animation & Break (`0x080EDFF4` / `0x080EE128..0x080EE1D4`)

- Sprite archive `0c-04` has only **5 animations (`0..4`)** — there is **no `anim 5`**.
- `anim 4` (used by `Barrier` / `Barr100` / `Barr200` / `500Barr`) has an appear/loop period of **22 frames** (`up_steps = 22`) and OAM part palette offset `+6` (mapping `look.palette = 0..3` to palettes `6..9`: cyan / green / yellow / pink).
- **Depth layering (`0x080EE132..0x080EE15A`)**: `BarrierVisualTable` byte `+0x03` is signed `z_ofs` and byte `+0x06` bit 0 is `behind_owner`:
  - Rows 1..4 (`Barrier`/`Barr100`/`Barr200`/`500Barr`) & Row 5 (`BubbleWrap`): `+0x03 = 0`, `+0x06 = 0` → `y = owner.y`, `z = owner.z` (drawn **in front of** MegaMan via Effect pool draw order).
  - Rows 6..8 (`Aura`/`LifeAura`/`DarkAura`): `+0x03 = -4` (`0xFC`), `+0x06 = 1` → `y = owner.y - 1`, `z = owner.z - 5` (drawn **behind** MegaMan at `z_ofs = -4`).
- In `BarrierVisualTable` (`0x080EDFF4`), `anim 4` has break-animation field `+0x04 = 0` (`down_steps = 0`).
- At `0x080EE1C0`, when barrier HP drops to 0 and `+0x04 == 0`, the game **immediately frees/destroys the visual object** rather than switching to a shatter animation.

## 2b. Bug Style Palette Offset (`0x080B0426..0x080B0440`)

- `BattleMegaManInit` sets `sprite.palette = element * 3` (`0/3/6/9/12` for Null/Elec/Heat/Aqua/Wood) for all Styles including Bug Style, and sets `idle_anim = style_type` (`7`), `buster_anim = 12 + style_type` (`19`), `attack_anim = 20 + style_type` (`27`).
- In battle MegaMan sprite `00-00`, all three Bug Style animations (`7`, `19`, `27`) carry OAM part palette nibble `0xF` (`+15`), applied immediately on animation load to map `0/3/6/9/12` → `15/18/21/24/27` (`NullBug`/`ElecBug`/`HeatBug`/`AquaBug`/`WoodBug`).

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

## 4b. Barrier / Aura Visual Visibility Under Mole vs Invis (`0x080B52E8` / `0x080EE128`)

- **Verified ROM**: `A6BE` (audit date: 2026-12-03).
- **`BarrierVisualTick` (`0x080EE128..0x080EE196`)**:
  - Writes its own `hidden_parts` bitmask from `BarrierVisualTable+0x08` via `Sprite_SetHiddenParts` (`0x08002DD0`) at `0x080EE12A..0x080EE12E`.
  - Copies owner's palette-flash / shader / alpha (`0x080EE15C..0x080EE17A`) and mirrors **only** `[owner+0x00] & 0x02` (`visible`) into `[barrier+0x00] & 0x02` at `0x080EE184..0x080EE194` — it does **not** copy `[owner_sprite+0x2C]` (`hidden_parts`).
- **`BattleMegaMan_TickShadowMole` (`0x080B52E8..0x080B534A`)**:
  - While submerged under Mole (`[coll+0x05] & 0x80` and `[obj+0x06] == 0`), MegaMan hides his own sprite via `Sprite_SetHiddenParts(0xFFFFFFFF)` (`0x080B5326..0x080B5328`) and spawns the underground hole (`Eff[0x0B][2]`, `14-12`), **without clearing `[obj+0x00] & 0x02`** (which stays set from `0x080B527C`).
  - Consequently, **under Mole the Barrier/Aura visual remains visible above the underground hole** (unlike Invis on the opponent's console `0x080B056C` or mercy/Invis visibility blink `0x080B52C2`, both of which clear `[obj+0x00] & 0x02` and therefore hide the barrier too).

## 4c. Single-Channel Hit Registration: Invis / Flash / Shadow / Mole Protect Barriers & Auras (`0x03007020` / `0x080AD890`)

- **Verified ROMs**: `A6BE`, `A3XE`, `A6BJ`, `A3XJ` (`0x03007020..0x0300712C` is byte-for-byte identical across all 4 versions; audit date: 2026-12-04).
- **No unfiltered "raw" barrier channel (unlike EXE4–6)**:
  - Pairwise tile collision (`0x080AF178`) invokes **only** `IwramCollisionHitRegister` (`0x03007020`) in both directions (`(r6, r7)` and `(r7, r6)`). There is no secondary unfiltered raw-damage accumulator (such as EXE4–6's `accumulate_raw` / `sub_3007692`).
  - At the very start of `IwramCollisionHitRegister`, three symmetric body-state gates run before any flags or damage are recorded:
    1. `0x030070C8` (**Flash / Invis**): tests `[coll+0x05] & 0x03` (`0x01` = mercy flash, `0x02` = Invis from `0x080B57DA` / `0x080B5270`) against opponent's pierce-invis bit `0x01` (`[atk+0x34] & 0x01`). If the target is flashing/invisible and the attack lacks bit `0x01`, `r0` (target hurtbox mask) is zeroed, causing `0x03007058` (`tst r2, r3; beq 0x030070C0`) to return immediately.
    2. `0x030070EA` (**Shadow**): tests `[coll+0x05] & 0x20` against attack mask `0x28` (Sword/anti-Shadow). Non-matching attacks return early at `0x03007058`.
    3. `0x0300710C` (**Mole / Underground**): tests `[coll+0x05] & 0x40` against attack mask `0x80` (anti-underground). Non-matching attacks return early at `0x03007058`.
  - Because early return skips writing both the 5 element damage buckets (`[tgt+0x1A..+0x22]`) and hit flags (`[tgt+0x2C]`, including Wind strip bit `0x40`), `BattleMegaMan_ProcessDamageAndBarrier` (`0x080B4DB8`) and Enemy hit intake (`0x080AD476`) pass `total_dmg = 0` and `coll+0x2C & 0x40 == 0` into `BarrierHandler` (`0x080AD890`).
- **Consequences**:
  - **Non-piercing attacks while Invis (or Flash) do NOT damage plain Barriers (`Barrier`/`Barr100`/`Barr200`/`500Barr`/`FirstBarrier`), do NOT pop `BubbleWrap`, do NOT break Auras (`Aura`/`LifeAura`/`DarkAura`), and do NOT strip Barriers via Wind (`coll+0x2C & 0x40`)** — including `NrthWind` (`AtkObj 0x2C` `0x080DB404`, `CMT[0x25] = 0x80000044 / 0x40000044`, which lacks bit `0x01`).
  - **Coexistence**: Applying Invis (`0x080B57DA`) clears only Invis/Flash/Shadow/Mole (`0x080B5832`) and preserves `coll+0x06`/`coll+0x16`; applying a Barrier/Aura (`0x080B117C`) writes `coll+0x06`/`coll+0x16` without clearing `coll+0x05`.
  - **Panel effects (`Actor_ApplyPanelEffects` `0x080AF22A`)**: Lava (`0x1000`) explicitly checks `coll+0x05 & 0x03` (`0x080AF252..0x080AF258`) and skips Invis/Flash targets; Poison (`0x080B02AC`) adds to the barrier-bypassing drain bucket `[coll+0x24]` (not `0x1A..0x22`), so it bypasses both Invis and Barriers without damaging the Barrier.
  - **Elemental weakness vs panel multipliers on Barriers/Auras (`0x080AF22A` → `0x080AD890` → `0x080AD806`)**:
    - Panel multipliers — Holy Panel `(d+1)>>1` (`0x080AF2D8..0x080AF30E`), Grass+Fire ×2 (`0x080AF31C..0x080AF328`), and Ice+Elec ×2 (`0x080AF32A..0x080AF336`) — run inside `Actor_ApplyPanelEffects` **before** `BarrierHandler` (`0x080AD890`), so they **do** scale damage absorbed by Barriers and Auras.
    - Body elemental weakness ×2 (`0x080AD806`, lookup table `0x080AD888`: Elec→Wood, Heat→Aqua, Aqua→Elec, Wood→Heat, spawning `SimpleFx[0x22]`) and Vine Bind periodic +30 (`0x080ADBD8`) run **after** `BarrierHandler`. Because `BarrierHandler` zeroes all 5 element damage buckets (`coll+0x1A..+0x22`) on absorption, **body elemental weakness does NOT double damage against Barriers or Auras** (nor spawn the weakness exclamation spark).

## 5. Related Verified Combat Details (Style / Hit Timing)
- **Guts Machine Gun**, **mercy white flash**, and **non-restarting flinch** were verified against `A6BE`.
- **Charge Shot Timing (`0x080B4AE0..0x080B4B5C`, `0x080B5570`, `0x080B5980`)**:
  - Charge hold counter `[player_sub+0x2A]` counts `0..10` (10 startup hold ticks returning early); on tick 11 spawns charge glow (`0x080EDFDE`) + SFX `0xB5` and performs the first `+rate` addition to `[player_sub+0x26]`.
  - Full charge triggers when `(acc + 1) >> 16 != 0` (`acc >= 0xFFFF`), clamping to `0xFFFF` and playing SFX `0x149`.
  - `ChargeSpeedTable` (`0x080B5980`, 5 elements × 5 `u16` Charge levels, total ticks = `10 + ceil(65535 / rate)`):
    - Null (0) & Aqua (3): `[0x0147, 0x0181, 0x01D4, 0x0253, 0x0333]` = `[327, 385, 468, 595, 819]` → **`211, 181, 151, 121, 91`** ticks.
    - Elec (1): `[0x00DA, 0x0106, 0x0138, 0x0181, 0x01F8]` = `[218, 262, 312, 385, 504]` → **`311, 261, 221, 181, 141`** ticks.
    - Heat (2) & Wood (4): `[0x00FC, 0x0129, 0x016C, 0x01D4, 0x028F]` = `[252, 297, 364, 468, 655]` → **`271, 231, 191, 151, 111`** ticks.
  - **Elec Style ZapRing (`0x080B1CB8`, `0x080D7190`, `0x080B5A0C`)**: Table `0x080D7190` pairs `(speed_px, status_id)`: `[0]` `(0x0A, 0x10)` (ZapRing1 & Elec Style charge shot after `[r5+0x61]=3->0`), `[1]` `(0x0E, 0x11)`, `[2]` `(0x12, 0x12)`, `[3..6]` `(0x08, 0x10)`. Paralyze duration table `0x080B5A0C`: `[90, 140, 190]` ticks, so Elec Style ZapRing inflicts **90t** paralyze (`0x10`).
- **HeatArm Flamethrower Panel Highlights (`0x080D6FB4..0x080D7140`)**:
  - `AttackObj_Flamethrower` disables collision on hit (`[coll+0x2C] != 0` at `0x080D7080..0x080D7086`) and calls `HighlightPanel(panel_x, panel_y)` (`0x0800B76C`) every update tick while `[coll+1] != 0` (`0x080D70B4..0x080D70C2`), lighting each flame segment's tile progressively as it chains forward. Unlike Grass (which is cleared by Fire hits in `0x080AF36C` / `PanelRules.cleared_by`), `AttackObj_Flamethrower` **never converts Ice panels to Normal**.
- **HUD & Custom Screen White vs Black versions** (`A6BE`/`A6BJ` vs `A3XE`/`A3XJ`):
  - Black/Blue (`A3XE`/`A3XJ`) uses green banner + gold-white text + orange digits, dark-gray HP/gauge frame palettes, monochrome Custom Screen frame palettes, and `A3XJ` pointed `<===>` banner endcaps.
