# EXE6 SlashCross A-Charge (`action 0x41`) & SonicBoom Table (`T3 #0x96`)

- **Verified ROMs**: `BR6E` (BN6 Falzar US), `BR5E` (BN6 Gregar US), `BR6J` (EXE6 Falzar JP), `BR5J` (EXE6 Gregar JP)
- **Audit date**: 2026-12-29

## Overview

When SlashCross / SlashBeast performs an A-charge sword attack (weapon `0x11`, `sub_8011CB4` in `BR6E`), the engine loads the next chip normally via `sub_80127C0(0)` and forces `action 0x41` (`sub_80EE34A` in `BR6E`). Normally only 15 sword chips pass `sub_8013236` (`chip_id ∈ [0x4C..0x4F]` or `ChipData[0x06] == 5`, with `(flags & 2) != 0` and `(flags & 1) == 0`). When the A-charge carryover glitch forces any other chip through `action 0x41`, the resulting SonicBoom attack is completely determined by the target chip's fields:

1. **Element & Damage**: Copied from `ChipData[0x04]` (`elem`) and `ChipData[0x1A]` (`dmg`, including variable-damage formulas `>= 1000`, attack boosts, and Full Synchro). Non-attack chips with `dmg == 0` spawn a 0-damage SonicBoom; chips with internal damage values (e.g. `RockCube = 200`, `ComingRd`/`GoingRd = 40`, `VDoll = 10`, `Anubis`/`Otenko`/`PoisPhar = 1`) use those values.
2. **Step-Forward (`StepSwrd` 2-panel advance)**: In `action 0x41` phase 0 (`0x080EE370` in `BR6E`), if `ChipData[0x10]` (`params` byte 0) is nonzero, `0x08015B00` checks the panel 2 columns ahead. If standable, MegaMan dashes 2 panels forward, swings, and returns; if blocked or out of bounds, the attack aborts with animation 4.
3. **SonicBoom Variant**: `ChipData[0x0C]` (`sub`) indexes the 19-entry, 16-byte descriptor table read by `T3 #0x96` (`sub_80D807C` in `BR6E`, spawned via `sub_80D8222`). `MoonBld` (`act == 0x40`) overrides `sub = 0x11` in `sub_8011CB4`.

## Table & Code Addresses

| Symbol | `BR6E` (Falzar US) | `BR5E` (Gregar US) | `BR6J` (Falzar JP) | `BR5J` (Gregar JP) |
| :--- | :--- | :--- | :--- | :--- |
| SonicBoom descriptor table (19 × 16 B) | `0x080D7F4C` | `0x080D97BC` | `0x080DB7E0` | `0x080DD040` |
| `T3 #0x96` SonicBoom update (`sub_80D807C`) | `0x080D807C` | `0x080D98EC` | `0x080DB910` | `0x080DD170` |
| `action 0x41` dispatcher | `0x080EE34A` | — | — | — |
| `ChipData` table (0x2C B/entry) | `0x08021DA8` | `0x08021DA8` | `0x080221BC` | `0x080221BC` |

- All 19 valid table entries (`sub = 0x00..0x12`) are **byte-for-byte identical** across all four builds.
- For `sub >= 0x13`, `T3 #0x96` reads out of bounds directly into the Thumb machine code immediately following the table (`0x080D807C+` in `BR6E`). Because branch offsets and literal pools differ per build, OOB sprite/region corruption and crash behavior are version-dependent.

## SonicBoom Descriptor Table (`0x00..0x12`)

