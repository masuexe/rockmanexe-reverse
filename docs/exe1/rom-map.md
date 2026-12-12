# Mega Man Battle Network / Rockman EXE 1 — Verified Core Engine & Memory Map

Every address, table layout, struct offset, formula, and jump table below has been verified directly from the GBA ROM binaries across both regional releases (`AREE` US and `AREJ` JP).

## ROM Identification & US/JP Address Shift Regions

| Region | Title Header | Game Code | Maker | Rev | Size | SHA-1 |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| US | `MEGAMAN_BN` | `AREE` | `08` | `0` | `8,388,608` B (`0x800000`) | `a4fbae389654a6611d0597b1e9109cbbd32a132f` |
| JP | `ROCKMAN_EXE` | `AREJ` | `08` | `0` | `8,388,608` B (`0x800000`) | `6e42dbd5cdee25851fb55dba060b28e28e4f4e5f` |

Major ROM shift bands (`AREJ - AREE`):

| US (`AREE`) Range | Shift (`AREJ - AREE`) | Contents / Reason for Shift |
| :--- | :---: | :--- |
| `0x08000000..0x080003A3` | `+0x000` | ROM header, ARM32 reset/boot routine, IRQ vector copy block (`0x08000228..0x08000263`) |
| `0x080003A4..0x080003E6` | — | US adds a `10`-frame soft-reset cooldown check on `[0x02006CB8 + 0x04]` |
| `0x080003F0..0x08006D10` | `-0x010` | `r10` table (`0x0800046C` US / `0x0800045C` JP), Audio wrappers, RNG, Collision & Panels, Object Pools `0..4`, Battle state machine, `gDimmingChipJumpTable`, NetBattle spawn/obstacle tables |
| `0x08007828..0x08007B50` | `-0x014` → `-0x030` | `SIOSyncStep` (`0x08007828` US / `0x08007814` JP; US adds `0x80` error bit & link guards) stepping down to `-0x030` at `SioBuildInitPkt` (`0x08007994` / `0x08007964`) |
| `0x08007C00..0x08007D70+` | `-0x034` | `SIOClearBuffers`, `BattleShuffleDeck`, `GetChipData`, `ChipDataTable` (`0x08007D70` US / `0x08007D3C` JP) |
| `0x0801FADC..0x0801FC00` | `-0x178` → `-0x18C` | Save routines (`SaveWrite` `-0x178`; `SaveRead`/`SaveComputeChecksum`/`SaveVerify*` `-0x18C`; US `SaveWrite` calls additional flag helpers `0x08010328`/`0x08010354`) |
| `0x08035180..0x080459C0` | `-0x210` | Overworld / map & UI handlers |
| `0x08055370..0x08056D40` | `-0x240` | `Act00_MegaMan` (`0x08056300` US / `0x080560C0` JP) & Overworld player (`0x08055440` / `0x08055200`) |
| `0x0805738E..0x08058B96` | `-0x258` | `em00atk` dispatcher (`0x08057684` US / `0x0805742C` JP), Buster tables (`-0x258`), entries `[0..13, 16..19, 23..29]`; `em00atk` entries `[14, 15, 20, 21, 22]` reside later (`0x080825F5..0x08082839` US, `-0x2A4` in JP) |
| `0x0806F4B8..0x08082840` | `-0x284` → `-0x2A4` | Attack handlers (`Atk00` `-0x284`), Effect handlers (`Fx00` `-0x2A4`) |
| `0x0809C568..0x0809D0BC` | `-0x318` | M4A Sound engine (`m4aSongNumStart`, `m4aMPlayFadeOut`, `m4aSoundMain`, `m4aSoundVSync`) |
| `0x0809DF48..0x081609C0` | `-0x308` / `-0x220` | BIOS SWI wrappers (`0x0809DF54` US / `0x0809DC40` JP Div; SRAM copy/verify `0x0809DF8C` / `0x0809DC88`), `0x0809E100+` graphics/data (`-0x220`) |
| `0x08180000..0x08180E3F` | `+0x000` (patch diffs) | Boot IWRAM overlay (`0x03006800..0x0300763F`; US/JP differ by `146` bytes: shifted ROM literal-pool pointers + `134`-byte SIO Multi IRQ diff) |
| `0x081E0000..0x083BB4E0` | `+0x000` | Unshifted binary assets/tiles |
| `0x083BBCB0..0x083F8AE0` | `+0x040` | Tile/sprite blocks |
| `0x08436D80..0x085747F0` | `+0x080` | Asset tables |
| `0x08580000..0x087FFFFF` | Variable | Text scripts & localized graphics |

## Boot, IWRAM Overlay (`0x03006800..0x0300763F`), & ROM Hot-Path Modules

### Boot Sequence (`0x080000C0..0x08000263`, ARM32, Identical US & JP)
1. Configures IRQ stack (`0x03007FA0`), FIQ/Undef/Abort/Sys stacks (`0x03007FFC` / `0x03007F00`), sets WaitCNT `0x04000204 = 0x45B4`.
2. Clears IWRAM (`0x03000000`, `0x7E00` B) and EWRAM (`0x02000000`, `0x40000` B).
3. Copies the **`0x0E40`-byte** overlay from ROM **`0x08180000`** → IWRAM **`0x03006800..0x0300763F`**.
4. Copies `15` words (`0x08000228..0x08000263`) → IWRAM IRQ vector table `0x03002000..0x0300203B`:
   - `[+0x00]` VBlank: `0x0300692D`, `[+0x04]` HBlank: `0x03006929` (no-op), `[+0x08]` VCount: `0x03006929` (patched to `0x03006941` by `SoundInit`), `[+0x18]` Timer3 / `[+0x1C]` SIO: `0x03007411`, all remaining vectors `0x03006929`.
