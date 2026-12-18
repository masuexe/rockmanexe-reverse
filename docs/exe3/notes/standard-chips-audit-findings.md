# EXE3 (BN3 `A6BE`) Standard Library Chips — Verified ROM Mechanics & Audit Notes

All addresses, tables, frame timings, collision rows, and rule interactions below are verified by Thumb-1 disassembly of Mega Man Battle Network 3 White US (`A6BE`) unless explicitly tagged otherwise.

---

## 1. Core Battle Kernel, Collision, Push & Status Rules

### 1.1 `IwramCollisionHitRegister` (`0x03007020` / `0x08237020`)
- **`element == 5` Guard Bypass (`0x0300705E..0x03007084`)**: Attack objects with `element == 5` (`CopyDmg`, `Wind`/`Fan` `AtkObj 0x1E`, `Discord`/`Timpani`) strip `0xFE000000` from `hit_flags` and jump straight past the Guard check at `0x03007076`. They pierce `Guard`/`Shield`/`Reflect` without triggering Guard sparks, counters, or Barrier stripping.
- **`PlayerHitModReactionTable` (`0x080AF3B6`) vs `EnemyHitModReactionTable` (`0x080AF3B0`)**:
  - Player table (`u8[6]`): `{0, 1, 3, 3, 5, 7}` — `hit_mod = 2` sets `0x03` (**flinch + mercy flash**) against player Navis (used by `Team1`, `Ratton1–3`, etc.).
  - Virus/enemy table (`u8[6]`): `{0, 1, 0, 3, 5, 7}` — `hit_mod = 2` skips flinch/flash on viruses.

