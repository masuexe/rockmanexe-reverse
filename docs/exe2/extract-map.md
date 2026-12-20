# EXE2 Asset & Extraction Map (Verified Across Both Real ROMs)

All addresses, literal-pool pointers, table layouts, and binary formats below were reverse-engineered and verified directly against both real GBA ROMs and **Mega Man Battle Network Legacy Collection Vol. 1**:

| Code | Version / Region | Header Title | Maker / Rev | Size | Vol. 1 Archive Path |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `AE2E` | Mega Man Battle Network 2 (US) | `MEGAMAN_EXE2` | `08` / `0` | `0x800000` B | `exe/data/exe2j.dat` → `exe2j/rom_e.srl` |
| `AE2J` | Rockman EXE 2 (Japan) | `ROCKMAN_EXE2` | `08` / `0` | `0x800000` B | `exe/data/exe2j.dat` → `exe2j/rom.srl` |

### System Memory, Overlays & Address Shifts
- **IWRAM Hot-Code & Lookup Overlay** (`0x08000208..0x08000210`, identical in `AE2E` and `AE2J`): Boot copies ROM `0x081E5800` → IWRAM `0x03006300` (`0x15B8` bytes, `0x03006300..0x030078B8`).
- **EWRAM Palette Buffers** (flushed via DMA at `0x08001764`, identical in `AE2E` and `AE2J`):
  - **BG Palettes (`0..=15`)**: `0x02009090..0x02009290` (`0x200` B → `0x05000000`; slots `1..=8` at `0x020090B0`, slots `9..=10` at `0x020091B0`, slots `11..=12` at `0x020091F0`, slot `13` at `0x02009230`, slot `14` at `0x02009250`, slot `15` at `0x02009270`).
  - **OBJ Palettes (`0..=15`)**: `0x020063C0..0x020065C0` (`0x200` B → `0x05000200`; slot `10` at `0x02006500`, slots `11..=12` at `0x02006520`).
- **Typical US vs JP Code Shifts** (shifts are non-uniform; always verify individual literals):
  - `0x08000000..0x080052FF`: `0` (identical)
  - `0x08005360..0x08005500`: `AE2J == AE2E - 0x04`
  - `0x08007D00..0x0800CAFF`: `AE2J == AE2E - 0x140` to `-0x148`
  - `0x0800D200..0x08011B00`: `AE2J == AE2E - 0x154` to `-0x174`
  - `0x0801D000..0x08023100`: `AE2J == AE2E - 0x174`
  - `0x08025B00..0x08026F00`: `AE2J == AE2E - 0x120`
  - `0x0802B600..0x0802BB00`: `AE2J == AE2E - 0x184`
  - `0x08084D00..0x08089500`: `AE2J == AE2E - 0x258` to `-0x28C`
  - `0x080E7000..0x080F4000` (M4A): `AE2J == AE2E - 0x124`
- **Legacy Collection Vol. 1 HD Chip Art**: `launcher/data/vol1.dat`, archive hash seed `0xe6f3_c56c` (`hash_str("data/ui/soul_weapon/exe2_xx.png", 0)` where `xx` is incremented per chip ID).

---

## 1. Master Dual-ROM Pointer Table

Notation: `[addr] = target` means the ROM stores a 32-bit pointer literal at `addr` pointing to `target`.