5. Sets IRQ vector pointer `[0x03007FFC] = 0x03006800`, enables `IME = 1`, `IE = 0x2007`, `DISPSTAT = 0x0018`, `KEYCNT = 0x83FF`, and branches into Thumb `0x08000285`.

### IWRAM Overlay Map (`0x03006800..0x0300763F`)

| IWRAM Range | Mode | Routine / Role |
| :--- | :--- | :--- |
| `0x03006800..0x03006927` | ARM32 | Master IRQ Dispatcher (`0x03006920 = 0x000020C2`, `0x03006924 = 0x03002000`; dispatches `0x03002000[bit*4]` in System mode) |
| `0x03006928..0x0300692B` | Thumb | IRQ no-op stub |
| `0x0300692C..0x0300693F` | Thumb | VBlank IRQ handler (increments frame sync counter at `0x02007080`, calls `SoundVSync`) |
| `0x03006940..0x03006953` | Thumb | VCount IRQ handler (installed into `[0x03002008]` by `SoundInit`; calls `SoundMain` via ROM literal ptr) |
| `0x03006954..0x03006977` | Thumb | HBlank IRQ handler (copies `0x020046E0` scanline/scroll data → `0x04000014`) |
| `0x03006978..0x030069FF` | Thumb | BG/tilemap helpers via `[r10 + 0x5C]` (`0x03006978`, `0x030069A0`, `0x030069C8`) |
| `0x03006A00..0x03006B5F` | Thumb | Dynamic OBJ VRAM tile allocator/uploader (`0x03006A00`, `0x03006ACC`, `0x03006B28`, `0x03006B48` → `0x06010000`, buffers `0x020049A0`, `0x0200C110`, `0x02007200`, `0x02004704`) |
| `0x03006B60..0x03006D63` | Thumb | Object screen projection & visibility culling (`0x03006B60`, `0x03006C30`, `0x03006C9C`, `0x03006CE4`) |
| `0x03006D64..0x03006FF3` | Thumb | OAM entry emitter (`0x03006D64`) & sub-tile helper (`0x03006F42..0x03006F8A`, literal pool `0x03006F8C..0x03006FF3`) |
| `0x03006FF4..0x030070E5` | Thumb | OAM shadow buffer flush (`0x030047C0`/`0x030047E0` → `0x07000000`/`0x07000400`) |
| `0x030070E6..0x030072B9` | Thumb | Text & glyph renderer (`0x030070E6`, `0x03007170`, `0x030071AC`, `0x030071C8`, `0x030071E4`) |
| `0x030072BA..0x0300740F` | Thumb | ShellSort (`0x030072BA`, `0x03007362`) |
| `0x03007410..0x03007517` | Thumb | SIO Multi IRQ handler (`[0x0300201C] = 0x03007411`; contains a `134`-byte span `0x03007426..0x030074AB` differing between `AREE` and `AREJ`) |
| `0x03007518..0x0300763F` | Thumb | Folder / Library menu entry builder |

> **Architectural difference vs EXE2**: In EXE1, collision hit-testing, panel ownership grids, and panel initialization run directly from **ROM** (`0x08002C4C..0x08003080` US / `0x08002C3C..0x08003070` JP) rather than from the boot IWRAM overlay.

### Collision & Panel Routines (ROM)
- **`gCollisionPool`**: EWRAM `0x0200A9E0`, **`32 × 0x18` B** (`0x300` B), active bitmask at `0x0200C114`:
  - `CollisionClearAll`: `0x08002C60` (`AREE`) / `0x08002C50` (`AREJ`)
  - `CollisionAlloc`: `0x08002C80` (`AREE`) / `0x08002C70` (`AREJ`)
  - `CollisionFree`: `0x08002CD0` (`AREE`) / `0x08002CC0` (`AREJ`)
  - `CheckCollision`: `0x08002CEC` (`AREE`) / `0x08002CDC` (`AREJ`)
- **Panel Grid & Ownership**:
  - `0x020037A0`: `40`-byte (`8 × 5`) panel owner/walkability table (rows `0..4`, cols `0..7`; active battle grid is `x = 1..6, y = 1..3`)
  - `0x02007B60`: `40 × 0x10`-byte (`0x280` B) Battle Collision Panel Grid
  - `BuildCollisionPanelGrid`: `0x08002DC4` (`AREE`) / `0x08002DB4` (`AREJ`)
  - `BuildPanels`: `0x08002F70` (`AREE`) / `0x08002F60` (`AREJ`) — copies `40`-byte preset (`0x08002F98` Side 0 / `0x08002FC0` Side 1 in `AREE`; `-0x10` in `AREJ`) to `0x020037A0`

## Global Manager Table (`r10`)

`r10` permanently points to the 32-entry table of EWRAM subsystem pointers (EWRAM layout is identical between `AREE` and `AREJ`):
- **`AREE`**: `0x080003F2` executes `mov r10, r0` setting `r10 = 0x0800046C`. Preceded by US-only soft-reset `10`-frame debounce at `0x080003A4..0x080003E6` on `[0x02006CB8 + 0x04]`, creating the `-0x10` shift across core ROM code.
- **`AREJ`**: `0x080003E2` executes `mov r10, r0` setting `r10 = 0x0800045C`.

