# Rockman EXE Operate Shooting Star (`B6XJ`) — Asset Extraction Map

Reference reverse-engineering map for *Rockman EXE Operate Shooting Star* (`B6XJ`, JP, `16,777,216` B Nitro ROM). All offsets, layouts, and loaders below were verified directly against `ARM9`, `ITCM`, `OV0`, `OV1`, `OV9`, `OV10`, `OV506`, `OV507`, `OV512`, `OV583`, and asset overlays using `scripts/oss_re.py`.

---

## 1. Nitro ROM Layout, Overlay Dispatch, & All 22 `OV9` RAM Slots

### Base Binary & NitroFS Summary
- **Header**: title `'ROCKMAN.EXE'`, game code `B6XJ`, maker `08`, rev `0`, size `16,777,216` B (`0x1000000`).
- **ARM9**: `file_off=0x4000`, `raw=0x1E784`, BLZ-decompressed `0x2D504`, `static=0x27600`, `ram=0x02000000`, `entry=0x02000800`, SDK `0x04027539`.
  - `Autoload[0]` (ITCM): `vma=0x01FF8000`, `size=0x4FC0`, `bss=0x2420` (holds battle/sprite DMA helpers and `SpritePointersList` at `0x01FFC374`).
  - `Autoload[1]` (DTCM): `vma=0x027E0000`, `size=0xF20`, `bss=0x1A0`.
- **ARM7**: `file_off=0x5A1000`, `size=0x27130`, `ram=0x02380000`, `entry=0x02380000`.
- **`OV9`**: `1,114` overlays (`0..1113`; `1,024` BLZ-compressed), `OV7`: `0`.
- **Named NitroFS Files (`fid 1114..1122`)**:

| `fid` | Path | ROM Offset | Size (B) | Hex Size | Role |
| :---: | :--- | :--- | ---: | :--- | :--- |
| `1114` | `sound_data.sdat` | `0x005CB200` | `4,139,200` | `0x3F28C0` | Main game SDAT (BGM, SFX, EXE/SSR voices, title STRMs) |
| `1115` | `com/banner.char` | `0x00C67E00` | `512` | `0x0200` | DS banner `4bpp` icon tiles (`4x4` `8x8` tiles = `32x32`) |
| `1116` | `com/banner.plt` | `0x00C68000` | `32` | `0x0020` | DS banner `16`-color BGR555 palette |
| `1117` | `com/common.bin` | `0x009C4E00` | `395,556` | `0x60924` | Star Colosseum / wireless mode shared asset container (`171` entries) |
| `1118` | `com/download.srl` | `0x00A25800` | `1,598,152` | `0x1862C8` | DS Download Play child binary (`13` `!jbO`, `2` `'MSG '`) |
| `1119` | `com/parent_common.bin` | `0x009BDC00` | `28,920` | `0x70F8` | Download Play host shared asset container (`17` entries) |
| `1120` | `com/sound_data_dl.sdat` | `0x00BABC00` | `770,240` | `0xBC0C0` | Star Colosseum / Download Play SDAT (`7` SEQ, `52` SE) |
| `1121` | `jpn/localize.bin` | `0x00C6F600` | `27,106` | `0x69E2` | Localized text + UI sprite container (`15` entries: `13` `'MSG '`, `1` `!jbO`) |
| `1122` | `jpn/parent_localize.bin` | `0x00C68200` | `29,678` | `0x73EE` | Download Play host localized text + `!jbO` (`11` entries: `4` `'MSG '`, `3` `!jbO`) |

### Logical Overlay Mapping (`gOverlayMap @ OV0 0x02072238`)
Game loaders in `OV0`, `OV9`, and `ITCM` do **not** pass raw `OVT9` IDs to `FS_LoadOverlay`. Instead, `LoadOvl` (`OV0 0x0204E388`) indexes **`gOverlayMap`** (`OV0 0x02072238..0x020744FF`, `1,113` × `8`-byte records `{ u32 ovt9_id, u8 bank, u8 grp, u8 sub, u8 pad }`) by **logical overlay ID (`0..1112`)**:
- `grp` (`0..3`) selects a `20`-byte slot group inside the active overlay tracker (`0x02103320`, up to `10` `u16` logical IDs per group indexed by `sub` `0..9`).
- When switching `bank` within a `grp`, `LoadOvl` unloads all active overlays in that `grp` via `UnloadOvl` (`OV0 0x0204E418` -> `FS_UnloadOverlay 0x0200D34C`).
- It then loads `[entry+0x00]` (`ovt9_id`) via `FS_LoadOverlay` (`0x0200D2F8`) and caches `logical_id` at `0x02103320 + grp*20 + sub*2`.
- **`OVT9 1`** (`0x0204E0A0`, `0x4FDA0` B, `bss=0x218140`) is the sole `OV9` overlay absent from `gOverlayMap`; it implements the Star Colosseum wireless/Download Play subsystem and directly reads `com/common.bin` and `jpn/localize.bin`.

