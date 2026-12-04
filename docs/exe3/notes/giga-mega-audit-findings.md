# EXE3: Giga & Mega Chip ROM Audit Findings

- **Verified ROMs**: `A6BE` (Mega Man Battle Network 3 White US), `A3XE` (Mega Man Battle Network 3 Blue US)
- **Context**: Follow-up ROM verification across all 26 Giga chips (10 version exclusives, `BassGS`, 15 V5 Navis), all 86 Mega chips (64 Navi V1–V4/Roll/Punk + 22 Non-Navi), `Mole1–3`, and related engine/custom-screen/collision rules.

## 1. `CollisionMaskTable` (`A6BE` `0x080AF51C`)

Verified collision rows `(side0_mask, side1_mask)` queried when resolving attack vs target interaction:

| Row | `side0` / `side1` Mask | Semantics |
| :--- | :--- | :--- |
| `0x01` | `0x80000000 / 0x40000000` | Basic collision |
| `0x02` | `0x1A000002 / 0x2C000002` | Neutral body/obstacle target |
| `0x12` | `0x80000004 / 0x40000004` | Non-Invis-piercing `attack` (dimmed bit `0x04`) |
| `0x19` | `0x1A000086 / 0x2C000086` | Non-Invis target mask (spares Invis/Flashing/Mole) |
| `0x1A` | `0x80000094 / 0x40000094` | `thrown` (`0x80`) + `breaking` (`0x10`), does NOT pierce Invis |
| `0x1C` | `0x80000014 / 0x40000014` | `breaking` (`0x10`), does NOT pierce Invis |
| `0x1F` | `0x80000015 / 0x40000015` | `breaking` + pierces Invis (`bit 0` = `1`), e.g. `FlashMan` |
| `0x22` | `0x80000095 / 0x40000095` | `thrown` + `breaking` + pierces Invis + hits `Mole`, e.g. `BassGS` Vanishing World |
| `0x2B` | `0x8000000C / 0x4000000C` | `slash` (`0x08`) + dimmed (`0x04`), does NOT pierce Invis (`ProtoMan`, `JapanMan`, `DeltaRay`) |
| `0x2C` | `0x1A00000E / 0x2C00000E` | Invis-piercing target mask |
| `0x2D` | `0x80000495 / 0x40000495` | Piercing + thrown + breaking + obstacle/chip-destruction bit (`0x00000400`) |
| `0x31` | `0x84000004 / 0x42000004` | Destructible 1-HP projectile, does NOT pierce Invis (`DarkMan` bats) |
| `0x37` | `0x5A101F76 / 0xAC101F76` | Obstacle/panel-entity broad target mask |
| `0x48` | `0xC0000010 / 0xC0000010` | Both-sides `breaking` attack (`ZeusHamr`) |

## 2. Custom Screen Chip Fold & Rules (`A6BE` `0x0800F878`)

- **Chip Fold/Absorption (`0x0800F878`)**: When confirming the Custom Screen hand selection, chips flagged `ABSORBS_FOLLOWING` (`GaiaSwrd`, `GaiaBlad`) fold all subsequent selected chips on the Custom Screen into their attack bonus (`custom_commit` accumulation) rather than leaving them in hand at runtime.
- **Plus Modifier Exclusion (`NO_PLUS_MODIFIER`)**: `Muramasa` rejects `Atk+` / `Navi+` / elemental `+30` modifier chips in Custom Screen hand assembly (`applies()` check).
- **Barrier / Aura (`LifeAura` / `Aura`)**: Timer initializes at `3000` ticks, counts down during dimmed cutscenes, and pauses while the Custom Screen is open.
- **Refused Chips (`refused_keeps_chip = false`)**: When `chip_check` / `chip_cost` refuses a chip (such as an unauthorized Dark/Hole chip like `Bass`, `Serenade`, `DarkAura`, or empty `NavRcycl`), the attack's chip ID is replaced with `invalid` so `last_navi_chip` is not polluted.

## 3. `JapanMan` (`A6BE`, Chips `0x129`–`0x12D`)

- **Flurry Hitbox (`0x080D3C98`)**: Parameter word `0x2B2C0904` — uses collision `row 0x2B` (non-Invis-piercing `slash`, dimmed spare).
- **Finisher Hitbox (`0x080D3B76`)**: Parameter word `0x2B2C0901` — uses `row 0x2B` with a 4-tick active window (`[r7, #0x20] = 4`).
- **Spear Tip Overlay**: Uses `Eff[0x0B]` (`08-10` animation `7 + parent.anim`) synchronized to JapanMan's sprite animation, flip, and position.

## 4. `Punk` (`A6BE` `0x080C9B78` / `A3XE` `0x080C9C68`, Actor `0x45`)

