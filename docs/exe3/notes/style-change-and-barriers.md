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

## 4. Related Verified Combat Details (Style / Hit Timing)
- **Guts Machine Gun**, **mercy white flash**, and **non-restarting flinch** were verified against `A6BE` (ref: `saito` commit `0d41dc5`).
- **HUD & Custom Screen White vs Black versions** (`A6BE`/`A6BJ` vs `A3XE`/`A3XJ`):
  - Black/Blue (`A3XE`/`A3XJ`) uses green banner + gold-white text + orange digits, dark-gray HP/gauge frame palettes, monochrome Custom Screen frame palettes, and `A3XJ` pointed `<===>` banner endcaps.
