# EXE1 Collision, Damage Intake, Armors, Panels, Barriers/Auras, Statuses, Dimming & Buster

Verified against `AREE` (US) with `AREJ` (JP) parity shifts checked across shared routines and data tables. All frame counts assume `60` fps.

---

## Disproven EXE1 vs EXE2 Myths

Direct ROM inspection of `AREE` and `AREJ` disproves several assumptions carried over from EXE2 and later games.

1. **Only Normal, Cracked, and Broken panels exist in EXE1.** `PanelBlockOffsets` (`0x08006624` US / `0x08006614` JP), `PanelBlocks` (`0x0800666C` US / `0x0800665C` JP), and every call to panel ownership and grid helpers expose no Ice, Grass, Lava, Poison, Holy, or Metal panels.
2. **`Steal` is permanent in EXE1.** `Dim02_Steal` (`0x0809857C` US) updates `0x020037A0` ownership permanently with no `900`-frame reversion timer (`AreaGrab` does not exist in EXE1).
3. **`ElecArmr` does not exist.** `EquipArmorKeyItem` (`0x0801BB22` US / `0x0801BA3E` JP) sets `gPlayerState[+0x17] = key_item - 0x42` using the `0..4` element enum (`0 = Normal [0x42]`, `2 = HeatArmr [0x44]`, `3 = AquaArmr [0x45]`, `4 = WoodArmr [0x46]`; `KeyItems` slot `0x43` / `1 = Elec` is blank).
4. **No `UnderShirt` exists.** `Act00_DamageIntake` (`0x08056E90` US / `0x08056C38` JP) calls `SubActorHP` (`0x08002F64` US) directly with no fatal-hit clamp to `1` HP.
5. **Armor damage halving rounds UP (`(bucket + 1) >> 1`), not down.** `CalcMegaManArmorDamage` (`0x08002EEC` US / `0x08002EDC` JP) halves all incoming buckets except the equipped armor's weakness, whereas enemy weakness lookups in `CalcEnemyElementDamage` (`0x08002E9C` US / `0x08002E8C` JP) use `0x10` (`1x`) and `0x20` (`2x`) over `Elec > Aqua > Fire > Wood > Elec`.
6. **Mercy invincibility lasts `78` frames (`0x4E` = `1.3` s), not `120` frames.** `Act00_MegaMan` sets `navi[+0x00] = 0x4E` on flinch/damage and toggles visibility every `4` frames.
7. **Three `BblWrap` tiers exist (`BblWrap1..3`) with `240 / 180 / 120` frame regeneration, and `LeafShld` lets `Fire` pierce.** `BblWrap1..3` use `BblWrapRegenFrames` (`0x08058BEA` US / `0x08058992` JP = `[1, 240, 180, 120]`) and let `Elec` pierce. `LeafShld` heals all non-`Fire` damage buckets via `HealActorHP` (`0x08002F50` US) and breaks while letting `Fire` (`r4`) pierce straight through to HP. Only a single `LifeAura` (`>= 100`) exists (`LifeAur1..3` do not exist).
8. **Wind does NOT strip Barriers or Auras in EXE1.** Exhaustive inspection of every reference to the wind hitbox bit `0x02000000` (`Typhoon`/`Huricane`/`Cyclone` `Atk 0x43` and push shots) plus `Storm` (`Dim 33`) and `Act00_BarrierAuraIntake` (`0x08056F22` US) confirms Barriers and Auras break solely on damage thresholds or elemental weaknesses.
9. **EXE1 has no screen-dimming counter or `Geddon3` / `NorthWind`.** `gDimController` (`0x02007DE0`) sequences dimming chips without damage scaling or a dimming-counter stack.
10. **Stun mash-out subtracts `10 * popcount(buttons & 0xF3) + 1` frames per frame**, and **Charged MegaBuster deals `8x` (half-charge) or `16x` (full-charge) damage** (`Act00_ChargeMultiplier`, `0x08056D1C` US / `0x08056ADC` JP).

---

## 1. Collision Pool, `CheckCollision` & `ColAttr`