| Asset / Table | `AE2E` (US) | `AE2J` (JP) | Size / Format / Notes |
| :--- | :--- | :--- | :--- |
| `IwramOverlayRomSrc` | `[08000208]=081E5800` | `[08000208]=081E5800` | `0x15B8` B (`[08000210]`) → `0x03006300` (`[0800020C]`) |
| `PlaySFX` / `PlayMusic` | `08000598` / `080005A8` | `08000598` / `080005A8` | Force-restart BGM variant at `0x080005B8` |
| `ChatboxBgPaletteBoot` | `[08001700]=0869E5F0` | `[08001700]=0869F3B0` | `0x20` B → `0x02009270` (BG slot 15) |
| `BgScrollCallbacks` | `0800191C` | `0800191C` | 8 scroll velocity callbacks (`+0x00..+0x88`) |
| `BgGfxAnimSetup` | `08001A70` | `08001A70` | Installs `GfxAnim` (palette `param1` in **32-bit words**) |
| `LoadSprite` | `08002134` | `08002134` | Loads sprite archive by category & index |
| `SpritePointersList` | `[080021A0]=0801E9D8` | `[080021A0]=0801E864` | 9 categories (`+0x00..=+0x20`); also `[08002808]`, `[08002818]` |
| `DecompressSpriteArchive` | `08002738` | `08002738` | Bit 31 LZ77 flag + 4-byte uncompressed size prefix |
| `FieldTiles` (DMA[0]) | `[08005364]=08720C10` | `[08005360]=08721870` | **Uncompressed** `0x5DC0` B (`750` tiles) → `0x06002020` (`first_tile=0x101`) |
| `FieldPalettes` (DMA[1]) | `[08005370]=087275D0` | `[0800536C]=08728230` | `0x100` B (8 pals) → `0x020090B0` (BG slots 1..=8) |
| `HudObjTiles` (DMA[2]) | `[0800537C]=086CB648` | `[08005378]=086CC408` | `0x540` B (42 tiles) → `0x06017000` (HP digits, `<PAUSE>`, arrows) |
| `HudSpritePal` (DMA[3]) | `[08005388]=086CC9C8` | `[08005384]=086CD788` | `0x40` B → `0x02006520` (OBJ slots 11..=12) |
| `HudEnemyPal` (DMA[4]) | `[08005394]=086C0D28` | `[08005390]=086C1AE8` | `0x20` B → `0x02006500` (OBJ slot 10, queued chip icons) |
| `HudGaugeTiles` (DMA[5]) | `[080053A0]=086CBE88` | `[0800539C]=086CCC48` | `0x6C0` B (54 tiles) → `0x06008600` (`first_tile=0x30`; dmg digits at `+0x380`) |
| `HudHpTiles` (DMA[6]) | `[080053AC]=086CBB88` | `[080053A8]=086CC948` | `0x300` B (24 tiles = 12 8×16 glyphs) → `0x0600A000` (`first_tile=0x100`) |
| `BgAnimJumpTable` | `[080053EC]=080053F0` | `[080053E8]=080053EC` | 33 Thumb handlers (`0..=32`) calling `0x08001A70` |
| `PanelBlocks` | `[08007ECC]=087269D0` | `[08007D8C]=08727630` | `60 × 32` B (`10` panel types × `6` owner/row blocks) |
| `PanelBlockOffsets` | `[08007ED0]=08007ED4` | `[08007D90]=08007D94` | `60 × u16` base-tile addends |
| `HighlightBlock` | `[08007FAC]=08727150` | `[08007E6C]=08727DB0` | `32` B, `u16` addend `+0x03E1` (`[08007FB0]` / `[08007E70]`) |
| `FrontEdges` | `[0800800C]=08727170` | `[08007ECC]=08727DD0` | `2 × 32` B (5 `u16` entries used per owner) |
| `FrontEdgeOffsets` | `[08008010]=08008014` | `[08007ED0]=08007ED4` | `2 × u16`: `[0x03E7, 0x03EB]` |
| `PanelPalAnim0` (slot 2) | `[08008144]=08008148` | `[08008004]=08008008` | 9 frames × 14 ticks → `0x020090D0` |
| `PanelPalAnim1` (slot 6) | `[0800816C]=08008170` | `[0800802C]=08008030` | 9 frames × 14 ticks → `0x02009150` |
| `PanelPalAnim2` (slot 3) | `[08008194]=08008198` | `[08008054]=08008058` | 6 frames × 14 ticks → `0x020090F0` |
| `PanelPalAnim3` (slot 7) | `[080081B0]=080081B4` | `[08008070]=08008074` | 6 frames × 14 ticks → `0x02009170` |
| `PanelPalAnim4` (slot 4) | `[080081CC]=080081D0` | `[0800808C]=08008090` | 4 frames × 14 ticks → `0x02009110` |
| `PanelPalAnim5` (slot 8) | `[080081E0]=080081E4` | `[080080A0]=080080A4` | 4 frames × 14 ticks → `0x02009190` |
| `PanelFlagsTable` | `081E67E0` (`030072E0`) | `081E67E0` (`030072E0`) | `10 × u32` panel flags (`[0800877C]` US / `[0800863C]` JP) |
| `PanelPatternTable` | `[08007CAC]=08008DEC` | `[08007B6C]=08008CAC` | `24` B/entry (`3 × 8` panel type grids written to `0x0200ECA0`) |
| `NetBattleEncounterTable` | `[08006778]=08009C44` | `[08006764]=08009B04` | `64 × u32` arena encounter ptrs (US wire-compat table at `0x08006784`) |
| `CustomWindowMap` | `[0800B864]=086CCA08` | `[0800B724]=086CD7C8` | `15 × 20` `u16` map (`600` B → `0x020349C0`) |
| `CustomWindowTiles` | `[0800B86C]=086CC5A8` | `[0800B72C]=086CD368` | `0x420` B (`33` tiles) → `0x06008020` (`first_tile=1`) |
| `CustomFramePal` | `[0800B878]=086CC9C8` | `[0800B738]=086CD788` | `0x40` B (`2` palettes) → `0x020091B0` (BG slots 9..=10) |
| `CustomAuxTiles` | `[0800B884]=086CCC60` | `[0800B744]=086CDA20` | `0xB40` B (`90` tiles) → `0x06009000` (`first_tile=0x80`) |
| `CustomIconPal` (+gray) | `[0800B890]=086C0CE8` | `[0800B750]=086C1AA8` | `0x40` B (normal + gray) → `0x020091F0` (BG slots 11..=12) |
| `CustomCursorTiles` | `[0800B89C]=086CD7A0` | `[0800B75C]=086CE560` | `0x80` B (`4` tiles) → `0x06016E00` |
| `CustomCursorPal` | `[0800B8A8]=086CC9C8` | `[0800B768]=086CD788` | `0x40` B → `0x02006520` (OBJ slots 11..=12) |
| `CustomCodes` | `[0800C824]=086CDF20` | `[0800C6DC]=086CECE0` | `27 × 0x40` B (`0x6C0` B: `8×16` `'A'..'Z'`, `'*'`) |
| `CustomCodeBlank` | `[0800C82C]=086CCF00` | `[0800C6E4]=086CDCC0` | `1 × 0x40` B (`8×16` blank code glyph) |
| `CustomEmptyIcon` | `[0800C8A8]=086CE5E0` | `[0800C760]=086CF3A0` | `0x80` B (`2×2` tiles → `0x0600B440`) |
| `CustomSlotCodes` | `[0800CAEC]=086CD820` | `[0800C9A4]=086CE5E0` | `28 × 0x40` B (`0x700` B: `16×8` `'A'..'Z'`, `'*'`, blank) |
| `CustomEmblemFrames` | `[0800CBA0]=0800CB90` | `[0800CA58]=0800CA48` | `4 × u32` ptrs to `2×3` tilemaps |
| `CustomEmblemSteps` | `[0800CBA4]=0800CB50` | `[0800CA5C]=0800CA08` | `16` frame-index bytes |
| `CustomCursorTable` | `[0800CC18]=0800CC1C` | `[0800CAD0]=0800CAD4` | `3 × u32` (`[slot, OK, ADD]` corner tables) |
| `CustomRegularTiles` | `[0800CCDC]=086CE660` | `[0800CB94]=086CF420` | `2 × 0x100` B (`4×2` tiles/frame → `0x06016E80`; row 0 V-flipped) |
| `HudWaitingBgMap` | `[0800D3CC]=0800D3D0` | `[0800D278]=0800D27C` | `7 × 2` `u16` BG0 map at `(18, 3)` (`"Busy."` US / `"選択中…"` JP) |
| `HudPauseOam` | `[0800D414]=0800D418` | `[0800D2C0]=0800D2C4` | 3 OAM entries for `<PAUSE>` sprite at `(92, 72)` |
| `HudGaugeFrameMap` | `[0800D5A4]=0800D5A8` | `[0800D450]=0800D454` | `18 × 2` `u16` map (full-flash 4×maps at `[0800D60C]`/`[0800D4B8]`) |
| `HudHpPalettes` | `[0800D7A8]=086CC548` | `[0800D654]=086CD308` | `3 × 0x20` B (normal, heal, danger/low) |
| `HudHpBoxMap` | `[0800D7B0]=0800D7B4` | `[0800D65C]=0800D660` | `6 × 2` `u16` map |
| `HudFont8x16` | `[0800DF24]=0869E650` | `[0800DDD0]=0869F410` | `0x40` B/glyph (`0xA0` = 160 glyphs = `0x2800` B) |
| `HudBannerDefeatPal` | `[0800DF28]=086BFA88` | `[0800DDD4]=086C0848` | `0x20` B defeat pal (`-0x20` = `086BFA68`/`086C0828` normal pal) |
| `HudTelopPalette` | `[0800DF2C]=086CC548` | `[0800DDD8]=086CD308` | `0x20` B dimming-chip telop OAM palette (`= HudHpPalettes[0]`) |
| `HudBannerDigits` | `[0800DF34]=086C06E8` | `[0800DDE0]=086C14A8` | `10 × 0x40` B (`0x280` B: `8×16` digits `'0'..'9'`) |
| `HudBannerCoords` | `[0800DF3C]=0800DF44` | `[0800DDE8]=0800DDF0` | `14 × (center_x: u8, y: u8)` (lengths at `[0800DF40]`/`[0800DDEC]`) |
| `HudBanners` | `[0800DFAC]=0800DFBC` | `[0800DE58]=0800DE68` | `12 × u32` ptrs (`0..=11`, `0xFF`-terminated glyph indices) |
| `HudBannerOffsets` | `[0800DFB0]=0800E090` | `[0800DE5C]=0800DF3C` | `49 × u16` byte offsets into `HudBannerFont` |
| `HudBannerFont` | `[0800DFB4]=086BFAA8` | `[0800DE60]=086C0868` | `49 × 0x40` B (`0xC40` B) |
| `HudWaitingDmaList` | `[0800E17C]=0800E180` | `[0800E028]=0800E02C` | NetBattle `"Busy."` / `"選択中…"` BG0 tiles (`086C0B28`/`086C18E8`, `0x1C0` B) + pal (`086BFA68`/`086C0828`) |
| `ChipTable` | `[0800E3FC]=0800E450` | `[0800E2A8]=0800E2FC` | `316 × 0x20` B records (`0..=315`) |
| `CustomPicOK / Pal` | `[08010A68/6C]` | `[08010914/18]` | `ChipTable[0x130]`: `0871D430` + `08720BB0` US / `0871E090` + `08721810` JP (`"NO DATA SELECTED"`, `0x700`+`0x20` B) |
| `CustomPicOKPicked / Pal` | `[08010A88/8C]` | `[08010934/38]` | `ChipTable[0x131]`: `0871BF30` + `08720B50` US / `0871CB90` + `087217B0` JP (`"CHIP DATA TRANSMISSION"`, `0x700`+`0x20` B) |
| `CustomPicAdd / Pal` | `[08010AA8/AC]` | `[08010954/58]` | `ChipTable[0x132]`: `0871B830` + `08720B30` US / `0871C490` + `08721790` JP (`"ADDITIONAL CHIP DATA"`, `0x700`+`0x20` B) |
| `ProgramAdvancePalettes` | `[08011D28]=086D2150` | `[08011BB4]=086D2DB0` | `3 × 0x20` B cycling PA chip-name BG palettes (white, lime, orange) |
| `ActorInfoTable` | `[08015150]=08015154` | `[08014FDC]=08014FE0` | `8` B/entry; `entry[0].byte[+2] = 0x32` (`50` px MegaMan HP height) |
| `BgAreaTableRoot` | `[0801D2C0]=0801F248` | `[0801D14C]=0801F0D4` | `[0801F248]=0801FA74` US / `[0801F0D4]=0801F900` JP (`33 × 12` B Area `0xF0` BGs) |
| `ChatboxMapTable` | `[08020EF4]=08020EF8` | `[08020D80]=08020D84` | `2 × u32` ptrs to `32×8` BG0 maps (`08022E70/3070` US, `08022CFC/2EFC` JP) |
| `ChatboxTiles` | `[08020F70]=086A1870` | `[08020DFC]=086A2630` | `0x120` B (`9` tiles) → `0x0600D700` (`first_tile=0x2B8`) |
| `DialogueFont` | `[08020F90]=086965F0` | `[08020E1C]=086973B0` | `8×16` tiled 4bpp (`0x40` B/glyph, `0x200` = 512 glyphs = `0x8000` B) |
| `ChatboxArrowFrames` | `[08022630]=08022518` | `[080224BC]=080223A4` | 20-step ptr table → `3 × 0x80` B BG0 arrow frames (`086A1B10` US / `086A28D0` JP) |
| `FolderElementIcons` | `[08025FE0]=087D7328` | `[08025EC0]=087E15C8` | `5 × 0x80` B (`2×2` tiles, folder list; card icons at `[08026E38]`/`[08026D18]`) |
| `ElementIconsPal` | `[08026E60]=086CC9C8` | `[08026D40]=086CD788` | `0x20` B |
| `ChipNames` | `08026C78` (`[0800D968]`) | `08026B58` (`[0800D814]`) | `2 × u32`: `[08728570, 08728FC4]` US / `[087291D0, 08729B3C]` JP |
| `ChipDescriptions` | `[08026E4C]=08026C80` | `[08026D2C]=08026B60` | `2 × u32`: `[0872942C, 0872B8F4]` US / `[08729FA0, 0872C658]` JP |
| `NetBattleStages` | `[0802BA50]=0802B78C` | `[0802B8CC]=0802B608` | `8 × u8` BG IDs: `[0, 1, 2, 3, 5, 8, 21, 24]` |
| `NetBattleStageWeights` | `[0802BA4C]=0802B794` | `[0802B8C8]=0802B610` | `8 × u8` uniform weights (`8 × 32`, sum `256`) |
| `MegaManStylePalTable` | `[08085134]=08089417` | `[08084EDC]=0808918B` | `16 × u8` Style/element base palette indices |
| `m4aSoundMode` | `[080E71A4]=0093D400` | `[080E7080]=0093D400` | 9-bit DAC, vol 13, 4 DirectSound ch, `13379` Hz |
| `m4aSongNumStart` | `080E71C0` | `080E709C` | M4A song/SFX start entry point |
| `mPlayTable` (M4A) | `[080E71E4]=080F3718` | `[080E70C0]=080F35F4` | `32 × 12` B player table (`player 31` = BGM, `0..=30` = SFX) |
| `gSongTable` (M4A) | `[080E71E8]=080F3898` | `[080E70C4]=080F3774` | `304 × 8` B song entries (`38` BGM + `187` active SFX) |

