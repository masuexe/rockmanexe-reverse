# EXE2 Collision, Damage Intake, Barriers/Auras, Statuses & Movement

Verified against both `AE2E` (US) and `AE2J` (JP).

## 1. Collision Pool, Spatial Grid & IWRAM Hit Registration

- **Collision Pool**: `0x02007F20` (`32` slots × `0x40` B, slot allocation bitmask at `0x02006258`). Allocated by `0x08083E68` (`AE2E`) / `0x08083C2C` (`AE2J`), freed by `0x08083EA4` (`AE2E`) / `0x08083C68` (`AE2J`).
- **Panel Collision Grid**: `0x02016000`, indexed by `(panel_y << 10) + (panel_x << 7)` (`0x80` B = up to 32 `u32` collision pointers per panel). Populated each frame in IWRAM via `0x03007338` (`ALL`), cleared via `0x0300736C` (`ALL`), and pair-tested via `CollisionCheckPanelPairs` (`0x08084170` US / `0x08083F34` JP) calling IWRAM **`IwramCollisionHitRegister` (`0x03007478`, `ALL`)** symmetrically for `(A, B)` and `(B, A)`.
- **No Packed Damage Word**: `CollisionSetupForActorOrAttack` (`0x08082B1C` US / `0x08082954` JP) copies `obj[+0x2C]` (`u16`) directly into `col[+0x10]` (`u16`) with no flag bits in the damage integer.

### `0x40`-Byte Collision Record (`0x02007F20 + 0x40 * slot`)

| Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u8` | `flags` | `0x01` allocated, `0x02` pending free, `0x10` submitted this frame |
| `+0x01` | `u8` | `region` | `0x00` disabled; `0x01..0x7F` panel-offset list (`0x0808444C` US); `>= 0x80` 18-panel bitmask (`0x080844A8` US) |
| `+0x02` | `u8` | `element` | `0` Null, `1` Elec, `2` Heat, `3` Aqua, `4` Wood, `5` Direct/Guard-Bypass |
| `+0x03` | `u8` | `side` | `0` left, `1` right |
| `+0x05` | `u8` | `body_immunity` | `0x01` mercy white-flash, `0x02` Invis / DropDown / PopUp / mercy-blink, `0x04` Guard / Shield, `0x80` Shadow body |
| `+0x06` | `u8` | `barrier_id` | Active Barrier/Aura ID (`0x00`, or `0x04..0x28` step `4`) |
| `+0x08..+0x09` | `u8[2]` | `panel_x`, `panel_y` | Center panel coordinates (`1..6`, `1..3`) |
| `+0x0A` | `u8` | `atk_hit_mod` | Outgoing hit reaction index (`0..5`) |
| `+0x0B` | `u8` | `recv_hit_mod` | Max received hit reaction index (`max(recv_hit_mod, atk_hit_mod)`) |
| `+0x10` | `u16` | `atk_damage` | Outgoing raw damage |
| `+0x12` | `u16` | `total_damage` | Summed elemental + Null received damage (`+0x14..+0x1C`) |
| `+0x14..+0x1E` | `u16[6]` | `dmg_buckets[6]` | Per-element received damage: `+0x14` Null (`0`), `+0x16` Elec (`1`), `+0x18` Heat (`2`), `+0x1A` Aqua (`3`), `+0x1C` Wood (`4`), `+0x1E` Direct/Poison (`5`) |
| `+0x20` | `u32` | `already_hit_mask` | Per-attack bitmask of collision slots already struck (prevents multi-frame re-hits) |
| `+0x24` | `u32` | `recv_hit_flags` | Accumulated `atk.self_mask & tgt.vuln_mask` status/property bitflags |
| `+0x28` | `u32` | `self_slot_bit` | `1u << slot` |
| `+0x2C` | `u32` | `self_mask` | Category (bits `31..25`) + attack property/status flags (`0x080844F0` US / `0x080842A4` JP) |
| `+0x30` | `u32` | `vuln_mask` | Accepted attacker categories + accepted status/property flags |
| `+0x34` | `void*` | `owner_obj` | Owning Pool object pointer |

### `col+0x2C` / `col+0x24` Attack Property & Status Bitflags

EXE2 stores statuses and hit properties directly in the 32-bit collision mask (`col+0x2C` → `col+0x24`):
- `0x00000001`: **Paralyze** (`90`f, `obj+0x2E |= 0x0400`, `0x080852EE` US; `-3`f per button press; `60`f on Elec Style Charge Shot)
- `0x00000008`: **Magnet Bind / Movement Lock** (`300`f, `obj+0x2E |= 0x0008`, `"14-0b"` visual; `-11`f per button press)
- `0x00000010`: **Ice Freeze** (`240`f, `obj+0x2E |= 0x0800`, `0x080855DA` US, `"10-0e"` Ice Cube visual; `-11`f per button press)
- `0x00000020`: **Step-Shock** (`180`f, `obj+0x2E |= 0x1000`)
- `0x00000040`: **Break** (pierces Guard `col+0x05 & 0x04`, shatters `StoneBod`, deals `+200` bonus Null damage to Ice-Frozen targets)
- `0x00000080` / `0x00001000`: **Sword / Underground-hit** (`0x00001080` required to hit `Shadow` `col+0x05 & 0x80`; `0x00001000` triggers `AntiSwrd`)
- `0x00000100..0x00000800`: Elemental status hit markers (`0x0100` Elec, `0x0200` Heat, `0x0400` Aqua, `0x0800` Wood; matched by `ActorBonusBreakAndStatusWeaknessDamage` `[0, 0x100, 0x200, 0x400, 0x800][obj.elem]` for `+300` weakness damage — unrelated to Step-Shock `0x1000`)
- `0x00002000` / `0x00004000`: Wind push Left (`dir=1`) / Right (`dir=3`)
- `0x00008000`: Confuse (`180`f)
- `0x00010000`: Active during Screen Dim
- `0x00020000`: **Invis-piercing** (hits through `col+0x05 & 0x03`, i.e. Mercy, `Invis1..3`, `DropDown`, `PopUp`)
- `0x00080000`: `Jealosy` chip-destruction flag (zeroes `obj[+0x1A]`)
- `0x00100000`: `+200` bonus Null damage marker

### Exact Order of Operations: Hit Registration (`0x03007478`) & MegaMan Hit Intake (`0x08085B28` US / `0x080858BC` JP)

1. **IWRAM `IwramCollisionHitRegister` (`0x03007478`)**:
   - **Invis / Mercy Gate (`0x030074F4`)**: If either side has `col[+0x05] & 0x03` (`Mercy` `0x01` or `Invis`/`DropDown`/`PopUp` `0x02`) and the opposing `col[+0x2C]` lacks `0x00020000`, the pair is ignored.
   - **Shadow Gate (`0x0300751C`)**: If either side has `col[+0x05] & 0x80` (`Shadow1..3`) and the opposing `col[+0x2C]` lacks `0x00001080` (Sword), the pair is ignored.
   - **Screen-Dim Gate (`0x0300748A`)**: While `BattleState[+0x16] != 0`, at least one side must carry `0x00010000`.
   - **Category Alignment (`0x030074A4`)**: `(tgt.vuln_mask & atk.self_mask & 0xFE000000) != 0`.
   - **Guard Gate (`0x030074B4..0x030074D8`)**:
     - If `atk.element == 5`: bypasses Guard completely, ORs flags into `tgt.recv_hit_flags`, and adds `atk_damage` into `tgt.dmg_buckets[5]` (`+0x1E`).
     - Otherwise `r0 = tgt.vuln_mask & atk.self_mask` is ORed into `tgt.recv_hit_flags`. If `tgt.body_immunity & 0x04` (Guard) and `!(r0 & 0x40)` (not Break), damage and `hit_mod` are blocked (spawning Guard Tink FX `0x2B` + SFX `0x6F`/`0x112` at `0x08001218`).
   - **Accumulation (`0x030074DA..0x030074EC`)**: `tgt.dmg_buckets[atk.element] += atk.atk_damage`; `tgt.recv_hit_mod = max(tgt.recv_hit_mod, atk.atk_hit_mod)`.
2. **`MegaManAntiTrapDispatch` (`0x08085CFA` US / `0x08085A86` JP)**: Checks `AntiDmg` (`0x14`, `0x08085D32`, `100` dmg counter) and `AntiSwrd` (`0x18`, `0x08085E00`, `100` dmg `3`-slash counter). While dimmed (`BattleIsScreenDimmed` `0x08010F84`), hits latch into `[ai+0x78]` and swallow damage until undimmed. When undimmed and latched, firing is gated **only** on `[obj+0x1F] == 0` (not forced-sliding), `[obj+0x09] == 0x24` (normal active state — not Entry/Delete/Dead/Flinch/Knockback/Paralyze/IceFreeze), and `[obj+0x1E] == 0` (not in Paralyze/IceFreeze substate); when those pass (`0x08085D64..0x08085DC4` / `0x08085E34..0x08085E94`), it **immediately interrupts any active non-dimming chip/weapon action (`[obj+0x06]`) or D-pad move (`[obj+0x04]`)**, zeroes all incoming damage/status buckets and trap slot `[ai+0x16]`, runs interrupt/attachment/move cleanup (`0x080861D2`, `0x080861F8`, `0x08086110(7)`, `0x08010C24`), writes `[obj+0x06] = 0xD4` (`em00atk[53]`) or `0xD8` (`em00atk[54]`) at phase `0`, and executes step 0 on that **same tick** via `0x0808522E -> 0x080863DC`.
3. **`ActorBonusBreakAndStatusWeaknessDamage` (`0x080833A4` US / `0x080831DC` JP)**:
   - Flag `0x00100000` → `+200` Null damage (`+0x14`), `recv_hit_mod >= 3`.
   - Elemental status weakness hit (`0x08083404` table: `col+0x24 & [0, 0x100, 0x200, 0x400, 0x800][obj.elem]`) → **`+300` Null damage**, `recv_hit_mod >= 3` (unrelated to Step-Shock `0x1000`).
   - Break (`0x40`) against an **Ice-Frozen** target (`obj+0x2E & 0x0800`) → **`+200` Null damage**, `recv_hit_mod >= 3`.
4. **`ActorDamageAuraAndStatusIntake` (`0x0808301E` US / `0x08082E56` JP)**:
   - Guard strip: if `col+0x05 & 0x04` and Break `0x40` hit, clears Guard (`0x04`); if non-Break hit, strips `0x0030FFFF` from `col+0x24`.
   - **`PanelHazardAndModifierIntake` (`0x08084250` US / `0x08084014` JP)**: applies Lava (`+50` Heat), Poison (`+1` to `+0x1E`), Wood-on-Grass (`+1` HP heal), Holy (`0.5×` rounded up), Grass+Heat (`2×` Heat), Ice+Elec (`2×` Elec).
   - Sums buckets `+0x14..+0x1C` into `col+0x12`; if `col+0x12 > 0`, runs **`BarrierAndAuraDamageIntake` (`0x080834FE` US / `0x08083332` JP)**.
   - Applies `Jealosy` (`0x00080000`), `Ice Freeze` (`0x10`, `240`f), `Paralyze` (`0x01`, `90`f), `Step-Shock` (`0x20`, `180`f), `Magnet Bind / Movement Lock` (`0x08`, `300`f, `"14-0b"`), and `Confuse` (`0x8000` at `0x08085CB4` US).
5. **`ActorElementWeaknessAndStoneBodyCalc` (`0x08083420` US / `0x08083258` JP)**:
   - Stepping onto a panel while **Step-Shocked** (`obj+0x2E & 0x1000` & `0x0040`, set at D-pad move completion `0x080858C4` and forced slide arrival `0x08085454`) adds `+10` Null damage and sets `recv_hit_mod >= 1` (`0x0808342A..0x08083454` US — runs after Guard/Invis/Mercy/Barrier/Holy and before StoneBody clamp `0x0808347A` and UnderShirt `0x08085C90`).
   - **Elemental Body Weakness (`2×`)**: doubles the weakness bucket in `col+0x14..+0x1C` via `0x080834D8` (`[0, 8, 6, 2, 4]`) and spawns `[!]` FX `0x22`:
     - **Heat (`2`) > Wood (`4`) > Elec (`1`) > Aqua (`3`) > Heat (`2`)**.
   - **StoneBody (`obj+0x2E & 0x4000`)**: re-sums `+0x14..+0x1C`; if total `> 0` and not Break (`!(col+0x24 & 0x40)`), clamps `col+0x12` to **`1` HP**. (If Break `0x40` hit, `StoneBod` shatters at `0x08085174` US.)
6. **Post-Multiplier & HP Subtraction (`0x08085ECE` & `0x08085C90` US)**:
   - Hard Mode flag `(8, 100)` (`0x08085ECE` US) multiplies MegaMan received buckets by `1.5×` (`dmg + ((dmg + 1) >> 1)`).
   - Adds `col[+0x1E] + col[+0x12]` into `mm_runtime[+0x74]` (capped at `99,999`).
   - **`UnderShirt` (`obj+0x2E & 0x0100`, `0x08085C90` US)**: if `damage >= current_hp` and `current_hp > 1`, clamps `current_hp` to **`1`**.
7. **Hit Reaction, SuperArmor & Mercy Invincibility (`0x08085BE8` US)**:
   - Looks up `recv_hit_mod` (`0..5`) in `gActorHitModReactionTable` (`0x08084388` US: `[0x00, 0x01, 0x00, 0x03, 0x05, 0x07]`) or `gMegaManHitModReactionTable` (`0x0808438E` US: `[0x00, 0x01, 0x03, 0x03, 0x05, 0x07]`):
     - `hit_mod = 0` (`0x00`): No flinch, no mercy invincibility.
     - `hit_mod = 1` (`0x01`): Flinch **without** mercy invincibility (`No-Flash`).
     - `hit_mod = 2` (`0x03` MegaMan / `0x00` Actor): Flinches + grants mercy invincibility to MegaMan; does not flinch/flash non-MegaMan actors.
     - `hit_mod = 3` (`0x03`): Standard flinch + mercy invincibility.
     - `hit_mod = 4` (`0x05`): 1-panel knockback (`obj+0x09 = 0x10`) **without** mercy invincibility.
     - `hit_mod = 5` (`0x07`): 1-panel knockback + mercy invincibility.
   - **Mercy Invincibility (`bit 0x02`)**: Suppressed if Ice-Frozen (`obj+0x2E & 0x0800`; both Ice Freeze `0x10` at `0x08083088` and Paralyze `0x01` at `0x080830BA` also zero `recv_hit_mod` `col[+0x0B]` on infliction). Otherwise sets `obj[+0x1B] = 60`f (white palette flash, `col+0x05 |= 0x01`) and `obj[+0x2A] = 120`f (remaining `60`f `61..120` toggle visibility every `2`f with `col+0x05 |= 0x02`, **120 frames = 2.0 s total**).
   - **SuperArmor (`0x08085C20` → `0x08085C88` US = `[0, 1, 0, 0, 0, 1]`)**: Active in **Guts Style (`1`)** and **HubStyle (`5`)**; skips both `bit 0x01` flinch and `bit 0x04` knockback while preserving `bit 0x02` mercy invincibility.

## 2. Barriers & Auras (`col+0x06`, `0x08083510` US / `0x08083344` JP)

EXE2 has **10 Barriers/Auras** activated by `ChipAct35_BarrierAndAura` (`0x080880F0` US / `0x08087E64` JP; `Shield` Style `4` and `HubStyle` `5` also start battle with `Barrier` `0x04` at `0x080850FE` US). `BarrierAndAuraDamageIntake` runs **after** panel modifiers (`0x08084250`) and **before** target body weakness (`0x08083456`):

| `col+0x06` | Chip ID & Name | Type & Threshold | Elemental Weakness & Exact ROM Behavior |
| :---: | :--- | :--- | :--- |
| `0x04` | `112` `Barrier` | 1-hit Barrier (any dmg) | Absorbs 100% of any single hit (`+0x14..+0x1C`, `hit_mod`, `0x0030FFFF` statuses cleared) and breaks (`col+0x06 = 0`). |
| `0x08` | `163` `BblWrap` | Regenerating 1-hit (`180`f) | Non-Elec hit: absorbs 100% and breaks, then regenerates after **`180` frames (`3.0` s)** (`mm_runtime+0x14` at `0x080860AA` US). **Elec (`+0x16 > 0`)**: breaks **permanently** (`+0x14 = 0` at `0x0808609A`) AND **Elec damage, statuses, and `hit_mod` pierce straight through to HP**. |
| `0x0C` | `164` `LeafShld` | Healing 1-hit Shield | Absorbs 100% of any single hit, **heals owner by `col[+0x12]`** (`0x08083582` US), and breaks (`col+0x06 = 0`). No Heat pierce. |
| `0x10` | `165` `AquaAura` | Threshold **`10`** | Zeroes all non-Elec buckets if `< 10`; breaks if non-Elec `>= 10` (still dealing `0` HP damage). **Weak to Elec (`+0x16 > 0`)**: breaks instantly regardless of damage AND **Elec damage + statuses + `hit_mod` pierce through to HP**. |
| `0x14` | `166` `FireAura` | Threshold **`40`** | Blocks `< 40`; breaks on `>= 40` (`0` HP dmg). **Weak to Aqua (`+0x1A > 0`)**: breaks instantly AND **Aqua damage pierces to HP**. |
| `0x18` | `167` `WoodAura` | Threshold **`80`** | Blocks `< 80`; breaks on `>= 80` (`0` HP dmg). **Weak to Heat (`+0x18 > 0`)**: breaks instantly AND **Heat damage pierces to HP**. |
| `0x1C` | `168` `ElecAura` | Threshold **`100`** | Blocks `< 100`; breaks on `>= 100` (`0` HP dmg). **Weak to Wood (`+0x1C > 0`)**: breaks instantly AND **Wood damage pierces to HP**. |
| `0x20` | `169` `LifeAur1` | Threshold **`100`** | Blocks all `< 100`; breaks on single hit `>= 100` (`0` HP dmg). No elemental weakness. |
| `0x24` | `170` `LifeAur2` | Threshold **`150`** | Blocks all `< 150`; breaks on single hit `>= 150` (`0` HP dmg). No elemental weakness. |
| `0x28` | `171` `LifeAur3` | Threshold **`200`** | Blocks all `< 200`; breaks on single hit `>= 200` (`0` HP dmg). No elemental weakness. |

- **Visuals, Sprites, Palettes, `hidden_parts` & SFX (`Effect2A_BarrierVisual` `0x080BD72C` US, Table `0x080BD64C` US)**:
  - `Barrier` (`0x04`): `"0c-04"` (`anim 0: 22L`), `palette = 0`, offset `(0, -2, 0)`, spawn SFX **`0xCE`**.
  - `BblWrap` (`0x08`): `"0c-1c"` (`anim 0: 46L` up, `anim 1: 6E` pop), `palette = 0`, offset `(0, -2, 0)`, spawn/regrow SFX **`0xAB`**, pop SFX **`0xAD`**. Its `180`f regrow timer (`0x08086062` US) ticks independently of status ailments (even while Frozen or Step-Shocked).
  - `LeafShld` (`0x0C`): `"0c-1d"` (`anim 0: 30L`), `palette = 0`, offset `(0, -2, 0)`, spawn SFX **`0xCE`**.
  - `AquaAura`..`LifeAur3` (`0x10..=0x28`): `"0c-1a"` (`anim 0: 9L` up, `anim 1: 19E` dissolve), offset `(0, -2, -3)`, spawn SFX **`0xCE`**, palettes **`[2, 1, 4, 3, 0, 0, 0]`**, OAM sub-part hide masks (`spr+0x28` hiding unused threshold digit parts) = **`[0x01F00000 ("10"), 0x02F00000 ("40"), 0x03700000 ("80"), 0x03B00000 ("100"), 0x03B00000 ("100"), 0x03D00000 ("150"), 0x03E00000 ("200")]`**.
- **Duration & Wind Interaction**:
  - All 10 Barriers and Auras in EXE2 have **infinite duration** (no expiration timer exists on `MegaManBarrierVisualAndBubbleWrapUpdate` `0x08086062` US or Effect `0x2A` `0x080BD72C` US).
  - **`Wind`, `Fan`, `Tornado`, `Twister`, `Blower`, `AirMan`, `Gater`, `Bass`, and `Darkness` DO NOT write `col[+0x06] = 0` in EXE2** (`NorthWind` does not exist in EXE2; `0x080A1D24` & `0x080A1FF8` in `Gater` Actors `0x4E`/`0x4F` clear partner `Object[+0x06]` sync flags, not `CollisionRecord[+0x06]`). Instead, `Darkness` (`Chip 303`, `Dim 0x41` `0x080C81F0`) executes **two sequential `3000`-damage `Break` attacks**: Gospel's `7`-panel breath (`Act 0x57` / `Atk 0x96`, `3000` Null `Break`) shatters even `LifeAur3` (`200`), and Bass's `1×3` Earthbreaker swoop (`Act 0x59` / `Atk 0x6B`, `3000` Null `Break`) immediately strikes the exposed target for `3000` HP.

### Obstacle Registries, `Prism`, `AntiRecv` & Key Field Objects (`AE2E`)
- **Two Separate Per-Side Obstacle Registries**:
  - **Class 0 (`0x08084760` US, `2` slots/side FIFO in `0x02009490`)**: `RockCube` (`144`, `"10-0e"`, `200` HP, `6000`f, slides via `ObstaclePushSlide` `0x08084B14` at `10` px/f = `4`f/panel for `200` Null Break and shatters on impact), `Guardian` (`146`, `"10-25"`, **`10` HP**, `6000`f, `ObstacleHitIntakeNoCrushCheck` `0x08084878`, hit by either side; punishes **only once when destroyed to `0` HP by an attack**, triggering `Dim 0x0C` `0x080C3FA4` for **`200` Elec Break + Invis-piercing (`self_idx=0x0C`)** across all 9 panels of the striker's side with SFX `0xBB`), and `Mine` (`94`, `Dim 0x29` `0x080C6318`, displays `"Mine"` telop on both consoles, evicts active Class-1 summon via `0x080861BE` AND registers in Class 0).
  - **Class 1 (`0x080861BE` US, `1` slot/side in `mm_runtime[+0x6C]`)**: `Prism` (`145`), `BlkBomb` (`255`, evicted/registered on throw, `"10-30"`, `45`f flight `0x02C000`/`vz0=0x0272EF`, `0` landing damage, **`40` HP**, `6000`f, `ObstaclePushSlide` `0x08084B14`, Heat hit waits for undim before igniting `200`+plus Heat across entire territory it sits on with `Eff1A[1]` staggered `14-00:1` blasts & SFX `0xED`), `Wind`/`Fan` (`147..148`, `"04-23"` `anim 1`, **`80` HP**, `6000`f, cycles rows `y = 3, 2, 1` every `12`f spawning `"10-31"` `Atk 0x2A` gusts at `10` px/f), `Candle1..3` (`141..143`, `"10-0a"` `pal 0..2`, placed **1 panel directly ahead `(x+dir, y)`**, `40`f dim hold, **`50 / 100 / 300` HP**, **`3000`f**, plays `anim 1` while healing summoner `+1` HP every **`4 / 8 / 12` frames**), `Anubis` (`149`, `"10-41"`, `(x+dir, y)`, `20`f drop from `z = 160`, **`50` HP**, `6000`f, drains `1` Direct HP/`6`f) & `PoisPhar` (`297`, `"08-11"` `anim 3`, **`300` HP**, `6000`f, drains **`1` Direct HP/`1`f** = `60` HP/s), `TimeBom1..3` (`88..90`, `"10-05"`, **`40 / 60 / 80` HP**) & `TimeBom+` (`295`, `"0c-29"`, **`300` HP**, dimming, placed on frontmost enemy column, `210`f = `3×60`f `0x8A` + `30`f `0x8B` `anim 1..4`, explodes for `Null` across entire territory it sits on with SFX `0xED`), `FireRat` (`60`), `Aqua/Elec/HeatBall` (`100..102`), `FrntSnsr`/`DblSnsr` (`95..96`), `Satelit1..3` (`71..73`), and `Remobit1..3` (`97..99`).
- **`Prism` (`Chip 145`, `Atk 0x87` `0x080B7870` → `Atk 0x86` `0x080B75EC`) & `TreeBom` / `Gater` Interactions**:
  - Thrown `"0c-38"` (`30`f arc + `6`f settle, SFX `0x7E`) → landed `"10-34"` (`600`f = `10.0`s, blinks last `180`f, `HP = 0xFFFF` reset every tick; destroyed only by Break `0x40`, actor overlap, broken panel, Class-1 eviction, or `600`f timeout with SFX `0x76`).
  - Accepts hits from both sides (`0`f cooldown, runs during screen dim & real-time); whenever `damage > 0` is taken, relays **`element = 0` (`Null`)**, **`damage = total_damage_taken_this_tick`**, **`hit_mod = 0` (no Mercy iframes)**, `alliance = prism.alliance`, `"0c-3d"` spark (`Effect00[0x43]`) **only onto surrounding 8-ring panels occupied by an enemy actor**.
  - **`TreeBom1..3` (`Chips 20..22`, `Atk27` `0x080AA138` → `Atk25` `0x080A9DF0`)**: `"10-27"` seed (`43`f flight `0x02E666`/`vz0=0x023E3C`, `90`f planted with no planted panel-solid check; erupts into horizontal `Atk25_ElemTower` WoodTower `"0c-0d"` with `hit_mod=1`, `SFX 0x9C`, `16`f/panel on fuse expiry or `2×` dmg at `4`f/panel on Aqua hit). In `AE2E`, landing on `Prism` (`0x3E000040`) deals 1 tick of hit damage to `Prism` and vanishes immediately (fixing `AE2J`'s 90-tick multi-relay bug).
  - **`Gater` (`Chip 298`, `Dim 0x35` `0x080C7240` + `Atk 0x88` `0x080B7A8C`)**: Screen-dimming PA (`family = 24, sub = 57` via `ChipAct24`, despite `flags = 0x01` omitting the remote overhead label bit `0x40`); spawns PA MegaMan + GateMan at `(mm.x + facing, mm.y)` and fires `3 × 3 = 9` 2D aimed cyber-creatures (`4`f apart, SFX `0x113`, `100`+plus Null, `hit_mod = 3`) that detonate on `Prism` for `9 × 100 = 900` relayed Null damage.
- **`AntiRecv` (`Chip 187`, `0x080837CA..0x08083844` US)**:
  - Checked **only** by `ChipAct10_Recov` (`Recov10..300`, `0x08086D6C`); **never** triggered by `Roll` (`194..196`), `BigHeart` (`300`, which heals `100%` `max_hp` at `0x080BCA68`), or `Candle1..3`.
  - Triggers in **real-time without screen dimming**, dealing **`2 × attempted_heal`** (`lsl r0, r0, #1` → `SubActorHP`), spawning `"14-02"` `anim 7` (`Effect00[0x41]`) + SFX `0x127` + 2 puffs at `x ± 16` px.