- **Collision Pool**: `gCollisionPool` at `0x0200A9E0` holds `32` records of `0x18` bytes (`0x300` bytes total), tracked by a `u32` allocation bitmask `gCollisionActiveMask` at `0x0200C114` (`0x80000000 >> slot`).
- **Lifecycle Functions**:
  - `CollisionClearAll` (`0x08002C60` US / `0x08002C50` JP) zeroes `0x0200A9E0` and `0x0200C114`.
  - `CollisionAlloc` (`0x08002C80` US / `0x08002C70` JP) claims the first free `0x18`-byte slot and clears the newly allocated slot bit out of all existing records' `+0x14` (`hit_dedup_mask`).
  - `CollisionFree` (`0x08002CD0` US / `0x08002CC0` JP) clears the slot bit in `0x0200C114`.
  - `CollisionInitWrapper` (`0x08001068` US / `0x08001058` JP) takes `(attr, out_ptr)`, allocates a slot, copies `obj[+0x18, +0x19]` into current and previous coordinates, copies `obj[+0x1A]` to `+0x06`, copies `obj[+0x24]` to `+0x08`, and writes `ColAttr[attr * 2 + obj[+0x16]]` to `+0x0C`.
  - `CheckCollisionWrapper` (`0x080010A4` US / `0x08001094` JP) takes `(attr, body_col)`, calls `CheckCollision` (`0x08002CEC` US / `0x08002CDC` JP) with `r0 = x | (y << 8)`, `r1 = ColAttr[attr * 2 + side]`, `r2 = obj[+0x1A]`, `r3 = body_col[+0x14]`, `r4 = body_col[+0x10]`, `r6 = body_col`, and writes the updated deduplication bitmask `r1` back to `body_col[+0x14]`.
  - Flag helpers mutate active hitboxes (`0x08003000` clears `+0x00` flag `0x02`; `0x08003008` sets `+0x0C |= 0x200`; `0x08003014` clears `0x200`; `0x08003020` clears both `0x200` and `+0x00` flag `0x02` if `0x200` is set; `0x0800305E` clears `+0x00` flag `0x04`).

### `0x18`-Byte Collision Record (`0x0200A9E0 + 0x18 * slot`)

| Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u8` | `flags` | `0x01` active, `0x02` hittable, `0x04` unmoved/no prev pos, `0x08` 3x3 area |
| `+0x01` | `u8` | `slot` | Pool index (`0..31`) |
| `+0x02..+0x03` | `u8[2]` | `cur_x`, `cur_y` | Current panel coordinates |
| `+0x04..+0x05` | `u8[2]` | `prev_x`, `prev_y` | Previous panel coordinates |
| `+0x06` | `u8` | `element` | `0` Null, `1` Elec, `2` Fire, `3` Aqua, `4` Wood |
| `+0x07` | `u8` | `actor_kind` | Owning actor/attack kind byte |
| `+0x08` | `u16` | `damage` | Raw hit damage |
| `+0x0C` | `u32` | `col_flags` | Attribute and targeting bitmask from `ColAttr` |
| `+0x10` | `u32` | `self_bit` | `0x80000000 >> slot` |
| `+0x14` | `u32` | `hit_dedup_mask` | Bitmask of already-struck slots |

### `CheckCollision` Accumulation & Deduplication (`0x08002CEC` US / `0x08002CDC` JP)

- If `(slot & prev_dedup_mask) != 0` and `(col[+0x0C] & 0x200) != 0`, `CheckCollision` skips the hitbox so single-hit attacks do not re-register across ticks.
- Matching entries accumulate `col[+0x08]` per element bucket `0..4` into registers `r2` (Null), `r3` (Elec), `r4` (Fire), `r6` (Aqua), and `r7` (Wood), OR hit property flags into `r0`, OR struck slot bits into `r1`, and call `0x0800305E` (`col[+0x00] &= ~4`).
- [Act00_RefreshActorMask](program-advances.md#actor-masks-and-bloodsuk) (`0x0805762E` US / `0x080573D6` JP) keeps the side bit set on the body collision `+0x0C`, even during Invis and mercy. The signed byte check cannot reach the clear path. `0x0805767C` US / `0x08057424` JP is the two-entry mask table.
- **Mercy Invincibility**: `Act00_MegaMan` sets `navi[+0x00] = 0x4E` (`78` frames = `1.3` s) at `0x080566E8` / `0x08057034` US, decrements it in `Act00_TickAndIntake`, and blinks the sprite every `4` frames via `lsr r0, #2`.

### `ColAttr` Attribute Pairs (`0x080010F4` US / `0x080010E4` JP)

Each entry stores two little-endian `u32` masks `[side_0_player, side_1_enemy]`:

| Index | Side `0` (Player) | Side `1` (Enemy) | Index | Side `0` (Player) | Side `1` (Enemy) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `0` | `0x00000000` | `0x00000000` | `16` | `0x00008800` | `0x00008800` |
| `1` | `0x00000040` | `0x00000080` | `17` | `0x0000C8F0` | `0x0000C8F0` |
| `2` | `0x00000820` | `0x00000810` | `18` | `0x00001040` | `0x00002080` |
| `3` | `0x00000048` | `0x00000088` | `19` | `0x00000820` | `0x00000810` |
| `4` | `0x00000040` | `0x00000088` | `20` | `0x00001048` | `0x00002088` |
| `5` | `0x00008820` | `0x00008910` | `21` | `0x00010040` | `0x00010080` |
| `6` | `0x00000100` | `0x00000100` | `22` | `0x00200040` | `0x00200080` |
| `7` | `0x00008880` | `0x00008840` | `23` | `0x00200048` | `0x00200088` |
| `8` | `0x00000108` | `0x00000108` | `24` | `0x00004040` | `0x00004080` |
| `9` | `0x00080010` | `0x00100020` | `25` | `0x00000050` | `0x000000A0` |
| `10` | `0x000288A0` | `0x00028850` | `26` | `0x00000058` | `0x000000A8` |
| `11` | `0x00080018` | `0x00100028` | `27` | `0x00000050` | `0x000000A8` |
| `12` | `0x000C0010` | `0x00140020` | `28` | `0x00000450` | `0x000004A0` |
| `13` | `0x00000010` | `0x00000020` | `29` | `0x00040050` | `0x000400A0` |
| `14` | `0x01080010` | `0x01100020` | `30` | `0x00008040` | `0x00008080` |
| `15` | `0x00000400` | `0x00000400` | `31` | `0x00008048` | `0x00008088` |

