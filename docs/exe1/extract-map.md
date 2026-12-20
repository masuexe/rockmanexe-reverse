# Rockman EXE 1 / Mega Man Battle Network 1 — Dual-ROM Asset & Data Extraction Map

Binary-verified asset, data-table, text, graphics, sprite, battle, and audio extraction map across both retail GBA ROMs:
- **US (`AREE`)**: `MEGAMAN_BN\0\0` (8 MiB, `0x08000000..0x08800000`)
- **JP (`AREJ`)**: `ROCKMAN_EXE\0` (8 MiB, `0x08000000..0x08800000`)

All addresses below use GBA ROM bus addresses (`0x08000000 + file_offset`). Every literal pool address `[0x08xxxxxx] = 0x08xxxxxx`, table stride, entry count, and payload header was verified directly against both binaries.

---

## 1. Master Dual-ROM Pointer Table

| Asset / Table | Category | US (`AREE`) Target | US Literal / Ref | JP (`AREJ`) Target | JP Literal / Ref | Size / Count |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `IwramOverlaySrc` | System | `0x08180000` | `[0x080001F8]` | `0x08180000` | `[0x080001F8]` | `0x0E40` B -> `0x03006800` |
| `BgPalFlush` | System | `0x08001B00` | — (Thumb fn) | `0x08001AF0` | — (Thumb fn) | `0x80` w (`0x02006CD0 -> 0x05000000`) |
| `ObjPalFlush` | System | `0x08002484` | — (Thumb fn) | `0x08002474` | — (Thumb fn) | `0x78` w (`0x020049A0 -> 0x05000200`) |
| `ChipTable` | Chips | `0x08007D70` | `[0x08007D6C]` | `0x08007D3C` | `[0x08007D38]` | `240` entries × `0x1C` B (`0x1A40` B) |
| `ProgramAdvanceTable` | Chips | `0x0807CBB4` | `[0x0807CBB0]` | `0x0807C910` | `[0x0807C90C]` | `3` group ptrs (3/4/5-chip) |
| `PA_3ChipTable` | Chips | `0x0807C828` | `[0x0807CBB4]` | `0x0807C584` | `[0x0807C910]` | `41` entries × `8` B (`0xFF` end) |
| `PA_4ChipTable` | Chips | `0x0807C974` | `[0x0807CBB8]` | `0x0807C6D0` | `[0x0807C914]` | `7` entries × `10` B (`0xFF` end) |
| `PA_5ChipTable` | Chips | `0x0807C9BC` | `[0x0807CBBC]` | `0x0807C718` | `[0x0807C918]` | `34` entries × `12` B (`0xFF` end) |
| `SpritePointersList` | Sprites | `0x08012690` | `[0x08002498]` | `0x08012614` | `[0x08002488]` | `345` `u32` ptrs (`0..344`) |
| `PortraitPointers` | Sprites | `0x08012B20` | `[0x08013990]` | `0x08012AA4` | `[0x08013914]` | `53` `u32` ptrs (= `Sprites[292..344]`) |
| `StageFieldTiles` | Field | `0x08004F7C` | `[0x08005048]` | `0x08004F6C` | `[0x08005038]` | `17` entries × `12` B -> `0x06004020` |
| `PanelBlockOffsets` | Field | `0x08006624` | `[0x08006664]` | `0x08006614` | `[0x08006654]` | `64` B (`8` × `8` tilemap offsets) |
| `PanelBlocks` | Field | `0x0800666C` | `[0x08006668]` | `0x0800665C` | `[0x08006658]` | `17` stage ptrs × `26` ptrs × `32` B |
| `PanelFlags` | Field | `0x08006B8C` | `[0x08006B88]` | `0x08006B7C` | `[0x08006B78]` | `40` B (cracked-regen flags, `4x10`) |
| `FieldScanFlash` | Field | `0x0800652C` | `[0x08006528]` | `0x0800651C` | `[0x08006518]` | `3` ptrs (`24` pairs `[col,row]`) |
| `PanelPattern` | Field | `0x08007CA8` | `[0x08007C9C]` | `0x08007C74` | `[0x08007C68]` | `60` B |
| `BgAnimJumpTable` | Battle BG | `0x08005320` | `[0x08005364]` | `0x08005310` | `[0x08005354]` | `17` Thumb ptrs (`bg_id 0..16`) |
| `BgAreaTableRoot_lt80` | Area BG | `0x08012BF4` | `[0x0801125C]` | `0x08012B78` | `[0x080111E0]` | `u32` group ptrs (`area < 0x80`) |
| `BgAreaTableRoot_80_EF` | Area BG | `0x08012C0C` | `[0x0801126C]` | `0x08012B90` | `[0x080111F0]` | `u32` group ptrs (`0x80..0xEF`) |
| `BgAreaTableRoot_geF0` | Area BG | `0x08012C50` | `[0x0801127C]` | `0x08012BD4` | `[0x08011200]` | `u32` group ptrs (`>= 0xF0`) |
| `BgBattleTable` | Battle BG | `0x0801323C` | `[0x08012C50]` | `0x080131C0` | `[0x08012BD4]` | `17` entries × `12` B |
| `EncounterRoot` | Encounters | `0x080055DC` | `[0x080055E4]` | `0x080055CC` | `[0x080055D4]` | `World[6]` + `Net[17]` ptr tables |
| `EncounterWorld` | Encounters | `0x08005580` | `[0x080055DC]` | `0x08005570` | `[0x080055CC]` | `6` area ptrs |
| `EncounterNet` | Encounters | `0x08005598` | `[0x080055E0]` | `0x08005588` | `[0x080055D0]` | `17` area ptrs |
| `EntityTable` | Entities | `0x08009DD4` | `[0x08009DD0]` | `0x08009DA0` | `[0x08009D9C]` | `161` entries × `0x20` B (`0..160`) |
| `HpPalNormal` | HUD | `0x08634634` | `[0x080155F8]` | `0x0863267C` | `[0x0801557C]` | `32` B (16 colors) |
| `HpPalHurt` | HUD | `0x08634654` | `[0x0801560C]` | `0x0863269C` | `[0x08015590]` | `32` B (16 colors) |
| `HpPalLow` | HUD | `0x08634674` | `[0x08015604]` | `0x086326BC` | `[0x08015588]` | `32` B (16 colors) |
| `HpTiles` | HUD | `0x086346D4` | `[0x080155EC]` | `0x0863271C` | `[0x08015570]` | `0x238` w (`0x8E0` B -> `0x06008020`) |
| `HudObjTiles` | HUD | `0x08640854` | `[0x08005A10]` | `0x0863E89C` | `[0x08005A00]` | `0x180` w (`0x600` B = `48` tiles) |
| `HudBannerPal0` | Banners | `0x08634694` | `[0x080179A4]` | `0x086326DC` | `[0x08017918]` | `32` B (yellow/blue banner pal) |
| `HudBannerPal1` | Banners | `0x086346B4` | `[0x08017A74]` | `0x086326FC` | `[0x080179E8]` | `32` B (alternate banner pal) |
| `HudBanner0` (`BATTLE START!`) | Banners | `0x08634FB4` | `[0x0801799C]` | `0x08632FFC` | `[0x08017910]` | `1024` B (`32` tiles) |
| `HudBanner1` (`ADVANCE!`) | Banners | `0x086353B4` | `[0x080179CC]` | `0x086333FC` | `[0x08017940]` | `1024` B (`32` tiles) |
| `HudBanner2` (`ENEMY DELETED!`) | Banners | `0x086357B4` | `[0x080179AC]` | `0x086337FC` | `[0x08017920]` | `1024` B (`32` tiles) |
| `HudBanner3` (`MEGAMAN`/`ROCKMAN DELETED!`) | Banners | `0x08635BB4` | `[0x080179BC]` | `0x08633BFC` | `[0x08017930]` | `1024` B (`32` tiles) |
| `HudBanner4` (`MAX MODE`) | Banners | `0x08635FB4` | `[0x08017A5C]` | `0x08633FFC` | `[0x080179D0]` | `1024` B (`32` tiles) |
| `HudBanner5` (`BUSY`) | Banners | `0x086363B4` | `[0x08017A6C]` | `0x086343FC` | `[0x080179E0]` | `512` B (`16` tiles) |
| `HudBanner6` (`OK!`) | Banners | `0x086365B4` | `[0x08017A7C]` | `0x086345FC` | `[0x080179F0]` | `512` B (`16` tiles) |
| `CustomWindowTiles` | Custom | `0x08641874` | `[0x08015E98]` | `0x0863F8BC` | `[0x08015E1C]` | `0x138` w (`0x4E0` B -> `0x06009000`) |
| `CustomFramePal` | Custom | `0x08641D54` | `[0x08015EA4]` | `0x0863FD9C` | `[0x08015E28]` | `32` B -> `0x02006E50` (BG pal 12) |
| `CustomAuxTiles` | Custom | `0x0863FE34` | `[0x08015EB0]` | `0x0863DE7C` | `[0x08015E34]` | `0x288` w (`0xA20` B -> `0x06009E40`) |
| `CustomAuxBgPal` | Custom | `0x086385D4` | `[0x08015EBC]` | `0x0863661C` | `[0x08015E40]` | `64` B -> `0x02006E70` (BG pal 13..14) |
| `CustomIconPal` | Custom | `0x086414D4` | `[0x08015EC8]` | `0x0863F51C` | `[0x08015E4C]` | `32` B -> `0x02004B40` (OBJ pal 13) |
| `CustomObjPal12` | Custom | `0x08638614` | `[0x08015ED4]` | `0x0863665C` | `[0x08015E58]` | `32` B -> `0x02004B20` (OBJ pal 12) |
| `CustomWindowMap` | Custom | `0x08641D74` | `[0x08015EE8]` | `0x0863FDBC` | `[0x08015E6C]` | `600` B (`30x10` tilemap) |
| `CustomDisIcon` | Custom | `0x086414F4` | `[0x08016380]` | `0x0863F53C` | `[0x08016304]` | `128` B (`4` tiles, `2x2`) |
| `CustomEmptyIcon` | Custom | `0x08641574` | `[0x0801637C]` | `0x0863F5BC` | `[0x08016300]` | `128` B (`4` tiles, `2x2`) |
| `ElementIcons` | Custom | `0x086415F4` | `[0x08016790]` | `0x0863F63C` | `[0x08016714]` | `640` B (`5` elements × `128` B) |
| `CustomCodes` | Custom | `0x08640E54` | `[0x080167C0]` | `0x0863EE9C` | `[0x08016744]` | `0x680` B (`26` letters `'A'..'Z'` × `64` B) |
| `CustomCursor` | Custom | `0x08016558` | `[0x08016554]` | `0x080164DC` | `[0x080164D8]` | `3` ptrs -> `8`-part OAM layouts |
| `CustomPicOK` | Custom | `0x086958FC` | `[0x0801606C]` | `0x08693A54` | `[0x08015FF0]` | `0x700` B (`56` tiles, `8x7`) |
| `CustomPicOK_Picked` | Custom | `0x08695FFC` | `[0x08016074]` | `0x08694154` | `[0x08015FF8]` | `0x700` B (`56` tiles, `8x7`) |
| `CustomPicADD` | Custom | `0x086966FC` | `[0x0801607C]` | `0x08694854` | `[0x08016000]` | `0x700` B (`56` tiles, `8x7`) |
| `PA_CyclingPal` | PA | `0x0869C25C` | `[0x080174C0]` | `0x0869A3B4` | `[0x08017444]` | `32` B -> `0x02004B40` |
| `PA_BoxTiles` | PA | `0x0869C27C` | `[0x080174B0]` | `0x0869A3D4` | `[0x08017434]` | `512` B -> `0x06017200` |
| `PA_SparkleFrames` | PA | `0x0869C47C` | `[0x08017454]` | `0x0869A5D4` | `[0x080173D8]` | `6` frames × `512` B (`18`-step cycle) |
| `PA_EndTiles` | PA | `0x0869D07C` | `[0x080174B8]` | `0x0869B1D4` | `[0x0801743C]` | `128` B -> `0x06017400` |
| `PetBatteryHudPal` | OW HUD | `0x0869D0FC` | `[0x0801FEE0]` | `0x0869B254` | `[0x0801FD54]` | `32` B (`0x20` B -> OBJ pal 12) |
| `PetBatteryHudTiles` | OW HUD | `0x0869D13C` | `[0x0801FED4]` | `0x0869B294` | `[0x0801FD48]` | `0x440` B (`0x110` w -> `0x06016800`) |
| `HudFont8x16` | Fonts | `0x086132A8` | `[0x08001B3C]` | `0x086132F0` | `[0x08001B2C]` | `0x800` B (`64` 4bpp tiles `0x20..0x5F`) |
| `DialogueFont` | Fonts | `0x08613AA8` | `[0x08013984]` | `0x08613AF0` | `[0x08013908]` | `0x8000` B (`512` × `64` B stacked `8x16`) |
| `HudFontPal` | Fonts | `0x0861BAA8` | `[0x08001B4C]` | `0x0861BAF0` | `[0x08001B3C]` | `32` B |
| `DialogueFontPal` | Fonts | `0x0861BAC8` | `[0x0801A204]` | `0x0861BB10` | `[0x0801A120]` | `32` B |
| `ObjTextFont` | Fonts | `0x0861BB08` | `[0x08017DD4]` | `0x0861BB50` | `[0x08017D48]` | `0x4000` B (`256` US) / `0x2000` B (`128` JP) |
| `ObjTextIcons` | Fonts | `0x0861FB08` | `[0x08017DD8]` | `0x0861DB50` | `[0x08017D4C]` | `0x60` B (`3` 4bpp OBJ cursor/arrow tiles) |
| `ChatboxTiles` | Fonts | `0x0861FB68` | `[0x08013968]` | `0x0861DBB0` | `[0x080138EC]` | `0x120` B (`9` tiles = `0x48` w) |
| `ChatboxArrowFrames` | Fonts | `0x0861FC88` | `[0x08014B70]` | `0x0861DCD0` | `[0x08014AF4]` | `6` banks × `0x80` B (`4` tiles/bank) |
| `TextOpcodeDrawTable` | TextSys | `0x080139B0` | `[0x08013970]` | `0x08013934` | `[0x080138F4]` | `25` Thumb fn ptrs (`0xE7..0xFF`) |
| `TextOpcodeFastTable` | TextSys | `0x08013A10` | `[0x08013974]` | `0x08013994` | `[0x080138F8]` | `24` Thumb fn ptrs (`0xE7..0xFE`) |
| `ChipNames` | Text | `0x0869D57C` | `[0x08015FD0]` | `0x0869B6D4` | `[0x08015F54]` | `256` entries (`u16` offset table) |
| `ChipDescriptions` | Text | `0x0869E310` | `[0x08016104]` | `0x0869C3D8` | `[0x08016088]` | `256` entries (`u16` offset table) |
| `KeyItems` | Text | `0x0869FD50` | `[0x080145F0]` | `0x0869DEB4` | `[0x08014574]` | `97` entries (`u16` offset table) |
| `KeyItemDescriptions` | Text | `0x086A0118` | `[0x0801CAC0]` | `0x0869E414` | `[0x0801C9DC]` | `97` entries (`u16` offset table) |
| `BattleMenuStrings` | Text | `0x087A7084` | `[0x08017EE8]` | `0x087BE828` | `[0x08017E5C]` | `145` entries (`u16` offset table) |
| `CustomCodeStrings` | Text | `0x087AD148` | `[0x080145F8]` | `0x087C42B4` | `[0x0801457C]` | `27` entries (`'A'..'Z'` + blank) |
| `ShopChipDescriptions` | Text | `0x087AD220` | `[0x0801EFD8]` | `0x087C438C` | `[0x0801EE60]` | `256` entries (`u16` offset table) |
| `m4aSoundMode` | Audio | `0x0809D0BC` | `BL 0x08000618` | `0x0809CDA4` | `BL 0x08000608` | `SoundInit` arg `0x0093040D` |
| `m4aSongNumStart` | Audio | `0x0809CC2C` | `BL 0x0800066E` | `0x0809C914` | `BL 0x0800065E` | Plays song ID via `gSongTable` |
| `mPlayTable` | Audio | `0x080A0F9C` | `[0x0809CC50]` | `0x080A0D7C` | `[0x0809C938]` | `32` entries × `12` B |
| `gSongTable` | Audio | `0x080A111C` | `[0x0809CC54]` | `0x080A0EFC` | `[0x0809C93C]` | `238` entries × `8` B (`0x00..0xED`) |

