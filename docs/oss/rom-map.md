# Rockman EXE Operate Shooting Star (`B6XJ`) — ROM & Engine Architecture Map

Verified directly from `exe1oss.nds` (`B6XJ`, Japanese release, rev `0`) via ARM32/Thumb-1 disassembly, overlay header tables, and NitroFS container inspection.

---

## 1. NDS Header, ARM9 Static Code, Autoload (ITCM / DTCM) & Overlay Manager

### Header & Binary Geometry

| Component | File Offset | Raw Size | Decompressed / BSS | RAM / VMA Range | Entry / Tag |
| :--- | :---: | :---: | :---: | :--- | :--- |
| NDS Header / Banner | `0x000000` | `16,777,216` B ROM | — | — | Title `ROCKMAN.EXE`, Code `B6XJ`, Maker `08`, Rev `0` |
| ARM9 Static | `0x004000` | `0x1E784` (BLZ) | `0x2D504` dec / `0x27600` static | `0x02000000..0x020275FF` | Entry `0x02000800`, SDK `0x04027539`, `exe1ds_v1000` (`0x02024AB0`), `exe1ds_v1001` (`0x02024AC0`), `![SDK+NINTENDO:BACKUP]` (`0x02000BBF`) |
| `Autoload[0]` ITCM | (in ARM9 BLZ) | `0x4FC0` | `0x2420` BSS | `0x01FF8000..0x01FFCFC0` (BSS end `0x01FFF3E0`) | Sprite/OAM, DMA queue, palette anim hot paths |
| `Autoload[1]` DTCM | (in ARM9 BLZ) | `0x0F20` | `0x01A0` BSS | `0x027E0000..0x027E0F20` (BSS end `0x027E10C0`) | IRQ vector table (`0x027E0E94`), VBlank queue (`0x027E0008`), stacks (`0x027E3780..0x027E3FC0`) |
| `Autoload[2]` | — | `0x0` | `0x0` | `0x02400000` | Empty region |
| ARM7 Binary | `0x5A1000` | `0x27130` | — | `0x02380000..0x023A712F` | Entry `0x02380000`; `0` ARM7 overlays |
| NitroFS `OV9` Table | — | `1,114 × 32` B | `1,024` BLZ-compressed | `22` RAM load slots | `OV0..OV1113` |

### Boot, Autoload, & `NitroMain` (`ARM9`)

1. **`_start @ 0x02000800` (ARM32)**:
   - Disables `IME` (`0x04000208`), spins until `VCOUNT == 0` (`0x04000006`), calls `0x02000AB0` (TCM/cache setup).
   - Configures SVC stack (`0x027E3FC0`), IRQ stack (`0x027E3F7C` 8-byte aligned), and System stack (`sp_irq - 0x800`).
   - Clears DTCM (`0x027E0000`, `0x4000` B), Palette RAM (`0x05000000`, `0x400` B), and fills OAM (`0x07000000`, `0x400` B with `0x200`).
   - Reads `_start_ModuleParams @ 0x02000B9C` (`[0x0202D4E0, 0x0202D504, 0x02027600, 0x02027600, 0x0204E0A0, 0x0201E784, 0x04027539, 0xDEC00621]`), runs BLZ decompression (`0x02000970`) and `do_autoload @ 0x02000A1C`, zeroes static `.bss`, invalidates caches via `cp15` (`mcr p15, ...`), writes `[0x027E3FFC] = 0x01FFA5D0` (`OS_IrqHandler`), calls SDK init (`0x0201DE14`, `0x02000C70`, `0x0201F34C`), and branches via `bx` to Thumb `NitroMain @ 0x02000BD9` (`0x02000BD8`).
2. **`NitroMain @ 0x02000BD8` (Thumb)**:
   - Enables `IME`, invokes `0x02000CC0(0x02027614)` (`OS_Init`), `0x020011DC`, `0x0200137C`, and `0x02002590`, checks boot/reset flag `[0x027FFC20]`, and enters the top-level overlay loop polling `[0x02027600]`:
     - `[0x02027600] == 0`: calls `FS_LoadOverlay(0, 0)` (`0x0200D2F8`), invokes `OV0` entry `0x0204E0A0`, then calls `FS_UnloadOverlay(0, 0)` (`0x0200D34C`).
     - `[0x02027600] != 0`: calls `FS_LoadOverlay(0, 1)` (`0x0200D2F8`), invokes function pointer `[0x02027604]` (`OV1` entry callback), calls `FS_UnloadOverlay(0, 1)` (`0x0200D34C`), and clears `r5 = 0`.

### Overlay Manager, Interrupts, ITCM Hot Paths & Audio Wrappers