- **5-Move Priority Dispatch (`A6BE 0x080CA528`)**:
  - Init flags on actor (`0x080C9C28..0x080C9C7E`):
    - `[r5+0x0D]`: Key Item `0x39` (`WrstBand`, Mr. Famous's Wristband) copied into `0x020385E0[side*2]` during battle setup (`0x080071F0..0x08007306`).
    - `[r5+0x0E]`: `1` iff user stands on own back-center panel `(1, 2)` (side 0) or `(6, 2)` (side 1).
    - `[r5+0x0F]`: `1` iff `[player_sub+0x28] == 0xFFFF` (buster charge accumulator `[player_sub+0x26]` snapshotted into `+0x28` on chip-use A press at `0x080B46FE..0x080B4702`).
  - Dispatch order:
    1. `WrstBand && back_center && full_charge && Cmd2` -> Action `0x14` (`0x080CA214`): Dual Rollers (`100+b` × 2, 80t) transitioning into Action `0x10` (Teleport + 2× Wide Slash `200+b` × 2).
    2. `Cmd1` (`B -> Back`) -> Action `0x0C` (`0x080C9F94`): Giant Ball (`400+b`, no charge/position gate).
    3. `back_center && full_charge` (no command) -> Action `0x10` (`0x080CA0B4`): Standalone Teleport + 2× Wide Slash (`200+b` × 2, no rollers).
    4. `WrstBand || hp <= max_hp / 4` -> Action `0x08` (`0x080C9EA0`): Sine-Wave Roll (`360+b`).
    5. Fallback -> Action `0x04` (`0x080C9D48`): Perimeter Loop Roll (`180+b`).
- **Command 1 Input Polling (`A3XE 0x080CA590`)**: Detects `B` -> `Back` within a 48-tick window with same-frame fallthrough handling.
- **Command 2 Input Polling (`A3XE 0x080CA5C2`)**: Detects exclusive single-button held sequence `Down -> Forward -> Down -> Forward` within a 48-tick window.
- **Teleport Targeting (`A6BE 0x080CA388` / `A3XE 0x080CA478`, shared by Actions `0x10` & `0x14`)**:
  - Scans outward (`2..6` for side 0, `5..1` for side 1) across rows `1..3` testing `[0x10000000, 0x20000000]` (**opponent actor body**, NOT panel alliance).
  - Steps 1 column back (`enemy_col - dir`), then scans backward along row 2 toward `back_col`: aborts immediately if `SOLID (0x10)` is absent (`0x080CA402`), tests obstacle mask `0x0E000000` (`0x080CA40C`) and no opponent actor on `(col, 2)` (`0x080CA44C`).
  - Never checks panel alliance, allowing Punk to warp directly onto opponent-owned panels (`(enemy_col - dir, 2)`).
- **Slash (`A6BE 0x080CA16C..0x080CA20C` / `A3XE 0x080CA294..0x080CA2E0`)**: Spawns sparkless (`0xFE`) non-Invis-piercing `row 0x12` attack (`0x1213FE04`, wide `region 0x04`) twice (`timer == 23` and `16`) and spawns `SimpleFx[0x3F]` (`14-1a` anim 0) at `(x, y - 1px, z - 1px)` at `timer == 13`.

## 5. Other Verified Mega, Giga & Asset Details (`A6BE` / `A3XE`)

- **`Anubis` vs `PoisPhar`**:
  - `Anubis`: `50 HP`, `6`-tick poison interval, sprite `0c-29` `anim 0`, paused while dimmed.
  - `PoisPhar` PA: `300 HP`, `1`-tick poison interval, sprite `0c-29` `anim 1`.
- **`FlamMan`**: Spawns `Eff[0x1E]` candle visuals and `Eff[0x1D]` flame breath (`collision.attack`).
- **`DarkMan`**:
  - Spawns `Eff[0x29]` bat-hole portals and `attack_object`-destructible bats (`row 0x31` `0x84000004 / 0x42000004`, non-Invis-piercing).
  - Indestructible `DarkHole` timing: `23` ticks open animation before solid-panel placement check -> `300` ticks active -> `100` ticks warning blink -> `18` ticks close animation (no puff FX).
- **Verified Sprite / SFX Assets**:
  - `NavRcycl` holo: sprite `0c-37`
  - `BassGS` Vanishing World beam: sprite `10-55`
  - `AlphArm` Σ / Ω portal: sprite `10-56`
  - `Mole1`–`3` underground hole: sprite `14-12`
  - `Punk` slash effect: sprite `14-1a`
  - `DeltaRay` fail SFX `0x84`, `Bass+` warp SFX `0x110`, `AlphArm` wide attack SFX `0x139`