### Complete 22 `OV9` RAM Load Slots (`1,114` Overlays)

| Slot | RAM Base | Count | `OVT9` Range | Logical ID Range | `(bank, grp, sub)` | Dec Size Range | Format / Classification | Verified Subsystem & Primary Loaders |
| :---: | :--- | :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `0x0204E0A0` | `2` | `0..1` | `0` (`1` omitted) | `(0, 0, 0)` | `0x4FDA0..0xB5280` | `code:thumb` | `OV0`: core game engine (`bss=0xA0FC0`); `OV1`: Star Colosseum wireless/Download Play mode (`bss=0x218140`, embeds `2` `!jbO`) |
| `2` | `0x021A42E0` | `9` | `2..10` | `1..7, 207, 250` | `(0..3, 0, 0)` | `0x20..0x10C060` | `8 code:thumb`, `1` empty (`OV5`) | Major mode/engine overlays: `OV2..7` (`bank=0`, menu/title/minigame, `OV3`/`OV6` embed `!jbO`), `OV8` (`bank=1`, `0xCF660` overworld + `61` sprites), `OV9` (`bank=2`, `0x10C060` battle engine + `140` sprites + `ChipIcons` + `CustomPicOK`/`ADD`), `OV10` (`bank=3`, `0x95580` credits/cutscene/chip viewer) |
| `3` | `0x02239960` | `7` | `212..218` | `208..214` | `(3, 0, 1)` | `0x20` | Zero-filled `32`-B stubs | Unused/reserved slot companion for `bank=3` (`OV10`) |
| `4` | `0x02273980` | `199` | `11..209` | `8..206` | `(1, 0, 1)` | `0x80..0x22C0` | `184 code:thumb`, `15` data (`174..187, 207`) | Battle enemy/boss/chip-attack AI & map-entity scripts; dispatched via `186` trampolines at `OV0 0x02061D24..0x02063F88` and `OV0 0x020761E8..0x02076580` |
| `5` | `0x02275C40` | `20` | `219..238` | `228..247` | `(1, 0, 2)` | `0x2F20..0x486A0` | `code:thumb` + inline data | Area/dungeon room logic, event scripts, and inline GBA-format sprites (`12` `ITCM` sprites in `OV220/226/230/237/238`, referenced by `OV0`/`OV9 0x021CFE28..`) |
| `6` | `0x022B0340` | `2` | `210..211` | `248..249` | `(2, 0, 1)` | `0x2940..0x46A0` | `data` (4bpp tiles/palettes) | Battle HUD and Custom (`OV210`, `OV0 0x0206C652`). A separate image `OV211` is loaded by `OV9 0x021A51A2` |
| `7` | `0x022B49E0` | `8` | `239..246` | `747..754` | `(2, 0, 2)` | `0x5A0..0x920` | `7 data`, `1` mixed | Stage field tilesets (`4bpp` panels/tiles); mapped via `OV0 0x02082BF4` (`18` entries) & `StageFieldTiles` (`OV0 0x02082B1C`), loaded by `OV0 0x0206B2F8` |
| `8` | `0x022B5300` | `18` | `482..499` | `755..772` | `(2, 0, 3)` | `0x6C0..0xA00` | `data` (BG pal+tiles+LZ map) | Battle BG descriptor/asset bundles; mapped via `OV0 0x0207C544` (`BgBattleTable`) and `0x0207C61C` |
| `9` | `0x022B5D00` | `4` | `500..503` | `773..776` | `(2, 0, 4)` | `0x340..0x900` | `2 data`, `2 code/data` | Battle stage/HUD companion tables loaded directly by `OV0 0x02069534, 0x02069A0C, 0x02069D3C, 0x02069E8C` |
| `10` | `0x022BE2E0` | `235` | `247..481` | `412..646` | `(1, 0, 3)` | `0x40..0x38A0` | `data` (`207` text archives + `28` padding/misc) | EXE1-style `u16` offset text archives for world/internet maps (`OV0 0x02075584..0x020755E0`, loader `0x02060360`); `OV481` (`lid=646`) holds ClockMan dungeon text (`area 0x44..0x4F`) |
| `11` | `0x022C1B80` | `5` | `504..508` | `251..255` | `(0, 1, 0)` | `0x20..0x46A0` | `1` empty (`504`), `4 code:thumb` | DS dual-screen / PET / subscreen controllers (`OV505..508`, `bss!=0`); `OV506`/`OV507` embed `!jbO` (`0x22C39C8`, `0x22C4760`, `0x22C4DFC`), dispatched by `OV0 0x0205CCF4..0x0205CD3C` |
| `12` | `0x022C84E0` | `75` | `509..583` | `259..333` | `(0, 1, 1)` | `0x40..0x188E0` | `73 data`, `1 !jbO` (`OV512`), `1 code:arm` (`OV583`) | DS subscreen/overworld area map tilemaps, palettes (`OV513/514`), UI `!jbO` sprites (`OV512`: `94`-frame `4bpp` + `4`-frame `8bpp`), & `OV583` ARM map/tile unpacker (`0x022C900C`/`0x022C97F8`) |
| `13` | `0x022E0DC0` | `3` | `584..586` | `256..258` | `(0, 1, 2)` | `0x60..0x80` | `code:thumb` | Subscreen thunk callers into Slot 12 (`OV584` calls `OV583 @ 0x022C97F8`, invoked by `OV0 0x0205CABE..0x0205CB06`) |
| `14` | `0x022E0E40` | `14` | `587..600` | `334..347` | `(0, 2, 0)` | `0x20..0x47BE0` | `5 data` (`587..591`), `8 code/tbl`, `1` empty (`600`) | Bottom-screen Sub-BG (`0x06204020`) & area/OSS battle-BG sets: `OV587..591` hold 3-plane `LZ10` tiles + RGB555 pal/map; `OV592..599` dispatched via `OV0 0x0208532C` (`OV598` = `0x47BE0` B) |
| `15` | `0x02328A20` | `64` | `601..664` | `348..411` | `(0, 2, 1)` | `0x500..0xA20` | GBA-repacked `1`-anim `4bpp` sprites | Character dialogue portraits (`PortraitPointers = spr[325 + P]` in `ITCM 0x01FFCD9C`): `OV601..652` = `53` EXE1 portraits (`OV646` shared twice at `spr[370,371]`); `OV653..664` = `12` OSS portraits |
| `16` | `0x02329440` | `2` | `665..666` | `967..968` | `(0, 2, 2)` | `0x180` | `code:thumb` | Small actor state/scroll helpers |
| `17` | `0x023295C0` | `2` | `667..668` | `963..964` | `(0, 2, 3)` | `0xFE0..0x2DA0` | `code:thumb` (`bss=0x7C40`/`0x4C0`) | Subscreen/VRAM transfer helpers loaded by `OV0 0x0205983C`/`0x0205984C` |
| `18` | `0x02333FA0` | `2` | `669..670` | `965..966` | `(0, 2, 4)` | `0x220` | `code:thumb` | Conditional `>= 0x80` state/area helpers (`OV0 0x0205E88C` + `0x02334010` table) |
| `19` | `0x023341C0` | `100` | `671..770` | `647..746` | `(0, 2, 5)` | `0x100..0x7E40` | `LZ10`-compressed GBA sprites | `100` `LZ10` multi-animation character, virus, Navi, and FX sprites (`ITCM 0x01FFC374`), incl. MegaMan (`OV671`), `OV754..770` (`17` multi-anim actor/boss sheets) |
| `20` | `0x0233C000` | `186` | `771..956` | `777..962` | `(0, 2, 6)` | `0x20..0x740` | `182` chip-art payloads + `4` stubs (`953..956`) | BattleChip card artwork overlays (`0x740` B each): `OVT9 771..951` = real chips (`logical 777..957`), `OVT9 952` (`logical 958`) = `？？` fallback/blank |
| `21` | `0x0233C740` | `13` | `957..969` | `215..227` | `(0, 3, 0)` | `0x20` | Zero-filled `32`-B stubs | Unused/reserved slots for `bank=0, grp=3` |
| `22` | `0x0233C760` | `144` | `970..1113` | `969..1112` | `(0, 3, 1)` | `0x20` | Zero-filled `32`-B stubs | Unused/reserved padding slots up to `OVT9 1113` |