- **SDK Overlay Manager (`ARM9`) & Scene Loader (`OV0`)**:
  - `FS_LoadOverlay(u32 proc, u32 ov_id) @ 0x0200D2F8` (ARM) and `FS_UnloadOverlay(u32 proc, u32 ov_id) @ 0x0200D34C` (ARM), both wrapping `0x0200CEE4`.
  - `LoadSceneOverlay(u16 logical_id) @ 0x0204E388` (`OV0`, Thumb): indexes `gOverlayMap` / `SceneOverlayTable @ 0x02072238` (`1,113 × 8` B: `{u32 ovt9_id, u8 bank, u8 grp, u8 sub, u8 pad}`) by logical ID (`0..1112`, omitting `OVT9[1]` Star Colosseum wireless host so subsequent `OVT9` indices shift relative to logical IDs) and maintains `4 × 10` `u16` active logical IDs in `0x02103320` (`4 × 0x14` B). When switching overlays in `slot`, unloads active entries via `0x0204E418` -> `FS_UnloadOverlay` and loads the target via `FS_LoadOverlay(0, ov_id) @ 0x0204E3F2`.
- **Interrupt & VBlank Infrastructure (`ITCM` + `DTCM` + `ARM9`)**:
  - `OS_IrqHandler @ 0x01FFA5D0` (ARM, ITCM): referenced at `[0x027E3FFC]`, masks `IE & IF` (`0x04000210`/`0x04000214`) and invokes DTCM callback slots at `0x027E0E94..0x027E0EE8` (`22` entries: default stub `0x02005498`, trampoline `0x0200549C` reading `0x020444AC`/`0x02027398`/`0x020444B4`/`0x020444B0`, setting `OS_IrqCheckFlag` at `0x027E3FF8`, and tail-calling `0x02005730`).
- **ITCM Hot-Path Helpers (`0x01FF8000..0x01FFCFC0`)**:
  - `0x01FF806C`: VBlank transfer/DMA queue enqueuer (up to `64` slots in DTCM `0x027E0008`, counter `0x027E0408`).
  - `0x01FF8AE0`: Palette animation slot updater (`[r10 + 0x50]`, `24`-byte stride).
  - `0x01FF9418`, `0x01FF9B8C` (`Sprite_GetAnimFlags`, masks `0xC0` when `[spr+0x02] != 0`), `0x01FF9D0C` (sets bit `0x08` on `[spr+0x04]`), `0x01FF9FE4`, `0x01FFA064`, `0x01FFB714`: sprite/OAM/screen-sync helpers shared across `OV0`, `OV2`, `OV6`, `OV9`.
- **Audio (`sound_data.sdat` vs `com/sound_data_dl.sdat`)**:
  - Main game (`OV0`): `sound_data.sdat` (`fid=1114`, `4,139,200` B, string `0x02071B20`, ref `0x020B4110`, initialized/driven by `0x02057298..0x02057344`, `0x0205781C`, `0x02056E20`, `0x0204E548`; contains `32` `PLAYER` channels and `52` `STRM` tracks including `STRM_BGM_OPENING`, `STRM_BGM01TITLE`, and `WAVE_V_SSR_BT_*` Star Force voices).
  - Wireless / Download Play (`OV1` + `download.srl`): `com/sound_data_dl.sdat` (`fid=1120`, `770,240` B, ref `OV1 0x02098720`), containing `7` `SEQ` tracks (`BGM_NEW01`, `BGM_WIFI`, `BGM_SKYWAV`, `BGM_FANFARE`, `BGM_CREDIT`, `BGM02FMPLANET`, `BGM_LASTBOSS`) and `SEQARC_SE`.

---

## 2. `OV0` vs `OV1` Ownership & Complete `OV2..OV1113` Map

### Primary Engine Slot (`0x0204E0A0`): `OV0` vs `OV1`

| Overlay | RAM Range | BSS End | Ownership & Verified Evidence |
| :---: | :--- | :--- | :--- |
| `OV0` | `0x0204E0A0..0x02103320` (`0x0B5280` B) | `0x021A42E0` (`0x0A0FC0` B) | **Main Rockman EXE Engine**. Initializes `r10 = 0x020747DC` (`gManagerTable`), clears `0x021033C8..0x021933C8` (`0x90000` B) and battle/object/panel pools (`0x02195700..0x021A29E0`), owns `ChipTable @ 0x02082E44`, `SceneOverlayTable @ 0x02072238`, `JT_main @ 0x02074580`, `BattleModeMain @ 0x0206C594`, and Object Pool Jump Tables (`0x02075090`, `0x0207D1FC`, `0x02084D34`, `0x020855B4`). |
| `OV1` | `0x0204E0A0..0x0209DE40` (`0x04FDA0` B) | `0x022B5F80` (`0x218140` B) | **Rockman Star Colosseum (`ロク・コロ`) Wireless / Download Play Host**. Swapped in for `OV0` by `NitroMain` when `[0x02027600] != 0`; does not use `r10` or `ChipTable`. Allocates workspace from `0x0209DE70` (`0x0204E520`, `0x0204EA30`) and references `parent_common.bin` (`0x02089F1C`), `parent_localize.bin` (`0x02089F30`), `common.bin` (`0x02089F23`), `localize.bin` (`0x02089F37`), `com/sound_data_dl.sdat` (`0x02098720`), and `/com/download.srl` (`0x020987A4`, loaded via `0x020699B0..0x020699D6`). |