---

## 2. `ChipTable` (`240` entries × `0x1C` bytes)

- **US (`AREE`)**: `0x08007D70` (`GetChipEntry`: `0x08007D60`, `[0x08007D6C] = 0x08007D70`)
- **JP (`AREJ`)**: `0x08007D3C` (`GetChipEntry`: `0x08007D2C`, `[0x08007D38] = 0x08007D3C`)
- **Index range**: `0..=239` (`240` total entries, total table size `0x1A40` B).
  - `0` = `Buster` / sentinel (`library = 0xFF`)
  - `1..=176` + Navi chips `177..=199` (Standard / Navi / Secret library chips `1..=176`; note unused `XX` gaps `[200, 201, 238, 239]`)
  - `202..=237` = `36` Program Advances (`codes = [0xFF]*5`, `library = 0xFF`, name indices match `ChipNames[202..237]`)
  - `240..=242` in `ChipNames` (`HPmemory`, `PowerUP`, `PharTrap`) are outside the `240`-entry `ChipTable`.

### Entry Layout (`0x1C` / `28` bytes, vs `0x20` B in EXE2)

| Offset | Size | Field | Details |
| :--- | :--- | :--- | :--- |
| `+0x00` | `5` B | `codes[5]` | Allowed chip letter codes (`0x00='A' .. 0x19='Z'`, `0xFF` = unused slot). Actual distinct values present across all entries: `0x00..0x13`, `0x16`, `0xFF`. **No `'*'` code exists in EXE1.** |
| `+0x05` | `u8` | `element` | Element icon index (`0..=4`): `0`=None, `1`=Elec, `2`=Fire, `3`=Water, `4`=Wood. |
| `+0x06` | `u8` | `family` | Attack / chip behavior family ID. |
| `+0x07` | `u8` | `subfamily` | Variant / tier within family. |
| `+0x08` | `u8` | `rarity` | Star rarity (`0..=4` -> `1..=5` stars). |
| `+0x09` | `u8` | `library_num` | Data Library # (`1..=176`, or `0xFF` for Buster / unused / PA). |
| `+0x0A` | `u16` | `sort_key` | Alphabetical/Japanese library sort order (`AREE` and `AREJ` differ for localization sorting). |
| `+0x0C` | `u16` | `attack` | Base attack power (`0` for non-damaging / PA / support chips). |
| `+0x0E` | `u16` | `unused` | Padding / unused halfword (`0x0000`; **there is NO MB field in EXE1**). |
| `+0x10` | `u32` | `icon_ptr` | ROM pointer to **uncompressed `0x80` B** (`4` × `4bpp` `8x8` tiles = `16x16` icon, palette `CustomIconPal`). |
| `+0x14` | `u32` | `art_ptr` | ROM pointer to **uncompressed `0x700` B** (`56` × `4bpp` `8x8` tiles = `8x7` / `64x56` card artwork). |
| `+0x18` | `u32` | `pal_ptr` | ROM pointer to **uncompressed `0x20` B** (`16`-color BGR555 card art palette). |