### Shooting Star MegaMan, ClockMan, & Rogue Asset Locations
- **BattleChips (`ChipTable @ OV0 0x02082E44` -> `gOverlayMap`)**:
  - `chip[154..156]` (`ClockMan` / `ClockMan V2` / `ClockMan V3`, `lib 176..178`, code `C`, atk `120/140/160`): **`logical 910..912` -> `OVT9 904..906`**; shares Navi `ChipIcon` (`OV9 0x022B0234`).
  - `chip[199]` (`Forte` / `フォルテ`, `lib 180`, code `F`, atk `200`): **`logical 955` -> `OVT9 949`** (gated by event flag `0x4B0` in `OV0 0x0206C018`).
  - `chip[200]` (`SS Rockman` / `ＳＳロックマン`, `lib 179`, code `S`, atk `100`): **`logical 956` -> `OVT9 950`**.
  - `chip[201]` (`Burai` / `Rogue` / `ブライ`, `lib 181`, code `B`, atk `60`): **`logical 957` -> `OVT9 951`** (gated by event flag `0x4B1` in `OV0 0x0206C018`).
  - `chip[238]` (`Double Rockman` / `ダブルロックマン`, atk `500`) & `chip[239]` (`Double Hero 2` / `ダブルヒーロー2`, atk `450`): Program Advances using placeholder art `logical 958` -> `OVT9 952`.