### Scene Overlay Slot (`0x021A42E0`): `OV2..OV10`

All loaded via `LoadSceneOverlay(scene_idx) @ 0x0204E388` (`SceneOverlayTable @ 0x02072238` `slot=0`):

| Overlay | `scene[]` | Size (`rsz` / `bss`) | Entry / Dispatch | Role & Verified Subsystems |
| :---: | :---: | :---: | :--- | :--- |
| `OV2` | `1` | `0x002880` / `0` | `0x021A42E0` -> `0x021A4410` (`[0x021A6B40]`) | Splash/logo/fade state machine (`0x0205CBF8`, `0x0205CC28` in `OV0 JT_main[4,5]`), writes `0x020B43DC` (`[r10+0x10]`) and calls ITCM `0x01FF9FE4`/`0x01FFA064`. |
| `OV3` | `2` | `0x00A820` / `0x3C0` | `0x021A42E0` -> `0x021AEB0C` | Boot/title/save-select UI (`0x0205CC0E` in `OV0 JT_main[0]`), reads `[r10+0x00]`, calls text/font `0x02071134`, `0x0205C454`, and ARM9 transfer/card helper `0x0201F418`. |
| `OV4` | `3` | `0x0028C0` / `0` | `0x021A42E0` -> `0x021A4434` (`[0x021A6B80]`) | Transition/reset/game-over state machine (`0x0205CC3E` in `OV0 JT_main[8]`), reads `[r10+0x00]`, `[r10+0x10]`, `[r10+0x18]` (fade/inhibit) and calls ITCM `0x01FF8F3C`. |
| `OV5` | `4` | `0x000020` / `0` | `32` bytes of `0x00` | Empty placeholder overlay (`sinit` `0x021A42E0..0x021A42E4`). |
| `OV6` | `5` | `0x05EE00` / `0x3A0` | `0x021A42E0` -> `0x021A436C` (`0x022030EC`) | Large sequence/credits/BG showcase controller (`0x0205CC6E`), reads `[r10+0x00]` and `[r10+0x44]` (camera tileset), calls `0x02059B90`, `0x0205C3D4`, `0x0205A604`, ITCM `0x01FFB714`. |
| `OV7` | `6` | `0x0003C0` / `0x20` | `0x021A42E0` switch `0..8` (`[0x021A46A0]`) | Short `9`-state timer/sequence overlay (`0x0205CC86`, `0x0205CCAE`), calls `0x02061B80(0x02071CA8, 10)` and `0x02061BA0`. |
| `OV8` | `7` | `0x0CF660` / `0x40` | `0x021A42E0` -> `0x021A8D1C` (`[r5+0x08]`) | **Overworld / Field & Map Engine** (`group=1`, loaded at `0x0205CC56`, `0x0205D20A`, `0x0205D244`), reads `r10` slots `0x00..0x78` (`0x24..0x30` map scripts, OW events, transitions, warp), paired with `OV11..OV209`. |
| `OV9` | `207` | `0x10C060` / `0` | `0x021A42E0` -> `0x021CFE18` (`[r5+0x08]`) | **Battle Core (Actors, Attacks, Effects, Dimming, PAs)** (`group=2`, loaded at `0x0206C642`), paired with `OV0`'s `BattleModeMain` and pool jump tables, plus `0x022AC234..0x022B0334` chip icon cache. |
| `OV10` | `250` | `0x095580` / `0x100` | `0x021A42F0` -> `0x021AC8F0`/`0x021AC8FC` (`[r10+0x30]`), `0x021A4514` -> `0x021ACA6C` (`[0x020BCC04]`) | **Submenus / Folder Editor / Library / Warp UI** (`group=3`, loaded at `0x0205D498`, `0x0205D5FC`, `0x0205D65C`, `0x02070B94`), calls `GetChipData` (`12` times) & `GetChipArtOverlayID`, enforces `30`-chip folder check (`0x021A6BF4`), indexes rarity table `0x021ADBA8`. |

### Remaining Overlay Load Slots (`OV11..OV1113`)