### Body-State Chips (`Invis`, `DropDown`, `PopUp`, `Shadow`, `StoneBod`)
- `Invis1` / `Invis2` / `Invis3` (`Chips 153..155`, `0x08087652` US): `col+0x05 |= 0x02` for **`180` / `300` / `420` frames** (`3` / `5` / `7` s).
- `DropDown` (`Chip 156`, `0x080C5EE8` US): `col+0x05 |= 0x02` for **`1200` frames (`20.0` s)**; canceled permanently on the first non-buster chip used (`0x08089340` US).
- `PopUp` (`Chip 157`, `0x080C5EE8` US): `col+0x05 |= 0x02` (hidden) for **`1200` frames (`20.0` s)**; surfaces (`col+0x05 &= ~0x02`) only while executing a chip (`obj+0x06 > 4`, `0x080851C0` US) and submerges again afterward.
- `Shadow1` / `Shadow2` / `Shadow3` (`Chips 159..161`, `0x080C50EC` US): `col+0x05 |= 0x80` (immune to all non-Sword attacks) for **`360` / `540` / `720` frames** (`6` / `9` / `12` s); replaces MegaMan's Charged Buster with **`StepSwrd` (`Chip 32`) overridden to `80` Null damage** (`0x08089270` US).
- `StoneBod` (`Chip 158`, `0x080C51FC` US): `obj+0x2E |= 0x4000` for **`1200` frames (`20.0` s)**; clamps all non-Break hit totals to `1` HP; shattered immediately by Break (`0x40`).