Each 16-byte entry:
- `+0x00`: `SelfCollisionType` (`0x07` = attack + sword secondary)
- `+0x01`: `TargetCollisionType` (`0x05`)
- `+0x02`: `HitModifierBase` (`0x03` = flinch + flash invincibility; `0x01` = flinch only, **no flash invincibility**)
- `+0x03`: `Region` shape ID
- `+0x04..+0x05`: Sprite `(category, index)`
- `+0x06..+0x07`: Animation / orientation flags
- `+0x08..+0x09`: Visual/lifetime fields
- `+0x0A`: Palette offset (`0x00` blue, `0x10` heat, `0x20` aqua, `0x30` elec, `0x40` wood, `0x50` blade, `0x60` muramasa, `0xA0` dark)
- `+0x0B`: `StatusEffectBase` (`0x10` = paralyze via `0x0801A258` when nonzero)
- `+0x0C..+0x0F`: Horizontal velocity (`0x00080000` = 8 px/frame)

| `sub` | Archetype | Region | `HitMod` | Extra Effects |
| :---: | :--- | :---: | :---: | :--- |
| `0x00` | Sword | `0x01` (1×1) | `0x03` | — |
| `0x01` | WideSwrd | `0x04` (1×3) | `0x03` | — |
| `0x02` | LongSwrd | `0x02` (2×1) | `0x03` | — |
| `0x03` | WideBlde | `0x04` (1×3) | `0x03` | Blade palette (`0x50`) |
| `0x04` | LongBlde | `0x02` (2×1) | `0x03` | Blade palette (`0x50`) |
| `0x05` | LifeSrd | `0x11` (2×3) | `0x03` | Heavy sword SFX `0xCE` |
| `0x06` | DrkSword | `0x11` (2×3) | `0x03` | Dark palette (`0xA0`), SFX `0xCE` |
| `0x07` | LifeSrd (alt) | `0x11` (2×3) | `0x03` | Normal sword SFX `0xB0` |
| `0x08` | Muramasa | `0x02` (2×1) | `0x03` | Crimson palette (`0x60`) |
| `0x09` | FtrSword | `0x06` (3×1) | `0x03` | — |
| `0x0A` | CrosSwrd | `0x0B` (X-5) | `0x03` | Spawns second wave (`r4=0x100`) |
| `0x0B` | DblDream 1st | `0x11` (2×3) | `0x01` | **No flash**; loops 2nd swing as `sub=0x12`, SFX `0xCE` |
| `0x0C` | FireSwrd | `0x04` (1×3) | `0x03` | Heat palette (`0x10`) |
| `0x0D` | AquaSwrd | `0x04` (1×3) | `0x03` | Aqua palette (`0x20`) |
| `0x0E` | ElecSwrd | `0x04` (1×3) | `0x01` | **No flash + Paralyze** (`fB=0x10`), elec palette (`0x30`) |
| `0x0F` | BambSwrd | `0x04` (1×3) | `0x01` | **No flash**, wood palette (`0x40`) |
| `0x10` | SlashCross B-charge | `0x04` (1×3) | `0x03` | Sprite `(0x10, 0x3B)`, anim 12, no sword arm |
| `0x11` | MoonBld | `0x10` (8-panel ring) | `0x03` | **Inflicts HP drain bug Lv+1** (`sub_801A4D0(0x18, 1)` at `0x080D815C`), anim 12 |
| `0x12` | DblDream 2nd | `0x11` (2×3) | `0x03` | Single 2×3 wave, SFX `0xCE` |

## Stack Quirk on `sub == 0x0B` (`action 0x41` Phase 8)

In `action 0x41` phase 8 (`0x080EE406` in `BR6E`), the prologue is `push {r4, r6, r7, lr}` (unlike normal Sword `action 0x13`, which also pushes `r8`). However, the `sub == 0x0B` second-swing loop exit (`0x080EE4EA` in `BR6E`; also present in `BR5E`, `BR6J`, `BR5J`) was copied from `action 0x13` and executes `pop {r0}; mov r8, r0; pop {r4, r6, r7, pc}` — popping 5 words instead of 4. Because the `action 0x41` dispatcher (`0x080EE34A`) only pushed `{lr}` before calling phase 8, the extra pop happens to consume the dispatcher's saved `lr` directly into `pc`, skipping `0x080EE356: pop {pc}` without crashing the stack pointer (though clobbering `r4`/`r6`/`r7`/`r8`).