`SceneOverlayTable @ 0x02072238` partitions overlays across `4` slot indices (`0..3` in `0x02103320`):
- **`0x02273980` (`OV11..OV209`, `199` overlays, `scene[8..206]`, `slot=0`, `group=1`)**: Area/map script overlays loaded by Overworld `OV8` (`0x02061D34..0x02061EEC`); every overlay starts with a `[r5,#0]` jump-table trampoline.
- **`0x02239960` (`OV212..OV218`, `7` overlays, `scene[208..214]`, `slot=0`, `group=3`)**: `32`-byte zero stubs.
- **`0x02275C40` (`OV219..OV238`, `20` overlays, `scene[228..247]`)**: Code+data stage/cutscene overlays (`0x2F20..0x486A0` B).
- **`0x022B0340..0x022BE2E0` (`OV210..211`, `OV239..503`, `267` overlays, `slot=0`)**: Sprite/asset/data overlays (`0x20..0x46A0` B).
- **`0x022C1B80..0x022E0DC0` (`OV504..586`, `83` overlays, `scene[251..333]`, `slot=1`)**: Mixed data/code screen and asset overlays.
- **`0x022E0E40..0x0233C000` (`OV587..956`, `370` overlays, `scene[334..968]`, `slot=2`)**: Map/menu/asset overlays, culminating in **`OVT9 771..956` (`0x0233C000`, `186` overlays, `logical 777..962`)** which hold **Chip Art (`0x20`-byte palette at `0x0233C000` + `0x1C0` words = `0x700` bytes of `64x56` `4bpp` tiles at `0x0233C020` + `0x20` B zero pad)**, where `OVT9 771..951` (`logical 777..957`) hold all playable chip illustrations (incl. `OVT9 950` = `SS Rockman 200`, `OVT9 951` = `Rogue 201`) and `OVT9 952` (`logical 958`) holds the blank `？？` fallback.
- **`0x0233C740..0x0233C760` (`OVT9 957..1113`, `157` overlays, `slot=3`)**: `32`-byte zero stubs (note `logical 957` `Rogue` resolves via `gOverlayMap` to `OVT9 951` and `logical 958` blank fallback resolves to `OVT9 952`).

---

## 3. OSS `ChipTable @ 0x02082E44` (`0x20` B Stride, `240` Entries)

### Accessor Functions (`OV0`)

- **`GetChipData(u16 chip_id) @ 0x0206BFD4`**: Computes `chip_id * 0x20 + 0x02082E44` and returns `ChipEntry*` in `r0`. Called `19` times in `OV0`, `9` times in `OV9`, and `12` times in `OV10`.
- **`GetChipArtOverlayID(ChipEntry* c) @ 0x0206C018`**: Loads `ldrh r0, [r0, #0x12]`. If `ov_id == 0x03BB` (`955`, chip `199`) and `TestEventFlag(0x04B0)` (`0x0206715E`, Save bitfield `0x02025B78`) returns `0`, or if `ov_id == 0x03BD` (`957`, chip `201`) and `TestEventFlag(0x04B1)` returns `0`, remaps to `0x03BE` (`958`, blank/placeholder `XX` art).
- **`GetChipFieldByte(u16 chip_id, u8 field_off) @ 0x02071064`**: Calls `GetChipData(chip_id)` and returns `ldrb r0, [r0, field_off]`.
- **`TestChipSortBit8(u16 chip_id) @ 0x0206B1C8`**: Calls `GetChipData(chip_id)` and returns `(entry[+0x0B] & 1)` (called at `0x0206B102`).

### Field-by-Field Proof (`0x20` Bytes vs EXE1 `0x1C` Bytes)

