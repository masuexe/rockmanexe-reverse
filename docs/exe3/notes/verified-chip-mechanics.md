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
  3. Whip flurry (`anim 3 / 4 / 5`): **24 frames** uninterrupted `anim 4`, `10-15` ribbon glow on Roll, `collision.attack`, `hit_mod = 3`, Roll hit sparks.
  4. Sky-leap departure + early `WarpInPlayer`.
  5. **54-tick** falling heart (`10-16` / `10-17`) raw-healing **`30 / 50 / 80` HP** (Roll V1–V3) or **`300` HP** (BigHeart).
- **ROM heal table (`0x080B6F0C`)**: Stores half-values `[15, 25, 40]` doubled at `0x080D8252` (NOT BN4–6's `60/100/140`).

## 3. BeastMan V1–V5
- Continuous flying claw/head trajectories, `Shadow::WithSprite` 32×32 claw rendering, vertical flip (`vflip`) on Strike 2, portal effects, blinking `0x814A` afterimages, stops on obstacles, supports A/B-mash bonus hits.
- Note: BeastMan mode-0 claw afterimages are one of the very few legitimate `shadow = hidden` sprite sites in EXE3.

## 4. FoldrBak (`A3XE` `0x080FC50C`, `A6BE` `0x08010B20` / `0x08011454`)
- **Non-dimming** white-flash time-freeze (NOT standard dimming banner freeze).
- Calls `0x08010B20` (immediately fills Custom Gauge / opens Custom Screen) + `0x08011454` (reshuffles & restores all 30 folder chips, including FoldrBak itself, resetting class usage counters).
- **Does NOT heal HP** (zero HP-restore code in ROM).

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