---

## 2. Detailed Subsystem Formats

### 2.1 `SpritePointersList`, Battle MegaMan & Portraits (`0x08002134`, `0x08002738`)
- **Archive Format**: Standard Battle Network sprite archive (`DecompressSpriteArchive` at `0x08002738` in both ROMs). Bit 31 (`0x80000000`) on a slot pointer marks an LZ77-compressed archive where `[ptr & 0x7FFFFFFF]` stores a `u32` uncompressed byte length followed at `+0x04` by the LZ77 stream (`0x10` header), decompressing to the standard `u32`-offset animation archive. Uncompressed slot pointers point `+0x04` past the `u32` size prefix directly to the animation offset table.
- **9 Categories (`+0x00..=+0x20`)**:

| Cat | Offset | Slots | `AE2E` Sub-table | `AE2J` Sub-table | LZ77 Count | Contents |
| :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `0` | `+0x00` | `1` | `0x0801E9FC` | `0x0801E888` | `0` | **`"00-00"` = Battle MegaMan** (`0x081E7840` in both ROMs) |
| `1` | `+0x04` | `41` | `0x0801EA00` | `0x0801E88C` | `33` | Viruses (`[0]` dummy fallback `0x083EA580` US / `0x083E9DE0` JP; `[1]` Mettaur, etc.) |
| `2` | `+0x08` | `19` | `0x0801EAA4` | `0x0801E930` | `19` | Navi bosses (AirMan, QuickMan, CutMan, ShadowMan, FreezeMan, etc.) |
| `3` | `+0x0C` | `62` | `0x0801EAF0` | `0x0801E97C` | `62` | Battle weapon attachments (buster, cannon, sword, etc.) |
| `4` | `+0x10` | `100` | `0x0801EBE8` | `0x0801EA74` | `100` | Battle projectiles, bombs, obstacles (`"10-05"` TimeBom, `"10-0a"` Candle, `"10-0e"` Cubes, `"10-1b"` PoisMask, `"10-25"` Guardian, `"10-2d"` Roll, `"10-30"` BlkBomb, `"10-34"` Prism, `"10-41"` Anubis) |
| `5` | `+0x14` | `23` | `0x0801ED78` | `0x0801EC04` | `23` | Battle hit sparks, explosions & status FX (`"14-00"` Explosion, `"14-01"` Puff, `"14-02"` Hit Sparks, `"14-08"` Charge Glow, `"14-0b"` Blind, `"14-0c"` Aura Block, `"14-15"` Confuse) |
| `6` | `+0x18` | `95` | `0x0801EDD4` | `0x0801EC60` | `8` | Overworld humans (`"18-00"` = Overworld Lan, 65 animations) |
| `7` | `+0x1C` | `65` | `0x0801EF50` | `0x0801EDDC` | `51` US / `55` JP | Overworld Navis & cyberworld objects |
| `8` | `+0x20` | `95` | `0x0801F054` | `0x0801EEE0` | `0` | Dialogue mugshot portraits (`1` anim × `3` sub-anims: idle, blink, talk) |

- **Battle MegaMan (`"00-00"`, `0x081E7840`, initialized at `0x08085004` US / `0x08084DAC` JP)**:
  - **Animations**: **57** (`0..=56`).
  - **Palettes**: **60** (`0..=59`, `0x780` B at `0x081FD83C`), arranged as **20 triplets** of 3 palettes `[base, status/tinted, white-flash]`:
    - `0..=2`: Normal MegaMan
    - `3..=14`: Guts (`3` HeatGuts, `6` AquaGuts, `9` ElecGuts, `12` WoodGuts)
    - `15..=26`: Custom (`15` HeatCust, `18` AquaCust, `21` ElecCust, `24` WoodCust)
    - `27..=38`: Team (`27` HeatTeam, `30` AquaTeam, `33` ElecTeam, `36` WoodTeam)
    - `39..=50`: Shield (`39` HeatShld, `42` AquaShld, `45` ElecShld, `48` WoodShld)
    - `51..=53`: HubStyle (`style_type == 5` → palette `0x33 = 51`)
    - `54..=56`: StoneBody / petrified grayscale
    - `57..=59`: Dark / shadow silhouette
  - **Style Lookup Table** (`[0x08085134] = 0x08089417` US / `[0x08084EDC] = 0x0808918B` JP): 16 bytes `[9, 3, 6, 12,  21, 15, 18, 24,  33, 27, 30, 36,  45, 39, 42, 48]` indexed by `(style_type - 1) * 4 + (element - 1)` where `style_type` is `1=Guts, 2=Custom, 3=Team, 4=Shield` and `element` is `1=Elec, 2=Heat, 3=Aqua, 4=Wood`.
- **Dialogue Portraits (`Category 8 = 0x20`, mugshot opcode `0xED 0x00 <id>`)**:
  - **`"20-00"` (`0x00`)**: **Lan** (`0x086A1C90` US / `0x086A2A50` JP)
  - **`"20-01"` (`0x01`)**: Dad (Yuichiro), `"20-02"`: Mom (Haruka), `"20-03"`: Mayl, `"20-06"`: Dex, `"20-07"`: Chaud, `"20-0B"`: Yai
  - **`"20-40"` (`0x40` = 64)**: **MegaMan** (`0x086B74C0` US / `0x086B8280` JP)

---