Observed hit-mask flags handled in `Act00_DamageIntake` (`0x08056E90` US / `0x08056C38` JP):
- `0x01000000`: sets `obj[+0x6C] |= 0x80`
- `0x00800000`: triggers Drain via `Act00_SetDrain` (`0x080574E0` US / `0x08057288` JP)
- `0x00200000`: sets `obj[+0x6C] |= 0x20` (mashable lock/stun)
- `0x00020000`: calls `HealActorHP(200)` (`0x08002F50` US)
- `0x00008000`: triggers knockback push `(0xFFF60000, 0x00014000)` at `0x0805703E` US

---

## 2. Damage Intake Pipeline (`Act00_MegaMan`)

`Act00_TickAndIntake` (`0x08056DBC` US / `0x08056B64` JP) skips processing while `IsBattleFrozen` (`0x08009CEE` US / `0x08009CBA` JP) returns nonzero. Otherwise it checks `hp <= 0` (triggering delete at `0x08056E4A`), ticks `Act00_BblWrapRegenTick` (`0x080570E4` US / `0x08056E8C` JP), decrements mercy invincibility `navi[+0x00]`, checks broken-panel standing via `0x080562D6` -> `PanelStandingCheck` (`0x0800167C` US / `0x0800166C` JP), and enters `Act00_DamageIntake` (`0x08056E90` US / `0x08056C38` JP) in this exact order:

1. **Collision Query**: Calls `CheckCollisionWrapper(0x0A, body_col)` (`0x080010A4` US) and stores the hit mask in `navi[+0x5C]`.
2. **Active Guard (`obj[+0x68] != 0`: `MetGuard` / `IronShld`)**: Sets `navi[+0x54][+0x05] = 1` and zeroes pending damage buckets.
3. **Barriers & Auras (`Act00_BarrierAuraIntake`, `0x08056F22` US / `0x08056CCA` JP)**:
   - If `obj[+0x63] >= 0` (`0x00..0x03`, Auras): runs `CheckAuraBreak` (`0x08066E3C` US / `0x08066BD0` JP) and destroys the Aura via `ClearSelfBarrierAura` (`0x08057262` US) if broken.
   - If `obj[+0x63] < 0` (`0x80..0x82`, Barriers):
     - `0x82` (`LeafShld`): calls `HealActorHP` (`0x08002F50` US) for `r2 + r3 + r6 + r7` (Null, Elec, Aqua, Wood), zeroes those four buckets, destroys `LeafShld` (`0x08057262`, spawning Effect `0x27` = `39`), and leaves `r4` (`Fire`) intact.
     - `0x81` (`BblWrap1..3`): zeroes `r2, r4, r6, r7` (Null, Fire, Aqua, Wood), destroys `BblWrap` (`0x08057262`), and leaves `r3` (`Elec`) intact.
     - `0x80` (`Barrier`): zeroes all five buckets and destroys `Barrier` (`0x08057262`).
4. **Armor Multiplier (`CalcMegaManArmorDamage`, `0x08002EEC` US / `0x08002EDC` JP)**: Applies the `5 x 5` `MegaManArmorMatrix` (`0x08002F32` US / `0x08002F22` JP), rounding halved buckets UP (`(bucket + 1) >> 1`).
5. **`IronBody` Reduction (`obj[+0x6C] & 0x40`)**: Divides total damage by `8` rounded UP: `dmg = (dmg + 7) >> 3`.
6. **Immunity Gate**: Ignores HP subtraction and status infliction (clears `navi[+0x2A] = 0`) if ANY of the following hold:
   - `(obj[+0x6C] & 0x80) != 0`
   - `navi[+0x00] != 0` (active mercy invincibility)
   - `obj[+0x17] != 0`
   - `navi[+0x0D] == 3 && obj[+0x66] == 0` (`Popup` submerged)
   - `navi[+0x0D] != 0 && navi[+0x0D] != 3` (`Invis1..3` or `Dropdown`)
   - `(obj[+0x6C] & 1) != 0`