- **Scenario Text & New Portraits**:
  - `OV0 0x0206039C..0x020603B8` intercepts areas `0x44 <= area < 0x50` and loads **`OV481` (`logical 646`, `Slot 10`)**, which contains `24` dialogue strings referencing `クロックマン` (`4` occurrences) and portrait IDs `0x26` (`MegaMan`), **`0x39` (`spr[382]` -> `OV657`, `42` tiles)**, and **`0x3D` (`spr[386]` -> `OV661`, `59` tiles)**.
  - **`OV653..664`** (`spr[378..389]` in `ITCM 0x01FFC374`) add `12` OSS portraits on top of EXE1's `53` portraits (`OV601..652`), with `0x35..0x39` and `0x3D` referenced in `OV259`, `OV281`, `OV307`, `OV318`, `OV334`, and `OV481`.
- **Battle / Sprite / Subscreen & Audio**:
  - `OV754..770` (`Slot 19`, `17` multi-animation `LZ10` sheets at `spr[2, 17, 34, 36, 42, 58, 70..72, 81, 89..91, 97..99, 106]`) and `OV9 @ 0x021CBB40..0x021CC634` (`spr[97..99]` = `OV767..769`, `spr[106]` = `OV770`, plus `0x51, 0x5B`) handle new/expanded OSS battle animations.
  - `OV0 0x0208532C[24]` maps OSS area `0x90` to **`OV598`** (`0x47BE0` B, `Slot 14`).
  - `OV1` + `jpn/localize.bin[7]` (`エグゼロックマン` / `ブルース` / `流星ロックマン`) + `com/common.bin` + `com/download.srl` drive the Star Colosseum wireless mode.
  - `sound_data.sdat` adds `30` `BANK_V_SSR_*` voice banks (`74..103`, `SEQARC_SE 500..529`) and `BANK_V_DB_TITLE_1..3` (`104..106`, `SEQARC_SE 550..552`); `com/sound_data_dl.sdat` includes Star Force-origin BGM/SFX (`BGM_SKYWAV`, `BGM02FMPLANET`, `BGM_LASTBOSS`, `SE1039FLR_UP`, `SE1363VC_SU_DIE`).

---

## 2. NitroFS Archive Containers

Verified in **`OV1 @ 0x0205B89C..0x0205BA80`**: containers have **no count prefix**; the directory table begins directly at offset `0x00` with `count = first_off // 8` entries (`8` B/entry):

| Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x00` | `u32` | `offset` | Byte offset from container start (`first_off == count * 8`) |
| `+0x04` | `u32` | `flags_and_size` | `bit 31` (`0x80000000`) = Nitro `LZ11` (`0x11`) compressed (`OV1 @ 0x0205BA36: lsr r0, r0, #31`); bits `0..30` = decompressed byte length (allocated before `0x0205BCB4` decompression; `0` marks trailing EOF sentinel entry) |