## 3. Panel Interactions (`0x0200EC20`, `0x030073AC`, `0x08084250` US)

- **Grass (`panel.flags & 0x0400`)**:
  - **Heat (`elem == 2`) hitbox** (`0x030073B8` + `0x08084334`): consumes Grass back to Normal (`type 2`) and **doubles (`2×`)** the Heat damage bucket (`+0x18 <<= 1`). Stacks multiplicatively with Wood body weakness (`2× * 2× = 4×`).
  - **Wood body (`obj+0x17 == 4`)**: heals `1` HP every `11` frames (`BattleState[+0x19]` cycles `10..0` at `0x08005AA6` US → **`~5.45` HP/s**).
- **Ice (`panel.flags & 0x0800`)**:
  - **Elec (`elem == 1`) hitbox** (`0x030073EE` + `0x08084342`): **doubles (`2×`)** the Elec damage bucket (`+0x16 <<= 1`) and **does NOT consume** the Ice panel.
  - Grounded non-floating actors arriving on `0x0800` slide along `slide_dir` (`0x08083156` US / `0x08082F8E` JP) — **including Aqua Style (`element == 3`)**, as EXE2 has no Aqua Ice-slide immunity.
- **Lava (`panel.flags & 0x1000`)**:
  - **Aqua (`elem == 3`) hitbox** (`0x03007410`): resets Lava to Normal with no damage multiplier.
  - **Step Hazard (`0x08084272`)**: grounded (`!(obj+0x2E & 0x0080)`), non-Invis/Mercy (`!(col+0x05 & 0x03)`), non-Heat (`obj+0x17 != 2`) actor takes **`50` Heat damage** (`+0x18 += 50`), `recv_hit_mod = max(recv_hit_mod, 3)`, and the Lava panel resets to Normal (`FloatShoes` does *not* prevent Lava damage).