| Offset | Type | Field | Verified Runtime Proof & Value Range |
| :---: | :---: | :--- | :--- |
| `+0x00..+0x04` | `u8[5]` | `codes[5]` | Valid chip codes (`0..25` = `A..Z`, **`27` (`0x1B`) = `*` wildcard code added in OSS**, `26` unused, `0xFF` = unused slot). Read at `0x0207106C`, `0x021A6BFC`, `0x021A6D3A`. |
| `+0x05` | `u8` | `element` | `0` = Null, `1` = Elec, `2` = Fire, `3` = Aqua, `4` = Wood. Read at `0x020708AA` (`OV0`) and `0x0206926E`. |
| `+0x06` | `u8` | `em00atk_off` | Pre-multiplied `em00atk` family byte offset (`family * 4`), stored to `actor[+0x66]` at `0x02070892..0x0207089C` (`64` = Navi/dimming chips, `255` = none). |
| `+0x07` | `u8` | `subfamily` | Attack subtype / dimming index, stored to `actor[+0x61]` at `0x0207089E..0x020708A2`. |
| `+0x08` | `u8` | `rarity` | `0..4`. Read in `OV10` at `0x021A4862` (filter/comparison) and `0x021A7474` (multiplied by `0x20` to index `0x021ADBA8`). |
| `+0x09` | `u8` | `library_num` | Library index (`1..181` in OSS; `255` for Buster / PAs / `XX`). Read in `OV10` at `0x021A68D2`, `0x021A6C10`, `0x021A6D4C`, `0x021A70CA`. New OSS entries include `154` (`lib=176`), `155` (`lib=177`), `200` (`S----`, `lib=179`, `atk=100`, `fam=64, sub=52`), `199` (`F----`, `lib=180`, `atk=200`), `201` (`B----`, `lib=181`, `atk=60`, `fam=64, sub=53`). |
| `+0x0A` | `u16` | `sort_key` | Sort/order key (`0..949`, e.g. `1=48`, `4=81`, `82=22`, `110=872`, `147=883`, `148=891`, `199=894`, `200=949`, `201=895`). High byte `+0x0B` bit `0x01` is also tested by `0x0206B1C8`. |
| `+0x0C` | `u16` | `lock_on_cat` | **SS Lock-On category (not folder copy limit)**. Only `5` values (`0..4`): `0` (`197` non-lock-on chips), `1` (`12` Gun/Spreader/Arrow chips), `2` (`20` Sword/Wave/Punch/Ratton/Muramasa chips), `3` (`3` Wind chips `[40,41,42]`), `4` (`8` Bomb/Quake/Howitzer chips `[7..9,13,22..24,43]`). Read via `ldrb r1, [r0, #0xC]` at `0x02070850` and written to `[r7, #0x13]`; folder `30`-chip check runs separately in `OV10 @ 0x021A6BF4`. |
| `+0x0E` | `u16` | `attack` | Base damage (`0..9999`), read via `ldrh r1, [r0, #0xE]` at `0x020708A4` -> `[navi_stats, #0x1E]` and `0x0206926E`. PAs `238` (`500`) and `239` (`450`) are OSS-new. |
| `+0x10` | `u16` | `pad_flags` | Takes only `4` values (`0x00CC`, `0x0100`, `0x0199`, `0x5000`); no `GetChipData` caller in `OV0`, `OV9`, or `OV10` executes `ldrh` on `+0x10`. |
| `+0x12` | `u16` | `art_overlay_id` | Logical `gOverlayMap` ID (`777..958` -> `OVT9 771..952`), read by `GetChipArtOverlayID @ 0x0206C018` (`ldrh r0, [r0, #0x12]`). |
| `+0x14` | `u32` | `icon_tiles_ptr` | Pointer into `0x022AC234..0x022B02B4` (`0x80` B stride per chip; shared `0x022B0234` for Navis `148..201` and `0x022B02B4` for PAs `202..239`), read at `0x02067B9A` and `0x02067C7C` (`0x80` B copied via `0x0205CF30` to `0x021008D4 + slot*0x80`). |
| `+0x18` | `u32` | `art_tiles_ptr` | Pointer `0x0233C020` (inside `OVT9 771..952`), copied `0x1C0` 32-bit words (`7 << 6` words = `0x700` B = `56` `4bpp` tiles) to VRAM `0x06212F00` (`0x02067918`, `0x021A57C6`), `0x06207000` (`OV10 @ 0x021A9D58`), or `0x02070C44`. |
| `+0x1C` | `u32` | `art_pal_ptr` | Pointer `0x0233C000` (inside `OV771..956`), copied `0x20` (`32`) bytes to palette shadow `0x020B83A0` (`0x02067928`) or `0x020B8240` (`OV10 @ 0x021A9D62`). |

---

## 4. OSS `ProgramAdvanceTable` (`OV9 @ 0x021D0730`) & PA Dispatch

### Structure & Structural Differences vs EXE1 (`0x0807C910`)

- **Pointer Table (`0x021D0088` in `OV9`)**: `[PA_3ChipTable = 0x021D0730, PA_4ChipTable = 0x021D0884, PA_5ChipTable = 0x021D0C28]`.
- **Tuple Layout (`PA3` / `PA4` / `PA5`)**: Preserves EXE1's byte layout — `(u8 id, u8 code)` pairs come first with the **trailing `u16 pa_id` at the end of each tuple** (`0xFF` terminates each table), relocated from GBA ROM `0x0807C910` into `OV9 @ 0x021D0088`:
  - `PA3`: `[3 × {u8 id, u8 code}] + [u16 pa_id]` (`8` B stride)
  - `PA4`: `[4 × {u8 id, u8 code}] + [u16 pa_id]` (`10` B stride)
  - `PA5`: `[5 × {u8 id, u8 code}] + [u16 pa_id]` (`12` B stride)
- **Scan Logic (`PA_ScanWindow @ 0x021A4E50` -> `PA_Matcher @ 0x021A4DF0`, called at `0x021A49F6`)**:
  - Reads `gBattleState` via `[0x02102F74]` (`+0x19` `chip_cursor`, `+0x78` chip IDs, `+0x7E` chip codes), copies pairs into `BattleNaviStats+0x60`, and scans window lengths `5 -> 4 -> 3` left-to-right identically to EXE1 (`0x0807C7B0`).

### Complete PA Table Summary (`169` Total Recipes vs `82` in EXE1)