7. **Heal Flag, HP Subtraction & Hit Reaction (`0x08056DFA` US)**:
   - If `hit_mask & 0x00020000`, calls `HealActorHP(200)`.
   - Adds `navi[+0x0E]` to `navi[+0x2A]`, calls `SubActorHP` (`0x08002F64` US), increments `navi[+0x03]` (damage hit counter), and dispatches `obj[+0x62]` through `0x08056E7C` (`0x08056F7F, 0x08057001, 0x0805702D, 0x0805703B`) to apply flinch (including uncharged MegaBuster, which uses `ColAttr[1]` with no non-flinching bit), knockback, `78`-frame mercy invincibility (`0x4E`), and status flags (`0x01000000`, `0x00200000`, `0x00800000`, `0x00008000`).
   - **Flinch Animation & `MAX MODE` No-Flinch (`Act00` state `0x0C`, `0x080566E6..0x08056732` US / `0x080564A6..0x080564F2` JP)**:
     - Always grants `78` frames (`0x4E`) mercy invincibility (`navi[+0x00]`) and plays `SFX 0x71`.
     - If `navi[+0x0B] == 5` (only reached under `MAX MODE` flag `0x32` or story flag `0x26`, since normal PowerUP levels are `0..4`): skips flinch animation completely (`anim 1` idle, immediate return to state `4`), acting as SuperArmor while keeping `78`f mercy invincibility.
     - Otherwise, if knockback (`obj[+0x17] & 2`) or Normal Armor (`obj[+0x1A] == 0`): plays `Sprite[0]` **`anim 5`** (`9` frames, **`23`f** total).
     - Otherwise, if wearing Heat/Aqua/Wood Armor (`obj[+0x1A] != 0`) on a non-knockback hit: plays `Sprite[0]` **`anim 14` (`0x0E`)** (`7` frames, **`19`f** total, shorter armored flinch).
   - No `UnderShirt` check exists in EXE1.

**Enemy & Summon Damage Intake**: Enemy actors and destructible summons/obstacles use `CheckCollisionWrapper(0x0A, col)` (`0x080010A4`) followed by `CalcEnemyElementDamage` (`0x08002E9C` US / `0x08002E8C` JP) and `SubActorHP` (`0x08002F64` US).

---

## 3. Armors & Elemental Interactions

- **Armor Selection**: `EquipArmorKeyItem` (`0x0801BB22` US / `0x0801BA3E` JP) assigns `gPlayerState[+0x17] = key_item - 0x42` matching the `0..4` element enum: `0 = Normal` (`0x42`), `2 = HeatArmr` (`0x44`, weak to `Aqua` row `3`), `3 = AquaArmr` (`0x45`, weak to `Elec` row `1`), and `4 = WoodArmr` (`0x46`, weak to `Fire` row `2`). **`ElecArmr` does not exist** (`KeyItems` `0x43` / element `1` is blank).
- **MegaMan Armor Table**: `CalcMegaManArmorDamage` (`0x08002EEC` US / `0x08002EDC` JP) uses `MegaManArmorMatrix` (`0x08002F32` US / `0x08002F22` JP). Every armored damage bucket except the armor's elemental weakness is halved rounded UP (`(bucket + 1) >> 1`).
- **Enemy Element Weakness Table**: `CalcEnemyElementDamage` (`0x08002E9C` US / `0x08002E8C` JP) indexes `EnemyElementMatrix` (`0x08002ECC` US / `0x08002EBC` JP) with `0x10` (`1x`) and `0x20` (`2x`) along the cycle **`Elec > Aqua > Fire > Wood > Elec`**.

---

## 4. Panel System

- **Grid & Ownership Storage**:
  - `gPanelOwner` (`0x020037A0`): `40`-byte table (`4` rows including outer/margin indexing x `10` columns) initialized by `BuildPanels` (`0x08002F70` US / `0x08002F60` JP), flipped for the NetBattle client.
  - `gPanelGrid` (`0x02007B60`): `40 x 0x10` byte collision/state grid populated by `BuildCollisionPanelGrid` (`0x08002DC4` US / `0x08002DB4` JP).
- **Supported Panel States**:
  - Exhaustive inspection of `PanelBlockOffsets` (`0x08006624` US / `0x08006614` JP), `PanelBlocks` (`0x0800666C` US / `0x0800665C` JP), and all ownership/crack/repair callers confirms EXE1 has **only Normal, Cracked, and Broken** panels (`owner & 0x01`, `0x02`, `0x04`, plus an unused render bit `0x08` in `PanelBlockOffsets`).
  - **No Ice, Grass, Lava, Poison, Holy, or Metal panels exist in EXE1.**