### 2.2 `ChipTable`, HD Chip Art, Text Archives & Encodings (`0x0800E3F0` US / `0x0800E29C` JP)
- **`ChipTable`**: `0x0800E450` (`AE2E`) / `0x0800E2FC` (`AE2J`), **316 entries (`0..=315` / `0x000..=0x13B`) × `0x20` bytes**:
  - `0`: `MegaBstr`
  - `1..=260`: Standard, Secret/Link, and V1–V3 Navi chips (`194..=250` Navis, `251..=260` Secret chips)
  - `261..=265`: Gospel breath chips & `GateSP` (`library_index = 261..=265`)
  - `266..=269`: 4 internal buster/charged-attack pseudo-entries (`266` = Heat Charge Shot Flamethrower; `library_index = 0`)
  - `270` (`0x10E`): `Snctuary` (`library_index = 266`)
  - `271` (`0x10F`): Unused/blank separator
  - `272..=303` (`0x110..=0x12F`): **32 Program Advances** (`Z-Canon1` .. `Darkness`)
  - `304..=315` (`0x130..=0x13B`): Custom Screen preview entries (`304 = OK`, `305 = OK_PICKED`, `306 = ADD`, loaded at `0x0800B9C2` US / `0x0800B882` JP) and internal enemy/helper attack entries (`315` = `????` placeholder)
  - *(Note: `[0x08011A34..0x08011A48]` US / `[0x080118C0..0x080118D4]` JP hold Data Library uncollected-chip mystery silhouettes, not the Custom Screen `OK`/`ADD` preview panels.)*
