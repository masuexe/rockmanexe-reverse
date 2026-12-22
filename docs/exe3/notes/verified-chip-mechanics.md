# EXE3: Verified Chip Mechanics & Sprite Shadow Audit

- **Verified ROMs**: `A6BE` (White US), `A3XE` (Blue US for `FoldrBak` & Blue-exclusive Giga chips)
- **Audit date**: 2026-11-29 ~ 2026-12-01
- **Full 344-chip baseline**: See [../chip-audit.md](../chip-audit.md)

## 1. Plasma1–3 (`0x080B2AD4`, `0x080D938E`, `0x080D9288`)
- **EleBall Obstacle (`0x080D938E`)**:
  - Class-1 Null-body obstacle, sprite `04-23`, `Shadow::Ground`, starts immediately in `anim 1` with ROM spawn/despawn/explosion FX.
- **Electric Sparks (`0x080D9288`)**:
  - Duration: **15 ticks**, sprite `10-07`, `Shadow::WithSprite` at `pos.z = 0`, highlights target panel, renders off-grid borders, no extra `hit_spark`.

## 2. Roll V1–V3 & BigHeart PA (`0x080B6A74`, `0x080D8180`, `0x080B6F0C`)
- Both Roll V1–V3 and BigHeart PA share **Actor `#0x04`** (`0x080B6A74`) and **AttackObj `#0x16` (`RollHeart`)** (`0x080D8180`).
- **Sequence**:
  1. Nearest-ahead target search.
  2. **37-tick** invisible sky teleport with jittered `10-13` sparkles.
  3. Whip flurry (`anim 3 / 4 / 5`): [3 or 9 strikes at 10-tick intervals](chip-hit-and-timer-audit.md#roll-and-bigheart) in `anim 4`, `10-15` ribbon glow on Roll, `collision.attack`, `hit_mod = 3`, Roll hit sparks.
  4. Sky-leap departure + early `WarpInPlayer`.
  5. **54-tick** falling heart (`10-16` / `10-17`) raw-healing **`30 / 50 / 80` HP** (Roll V1–V3) or **`300` HP** (BigHeart).
- **ROM heal table (`0x080B6F0C`)**: Stores half-values `[15, 25, 40]` doubled at `0x080D8252` (NOT BN4–6's `60/100/140`).

## 3. BeastMan V1–V5
- Continuous flying claw/head trajectories, `Shadow::WithSprite` 32×32 claw rendering, vertical flip (`vflip`) on Strike 2, portal effects, blinking `0x814A` afterimages, stops on obstacles, supports A/B-mash bonus hits.
- Note: BeastMan mode-0 claw afterimages are one of the very few legitimate `shadow = hidden` sprite sites in EXE3.

## 4. FoldrBak (`A3XE` `0x080FC50C`, `A3XJ` `0x080FCE44`, `A6BE` `0x08010B20` / `0x08011454`)
- **Non-dimming** white-flash time-freeze (NOT standard dimming banner freeze):
  - `ChipDataTable[0x12F]` (`A3XE 0x08013AF0`, `A3XJ 0x08013A54`): `fam = 0x0C (12)`, `sub = 0x3D (61)`, **`b11 (+0x0B) = 0x02`** (bit `0x40` clear — the only `fam=12` chip without bit `0x40`), `b13 (+0x13) = 0x82`.
  - Because `b11 & 0x40 == 0`, chip use (`A3XE 0x080B48B4`) shows the non-dimming bottom-left chip name popup (`0x080109C0`). `PlayerAction[12]` (`A3XE 0x080B1B96` -> `DimmingChipParamTable[61]` = `(0x34, 0)`) still dispatches `DimEff34_FoldrBak` (`0x080FC50C`) through `DimmingEffectDispatch` (`0x08008E54`, setting `IsTimeFreeze = 1`), and `DimEff34_FoldrBak` state 0 omits both `0x08005288` (screen dim) and `0x08010690` (dimming banner / 65t pause), jumping straight into SFX `0x120` + 70t camera shake `(3, 70)` + 70t `EffectObj 0x08` variant 0 (`r4 = 0x00014600`, `A3XE 0x080EE8A8` / `A3XJ 0x080EF1A0`) -> `0x08010B20` + `0x08011454` -> 20t wait -> Custom Screen open (`[battle+0x36] = 1`).
- **`EffectObj 0x08` Palette Flash (`A6BE 0x080EE5A8` / `A3XE 0x080EE698` / `A3XJ 0x080EEFB0`)**:
  - Unlike EXE4–6 (`B4WE 0x080E2A34`, `BRBE 0x080E104C`, `BR6E 0x080E10C0`), which strobe BG palettes `0..8` between pure white `0x7FFF` (`(timer & 4) == 0`) and off `0x0000` (`(timer & 4) != 0`), EXE3's `EffectObj 0x08` variant 0 (`A6BE 0x080EE5C8` / `A3XE 0x080EE6B8` / `A3XJ 0x080EEFB0`) stays continuously bright across all `duration` active ticks:
    - Increments `timer` (`[obj+0x20]`, starting at `1`) and calls `SetPaletteTransform` (`A3XE 0x08002470`) with `mode = 0` (saturated RGB555 channel add via IWRAM `0x030060AC`), `count = 9` (BG palettes `0..8`), `slot = 17` (`0x11`), `dst = 0x02009A10`:
      - `(timer & 4) == 0` (ticks `1..3, 8..11, ...`): `color = 0x4210` (`+16` per 5-bit RGB channel, clamped to `31`).
      - `(timer & 4) != 0` (ticks `4..7, 12..15, ...`): `color = 0x6318` (`+24` per 5-bit RGB channel, clamped to `31`).
    - Palette-transform slot order in `ApplyPaletteTransforms` (`A3XE 0x080024C8`, slots `0..19` in order): slot `15` (`0x0F`) = `EffectObj 0x08` variant 1 dimming darken (`SUB 0..8` on BG `0..8`); slot `16` (`0x10`) = `EffectObj 0x08` variant 2 white fade-in/out (`ADD 0..31` on BG `0..8`, used by BassGS `A3XE 0x080EA490`); slot `17` (`0x11`) = `EffectObj 0x08` variant 0 palette flash (`ADD +16/+24` on BG `0..8`, **after** dimming); slots `18..19` (`0x12..0x13`) = full-screen fade (`A3XE 0x08005524`, all 16 BG & OBJ palettes).
    - FoldrBak uses variant 0 (`0x00014600`) in both `A3XE` and `A3XJ` — NOT variant 2 (white fade-in/out). Because `+16` and `+24` never drop back to `0`, bright panels saturate to pure white continuously while dark backgrounds pulse softly between pale `+16` and near-white `+24`.
- Calls `0x08010B20` (immediately fills Custom Gauge / opens Custom Screen) + `0x08011454` (reshuffles & restores all 30 folder chips, including FoldrBak itself, resetting class usage counters).
- **Does NOT heal HP** (zero HP-restore code in ROM).

## 4b. Vine Bind (`0x30`–`0x32`, PlantMan / Rope) vs Paralyze (`0x10`–`0x12`) (`A6BE`)
- **Distinct status bits & handlers (`0x080B4E28`, `0x080B5390`, `0x080AD778`)**:
  - **Paralyze (`0x10..0x12`)**: `MegaMan_StatusApplyJumpTable[1]` (`0x080B4E3F`) sets `[obj+0x2E] |= 0x0400`, duration `[90, 140, 190]` (`0x080B5A0C`), tick `0x080B53E2` decrements by `1/t` (or `2/t` while mashing), `Actor_StatusColorShader` (`0x080AD778`) blinks **`0x03FF` (yellow)**, no overlay object.
  - **Vine Bind (`0x30..0x32`)**: `MegaMan_StatusApplyJumpTable[3]` (`0x080B4EF8`) sets `[obj+0x2E] |= 0x0800`, duration `[120, 180, 240]` (`0x080B5A1A`), tick `0x080B5414` decrements by `1/t` (or **`4/t`** while mashing), `Actor_StatusColorShader` (`0x080AD778`) blinks **`0x03E0` (green)**, and `0x080ADAC2(r4=0)` immediately spawns `EffectObj 0x16` (`0x080EF5BC`, table `0x080EF624` row 0 = sprite `14-17` `wood-vines`, monitors `[owner+0x2E] & 0x0800`, pauses animation during `IsTimeFreeze`).
- **PlantMan hit count (`0x080C24E6..0x080C253A`)**: Initializes `[obj+0x22] = 3` and decrements before `blt` (`2, 1, 0` → **3 hits** at 15t intervals; hit 3 when `[obj+0x22] == 0` applies `0x3000/0x3100/0x3200`).
- **FlashMan target panels (`0x080B6944`, `0x080AF4F4`/`0x080AF4FC`)**: Regions `0x84`/`0x85` require panel occupancy bits `0x00800000` (side 0 actor) / `0x00400000` (side 1 actor), populated from `[coll+0x34] & 0xFFF80000` (`0x03006EB0`). Obstacles (e.g. Rook `row 0x32` `0x84000010 / 0x42000010`) do not set `0x00800000`/`0x00400000`, so FlashMan never targets obstacle-only panels.

## 5. GutsMan V1–V5 & ShockWav
- `10-00` shockwaves use `Shadow::WithSprite`.
- GutsWave row chains overlap every **28 frames**, silent panel cracking, **54-frame** fist-on-ground slam hold, `z = 32px` warp-ring departure.

## 6. Sprite Shadow Audit Across EXE3
- Almost all EXE3 battle sprites use `Shadow::WithSprite` or `Shadow::Ground` (40 sites audited; only BeastMan mode-0 claw afterimages hide shadows).
- `DarkHole` (`10-42`) renders under objects (`under_objects = true`).

## 7. Other Recently Verified Chips
- **IceWave1–3**: Smooth sine-wave oscillation between 2 adjacent rows, destructible; **does NOT create ice panels**.
- **PoisMask / PoisFace**: Placeable obstacle (`10-10`) that continuously sprays poison while holding A.
- **Yo-Yo1–3**: Verified ROM trajectory & multi-hit cadence (ref: `saito` commit `49ac0e7`).
- **Pushed Actor Hurtbox Sync**: When an actor is pushed during hit intake, its collision panel coordinates must be synced immediately to avoid ghost hurtboxes.

## 8. Weapon Attachment Lifetime (`AttackObj #0`, `0x080D5BD0`) & Sword Blades
- `SpawnWeaponAttachment` (`0x080D5CBC`) spawns `AttackObj #0` with owner at `[obj+0x64]` and sprite at `[obj+0x60]`; the action stores it in the owner's `[+0x4C]`.
- Update `0x080D5C64`: frees itself (hide + `0x08003168`) when `[obj+5] != 0`, or — unless `byte4` bit 6 is set — as soon as its animation reports done & non-looping (`0x08002C3C` `& 0x80`, `!(& 0x40)`); it clears the owner's `[+0x4C]` only if that still points to itself (`0x080D5C9A..0x080D5CA4`).
- Blade animations are one-shots matching MegaMan's swing poses: `0c-00` / `0c-08..0b` anim 0 = **22 steps** (= `00-00` anim `0x1D` `SWORD_SWING`, 22t); `0c-00` / `0c-0b` anim 1 = **16 steps** (= `0x1E` `SWORD_HOLD`, 16t). So every sword blade disappears with the end of the swing and is **never shown during `0x1F` (7t recover)**, even though the actions (`0x080B17EE`, `0x080B2F1C`) switch to `0x1F` without clearing `[+0x4C]`.
- VarSwrd SonicBoom / ElemSonic (`0x080B2F08..0x080B2F4A`): each next wave re-spawns `0c-00` without clearing `[+0x4C]`; the previous blade has already freed itself at its 22nd step.
- Saito (S-281): content followers live while the owner's slot holds *anything*, so a multi-swing action must re-attach without clearing the slot first (`attachment.attach` frees the previous blade) and must clear `related1` when entering `0x1F`.