- **Cracked / Broken Regeneration (`BattlePanelUpdate`, `0x080064B0` US / `0x080064A0` JP)**:
  - `BattlePanelUpdate` skips panel regeneration and break checks (`0x080064B6` US) while dimming is active (`0x08006A04() != 0`).
  - `PanelFlags` (`0x08006B8C` US / `0x08006B7C` JP) enables the regeneration countdown **`0x0384` (`900` frames = `15.0` s)** in `grid[+0x08]`.
  - When remaining regeneration time drops below **`120` frames (`2.0` s)**, `grid[+0x0D]` is set to `1` to blink the panel before restoration.
  - Standing on a broken panel triggers `0x080562D6` -> `PanelStandingCheck` (`0x0800167C` US / `0x0800166C` JP) for instant deletion unless exempt.
- **Panel Chips**:
  - `Steal` (`Dim02_Steal`, `0x0809857C` US -> `0x0807179C`): flips panel ownership (`0x01` / `0x03`) **permanently** with no expiry timer (spawns `Atk 0x19` at `0x080719AC` for column occupation hits).
  - `X-Panel1` / `X-Panel3`: `Act 0x2C` (`0x08057EF9` US).
  - `Geddon1` / `Geddon2`: `em00atk[22]` (`0x08082838` US) -> `Dim12_Geddon` (`dim[0x12]`, `0x080994B8` US / `0x080991EC` JP; `Geddon3` does not exist).
  - `Repair`: `Dim 0x09` (`0x08098D58` US).

---

## 5. Status Effects, Body-States & Timers