| Archive | Total Entries | Sentinel | `!jbO` | `'MSG '` | Other 4CC / Raw Blocks |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `com/common.bin` | `171` | `[170]` (`0` B) | `72` | `0` | `6` `NRSF`, `6` `XIPF`, `6` `TLCF`, `6` `LLCF`, `12` ` AXP`, `17` ` ALC`, `6` `SPDF`, `2` ` GBF`, `37` raw palette/tile/table blobs (`[0..4]`, `[127..168]`) |
| `jpn/localize.bin` | `15` | `[14]` (`0` B) | `1` (`[13]`) | `13` (`[0..12]`) | `0` |
| `com/parent_common.bin` | `17` | `[16]` (`0` B) | `5` | `0` | `11` raw palettes/tiles/tables |
| `jpn/parent_localize.bin` | `11` | `[10]` (`0` B) | `3` (`[4..6]`) | `4` (`[0..3]`) | `3` raw (`[7]` `0x200` B, `[8]` `0xA280` B, `[9]` `0x600` B) |

> **4CC endianness note**: All 32-bit tags in containers use little-endian reversed ASCII (`!jbO` = `"Obj!"`, ` GSM` = `"MSG "`, `NRSF` = `"FSRN"` screen/tilemap with `0x11` LZ11, `XIPF` = `"FPIX"` pixel/tiles, `TLCF` = `"FCLT"` RGB555 color palettes, `LLCF` = `"FCLL"` cell layouts, ` AXP` = `"PXA "` pixel anim, ` ALC` = `"CLA "` cell anim, `SPDF` = `"FDPS"` particle/disp descriptor, ` GBF` = `"FBG "` background bundle).

---

## 3. Sprite & Sub-Screen Graphic Formats

### A. DS `!jbO` Sprite Container (`0x4F626A21`)
Used throughout `com/common.bin` (`72`), `jpn/localize.bin[13]`, `com/parent_common.bin` (`5`), `jpn/parent_localize.bin` (`3`), `OV512` (`2` concatenated blocks: `0x0000` `4bpp` + `0x7B24` `8bpp`), and embedded inside `OV1`/`OV3`/`OV6`/`OV506`/`OV507`/`com/download.srl`. Verified against `OV1 @ 0x020568F0..0x02056C20` and `0x02057744`:

1. **Header (`24` B at `+0x00`)**:
   - `+0x00` (`u32`): `magic = 0x4F626A21` (`b'!jbO'`)
   - `+0x04` (`u32`): `flags` (observed `0x00000101`, `0x00010101`, `0x00030101`)
   - `+0x08` (`u32`): `tiles_off` (`0x18`)
   - `+0x0C` (`u32`): `pals_off`
   - `+0x10` (`u32`): `anims_off`
   - `+0x14` (`u32`): `layouts_off`
2. **Tiles Block (`+tiles_off`)**:
   - `+0x00` (`u16`): `max_frame_tiles`, `+0x02` (`u16`): `tot_tiles`, `+0x04` (`u32`): `tbl_sz` (`8 + frame_count * 4`)
   - `+0x08`: `frame_count` × `{ u16 frame_tile_count, u16 first_tile_index }`
   - `+tbl_sz`: `tot_tiles * (32 if 4bpp else 64)` bytes of linear DS OBJ tile data.
3. **Palette Block (`+pals_off`)**:
   - `+0x00` (`u16`): `pfmt` (`5` = `4bpp` `16`-color, `32` B/pal; `6` = `8bpp` `256`-color, `512` B/pal), `+0x02` (`u16`): `pal_count`
   - `+0x04`: `pal_count` × BGR555 palette blocks.
4. **Animation Table (`+anims_off`)**:
   - `u32 anim_count` followed by `u32 anim_off[anim_count]` relative to `+anims_off`. Each animation consists of `4`-byte step records `{ u16 frame_idx, u8 duration, u8 flags }`.
5. **OAM Layout Table (`+layouts_off`)**:
   - `u32 layout_count` (`== frame_count`) followed by `u32 lay_off[layout_count]` relative to `+layouts_off`. Each frame layout is a sequence of `8`-byte OAM parts terminated when `is_last != 0` (`OV1 @ 0x02056B4C`):
     - `+0x00` (`u16`): `tile_offset` (relative OBJ tile number)
     - `+0x02` (`s8`): `sx`, `+0x03` (`s8`): `sy` (signed offsets from sprite anchor)
     - `+0x04` (`u8`): `shape` (`0`=Square, `1`=Wide, `2`=Tall -> `(shape * 4 + size)` indexes width/height tables at `OV1 0x02099DE8` & `0x02099DF4`)
     - `+0x05` (`u8`): `size` (`0..3`: `8x8`..`64x64`)
     - `+0x06` (`u8`): `flip` (`bit 0`=H, `bit 1`=V)
     - `+0x07` (`u8`): `is_last` (`0` = continue, nonzero = final part)