- **`0x20`-Byte Chip Record Layout**:
  - `+0x00..+0x05` (`u8[6]`): Up to 6 chip codes (`0` = `'A'` .. `25` = `'Z'`, **`26` (`0x1A`) = `'*'`**, `0xFF` = unused slot).
  - `+0x06` (`u8`): Element (`0` = Null, `1` = Elec, `2` = Heat, `3` = Aqua, `4` = Wood, `0xFF` = untyped/internal).
  - `+0x07` (`u8`): Attack script family (`4 × index` into MegaMan's chip jump table at `0x080863F0` US / `0x08086164` JP).
  - `+0x08` (`u8`): Attack subfamily / parameter.
  - `+0x09` (`u8`): Rarity (`0..=4` → 1..=5 stars).
  - `+0x0A` (`u8`): Regular Memory size in **MB** (binary `u8`, e.g. `6`, `16`, `99`).
  - `+0x0B` (`u8`): Class & behavior bitflags:
    - `0x01`: Direct damage chip (eligible for `Atk+` / elemental `+` modifiers)
    - `0x02`: Support / stage / non-direct effect
    - `0x04`: Navi / Mega-class chip (enforces the `5` / `8` Navi-chip folder limit)
    - `0x08`: Attack-modifier `+` chip (`Atk+10`, `Fire+40`, `Navi+20`, etc.)
    - `0x20`: Instant-delete / special boss-immunity class
    - `0x40`: Screen-dimming (time-freeze) chip
    - *(Only 1 byte differs across all 316 records between US and JP: `Chip[297]` `PoisPhar` has flags `0x42` in `AE2E` vs `0x41` in `AE2J`.)*
  - `+0x0C..+0x0D` (`u16`): Attack power (`0x2710` = `10000` displays as `"????"`).
  - `+0x0E..+0x0F` (`u16`): Data Library number (`1..=266`; `0` = non-library).
  - `+0x10..+0x11` (`u16`): Alphabetical / 50-on sort key.
  - `+0x12` (`u8`): Post-battle Style evaluation / sub-category index (`0..=3`).
  - `+0x13` (`u8`): Padding (`0xFF`).
  - `+0x14..+0x17` (`u32`): Chip icon pointer (**`0x80` bytes** = `2×2` uncompressed 4bpp tiles, `16×16` px).
  - `+0x18..+0x1B` (`u32`): Chip art pointer (**`0x700` bytes** = **`8×7` = 56 uncompressed 4bpp tiles**, `64×56` px).
  - `+0x1C..+0x1F` (`u32`): Chip art palette pointer (**`0x20` bytes** = 16 BGR555 colors).
- **Legacy Collection `vol1.dat` HD Chip Art (`0xe6f3_c56c`)**:
  - Contains `000.png` (`data/ui/soul_weapon/exe2_00.png`) plus **266** `512×551` RGBA PNGs matching playable chip IDs **`1..=265` and `270`** (`Snctuary`). Internal IDs `266..=269` and PAs `272..=303` are absent from `vol1.dat`.
- **Two-Bank Text Archives (`ChipNames` & `ChipDescriptions`)**:
  - Indexed as `bank_ptr = table[chip_id >> 8]`, `entry_ptr = bank_ptr + u16_le(bank_ptr + 2 * (chip_id & 0xFF))` (`256` entries in bank 0, `60` entries in bank 1):
  - **`ChipNames`**:
    - `AE2E`: `0x08026C78` (`[0x0800D968]`) → `[0x08728570, 0x08728FC4]`
    - `AE2J`: `0x08026B58` (`[0x0800D814]`) → `[0x087291D0, 0x08729B3C]`
  - **`ChipDescriptions`**:
    - `AE2E`: `[0x08026E4C] = 0x08026C80` (`[0x0800B13C]`) → `[0x0872942C, 0x0872B8F4]`
    - `AE2J`: `[0x08026D2C] = 0x08026B60` (`[0x0800AFFC]`) → `[0x08729FA0, 0x0872C658]`
- **Text Encoding & Control Bytes** (decoded at `0x08021010` US / `0x08020E9C` JP):
  - **`first_control = 0xE5`**, **`terminator = 0xE7`**, **`newline = 0xE8`**.
  - Extended 2-byte kanji/symbol pages: `0xE5 <b2>` → glyph index `0xE5 + b2`; `0xE6 <b2>` → glyph index `0x1E5 + b2`. Dialogue script opcodes occupy `0xE9..=0xFA` (`0xE9` clear/page, `0xEA` wait, `0xEC` speed, `0xED` mugshot, `0xEF` choice, `0xF4` item/chip name, etc.).
  - **`AE2E` (US) Single-Byte Character Map (`105` glyphs `0x00..=0x68`; `0x69..=0xE4` blank)**:
    - `0x00`: `" "`
    - `0x01..=0x0A`: `"0".."9"`
    - `0x0B..=0x24`: **`"a".."z"`** (lowercase precedes uppercase in `AE2E`)
    - `0x25..=0x3E`: **`"A".."Z"`**
    - `0x3F..=0x40`: `[V2]`, `[V3]` ligatures
    - `0x41..=0x4F`: `"-"`, `"×"`, `"="`, `":"`, `"?"`, `"+"`, `"÷"`, `"※"`, **`"*"` (`0x49`)**, `"!"`, `" "` (`0x4B`), `"%"`, `"&"`, `","`, `"。"`
    - `0x50..=0x5F`: `"."`, `"・"`, `";"`, `"'"`, `"\""`, `"~"`, `"/"`, `"("`, `")"`, `"「"`, `"」"`, `"↑"`, `"→"`, `"↓"`, `"←"`, `"@"`
    - `0x60..=0x68`: `"★"`, `"♪"`, `"<"`, `">"`, `"["`, `"]"`, `"■"`, `"$"`, `"#"`
  - **`AE2J` (JP) Single-Byte Character Map (`229` glyphs `0x00..=0xE4`)**:
    - `0x00`: `" "`, `0x01..=0x0A`: `"0".."9"`
    - `0x0B..=0x36`: `"ア".."ワ"` (`44` katakana: ア..オ, カ..コ, サ..ソ, タ..ト, ナ..ノ, ハ..ホ, マ..モ, ヤ, ユ, ヨ, ラ..ロ, ワ)
    - `0x37..=0x38`: `[V2]`, `[V3]` ligatures
    - `0x39..=0x5D`: `"ヲ"`, `"ン"`, `"ガ".."ゴ"`, `"ザ".."ゾ"`, `"ダ".."ド"`, `"バ".."ボ"`, `"パ".."ポ"`, `"ァ".."ォ"`, `"ッ"`, `"ャ"`, `"ュ"`, `"ョ"`, `"ヴ"`
    - `0x5E..=0x77`: `"A".."Z"`
    - `0x78..=0x98`: `"ー"`, `"×"`, `"="`, `":"`, `"?"`, `"+"`, `"÷"`, `"※"`, **`"*"` (`0x80`)**, `"!"`, `"?"`, `"%"`, `"&"`, `"、"`, `"。"`, `"."`, `"・"`, `";"`, `"'"`, `"\""`, `"~"`, `"/"`, `"("`, `")"`, `"「"`, `"」"`, `"↑"`, `"→"`, `"↓"`, `"←"`, `"@"`, `"♥"`, `"♪"`
    - `0x99..=0xE4`: `"あ".."わ"` (`0x99..=0xC4`), `"ゐ"` (`0xC5`), `"ゑ"` (`0xC6`), `"を"` (`0xC7`), `"ん"` (`0xC8`), `"が".."ご"`, `"ざ".."ぞ"`, `"だ".."ど"`, `"ば".."ぼ"`, `"ぱ".."ぽ"` (`0xC9..=0xE1`), `"ぁ"` (`0xE2`), `"ぃ"` (`0xE3`), `"ぅ"` (`0xE4`) (remaining small hiragana `ぇ, ぉ, っ, ゃ, ゅ, ょ` live at `0xE5 0x00..0x05`).

---

### 2.3 Battle Field & Panels (`0x08005358` US / `0x08005354` JP, `0x08007E7E` US / `0x08007D3E` JP)
- **10 Panel Types (`0..=9`) & `PanelFlagsTable`** (`0x081E67E0` → IWRAM `0x030072E0`, `SetPanelType` at `0x080086A4` US / `0x08008564` JP):

| ID | Name | Flags (`u32`) | Notes |
| :---: | :--- | :---: | :--- |
| `0` | `missing` | `0x00018000` | Permanent empty space / off-stage border |
| `1` | `broken` | `0x00014000` | Temporary broken hole (regenerates after `1800`f = `30.0`s) |
| `2` | `normal` | `0x00010010` | Default walkable panel |
| `3` | `cracked` | `0x00010050` | Breaks to `1` (`broken`) when stepped off |
| `4` | `poison` | `0x00010110` | Poison / swamp panel (`Geddon3`; drains `1` HP / `6`f) |
| `5` | `magnet` | `0x00010210` | Magnet panel (`MagLine`; pulls non-floating entities toward row) |
| `6` | `grass` | `0x00010410` | Grass panel (`GrassStg`; heals Wood, `2×` Heat damage) |
| `7` | `ice` | `0x00010810` | Ice panel (`IceStage`; slides non-floating entities, `2×` Elec damage) |
| `8` | `lava` | `0x00011010` | Lava panel (`LavaStge`; `50` Heat damage on entry and revert) |
| `9` | `holy` | `0x00012010` | Holy panel (`HolyPanl` & `Snctuary`; halves incoming damage rounded up) |

- **Field Tiles (`FIELD_TILES`)**: **Uncompressed** raw 4bpp tiles transferred by Battle Init DMA[0] (`[0x08005364] = 0x08720C10` US / `[0x08005360] = 0x08721870` JP), **`0x5DC0` bytes** (`750` tiles = `0x1770` words) → VRAM `0x06002020` (**`first_tile = 0x101`** on BG2).
- **Field Palettes (`FIELD_PALETTES`)**: Battle Init DMA[1] (`[0x08005370] = 0x087275D0` US / `[0x0800536C] = 0x08728230` JP), `0x100` bytes (`8` palettes) → EWRAM `0x020090B0` (BG slots `1..=8`).
- **Relative Tile Offsets in Panel, Highlight & Edge Maps**:
  - `PanelBlocks` (`60 × 32` B = `10` types × `2` owners × `3` rows; `15` `u16` entries + 1 pad halfword per `5×3` panel block), `HighlightBlock` (`32` B = `15` `u16` entries), and `FrontEdges` (`2 × 32` B, first `5` `u16` entries used for the `5×1` bottom lip) store *relative* tile numbers; the renderer adds a `u16` base tile addend:
    - `PanelBlockOffsets[6*type + 3*owner + row]` (`60 × u16` at `0x08007ED4` US / `0x08007D94` JP)
    - `HighlightOffset` = **`+0x03E1`** (`[0x08007FB0]` US / `[0x08007E70]` JP)
    - `FrontEdgeOffsets` = **`[0x03E7, 0x03EB]`** (`0x08008014` US / `0x08007ED4` JP)
- **Cycling Panel Palette Animations (6 animations, `0x08008044` US / `0x08007F04` JP)**:
  All 6 animations step every **`14` ticks** (`initial_timer = 14`), copying `0x20` B (1 palette) per step:
  1. **Anim 0** (`[0x08008144]` US / `[0x08008004]` JP): `9` frames (`0x087276D0` US / `0x08728330` JP) → `0x020090D0` (BG slot 2, red normal/cracked/magnet glow)
  2. **Anim 1** (`[0x0800816C]` US / `[0x0800802C]` JP): `9` frames (`0x087277F0` US / `0x08728450` JP) → `0x02009150` (BG slot 6, blue normal/cracked/magnet glow)
  3. **Anim 2** (`[0x08008194]` US / `[0x08008054]` JP): `6` frames (`0x08727910` US / `0x08728570` JP) → `0x020090F0` (BG slot 3, red elemental/poison/holy)
  4. **Anim 3** (`[0x080081B0]` US / `[0x08008070]` JP): `6` frames (`0x087279D0` US / `0x08728630` JP) → `0x02009170` (BG slot 7, blue elemental/poison/holy)
  5. **Anim 4** (`[0x080081CC]` US / `[0x0800808C]` JP): `4` frames (`0x08727A90` US / `0x087286F0` JP) → `0x02009110` (BG slot 4, red lava/special)
  6. **Anim 5** (`[0x080081E0]` US / `[0x080080A0]` JP): `4` frames (`0x08727B10` US / `0x08728770` JP) → `0x02009190` (BG slot 8, blue lava/special)

---

### 2.4 Battle Backgrounds & NetBattle Stages (`0x0801FA74` US / `0x0801F900` JP)
- **33 Area `0xF0` Battle Backgrounds (`0..=32`)**:
  - `BgAreaTableRoot`: `[[0x0801D2C0]]` → `[0x0801F248] = 0x0801FA74` (`AE2E`) | `[[0x0801D14C]]` → `[0x0801F0D4] = 0x0801F900` (`AE2J`).
  - Each 12-byte entry (`base + 12 * bg_id`) holds:
    - `+0x00`: 3-layer tileset header pointer (`3 × { size_words: u32, lz77_off: u32, vram_off: u32 }`; BG1 uses layer 0 at `vram_off = 0` → `0x06000000`, `first_tile = 0`).
    - `+0x04`: Palette block pointer (`u32` byte count at `+0x00`, BGR555 colors at `+0x04`).
    - `+0x08`: Tilemap archive pointer (`w: u8` at `+0x00`, `h: u8` at `+0x01`, layer offsets at `+0x04/+0x08/+0x0C`, LZ77 stream at `+0x10`).
- **Animation Jump Table & Scroll Callbacks**:
  - `BgAnimJumpTable`: `[0x080053EC] = 0x080053F0` (`AE2E`) / `[0x080053E8] = 0x080053EC` (`AE2J`), 33 Thumb function pointers (`0..=32`) that install `GfxAnim` descriptors via `0x08001A70` (`cmd == 0` palette animations pass `param1 = 8` **32-bit words** per palette) and assign scroll callbacks from `0x0800191C` (`+0x00` `{0,0}`, `+0x04` `{-8,-4}`, `+0x20` `{0,-4}`, `+0x34` `{0,4}`, `+0x48` `{8,0}`, `+0x5C` `{-8,0}`, `+0x70` `{-80,0}`, `+0x88` `{0,0}`).
- **NetBattle (PvP Link Battle) Background Selection (`0x0802BA1E` US / `0x0802B89A` JP)**:
  - **8 Stage BG IDs** (`0x0802B78C` US / `0x0802B608` JP): **`[0, 1, 2, 3, 5, 8, 21, 24]`** (Den Area, Gas Comp, Bomb Comp, Mother Comp, Castle Comp, Airplane Comp, Yumland Area, Netopia Area).
  - **8 Stage Weights** (`0x0802B794` US / `0x0802B610` JP): **`[32, 32, 32, 32, 32, 32, 32, 32]`** (uniform `32/256 = 1/8` probability each).
- **Map-to-Battle-BG Table (`AE2E` `0x08004458`, 16 bytes/cyberworld group `0x80..=0x94`; map name index table `0x08024C2C`, text archive `0x087D0058`)**:
  - `0` Den Area 1–3, `1` Gas Comp 1–2, `2` Bomb Comp 1–4, `3` Mother Comp 1–2, `4` Mother Comp 3–5, `5` Castle Comp 1, `6` Castle Comp 2–3, `7` Castle Comp 4–5, `8` Air Comp 1–5, `9` Lan's PC, `10` Mayl's PC, `11` Dex's PC, `12` Yai's PC, `13` Ribitta's Van, `14` Raoul's Radio, `15` Million's Bag, `16` Generic Comps (`0x8C`), `17` The Square / Den Square, `18` Koto Area / UnderKoto, `19` KotoSquare1, `20` KotoSquare2, `21` Yumland 1–2, `22` YumSquare, `23` TreasureRoom, `24` Netopia 1–3, `25` NetSquare, `26` Undernet 1–7, `27` Apart Comp 1–4, `28` Gospel Server 1–2, `29` Gospel HQ, `30` UnderSquare, `31` WWW Area 1–3, `32` Gospel Core (boss).

---

### 2.5 Battle HUD, Banners, Fonts, Chatbox & Element Icons
- **Battle Init DMA Table (`0x08005364` US / `0x08005360` JP, 9 entries + null terminator, word-counted)**:
  - `[0]` `FieldTiles`: `0x08720C10` US / `0x08721870` JP → `0x06002020`, `0x5DC0` B
  - `[1]` `FieldPalettes`: `0x087275D0` US / `0x08728230` JP → `0x020090B0`, `0x100` B
  - `[2]` `HudObjTiles`: `0x086CB648` US / `0x086CC408` JP → `0x06017000`, `0x540` B (`42` OBJ tiles):
    - `+0x000..+0x27F` (`20` tiles): `10 × 8×16` overhead actor/enemy HP digits `'0'..'9'` (1 color set, OBJ palette 11)
    - `+0x280..+0x43F` (`14` tiles): `<PAUSE>` OAM sprite (`3` OAM entries at `0x0800D418` US / `0x0800D2C4` JP, drawn at `(92, 72)` in OBJ palette 11)
    - `+0x440..+0x53F` (`8` tiles): Off-screen attack warning indicator arrows
  - `[3]` `HudSpritePal`: `0x086CC9C8` US / `0x086CD788` JP → `0x02006520`, `0x40` B (OBJ slots 11..=12)
  - `[4]` `HudEnemyPal`: `0x086C0D28` US / `0x086C1AE8` JP → `0x02006500`, `0x20` B (OBJ slot 10, overhead queued chip icons)
  - `[5]` `HudGaugeTiles`: `0x086CBE88` US / `0x086CCC48` JP → `0x06008600` (`first_tile = 0x30`), `0x6C0` B (`54` tiles):
    - `+0x000..+0x37F` (`28` tiles `0x30..0x4B`): Custom Gauge frame & fill tiles in order `{0..8, 10..16, 9, 25..27, 17..24}` (`18×2` map at `0x0800D5A8` US / `0x0800D454` JP; 4 full-flash `18×2` maps at `0x0800D610` US / `0x0800D4BC` JP)
    - `+0x380..+0x6BF` (`26` tiles `0x4C..0x65`): **13 `8×16` HUD chip-power glyphs** (`'0'..'9'`, `'+'`, `'?'`, `':'`) rendered on BG3 row 4 for queued/dimming chip power
  - `[6]` `HudHpTiles`: `0x086CBB88` US / `0x086CC948` JP → `0x0600A000` (`first_tile = 0x100`), `0x300` B (`12 × 8×16` HP box glyphs `'0'..'9'`, blank, right cap; `6×2` map at `0x0800D7B4` US / `0x0800D660` JP)
  - `[7]` `HudHpPal` (BG slot 14): `0x086CC548` US / `0x086CD308` JP → `0x02009250`, `0x20` B (`3 × 0x20` B `[normal, heal, low]` at `[0x0800D7A8]` US / `[0x0800D654]` JP)
  - `[8]` `HudTextGaugePal` (BG slot 13): `0x086CC548` US / `0x086CD308` JP → `0x02009230`, `0x20` B
- **NetBattle Custom Waiting Label (BG0 Tilemap, NOT OAM)**:
  - Loaded via DMA list `[0x0800E17C] = 0x0800E180` US / `[0x0800E028] = 0x0800E02C` JP:
    - Tiles: `0x086C0B28` US / `0x086C18E8` JP (`0x1C0` B = `7×2` = `14` tiles → `0x06008020`)
    - Palette: `0x086BFA68` US / `0x086C0828` JP (`0x20` B → `0x020091B0`, BG slot 9)
    - Map: `0x0800D3D0` US / `0x0800D27C` JP (`7×2` `u16` entries drawn on BG0 at tile `(18, 3)`: spells `"Busy."` in `AE2E`, `"選択中…"` in `AE2J`).
- **Battle Banners (`12` banners `0..=11`) & Dimming-Chip Telops (`12..=13`)**:
  - Each banner in `HudBanners` (`0x0800DFBC` US / `0x0800DE68` JP) is a `0xFF`-terminated `u8` string indexing `HudBannerOffsets` (`49 × u16` at `0x0800E090` US / `0x0800DF3C` JP) into `HudBannerFont` (`49 × 0x40 = 0xC40` B at `0x086BFAA8` US / `0x086C0868` JP).
  - Palette: IDs `2` (`megaman-deleted`) and `9` (`lose`) use `HudBannerDefeatPal` (`0x086BFA88` US / `0x086C0848` JP); all other banners use `HudBannerDefeatPal - 0x20` (`0x086BFA68` US / `0x086C0828` JP) in OBJ slot 15 (`0x020065A0`).
  - Turn/round numbers overwrite 2 `8×16` cells in OBJ VRAM (`0x060177C0 + digit_vram_off`) from `HudBannerDigits` (`10 × 0x40` B at `0x086C06E8` US / `0x086C14A8` JP).

| ID | Role | `AE2E` (`center_x, y`, `cells`) | `AE2J` (`center_x, y`, `cells`) | Digit VRAM Offset / Notes |
| :---: | :--- | :---: | :---: | :--- |
| `0` | `battle-start` | `(120, 64)`, `15` | `(120, 64)`, `15` | `<BATTLE START!>` |
| `1` | `enemy-deleted` | `(120, 64)`, `15` | `(120, 64)`, `15` | `<ENEMY DELETED>` |
| `2` | `megaman-deleted` | `(120, 64)`, `17` | `(120, 64)`, `17` | `<MEGAMAN DELETED>` US / `<ROCKMAN DELETED>` JP (defeat pal) |
| `3` | `turn-start` | `(120, 64)`, `15` | `(120, 64)`, `14` | `<START TURN  !>` (`left_x + 104` px US) / `<TURN   START!>` (`left_x + 52` px JP) |
| `4` | `hit-damage` / `judge` | `(120, 16)`, `18` | `(120, 16)`, `19` | `<DAMAGE ANALYSIS!>` US / `<HIT DAMAGE JUDGE!>` JP |
| `5` | `final-turn` | `(120, 64)`, `12` | `(120, 64)`, `12` | `<FINAL TURN>` |
| `6` | `time-up` | `(120, 64)`, `9` | `(120, 64)`, `9` | `<TIME UP>` |
| `7` | `program-advance` | `(68, 24)`, `12` | `(60, 24)`, `12` | `Program Advance` US / `プログラムアドバンス` JP |
| `8` | `win` | `(120, 64)`, `6` | `(120, 64)`, `6` | `<WIN!>` |
| `9` | `lose` | `(120, 64)`, `7` | `(120, 64)`, `7` | `<LOSE!>` (defeat pal) |
| `10` | `draw` | `(120, 64)`, `6` | `(120, 64)`, `6` | `<DRAW>` |
| `11` | `round-start` | `(120, 64)`, `16` | `(120, 64)`, `16` | `<START BATTLE  !>` (`+116` px US) / `<BATTLE    START!>` (`+72` px JP) |
| `12` | `telop-local` | `(60, 24)`, `8` | `(60, 24)`, `8` | Left dimming-chip name (`left_x = 28`, `HudFont8x16` + `HudTelopPalette`) |
| `13` | `telop-remote` | `(180, 24)`, `8` | `(180, 24)`, `8` | Right dimming-chip name (`left_x = 148`, `HudFont8x16` + `HudTelopPalette`) |

  *(Dimming-chip telops `12` and `13` render only the 8-character chip name as OAM sprites at `y = 24`; the chip's attack power and `+` bonus are drawn on BG3 row 4 via `0x0800D350` US / `0x0800D1FC` JP.)*
- **Overhead Actor HP Height**: `ActorInfoTable` (`[0x08015150] = 0x08015154` US / `[0x08014FDC] = 0x08014FE0` JP, stride `8` B): `entry[0]` (Battle MegaMan) has byte `+0x02 = 0x32` (`50` px → `dy = -50`).
- **Fonts (`8×16` Tiled 4bpp, `0x40` B = 2 tiles per glyph, fixed 8 px width)**:
  - **`HudFont8x16`**: `0x0869E650` (`AE2E`) / `0x0869F410` (`AE2J`), `0xA0` (`160`) glyphs (`0x2800` B); pixel nibbles `{0 = transparent, 2 = full 1–2 px all-around dark outline, 3 = bold ink}` (plus `4` dakuten highlight in `AE2J`). Used for PA component/result names (`0x0800B53C` / `0x0800B678` US), enemy names, active HUD chip name, and dimming-chip telops.
  - **`DialogueFont`**: `0x086965F0` (`AE2E`) / `0x086973B0` (`AE2J`), `0x200` (`512`) glyphs (`0x8000` B, covering single-byte `0x00..=0xE4` plus `0xE5`/`0xE6` extended kanji); pixel nibbles `{1 = opaque ground fill, 2 = corner antialiasing/shadow, 3 = 1 px thin ink}`. Used for chatbox dialogue (BG0 `0x0600C800`) **and** the Custom Screen 8-cell chip name (`CustomDrawChipName` `0x0800C5FC` US / `0x0800C4B4` JP → VRAM `0x0600B700`, tiles `0x1B8..0x1C7`, palette shift `0` in BG9 `CustomFramePal[0]`).
- **Chatbox (`0x08020EE0..0x08022640` US / `0x08020D6C..0x080224CC` JP)**:
  - `ChatboxTiles`: `0x086A1870` US / `0x086A2630` JP (`0x120` B = `9` border tiles → `0x0600D700`, **`first_tile = 0x2B8`**).
  - `ChatboxBgPalette`: `0x0869E5F0` US / `0x0869F3B0` JP (`0x20` B → `0x02009270`, BG slot 15).
  - `ChatboxMaps`: `0x08022E70` (with mugshot frame) & `0x08023070` (plain) in `AE2E`; `0x08022CFC` & `0x08022EFC` in `AE2J` (`32 × 8` `u16` BG0 tilemaps).
  - `ChatboxArrow`: **Rendered on BG0** (tiles `0x2C5..0x2C8` at `0x0600D8A0`, using BG palette 15 = `ChatboxBgPalette`). `3 × 0x80` B (`16×16` px = `2×2` tiles) unique frames at `0x086A1B10` US / `0x086A28D0` JP (`+0x00`, `+0x80`, `+0x100`), stepped by a 20-entry pointer table at `0x08022518` US / `0x080223A4` JP.
- **Element Icons (`5 × 0x80` B = `2×2` tiles each, order: Elec, Heat, Aqua, Wood, Null)**:
  - Folder list icons: `[0x08025FE0] = 0x087D7328` US / `[0x08025EC0] = 0x7E15C8` JP (`0x087E15C8`)
  - Chip card icons: `[0x08026E38] = 0x086CCF80` US / `[0x08026D18] = 0x086CDD40` JP (`ElementIconsPal` at `[0x08026E60] = 0x086CC9C8` US / `[0x08026D40] = 0x086CD788` JP)
  - Custom Screen BG3 icons: embedded inside `CustomAuxTiles + 0x320` (`0x086CCF80` US / `0x086CDD40` JP, VRAM tiles `0x99..0xAC`).

---

### 2.6 Custom Screen (`0x0800B840..0x0800CCE8` US / `0x0800B700..0x0800CBA0` JP, `0x08011A30` US / `0x080118BC` JP)
All Custom Screen graphics and tilemaps are byte-for-byte identical between `AE2E` and `AE2J`:
- **Custom Screen Init DMA Table (`0x0800B86C` US / `0x0800B72C` JP, 6 entries + null terminator)**:
  - `CustomWindowMap` (`[0x0800B864] = 0x086CCA08` US / `[0x0800B724] = 0x086CD7C8` JP): **`15 × 20`** `u16` entries (`600` B → `0x020349C0`).
  - `[0]` `CustomWindowTiles`: `0x086CC5A8` US / `0x086CD368` JP → `0x06008020` (`first_tile = 1`), **`0x420` B** (`33` tiles).
  - `[1]` `CustomFramePal`: `0x086CC9C8` US / `0x086CD788` JP → `0x020091B0` (BG slots 9..=10), **`0x40` B** (`2` palettes).
  - `[2]` `CustomAuxTiles`: `0x086CCC60` US / `0x086CDA20` JP → `0x06009000` (`first_tile = 0x80`..`0xD9`), **`0xB40` B** (`90` tiles: `+0x020` `8×16` power digits `'0'..'9'`, `+0x2A0` blank, `+0x2E0` `'?'`, `+0x320` 5×`2×2` element icons `0x99..0xAC`, `+0x5A0` `3×3` `OK` button `0xAD..0xB5`, `+0x6C0` `3×2×2` `ADD` button states `0xB6..0xC1`, `+0x840` picked-chip column cells `0xC2..0xC7`, `+0x900` `18` emblem tiles `0xC8..0xD9`).
  - `[3]` `CustomIconPal`: `0x086C0CE8` US / `0x086C1AA8` JP → `0x020091F0` (BG slot 11 normal + slot 12 gray), `0x40` B.
  - `[4]` `CustomCursorTiles`: `0x086CD7A0` US / `0x086CE560` JP → `0x06016E00`, `0x80` B (`4` corner tiles).
  - `[5]` `CustomCursorPal`: `0x086CC9C8` US / `0x086CD788` JP → `0x02006520` (OBJ slots 11..=12), `0x40` B.
- **Chip Codes & Empty Slot Icon**:
  - `CustomCodes` (bottom tray `8×16` yellow codes): **`27` glyphs** (`'A'..'Z'`, `'*'`, `0x6C0` B at `0x086CDF20` US / `0x086CECE0` JP), plus a separate **blank glyph** (`0x40` B at `0x086CCF00` US / `0x086CDCC0` JP).
  - `CustomSlotCodes` (vertical column `16×8` codes): **`28` glyphs** (`'A'..'Z'`, `'*'`, blank, `0x700` B at `0x086CD820` US / `0x086CE5E0` JP).
  - `CustomEmptyIcon`: `0x80` B (`2×2` tiles) at `0x086CE5E0` US / `0x086CF3A0` JP (`2×2` map `{0xB1A2, 0xB1A3, 0xB1A4, 0xB1A5}`).
- **Window Emblem**: `CustomEmblemFrames` (`4 × u32` ptrs at `0x0800CB90` US / `0x0800CA48` JP to `2×3` `u16` maps) and `CustomEmblemSteps` (`16` bytes `[0,0,0,0,0,0,0,0,0,0,0,0, 1,2,3,2]` at `0x0800CB50` US / `0x0800CA08` JP).
- **Cursor Corner Table (`CustomCursorTable`, `0x0800CC1C` US / `0x0800CAD4` JP)**:
  - `3 × u32` pointers `[slot, OK, ADD]` (`0x0800CC28, 0x0800CC48, 0x0800CC68` US / `0x0800CAE0, 0x0800CB00, 0x0800CB20` JP).
  - Each target holds `2` animation frames × `4` corners × `u32`: bits `0..7` `dx` (`i8`), bits `8..15` `dy` (`i8`), bits `16..31` GBA OAM `attr1` flip flags (`0x1000` H-flip, `0x2000` V-flip).
- **Regular Chip Animated Border (`CustomRegularTiles`)**:
  - `0x086CE660` (`AE2E`) / `0x086CF420` (`AE2J`), **`2 × 0x100 = 0x200` B** (`8` tiles = `4×2` tiles = `32×16` px per frame, streamed to `0x06016E80` = OBJ tile `0x374`).
  - Rendered at `(x = 2, y = 100)` around slot 0 by 3 wide `32×8` (`Shape=1, Size=1`) OAM entries (`0x0800CCC4` US / `0x0800CB7C` JP):
    - `(2, 100)`: tiles `0x374..0x377` (top `32×8` border)
    - `(2, 108)`: tiles `0x378..0x37B` (middle `32×8` side bars)
    - `(2, 116)`: tiles `0x374..0x377` with `attr1 |= 0x2000` (**V-flip**, reusing row 0 as the bottom `32×8` border for a total `32×24` px frame).
- **`OK` / `OK_PICKED` / `ADD` Preview Pictures (`ChipTable[0x130..0x132]`, `0x0800B9C2` US / `0x0800B882` JP)**:
  - Each picture is **`0x700` B (`8×7` = 56 tiles, `64×56` px)** + **`0x20` B** palette:
    - `OK` (`0x130`, `"NO DATA SELECTED"`): `0x0871D430` + `0x08720BB0` (`AE2E`) | `0x0871E090` + `0x08721810` (`AE2J`)
    - `OK_PICKED` (`0x131`, `"CHIP DATA TRANSMISSION"`): `0x0871BF30` + `0x08720B50` (`AE2E`) | `0x0871CB90` + `0x087217B0` (`AE2J`)
    - `ADD` (`0x132`, `"ADDITIONAL CHIP DATA"`): `0x0871B830` + `0x08720B30` (`AE2E`) | `0x0871C490` + `0x08721790` (`AE2J`)

---

### 2.7 M4A Sound Engine & Core Battle SFX (`0x08000578..0x080005C4`, `0x080E71B4` US / `0x080E7090` JP)
- **Engine Entry Points & Tables**:
  - `SoundInit`: `0x08000578` → `m4aSoundInit` (`0x080E71B4` US / `0x080E7090` JP), `m4aSoundMode(0x0093D400)` (`[0x080E71A4]` US / `[0x080E7080]` JP: 9-bit DAC, master vol 13, 4 DirectSound channels, `13379` Hz).
  - `PlaySFX(sfx_id)`: `0x08000598` (both ROMs) → `m4aSongNumStart` (`0x080E71C0` US / `0x080E709C` JP).
  - `PlayMusic(song_id)`: `0x080005A8` (if not already playing; `0x080005B8` restarts unconditionally).
  - `mPlayTable`: `0x080F3718` (`AE2E`) / `0x080F35F4` (`AE2J`), **32 players** (`0..=31`): `player 31` (`0x030078C0`, 8 tracks) plays BGM; `players 0..=30` play SFX.
  - `gSongTable`: `0x080F3898` (`AE2E`) / `0x080F3774` (`AE2J`), **304 entries (`0..=303` / `0x000..=0x12F`)** (`225` active songs with identical `(tracks, player)` assignment in US & JP: **38 BGM** at `0x00..=0x25` on `player 31`, `0x26..=0x63` dummy, and **187 SFX** across `0x64..=0x12F` on `players 0..=30`).
- **Verified Core Battle & Custom Screen SFX IDs** (identical in `AE2E` and `AE2J`):

| SFX ID | Dec | Player | Verified Call Site (`AE2E`) | Description |
| :---: | :---: | :---: | :---: | :--- |
| `0x65` | `101` | `28` | `0x08020CCA` | Dialogue text blip |
| `0x66` | `102` | `8` | `0x0800B10A` / `0x0800B128` | Custom chip description (`R`) open / close |
| `0x69` | `105` | `8` | `0x0800A700` / `0x0800A7CE` | Custom Screen cursor move |
| `0x6A` | `106` | `8` | `0x0800A8EC` | Custom Screen chip select |
| `0x6B` | `107` | `8` | `0x0800A92A` | Custom Screen chip cancel / deselect |
| `0x6C` | `108` | `8` | `0x0800A8FA` | Custom Screen invalid chip / insufficient gauge buzzer |
| `0x6D` | `109` | `8` | `0x0800ACF0` / `0x0800AEEC` | Custom Screen `OK` / `ADD` confirm |
| `0x6E` | `110` | `13` | `0x0808651E` | MegaBuster normal shot |
| `0x6F` | `111` | `6` | `0x08082B9C` | Enemy / virus damage hit intake |
| `0x70` | `112` | `5` | `0x08082BC0` / `0x080BA502` | Virus / Navi deleted explosion |
| `0x71` | `113` | `2` | `0x08085BA0` | MegaMan hurt |
| `0x72` | `114` | `3` | `0x080837F4` / `0x08011B12` | HP Recovery (`Recov10..300`) & PA flash |
| `0x73` | `115` | `1` | `0x08085770` | MegaMan battle appear / warp-in |
| `0x74` | `116` | `27` | `0x08086686` | Cannon fire (`Cannon`, `HiCannon`, `M-Cannon`) |
| `0x75` | `117` | `26` | `0x080868F2` | Sword slash (`Sword`, `WideSwrd`, `LongSwrd`, elemental blades) |
| `0x76` | `118` | `11` | `0x080BA4F2` / `0x080BB7F0` | Bomb / projectile explosion |
| `0x77` | `119` | `25` | `0x0808680C` | Bomb / lob throw (`MiniBomb`, `LilBomb`, `CrosBomb`, `BigBomb`) |
| `0x78` | `120` | `24` | `0x080A68A0` | `AreaGrab` / `PanlGrab` falling seed |
| `0x79` | `121` | `23` | `0x080A6900` | `AreaGrab` / `PanlGrab` panel-steal impact & `PanlOut` swing |
| `0x7B` | `123` | `14` | `0x0800828A` | Panel crack / break |
| `0x7D` | `125` | `24` | `0x08086748` | ShotGun / V-Gun / CrossGun / Spreader shot |
| `0x7F` | `127` | `23` | `0x0808732C` / `0x08088B58` | GutPunch / Fist / KnightMan heavy impact (MegaBuster uses `0x6E` for both uncharged & charged shots) |
| `0x80` | `128` | `22` | `0x08083C12` | Heat / lava damage burn (`50` HP lava panel & `Fire` pillar) |
| `0x8F` | `143` | `17` | `0x080BE03C` / `0x080BE08E` | Barrier / Aura activate & loop pulse |
| `0x92` | `146` | `27` | `0x0808510E` / `0x08085F92` | Style Change transform / revert |
| `0x93` | `147` | `26` | `0x08084D78` | Barrier / Invis fade & `Poltrgst` obstacle lift |
| `0xB5` | `181` | `9` | `0x08085A20` | Buster charge start (looping on `player 9`; no extra SFX on full charge) |
| `0xB6` | `182` | `16` | `0x08083BAE` | `Invis` activate |
| `0xBE` | `190` | `8` | `0x0800A566` | Custom Screen open |
| `0xC7` | `199` | `7` | `0x080043CA` | Battle encounter start |
| `0xC8` | `200` | `0` | `0x0800CED4` | Custom Gauge full chime |
| `0xCA` | `202` | `8` | `0x08011A9E` | Program Advance component roll tick |
| `0xCB` | `203` | `7` | `0x08011B00` | Program Advance failed fizzle |
| `0xCC` | `204` | `7` | `0x08011AE6` | Program Advance formed ascending chime |
| `0xD6` | `214` | `15` | `0x08086954` | ShadowSwrd / Muramasa slash |
| `0xD7` | `215` | `4` | `0x0800CDF0` | Low HP danger alarm |
| `0xDF` | `223` | `24` | `0x0800B6A0` | Custom Screen `ADD` slot reveal |
| `0xE3` | `227` | `8` | `0x080072A6` / `0x0800B5AC` | Custom Screen chip slot deal |
| `0xED` | `237` | `10` | `0x080AD938` | Large explosion / heavy damage impact |
| `0x112` | `274` | `6` | `0x08001234` | Guard / Tink (invulnerable / shielded metallic clang) |
| `0x124` | `292` | `21` | `0x08083C4E` / `0x08085614` | Ice Freeze encase |
| `0x125` | `293` | `20` | `0x08083C8A` / `0x080C7B9C` | Ice shatter & `Poltrgst` thrown-obstacle impact |
| `0x127` | `295` | `18` | `0x08011586` / `0x0808381E` | Anti-trap (`AntiDmg` / `AntiRecv` / `BodyGrd`) trigger chime |