> **EXE1 vs EXE2 difference**: EXE1 `ChipTable` stride is `0x1C` B (`28` B), has no MB byte (`+0x0E` is unused), has no `'*'` code, stores uncompressed `0x80` B icon tiles (`4` tiles, `16x16`) + `0x700` B card art tiles (`56` tiles, `64x56`) per chip (`1`-tile taller than EXE2's `48`-tile `64x48` art), and places `CustomPicOK`/`OK_Picked`/`ADD` in the exact same `0x700` B `8x7` format.

---

## 3. `ProgramAdvanceTable`

Root pointer table of `3` `u32` pointers (`[0]` 3-chip, `[1]` 4-chip, `[2]` 5-chip):
- **US (`AREE`)**: `0x0807CBB4` (literal `[0x0807CBB0]`) -> `[0]=0x0807C828`, `[1]=0x0807C974`, `[2]=0x0807C9BC`
- **JP (`AREJ`)**: `0x0807C910` (literal `[0x0807C90C]`) -> `[0]=0x0807C584`, `[1]=0x0807C6D0`, `[2]=0x0807C718`

### Sub-table Counts & Layouts
Matched by `0x0807CB58` (`AREE`): `sub_table = ProgramAdvanceTable[chip_count - 3]`. Every entry compares `chip_count` `u16` pairs `{u8 chip_id, u8 code_id}` followed by `u16 out_pa_id` (chip ID `202..=237`):
1. **3-Chip PAs (`PA_3ChipTable`)**: **`41` entries × `8` B** (terminated by `u8 0xFF`): `3 × {u8 chip_id, u8 code_id}` (`+0x00..+0x05`) + `u16 out_pa_id` (`+0x06`).
2. **4-Chip PAs (`PA_4ChipTable`)**: **`7` entries × `10` B** (terminated by `u8 0xFF`): `4 × {u8 chip_id, u8 code_id}` (`+0x00..+0x07`) + `u16 out_pa_id` (`+0x08`). Includes `2xHero` (`237`).
3. **5-Chip PAs (`PA_5ChipTable`)**: **`34` entries × `12` B** (terminated by `u8 0xFF`): `5 × {u8 chip_id, u8 code_id}` (`+0x00..+0x09`) + `u16 out_pa_id` (`+0x0A`).
Total recipes across all three sub-tables: `41 + 7 + 34 = 82` combinations producing PA IDs `202..=237`.

---

## 4. Sprite Archives & OAM Layout (`345` entries)

EXE1 stores **all `345` sprites (`0..=344`) in one flat 1D pointer array** (`SpritePointersList`), unlike EXE2's multi-category sub-tables:
- **US (`AREE`)**: `0x08012690` (`[0x08002498]`, `[0x0800299C]`, `[0x080029AC]`)
- **JP (`AREJ`)**: `0x08012614` (`[0x08002488]`, `[0x0800298C]`, `[0x0800299C]`)
- **Portrait slice**: `PortraitPointers` (`0x08012B20` `AREE`, `0x08012AA4` `AREJ`, `53` `u32` ptrs) is an exact copy of `SpritePointersList[292..344]` (`53/53` identical in both ROMs).
- **Compression**: Bit `31` of each `u32` entry signals **GBA BIOS LZ77 (`0x10`)** (`262` uncompressed raw + `83` LZ77-compressed = `345`; max decompressed size `30,604` B). Fallback index on invalid/negative path in `LoadSprite` (`0x08002420` `AREE`, `0x08002410` `AREJ`) is `0x112` (`274`).
- **Pre-decompressed cache (`DecompressSpriteList`)**: `0x080028E4` (`AREE`) / `0x080028D4` (`AREJ`) decompresses lists of up to `8` battle sprite IDs into `EWRAM` cache (`0x02009AA0`, tile scratch base `0x02040000`). **Important**: Compressed sprite pointers point directly to a GBA BIOS LZ77 stream (`0x10` + 24-bit size), and the **decompressed** stream prepends a `4`-byte `u32` prefix before the real 4-byte sprite `hdr`; `DecompressSpriteList` skips this 4-byte decompressed prefix (`+4`) so both raw and cached sprites start cleanly at `hdr`.

### Sprite Distribution (`0..344`)

| Index Range | Count | Raw / LZ77 | Usage / Callers |
| :--- | :--- | :--- | :--- |
| `0..15` | `16` | `15` / `1` | MegaMan, Navi / Boss base sheets (`Sprite[0]` = `39` anims) |
| `16..63` | `48` | `34` / `14` | Viruses & battle bosses |
| `64..127` | `64` | `48` / `16` | Bosses, battle attacks & field objects |
| `128..199` | `72` | `72` / `0` | Effects, UI / battle FX & world props |
| `200..255` | `56` | `27` / `29` | Overworld characters / NPCs / Lan & navis |
| `256..291` | `36` | `13` / `23` | Overworld objects / NPCs / miscellaneous |
| `292..344` | `53` | `53` / `0` | Dialog portraits (`PortraitPointers`) |

> All `246` direct `BL LoadSprite` (`0x08002420` `AREE`) call sites sit inside `0x08055498..0x08081E40`, where both Battle and Overworld actors initialize their sprite archives; Portraits load directly from `PortraitPointers` via `0x08002460` (`AREE` `0x08013840`).

### Internal Sprite Archive Layout
After skipping any LZ77 4-byte prefix, let `hdr_ptr` be the sprite start and **`base = hdr_ptr + 4`** (stored by `0x08002460` in `[actor+0x18]`):
1. **Header (`4` B at `hdr_ptr`)**: `u32 hdr`
   - `hdr >> 24`: `anim_count` (`== anim_off[0] // 4` across all `345` sprites in both ROMs)
   - `(hdr >> 16) & 0xFF`: `0x01`
   - `hdr & 0xFFFF`: `tile_param` (`1..166`, max VRAM tile allocation)
2. **Animation table (`anim_count × 4` B at `base`)**: `u32 anim_rel[anim_count]` relative to `base`.
3. **Frame array (`20` B / frame at `base + anim_rel[a]`)**:
   - `+0x00` (`u32`): `tiles_rel` (relative to `base`) -> points to `u32 byte_size` followed by `byte_size` bytes of 4bpp 1D OBJ tiles (`+4`).
   - `+0x04` (`u32`): `pal_rel` (relative to `base`) -> points to `u32 byte_size` followed by BGR555 16-color palette blocks (`0x20` B per bank).
   - `+0x08` (`u32`): `subanim_tbl_rel` (relative to `base`) -> `u32` offset table `[sub_idx]` relative to `base + subanim_tbl_rel` -> variable-length `3`-byte step records `{u8 oam_idx, u8 duration_or_flags, u8 control}` (bit 7 = loop/end `0x80`/`0x40`).
   - `+0x0C` (`u32`): `oam_tbl_rel` (relative to `base`) -> `u32` offset table `[oam_idx]` relative to `base + oam_tbl_rel` -> array of **`5`-byte OAM parts** terminated by `0xFF`:
     - `+0x00` (`u8`): relative OBJ tile offset (`+tile_base`)
     - `+0x01` (`s8`): X offset (`sx`, subtracted/flipped via affine/flip table `0x03006F8C` in IWRAM `0x03006E3C`)
     - `+0x02` (`s8`): Y offset (`sy`, adjusted via `0x03006F98`)
     - `+0x03` (`u8`): low nibble = GBA OAM shape/size index (`0..11`); upper nibble = attribute bits
     - `+0x04` (`u8`): low nibble = flip/OAM mode (`0x03006FA4`); upper nibble = palette bank (`>> 4`, written to `[actor+0x06]`)
   - `+0x10` (`u32`): `frame_ctrl` (frame duration `[+0x10]` + end/loop flags `[+0x12]`, e.g. `0x00800001`).

---

## 5. Field, Panels, Encounters & NetBattle

### Stage Field Tiles & Palettes (`17` stages `0..=16`)
- **`StageFieldTiles`** (`17 × 12` B `{u32 src, u32 dst_vram, u32 word_count}` -> `0x06004020`):
  - **US (`AREE`)**: `0x08004F7C` (`[0x08005048]`) | **JP (`AREJ`)**: `0x08004F6C` (`[0x08005038]`)
  - Unique stage payloads sit at `[0..7]` (`8` distinct tile regions); `[8..15]` alias `[7]` and `[16]` aliases `[5]`:
    - `[0]`: `0x0869849C` (`AREE`) / `0x086965F4` (`AREJ`), `0x118` w (`0x460` B)
    - `[1]`: `0x08698D3C` / `0x08696E94`, `0x1D0` w (`0x740` B)
    - `[2]`: `0x0869975C` / `0x086978B4`, `0x0F0` w (`0x3C0` B)
    - `[3]`: `0x08699DFC` / `0x08697F54`, `0x120` w (`0x480` B)
    - `[4]`: `0x0869A55C` / `0x086986B4`, `0x120` w (`0x480` B)
    - `[5,16]`: `0x0869ACBC` / `0x08698E14`, `0x120` w (`0x480` B)
    - `[6]`: `0x0869B41C` / `0x08699574`, `0x100` w (`0x400` B)
    - `[7..15]`: `0x0869BAFC` / `0x08699C54`, `0x120` w (`0x480` B)
- **Field Palettes**: Unlike EXE2's standalone `FieldPalettes` table, each of `[0..7]` above is immediately followed in ROM by `0x120` B (`9 × 32` B) of BGR555 palette data right before `PanelBlocks[stage][0]`, and active battle BG/field palettes (`0x120` B -> `0x02006CD0`, BG palette slots `0..8`) are loaded from `BgBattleTable[bg_id].pal` (`0x08010F14` `AREE`).

### Panel selector and visible field variants

`PanelBlockForCell` at `0x080065B6` (AREE) / `0x080065A6` (AREJ) takes a panel in `r0` and a zero-based row in `r1`. After the blink override, bit 0 indicates a visible cell. For visible cells bit 3 selects the highlight, bit 2 selects a crack, and bit 1 selects the owner. The selector writes its visible flag at `+0x0C` and uses the same flag one row higher (`-0x80` bytes) to select the second half of `PanelBlockOffsets` when that cell is empty. The active stage index is at `r5+0x0F`.

| Appearance | First side | Second side |
| --- | --- | --- |
| Normal, previous row solid | 0, 2, 4 | 1, 3, 5 |
| Normal, previous row empty | 0, 7, 9 | 1, 8, 10 |
| Cracked | 19, 20, 21 | 22, 23, 24 |
| Highlight | 11 | 11 |
| Empty with a solid panel behind it | 6 | 6 |
| Empty with no such panel | 25 | 25 |

All 17 field payloads, the palettes used by these blocks and the map entries agree between AREJ and AREE. There are ten distinct combinations of field tiles, maps and colors, represented by 0 through 8 and 16. Arena 1 uses palette 6 for the backdrop and 0 through 5 for its panels. Others use 0 for the backdrop. Arenas 8 through 15 share arena 7's tiles with a different palette 8 for the ledge. Arena 16 shares arena 5's tiles with a different palette 1. Use the palette named by the background descriptor even when two tile pointers match.

### Panel Blocks, Edges, Flags & Patterns
- **`PanelBlockOffsets`** (`64` B): `0x08006624` (`AREE`) / `0x08006614` (`AREJ`) — `8 × 8` tilemap offset byte lookup for panel states/sides.
- **`PanelBlocks`**: `0x0800666C` (`AREE`) / `0x0800665C` (`AREJ`) — `17` stage pointers; each stage holds **`26` `u32` block pointers (`0x00..=0x19`)**:
  - `[0..18]` (`0x00..0x12`): `32`-byte (`5 × 3` = `15` `u16` tilemap entries + `1` padding `0x0000`) stage panel blocks.
  - `[19..24]` (`0x13..0x18`) hold the cracked panels by owner and row. The leading five map entries of block 6 form the front ledge.
  - `[25]` (`0x19`): Shared empty panel block filled with tile `0x0200` (`0x08006538` `AREE` / `0x08006528` `AREJ`).
- **`FieldScanFlash`**: `0x0800652C` (`AREE`) / `0x0800651C` (`AREJ`) — `3` pointers to `[col, row]` sequences (`24` pairs) sweeping across the `6×3` arena.
- **`PanelFlags`** (`40` B, `10 × 4` grid with outer border zeros, active battle cells `[col=1..6, row=1..3]`): `0x08006B8C` (`AREE`) / `0x08006B7C` (`AREJ`). Active `1` bits enable cracked/broken panel countdown (`0x384` = `900` frames -> restores panel, warning blink `< 120` frames). Exhaustive inspection of `PanelBlockOffsets`, `PanelBlocks` (`[0..18]`), and battle state code confirms EXE1 supports **only Normal, Cracked, and Broken/Hole** panels (no Ice, Grass, Lava, Poison, Holy, or Metal panels).
- **`PanelPattern`** (`60` B = `6 × 10` bytes): `0x08007CA8` (`AREE`) / `0x08007C74` (`AREJ`) — starting panel layouts (tutorial / preset arenas).

### Encounters, Entities & NetBattle
- **`EncounterRoot`**: `0x080055DC` (`AREE`) / `0x080055CC` (`AREJ`)
  - `World[6]` at `0x08005580` (`AREE`) / `0x08005570` (`AREJ`)
  - `Net[17]` at `0x08005598` (`AREE`) / `0x08005588` (`AREJ`)
  - Formation list entries `{u32 weight, u32 formation_ptr}` -> `4`-byte spawns `{u8 entity_type, u8 entity_id, u8 col, u8 row}` terminated by `0xFF`.
- **`EntityTable`** (`161` entries × `32` B, `0..=160`): `0x08009DD4` (`AREE`) / `0x08009DA0` (`AREJ`) — battle entity base stats, HP/damage tiers, sprite/AI references, and element/attack masks (`0..154` standard/bosses + `155..160` special/link entries `[w1=0xFF29]`).
- **`SIOSyncStep` (NetBattle)**: `0x08007828` (`AREE`) / `0x08007814` (`AREJ`, sub-step; outer call uses `0x020037D0` literal `[0x08007890]`) — Multi-boot/Link SIO packet exchange (`0x0200C1C0 <-> 0x020037D0`); arena/stage comes from shared `BattleState` with `SeedRNG(0xA338244F)` (`0x0800506E` `AREE` / `0x0800505E` `AREJ`) when `stage >= 8` or link battle.

---

## 6. Battle & Area Backgrounds (`BgBattleTable`)

- **Area BG root dispatch (`0x0801125C..0x0801127C` `AREE`, `0x080111E0..0x08011200` `AREJ`)**:
  - `area < 0x80`: `0x08012BF4` (`AREE`) / `0x08012B78` (`AREJ`)
  - `0x80..=0xEF`: `0x08012C0C` (`AREE`) / `0x08012B90` (`AREJ`)
  - `>= 0xF0`: `0x08012C50` (`AREE`) / `0x08012BD4` (`AREJ`) -> group `[0]` is **`BgBattleTable` (`17 × 12` B)** at `0x0801323C` (`AREE`) / `0x080131C0` (`AREJ`).
- **`BgBattleTable[0..16]` entry (`12` B)**:
  - `+0x00` (`u32`): `gfx_desc_ptr` -> array of `12`-byte chunk descriptors `{u32 word_count_or_flags, u32 src_rel_off, u32 vram_offset}` (LZ77/VRAM transfer to BG charbase; terminated by `0` / empty entry).
  - `+0x04` (`u32`): `pal_ptr` -> `0x120` B (`9 × 32` B) BGR555 palette data -> `0x02006CD0`.
  - `+0x08` (`u32`): `map_desc_ptr` -> `12`-byte header (`+0x00 u8 w=46`, `+0x01 u8 h=36`, `0x0000`, `u32 lz_src_off`, `u32 map_size=0x19F0`) + BIOS LZ77 (`0x10` header, `0x0D00` / `0x19F0` tilemap) -> EWRAM `0x02011000`, rendered in `32x32` wrapping chunks by `0x080112FC..0x080113E0`.
- **`BgAnimJumpTable`**: `0x08005320` (`AREE`) / `0x08005310` (`AREJ`) — **`17` Thumb callbacks** (`bg_id 0..16`), driving BG scroll velocity/sine offsets (`0x08001D20`) and palette-rotation tasks (`0x08001BB8` with `0x03006929` for stages `2, 5`, etc.).
- **Map-to-Battle-BG Table (`AREE` `0x0800468C`, 16 bytes/cyberworld group `0x80..=0x90`)**:
  - `0` (`0x80`, `0x86`, `0x87`, `0x8D..0x8F`): School Comp / generic comp; `1` (`0x81`, `0x85:0`): Oven Comp (`レンジの電脳`); `2` (`0x82`): Waterworks Comp; `3` (`0x83`): Traffic Light Comp; `4` (`0x84`): Power Plant Comp; `5` (`0x85:5`): WWW Comp; `6` (`0x90`): Internet 1–16; `7` (`0x8C`): Small Comps; `8` (`0x88:0`): Lan's PC; `9` (`0x88:1`): Mayl's PC; `10` (`0x88:2`): Yai's PC; `11` (`0x88:3`): Sal's Comp; `12` (`0x89:0`): Govt Complex Comp; `13` (`0x89:1`): Restaurant Comp; `14` (`0x8A:0`): Antique Comp; `15` (`0x8B:0`): Fish Stand Comp; `16`: Rocket Comp / Life Virus (script/boss).

---

## 7. HUD, Banners, Fonts & Chatbox

### Battle HUD & Digits
- **HP Bar**: `HpTiles` (`0x086346D4` `AREE` / `0x0863271C` `AREJ`, `0x238` w = `0x8E0` B -> `0x06008020`); `HpPalNormal` (`0x08634634` / `0x0863267C`), `HpPalHurt` (`0x08634654` / `0x0863269C`), `HpPalLow` (`0x08634674` / `0x086326BC`).
- **Battle / Custom OBJ Tiles (`HudObjTiles`)**: `0x08640854` (`AREE`) / `0x0863E89C` (`AREJ`), `0x180` w (`0x600` B = **`48` `4bpp` tiles** -> `0x06017200`):
  - `0..19`: Stacked `8x16` digits `'0'..'9'` (`2` tiles/digit)
  - `20..23`: Vertical gauge / divider bars (`22..23` spare `'9'`)
  - `24..27`: Corner brackets
  - `28..35`: HUD prompt/button glyph fragments & arrow (`33`)
  - `36..39`: Sword / cursor icon (`2x2`), `42..45`: cyan pointer arrow (`2x2`).

### `HudBanners` (`0x08017884` `AREE`, `0x080177F8` `AREJ`)
- Palettes: `HudBannerPal0` (`0x08634694` `AREE` / `0x086326DC` `AREJ`), `HudBannerPal1` (`0x086346B4` / `0x086326FC`).
- `7` banner graphics (`[0..3]` use `0x0801799C` `16`-B struct table `{src, vram_off=0x100, pal, size_ctrl=0x6016A00}` with handler `0x08017A8D`; `[4..6]` are loaded directly in `0x08017A5C..0x08017A84` with Thumb handler pointers `0x08017A8D` for ID 12 and `0x08017D19` for IDs 13 and 14 (see [NetBattle waiting label](notes/netbattle-arenas.md#netbattle-waiting-label))):
  - `[0]`: `"BATTLE START!"` (`0x08634FB4` / `0x08632FFC`, `1024` B, identical in US/JP)
  - `[1]`: `"ADVANCE!"` (`0x086353B4` / `0x086333FC`, `1024` B, localized US vs JP, pal `Pal0` US / `Pal1` JP)
  - `[2]`: `"ENEMY DELETED!"` (`0x086357B4` / `0x086337FC`, `1024` B, identical in US/JP)
  - `[3]`: `"MEGAMAN DELETED!"` / `"ROCKMAN DELETED!"` (`0x08635BB4` / `0x08633BFC`, `1024` B, localized US vs JP)
  - `[4]`: `"MAX MODE"` (`0x08635FB4` / `0x08633FFC`, `1024` B, identical in US/JP)
  - `[5]`: `"BUSY"` (`0x086363B4` / `0x086343FC`, `512` B, localized US vs JP, `Pal1`)
  - `[6]`: `"OK!"` (`0x086365B4` / `0x086345FC`, `512` B, identical in US/JP, `Pal1`)

### Fonts & Chatbox
- **`HudFont8x16` (`8x8` tile-grid font, `0x800` B -> BG3)**: `0x086132A8` (`AREE`, `[0x08001B3C]`) / `0x086132F0` (`AREJ`, `[0x08001B2C]`), byte-identical between `AREE` & `AREJ`. **`64` `4bpp` `8x8` tiles** covering ASCII `0x20..0x5F` (`' '..'_'`); palette `HudFontPal` (`0x0861BAA8` / `0x0861BAF0`).
- **`DialogueFont` (`0x8000` B = `512` × `64` B)**: `0x08613AA8` (`AREE`) / `0x08613AF0` (`AREJ`), stacked `8x16` (`2` vertical `4bpp` tiles per glyph). **Color convention**: nibble `1` = chatbox background fill (NOT `0`!), `2` = drop shadow, `3` = foreground text (`DialogueFontPal` `0x0861BAC8` / `0x0861BB10`).
- **`ObjTextFont` (transparent-background `8x16` OBJ font)**: `0x0861BB08` (`AREE`: **`0x4000` B = `256` × `64` B**) / `0x0861BB50` (`AREJ`: **`0x2000` B = `128` × `64` B**). Uses nibble `0` = transparent (`2` = shadow, `3` = fg) for OAM chip-name/UI rendering (`0x080158E0`, `0x08017DD4`, `0x0807C4D4`). Followed immediately by `3` OBJ cursor/arrow tiles (`ObjTextIcons`: `0x0861FB08` / `0x0861DB50`, `0x60` B).
- **`ChatboxTiles`**: `0x0861FB68` (`AREE`) / `0x0861DBB0` (`AREJ`), `0x120` B (`9` frame corner/edge/fill tiles -> `0x0600D700`), followed by `ChatboxArrowFrames` (`0x0861FC88..0x0861FF87` `AREE` / `0x0861DCD0..0x0861DFCF` `AREJ`, `6` banks × `0x80` B = `4` tiles each for animated continue prompt).

---

## 8. Custom Screen & Program Advance Graphics

All Custom Screen resources load in `CustomInit` (`0x08015E90..` `AREE` / `0x08015E14..` `AREJ`):
- **`CustomWindowTiles`**: `0x08641874` / `0x0863F8BC` (`0x138` w -> `0x06009000`); **`CustomFramePal`**: `0x08641D54` / `0x0863FD9C` (`32` B -> `0x02006E50`).
- **`CustomAuxTiles`**: `0x0863FE34` / `0x0863DE7C` (`0x288` w -> `0x06009E40`); **`CustomAuxBgPal`**: `0x086385D4` / `0x0863661C` (`64` B -> `0x02006E70`).
- **`CustomWindowMap`**: `0x08641D74` / `0x0863FDBC` (**`600` B = `30 × 10` `u16` tilemap**, top `10` rows for the chip tray drawer).
- **`CustomIconPal`**: `0x086414D4` / `0x0863F51C` (`32` B -> `0x02004B40`, OBJ pal 13); **`CustomObjPal12`**: `0x08638614` / `0x0863665C` (`32` B -> `0x02004B20`, OBJ pal 12).
- **Empty / Disabled / Element Icons (`128` B = `4` `4bpp` `8x8` tiles = `16x16` each)**:
  - `CustomDisIcon`: `0x086414F4` / `0x0863F53C`
  - `CustomEmptyIcon`: `0x08641574` / `0x0863F5BC`
  - `ElementIcons`: `0x086415F4` / `0x0863F63C` (`5 × 128` B = `640` B: `0`=None/Blank, `1`=Elec, `2`=Fire, `3`=Water, `4`=Wood)
- **`CustomCodes`**: `0x08640E54` / `0x0863EE9C` (**`0x680` B = `26` stacked `8x16` glyphs `'A'..'Z'`**, `64` B per letter). **No `'*'` glyph exists in EXE1**; blank code `0xFF` skips drawing code tiles via `CustomDrawCode` (`0x0801679C` `AREE` / `0x08016720` `AREJ`).
- **`CustomCursor`**: `0x08016558` (`AREE`) / `0x080164DC` (`AREJ`) — `3` pointers to `8`-part cursor frame layouts (`0` = chip slot, `1` = OK, `2` = ADD; note **no `CustomRegularTiles` exists in EXE1**, since Regular Chip memory was introduced in EXE2).
- **`CustomPicOK` / `OK_Picked` / `ADD`**: `0x086958FC, 0x08695FFC, 0x086966FC` (`AREE`) / `0x08693A54, 0x08694154, 0x08694854` (`AREJ`) — **`0x700` B each** (`56` tiles = `8×7`), matching `ChipTable` art dimensions.
- **Program Advance Sparkle & Cycling**:
  - `PA_CyclingPal`: `0x0869C25C` / `0x0869A3B4` (`32` B -> `0x02004B40`, flashing OBJ pal 13)
  - `PA_BoxTiles`: `0x0869C27C` / `0x0869A3D4` (`512` B -> `0x06017200`)
  - `PA_SparkleFrames`: `0x08017454` (`AREE`) / `0x080173D8` (`AREJ`) — `18` frame pointers (`6` unique `512`-B frames at `0x0869C47C..0x0869CE7C` step `0x200` `AREE` / `0x0869A5D4..0x0869AFD4` `AREJ`, each held `3` ticks, cycling every `72` bytes/step in `0x080173D8` `AREE` / `0x0801735C` `AREJ`) -> `0x06017600`, plus `PA_EndTiles` (`0x0869D07C` / `0x0869B1D4`) -> `0x06017400` and `PetBatteryHudPal` / `PetBatteryHudTiles` (`0x0869D0FC, 0x0869D13C` / `0x0869B254, 0x0869B294`, Overworld PET Battery HUD).

---

## 9. Text Archives, Encoding & Control Opcodes

### Verified Text Archives (`u16` Offset Tables)
Each archive starts with `u16 rel_off[N]` relative to table base (`N = rel_off[0] / 2` when entries immediately follow the offset table):
- **`ChipNames` (`256`)**: `0x0869D57C` (`AREE`) / `0x0869B6D4` (`AREJ`) — `[0]` Buster, `[1..199]` chips/Navis, `[202..237]` PA names, `[240..242]` shop items.
- **`ChipDescriptions` (`256`)**: `0x0869E310` (`AREE`) / `0x0869C3D8` (`AREJ`).
- **`KeyItems` (`97`)**: `0x0869FD50` (`AREE`) / `0x0869DEB4` (`AREJ`).
- **`KeyItemDescriptions` (`97`)**: `0x086A0118` (`AREE`) / `0x0869E414` (`AREJ`).
- **`BattleMenuStrings` (`145`)**: `0x087A7084` (`AREE`) / `0x087BE828` (`AREJ`) — Battle UI, Custom/Folder/Chip Trader prompts, Tutorial/MegaBuster strings, and `"DieBomb"` (`[143]`). (**Note**: Verified via full-ROM byte scans — EXE1 has **no** standalone Virus Name table; virus names are not rendered on the battle HUD.)
- **`CustomCodeStrings` (`27`)**: `0x087AD148` (`AREE`) / `0x087C42B4` (`AREJ`) — `'A'..'Z'` + blank code strings.
- **`ShopChipDescriptions` (`256`)**: `0x087AD220` (`AREE`) / `0x087C438C` (`AREJ`).

### Character Encoding (`DialogueFont`)
- **Shared prefix (`0x00..0x0A`)**: `0x00 = ' '`, `0x01..0x0A = '0'..'9'`.
- **US (`AREE`)**: `0x0B..0x5D` = kana/Kanji residue from JP font, `0x5E = '-'`, `0x5F..0x78 = 'A'..'Z'`, `0x79..0x92 = 'a'..'z'`; extended glyphs via `0xE5 <arg>` = glyph `0xE5 + arg` (e.g., `<E5><14> = ','`, `<E5><16> = '.'`, `<E5><39> = '\''`) and `0xE6 <arg>` = glyph `0x1E5 + arg`.
- **JP (`AREJ`)**: `0x0B..0x5D` = katakana (`ア..ヴ`), `0x5E = 'ー'`, `0x5F..0x92` = ASCII / alphanumerics & punctuation, `0x93..0xE4` = hiragana (`あ..ょ`); `0xE5 <arg>` and `0xE6 <arg>` select dakuten/handakuten/kanji glyphs `0xE5 + arg` and `0x1E5 + arg` in the `512`-glyph font.
  - The AREJ dialogue font includes old kana pairs at `0x37..38` and `0xBF..C0`. The next two glyphs are ヲ and ン at `0x39..3A` and を and ん at `0xC1..C2`. The voiced ranges start with ガ at `0x3B` and が at `0xC3`. Small kana start at `0x54` and `0xDC`. `0x5D` is ヴ and `0xE4` is ょ. Check the offsets against ChipNames entries 64 (パネルアウト1), 83 (インターラプト) and 103 (アイアンボディ). Verified 2026-12-12.

### Control Bytes (`0xE5..0xFF`)
Handled at `0x080136EA..0x08013718` (`AREE`) / `0x0801366E..` (`AREJ`) and jump tables `TextOpcodeDrawTable` (`0x080139B0` / `0x08013934`) & `TextOpcodeFastTable` (`0x08013A10` / `0x08013994`):
- `0xE5 <idx>` (2 B): Draw glyph `0xE5 + idx`
- `0xE6 <idx>` (2 B): Draw glyph `0x1E5 + idx`
- `0xE7` (1 B): End of message / close text script (also `0xFF` 3 B skip/end-ext)
- `0xE8` (1 B): Newline (`\n`)
- `0xE9 <x> <y>` (3 B): Set cursor / tab offset or page pause/jump
- `0xEA <n> <arg>` (3 B): Print / delay / wait frames
- `0xEB` (1 B): Wait for A/B input (`<PAUSE>` / clear box)
- `0xEC <pal>` (2 B): Clear / text box control (`+arg`)
- `0xED <id> <pos>` (3 B): Load portrait `PortraitPointers[id]` (`0x08013834`)
- `0xEE <expr>` (2 B): Portrait expression / text speed (`[+0x13]`)
- `0xEF <b1> <b2> <b3>` (4 B): Play / box / menu option control
- `0xF0 <x> <y>` (3 B): Text color / flag control
- `0xF1 .. 0xFE` (`2..4` B): Sound (`PlaySFX` `0xF7`/`0xFC`/`0xFD`), flag set/clear (`0xF5`), RNG (`0xF6`), save trigger (`0xFE` -> `SaveWrite`), item/zenny/chip formatting (`0xF3`/`0xFB`), and jump/branch opcodes (`0xF2`/`0xF4`/`0xF8`/`0xFA`).

---

## 10. M4A Audio Engine

- **`SoundInit` (`0x08000610` `AREE` / `0x08000600` `AREJ`)**: Initializes engine, calls **`m4aSoundMode(0x0093040D)`** (`0x0809D0BC` `AREE`, `0x0809CDA4` `AREJ`), and patches VCount IRQ handler at `[0x03002008]` to `0x03006941` (`IrqVCount`).
- **`m4aSongNumStart`**: `0x0809CC2C` (`AREE`, wrapped by `PlaySFX` `0x08000668` / `PlayMusic` `0x08000678`) / `0x0809C914` (`AREJ`, `PlaySFX` `0x08000658` / `PlayMusic` `0x08000668`).
- **`mPlayTable`**: `0x080A0F9C` (`AREE`, `[0x0809CC50]`) / `0x080A0D7C` (`AREJ`, `[0x0809C938]`) — **`32` entries × `12` B**.
- **`gSongTable`**: `0x080A111C` (`AREE`, `[0x0809CC54]`) / `0x080A0EFC` (`AREJ`, `[0x0809C93C]`) — **`238` entries × `8` B (`0x00..=0xED`)**:
  - **`0x00..=0x16` (`23` BGMs)**: All assign `mplay_id = 31` (`0..=22`; `1..6` channels). Battle BGM lookup table at `0x080059F6` (`AREE`) selects `0x0E` (Virus Battle), `0x0F` (Boss Battle), and `0x10` (Life Virus / Final Boss).
  - **`0x17..=0x63` (`77` dummy entries)**: Point to null `0`-track song header (`0x080A188C` `AREE` / `0x080A166C` `AREJ`).
  - **`0x64..=0xED` (`138` SFX)**: Valid sound effect headers (`100..=237`).

---

## 11. Summary of Key Differences vs EXE2

1. **`ChipTable`**: Stride `0x1C` B (vs `0x20` B), `240` entries, no MB field (`+0x0E` unused), no `'*'` code, `56`-tile (`0x700` B) `8x7` card art (vs `48`-tile `0x600` B `8x6`).
2. **`ProgramAdvanceTable`**: Split into 3-chip (`41 × 8` B), 4-chip (`7 × 10` B), and 5-chip (`34 × 12` B) sub-tables (`82` total recipes) via root table `0x0807CBB4` / `0x0807C910`.
3. **Sprites**: Single `345`-entry 1D `SpritePointersList` (`0..344`); LZ77 entries prepend an extra `u32 (size << 8)` word before the sprite header; portraits live at `[292..344]`.
4. **Custom Screen**: `CustomWindowMap` is `30 × 10` (`600` B); `CustomCodes` contains `26` letters `'A'..'Z'` with no `'*'`; `CustomRegularTiles` does not exist; `CustomPicOK`/`ADD` match `0x700` B `8x7` tiles.
5. **Field & Text**: No separate `FieldPalettes` table (stage palettes `0x120` B sit inline after `StageFieldTiles[0..7]` and battle palettes load via `BgBattleTable.pal`); `PanelBlocks` holds `26` block pointers (`0..25`, `FrontEdges` `[19..24]`); `DialogueFont` uses palette color index `1` as box background; no Virus Name string table exists.

---