### B. GBA-Repacked Sprite Table (`ITCM @ 0x01FFC374`, `390` Entries)
Verified from `LoadSprite` (`ITCM 0x01FF9F4C`) and `InitSprite` (`ITCM 0x01FF9458`): `0x01FFC374..0x01FFCF9C` holds `390` × `8`-byte records `{ u32 ptr_or_slot_base, u32 logical_ov_id }` terminated by `(0, 0)` at `0x01FFCFA4`:
- **`225` resident sprites** (`logical_ov_id == 0`): `12` in `OV0`, `61` in `OV8`, `140` in `OV9` (including `spr[0] = 0x021D4B98`, with `OV8`/`OV9` mutually exclusive at `0x021A42E0`), and `12` inline in `OV220`/`OV226`/`OV230`/`OV237`/`OV238` (`spr[19, 23, 107..110, 112, 113, 115, 297, 309, 310]`).
- **`65` portrait slots (`64` unique `OV601..664`)**: `spr[325 + portrait_id]` (`OV0 @ 0x0205762E`, `OV646` shared at `spr[370,371]`), uncompressed `1`-anim `4bpp` sprites.
- **`100` `LZ10` overlays (`OV671..770`)**: decompressed stream starts with a `4`-byte `(dec_len - 4) << 8` prefix skipped by `0x01FF9468: add r0, #4`.
- **Internal GBA-EXE1 sprite layout (`base = hdr_ptr + 4`)**:
  - `u32 hdr` (`anim_cnt = hdr >> 24`, `(hdr >> 16) & 0xFF == 1`, `tile_param = hdr & 0xFFFF`), `u32 anim_rel[anim_cnt]` relative to `base`.
  - `20`-B frame headers `{ u32 tiles_rel, u32 pal_rel, u32 subanim_rel, u32 oam_rel, u32 ctrl }`.
  - `5`-B OAM parts (`0xFF` terminated): `{ u8 tile_off, s8 sx, s8 sy, u8 attr3_size, u8 attr4_pal_flip_shape }` where `size = attr3 & 3`, `shape = attr4 & 3`.

### C. Sub-Screen BG Containers (`OV587..591`, `Slot 14`)
Loaded via `OV0 @ 0x0206B724` / `0x0208532C` into Sub-Engine BG VRAM (`0x06204020`):
- `+0x00` (`u32`): `tail_off` (start of RGB555 palette + tilemap tail)
- `+0x04` (`u32`): `lz_off = 0x10` (`LZ10` compressed tile payload spanning `[0x10 : tail_off]`)
- `+0x08` (`u32`), `+0x0C` (`u32`): byte split offsets dividing the decompressed tile stream into 3 banks (`OV587`: `0x13470` B split at `0x66E0` and `0xCDB0`).

---

## 4. `ChipTable`, Chip Art (`OVT9 771..952`), Chip Icons (`OV9`), & Field Tables

### `ChipTable` (`OV0 @ 0x02082E44..0x02084C43`, `240` × `0x20` B)
Indexed by `GetChipEntry` (`OV0 0x0206BFD4`); overlay wrapper `LoadChipOverlay` (`OV0 0x0206C018`) checks flags `0x4B0` (`chip[199]` `フォルテ`, `logical 955`) and `0x4B1` (`chip[201]` `ブライ`, `logical 957`), substituting `logical 958` (`OVT9 952`, `？？`) if locked:

| Offset | Type | Field | Description |
| :--- | :--- | :--- | :--- |
| `+0x00..+0x04` | `u8[5]` | `codes[5]` | `5` valid chip codes (`0..25` = `'A'..'Z'`, `27` = `'*'`, `0xFF` = unused) |
| `+0x05..+0x09` | `u8[5]` | `elem, fam, sub, rar, lib` | Element (`0..4`), family, subfamily, rarity (`0..4`), library index (`1..181`, `255`=unlisted) |
| `+0x0A..+0x11` | `u16[4]` | `sort, lock_on_cat, atk, pad_flags` | Sort order, SS Lock-On category (`0..4`), base attack power (`0..9999`), legacy flag word |
| `+0x12` | `u16` | `logical_ov_id` | `777..958` -> maps via `gOverlayMap` to **`OVT9 771..952`** |
| `+0x14` | `u32` | `icon_ptr` | RAM pointer inside `OV9` (`0x022AC234..0x022B02B4`) to **`128`-B `16x16` `4bpp` icon** (`4` tiles) |
| `+0x18` | `u32` | `art_ptr` | Fixed `0x0233C020` (loaded via `0x02067918` / `0x02070C44`, `0x1C0` words = `0x700` B -> `0x06212F00`) |
| `+0x1C` | `u32` | `pal_ptr` | Fixed `0x0233C000` (loaded via `0x02067928`, `8` words = `32` B -> `0x020B83A0`) |