- **Holy (`panel.flags & 0x2000`, `0x080842F0`)**: Halves every received bucket (`+0x14..+0x1C` and `+0x12`) **rounded UP**: `dmg = (dmg + 1) >> 1`.
- **Poison / Swamp (`panel.flags & 0x0100`, `Geddon3` `Chip 135` @ `0x08008664` US) & `Anubis`/`PoisPhar` (`0x08084F68` US)**:
  - `DimChip18_Geddon` (`0x080C4EC8` US) spawns Pool 4 `Eff27_GeddonQuake` (`0x080BD2E4` US, table `gEff27GeddonTable` at `0x080BD29C`, `3 × 24B`), which collects all solid panels (`flags & 0x10`), shuffles them (`0x08000C44`), mutates **1 panel every `8` ticks** (`Geddon1` `0x0800854C` cracks/breaks with `Eff00[0x02]` puff + SFX `0x7B`, `Geddon2` `0x08008618` breaks unoccupied and cracks occupied panels with `Eff00[0x02]` + SFX `0x7B`, `Geddon3` `0x08008664` converts to Poison with `SpawnEff15_RisingPuff` `0x080BBEFE` purple palette `1` + SFX `0xB6`), then holds `30` frames (`0x1E`, `0x080C4F5E`) before undimming.
  - Every **`6` frames** (`10.0` HP/s), `BattlePoisonOverlayUpdate` (`0x08084F68` US) writes `0x80` to `0x02005E90[(y << 3) + x]` for all Poison panels (and `Anubis`/`PoisMask`/`PoisFace`/`PoisPhar` write `0x80` on their target panels).
  - Grounded actors on `0x80` receive **`+1` damage in `col[+0x1E]` (Direct bucket)** every 6 frames — **bypassing Invis, Mercy invincibility, Guard, StoneBody, Holy panels, Barriers, and Auras**, without causing flinch.
  - **NetBattle Damage Judge accounting (`0x08085BA4..0x08085BBC` US)**: `mm_runtime[+0x74]` (`total_damage_taken`, clamped at `99999`) accumulates **both** `col[+0x12]` (`final_damage`) **and** `col[+0x1E]` (poison gas & poison panel drain). (EXE3 `A6BE 0x080B4CD4` matches this behavior; EXE4–EXE6 count only `final_damage`.)