### 1.2 Knockback & Push Displacement (`0x080AD5D8`, `0x080AD670`)
- **Direct collision-bit push (`0x080AD670..0x080AD6F8`, `Actor_CheckWindPushSlide`)**:
  - Reads push direction directly from accumulated `[coll+0x2C]` push bits (`0x0800` left / `0x1000` right — NOT from `hit_mod`).
  - Destination check (`0x080AD6D0`/`0x080AD700`) forbids `0x3E080080` (side 0) / `0x3E0800A0` (side 1), which includes obstacles, actors, field objects, and panel reservations.
  - Only checks active drag/move/slide/immobilized state flags — does **NOT** block push when the target is Paralyzed, Frozen, or Bubbled (important for `GutImpct`'s 5-hit combo where hits 1–4 inflict Paralyze 90t and hit 5 still pushes).
  - Enters a 4-tick slide (`[obj+0x1F] = 4`, status `0x0220`).
- **Push vs SuperArmor / Guard / Barrier**:
  - Push handler (`0x080AD5D8`) ignores `SuperArmor` (e.g., `Lance` and `AirShot` push SuperArmor targets).
  - `Guard` (`0x080B4DC0..0x080B4DD6`) and `Barrier` (`0x080AD8F8`/`0x080AD93C`) clear `0x00101BF8` (including push/pull bits `0x0800`/`0x1000`) when they block an attack, blocking push; however `element == 5` attacks (`Wind`/`Fan`) bypass Guard at `0x03007060` so they push/pull through Guard.

### 1.3 Barriers & Wind Interactions (`0x080AD890`)
- **`BarrierHandler` Wind Strip (`0x080AD890..0x080AD89E`)**: Checks `[coll+0x2C] & 0x40` (`wind_strip` bit) first; if set, clears `coll+0x06 = 0` and immediately returns (`pop {pc}`) without zeroing accumulated element damage, flinch, or status, so any simultaneous damage/status on the wind-strip hit passes through.
- **`Wind` / `Fan` / `AirSwrd` Do NOT Strip Barriers**: `AtkObj 0x1E` (`0x080D9078`) uses `CollisionMaskTable` rows `0x4A` (`0x80001000 / 0x40000800`) and `0x4B` (`0x80000800 / 0x40001000`) with `element = 5`, `damage = 0` — neither row sets bit `0x40`. Only `NrthWind` (`row 0x25`, `0x80000044 / 0x40000044` with `target = 0x13` opponent-only) sets bit `0x40` to strip opponent Barriers/Auras.
- **`BarrierVisualTick` (`0x080EE128`, `0x080EE184..0x080EE194`)**: Copies `[owner+0x00] & 0x02` every tick so active Barrier/Aura visuals blink and hide in sync with `Invis`, Mercy Flash, and `Mole1–3`. Replacing an active Aura sets `[old_vis+0x05] = 1` (`0x080B11AA`) to play the 19-tick dissipate animation rather than vanishing instantaneously.

### 1.4 Stealth (`Invis` / `Mole` / `Shadow`), Link Visibility & Statuses
- **No `pierce_ends_flash`, but Paralyze/Vine Bind clear Invis/Flash (`0x080B484E`, `0x080B4D4E`, `0x080B52AC`, `0x080B57E8`, `0x080B5832`)**: Raw Invis-piercing hits (and Barrier-absorbed hits) do not cancel `Invis` (`pierce_ends_flash = false`); however, `MegaMan_StatusApplyJumpTable[1]` (Paralyze, `0x080B4E3E`) and `[3]` (Vine Bind, `0x080B4EF8`) both call `0x080B5832` (`BattleMegaMan_ClearInvisAndShadowMole`), clearing mercy flash (`[obj+0x1B] = 0`), Invis (`[obj+0x2A] = 0`, `[ai+0x0D] = 0` with no `Appear` SFX), and Shadow/Mole (`[coll+0x05] &= ~0xE3`). By contrast, `Confuse` (`[2]`, `0x080B4E6C`) and `Immobilize` (`[4]`, `0x080B4F2C`) call `0x080B5846` (`BattleMegaMan_ClearShadowMole`), leaving `Invis`/Mercy Flash intact.
- **Link-battle `Invis` opponent hiding (`0x080B0550..0x080B0574`, `0x08014CEE`, `0x080103F0`)**: While `coll+0x05 & 0x02` and `[ai+0x0D] != 0` (`Invis` chip / Shadow Style charge, not mercy flash where `[ai+0x0D] == 0`), the user's console blinks MegaMan 1t off / 1t on (`0x080B52B6`), whereas the **opponent's console** hides MegaMan's sprite completely (`[obj+0x00] &= ~0x02`) and hides overhead HP (`0x080103F0`).
- **`Mole1–3` persistence, dimming surfacing, move hole anims & flinch (`0x080B52E8..0x080B5384`, `0x080AEF94..0x080AEFBC`, `0x080B4D1A..0x080B4DA4`, `0x080B0AE0..0x080B0AF6`, `0x080B0C98`, `0x080B0CEE`)**:
  - **Flinch & deferred dimmed hit reactions**: `CollisionPresent` (`0x080AEF94`) clears damage buckets every tick, but skips clearing `[col+0x0B]` (`hit_mod_final`) and `[col+0x2C]` (`hit_flags`) while `IsTimeFreeze` is active (`0x080AEFAA`); `BattleMegaMan_HitIntake` (`0x080B4D1A`) skips flinch/mercy checks during `IsTimeFreeze` and processes the preserved `hit_mod_final` on the first undimmed tick. Consequently:
    - Dimmed `AreaGrab` (`0x080D6B60`, `CMT[0x18]` thrown+dimmed, `hit_mod = 1`) deals 10 dmg underground without stealing the occupied panel and leaves MegaMan underground **during** dimming, then on undim enters `PlayerAction_Flinch` (`0x080B0AE0` → `Collision_ClearStatusBits(col, 0xC0)` at `0x080B0AF0`) and **cancels Mole** unless SuperArmor (`0x080B4D50` → `TestPlayerActionFlags(0xC0)`) is active.
    - Non-dimmed thrown `CannBall` (`0x080D6434`, `hit_mod = 3`) likewise flinches and **cancels Mole** without SuperArmor, and preserves Mole with SuperArmor; only non-flinching (`hit_mod = 0`) hits or SuperArmor preserve Mole. `Paralysis`/`Freeze`/`Bubble` (`0x080B5832`), `Confuse`/`Immobilize` (`0x080B5846`), and `Rush` also clear Mole.
  - **Surfacing on own dimming chip**: `BattleMegaMan_TickShadowMole` (`0x080B531A..0x080B5362`) checks `[obj+0x06] == 0`. While the player's own dimming chip runs (`PlayerAction_DimmingChip` `0x080B1AA6` holds `[obj+0x06] != 0`), it clears underground bit `0x40` (keeping Mole `0x80` and timer `[ai+0x3A]` paused via `obj+0x2E & 4`), leaves MegaMan surfaced above ground, and destroys the hole (`[hole+0x05] = 1`), re-submerging and respawning the hole once dimming ends. Opponent dimming leaves `[obj+0x06] == 0`, so MegaMan stays hidden in the hole.
  - **Movement hole animations**: `BattleMegaMan_MoveDepart` (`0x080B0C98`, MegaMan `anim 0x0B`) writes `[hole+0x10] = 1` (3f closing animation on sprite `14-12`), and `BattleMegaMan_MoveArrive` (`0x080B0CEE`, MegaMan `anim 0x0A`) writes `[hole+0x10] = 2` (3f opening animation on sprite `14-12`).
- **`Shadow` clearing (`0x080B5832`, `0x080B5846`)**: Cleared by Sword (`0x08`) hits (`0x080B4F96`), `Paralysis`, `Freeze`/`Bubble`, `Confuse`, `Immobilize`, `Rush`, or natural 360t expiry (`SFX 0x92`).
- **`StatusApplyJumpTable` (`0x080B4E28`) & duration tables (`0x08019DC0`, `0x080B5A0C`)**:
  - Paralyze `[0x10..0x12]`: `90 / 140 / 190t`
  - Confuse `[0x20..0x23]`: `480 / 720 / 960 / 4t`
  - Bind `[0x30..0x32]`: `120 / 180 / 240t`
  - Immobilize `[0x40..0x42]`: `30 / 60 / 120t`

### 1.5 Trap & Custom Screen Plus-Modifier Rules
- **`AntiDmg` (`0x080B4FFA..0x080B508C`, `0x080B5192..0x080B5230`)**:
  - Trap slot `0x04` (`AntiDmg` chip) tests `[coll+0x2C] & 0xFE000000` with **no damage minimum** (catches 1-dmg Buster) and sets `[player+0x61] = 3` (throws **3 sequential Shurikens**, 10t apart, `hit_mod = 1`, total 300 dmg). Crucially, `IwramCollisionHitRegister` (`0x0300705E..0x0300706E`) **strips `0xFE000000` (`bic r0, #0xFE000000`) whenever `element == 5`** (drain/push/status attacks: `Anubis`, `PoisPhar`, `Wind`, `Fan`, `Discord`, `Timpani`), so **`PoisPhar` / `Anubis` never trigger `AntiDmg`** (neither chip nor `B+Left` NCP stance). Vanish uses `SimpleFx 0x12` (`14-0C anim 0`), sky-vanish `SimpleFx 0x04` (`14-09 anim 2`), plus 4 jittered `EffObj 0x05` puffs every 2t during the 8t wince.
  - Trap slot `0x14` (B+Left `AntiDmg` NCP) sets `[player+0x61] = 1` (1 shuriken = 100 dmg).
  - **Mid-action interrupt & 3-gate trigger (`0x080B502C..0x080B508C`, `0x080B50FA..0x080B515C`, `0x080B51D4..0x080B5236`)**: Both `TriggerAntiDmgTrap` (`0x080B4FFA`), `TriggerAntiSwrdTrap` (`0x080B50C8`), and `TriggerAntiDmgStance` (`0x080B5192`) run inside `BattleMegaMan_HitIntake` (`0x080B4C50`) BEFORE `BattleMegaMan_ProcessDamageAndBarrier`, movement (`[obj+0x04]`), and chip action dispatch (`0x080B0D90`). While dimmed (`IsTimeFreeze() != 0`), hits latch into `[ai+0x54]` and swallow damage until undimmed. When undimmed and latched, firing is gated **only** on `[obj+0x1F] == 0` (not forced-sliding), `[obj+0x09] == 0x24` (normal active state — not Entry/Delete/Dead/Flinch/Knockback/Paralyze/Freeze), and `[obj+0x1E] == 0` (not in Paralyze/Freeze substate). When those 3 gates pass, it **immediately interrupts any running non-dimming chip/weapon action (`[obj+0x06]`) or D-pad move (`[obj+0x04]`)**, zeroes incoming damage/flags and trap slot `[ai+0x17]`, runs `PlayerInterruptCleanup` (`0x080B572A`: detaches `[obj+0x4C]` attachment, clears Guard `coll+0x05 & 0x0C` and charge/action flag `obj+0x2E & 0x80`) + `0x080B5750` (clears move state `[obj+0x04]`, unreserves `[obj+0x14..15]`) + `0x080B5660(7)` (clears `USING_ACTION` / input lock) + `0x08014580` (snaps `pos` & `coll+0x08` to `[obj+0x12..13]`), writes `[obj+0x06] = 0x13` (`AntiDmg`) / `0x2E` (`AntiSwrd`) at phase `0`, and executes step 0 on that **same tick** via `0x080B05A2 -> 0x080B0D90`.
- **`AntiSwrd` (`0x080B50C8..0x080B5190`)**: Both undimmed (`0x080B50D8`) and dimmed (`0x080B5160`) paths test `[coll+0x2C] & 0x08` (sword bit) with **no dimmed-attack exclusion**, catching dimmed sword Navis (`ProtoMan`, `JapanMan`, `DeltaRay`, `2xHero`, `DeuxHero`, `MstrStyl`), granting invulnerability during time-freeze, and countering once dimming ends.
- **`AntiRecv` (`0x080ADB04..0x080ADB7E`)**: Trigger is **instant and non-dimming** (no screen dim, banner, or freeze): clears opponent trap `0x10`, deals `2 * heal` via `SubtractHP` (`0x080ADA00`), spawns `SimpleFx 0x2011` (`14-05 anim 7 pal 0`, `z+16`), plays `SFX 0x127` once, and spawns 2× `EffObj 0x05` (`0x080EE26E`, `pal = 1`) at `(x ± 16px, y, 0)`. Among player chips, **only `Recov10..300`** (`0x080B1A7A`) calls `0x080ADB04`; `Roll`/`BigHeart`, `Tango`, `Totem`, `Team2`, and Wood Style Grass heal call raw `AddHP` (`0x080ADA0C`).
- **`AntiNavi` (`0x08008F64..0x0800904C`, `0x08007950`)**: `0x08008EA0` is `IsUserPanelFreeOfOppActors`, while `0x08008F64` (`NaviSummonAntiNaviStage`) handles AntiNavi interception — covering `AlphArmΣ` (`Dim 0x4D`), `AlphArmΩ` (`Dim 0x4E`), and `PrixPowr` (`Dim 0x51`), while skipping `2xHero`/`DeuxHero`/`BigHeart` (`cmp r0, #5`), `GtsShoot`, `MstrStyl`, `BodyGrd`. Stealing a Navi sets `*(u32*)0x02036A50 = 1` to suppress `NavRcycl` (`0x08007950`).
- **Plus-Modifier Exclusion & Eligibility (`0x0800F964..0x0800FA72`, `0x08011510`)**:
  - **11 hardcoded excluded chip IDs** reject all Plus modifiers (`Atk+10`, `Atk+30`, elemental `+30`, `Navi+20`/`40`): `CustSwrd` (`0x025`), all **9 Virus Breeder chips** (`0x04C` `Scuttlst`, `0x04D` `Momogra`, `0x0A6` `Mettaur`, `0x0A7` `Bunny`, `0x0B9` `Swordy`, `0x0BA` `Spikey`, `0x0BB` `Mushy`, `0x0BC` `Jelly`, `0x0BD` `KillrEye`), and `Muramasa` (`0x0CA`).
  - `ChipDataTable+0x0B`: `PoisMask` (`0x06C`), `PoisFace` (`0x06D`), and `Guard` (`0x076`) have `0x02` (`NO` damage bit, rejecting `Atk+`); `AntiNavi` (`0x0BE`) and `AntiRecv` (`0x0C1`) have `0x41` (`HAS_DAMAGE` bit set, accepting `Atk+10`). Navi chips have `0x44` (`[col+0x0B] & 0x05` allows `Atk+`/`Elem+30` on `NAVI`).

---

## 2. Panel & Shared Obstacle Engine Rules

- **`PanelUpdateTick` (`0x0800B218..0x0800B24A`)**: Only `Broken` (`kind=1`, 600t mend, 60t blink) and `Cracked` (`kind=3`, break on step-off) auto-mutate on timers; **`Lava` (`kind=8`) never expires on a timer**.
- **`Actor_ApplyPanelEffects` (`0x080AF22A..0x080AF258`)**: Explicitly checks `IsTimeFreeze` (`0x080149BE`) before Lava burn (50 Fire dmg, reverts to Normal); Lava spares `[coll+0x05] & 0x03` (`Invis`/`Flash`) and `[obj+0x2E] & 0x90` (`FloatShoes`/Invuln), **NOT `Mole1–3`** (`submerged`).
- **`BreakEmptyPanel` (`0x0800B610`)**: Breaks solid non-Metal panel only if `flags & 0x3E0A0080 == 0` (forbids actors, neutral obstacles, side0/side1 field `own_object`s, Metal, and reservations).
- **`Geddon1` / `Geddon2` / `Geddon3` vs Metal Panels (`0x0800B5C0`, `0x0800B6F0`, `0x0800B73C`)**:
  - Unlike regular `CrackPanel` (`0x0800B568`, skips `0x00020000` Metal), **`Geddon1` (`0x0800B5C0`) and `Geddon2` (`0x0800B6F0`) both crack Metal panels** (and `Geddon3` `0x0800B73C` converts Metal to Poison). Both helpers are silent; `EffObj 0x12` (`0x080EF0F8`) plays `SFX 0x7B` (or `0xB6` for Geddon3) once and waits `30t` before undim.
- **Obstacle Classes & Crush Rules (`0x080AF8D8..0x080AFD56`, `0x080B5712`)**:
  - Class-0 (`0x080AF8D8`, max 2 per side): `RockCube`, `Mine`, `Pawn`, `Knight`, `Rook`.
  - Class-1 (`0x080B5712`, max 1 per side): `TimeBomb`, `BlkBomb1–3`, `Prism`, `Wind`, `Fan`, `Fanfare`/`Discord`/`Timpani`, `Anubis`/`PoisPhar`, `Totem1–3`, `Shake1–3`, `FireRatn`, `RockArm1–3`, `Needler1–3`, `Team1`/`Team2`, `DarkHole`.
  - `ObstacleTakeHits_Break` (`0x080AF930`): zeroes HP on `0x38000010` (actor body, neutral obstacle, or Breaking `0x10`) or eviction.
  - `ObstacleTakeHits_Boulder` (`0x080AF9F4`): crushes on Breaking `0x10` only (spares bodies).
  - `ObstacleTakeHits_Rook` (`0x080AFAC0`, mask `0x38000000`): **excludes Breaking bit `0x10`**, so Breaking hits bypass Rook's Guard and subtract normal HP damage without insta-crushing 500-HP Rook.
  - `ObstacleSlideFullRow` (`0x080AFED2`, cubes): slide-forbid mask is neutral objects `0x08000000` only (smashes through actors & `own_object`s), calling `ReservePanel` (`0x080AEDD6`).
  - `ObstaclePushOnePanel` (`0x080AFDE4`): shared by `TimeBomb`, `BlkBomb`, `Prism`, `Pawn`, `Knight`, `Rook`, `Totem`, `Team1/2`.

---

## 3. Verified Standard Chip Notes & Corrections

### Projectiles, Bombs, Punches, Waves, Grabs (Group 1)
- **`AirShot1–3` (`0x080B2558`)**: `Atk #1` var `0x0C` (`0x080D5D14`): `hit_mod = 4`, Null element, `col_self = 0x07` (`pushing`), spark `0x0B`; pushes 1 panel via `0x080AD670` (even SuperArmor; blocked by Barrier without stripping).
- **`Spreader` / `ShotGun` / `V-Gun` / `CrossGun` (`0x080B14D2`, `0x080D5E50`)**: `Atk #2` probe `col_self = 0, col_target = 2`, `hit_mod = 0`; burst spawns `14-04` (`0x080D5FE2`).
- **`MiniBomb` / `SnglBomb` / `DublBomb` / `TrplBomb` (`0x080B15C0`, `0x080D6078`)**: `Atk #3` uses `r1 = 0x01, r2 = 0x02` (`collision.attack`, NOT `thrown`!), `hit_mod = 0`, 40t flight after 2t animation settle from `pos.x + facing * 4px` (on tick 7 of `00-00` anim `0x22` [22t], SFX `0x77`). Only `CannBall` (`0x080D6394`, 45t arc, `0x02C000` px/t, `vz = 0x0272EF`, `10-2d`) uses `thrown + breaking`, `hit_mod = 3`, calling `0x0800B64C` on solid landing.
- **`GutPunch` / `GutStrgt` / `GutImpct` (`0x080B25F2..0x080B2AD2`)**: Base `GutPunch` & `GutStrgt` use non-breaking knockback (`hit_mod = 4`); Hold-A command inputs (`0x080B269C..0x080B26E6`, 48t poll window, chime `0x117`): `[Down+Fwd]` → full-row breaking rocket fist (`Atk #0x1A` `0x080D89D8`, 16 px/t), `[Down+B]` → 3 rocket fists (15t cadence), `[Back+B]` → 5-hit breaking combo (4×100 `paralyze_90` + 160 push finisher).
- **`Wave` / `RedWave` / `MudWave` (`0x080B3F14`, `0x080E40F4`)**: Do NOT modify panels (`RedWave` does not create Lava; `MudWave` does not break panels and uses `hit_mod = 1`); stop on first hit. **`ShockWav` / `SonicWav` / `DynaWave` (`0x080B1968`, `0x080D68E4`)**: `DynaWave` (`sub=3`) cracks every panel (`4t`/panel, `8t` anim).
- **`PanlOut1` / `PanlOut3` (`0x080B22DC..0x080B23FA`)**: Tick 17 checks solid bit `0x10` at `(x+dir, y)`, uses `Atk #7` (`0x090A0901`, `slash`, `hit_mod = 1`, `sparks.heavy`) + `0x0800B610`, exits tick 37 (`lockout = 10`).

### Swords, Elec, Tornado/ZapRing/Rope, Geyser, Guard (Group 2)
- **`CustSwrd` (`0x025`)**: Excluded from Plus modifiers (`0x0800F974`).
- **`StepSwrd` (`0x027`) & `StepCros` (`0x028`)**: Step scan (`0x080B3818`) forbids `0x38000000` (side0/1 actor bodies + neutral obstacles), does **not** check `Immobilized`/`Sand`, writes `future_panel` (`0x080B3770`). `StepCros` (`0x080B385E`) spawns `Atk #6` `regions.rising` AND `Atk #7` (`0x26270213`) `regions.falling` (`hit_mod = 3`) for **2 × 130 = 260** center damage.
- **`Slasher` (`0x02B`)**: Calls `0x080B5660(7)` (`USING_ACTION`) on Step 0 (`0x080B3686`, surfacing Mole); proximity scan (`0x080B58B8`) checks `0x00400000 / 0x00800000` (all enemy actors).
- **`Plasma1–3` (`0x05D..0x05F`)**: Sets floating `0x10` (`0x080D93EE`), allows hole spawn (`0x080D9482` tests `0x00010000`), `32t` lockout (`0x080B2B54`).
- **`Sensor1–3` (`0x065..0x067`)**: Trigger anim table `0x080E7823 = [8, 7, 9]` (`5t` each in `04-16`), scanner pulse `Eff #0x22` (`0x080F0360`) spawns `10-45` every 4t with `SFX 0xEC`, ray scan (`0x080CC040`) includes neutral obstacles (`0x1A000000`/`0x2C000000`), beam `Atk #0x7D` (`0x080E6C34`) checks `IsBattleOver` (`0x0801493A`, not dimming) with independent `64t` timer per segment (`0x080E6D7A`).
- **`Tornado` (`0x041`, `0x080D72E4`)**: **Correction** — `0x080D7482` writes spark `9` (`sparks.heavy`) to `[col+0xC]` (`hit_effect`), NOT `[col+1]` (`region`); `[col+1]` always stays `1` (`1×1`), 16× every 2t on Sand, persistent collision per pulse, `SFX 0xC9` twice total (`0x080B1E82` + `0x080D737A`).
- **`Burner` (`0x036`, `0x080DD380`)**: Collision stays armed until `t = 21` (`anim 2`), no panel highlight.
- **`Rope1–3` (`0x04E..0x050`, `0x080E2334`)**: `CMT[0x35]` (`own obstacle + Breaking + Thrown`), `Immobilize` `120/180/240t`, no HP — destroyed only on Fire dmg, Breaking, body/obstacle hit, or non-solid panel (`SimpleFx 4`); 8-ring includes obstacles (`0x080B3ECC`).
- **`Geyser` (`0x06B`, `0x080DB78E`)**: `43t` flight (`0x023E0D`), `22t` throw anim, hole-only erupt (20t `10-23` single `spark 0` → `15t` `neighbors` Aqua → `20t` `diagonals` Aqua `SFX 0xAE`), `lockout = 60`, unflipped sprites.
- **`Guard` (`0x076`, `0x080B12D4`, `0x080D68E4`)**: `b11 = 0x02` (rejects `Atk+`), hardcoded `40` dmg (`0x080B143E`), `ShockWav` (`row 4`: `14t` anim 2, `step = 10t`, `spark 2`, highlights, continues through targets on hit), 60t lockout skipped if front panel is a hole.

### Ratton, Magnum, NoBeam, IceWave, Arrow, Yo-Yo, Lance (Group 3)
- **`Ratton1–3` (`0x03A..0x03C`, `0x080D9C2C`)**: `Fam 29` sets `r4 = sub | 0x80` (`0x080B2C4C`) → switches collision to **`0x01/0x02` (player Rattons are indestructible)**; speeds `(pal, h_t, v_t, fp)` = `(0,16,9,0x28000)`, `(1,12,7,0x33333)`, `(2,10,6,0x40000)` with panel snap; turn scan `row <= my_row -> +1`.
- **`Magnum1–3` (`0x051..0x053`, `0x080C7E6C`)**: `CMT[0x18]` (`thrown + dimmed`, non-breaking plain Fire), 3× `SE 0x3B` (`10-41 anim 1`) reticles, no highlights, `30t` post-lock pause, `Eff #5` arrival puff, `SE 0x04` at `z+16px`, `14-10 anim 0` (`22t`), `BreakEmptyPanel` (`0x0800B610`).
- **`NoBeam1–3` (`0x094..0x096`, `0x080E7254`)**: Behind check (`0x080B437C`) tests `0x0E000000` (obstacles/field objects ONLY); disarms on hit and re-arms (`0x080AF0C0`) every panel change (line-piercing).
- **`IceWave1–3` (`0x05A..0x05C`, `0x080DDC58`)**: Sets `Guard` (`0x080AF0A0(4)`), shatters on `0x38000010` (bodies, neutral obstacles, Breaking `0x10`).
- **`Arrow1–3` (`0x060..0x062`, `0x080E80B4`)**: Pierces Navi/virus bodies (re-arms per panel), destroys only on `0x0E000000` obstacles; switches `anim 0 -> 1/3` **after** 15t pause (`0x080E8294`), no highlights, bit-31 RNG (`0x080E8312`).
- **`MetaGel1–3` (`0x061..0x063`, `0x080DD6D0`)**: `may_take`/`stays` forbid `0x3E080080`/`0x3E0800A0` (includes `own_object`).
- **`Yo-Yo1–3` (`0x045..0x047`, `0x080DCFEC`)**: `CMT[0x4F]` (`0x84000008/0x42000008` = **`slash + own_object`**, pierces Shadow, triggers AntiSwrd, misses Mole); Guard (`0x04`) on self (`0x080DD076`); heavy spark `0x09`; explodes **only** on Breaking `0x10` (`0x080DD280`), not on Guarding targets.
- **`Lance` (`0x04B`, `0x080DE54C`)**: `Row 0x4B` push via `0x080AD5D8` (ignores SuperArmor, blocked by Guard, 4t slide, dest forbid `0x3E080080/A0`), blinks 2t-on/2t-off during 20t hold, executes update immediately on init (`0x080DE5FC`).

### Traps, Poison, Stage Setters, Utility & V1 Virus Breeder Chips (Groups 4–6)
- **`Wind`/`Fan` (`0x08F/0x090`, `0x080DB4F4`)**: `EffObj 0x0B` `10-0e` wind lines after 1t, rows `2 -> 1 -> 3`, aborts row if frontmost enemy panel has obstacle (`0x080DB704`), pauses when dimmed, gusts stop on obstacles (`0x080D918A`) and despawn leaving enemy side; Sandstorm (`50` dmg, `sparks.roll`, `hit_mod = 0`) checks Sand on init too.
- **`BlkBomb1–3` (`0x08D..0x08F`, `0x080DE0C6`)**: Runs `0x080AF930` (including Lava -> Fire) **before** Fire detonation check (`0x080DE214`), `120/170/220` breaking contact on occupied landing, 1-panel push (`0x080AFDE4`), evicts class 1 immediately on throw (`0x080B35EC`), pauses/defers detonation when dimmed (`0x080DE1DE`), quiet vanish on lifetime expiry.
- **`TimeBomb` (`0x080DADF8`)**: Breaks (`0x080AF930`), 1-panel push (`0x080AFDE4`), `sparks.shock` (`0x080DB04C`).
- **`Mine` (`0x064`, `0x080DC5B4`)**: `row 0x44/0x45` (`0xC1000081`: Thrown + Invis-piercing, NO Breaking), forbid `0x3F080080`, clears `flags & ~0x12` on arm, 60t hold after 120t hop.
- **`Pawn` (`0x080E51D4`) & `Knight` (`0x080E542C`)**: Class-0 (`0x080AF8D8`), `row 0x32/0x38`, `1px` push (`0x080AFDE4`), breaks (`0x080AF930`). `Knight` targets **owner's** row (`0x080E5532`), slams with `0x090A0901` (`thrown`, Null — NOT breaking), checks solidity before `CrackPanel` (`0x080E547E`), hops forward off front edge.
- **`Prism` (`0x08E`, `0x080DFB50`)**: `0x01020E01` (`attack` — never Invis-pierce), `0x080DFD74` targets enemy actor bodies ONLY (`0x10010000/0x20010000`, no Prism loops), `0x080AF930` computes Grass/Ice/Lava multipliers into `final_damage` before refraction, `1px` push, 100 breaking contact on occupied landing, Spark `0x0E` (`0c-30 anim 0`) at `z+16px`.
- **`PoisMask` / `PoisFace` (`0x06C/0x06D`, `0x080DC320`)**: Sets `Guard` (`0x080DC3B4`), deals `100` (+ `Atk+`) breaking contact (`row 0x32`), `PoisFace` first drain tick is `8t` (`0x080DC468`).
- **`DarkHole` (`0x080E37B0`)**: Registers class 1, reserves panel (`0x080AEDD6`), pauses countdown while dimmed (`0x080AFBB0`), plays `23t` `anim 0` open during `HOLE_CTRL` dimming.
- **`GrabBack` / `GrabRvng` (`0x080DD450`)**: `CMT[0x22]` (`0x80000095/0x40000095`: Thrown + Breaking + Invis-piercing + Dimmed), 1t delay before `anim 1`, `30t` post-drop undim wait (`0x080F9E76`).
- **`LavaCan1–3` / `Volcano` (`0x080D5CE4`)**: Both `0x0D` (unboosted) and `0x8E` (boosted) fire straight down the row (`collision.attack`, still blocked by Invis); bit `0x80` passes through targets (`0x080D5DB8`) with `sparks.blast`; SFX `0x115`/`0x116` charge, `0x74`/`0xED` fire.
- **`IceBall` / `LavaBall` (`0x080D6500`)**: Arms `thrown_break` unconditionally before `IsPanelSolid` (hits floating/AirShoes over Holes).
- **`AirStrm1–3` (`0x080B4900`, `0x080E11F8`)**: Non-Sand tornado hits once max; Sand tornado leaves Sand intact and re-arms every 10t; suction gust scans front-most enemy panel (`0x0800BEEC`); sandstorm gust (`0x080D922A`) uses `hit_mod = 0`, `sparks.roll`, destroys on hit.
- **`Discord` / `Timpani` / `Fanfare` (`0x080C1830`)**: Forbids `0x3E000000` on spawn (`0x080FB230`); `Fanfare` uses battle flag `0x1C+side` without truncating existing timers; `Discord`/`Timpani` use `row 0x0C` (`thrown_piercing`) + `element = 5`.
- **`Panic` (`0x080B4262`)**: Requires `NaviStats[0x10] == 0x0C` or active confusion; `row 0x3D` (`piercing_break`), `Confuse 0x22` (**960t**).
- **`RndmMetr` / `HoleMetr` / `ShotMetr` (`0x080D6C08`, `0x080DBD0C`, `0x080DBB74`)**: `thrown`, explodes on `flags & 0x3E000010` (hits AirShoes over holes), `HoleMetr` targets Holes (`0x00000020`), interval `31/21/21t`, immediate 60t blink after final meteor.
- **`Totem1–3` (`0x080E8B5C`) & `Team1`/`Team2` (`0x080E8E14`)**: `Totem` flames pause on dim & emit hit sparks; `Totem` uses `own_body` + `keeps_damage`, anims `0/1/3` only (no `anim 2`), `Team1` spawns moving 10-HP destructible `10-28` shot (`own_body`, `hit_mod = 2`, speeds `10/8/7/6/5t`) from frontmost solid opponent panel; `Team2` flashes white 60t (`0x08002C00`); both always warp-out (`SimpleFx 0x02`) on destroy.
- **`CrsShld1–3` (`0x080B144E`)**: Keeps `Guard` active through 1t counter transition; action doesn't double-play `SFX 0x112`.
- **`Shake1–3` (`0x080E73C0`)**: `row 0x33` (Breaking) + `Guard` (`0x04`); `hp = 0xFFFF`, survives Breaking and Holes (`0x080AFA68`), lifetime `period * 8`; fallback `0x080E7A78` uses plain `row 0x1B` (`breaking`) + rising `EffObj 0x05`; 22t throw.
- **`Condor` (`0x073`, `0x080B3062`)**: Finishes at edge (`ax` invalid); spawns 2t hitbox every 2t (`0x080B3150`).
- **`Burning` (`0x080B3348`)**: `t = 12` (stage 1), `t = 22` (stage 2), exits `t = 44` (`34t` on fail).
- **`FireRatn` (`0x080D9F38`)**: Unconditional `EnforceSingleObstacle` (`0x080B5712`); spawns on occupied solid panels; retains `row 0x3E/0x3F` (`200 HP`) while charging; `[r5,#0x20]=1` on ignition (`0x080D9FB6`); white flash + `SFX 0x6F`; `SimpleFx 6` (`14-09 anim 4`) on hole/eviction.
- **`RockArm1–3` (`0x080D9980`)**: 20t hover (`z=180`), never breaks landing panel, Sand suppresses wave/immobilize/shake, Immobilize `30/60/120t` (`region 0x80`, ground-only), Null ShockWave `23/15/10t` (`sparks.shock`), occupied shatters immediately, `14-00`+`SFX 0x76` on 60t expiry, 15t action.
- **`Needler1–3` (`0x080E1688`)**: Signed `i32` deploy counter `260` (261t before explosion), initial `step_ticks = 1`, flips horizontal `anim 0` darts only.
- **9 Virus Breeder Chips (V1 baseline, `0x08047494..0x080D04E0`)**: Caster remains visible on field (`0x080F994C`); `Mettaur` tracks its own wave pointer rather than scanning unrelated attack objects; `Mushy` sweeps clockwise `{(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1)}` skipping `(-1,0)`; `Bunny` ZapRing speed `8 px/t`; `Scuttlst` Tier 0 uses palette `4` and single `50t` `10-47` beam centered 96 px ahead of its panel (`z=0`, 5 hitboxes `6/9/12/14/17t`); `KillrEye` `row 0x1F` (`piercing_break`) with independent `64t` segment timer.
- **Stage Flag (`0x080ADC6C`)**: Calls `SpawnHitSpark` (`0x080AF36C`), applies `0x080AFCD8` (Lava 1-fire-dmg burn + Grass×2 Fire + Ice×2 Elec), Holy round-up, white flash + `SFX 0x6F`.

*(Note: Multi-tier 300t A-press Virus Breeder roulette `0x0800D793` / `0x0800781C` and V2/V3/Ω variants are cataloged above as deferred from initial V1 scope.)*