| Table | Address Range | Stride | Entries | Breakdown & OSS Additions vs EXE1 |
| :--- | :--- | :---: | :---: | :--- |
| `PA_3ChipTable` | `0x021D0730..0x021D0880` | `8` B | **`42`** | All `41` EXE1 3-chip recipes (`202..211` ×3, `222..225` ×1, `232` ×1, `235` ×3, `236` ×3) **plus `1` new `GtsShoot` (`235`) recipe with `GutsMan *`** (`[(34,6), (31,6), (163,27)]`). `LifeSavr` (`236`) recipes use `Barrier *` (`147, 27`). |
| `PA_4ChipTable` | `0x021D0884..0x021D0C26` | `10` B | **`93`** | `PwrCanon` (`230` ×5, adding `*`-code variants on `Shotgun`/`CrossGun` and code `L` on `Spreader`/`M-Cannon`), `HvyStamp` (`231` ×1), `BloodSuk` (`233` ×1), `Storm` (`234` ×1), `2xHero` (`237` ×3), **`8` 4-chip recipes for every Omega PA `212..221` (`80` entries)**, and **`2` new OSS PAs**: `238` (`Barrier[147] * + FtrSword[30] S + Chip[110] S + Chip[200] S`, `500` dmg, `DimJT[57]`) and `239` (`FtrSword[30] B + KngtSwrd[32] B + HeroSwrd[33] B + Chip[201] B`, `450` dmg, `DimJT[58]`). |
| `PA_5ChipTable` | `0x021D0C28..0x021D0DC0` | `12` B | **`34`** | Identical `34` 5-chip recipes to EXE1 (`212..221` ×1, `226..229` ×6). |

### PA Execution Tables (`OV9`)

- **`PA_ZetaOmegaTimers @ 0x021D1F28`**: `20 × 4` B (`{u16 spawned_chip_id, u16 duration_frames}`), read at `0x021B4D58..0x021B4D66` (writes `spawned_chip_id` to `navi_stats[+0x05]` and duration to `navi_stats[+0x20]`): `202..211` (`Z-*`) = `300`f (`0x012C`), `212..221` (`O-*`) = `600`f (`0x0258`).
- **`em00atk[15]` & `em00atk[20]` (`0x021D0568` in `OV9`)**:
  - `em00atk[15] @ 0x021A746D`: handles Zeta/Omega infinite-fire PA timer state (`[obj+0x1C]`, `[obj+0x60]`).
  - `em00atk[20] @ 0x021A75D5`: dispatches Beta/Sigma burst states through `0x021D05C8` (`6` entries: `0x021A7665`, `0x021A7681`, `0x021A76E9`, `0x021A770D`, `0x021A7725`, `0x021A7741`), invoking `0x021A7750` (computes `[obj+0x60]` / `[obj+0x62]` * 3), `0x021A7764` (`bl 0x0205F34E`, `bl 0x0206C068`), and `0x021D05E8` (`8`-byte offset table indexed by `timer & 7` at `0x021A769C`) rather than EXE1's static `0x08082710` array.

---

## 5. `OV9` Battle Core Dispatch, State Structs & Object Pools

### `gManagerTable` (`r10 = 0x020747DC` in `OV0`) vs EXE1 (`0x0800046C`)

`r10` retains the exact 32-slot layout of EXE1 (`[r10 + 0x00..0x7C]`), relocated from GBA EWRAM `0x0200xxxx` into DS WRAM (`ARM9` BSS `0x02024B20..0x02024C00` and `OV0` BSS `0x020B42B4..0x020FBF20`):