| `[r10 + off]` | EWRAM Address | Subsystem & Key Offsets |
| :--- | :--- | :--- |
| `+0x00` | `0x02006CB8` | Top-level game mode manager (`+0x00` mode*4, `+0x04` US soft-reset cooldown, `+0x08` = `0x02006CC0` RNG state) |
| `+0x04` | `0x020065F0` | `gInputState` (`+0x00` held, `+0x02` pressed, `+0x04` auto-repeat, `+0x06` prev, `+0x08..+0x11` timers, `+0x13` phase) |
| `+0x08` | `0x02000210` | `gPlayerState` (inside Save Buffer; `+0x04` area, `+0x05` submap, `+0x06` map event group, `+0x09` pause, `+0x0B` battle BG ID, `+0x0C/+0x0D` saved area/submap, `+0x0F` battle mode `>= 8` NetBattle, `+0x10` battle outcome `0..3`, `+0x14..+0x16` Buster Atk/Rapid/Charge `0..4`, `+0x17` Armor `0..3`, `+0x18` BGM ID, `+0x1C` `cur_hp`, `+0x1E` `max_hp`, `+0x28` Overworld player ptr `0x020063F0`, `+0x2C` forced encounter ptr, `+0x38..+0x44` saved OW coords/facing, `+0x74` `zenny`) |
| `+0x0C` | `0x02003710` | `gBattleState` (`+0x00..+0x03` mode/phase/substate/substep *4, `+0x04/+0x05` Side 0/1 alive count, `+0x08` battle ended, `+0x09` pause/dim bits `1,2`, `+0x0C` turn counter, `+0x0D` NetBattle arena ID `0..11`, `+0x0E` custom gauge ready, `+0x10` max hand size `5`, `+0x12` custom gauge speed `0x20`, `+0x14` outcome substate, `+0x18` dim freeze flag, `+0x19` queued chip count, `+0x1A` host/client parity, `+0x1B` local side `0/1`, `+0x1C` SIO sync active, `+0x1D` SIO status, `+0x1E` SIO sync step, `+0x1F` frame-advance/active, `+0x20` turn ticks `<= 0x8CA0`, `+0x2E` u16 state timer, `+0x30` u16 SIO timeout, `+0x3E` u16 Custom gauge `0..0x4000`, `+0x40/+0x44` Side 0/1 MegaMan ptrs, `+0x4C..+0x53` 8 actor slot bytes init `0xFF`, `+0x68/+0x6C` dim key masks, `+0x78..+0x7D` 6 chosen chip hand slots) |
| `+0x10` | `0x02007510` | `DISPCNT` & BG0..BG3 control/scroll shadow |
| `+0x14` | `0x02004950` | Camera (`+0x30` fixed-pt focus, `+0x38/+0x3C/+0x40` screen offsets) |
| `+0x18` | `0x02006CB0` | Screen fade / soft-reset inhibit (`+0x01` fade mode, `+0x02` fade speed, `+0x03` active/inhibit `== 1`) |
| `+0x1C` | `0x020048D0` | Battle HUD / palette shadow (`0x080153E8` US) |
| `+0x20` | `0x020075F0` | `gBattleNaviStats` (`2 × 0x70` B: Side 0 `0x020075F0`, Side 1 `0x02007660`) |
| `+0x24` | `0x02004940` | Map script dispatcher state (`0x08018556` US, dispatches via `[gPlayerState + 0x06]`) |
| `+0x28` | `0x020070A0` | Overworld map event script state (`0x080185F4` US) |
| `+0x2C` | `0x02004BB0` | Overworld map/transition controller (`+0x10` active, `+0x12` map idx, `+0x14` script ptr) |
| `+0x30` | `0x020048B8` | Warp target controller (`0x080174F6` US: `+0x03` flag, `+0x04` warp data ptr) |
| `+0x34` | `0x02007590` | Screen effect state (`0x10` B, `0x08010414` US) |
| `+0x38` | `0x0200C1B0` | Window register shadow (`0x04000040..0x04000048`) |
| `+0x3C` | `0x02004900` | Alpha / brightness blend shadow (`0x04000050..0x04000054`) |
| `+0x40` | `0x020074D8` | Overworld status/warning controller (`0x08` B, `0x08018952` US) |
| `+0x44` | `0x02009A50` | Camera-tracked BG tileset/map controller (`0x08010F98` US, `+0x0C` tileset ptr) |
| `+0x48` | `0x02006350` | Dialogue / Text script controller (`0x8C` B, `0x080135E8` US) |
| `+0x4C` | `0x02004BD0` | Battle banner / floating text slots (stride `0x10` B, `0x08017884` US) |
| `+0x50` | `0x020064A0` | Global frame counter (`u16` at `+0x00`) |
| `+0x54` | `0x02007DE0` | `gDimController` (`+0x00` step, `+0x04` dim type `0..51`, `+0x05` sub/chip ID, `+0x06` alliance, `+0x07` active, `+0x0C` u16 dmg, `+0x10` caster ptr) |
| `+0x58` | `0x02004710` | Palette animation slots (`0x180` B = `16 × 24` B, `0x08001D0C` US) |
| `+0x5C` | `0x03000000` | IWRAM base / BG tilemap scratch |
| `+0x60` | `0x020074C8` | Sub-UI / HUD sprite controller (`0x08` B, `0x08017284` US) |
| `+0x64` | `0x02009A80` | Screen transition / wipe controller (`0x1C` B, `0x08018DEC` US) |
| `+0x68` | `0x020065D0` | Font / glyph render state |
| `+0x6C` | `0x0200ACF0` | Cutscene / Event sequence state (`0x14` B, `0x08019180` US) |
| `+0x70` | `0x02006610` | Submenu state (`+0x00` mode*4, `+0x0A` screen ID, `0x0801EF74` US) |
| `+0x74` | `0x020062E0` | Title / Jack-in transition state (`0x54` B, `0x080197CE` US) |
| `+0x78` | `0x020003D0` | `gSaveHeader` (inside Save Buffer; `+0x05` `0x020003D5` PET Battery `0..10`, `+0x10` `0x020003E0` step counter `u16`, `+0x20` `0x020003F0` checksum `u32`, `+0x24/+0x28` scratch `u32[2]`, `+0x2C..+0x3F` `0x020003FC` 20-byte ASCII signature) |
| `+0x7C` | `0x02006ED0` | Battle panel timer / queue (`0x28` B cleared at `0x08056234` US) |

