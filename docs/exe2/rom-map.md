# Mega Man Battle Network 2 / Rockman EXE 2 — Verified ROM & RAM Map

Every address, table layout, struct offset, and formula below has been verified directly from the GBA ROM binaries across both regional releases (`AE2E` US and `AE2J` JP) and Legacy Collection Vol. 1 (`exe2j.dat`).

## ROM Identification

| Region | Title Header | Game Code | Maker | Rev | Size | SHA-1 | Vol. 1 `exe2j.dat` Entry |
| :--- | :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| US | `MEGAMAN_EXE2` | `AE2E` | `08` | `0` | `8,388,608` B (`0x800000`) | `601b5012f77001d2c5c11b31304afafc45a70d0b` | `exe2j/rom_e.srl` |
| JP | `ROCKMAN_EXE2` | `AE2J` | `08` | `0` | `8,388,608` B (`0x800000`) | `7f6e770282718813f1115b29ec502f77422ac300` | `exe2j/rom.srl` |

The JP addresses here refer to the packaged AE2J image. Its revision byte is 0, but its SHA-1 differs from both retail revisions. See the [Rev 1 comparison of BattleModeMain](../research/lc-diff.md#exe2-japanese-battle-dispatcher).

## Boot IWRAM Overlay & Global Manager Table (`r10`)

At boot (`0x0800018E..0x08000210`, identical in `AE2E` and `AE2J`), the engine copies `0x15B8` bytes from ROM `0x081E5800` into IWRAM `0x03006300..0x030078B8`. All hot-path collision grid insertion/removal, panel flag lookups, and hit registration execute from this IWRAM block.

Register `r10` permanently holds `0x0800049C` (`ALL`), a table of EWRAM subsystem base pointers (identical EWRAM layout across US and JP):

| `[r10 + off]` | EWRAM Address | Subsystem |
| :--- | :--- | :--- |
| `+0x00` | `0x02006340` / `0x02009078` | Top-level game mode state manager |
| `+0x04` | `0x020089E0` | `gInputState` (`+0x00` held, `+0x02` pressed, `+0x04` auto-repeat) |
| `+0x08` | `0x02000DC0` | `gPlayerState` (inside Save Buffer; `+0x01` active Style byte, `+0x02` active Folder, `+0x0B` battle BG ID, `+0x0F` battle mode, `+0x17` RegMB, `+0x1C` Regular slot, `+0x22` cur HP, `+0x24` effective MaxHP, `+0x28..+0x2A` effective Buster stats, `+0x2C` encounter ptr) |
| `+0x0C` | `0x02004EE0` | `gBattleState` (`+0x0B` turn counter, `+0x0C` gauge full flag, `+0x0D` BG ID, `+0x0E` Custom hand size, `+0x0F` gauge speed, `+0x15` local side, `+0x16` dim active, `+0x1B` battle mode, `+0x1C` has Regular chip, `+0x2C` Custom gauge accum, `+0x40`/`+0x44` player actor ptrs, `+0x68` encounter ptr) |
| `+0x10` | `0x02008810` | Display / BG / fade control (`+0x70` = `0x02008880` global frame counter) |
| `+0x14` | `0x02006370` / `0x020097F0` | Battle camera & screen shake state |
| `+0x18` | `0x02009070` | Custom Screen bridge flags |
| `+0x1C` | `0x020067D0` | Panel claim / reservation bitmap |
| `+0x20` | `0x02009BF0` | `gBattleNaviStats` (`2 × 0x80` B: Side 0 `0x02009BF0`, Side 1 `0x02009C70`) |
| `+0x44` | `0x02007EA0` | Battle background manager |
| `+0x4C` | `0x02007F20` | `gCollisionPool` (`32 × 0x40` B = `0x800` B; active slot bitmask at `0x02006258`) |
| `+0x50` | `0x02008880` | Global frame counter (`u16` at `+0x00`) |
| `+0x54` | `0x0200A180` | Time-freeze / screen-dimming chip sequencer |
| `+0x78` | `0x02001120` | `gSaveHeader` (inside Save Buffer; `+0x07` title badge, `+0x08..+0x0A` raw Buster upgrades, `+0x10` cur HP, `+0x12` raw MaxHP, `+0x2C` checksum, `+0x78` ASCII signature) |

## Audio & Single Global Random Number Generator

- `SoundInit`: `0x08000578` (`ALL`)
- `PlaySFX`: `0x08000598` (`ALL`, `r0 = sfx_id`)
- `PlayMusic`: `0x080005A8` (`ALL`, `r0 = bgm_id`; unconditional restart variant at `0x080005B8`)

EXE2 uses **one single global 32-bit RNG state** at EWRAM `0x02009080` (`ALL`; there is no `RNG1`/`RNG2` split):
- `SeedRNG` (`0x08001478`, `ALL`): writes initial seed `0xA338244F` to `0x02009080`.
- `GetRNG` (`0x08001480`, `ALL`):
  ```c
  u32 s = *(u32 *)0x02009080;
  s = (((s << 1) | (s >> 31)) + 1) ^ 0x873CA9E5u;
  *(u32 *)0x02009080 = s;
  return s;
  ```
- `GetPositiveSignedRNG` (`0x08001494`, `ALL`): advances `0x02009080` with the same formula and returns `s >> 1` (`lsr r0, r0, #1`, clearing bit 31 by logical right-shift).

## Object Pools & Kind Dispatch Tables

EXE2 has **5 object pools** configured via `0x08002824..0x08002888` (`ALL`):

| Pool | Tag (`+0x02`) | EWRAM Base | Slots × Stride | Total Bytes | Active Mask | Kind Jump Table (`AE2E` / `AE2J`) | Entries | Spawn / Free / Update (`ALL` unless noted) |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :---: | :--- |
| `0` (Player) | `0x80` | `0x020087D0` | `1 × 0xB0` | `0x00B0` | `0x020087C0` | `0x08002B30` | `1` | `0x08002B34` / `0x08002B6C` / `0x08002B88` |
| `1` (Actors) | `0x91` | `0x02008A70` | `8 × 0xC0` | `0x0600` | `0x02004C54` | `0x08002CBC` | `92` (`0..91`) | `0x08002E2C` / `0x08002E70` / `0x08002E8A` |
| `2` (Map NPCs) | `0x92` | `0x02002D80` | `16 × 0xC0` | `0x0C00` | `0x02000C18` | `0x08003754` | `1` | `0x08003758` / `0x080037A0` / `0x080037BC` (`AE2E`) |
| `3` (Attacks) | `0x93` | `0x0200A9B0` | `32 × 0xC0` | `0x1800` | `0x02006110` | `0x08002FEC` / `0x08002FE8` | `158` (`0..157`) | `0x08003264` / `0x080032A8` / `0x080032C2` |
| `4` (Effects) | `0x84` | `0x020068A0` | `32 × 0xB0` | `0x1600` | `0x02006268` | `0x08003424` | `92` (`0..91`) | `0x08003594` / `0x080035D8` / `0x080035F2` |

- **Battle MegaMan (`em00`)** is Pool 1 Kind `0`: `gActorJumpTable[0]` = `0x08084FE1` (`AE2E`) / `0x08084D89` (`AE2J`).
- **MegaMan Chip Action Family (`em00atk`)**:
  - Dispatcher: `0x080863DC` (`AE2E`) / `0x08086150` (`AE2J`)
  - Jump Table: `0x080863F0` (`AE2E`) / `0x08086164` (`AE2J`), **55 entries** (`0..54`, byte offsets `0x00..0xD8`). `ChipDataTable[+0x07]` stores `family * 4` **pre-multiplied** (`0x00` Idle, `0x04` MegaBuster, `0x34` Screen-Dimming Chips → `gDimmingChipJumpTable` at `0x08006A80` US / `0x08006940` JP, `0x54` `Invis1..3`, `0x60` Navi Summons, `0x8C` Barriers & Auras).

## Object Struct Layout (`0xC0` B Pool 1/3, `0xB0` B Pool 4)

The upper nibble of `obj[+0x02]` (`(tag >> 4) << 4`) gives the byte offset of the embedded `0x30`-byte sprite/OAM block (`+0x90` for Pool 1/2/3 `0x9x`, `+0x80` for Pool 0/4 `0x8x`).

| Offset | Type | Field | Notes |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u8` | `flags` | `0x01` allocated, `0x02` visible, `0x04` update while paused, `0x08` needs sprite init, `0x10` update during screen dim |
| `+0x01` | `u8` | `kind` | 0-based index into pool jump table (`0` = MegaMan in Pool 1) |
| `+0x02` | `u8` | `pool_tag` | `0x91` Actor, `0x93` Attack, `0x84` Effect |
| `+0x03` | `u8` | `slot_index` | Pool slot index (`0..31`) |
| `+0x04` | `u8` | `subkind_or_move` | Sub-variant; on MegaMan: warp sub-state (`0x00` idle, `0x04` start, `0x08` warp-out, `0x0C` warp-in) |
| `+0x05` | `u8` | `action_gate` | MegaMan control enable mask (`0x01` can move, `0x02` can fire/chip, `0x04` can charge) |
| `+0x06` | `u8` | `chip_family_x4` | MegaMan active `em00atk` byte offset (`0x00` idle, `0x04` buster, `0x08..0xD8` chips) |
| `+0x07` | `u8` | `chip_step` | Sub-step within active `em00atk` handler |
| `+0x08` | `u8` | `lifecycle` | `0x00` Init, `0x04` Active, `0x08` Destroy |
| `+0x09` | `u8` | `state` | Actor state (`0x00` intro, `0x04` idle/move, `0x08` forced slide, `0x10` knockback, `0x18` deleted, `0x20` hit-flinch, `0x24` normal active) |
| `+0x0A..+0x0B` | `u8[2]` | `step`, `substep` | State-machine step bytes (`0, 4, 8, ...`) |
| `+0x10..+0x11` | `u8[2]` | `anim_id`, `palette` | Active sprite animation index & palette override |
| `+0x12..+0x13` | `u8[2]` | `panel_x`, `panel_y` | Current grid coordinates (`x = 1..6`, `y = 1..3`) |
| `+0x14..+0x15` | `u8[2]` | `target_x`, `target_y` | Reserved/destination grid coordinates |
| `+0x16` | `u8` | `alliance` | `0` = left side (player / host), `1` = right side (enemy / client) |
| `+0x17` | `u8` | `element` | `0` Null, `1` Elec, `2` Heat, `3` Aqua, `4` Wood |
| `+0x18..+0x19` | `u8[2]` | `shake_step`, `shake_timer` | Hit-shake state (`30` frames) |
| `+0x1A` | `u8` | `hand_chips_left` | Remaining queued battle chips in hand (`Jealosy` zeroes this) |
| `+0x1B` | `u8` | `mercy_flash_timer` | `60`-frame white-flash countdown on mercy hit |
| `+0x1C` | `u8` | `slide_dir` | Forced slide / push direction (`1` Left, `2` Down, `3` Right, `4` Up) |
| `+0x1D` | `u8` | `conveyor_cooldown` | `20`-frame re-trigger cooldown on Arrow/Conveyor panels |
| `+0x1E` | `u8` | `status_substep` | Sub-step for flinch / paralyze |
| `+0x1F` | `u8` | `slide_step` | Forced slide step (`0x00` none, `0x04` start, `0x08` sliding) |
| `+0x20`, `+0x22` | `u16[2]` | `timer0`, `timer1` | General frame timers (`+0x22` = buster recovery timer) |
| `+0x24`, `+0x26` | `u16[2]` | `hp`, `max_hp` | Current HP & Max HP |
| `+0x2A` | `u16` | `invis_mercy_timer` | `120`f mercy invincibility; `180`/`300`/`420`f `Invis1..3`; `1200`f `DropDown`/`PopUp` |
| `+0x2C` | `u16` | `damage` | Outgoing raw attack damage (`u16` copied straight to `col[+0x10]`) |
| `+0x2E` | `u16` | `status_flags` | `0x0002` dead, `0x0004` dim-frozen, `0x0008` Blind, `0x0020` moving, `0x0040` arrived_panel, `0x0080` airborne, `0x0100` UnderShirt, `0x0200` knockback/sliding, `0x0400` freeze-flinch, `0x0800` Paralyze, `0x1000` Step-Shock, `0x4000` StoneBody, `0x8000` Confuse |
| `+0x30` | `u16` | `status_timer_a` | Shared countdown for Step-Shock (`180`f) and Blind (`300`f) |
| `+0x32` | `u16` | `status_timer_b` | Shared countdown for Freeze/Hit-Stop (`90`f) and Paralyze (`240`f) |
| `+0x34, +0x38, +0x3C` | `i32[3]` | `x`, `y`, `z` | `16.16` fixed-point world coordinates (`+0x58`, `+0x5C` save `x`, `z` during shake) |
| `+0x40, +0x44, +0x48` | `i32[3]` | `vx`, `vy`, `vz` | `16.16` velocity / projectile step |
| `+0x4C` | `void*` | `child_or_parent` | Attached weapon/effect or parent actor pointer |
| `+0x50` | `void*` | `collision_ptr` | Pointer to `0x40`-byte record in `0x02007F20` |
| `+0x60` | `u8` | `rapid_cooldown` | MegaMan rapid-fire cooldown; on other actors: config table ptr (`u32`) |
| `+0x61` | `u8` | `chip_subfamily` | Active chip `subfamily` |
| `+0x62` | `u8` | `input_triggers` | Remapped action triggers (`0x01` buster, `0x02` chip, `0x04` charged, `0x08` Shield guard) |
| `+0x64` | `u16` | `input_held` | Remapped MegaMan input (`0x01..0x04` D-pad, `0x10` A-press, `0x20` B-hold, `0x40` B-tap, `0x80` B-release) |
| `+0x68` | `void*` | `mm_runtime_ptr` | Pointer to `BattleNaviStats` (`0x02009BF0 + 0x80 * side`) |
| `+0x70` | `void*` | `charge_fx_ptr` | Attached buster charge ring Effect pointer |
| `+0x80` | `u32` | `panel_flags` | Cached current panel flags (`GetPanelFlags(panel_x, panel_y)`) |
| `+0x84` | `void*` | `status_fx_ptr` | Attached Blind / Paralyze / Ice Freeze visual Effect pointer (Step-Shock spawns no visual actor) |
| `+0x88` | `u32` | `slide_frames` | Per-half-panel frame counter (`4`f leave + `4`f arrive) for forced slides |

## `BattleNaviStats` Layout (`0x80` B @ `0x02009BF0` / `0x02009C70`)

Initialized by `NaviStatsInit` (`0x0801114C` US / `0x08010FF0` JP):

| Offset | Type | Field | Notes |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u8` | `attack_idx` | `0`-based effective Buster Attack (`0..4` = `1..5`, or `1,3,5,7,9` = `2,4,6,8,10` in Guts/HubStyle) |
| `+0x01` | `u8` | `rapid_idx` | `0`-based effective Buster Rapid (`0..4`, forced to `0` in Guts/HubStyle) |
| `+0x02` | `u8` | `charge_idx` | `0`-based Buster Charge (`0..4`; `0` disables charging on Null-element Normal/HubStyle) |
| `+0x03` | `u8` | `style_level` | `0..2` (`Lv.1..Lv.3`) |
| `+0x04` | `u8` | `style_type` | `0` Normal, `1` Guts, `2` Custom, `3` Team, `4` Shield, `5` HubStyle |
| `+0x05` | `u8` | `style_elem` | `0` Null, `1` Elec, `2` Heat, `3` Aqua, `4` Wood |
| `+0x08` | `u8` | `chip_cursor` | Byte offset (`0, 2, 4, ...`) into queued turn chips (`+0x40..+0x49`) |
| `+0x0C` | `u8` | `active_atk_elem` | Element of currently executing chip / Charge Shot |
| `+0x0D` | `u8` | `invis_kind` | `0` none, `1` `Invis1..3`, `2` `DropDown`, `3` `PopUp` |
| `+0x10..+0x11` | `u8[2]` | `back_held`, `b_press_window` | Input buffers (`8`f on `B`) for Shield/HubStyle `B + Back` Guard |
| `+0x13` | `u8` | `buster_cooldown` | Frames until next uncharged Buster shot |
| `+0x14` | `u8` | `bblwrap_regen` | `180`-frame regeneration timer for `BblWrap` (`0x08`) |
| `+0x16` | `u8` | `anti_trap_id` | Active `Anti*` trap (`0x04..0x18`, dispatched via `0x08085CFA` US) |
| `+0x17` | `u8` | `float_shoes` | `1` when `FloatShoes` active (`2` while standing on cracked panel) |
| `+0x1D` | `u8` | `title_badge` | Link Battle star/title badge byte |
| `+0x28`, `+0x2A` | `u16[2]` | `charge_acc`, `charge_latched` | Charge progress (`0..=0xFFFF`) & value latched on `B` release |
| `+0x2C` | `u16` | `charge_delay` | `10`-frame initial `B`-hold delay before charge ring spawns |
| `+0x32` | `u16` | `active_atk_dmg` | Resolved damage for currently executing chip / Charge Shot |
| `+0x38`, `+0x3A` | `u16[2]` | `init_hp`, `init_max_hp` | Battle entry HP & MaxHP (HubStyle halves `MaxHP` at `0x0802490E` US; Link Battle always enters at full `effective_max_hp`) |
| `+0x3C` | `u16` | `body_timer` | Shared timer for `Shadow1..3` (`360`/`540`/`720`f) and `StoneBod` (`1200`f) |
| `+0x3E` | `u16` | `confuse_timer` | `180`-frame Confuse countdown |
| `+0x40..+0x63` | `u16[18]` | `turn_chips` | `+0x40` `chip_id[6]`, `+0x4C` `base_atk[6]`, `+0x58` `bonus_atk[6]` |
| `+0x64` | `void*` | `barrier_fx_ptr` | Active Barrier / Aura Effect (`Kind 0x2A`) pointer |
| `+0x68` | `void*` | `confuse_fx_ptr` | Active Confuse stars Effect pointer |
| `+0x74` | `u32` | `total_dmg_taken` | Cumulative damage received in battle (capped at `99,999` = `0x1869F`; compared by NetBattle Judge) |

## Battle Flow, Custom Gauge & NetBattle Rules

- **Battle Mode State Machine (`BattleModeMain`: `0x08005820` US / `0x0800581C` JP)**:
  - Dispatches `BattleState[+0x00]` (`0x02004EE0`) via `gBattleModeJumpTable` (`0x08005864` US / `0x08005860` JP):
    - `0x00`: `BattleInit` (`0x080058B0` US / `0x080058A4` JP) — initializes panels (`0x0200EC20`), spawns objects (`0x08004E58` US), exchanges Link handshake (`255`-frame sync timeout at `0x08005964` US), and synchronizes stage/RNG seed.
    - `0x04`: `BattleActive` (`0x08005A78` US / `0x08005A68` JP) — dispatches `gBattleActivePhaseJumpTable` (`0x08005AF4` US / `0x08005AE4` JP): `[0]` Active Combat (`0x08006C94` US / `0x08006B54` JP), `[1]` Custom Screen (`0x08006F68` US / `0x08006E28` JP).
    - `0x08`: `BattleRoundEnd` (`0x08005B28` US / `0x08005B18` JP) — dispatches `BattleState[+0x01]` via `gBattleRoundEndJumpTable` (`0x08005B74` US / `0x08005B64` JP): `0x00` Player Win, `0x04` Player Loss, `0x08` Escape, `0x0C` NetBattle Draw / Turn-Limit Judge (`0x08005ED4` US / `0x08005EC4` JP).
    - `0x0C`: Link Cable Communication Error (`0x08006362` US / `0x08006352` JP).
    - `0x10`: Exit Battle (`0x080060A8` US / `0x08006098` JP).
- **Custom Screen Hand Size (`0x08004D9E` US / `0x08004D9A` JP)**:
  - Normal / Guts / Team / Shield Styles: **`5` chips** (`BattleState[+0x0E] = 5`)
  - Custom Style (`style_type == 2`): **`7` chips** (`BattleState[+0x0E] = 7`)
  - HubStyle (`style_type == 5`): **`10` chips** (`BattleState[+0x0E] = 10`)
- **Custom Gauge (`CustomGaugeUpdate`: `0x0800CEA4` US / `0x0800CD5C` JP)**:
  - Accumulator `BattleState[+0x2C]` (`u16`) adds `BattleState[+0x0F]` (`u8`) every unpaused, non-dimmed active frame until reaching **`0x4000` (`16,384`)**, then sets `BattleState[+0x0C] = 1` and plays SFX `0xC8`:
    - **Normal**: `0x20` (`32`/frame) → **`512` frames (`8.53` s)**
    - **`FstGauge`** (`Chip 151`, `0x080C610C` US): `0x40` (`64`/frame) → **`256` frames (`4.27` s)**
    - **`SloGauge`** (`Chip 150`, `0x080C610C` US): `0x10` (`16`/frame) → **`1024` frames (`17.07` s)**
- **NetBattle / Link Battle Rules (`BattleState[+0x1B] >= 10`: `10` = Single Battle, `11` = Triple Battle)**:
  - **Full HP Entry**: `SioBuildInitPkt` (`0x08006732` US) always loads `PlayerState[+0x22]` (`effective_max_hp`) rather than overworld `cur_hp`.
  - **No Custom Screen Selection Timer**: Custom Screen waits indefinitely for both players to confirm `OK` (`180`-frame packet timeout once transfer starts).
  - **10-Turn Match Limit + Damage Judge (`IsFinalNetBattleTurn`: `0x0801122C` US / `0x080110D0` JP)**:
    - `BattleState[+0x0B]` starts at `1` on Turn 1 and increments each time L/R re-opens the Custom Screen (`0x080062F0` US).
    - When `BattleState[+0x0B] == 10`, Turn 10 displays `<FINAL TURN>` (`banner 5` at `0x08006224` US). As soon as Turn 10's Custom Gauge fills (`BattleState[+0x0C] != 0` at `0x080062CA` US), battle ends immediately and enters `NetBattleJudgeCompareDamage` (`0x08005F9C` US / `0x08005F8C` JP), awarding victory to whichever side has **strictly lower** cumulative damage taken (`mm_runtime[+0x74]`), or **Draw** on a tie.
  - **Simultaneous Double-Delete (`0x08006290` US / `0x08006280` JP)**: Each console checks its own local alive counter `BattleState[+0x04] == 0` before checking the opponent's `BattleState[+0x05] == 0`, so a same-frame double KO records a local **Loss** on both consoles.

## NetBattle Stage & 64-Entry Arena Layout Selection

NetBattle selects visuals and battlefield layout independently:
1. **Background (`0x0802BA1E` US / `0x0802B89A` JP)**: Host picks 1 of **8** Area `0xF0` background IDs `[0, 1, 2, 3, 5, 8, 21, 24]` (`0x0802B78C` US / `0x0802B608` JP) with uniform weights `[32 × 8]` (`1/8` each).
2. **Arena Panel Pattern & Obstacles (`SioBuildInitPkt` `0x08006750` US / `0x08006740` JP)**:
   - Host rolls `idx = GetPositiveSignedRNG() % 64` into **`NetBattleEncounterTable`** (`0x08009C44` US / `0x08009B04` JP, `64 × u32` pointers = `32` symmetric arena pairs).
   - **US ↔ JP Link Cable Compatibility (`0x08006784` & `0x08006A58` in `AE2E`)**: Because `AE2J` originally transmitted the raw `0x08009B04[idx]` ROM pointer in `pkt[+0x0C]`, `AE2E` stores the 64 `AE2J` pointers in `0x08006784` for wire transmission and translates received `AE2J` pointers to `0x08009C44[idx]` via `0x08006A58`, allowing US and JP cartridges to Link Battle seamlessly.
   - Each 8-byte encounter header `{u8 unk0, u8 unk1, u8 panel_pattern_idx, u8 mode=0x1B, u32 spawn_list_ptr}` selects:
     - **`PanelPatternTable`** (`0x08008DEC` US / `0x08008CAC` JP, stride **`24` bytes** = `3` rows × `8` columns written to `0x0200ECA0`, with columns `1..=6` forming the `6×3` grid; NetBattle uses patterns `0` Normal, `6` Grass, `7` Ice, `8..10` Grass+Poison, `11..13` Normal+Lava, `14..17` Normal+Magnet, `18` All-Cracked, `19..21` Missing-panel arenas).
     - **`spawn_list`** (`4` B/entry `{u8 param, u8 x, u8 y, u8 spawn_type}` terminated by `0xFF`, dispatched via `0x08004EEC` US):
       - `type 0`: Player MegaMan (`param` = side `0`/`1`, starting at `(2,2)`/`(5,2)`, `(1,2)`/`(6,2)`, `(3,1)`/`(4,3)`, or `(1,1)`/`(6,1)`)
       - `type 2`: stationary boulder (`0x080A6CD8`, Attack `0x0B`, `500` HP, `100` damage parameter, element 0)
       - `type 3`: `RockCube` (`0x080A7880`, Attack `0x12` `sub=1`, `200` HP, `200` push dmg)
       - `type 4`: Heavy Cube (`0x080A7880`, Attack `0x12` `sub=2`, `500` HP, `200` push dmg)
       - `type 5`: `IceCube` (`0x080A7880`, Attack `0x12` `sub=3`, `200` HP, `200` push dmg)
       - `type 6`: `Guardian` (`0x080AC906`, Attack `0x37`, `200` Elec punish dmg)
       - `type 7`: `BombCube` (`0x080AB288`, Attack `0x2F`, `150` dmg)

### Distinct NetBattle layouts

Verified 2026-12-27 on AE2E and AE2J revision 0. All 64 entries agree across regions after resolving pointers. They reference 17 panel patterns. Counting the panel grid and ordered spawn list gives 58 distinct records. Ignoring spawn order while preserving every actor's type, side or parameter and position gives **29 arenas**.

- Indices 0–55 form 28 pairs. Each pair shares one layout and actor set. Thirty of these 56 entries include obstacles. Spawn types 2, 3, 4, 5 and 6 occur in 6, 8, 4, 8 and 4 entries respectively. No link entry uses type 7.
- Indices 56–63 all use normal panels with just the two Navis at (2,2) and (5,2). Even indices spawn side 0 first and odd indices spawn side 1 first. This arena therefore has probability 8/64, compared with 2/64 for each other arena.

### NetBattle obstacle variants

Verified on AE2E revision 0, 2026-12-27. For each of the 32 pairs, the second entry reverses the two player spawns and keeps the subsequent obstacles in their original order. Obstacle ownership follows panel flag `0x20` at the spawn coordinates.

- The type 2 handler at `0x08004FBC` passes element 0 and damage 100 to `0x080A6CD8`. Attack `0x0B` at `0x080A6B98` loads sprite `10-15` animation 0, sets 500 HP and a 6000-frame lifetime, and uses `ObstacleHitIntakeNoCrushCheck` and `ObstacleDispatchWithPoltrgst`. Its idle action at `0x080A6C60` returns immediately. Destruction at zero HP spawns debris and plays sound `0x95`. The BlkBomb chip uses a separate attack (`0x8B`).
- Types 3, 4 and 5 call `0x080A7880` with cube variants 1, 2 and 3. The initialization at `0x080A7698` loads sprite `10-0E` animation 0 and clears the element byte even for the ice cube. It reads the eight-byte row at `0x080A7650 + variant * 8`. Byte 0 gives the idle animation, halfwords at +4 and +6 give HP and slide damage. The break sound is a separate halfword at `0x080A7864 + variant * 2`.

| Spawn type | Cube | Idle animation | HP | Slide damage | Break sound |
| --- | --- | ---: | ---: | ---: | --- |
| 3 | Rock | 2 | 200 | 200 | `0x95` |
| 4 | Heavy | 3 | 500 | 200 | `0x95` |
| 5 | Ice | 4 | 200 | 200 | `0x125` |

## Save File (`0x3A78` Bytes) & Link (`SIO`) Packet Formats

### Save Buffer (`0x02000000..0x02003A77`, `14,968` Bytes)
Validated and mirrored to dual-slot SRAM (`0x0E000000` and `0x0E004000`) by `SaveWrite` (`0x08030C18` US / `0x08030A64` JP) and `SaveComputeChecksum` (`0x08030CBC` US / `0x08030B08` JP):
- **Signature (`+0x1198`, `20` B)**: Exact ASCII `"ROCKMANEXE2 20011016"` in both `AE2E` (`0x08030D40`) and `AE2J` (`0x08030B8C`).
- **Checksum (`+0x114C`, `u32`)**: Zero `+0x114C..+0x114F`, sum all `0x3A78` unsigned bytes `save[0x0000..=0x3A77]`, and add **`0x16` (`22`)** (identical in `AE2E` and `AE2J`).

| Save Offset | EWRAM Addr | Type | Field |
| :--- | :--- | :--- | :--- |
| `+0x0AB0` | `0x02000AB0` | `ChipSlot[3][30]` | 3 Folders (`3 × 0x78` = `0x168` B); each slot = `{u16 chip_id, u16 code}` (`4` B) |
| `+0x0DC1` | `0x02000DC1` | `u8` | `active_style` byte: `(style_level << 6) \| (style_type << 3) \| element` |
| `+0x0DC2` | `0x02000DC2` | `u8` | `equipped_folder_idx` (`0..=2`) |
| `+0x0DD4..+0x0DD6` | `0x02000DD4` | `u8[3]` | Effective Buster stats (`0..4`; `attack = 1,3,5,7,9` and `rapid = 0` in Guts/HubStyle; verified `AE2E` `0x080248FC..0x08024904`) |
| `+0x0DD7` | `0x02000DD7` | `u8` | `reg_mb` (`4..=50` MB; `4 + 1*RegUP1 + 2*RegUP2 + 3*RegUP3`) |
| `+0x0DDC` | `0x02000DDC` | `u8` | Active folder's `regular_slot` (`0..=29`, or `0xFF` = none) |
| `+0x0DDD..+0x0DDF` | `0x02000DDD` | `u8[3]` | Per-folder Regular Chip slot indices (`0..=29` or `0xFF`) for Folders 1–3 (verified `AE2E` `0x080270F0..0x080270F4`) |
| `+0x0DE0` | `0x02000DE0` | `u16` | `cur_hp` (clamped to `effective_max_hp`; verified `AE2E` `0x08024916`) |
| `+0x0DE2` | `0x02000DE2` | `u16` | `effective_max_hp` (`raw_max_hp`, or `raw_max_hp >> 1` when `HubStyle` is active; verified `AE2E` `0x08024918` / `0x08006732`) |
| `+0x0E34` | `0x02000E34` | `u32` | Zenny (`0..=999,999`) |
| `+0x0EE0..+0x0EE5` | `0x02000EE0` | `u8[6]` | `KeyItem[0x60..0x65]`: `HPMemory` (`0..45`), bag `PowerUP`, `RegUP1..3`, base `4` MB |
| `+0x0F00..+0x0F19` | `0x02000F00` | `u8[26]` | `KeyItem[0x80..0x99]`: Owned Styles (`0x80 + 5*style_type + element`; `0` unowned or `1..3` Lv.1..3; `0x80` = Normal `1`, `0x99` = HubStyle `1`) |
| `+0x1128..+0x112A` | `0x02001128` | `u8[3]` | Raw Buster upgrade levels: `[0]` Attack (`0..4`), `[1]` Rapid (`0..4`), `[2]` Charge (`0..4`) |
| `+0x1130` | `0x02001130` | `u16` | `raw_cur_hp` (`1..=1000`) |
| `+0x1132` | `0x02001132` | `u16` | `raw_max_hp` (`100 + 20 * HPMemory`, `100..=1000`) |
| `+0x114C` | `0x0200114C` | `u32` | Checksum (`sum_bytes + 0x16`) |
| `+0x1198` | `0x02001198` | `char[20]` | `"ROCKMANEXE2 20011016"` |

### Link Battle (`SIO`) `0x10`-Byte Packets (`0x0200EAF0`)
Built by `SioBuildInitPkt` (`0x08006724` US / `0x08006714` JP) and `SioBuildTurnChipsPkt` (`0x08006884` US / `0x0800676C` JP):

| Packet Type (`+0x00`) | Payload Layout (`+0x01..+0x0F`) |
| :--- | :--- |
| `0x01` (Pre-Battle Init) | `+0x01`: `u8` star/title badge; `+0x02..+0x07`: `u8[6]` `NaviStats[0..5]` (`attack`, `rapid`, `charge`, `style_level`, `style_type`, `element`); `+0x08`: `u16` `effective_max_hp`; `+0x0C`: `u32` host `NetBattleEncounter` key (or client `0x02009080` RNG seed) |
| `0x02` (Turn Chip IDs) | `+0x01`: `u8` `chip_cursor`; `+0x02..+0x0B`: `u16[5]` `turn_chip_ids[0..4]`; `+0x0C`: `u8` remaining chip count (`[Actor + 0x1A]`) |
| `0x03` (Turn Base Atk) | `+0x02..+0x0B`: `u16[5]` `turn_base_atk[0..4]` |
| `0x04` (Turn Bonus Atk) | `+0x02..+0x0B`: `u16[5]` `turn_bonus_atk[0..4]` |