| `[r10 + off]` | OSS WRAM Addr | EXE1 Counterpart | Verified Role / Notes |
| :---: | :--- | :--- | :--- |
| `+0x00` | `0x020B42B4` | `0x02006CB8` | Top-level game mode manager (`JT_main @ 0x02074580`) |
| `+0x04` | `0x020B43C0` | `0x020065F0` | `gInputState` |
| `+0x08` | `0x02024B20` | `0x02000210` | `gPlayerState` (inside Save Buffer in `ARM9` BSS; Event Flags at `0x02025B78`) |
| `+0x0C` | `0x020B42BC` | `0x02003710` | `gBattleState` (mirrored into `[0x02102F74]` by `0x0205E720` for battle/PA routines) |
| `+0x10` | `0x020B43DC` | `0x02007510` | `DISPCNT` / BG control shadow (used by `OV2`, `OV4`, `OV8`, `OV9`, `OV10`) |
| `+0x14` | `0x020B7F00` | `0x02004950` | Camera state (`OV8`) |
| `+0x18` | `0x020B440C` | `0x02006CB0` | Screen fade / reset inhibit (`OV4`, `OV8`, `OV9`, `OV10`) |
| `+0x1C` | `0x020BAF1C` | `0x020048D0` | Battle HUD / palette shadow |
| `+0x20` | `0x020B7A60` | `0x020075F0` | `gBattleNaviStats` (`OV9`) |
| `+0x24` | `0x020BB644` | `0x02004940` | Map script dispatcher state (`OV8`) |
| `+0x28` | `0x020BB654` | `0x020070A0` | Overworld map event script state (`OV8`) |
| `+0x2C` | `0x020B9B68` | `0x02004BB0` | Overworld map/transition controller (`OV8`, `OV10`) |
| `+0x30` | `0x020B43A0` | `0x020048B8` | Warp target controller (`OV8`, `OV10`) |
| `+0x34` | `0x020B43F8` | `0x02007590` | Screen effect state |
| `+0x38` | `0x020B4404` | `0x0200C1B0` | Window register shadow |
| `+0x3C` | `0x020B8210` | `0x02004900` | Alpha / blend shadow |
| `+0x40` | `0x020B9B80` | `0x020074D8` | Overworld status/warning controller (`OV9`, `OV10`) |
| `+0x44` | `0x020BAF48` | `0x02009A50` | Camera tileset/map controller (`OV6`) |
| `+0x48` | `0x020B43BC` | `0x02006350` | Dialogue / text script controller (`OV0` frame-counter hook `0x0205C920`, `OV10`) |
| `+0x4C` | `0x020B4350` | `0x02004BD0` | `gDimController` (`DimController[2]`, active + suspended cut-in stack) |
| `+0x50` | `0x020B8444` | `0x020064A0` | Palette/transfer animation slots (stride `24` B, ITCM `0x01FF8AE0`) |
| `+0x54` | `0x020FBF14` | `0x02007DE0` | `gBgTilemapBuffers` (`u16[4][0x800]` BG0..BG3 tilemap shadow buffers; indexed by `bg << 12`) |
| `+0x58` / `+0x5C` | `0x020BB048` / `0x020BB050` | `0x02004710` / `0x03000000` | Palette animation / scratch (`OV8`) |
| `+0x60` / `+0x64` | `0x020BB68C` / `0x020BB6A0` | `0x020074C8` / `0x02009A80` | Sub-UI sprite / screen transition controllers (`OV8`, `OV9`, `OV10`) |
| `+0x68` | `0x020BB718` | `0x020065D0` | Font / glyph render state (`OV10`) |
| `+0x6C` | `0x020BB6C0` | `0x0200ACF0` | Cutscene / event sequence state (`OV0 0x02070BE0`, `OV10`) |
| `+0x70` | `0x02024B9C` | `0x02006610` | Submenu/Save state (swapped into `[0x02102F74]` by `0x0205E88C`; read by `OV10`) |
| `+0x74` | `0x020BBA0C` | `0x020062E0` | Title / Jack-in / secondary state (`0x0205E89E`) |
| `+0x78` / `+0x7C` | `0x0205DFE5` / `0x0205DFE9` | `0x020003D0` / `0x02006ED0` | Thumb helper stubs (`0x0205DFE4` empty return; `0x0205DFE8` copies `[r5+0x10]` vector to `[r5+0x2C..+0x34]`) |

### Battle Dispatch & Object Pool Split (`OV0` + `OV9`)

- **`BattleModeMain @ 0x0206C594` (`OV0`, `JT_main[2]`)**: sets `[gBattleState+0x1F] = 1`, binds `gBattleState` into `[0x02102F74]`, dispatches `gBattleState[+0x00]` through `gBattleModeJumpTable @ 0x02085310` (`OV0`), handles Custom/Pause (`0x0206A4F4`), flushes OAM via ITCM `0x01FF9CBC`/`0x01FF9D04`, and ticks all Object Pools via `0x02065980`, `0x0206D948`, `0x02069448`, and `0x0205FC58`.
- **Object Pool & Jump Table Architecture**:
  - Pool jump tables reside in `OV0`, while entity implementations execute out of `OV9` (`0x021A42E0`) once `OV0 0x0206C642` loads `scene[207]` (`OV9`):
    - `gActorJumpTable @ 0x020855B4` (`173` entries vs `83` in EXE1): `[0]=0x0206DBC9` (`Act00_MegaMan` in `OV0`, dispatching `0x020857AC`), `[1..]=0x021B80E1..` in `OV9` (updated by `0x0206D948 -> 0x0206DA1C`).
    - `gAttackJumpTable @ 0x0207D1FC` (`98` entries vs `92` in EXE1): `[0]=0x021A8521..` in `OV9`/`OV8` (updated by `0x02069448 -> 0x020694C4`).
    - `gEffectJumpTable @ 0x02075090` (`101` entries vs `76` in EXE1): `[0]=0x021A42E1..` (`Fx00` in `OV9`, updated by `0x0205FC58 -> 0x0205FCD4`).
    - `gMapNpcJumpTable @ 0x02084D34` (`80` entries): `[0]=0x0206BBD9` in `OV0` (updated by `0x0206BBC2`).
  - `OV9`-resident Battle Sub-Jump Tables:
    - `em00atkJumpTable @ 0x021D0568` (`30` entries, `[0]=0x021A7211`, dispatched by `0x021A720C`).
    - `gDimmingChipJumpTable @ 0x021D1DC8` (`65` entries vs `52` in EXE1, `[0]=0x021B3C15`, `[57]=0x021B4741`, `[58]=0x021B4769`, dispatched by `0x021B3C10`).
    - `OV9` internal Attack/Effect/Enemy tables `0x021D231C` (`104` entries), `0x021D4504` (`68` entries), plus `35` actor/virus state jump tables spanning `0x021D062C..0x021D49B8`.