- **Catcher UFO (`Atk67`, `0x080B33A0` US / `0x080B309C` JP) & Mine (`Atk78`, `0x080B58C4` US)**:
  - `Atk67` leaves `[obj+0x24]` HP at `0` (`self_idx = 0x37` US / `0x36` JP, `vuln_idx = 0x38` US / `0x37` JP, Elec element) and calls `Atk67_CatcherHitAndContactCheck` (`0x080B3606` US): contact flags `0x3E000000` (chip steal) take priority over same-tick damage; otherwise any damaging hit (including MegaBuster) triggers `SpriteForceWhitePalette`, plays SFX `0x6F`, spawns `Eff00[0]` explosion (`0x080B345E`), and destroys the UFO in 1 hit.
  - `Dim29` (`0x080C6318`) + `Atk78` (`0x080B58C4`): Mine hops `60` times × `2` ticks (`120`f) across shuffled enemy panels filtered by `gAtk78MinePanelFilters` (`0x080B5AC0`: forbid `0x3F100080` / `0x3F1000A0`, excluding occupied panels and existing armed Mines), clears `run_while_dimmed` when armed, and holds `60`f (`0x080C63EA`) before undimming. Its collision row `0x26 = 0xC1020000` has Invis-piercing (`0x00020000`) and **no** Break bit (`0x40`).