### Chip Artwork & Icon Graphics
- **Chip Art Overlays (`OVT9 771..952`, `0x740` B each)**:
  - `+0x00..+0x1F` (`32` B): `16`-color BGR555 card art palette.
  - `+0x20..+0x71F` (`0x700` B): `56` × `4bpp` `8x8` tiles (`8x7` tile grid = `64x56` px, confirmed by `OV0 0x0206795E` `r3=8, r4=7`).
  - `+0x720..+0x73F` (`32` B): zero padding.
- **Chip Icons & Element / Status Icons**:
  - `CustomIconPal`: **`OV9 @ 0x022AC214`** (`32` B BGR555, OBJ transfer via `OV0 0x0207CD9C`).
  - `OV0 0x0207CD84` transfers the two hand icon BG palettes from `OV9 0x022AC1D4/0x022AC1F4` to slots 13 and 14. Empty cells use the frame palette in slot 12. See [Custom window](notes/link-and-display.md#custom-window).
  - `ChipIcons`: **`OV9 @ 0x022AC234..0x022B0333`** (`130` × `128` B = `4` `4bpp` `8x8` tiles = `16x16`); copied by `OV0 0x02067BBC` into `0x020FFF14` (`10` slots = `0x500` B -> `0x06213600`). Standard Navi chips (`148..201`) share `0x022B0234`; PAs (`202..239`) share `0x022B02B4`.
  - `CustomPicOK` / `OK_Picked` / `ADD`: **`OV0 0x0207CDC8[0..2]`** -> palettes `0x022AA554, 0x022AAC74, 0x022AB394` (`32` B) and `56`-tile `64x56` artwork `0x022AA574, 0x022AAC94, 0x022AB3B4` (`0x700` B inside `OV9`).
  - [Element icons and code glyphs](notes/link-and-display.md#battle-ui): `OV0 @ 0x020961C4` for elements, `OV0 @ 0x02095AC4` for large codes and `OV210 @ 0x022B2534` for small codes.
- **Stage & Battle Backgrounds**:
  - `StageFieldTiles`: `OV0 @ 0x02082B1C` (`12`-B entries) paired with `0x02082BF4` (`18` logical IDs -> `OV239..246`, loaded by `0x0206B2F8`).
  - [`BgBattleTable`](notes/link-and-display.md#battle-graphics): `OV0 @ 0x0207C544` -> `OV482..499`; `OV0 @ 0x0208532C` -> `OV587..599` (loaded by `0x0206C670`).

---

## 5. Text Formats (`'MSG '` UTF-16LE & EXE1 8-Bit Custom Charmap)

### A. `'MSG '` UTF-16LE Archives (`jpn/localize.bin`, `jpn/parent_localize.bin`, `com/download.srl`)
1. **Header (`12` B)**:
   - `+0x00` (`4` B): `20 47 53 4D` (`b' GSM'`, little-endian `'MSG '`)
   - `+0x04` (`u16`): `ver = 0x0100`
   - `+0x06` (`u16`): `count`
   - `+0x08` (`u32`): `max_u16_len` (longest string length in UTF-16 code units across entries)
2. **Entry Table (`count × 4` B at `+0x0C`)**:
   - `{ u16 byte_off, u16 u16_len }`, where `entry[0].byte_off == 12 + count * 4`, each payload is `u16_len` UTF-16LE code units followed by a `0x0000` word at `byte_off + u16_len * 2`, and `last.byte_off + last.u16_len * 2 + 2 == file_size`.
3. **Inline Control Tags (`PUA` `0xE000..0xE3FF`)**:
   - Tags such as `0xE100 <arg>`, `0xE101 <arg>`, `0xE111 <arg>`, `0xE171 <arg>`, `0xE114 <a, b>`, and `0xE110 <a, b, c>` carry `16`-bit parameter words that may equal `0x0000` (for example `jpn/localize[1][0]`: `e100 0002 e321 e171 0000 e101 0000 ...`). Parsers **must** slice strings by `u16_len`, not scan for `0x0000`.
4. **Verified Inventory**: `jpn/localize.bin[0..12]` contains `13` `'MSG '` files totaling `179` strings (`cnt = 21, 2, 13, 31, 8, 40, 11, 9, 25, 2, 10, 6, 1`); `jpn/parent_localize.bin[0..3]` contains `4` `'MSG '` files totaling `52` strings (`cnt = 6, 2, 18, 26`).

### B. Legacy EXE1 8-Bit Custom Charmap (`OV0 0x020B017C`, `OV247..481`)
Main scenario dialogue (`OV247..481`: `207/235` valid `u16`-offset text banks dispatched by `OV0 @ 0x02060360`) and `ChipNames` (`OV0 @ 0x020B017C`, `256` entries) preserve EXE1 JP's `8`-bit encoding with `0xE7` terminator (`0x00=' '`, `0x01..0x0A='0'..'9'`, `0x0B..0x37='ア'..'ヲ'`, `0x3A='ン'`, `0x3B..0x53` dakuten/handakuten katakana, `0x54..0x5C` small kana, `0x5E='ー'`, `0x71='Ｓ'`, `0x74='Ｖ'`, `0x76='？'`, `0x93..0xE4` hiragana, `0xE5/0xE6 <idx>` extended glyphs, `0xED/0xF2/0xFC` script opcodes).

---

## 6. Audio Archives (`sound_data.sdat` & `com/sound_data_dl.sdat`)

### `sound_data.sdat` (`278` SFAT files, `4,139,200` B)
- **`SEQ` (`30`)**: `[0] BGM_BLANK`, `[1..23] s000..s022` (EXE1 area/event tracks), `[24] BGM_WAXA`, `[25] BGM_KANDO`, `[26] BGM_BOSSMAE`, `[27] BGM19KAKUSHI`, `[28] BGM_BATTLE`, `[29] BGM_BOSS`.
- **`SEQARC` (`1`)**: `[0] SEQARC_SE` (`553` slots, `274` named across `[0] SE_DUMMY`, `[100..237] s100..s237`, `[250..280]` [SS, ClockMan, event and MAX MODE effects](notes/link-and-display.md#sound-ids), `[300..339]` `V_NET_*`, `[450..480]` `V_ROCK_*`, `[500..529]` `V_SSR_*`, `[550..552] V_DB_TITLE_1..3`).
- **`BANK` (`135`)**: `[0..2]` `BANK_SE*`, `[3..42]` `BANK_V_NET_*`, `[43..73]` `BANK_V_ROCK_*`, `[74..103]` `BANK_V_SSR_*` (Shooting Star Rockman voice banks), `[104..106]` `BANK_V_DB_TITLE_1..3` (dual title call), `[107..127]` `BANK_BGM01..BANK_BGM15`, `[128..134]` `BANK_BGM_KIKAI` / `BATTLE` / `BOSS` / `BOSSMAE` / `WAXA` / `KAKUSHI` / `KANDO`.
- **`WAVEARC` (`111`)**: `WAVE_SE`, `WAVE_V_NET_*`, `WAVE_V_ROCK_*`, `WAVE_V_SSR_*`, `WAVE_V_DB_*`, `WAVE_BGM*`.
- **`STRM` (`52` slots, `2` active)**: slots `0..49` are null pointers in `INFO`; `[50] STRM_BGM_OPENING` (`0xC4B24` B) and `[51] STRM_BGM01TITLE` (`0xE5564` B) are populated.

### `com/sound_data_dl.sdat` (`50` SFAT files, `770,240` B)
- **`SEQ` (`7`)**: `[0] BGM_NEW01`, `[1] BGM_WIFI`, `[2] BGM_SKYWAV`, `[3] BGM_FANFARE`, `[4] BGM_CREDIT`, `[5] BGM02FMPLANET`, `[6] BGM_LASTBOSS`.
- **`SEQARC` (`1`)**: `[0] SEQARC_SE` (`152` slots, `52` named at `100..151`, including Star Force SE entries `SE1039FLR_UP`, `SE1077FALL`, `SE1078ACE_LAND`, `SE1363VC_SU_DIE`, and `SE553COMPLETE`).
- **`BANK` (`22`) / `WAVEARC` (`21`) / `STRM` (`0`)**: `BANK_SE_CMN*`, `BANK_SE_BCMN*`, `BANK_SE_DM04C/05D`, `BANK_SE_OP`, `BANK_SE_KANSEI`, `BANK_BGM01_NEW01` / `WIFI` / `SKYWAVE` / `FANFARE` / `LASTBOSS` / `RR1`.