- **Pool Buffers & Shared Battle Anchors (`OV0` `.bss`)**:
  - `0x021033C8..0x021933C8`: `0x90000`-byte bulk engine workspace cleared at `OV0` init (`0x0204E44C` -> `0x020031D1`).
  - `0x02195700`, `0x021957C4`, `0x021957EC`, `0x02199828`, `0x0219D8A0`, `0x0219F590`, `0x021A12B4` (`0x172C` B stride @ `0x0205C312`), `0x021A29E0`: pool/panel/collision structures initialized at `OV0` entry (`0x0204E0A0..0x0204E0F4` via `0x02059A88`, `0x02059C64`, `0x0205A188`, `0x0205B144`, `0x0205B614`).
  - `0x02102F74`: active `gBattleState*` / `SubmenuState*` slot pointer switched between `[r10+0x0C]` (`0x020B42BC`) and `[r10+0x70]` (`0x02024B9C`) via `0x0205E720` and `0x0205E88C`.
  - `0x021A410C`: byte flag cleared at `0x0205C6F8`.
  - `0x02074EEC` (`OV0`): `ColAttr[10]` masks (`0x000288A0`, `0x00028850`), mirrored in `OV9` enemy/hit checks (`0x021B8240`, `0x021B8DA4`, `0x021B9930`, `0x021B9E54`, `0x021BA714`, `0x021BB7A0`).
  - `GetPositiveSignedRNG @ 0x0205FB38` (`OV0`): preserves EXE1's exact PRNG step `s = (((s << 1) | (s >> 31)) + 1) ^ 0x873CA9E5` and seed `0xA338244F` (`0x0205FB4C`).

---

## 6. NitroFS Archives & `com/download.srl`

All `.bin` archives use a NitroFS container table of `{u32 offset, u32 size | (lz11_flag << 31)}` descriptors (`count = first_off // 8`):

| NitroFS File | FID | Raw Size | Entries | Format & Role |
| :--- | :---: | :---: | :---: | :--- |
| `com/download.srl` | `1118` | `1,598,152` B | — | Standalone NDS multiboot ROM (`title='roccol'`, `code=NTRJ`, `ARM9=0x15A57C` B at `0x02000000`, `entry=0x02000850`, `NitroMain=0x02000C0D`, `ARM7=0x27130` B, `0` overlays). Streamed via DS Download Play by `OV1` (`0x020699B0`, `0x020987A4`) for client consoles playing **Rockman Star Colosseum (`ロク・コロ`)**. |
| `com/parent_common.bin` | `1119` | `28,920` B | `17` | Shared graphics/palettes/tilemaps (`!jbO` at `[3,9,11,14,15]`, raw tile/palette data at `[0..2,4..8,10,12,13]`, empty `[16]`) sent by `OV1` (`0x02089F1C`, ref `0x0209AAF0`) to Download Play child consoles. |
| `jpn/parent_localize.bin` | `1122` | `29,678` B | `11` | Localized text & font bank (`4` UTF-16LE ` GSM` tables `[0..3]`, `3` `!jbO` `[4..6]`, raw font/tiles `[7..9]`, empty `[10]`) sent by `OV1` (`0x02089F30`, ref `0x0209AAF4`) to Download Play child consoles. |
| `com/common.bin` | `1117` | `395,556` B | `171` | Full multi-card / host Star Colosseum sprite & UI graphics archive (`5` palette/header blobs `[0..4]`, `166` `!jbO` sprite/object containers) referenced by `OV1` (`0x02089F23`). |
| `jpn/localize.bin` | `1121` | `27,106` B | `15` | Full multi-card / host Star Colosseum UTF-16LE ` GSM` text archive (`13` ` GSM` banks `[0..12]` with `0xE100`/`0xE101` control tags covering wireless status, Rockman Star Colosseum intro, EXE/Blues/Ryusei team mode rules, stage tips, and Forte/50-match messages; `1` `!jbO` at `[13]`, empty `[14]`) referenced by `OV1` (`0x02089F37`). |