## Audio Entry Points & Global RNG

### Audio (`m4a` Engine Wrappers)
`FadeOutMusicPlayer` dispatches through a **32-entry `MPlayInfo*` table** (`0x080006AC` US / `0x0800069C` JP, EWRAM `0x0200C520..0x0200CCF0`).

| Function | `AREE` (US) | `AREJ` (JP) | Underlying `m4a` Target (`AREE` / `AREJ`) | Behavior |
| :--- | :---: | :---: | :---: | :--- |
| `SoundInit` | `0x08000610` | `0x08000600` | `0x0809CB90` / `0x0809C878` & `0x0809D0BC` / `0x0809CDA4` | Initializes `m4a` (`0x0093040D`), sets `[0x03002008] = 0x03006941`, sets `DISPSTAT \|= 0x5020` (`LYC=80`) |
| `SoundMain` | `0x08000648` | `0x08000638` | `0x0809CC1C` / `0x0809C904` | Per-frame audio mixer tick |
| `SoundVSync` | `0x08000660` | `0x08000650` | `0x0809C568` / `0x0809C250` | VBlank DMA sound sync (called by `0x0300692C`) |
| `PlaySFX` | `0x08000668` | `0x08000658` | `0x0809CC2C` / `0x0809C914` | Plays `r0 = sfx_id` (`m4aSongNumStart`), preserving `r10` |
| `PlayMusic` | `0x08000678` | `0x08000668` | Calls `PlaySFX` | Deduplicates `r0` against `[gPlayerState + 0x18]`; stores new `bgm_id` & plays if changed |
| `PlayMusicForce` | `0x08000688` | `0x08000678` | Calls `PlaySFX` | Unconditionally writes `[gPlayerState + 0x18] = r0` and restarts track |
| `FadeOutMusicPlayer` | `0x08000692` | `0x08000682` | `0x0809CB70` / `0x0809C858` | `r0 = player_idx (0..31)`, `r1 = speed`; resolves `MPlayInfo*` from `0x080006AC` / `0x0800069C` |
| `FadeOutAllMusic` | `0x0800072C` | `0x0800071C` | `0x0809CD60` / `0x0809CA48` | Fades all music players (`r0 = speed`) and sets `[gPlayerState + 0x18] = 0xFF` |

### Global Random Number Generator (`0x02006CC0`)
EXE1 uses one global 32-bit RNG state at EWRAM **`0x02006CC0`** (`[r10 + 0x00] + 0x08`, identical US & JP):
- `SeedRNG`: `0x080018B4` (`AREE`) / `0x080018A4` (`AREJ`) — writes initial seed **`0xA338244F`** to `0x02006CC0` (also invoked before spawning NetBattle MegaMen at `0x0800506E` US / `0x0800505E` JP).
- `GetRNG`: `0x080018BC` (`AREE`) / `0x080018AC` (`AREJ`):
  ```c
  u32 s = *(u32 *)0x02006CC0;
  s = (((s << 1) | (s >> 31)) + 1) ^ 0x873CA9E5u;
  *(u32 *)0x02006CC0 = s;
  return s;
  ```
- `GetPositiveSignedRNG`: `0x080018D0` (`AREE`) / `0x080018C0` (`AREJ`) — runs the same step and returns `s >> 1` (`lsr r0, r0, #1`).

## Object Pools & Struct Layout

### 5 Object Pools (`0x08003084..0x08003C3C` US / `-0x10` JP)
Notice that unlike EXE2 (where Attacks are Pool 3 `0x93`/`0xC0` and Map NPCs are Pool 2), EXE1 places **Attacks in Pool 2** (`0x82`/`0xB0`), **Effects in Pool 3** (`0x83`/`0xB0`), and **Map NPCs in Pool 4** (`0x94`/`0xC0`):

| Pool | Tag (`+0x02`) | EWRAM Base | Slots × Stride | Active Mask | Kind JT (`AREE` / `AREJ`) | Entries | Spawn / Free / Update (`AREE`; `AREJ` = `-0x10`) |
| :---: | :---: | :--- | :---: | :--- | :--- | :---: | :--- |
| `0` (OW Player) | `0x80` | `0x020063F0` | `1 × 0xB0` | `0x020063DC` | `0x08003084` / `0x08003074` | `1` (`0`) | `0x08003088` / `0x080030C0` / `0x080030DC` (Init `0x08003120`, Draw `0x08003154`) |
| `1` (Actors) | `0x91` | `0x020066B0` | `8 × 0xC0` | `0x02003484` | `0x08003200` / `0x080031F0` | `83` (`0..82`) | `0x0800334C` / `0x08003390` / `0x080033AC` (Init `0x0800341C`, Draw `0x08003450`) |
| `2` (Attacks) | `0x82` | `0x02008410` | `32 × 0xB0` | `0x02004890` | `0x08003504` / `0x080034F4` | `92` (`0..91`) | `0x08003674` / `0x080036B8` / `0x080036D4` (Init `0x08003744`, Draw `0x08003778`) |
| `3` (Effects) | `0x83` | `0x02004CD0` | `32 × 0xB0` | `0x02004908` | `0x0800382C` / `0x0800381C` | `76` (`0..75`) | `0x0800395C` / `0x080039A0` / `0x080039BC` (Init `0x08003A2C`, Draw `0x08003A60`) |
| `4` (Map NPCs) | `0x94` | `0x020013A0` | `16 × 0xC0` | `0x020001FC` | `0x08003B14` / `0x08003B04` | `1` (`0`) | `0x08003B18` / `0x08003B60` / `0x08003B7C` (Init `0x08003BC8`, Draw `0x08003BFC`) |