- **Mash-Out Stun / Lock (`obj[+0x6C] & 0x20`, `0x080568C6` US)**:
  - Inflicted by `hit_mask & 0x00200000`. [Ten transition frames precede the 600-frame timer](field-summons.md#snakegg2-and-iceman).
  - Each frame subtracts **`10 * popcount(navi[+0x20] & 0xF3) + 1`** from `obj[+0x1C]`.
- **Drain (`obj[+0x6C] & 2`, `Act00_SetDrain`, `0x080574E0` US / `0x08057288` JP)**:
  - Inflicted by `hit_mask & 0x00800000`.
  - Sets `navi[+0x30] = 600` frames (`0x0258` = `10.0` s), deals **`10` damage** (`navi[+0x0E] = 10`) upon step completion (`0x08056B0C` US), and spawns `Atk 0x00` (`0x01070080`).
- **`IronBody` (`obj[+0x6C] & 0x40`, `Dim18_IronBody`, `0x08099BE0` US -> `Act00_SetIronBody`, `0x080574A4` US / `0x0805724C` JP)**:
  - Clears existing Barriers/Auras and Stealth via `0x080575FC` US before activating.
  - Duration **`1800` frames (`0x0708` = `30.0` s)**; blocks panel movement (`Act00` `0x08056B5C` US tests `obj[+0x6C] & 0x58`).
  - Reduces incoming damage to `(dmg + 7) >> 3` and suppresses flinch. On expiration (`0x08057120` US), sets `Invis` (`type = 1`) for **`60` frames (`1.0` s)**.
- **Stealth States (`navi[+0x0D]`, `Dim0F_Invis`, `0x08099114` US)**:
  - `type = 1` (`Invis1` / `Invis2` / `Invis3`): **`360` / `480` / `600` frames** (`6` / `8` / `10` s) stored in `navi[+0x1C]`.
  - `type = 2` (`Dropdown`): ended permanently when starting a chip action (`0x08058B0A` US).
  - `type = 3` (`Popup`): grants stealth immunity except while executing an action (`obj[+0x66] != 0`).
  - Turn reset checks both players at `0x080575DE` and `0x080575F0` (AREE), `0x08057386` and `0x08057398` (AREJ). Only type 1 bypasses the writes clearing `+0x0D` and `+0x1C`. Both Dropdown and Popup therefore end at Custom. Verified 2026-12-12.
- **`Shadow`**: Timer `0x0258` (`600` frames = `10.0` s) managed in `Act00_MegaMan`.

---

## 6. Barriers & Auras (`Dim17_BarrierAura`, `0x08099B08` US)

`Dim17_BarrierAura` invokes `Act00_SetBarrierOrAura` (`0x08057448` US), indexing `BarrierSubtypeTable` (`0x08057474` US = `[0, 1, 2, 3, 0, 0, 0, 0, 0]`) for `navi[+0x0C]` and `BarrierObj63Table` (`0x0805747D` US = `[0x80, 0x81, 0x81, 0x81, 0x00, 0x01, 0x02, 0x03, 0x82]`) for `obj[+0x63]`, then spawns Pool 2 `Atk08_BarrierAuraLoop` (`0x0807006E` US).

| `r4` (`sub`) | `obj[+0x63]` | Type | Threshold / Duration | Elemental Weakness & Exact Behavior |
| :---: | :---: | :--- | :--- | :--- |
| `0` | `0x80` (`-128`) | `Barrier` | Any `1` hit | Zeroes all `5` damage buckets (`r2, r3, r4, r6, r7`) and breaks (`0x08057262`). |
| `1..3` | `0x81` (`-127`) | `BblWrap1..3` | `1` hit; regens **`240 / 180 / 120`f** | Zeroes Null/Fire/Aqua/Wood and breaks (`0x08057262`); **`Elec` (`r3`) pierces through** while breaking it. `Act00_BblWrapRegenTick` (`0x080570E4` US / `0x08056E8C` JP) regenerates via `BblWrapRegenFrames` (`0x08058BEA` US / `0x08058992` JP). |
| `4` | `0x00` (`0`) | `LifeAura` | Threshold **`100`** | Checked in `CheckAuraBreak` (`0x08066E3C` US / `0x08066BD0` JP). Nullifies all hits with summed damage `< 100`; breaks on `sum >= 100`. Only one `LifeAura` exists in EXE1. |
| `5` | `0x01` (`1`) | `AquaAura` | Threshold **`10`** | Blocks `< 10`; breaks on `sum >= 10` or **`Elec` (`r3 != 0`)** (with `Elec` piercing). |
| `6` | `0x02` (`2`) | `FireAura` | Threshold **`40`** | Blocks `< 40`; breaks on `sum >= 40` or **`Aqua` (`r6 != 0`)** (with `Aqua` piercing). |
| `7` | `0x03` (`3`) | `WoodAura` | Threshold **`80`** | Blocks `< 80`; breaks on `sum >= 80` or **`Fire` (`r4 != 0`)** (with `Fire` piercing). |
| `8` | `0x82` (`-126`) | `LeafShld` | Any `1` non-Fire hit | Heals `Null + Elec + Aqua + Wood` (`r2 + r3 + r6 + r7`) via `HealActorHP` (`0x08002F50`), zeroes those four buckets, and breaks; **`Fire` (`r4`) pierces through**. |

**Wind Attacks vs Barriers/Auras (`0x02000000`)**:
- `Typhoon`, `Huricane`, and `Cyclone` (`fam 28` -> `Atk 0x43` at `0x08077838` US) set `col[+0x0C] = 0x02000000` (`0x08077A08` US).
- `Storm` (`fam 13 sub 32` -> `Dim21_Storm` at `0x0809A610` US) spawns Actor `0x36` (`0x08068D10` US).
- Scanning every reference to bit `0x02000000` across `0x08000000..0x080A0000` and inspecting `CheckCollision` (`0x08002CEC`), `Act00_DamageIntake` (`0x08056E90`), and `CheckAuraBreak` (`0x08066E3C`) confirms that **wind attacks do NOT strip `obj[+0x63]` Barriers/Auras in EXE1**; `ClearSelfBarrierAura` (`0x08057262`) is called solely on damage intake/reset/shield overwrite.

---

## 7. Screen Dimming (`gDimController` `0x02007DE0`)

- **Control & Dispatch**: `SetDimming` (`0x08006A24` US / `0x08006A14` JP) queues sequences in `gDimController` (`0x02007DE0`); `UpdateDimming` (`0x08006A52` US) dispatches active callbacks through `gDimmingChipJumpTable` (`0x080063E0` US / `0x080063D0` JP, `52` entries `0..51`).
- **No Dimming Counter**: EXE1 contains no dimming counter mechanic (`gDimController` tracks sequence/freeze state only).
- **Pause & Freeze Gating**:
  - `IsBattlePaused` (`0x080097B0` US / `0x0800977C` JP) reads `gBattleState[+0x08]`; `IsBattleFrozen` (`0x08009CEE` US / `0x08009CBA` JP) reads `gBattleState[+0x13]`.
  - When `IsBattleFrozen != 0`, `InputReadBattle` (`0x080062D4` US / `0x080062C4` JP) zeroes `navi[+0x1E..+0x24]` input buffers, `Act00_TickAndIntake` skips HP checks, mercy decrement, `BblWrap` regen, and collision damage intake, and `BattlePanelUpdate` (`0x080064B0`) skips panel break/regen updates when `0x08006A04() != 0`.
  - When `[gBattleState+9] != 0`, `0x08005F04` pauses the Custom Gauge.
  - `Act00_BusterHoldLatch` (`0x08058B30` US / `0x080588D8` JP) latches the `B` release edge (`obj[+0x70] & 0x0800`), copying `navi[+0x10]` to `navi[+0x12]` and setting `obj[+0x6C] |= 8` whenever active frames run.

---

## 8. Obstacles & Field Summons

EXE1 separates placeable objects into two independent capacity managers:

1. **4-Slot Obstacle Array (`gObstacleSlots` `0x02006ED0`)**:
   - Managed by `Act00_ObstacleSlots` (`0x08056234` init, `0x08056248` alloc, `0x08056294` free US / `0x08055FF4` init JP) via `[r10 + 0x7C]` (`0x28`-byte struct: `u8 age[4]` + `void* slot_ptr[4]`).
   - Used exclusively by `RockCube` / `IceCube` (`Atk 0x25` = `37`, `0x0807386C` / `0x080738A6` US) and `Mine1..3` (`Atk 0x35` = `53`, `0x08075A24` US). Spawning a `5`th obstacle evicts the oldest active slot (`age == 4` -> `obj[+0x05] = 1`, `obj[+0x00] |= 4`).
2. **1-Per-Side Field Summon Slot (`navi[+0x50]`)**:
   - [Eight chip families](field-summons.md) call `ClearSideFieldSummon` (`0x08057294` US / `0x0805703C` JP) before placement. TimeBom, Cloud, Anubis, Candle, Remobit, Snakegg, Dynamyt and Lockon all replace the side’s previous summon in `navi[+0x50]`.

| Object | Dispatch | HP | Duration / Cadence | Push / Shatter / Behavior |
| :--- | :--- | :---: | :--- | :--- |
| `RockCube` / `IceCube` | `Dim 10` (`0x08098E58`) -> `Atk 0x25` (`0x080735F4`) | `100` (`0x64`) | `900`f (`15` s) on `obs[0..3,6]`; `6000`f (`100` s) on `obs[4..5]` | `IceCube` (`dim_sub = 0`) spawns `1` cube ahead at `(x+dir, y)` (`element = 3`, slides continuously on Knockback); `RockCube` (`dim_sub = 1`) shuffles unoccupied panels for up to `3` cubes (`element = 0`, pushes `1` tile `4 px/f x 10f`). Collision deals `200` (`0xC8`) Null (`ColAttr 17`), `0x4830` shatters immediately (`0x080737CC`). |
| `Mine1..3` | `Dim 21` (`0x08099888`) -> `Atk 0x35` (`0x08075798`) | Immune (step trigger) | `4`f/panel scan across `<= 15` enemy panels | Allocates from `gObstacleSlots` (`0x08056248`); deals `160 / 180 / 200` damage when triggered (`ColAttr 43`), SFX `173`/`177`. |
| `TimeBom1..3` | `Dim 12` (`0x08098FF2`) -> `Atk 0x1E` (`0x080723DC`) | `10` (`0x0A`) | `190`f fuse (`60, 60, 60, 10` via `0x080723D0`) | Sprite `132`; slideable (`4 px/f x 10f`); early kill spawns single `Eff00(11)`; fuse `0` spawns `3` rows of `Eff 0x11` (`80 / 120 / 160` Null, `ColAttr 21`). |
| `Anubis` | `Dim 22` (`0x080999B0`) -> `Atk 0x3B` (`0x080768F4`) | `100` | `3000`f (`0xBB8` = `50` s) | Drops from `z = 160`, `element = 0`; breaks on `HP == 0` or `table[+0x68]` mask (`SFX 112`). |
| `Candle1..3` | `Dim 25` (`0x08099CA8`) -> `Atk 0x3C` (`0x08076B7A`) | `20 / 50 / 10` (`0x08076B74`) | `3000`f (`0xBB8` = `50` s); heals `+1` HP q`30 / 12 / 8`f | Sprite `173`, `element = 0`; heals caller via `HealActorHP` (`0x08002F50`) on interval while unpaused; despawns with `Eff00(0)`. |
| `Remobit1..3` | `Dim 27` (`0x08099E9C`) -> `Atk 0x3E` (`0x08076FAC`) | `10` | `3000`f (`0xBB8` = `50` s) | Drops relay tower (`Atk 0x3E`, `0x08077214` spawn) that deploys patrol drone `Atk 0x39` (`0x080760F0`) triggering `Eff 0x2A` Elec strikes + panel break. |

---

## 9. MegaMan Movement, Stats & MegaBuster Timings

- **`MAX MODE` / Story Stat Boost (`0x08057164` US)**: If story flag `0x26` or NetBattle Turn-16 `MAX MODE` flag `0x32` (set by `BattleTurn16MaxMode` `0x080061AC` US / `0x0800619C` JP, cleared by `BattleStateReset` `0x08005260` US) is active, `Act00_MegaMan` forces MegaBuster `Attack`, `Rapid`, and `Charge` stats (`navi[+0x09..+0x0B]`) to index **`5`** (`Atk = 6`, `Rapid = 2`f at all distances, `Charge = 655/f`, plus no-flinch at `0x080566EC` US / `0x080564AC` JP).
- **Panel Step Timing (`Act00_BattleTick` `0x08056A94..0x08056B26` US & `Sprite[0]`)**:
  - `Sprite[0]` (`0x081E0020` US) stores `39` animations (`20` bytes/frame).
  - Initiating a panel step enters `0x08056A94` using `anim 3` (`3` active frames `[(1, 0), (1, 0), (1, 0), (1, 0x80)]`) until completion flag `0x80`, commits `(panel_x, panel_y)` and pixel position in `0x08056AA4`, switches to `anim 2` (`3` active frames `[(1, 0), (1, 0), (1, 0), (1, 0x80)]`) for **`6` total active movement frames (`3` out + `3` in)**, runs `0x08056AFC` -> `0x08056B0C` (applying `10` Drain damage if `obj[+0x6C] & 2`), and returns to `anim 1` idle.
  - Chip/action lockout uses `anim 15` (`[(23, 0), (1, 2)]` = `24` frames) or attack-family completion flags before returning to `state = 4`.
- **MegaBuster Fire & Lockout**:
  - Startup is **`2` frames** before firing (`0x0807128E` US).
  - Shot cooldown indexes `BusterRapidTable` (`0x08058B96` US / `0x0805893E` JP, `6 x 8` bytes indexed by `rapid * 8 + dist`).
  - Post-shot chip lockout enforces `obj[+0x69] = max(obj[+0x69], 10)` frames (`10`-frame minimum chip lockout).
- **MegaBuster Charge (`Act00_ChargeTick`, `0x08056C84` US / `0x08056A44` JP)**:
  - Requires **`10` frames** of initial `B`-hold (`navi[+0x14]`), then spawns `Atk 0x0B` (`0x08070392` US) and adds `BusterChargeIncTable[charge_lv]` (`0x08058BDE` US / `0x08058986` JP) per frame into `navi[+0x10]`, clamped at `0xFFFF` (`65535`).
  - **`BusterChargeIncTable` (`[0..5]`)**: `[0, 262, 327, 436, 655, 655]`.
    - Lv `1` (`262`/f): `ceil(32768 / 262) = 126`f half, `ceil(65535 / 262) = 251`f full (`261`f total with `10`f hold delay).
    - Lv `2` (`327`/f): `201`f full (`211`f total).
    - Lv `3` (`436`/f): `151`f full (`161`f total).
    - Lv `4` & Lv `5` (`655`/f): `101`f full (`111`f total).
  - **Damage Multipliers (`Act00_ChargeMultiplier`, `0x08056D1C` US / `0x08056ADC` JP)**:
    - `navi[+0x12] < 0x8000`: **`1x`**
    - `0x8000 <= navi[+0x12] <= 0xFFFE`: **`8x`**
    - `navi[+0x12] == 0xFFFF`: **`16x`**

---

## 10. Deletion VFX, SFX & Spiraling Orbs (`Act00_Deletion`, `Eff00`, `Eff[0x0D]`)

- **Hit Reaction & Deletion SFX (`Act00_HitReactionDispatch`, `0x0805664E` US)**:
  - On fatal flag `0x04` (`0x080566A2`): plays **`SFX 0x73` (`115`)** and transitions to `Act00_Deletion` (`0x08056820`).
  - On non-fatal hit (`0x080566AA`): plays **`SFX 0x71` (`113`)** and enters flinch/lock.
  - Enemy / destructible obstacle deletion uses **`SFX 0x70` (`112`)** and **`Eff00[0x00]`** (`gEffect00SpriteTable` `0x0807B4E4` entry `0` = sprite **`0x00CE`**, `17`-frame explosion; also used by `Eff11` TimeBom waves and Ratton).
- **Player Deletion Sequence (`Act00_Deletion`, `0x08056820..0x080568C4` US)**:
  - Switches MegaMan to static **`anim 0`**, spawns **`Eff00[0x15]`** (`gEffect00SpriteTable[0x15]` = sprite **`0x00E2`**, passed `r4 = 0x000F_0015` so the effect is capped to **`15` frames** rather than its full `22`-frame animation), and flashes MegaMan white for **`22` frames**.
  - At frame `22`, hides MegaMan's sprite, spawns **`8` `Eff[0x0D]`** orbs (`0x0807CD42`) at initial 8-bit angles `0x00, 0x20, 0x40, ..., 0xE0`, and waits **`60` frames** before deleting the actor.
- **Spiraling Deletion Orbs (`Eff0D_DeletionOrb`, `0x0807CC8C..0x0807CD40` US)**:
  - Sprite **`0x00DB`** (32f looping orb). Each tick adds **`0x240`** (`2.25` px/f in `8.8` fixed-point) to radius and increments **`angle = (angle + 1) & 0xFF`** (`1` / `256` turn per tick), computing screen offset from the spawn origin via `PolarToXY` (`0x08000D44`: `dx = (sin[angle] * r) >> 8`, `dy = (-cos[angle] * r) >> 8` using tables `0x08004C34` / `0x08004CB4`).
  - Uses alternating checkerboard visibility between even and odd orb indices each tick, and frees itself when `IsSpriteInViewX(64)` fails (`-184 <= px <= 183`).
