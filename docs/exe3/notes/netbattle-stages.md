# EXE3 NetBattle Weight-Class Stage Pools & Gimmicks

Verified across all four GBA EXE3 ROM builds:
- `A6BE` (Mega Man Battle Network 3 White US)
- `A3XE` (Mega Man Battle Network 3 Blue US)
- `A6BJ` (Rockman EXE 3 White JP)
- `A3XJ` (Rockman EXE 3 Black JP)

All 3 terrain pool tables, panel layouts, entry weights, and stage actor lists are **byte-for-byte identical in content** across all four builds.

## Pool Selection (`SelectNetBattleStage`, A6BE `0x080078C8`)

Reads battle mode `[r5 + 0x19]` (`0x0B..=0x12`) and returns `(pool_idx << 6) | stage_idx`:

| Mode Byte | Mode | Pool Index |
| :--- | :--- | :--- |
| `0x0B` / `0x0C` | Single NetBattle — Lightweight (Real / Practice) | `0` (Lightweight) |
| `0x0D` / `0x0E` | Single NetBattle — Middleweight (Real / Practice) | `1` (Middleweight) |
| `0x0F` / `0x10` | Single NetBattle — Heavyweight (Real / Practice) | `2` (Heavyweight) |
| `0x11` / `0x12` | Tri-Battle (Real / Practice; also used by Legacy Collection) | `[r5 + 0x3C]` (Round index: R1=`0`, R2=`1`, R3=`2`) |

### Weighted Draw

Pointer table `NetBattleStagePools` (3 × `u32`):
- `A6BE`: `0x08021594` → `[0x080215A0, 0x080215E4, 0x080217E8]`
- `A3XE`: `0x0802157C` → `[0x08021588, ...]`
- `A6BJ`: `0x080214F8` → `[0x08021504, ...]`
- `A3XJ`: `0x080214E0` → `[0x080214EC, ...]`

Each pool entry is 8 bytes (`layout_id: u8`, `weight: u8`, `b2: u8 = 0x00`, `b3: u8 = 0x20`, `actor_list_ptr: u32`), terminated by `layout_id == 0xFF`. Every entry across all 3 pools has weight `4` or `8` (GCD = 4):
- **Pool 0 (Lightweight)**: 8 entries (4 pairs), total weight `48` (equivalent to 12 uniform slots)
- **Pool 1 (Middleweight)**: 64 entries (32 pairs), total weight `448` (equivalent to 112 uniform slots)
- **Pool 2 (Heavyweight)**: 34 entries (17 pairs), total weight `240` (equivalent to 60 uniform slots)

Draw sums `weight` over the pool, rolls `GetPositiveSignedRNG2() % total_weight`, and selects the first entry whose cumulative weight exceeds the roll.

Each arena appears in an even/odd pair reversing actor spawn order (`side 0` first vs `side 1` first) to balance tie-frame update priority. Note two Middleweight pairs (`12/13` and `20/21`) also differ in Navi starting columns (`(2,2)/(5,2)` vs `(1,2)/(6,2)`).

Background selection (`0x0803EA98`) is independent and uniformly picks among 8 NetBattle backgrounds `[0, 4, 5, 6, 23, 16, 2, 10]`.

## Panel Layout Table (`PanelLayoutTable`)

- `A6BE` / `A3XE`: `0x0800BFDC`
- `A6BJ` / `A3XJ`: `0x0800BF58`

Each layout is `0x18` bytes (3 rows × 8 columns; visible battle panels are columns `1..=6`):
`0=missing`, `1=broken`, `2=normal`, `3=cracked`, `4=poison`, `5=metal`, `6=grass`, `7=ice`, `8=lava`, `9=holy`, `10=sand`.

## Stage Actor List Spawner (`StageActorListSpawner`, A6BE `0x08005A32`, table `0x08005A58`)

Entries are 4 bytes `[b0, b1, b2, type]`, terminated by `b0 == 0xFF`:

| Type | Handler (A6BE) | Behavior |
| :--- | :--- | :--- |
| `0x00` | `0x08005A88` | Player Navi (`side = b0`, `x = b1`, `y = b2`) |
| `0x01` | `0x08005AB2` | Enemy virus (PvE only) |
| `0x02` | `0x08005B38` → `Atk 0x0B` (`0x080D6E40`) | **Boulder**: sprite `10-09` (`Shadow::WithSprite`), 500 HP, 100 dmg, 6000t life, immovable neutral obstacle, SFX `0x95` on break |
| `0x03` | `0x08005B58` → `Atk 0x12 var=1` (`0x080D7AA6`) | **RockCube**: sprite `10-08` anim 2 (`Shadow::Ground`), 200 HP, 200 push dmg, Null, SFX `0x95` |
| `0x04` | `0x08005B74` → `Atk 0x12 var=2` (`0x080D7AA6`) | **MetalCube**: sprite `10-08` anim 3 (`Shadow::Ground`), 500 HP, 200 push dmg, Null, SFX `0x95` |
| `0x05` | `0x08005B90` → `Atk 0x12 var=3` (`0x080D7AA6`) | **IceCube**: sprite `10-08` anim 4 (`Shadow::Ground`), 200 HP, 200 push dmg, Aqua (`elem=3`), ice debris (`fx=1`), SFX `0x125` |
| `0x06` | `0x08005BAC` → `Atk 0x32` (`0x080DBEFC`) | **Guardian**: sprite `10-1f`, 10 HP, 200 Elec counter-strike dmg, `flags |= 0x10` (`0x080DC1B2`, runs while dimmed); init (`0x080DBF66`) spawns `SimpleFx` row `5` (`14-09` anim 3, 4t) at `z+16px`; vanish/destroy (`0x080DC088`, `0x080DC118`, `0x080DC176`) spawns `SimpleFx` row `4` (`14-09` anim 2, 4t); retaliation dispatches `Dim 0x0C` (`0x080F94FC`), whose telop (`0x080F9534`) names chip `0x175` (`Punisher` / `バチアタリ`) |
| `0x07` | `0x08005BCC` → `Atk 0x42` (`0x080DDFCC`) | **BlkBomb**: sprite `0c-22`, 100 HP, 150 Fire area blast when struck by Fire |
| `0x08` | `0x08005BEA` → `Eff 0x0A` (`0x080EE8B0`) | **StageWind**: every 12t advances `row_cycle = (row_cycle + 1) % 4` (init 1), scans rows 1..3 from back column of `side = b1` inward, calls `0x080D926C` to spawn `Atk 0x1E` (`0x080D9078`, `10-0f` air gust, `alliance = side ^ 1`, `param = b0 ^ 1` = pull/blow forward when `b0 = 0`, 0 dmg + Barrier/Aura strip + 50 dmg Sandstorm on Sand panels) |
| `0x09` | `0x08005BF4` → `Atk 0x2B` (`0x080DB2F4`) | **Flag / Target**: sprite `10-33` (`Shadow::WithSprite`, flip `side^1`), `side = b0 >> 7`, `HP = (b0 & 0x7F) << 3` (1000 HP), HP displayed (`0x080103C4`), Holy halves dmg rounding up (`0x080ADC90`), SFX `0x6F` on hit; on 0 HP plays SFX `0x70` and calls `0x080148E2` (immediate round loss for owner) |
| `0x0A` | `0x08005C08` → `Eff 0x0F` (`0x080EEDE0`) | **TurnGuardian**: on turn count change (`[r7+0xB]`), for each side missing a Guardian, picks a random solid unoccupied panel on that side (`0x080EEEF0`) and triggers `Dim 0x10` (`0x080F981C`, telop `0x080F9890..0x080F9898` uses banner `0x0F` centered at `(120, 24)` — the sole centered chip/dimming telop in EXE3 — naming chip `0x176` `Restock` / `シカケホジュウ`, waits 30t `0x1E`) to spawn a 200-dmg Guardian |
| `0x0B` | `0x08005C10` → `Atk 0x38` (`0x080DCB88`) | **Rolling Gear**: sprite `10-26` (`Shadow::WithSprite`), `HP = b0 * 2` (80 HP), 20 contact dmg, `hit_mod = 3`, NetBattle `alliance = panel_side ^ 1` (`0x080DCBF4`, crushes own-side Navi and keeps rolling), sets `StatusFlag::Guard` (`0x04` at `0x080DCC4C`, blocks non-breaking attacks with clang spark + SFX `0x112` via `0x080ADC0C -> 0x080AF36C`), moves horizontally at `±0x8000` (0.5 px/t) across own side's solid panels without neutral obstacles (`0x0800_0000`), reverses at edge/hole/obstacle/enemy panel; on 0 HP plays SFX `0x70` (`deleted`) and removes itself (no explosion damage) |