- Pool 2 Kind `0` (`Atk00`): `0x0806F4B8` (`AREE`) / `0x0806F234` (`AREJ`); Kind `0x25` (`RockCube` / battle obstacle): `0x080735F4` (`AREE`, spawn helper `0x080738B8` `AREE` / `0x08073614` `AREJ`).
- Pool 3 Kind `0` (`Fx00`): `0x0807B474` (`AREE`) / `0x0807B1D0` (`AREJ`).

### Object Struct Layout (`0xC0` B Pools 1 & 4; `0xB0` B Pools 0, 2, & 3)
Notice `(obj[+0x02] & 0xF0)` gives the embedded `0x30`-byte sprite/OAM block offset (`+0x90` for `0x9x` Actors/Map NPCs; `+0x80` for `0x8x` OW Player/Attacks/Effects).

| Offset | Type | Field | Notes |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u8` | `flags` | `0x01` active/allocated, `0x02` visible, `0x04` update while paused/dimmed, `0x08` skip sprite reset |
| `+0x01` | `u8` | `kind` | 0-based index into pool jump table (`0` = MegaMan in Pool 1) |
| `+0x02` | `u8` | `pool_tag` | `(spr_offset_hi4 << 4) \| pool_index` (`0x80`, `0x91`, `0x82`, `0x83`, `0x94`) |
| `+0x03` | `u8` | `slot` | Pool slot index |
| `+0x04` | `u8` | `subtype` | Per-kind parameter, e.g. the zero-based tier on a summoned Navi |
| `+0x05` | `u8` | `variant` | Sub-variant / direction |
| `+0x06`, `+0x07` | `u8[2]` | `param0`, `param1` | General spawn parameters (`+0x06` = panel timer/chip ID on attacks/effects) |
| `+0x08` | `u8`/`u32` | `state` | Top-level lifecycle (`0x00` Init, `0x04` Active, `0x08` Destroy) |
| `+0x09`, `+0x0A` | `u8`, `u16` | `substate`, `step` | State-machine substate & step (`0, 4, 8, ...`) |
| `+0x10` | `u8` | `facing` | Overworld player facing direction (`0x08056040` US) |
| `+0x14`, `+0x15` | `u8[2]` | `anim`, `prev_anim` | Current and previous sprite animation indices |
| `+0x16` | `u8` | `alliance` | `0` = left/player, `1` = right/enemy |
| `+0x17` | `u8` | `hit_state` | Hitstun / slide / intangible flags (bit `0x04` active slide velocity, cleared by `0x0805677E`) |
| `+0x18`, `+0x19` | `u8[2]` | `panel_x`, `panel_y` | Battle grid coordinates (`x = 1..6`, `y = 1..3`) |
| `+0x1A` | `u8` | `element` | `0` None, `1` Elec, `2` Fire, `3` Aqua, `4` Wood |
| `+0x1C`, `+0x1E` | `u16[2]` | `timer0`, `timer1` | General countdown timers (`+0x1E` = buster shot cooldown on MegaMan) |
| `+0x20`, `+0x22` | `u16[2]` | `hp`, `max_hp` | Current HP & Max HP |
| `+0x24` | `u16` | `frame_timer` | Wait/lifetime countdown (`u32 x` in OW Player/Map NPCs) |
| `+0x28, +0x2C, +0x30` | `i32[3]` | `x`, `y`, `z` | Battle `16.16` fixed-point world coordinates (shifted `-0x0C` vs EXE2; `y, z` in OW Player/NPCs) |
| `+0x44, +0x48, +0x4C` | `i32[3]` | `vx`, `vy`, `ax` | `16.16` velocity & acceleration (`0x0805675C..0x0805676C` US) |
| `+0x50, +0x54, +0x58` | `i32[3]` | `prev_x`, `prev_y`, `prev_z` | Saved `x, y, z` during shake (`0x080563DE` US) |
| `+0x5C` | `void*` | `child_ptr` | Attached attack/child object pointer |
| `+0x60` | `u32` | `user_work` | Actor config/effect work or counter |
| `+0x61`, `+0x62` | `u8[2]` | `dim_sub_id`, `chip_busy` | `ChipData[+0x07]` subtype & active chip busy flag |
| `+0x63` | `s8` | `chip_queue_lock` | Initialized `-1` (blocks dim/chip override while active) |
| `+0x64` | `void*` | `parent_ptr` | Parent/caster object pointer (`Atk00` copies `+0x28..+0x30` from `parent+0x28..+0x30` at `0x0806F532`) |
| `+0x66`, `+0x67` | `u8[2]` | `em00atk_off`, `em00atk_step` | Active MegaMan chip action byte offset (`family * 4`, `0xFF` = none) & step |
| `+0x68`, `+0x69` | `u8[2]` | `buster_lock`, `rapid_cd` | Buster lock/cooldown timers |
| `+0x6C`, `+0x6E` | `u16[2]` | `status_flags`, `aux_flags` | Actor status/hit flags (`0x08057184..0x080571BC` US) |
| `+0x70` | `u16` | `input_held` | Remapped MegaMan input bitmask |
| `+0x74` | `void*` | `navi_stats_ptr` | Pointer to `BattleNaviStats` (`0x020075F0` / `0x02007660`) on MegaMan; encounter ptr on `gBattleState` init |

Embedded `0x30`-byte Sprite block (`spr = obj + (obj[+0x02] & 0xF0)`):
- `+0x00` `spr_idx` (`u8`), `+0x01` `frame_idx` (`u8`), `+0x02` `anim_timer` (`u8`), `+0x03` `frame_flags` (`0x80`/`0x40` cleared if `+0x02 != 0`), `+0x04` `anim_flags` (bit `4` `0x10` script/visible checked at `0x08002610`), `+0x05` `palette_idx` (`u8`, written by `0x080025A8`), `+0x08` `vram_tile` (`u16`), `+0x13` `oam_attrs` (bits `1..5` cleared by `0x08002592`), `+0x15` (`bits 2..3` priority set by `0x08002620`; `bits 4..7` flash/white palette set by `0x080025CC`/`0x080025E4`), `+0x18` `spr_base_ptr`, `+0x1C` `spr_cur_ptr`, `+0x20` `anim_script_ptr`, `+0x24` `tile_src_ptr`, `+0x2C` `oam_mask`.

## `Act00_MegaMan`, `em00atk`, & Dimming-Chip Dispatch

- **`Act00_MegaMan`** (Pool 1 Kind `0`): `0x08056300` (`AREE`) / `0x080560C0` (`AREJ`).
- **`gMegaManChipActionJumpTable` (`em00atk`)**:
  - Dispatcher: `0x08057684` (`AREE`) / `0x0805742C` (`AREJ`).
  - Jump Table: `0x08057698` (`AREE`) / `0x08057440` (`AREJ`), **`30` entries** (`0..29`, byte offsets `0x00..0x74`). `ChipDataTable[+0x06]` stores `family * 4` **pre-multiplied**.
  - Unlike EXE2's single contiguous table block, `em00atk` handlers split across two shift zones: entries `[0..13, 16..19, 23..29]` (`0x08057711..0x08058921` US, `-0x258` in JP) and `[14, 15, 20, 21, 22]` (`0x080825F5..0x08082839` US, `-0x2A4` in JP).
- **`gDimmingChipJumpTable`**:
  - Jump Table: `0x080063E0..0x080064AF` (`AREE`) / `0x080063D0..0x0800649F` (`AREJ`), **`52` entries** (`0..51`, `[0] = 0x0809832D`..`[51] = 0x0809BB29` US; `[0] = 0x08098089`..`[51] = 0x0809B81D` JP).
  - Dispatched via `gDimController[+0x04]` (`0x02007DE4`) inside `UpdateDimming` (`0x08006A52` US / `0x08006A42` JP).
  - `SetDimming(dimId, subId, alliance, dmg)`: `0x08006A24` (`AREE`) / `0x08006A14` (`AREJ`).

## `BattleNaviStats`, PowerUPs, Battle Flow, & NetBattle Rules

### `BattleNaviStats` (`2 × 0x70` B @ `0x020075F0` / `0x02007660`) & `ChipDataTable`
Initialized from `gPlayerState` (`0x080062B0` US / `0x080062A0` JP) and SIO Packet `0x01`:

| Offset | Type | Field | Notes |
| :--- | :--- | :--- | :--- |
| `+0x01` | `u8` | `queued_chip_count` | Turn chip queue length (`[gBattleState + 0x19]` / SIO pkt `0x02[+0x02]`) |
| `+0x06` | `u8` | `active_atk_elem` | Element of current chip/attack |
| `+0x07` | `u8` | `chip_cursor` | Active index in `+0x6A..+0x6F` |
| `+0x08` | `u8` | `buster_queue_id` | Pending buster/counter action |
| `+0x09..+0x0B` | `u8[3]` | `atk`, `rapid`, `charge` | Buster levels (`0..5`; copied from `gPlayerState+0x14..+0x16`) |
| `+0x0C` | `u8` | `barrier_type` | Active barrier/aura kind (`+0x2C` timer) |
| `+0x0D` | `u8` | `invis_mode` | `0` none, `1` `Invis1..3` / `IronBody` / PA, `2` `Dropdown`, `3` `Popup` (`+0x1C` timer) |
| `+0x0E` | `u8` | `drain_state` | Drain/poison status |
| `+0x0F` | `u8` | `armor` | Equipped Armor (`0` Normal, `1..4` elemental Armors → element `[0, 1, 2, 3, 4, 0]` at `0x080570DC` US / `0x08056E84` JP) |
| `+0x10`, `+0x12` | `u16[2]` | `charge_acc`, `charge_latched` | Buster charge accum (`0..=0xFFFF`) & value latched on `B` release |
| `+0x18`, `+0x1A` | `u16[2]` | `chip_dmg`, `chip_wait` | Active chip base/resolved damage & execution timer |
| `+0x1E`, `+0x20`, `+0x24` | `u16[3]` | `keys_held`, `keys_pressed`, `keys_prev` | Local (`0x080062DE`) or NetBattle (`0x08007A52`) per-frame player input |
| `+0x26`, `+0x28` | `u16[2]` | `net_cur_hp`, `net_max_hp` | Link Battle starting HP / Max HP (both loaded from `gPlayerState[+0x1E]`) |
| `+0x2A`, `+0x2C`, `+0x2E` | `u16[3]` | `pending_dmg`, `barrier_timer`, `chip_timer` | Pending damage & timers |
| `+0x40` | `void*` | `child_atk_ptr` | Active weapon/attack pointer |
| `+0x44`, `+0x48` | `void*[2]` | `body_col_ptr`, `foot_col_ptr` | Body & foot/tile collision pointers (`0x0805678E` frees `+0x48`) |
| `+0x50`, `+0x54`, `+0x58` | `void*[3]` | `aura_ptr`, `shield_ptr`, `charge_fx_ptr` | Attached effect pointers |
| `+0x5C` | `u32` | `hit_attr_flags` | Collision attribute mask |
| `+0x60..+0x69` | `u8[10]` | `chip_queue_ids` | Selected chip queue (`0xFF` = empty) |
| `+0x6A..+0x6F` | `u8[6]` | `hand_slots` | Chosen 6-slot hand indices (`0xFF` = empty) |

- **`ChipDataTable`**: `0x08007D70` (`AREE`) / `0x08007D3C` (`AREJ`), stride **`0x1C`** (`28` B), looked up by `GetChipData(u16 chip_id)` (`0x08007D60` US / `0x08007D2C` JP):
  - `+0x00..+0x04`: `u8[5]` valid chip codes
  - `+0x05`: `u8` element (`0..4`)
  - `+0x06`: `u8` `em00atk` family byte offset (`family * 4`)
  - `+0x07`: `u8` `dim_sub_id` / attack subtype
  - `+0x09`: `u8` library/sort ID
  - `+0x0C`: `u16` base damage
  - `+0x10`, `+0x14`, `+0x18`: `u32[3]` icon tile, palette, & description pointers

### HP Memory, Armor, Buster PowerUPs, & PET Battery
- **HP Memory**: `max_hp = 100 + 20 * KeyItem[0x40]` (`0x08018C3E` US / `0x08018BB2` JP, sets both `cur_hp` & `max_hp` on use).
- **Armor & Elemental Matrices**:
  - Equipping updates `gPlayerState[+0x17] = key_item_id - 0x42` (`0x0801BB22` US / `0x0801BA3E` JP), mapped to `obj[+0x1A]` via `[0, 1, 2, 3, 4, 0]` (`0x080570DC` US / `0x08056E84` JP).
  - **MegaMan Defense Matrix (`0x08002F32` via `0x08002EEC` US / `-0x10` JP)**: Non-zero entries halve incoming damage `(dmg + 1) >> 1`. Wearing any elemental Armor halves **all** damage (including Null!) **except** that element's single weakness (`Elec > Aqua > Fire > Wood > Elec`), which deals `1x`.
  - **Enemy Defense Matrix (`0x08002ECC` via `0x08002E9C` US / `-0x10` JP)**: Fixed-point multipliers (`0x10` = `1x`, `0x20` = `2x` weakness); double damage on elemental weakness.
- **Buster Stats (`Atk`, `Rapid`, `Charge` = `0..5`)**:
  - `Atk` (`0x08058BC6` US / `0x0805896E` JP): `{base_dmg, rand_span}` = `{1,1}..{6,1}` (indices `0..5`).
  - `Charge` (`0x08056D1C` US / `0x08056ADC` JP): `charge_acc` (`0..0xFFFF`) yields `1x` (`0x00010000`, `lvl 0` uncharged), `8x` (`0x00080000`, `lvl 1` `0x8000..0xFFFE`), or `16x` (`0x00100000`, `lvl 2` `0xFFFF`).
  - `Rapid` (`0x08058B96` US / `0x0805893E` JP, `6 × 8` B): cooldown frames `[4,8,12,16,20,24,24,24]` at index `0` scaling down to `[2,2,2,2,2,2,2,2]` at index `5`.
- **PET Battery (`[0x020003D5]`, `0..10`)**:
  - Overworld step counter `[0x020003E0]` drains 1 bar per `5000` (`0x1388`) steps while `Battery > 0` (`0x0801FE38` US / `0x0801FCAC` JP).
  - Post-battle overworld heal (`0x0800638C` US / `0x0800637C` JP): `cur_hp = min(max_hp, cur_hp + max_hp * Battery / 10)`.

### Battle Flow State Machine & NetBattle (`SIO`) Rules
- **`BattleModeMain` (`0x08005864` US / `0x08005854` JP)** dispatches `gBattleState[+0x00]` via `gBattleModeJumpTable` (`0x080058E8` US / `0x080058D8` JP):
  - `0x00`: `BattleInit` (`0x080058FC` US / `0x080058EC` JP) — resets `gBattleState` (`0x080051F4`), sets `[gBattleState+0x0D] = FrameCounter % 12`, builds panels (`0x08002F70`), loads encounters (`0x08005504` / `0x08002828` if `[gPlayerState+0x0F] < 8`), or syncs SIO link handshake (`60`-frame timeout at `0x08005930`).
  - `0x04`: `BattleActive` (`0x08005A7C` US / `0x08005A6C` JP) — dispatches `[gPlayerState+0x0F]` via `0x08005AB8` (`0, 3, 5..9` → `0x08006BE8` combat; `1` → `0x08006D44`; `2` → `0x080072D0`; `4` → `0x08007680` Custom Screen).
  - `0x08`: `BattleRoundEnd` (`0x08005AEC` US / `0x08005ADC` JP) — dispatches `gBattleState[+0x01]` (`0x08005B1C`), including active turn loop `0x08005DE4` (`+0x08` custom check, `+0x0C` HP/gauge tick `0x08005EE2`, `+0x1C` Turn-16 MAX MODE activation `0x080061AC`).
  - `0x0C`: `BattleCommError` (`0x08005D62` US / `0x08005D52` JP) — sets `[gPlayerState+0x10] = 3` (Comm Error).
- **Custom Gauge (`0x08005F0A` US / `0x08005EFA` JP)**: Accumulator `gBattleState[+0x3E]` (`u16`) adds `gBattleState[+0x12]` (`0x20` = `32`/frame → **`512` frames**) until `>= 0x4000`, then sets `[gBattleState+0x0E] = 1`.
- **NetBattle (`[gPlayerState+0x0F] >= 8`) Rules**:
  - **SIO Multi Sync**: `SIOSyncStep` (`0x08007828` US / `0x08007814` JP; US adds link-error bit `0x80` and hardware-count guards), `SIOClearBuffers` (`0x08007C00` US / `0x08007BCC` JP), Packet `0x01` / `0x02` / `0x04` builders (`0x08007994` US / `0x08007964` JP).
  - **Full HP Entry**: `SioBuildInitPkt` (`0x080079B0..0x080079B6`) puts `gPlayerState[+0x1E]` (`max_hp`) in both `+0x06` (`cur_hp`) and `+0x08` (`max_hp`).
  - **12-Arena Selection via Frame Counter** (`0x0800522A..0x08005236` US): Instead of EXE2's RNG-picked 64-entry table, EXE1 computes `gBattleState[+0x0D] = [0x020064A0] % 12` (via BIOS Div `0x0809DF54` US / `0x0809DC40` JP), and the host transmits that `0..11` index in Packet `0x01[+0x0A]`. `SpawnBattleSide` (`0x0800504C` US / `0x0800503C` JP) then calls `SeedRNG(0xA338244F)`, places both MegaMen via the 12-entry coordinate table (`0x080050F4` US / `0x080050E4` JP), and spawns obstacles (`Atk 0x25`) via `0x08005128` (US) / `0x08005118` (JP).
  - **Turn-16 MAX MODE (No Turn-16 Draw / No Damage Judge)**: `BattleStateReset` clears event flag `0x32` (`0x08005260` US). At Turn 16 transition (`0x08006162` US / `0x08006152` JP), when `[gBattleState+0x0C] == 16`, state transitions to `0x1C` (`BattleTurn16MaxMode`, `0x080061AC` US / `0x0800619C` JP): darkens screen (`ScreenFadeCmd(0x0C, 4)`), spawns `Fx00(0x2C)` / `Fx00(0xAC)` on both MegaMen, sets flag `0x32` (`0x08010324` US), waits `30`f, displays banner `0x0C` (`"MAX MODE"`, `0x08635FB4` US / `0x08633FFC` JP), restores screen (`ScreenFadeCmd(0x0B, 4)`), and **returns `gBattleState[+0x02]` to `0x08` (active battle)** with no turn limit thereafter. While flag `0x32` is set, `Act00_MegaMan` (`0x08057164` US) forces both players' `Attack / Rapid / Charge` to index `5` (`Atk=6`, `Rapid=2f` at all distances, `Charge=655/f`, and `Charge == 5` skips flinch animation in `0x080566EC` US / `0x080564AC` JP while keeping `78`f mercy invincibility).
  - **Simultaneous Double-Delete = Loss**: `0x08005F4E..0x08005F90` (`AREE`) / `0x08005F3E..0x08005F80` (`AREJ`) checks local `player_alive == 0` (`+0x04`) → `[gPlayerState+0x10] = 2` (Loss) before checking opponent `enemy_alive == 0` (`+0x05`) → `1` (Win).

## Save File Format (`0x2308` Bytes @ `0x0E000000`)

Unlike EXE2's dual-slot `0x3A78`-byte SRAM, EXE1 writes a single **`0x2308`-byte (`8,968` B)** buffer (`0x02000000..0x02002307`) directly to SRAM `0x0E000000`:
- `SaveWrite`: `0x0801FADC` (`AREE`) / `0x0801F964` (`AREJ`)
- `SaveRead`: `0x0801FB14` (`AREE`) / `0x0801F988` (`AREJ`)
- `SaveComputeChecksum`: `0x0801FB30` (`AREE`) / `0x0801F9A4` (`AREJ`) — zeroes `+0x03F0..+0x03F3`, sums all `0x2308` unsigned bytes, and adds **`0x16` (`22`)** (`SaveVerifyChecksum`: `0x0801FB60` US / `0x0801F9D4` JP)
- `SaveVerifySignature`: `0x0801FB90` (`AREE`) / `0x0801FA04` (`AREJ`) — checks `20`-byte ASCII header at `+0x03FC`:
  - **`AREE` (US)**: `"ROCKMAN EXE 20010727"` (`0x0801FBB4`)
  - **`AREJ` (JP)**: `"ROCKMAN EXE 20010120"` (`0x0801FA28`)

| Save Offset | EWRAM Addr | Size / Type | Field |
| :--- | :--- | :--- | :--- |
| `+0x0000..+0x001F` | `0x02000000` | `u8[32]` | Event / story bitflags (`0x080103D0` US) |
| `+0x0020..+0x003F` | `0x02000020` | `u8[32]` | Chip Library bitfield |
| `+0x0090..+0x01BF` | `0x02000090` | mixed | Shop #1 stock (`0x02000090`), Mail flags (`0x02000100..+0x03`), Inbox items (`0x02000120`), Shop #5 stock (`0x02000130`) |
| `+0x01C0..+0x01FB` | `0x020001C0` | `u8[30][2]` | Active Folder (`30 × 2` B `{u8 chip_id, u8 code}`) |
| `+0x01FC..+0x01FF` | `0x020001FC` | `u32` | Pool 4 (Map NPCs) active bitmask |
| `+0x0210..+0x02CF` | `0x02000210` | `PlayerState` | `gPlayerState` (`+0x0224..+0x0226` Buster `0..4`, `+0x0227` Armor, `+0x022C` `cur_hp`, `+0x022E` `max_hp`, `+0x0284` `zenny`) |
| `+0x02D0..+0x032F` | `0x020002D0` | `u8[0x60]` | Key Items / Upgrades (`+0x40` @ `0x02000310` = `HPMemory` count; `0x42+` = Armors) |
| `+0x03D0..+0x040F` | `0x020003D0` | `SaveHeader` | `[r10 + 0x78]`: `+0x03D5` PET Battery (`0..10`), `+0x03E0` `u16` step counter, `+0x03F0` `u32` checksum, `+0x03FC..+0x040F` `20`-byte signature |
| `+0x04A0..+0x139F` | `0x020004A0` | `u8[240][16]` | Chip Pack (`0x0F00` B) |
| `+0x13A0..+0x1F9F` | `0x020013A0` | `Object[16]` | Pool 4 Map NPCs (`16 × 0xC0` B) |
| `+0x1FA0..+0x2307` | `0x02001FA0` | mixed | Map object flags (`0x02001FA0`), Higsby/NetMerchant Shop #2..4, #6..8 stocks (`0x02000340`, `0x02000410`, `0x02001FE0`, `0x02002160`, `0x020021F0`, `0x02002280`), Chip Trader / area tables (`0x02002070`) |