- **Cracked / Broken (`type 3` / `type 1`) & `AirShoes` (`mm_runtime[+0x17]`)**: Stepping off a Cracked panel breaks it (`type 1`), starting a **`1800`-frame (`30.0` s)** regeneration timer (`0x080086D8` US / `0x08008598` JP). `AirShoes` (`Dim 0x2F`, `MegaManArmAirShoesOneUse` `0x080862D0`) uses `mm_runtime[+0x17]` as a **one-time hole-walking state machine** (`1` armed -> `2` over hole -> `0` consumed upon returning to a solid panel).

## 4. Status Ailments, Movement, Buster & Charge Timing

### Status Ailments (`0x08083060..0x08083110` & `0x08085CB4` US)
Priority hierarchy in `0x0808306C..0x08083110`: **Ice Freeze (`0x10`) > Paralyze (`0x01`) > Step-Shock (`0x20`) > Magnet Bind / Movement Lock (`0x08`)** (lower-priority statuses cannot overwrite an active higher-priority one; applying Paralyze/Step-Shock/Magnet Bind clears lower status bits). All status timers on MegaMan pause while `BattleIsScreenDimmed` (`0x08010F84`, `BattleState[+0x16] != 0`) is non-zero (`0x080851AC`, `0x0808521C` US).
1. **Ice Freeze** (`col+0x24 & 0x10` → `obj+0x2E |= 0x0800`): **`240` frames (`4.0` s)** in `obj+0x32` (`"10-0e"` Ice Cube visual via `ActorSpawnStatusVisual(0)` + SFX `0x124` at `0x0808560A` US). Zeroes `recv_hit_mod` (`col[+0x0B] = 0` at `0x08083088`) and suppresses Mercy Invincibility; Break (`0x40`) deals **`+200` bonus Null damage**; any D-pad/button press subtracts **`11` frames** instead of `1` (`0x0808565C` US).
2. **Paralyze** (`col+0x24 & 0x01` → `obj+0x2E |= 0x0400`): **`90` frames (`1.5` s)** in `obj+0x32` (`0x5A` at `0x0808309C` US, including Elec `ZapRing` Charge Shot via `Atk16_ZapRing` `self_idx=0x0F`; note `0x08085C16`'s `0x3C` = `60`f is the Mercy white-flash timer `[r5, #0x1B]`, not Paralyze). Flashes yellow, zeroes `recv_hit_mod` (`col[+0x0B] = 0` at `0x080830BA`), and subtracts **`3` frames** per button press instead of `1` (`0x08085360` US).
3. **Step-Shock** (`col+0x24 & 0x20` → `obj+0x2E |= 0x1000`, EXE2 has **no** Bubble encasement): **`180` frames (`3.0` s)** in `obj+0x30` (`0x080830C8..0x080830E2` US; does not spawn `ActorSpawnStatusVisual`, does not immobilize, and does not clear `recv_hit_mod`). Outside dimming (`0x08010F84`), `ActorStepShockAndParalyzeFlashUpdate` (`0x080832E8..0x08083322` US) decrements `obj+0x30`, forces a yellow palette via `SpriteForceYellowPalette` (`0x080022F8`) when `(timer & 2) == 0`, and clears `obj+0x2E &= ~0x1008` at `0` (not mashable: `0x08085146` only mashes Magnet Bind `0x0008`). Stepping onto a panel (`obj+0x2E & 0x0040`) deals `+10` Null damage and sets `recv_hit_mod >= 1` (`0x08083420..0x08083454` US, running after Guard/Invis/Mercy/Barrier/Holy and before StoneBody clamp `0x0808347A` and UnderShirt `0x08085C90`); the `+300` Null bonus at `0x080833A4..0x080833D6` tests `col+0x24 & [0, 0x100, 0x200, 0x400, 0x800][obj.elem]`, not `0x1000`.
4. **Magnet Bind / Movement Lock** (`col+0x24 & 0x08` → `obj+0x2E |= 0x0008`): **`300` frames (`5.0` s)** in `obj+0x30` (`"14-0b"` visual; locks panel movement while permitting attacks); any button press subtracts **`11` frames** (`0x08085164` US).
5. **Confuse** (`col+0x24 & 0x8000` → `obj+0x2E |= 0x8000`, MegaMan only at `0x08085CB4` US): **`180` frames (`3.0` s)** in `mm_runtime+0x3E`. Randomly rotates D-pad direction by `+2`, `+4`, or `+6` (`90°`/`180°`/`270°`) via `GetPositiveSignedRNG() % 3` on each move attempt (`0x08085932` US).

### MegaMan Movement, Buster & Charge Frame Counts
- **D-Pad Panel Warp (`0x08085832..0x080858D6` US, Sprite `0x081E7840` Anims `4` & `5`)**:
  - **Warp-Out (`Anim 5`)**: **`4` frames** (`4 × 1`f) on origin panel → teleports `(panel_x, panel_y)` and `(x, y)` on frame 4.
  - **Warp-In (`Anim 4`)**: **`4` frames** (`4 × 1`f) on destination panel → immediately restores `action_gate |= 0x03` (`0`f post-move recovery; **`8` animation frames**, `9` total update ticks per move).
- **Forced Slide (`Ice` / `Wind` / `Conveyor`, `0x08085394` US)**: **`4` frames** out + **`4` frames** in (`8` frames/panel at `10` px/f X or `6` px/f Y).
- **MegaBuster (`ChipAct01_MegaBuster`, `0x080864CE` US / `0x08086242` JP, Anim `6`)**:
  - **Startup**: **`2` frames** (bullet spawns on frame `3` on keyframe `[2]` trigger flag `0x01`; `action_gate |= 0x01` immediately unlocks **movement** on frame `3`).
  - **Shot Recovery (`gBusterRapidRecoveryTable` at `0x080893D4` US / `0x08089148` JP)**: indexed by `rapid_idx * 8 + travel_panels` (`travel_panels = 0..5` panels until first obstacle/enemy or grid edge):
    - `Rapid 0` (`1` star; forced on **Guts** & **HubStyle**): `[4, 8, 12, 16, 20, 24, 24, 24]`f
    - `Rapid 1` (`2` stars): `[3, 7, 10, 14, 17, 20, 20, 20]`f
    - `Rapid 2` (`3` stars): `[3, 6, 9, 12, 15, 17, 17, 17]`f
    - `Rapid 3` (`4` stars): `[2, 5, 7, 10, 13, 15, 15, 15]`f
    - `Rapid 4` (`5` stars): `[2, 4, 6, 8, 10, 12, 12, 12]`f
  - When shot recovery expires, `MegaManSetMinChipLockout(10)` (`0x080865B4` US) enforces a **`10`-frame A-button chip lockout** (`mm[+0x60] = max(mm[+0x60], 10)`) while `action_gate |= 0x02` immediately unlocks Buster/Shield and holds the buster pose for **`10` frames** (`0x080865B0` US). Both uncharged and charged `MegaBstr` play SFX `0x6E` (`0x0808651C` US).
- **Charge Frame Counts (`10`f initial `B`-hold delay + `ceil(65535 / speed)` accumulator frames)**:
  - Detailed per-element charge speed & damage tables (`5×` Normal/HubStyle Charge Shot, `V1/V2/V3` Elemental Style Charge Shots, and Shield/HubStyle `26`f `B + Back` Guard) are documented in [style-change-and-custom.md](style-change-and-custom.md).
