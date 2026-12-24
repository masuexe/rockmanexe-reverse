# Rockman EXE Operate Shooting Star (`B6XJ`) vs Rockman EXE (`AREJ`) Diff & Mechanics Reference

> **Scope**: Verified ROM diff comparing *Rockman EXE Operate Shooting Star* (`B6XJ`, `exe1oss.nds`) against *Rockman EXE* (`AREJ`, `exe1.gba`). Every table offset, chip parameter, Program Advance recipe, overlay handler, frame count, and rule diff below comes directly from binary table comparison (`python3 scripts/oss_re.py diff-exe1`) and ARM/Thumb disassembly (`OV0`, `OV8`, `OV9`, `OV10`).

---

## 1. Memory Layout & Core Table Anchors (`AREJ` vs `B6XJ`)

| Asset / Region | `AREJ` (`exe1.gba`) | `B6XJ` (`exe1oss.nds`) | Verified Size / Layout |
| :--- | :--- | :--- | :--- |
| `OV0` (Battle / Core Overlay) | ROM `0x08000000` | RAM `0x0204E0A0` | `0xB5280` (`742016`) B |
| `OV8` (Field / Flags Overlay) | ROM `0x08000000` | RAM `0x021A42E0` | `0xCF660` (`849504`) B |
| `OV9` (Combat Actors / Attacks / PAs) | ROM `0x08000000` | RAM `0x021A42E0` | `0x10C060` (`1097824`) B |
| `OV10` (Folder Editor Overlay) | ROM `0x08000000` | RAM `0x021A42E0` | `0x95580` (`611712`) B |
| `ChipTable` | `0x08007D3C` (`240 x 0x1C` B) | `OV0 @ 0x02082E44` (`240 x 0x20` B) | `240` entries (`0..=239`); `0x02084C44` begins unrelated `u16` data |
| `ChipNames` | `0x0869B6D4` | `OV0 @ 0x020B017C` | `240` `u16` offsets, `0xE7`-terminated custom glyphs |
| `ChipDescriptions` | `0x0869C3D8` | `OV0 @ 0x020AE644` | `240` `u16` offsets |
| `ProgramAdvanceTable` | `0x0807C910` (`41 + 7 + 34 = 82`) | `OV9 @ 0x021D0088` (`42 + 93 + 34 = 169`) | `[PA3, PA4, PA5]` pointer triplet |
| `MegaManArmorMatrix` | `0x08002F22` (`u8[25]`) | `OV0 @ 0x02085548` (`u8[25]`) | Identical `5 x 5` byte values |
| `DimJumpTable` | `0x080063D0` (`52` entries) | `OV0 @ 0x02084D88` (`59` entries) / `OV9 @ 0x021D1DC8` (`65` entries) | Setup JT `[0..=58]` in `OV0` (`0x0206C294`) + Dimming exec JT `[0..=64]` in `OV9` (`0x021B3C10`) |
| `em00atkJumpTable` | `0x08057440` | `OV9 @ 0x021D0568` (`30` entries; `Act00` Guard sub-JT at `OV0 0x02085ADC`) | MegaMan chip action dispatch (`fam * 4`) |
| `ActTable` (Enemy / Navi AI) | `0x080031F0` | `OV0 @ 0x020855B4` | Includes `Act[79, 83..86, 100, 115]` |
| `gAttackJumpTable` | `0x080034F4` | `OV0 @ 0x0207D1FC` | Pool 2 attack handlers (`0x00..0x64`+) |
| `EnemyStats` | `0x08009DA0` (`161 x 0x20` B) | `OV0 @ 0x02085D80` (`165 x 0x20` B) | Includes `161..164` (`ClockMan1..3`, `SS MegaMan`) |

### `B6XJ` `ChipTable` Record Layout (`0x20` Bytes vs `AREJ` `0x1C` Bytes)

| Offset | Type | Field (`B6XJ`) | Diff vs `AREJ` (`0x1C` B) |
| :--- | :--- | :--- | :--- |
| `+0x00..+0x04` | `u8[5]` | `codes` (`0..=25` = `A..Z`, `0x1B` = `*`, `0xFF` = none) | Identical layout; `*` (`0x1B` / `27`) activated in `B6XJ` |
| `+0x05` | `u8` | `element` (`0` Null, `1` Elec, `2` Fire, `3` Aqua, `4` Wood) | `0` changes across all `240` entries |
| `+0x06` | `u8` | `family_idx << 2` (upper 6 bits) + flags (low 2 bits `0..3`) | `62` entries changed (`54` moved into `fam = 13`, `8` non-13 remapped) |
| `+0x07` | `u8` | `subfamily` | `61` entries changed (reindexed `fam = 13` + new chips) |
| `+0x08` | `u8` | `rarity` (`0..=4`, `255` = unobtainable/XX) | `14` entries changed |
| `+0x09` | `u8` | `library_num` (`1..=181`, `255` = non-library) | `6` entries changed (`176 -> 181` total chips) |
| `+0x0A` | `u16` | `sort_key` | `161` entries changed |
| `+0x0C` | `u16` | `lock_on_cat` (**new 2-byte field**, values `0..=4`) | Inserted field (`43` chips have nonzero `1..=4`) |
| `+0x0E` | `u16` | `atk` (shifted by `+2` B from `AREJ +0x0C`) | `47` entries changed |
| `+0x10` | `u16` | `legacy_pad` (shifted from `AREJ +0x0E`, `204` on new slots) | `0` changes on shared entries |
| `+0x12` | `u16` | `art_overlay_id` | Logical `gOverlayMap` index (`777..=957` chip art -> `OVT9 771..=951`, `958` = blank/XX -> `OVT9 952`) | Replaces `AREJ +0x10` low-16 GBA ROM icon ptr on all `240` rows |
| `+0x14..+0x1F` | `u32[3]` | Asset / Nitro resource identifiers | Replaces `AREJ +0x12..+0x1B` GBA ROM icon/art/pal ptrs |

---

## 2. Programmatic 240-Chip `ChipTable` Diff (`AREJ` vs `B6XJ`)

Programmatic comparison of all `240` slots (`0..=239`) yields exact diff counts across every field. Note that **`element` has `0` changes** across all `240` chips, and **`legacy_pad` has `0` changes**. Entries `>= 240` do not exist (`0x02084C44` contains unrelated `u16` pairs).

### Summary Counts (`240` Entries)

- `codes`: `54` changed (`49` existing chips modified + `5` newly populated Navi chips)
- `element`: `0` changed
- `family`: `62` changed (`54` moved into `fam = 13` Dimming dispatch + `8` outside `fam = 13`)
- `subfamily`: `61` changed
- `rarity`: `14` changed
- `library_num`: `6` changed (total Standard/Navi library grows from `176` to `181`)
- `sort_key (+0x0A)`: `161` changed
- `lock_on_cat (+0x0C)`: `43` chips populated (`Cat 1 = 12`, `Cat 2 = 20`, `Cat 3 = 3`, `Cat 4 = 8`)
- `atk (+0x0E)`: `47` changed
- `art_overlay_id (+0x12)`: `240` entries migrated to logical `gOverlayMap` card-art overlay indices (`777..=958`; `icon_ptr` is at `+0x14`)

### A. All `54` Code Changes (`AREJ` -> `B6XJ`)

Asterisk `*` corresponds to byte `0x1B` (`27`). All [39 chips gaining `*`](notes/chips-and-dispatch.md#card-codes) (plus `10` code-rebalanced/repurposed entries and `5` new Navi chips) appear below.

| ID | Chip Name | `AREJ` Codes | `B6XJ` Codes | Note |
| :---: | :--- | :--- | :--- | :--- |
| `11` | `Bubbler` | `AKLPS` | `AKPS*` | Gained `*`, lost `L` |
| `12` | `Heater` | `CFGKO` | `FGKO*` | Gained `*`, lost `C` |
| `13` | `MiniBomb` | `CEJLP` | `CEJL*` | Gained `*`, lost `P` |
| `14` | `Shotgun` | `KMNQR` | `KMNR*` | Gained `*`, lost `Q` |
| `15` | `CrossGun` | `CEFJK` | `EFJK*` | Gained `*`, lost `C` |
| `19` | `FireTowr` | `EFLMT` | `EFMT*` | Gained `*`, lost `L` |
| `20` | `AquaTowr` | `ACGHR` | `CGHR*` | Gained `*`, lost `A` |
| `21` | `WoodTowr` | `BCHKN` | `BCKN*` | Gained `*`, lost `H` |
| `44` | `Thunder1` | `AEGHS` | `AGHS*` | Gained `*`, lost `E` |
| `45` | `Thunder2` | `BCFIL` | `CFIL*` | Gained `*`, lost `B` |
| `49` | `Snakegg1` | `BEGMN` | `BEMN*` | Gained `*`, lost `G` |
| `50` | `Snakegg2` | `CEHNP` | `CENP*` | Gained `*`, lost `H` |
| `52` | `Hammer` | `AFIMQ` | `AFIM*` | Gained `*`, lost `Q` (`ATK 100 -> 220`, `rar 1 -> 2`) |
| `55` | `BodyBurn` | `EFKMN` | `EFKM*` | Gained `*`, lost `N` (`ATK 100 -> 180`) |
| `64` | `X-Panel1` | `BDGLS` | `BGLS*` | Gained `*`, lost `D` |
| `65` | `X-Panel3` | `BDGLS` | `BGLS*` | Gained `*`, lost `D` |
| `67` | `Recov10` | `ACEGL` | `ACEL*` | Gained `*`, lost `G` |
| `68` | `Recov30` | `ACEGL` | `BCDL*` | Rebalanced + gained `*` |
| `69` | `Recov50` | `ACEGL` | `CMLS*` | Rebalanced + gained `*` |
| `70` | `Recov80` | `ACEGL` | `CENL*` | Rebalanced + gained `*` |
| `71` | `Recov120` | `ACEGL` | `FHRL*` | Rebalanced + gained `*` |
| `72` | `Recov150` | `ACEGL` | `DKOLM` | Rebalanced codes (`DKOLM`) |
| `73` | `Recov200` | `ACEGL` | `IJLNQ` | Rebalanced codes (`IJLNQ`) |
| `74` | `Recov300` | `ACEGL` | `GLOPT` | Rebalanced codes (`GLOPT`) |
| `76` | `Steal` | `AELPS` | `AELS*` | Gained `*`, lost `P` |
| `79` | `Geddon1` | `FHJLN` | `HJLN*` | Gained `*`, lost `F` |
| `80` | `Geddon2` | `ABEIK` | `ABEKQ` | Lost `I`, gained `Q` |
| `88` | `Repair` | `AGHKS` | `AGHS*` | Gained `*`, lost `K` (`rar 0 -> 1`) |
| `91` | `Cloud` | `BGHOR` | `BHOR*` | Gained `*`, lost `G` (`ATK 30 -> 60`) |
| `92` | `Cloudier` | `ADIMP` | `AIMP*` | Gained `*`, lost `D` (`ATK 50 -> 80`) |
| `94` | `IceCube` | `ACILM` | `ACIM*` | Gained `*`, lost `L` |
| `95` | `RockCube` | `BEGMO` | `BGMO*` | Gained `*`, lost `E` |
| `100` | `Invis1` | `IJLOQ` | `IJLQ*` | Gained `*`, lost `O` |
| `105` | `Remobit1` | `ACFNO` | `ACNO*` | Gained `*`, lost `F` (`rar 0 -> 1`) |
| `106` | `Remobit2` | `BDEHI` | `BDEI*` | Gained `*`, lost `H` (`rar 0 -> 2`) |
| `112` | `RingZap1` | `GHMNP` | `GHNP*` | Gained `*`, lost `M` |
| `113` | `RingZap2` | `CEGJL` | `CEJL*` | Gained `*`, lost `G` |
| `118` | `SloGauge` | `HKNOQ` | `Q*` | Pruned to `Q*` (`rar 1 -> 2`) |
| `119` | `FstGauge` | `ACELN` | `A*` | Pruned to `A*` (`rar 1 -> 3`) |
| `124` | `Mine1` | `GHMNP` | `GHMN*` | Gained `*`, lost `P` |
| `125` | `Mine2` | `CEGJL` | `CEJL*` | Gained `*`, lost `G` |
| `147` | `Barrier` | `DFMRS` | `*` | Changed to `*`-only; updated `LifeSavr` PA3 recipe |
| `151..153` | `ShadoMan` / `V2` / `V3` | `S` | `T` | Recoded `S -> T` (`ATK` reduced by `-20` each) |
| `154..156` | `ClockMan` / `V2` / `V3` | *(none)* | `C` | New Navi chips (`lib 176..178`, `icon 910..912`) |
| `163` | `GutsMan` | `G` | `G*` | Gained `*` (`GtsShoot` PA3 updated for `163[*]`) |
| `184..186` | `SkullMan` / `V2` / `V3` | `S` | `D` | Recoded `S -> D` |
| `200` | `SS Rockman` (`SSロックマン`) | *(none)* | `S` | New Navi chip (`lib 179`, `icon 956`, `ATK 100`) |
| `201` | `Rogue` (`ブライ`) | *(none)* | `B` | New Navi chip (`lib 181`, `icon 957`, `ATK 60`) |

### B. All `47` ATK Changes (`AREJ` -> `B6XJ`)

| ID | Chip Name | `AREJ` ATK | `B6XJ` ATK | Delta |
| :---: | :--- | :---: | :---: | :---: |
| `6` | `LongSwrd` | `80` | `100` | `+20` |
| `7` | `LilBomb` | `50` | `80` | `+30` |
| `8` | `CrosBomb` | `70` | `80` | `+10` |
| `25` | `FireSwrd` | `100` | `120` | `+20` |
| `26` | `ElecSwrd` | `120` | `130` | `+10` |
| `28` | `GutsPnch` | `60` | `160` | `+100` |
| `29` | `IcePunch` | `80` | `150` | `+70` |
| `36` | Internal SS Lock-On Attack (`XX`) | `60` | `100` | `+40` |
| `43` | `Howitzer` | `150` | `200` | `+50` |
| `52` | `Hammer` | `100` | `220` | `+120` |
| `55` | `BodyBurn` | `100` | `180` | `+80` |
| `58..60` | `Ratton1..3` | `80 / 100 / 120` | `90 / 110 / 130` | `+10` each |
| `91..92` | `Cloud` / `Cloudier` | `30 / 50` | `60 / 80` | `+30` each |
| `148..150` | `PharoMan` / `V2` / `V3` | `100 / 120 / 140` | `120 / 140 / 160` | `+20` each |
| `151..153` | `ShadoMan` / `V2` / `V3` | `80 / 90 / 100` | `60 / 70 / 80` | `-20` each |
| `154..156` | `ClockMan` / `V2` / `V3` | `0` | `120 / 140 / 160` | New Navi |
| `161..162` | `Roll2` / `Roll3` | `80 / 100` | `100 / 140` | `+20 / +40` |
| `169..171` | `WoodMan` / `V2` / `V3` | `60 / 80 / 100` | `70 / 100 / 130` | `+10 / +20 / +30` |
| `172..174` | `FireMan` / `V2` / `V3` | `100 / 120 / 150` | `110 / 140 / 180` | `+10 / +20 / +30` |
| `181..183` | `IceMan` / `V2` / `V3` | `60 / 80 / 100` | `80 / 100 / 120` | `+20` each |
| `187..189` | `ColorMan` / `V2` / `V3` | `90 / 110 / 130` | `120 / 140 / 160` | `+30` each |
| `193..195` | `SharkMan` / `V2` / `V3` | `90 / 110 / 130` | `110 / 130 / 150` | `+20` each |
| `200` | `SS Rockman` | `60` | `100` | New Navi (`+40` over `AREJ` placeholder) |
| `232` | `BgStrait` (PA) | `250` | `350` | `+100` |
| `235` | `GtsShoot` (PA) | `500` | `400` | `-100` |
| `238` | `Double Rockman` (PA) | `0` | `500` | New PA |
| `239` | `Double Hero 2` (PA) | `0` | `450` | New PA |

*(Notice `201` `Rogue` had `ATK = 60` in both `AREJ` placeholder slot `201` and `B6XJ` populated slot `201`, so `201` is not in the `47`-entry ATK delta list.)*

### C. All `14` Rarity Changes, `6` Library Changes & Repurposed Slots

- **Rarity (`14`)**: `52 Hammer` (`1 -> 2`), `88 Repair` (`0 -> 1`), `105 Remobit1` (`0 -> 1`), `106 Remobit2` (`0 -> 2`), `107 Remobit3` (`0 -> 3`), `118 SloGauge` (`1 -> 2`), `119 FstGauge` (`1 -> 3`), `154..156 ClockMan1..3` (`255 -> 4`), `200 SS Rockman` (`255 -> 4`), `201 Rogue` (`255 -> 4`), `238 Double Rockman` (`255 -> 0`), `239 Double Hero 2` (`255 -> 0`).
- **Library Numbers (`6`)**: `154..156 ClockMan1..3` (`255 -> 176..178`), `200 SS Rockman` (`255 -> 179`), `199 Bass` (`176 -> 180`), `201 Rogue` (`255 -> 181`). Total library expands from `176` to `181`.
- **Non-`fam = 13` Repurposed / `XX` Slots (`8`)**:
  - `35`: `fam 63/sub 0 -> fam 6/sub 1`, `codes = []`, `atk = 0`, `lock = 0`, `rar = 255`, `lib = 255`, `icon = 958`, `ChipNames[35]` = `XX` (`76 76 E7`) (internal `Act00_Chip06_Guard` slot `sub = 1` for SS `Y` Shield).
  - `36`: `fam 63/sub 0 -> fam 9/sub 3`, `codes = []`, `atk = 100`, `lock = 2`, `rar = 255`, `lib = 255`, `icon = 958`, `ChipNames[36]` = `XX` (`76 76 E7`) (internal `Act00_Chip09_TowerPunch` Lock-On sword slot).
  - `144`: `fam 8/sub 0 -> fam 63/sub 0` (unused `XX` slot moved cleanly out of `Wave` family `8` into `XX` family `63`; remaining `18` `fam = 63` `XX` slots in `B6XJ` are `47, 48, 53, 54, 56, 57, 66, 75, 77, 78, 81, 89, 90, 96, 104, 120, 143, 144`).
  - `154..156`: `fam 63/sub 0 -> fam 16/sub 49..51` (`ClockMan`, `ClockMan V2`, `ClockMan V3`).
  - `200`: `fam 63/sub 0 -> fam 16/sub 52` (`SS Rockman`).
  - `201`: `fam 63/sub 0 -> fam 16/sub 53` (`Rogue`).
- **Standard & PA Chips Consolidated into `fam = 13` Dimming Dispatch (`54` entries)**:
  - `67..74` (`Recov10..300`, `fam 12/sub 0..7 -> fam 13/sub 49..56`)
  - `79..80` (`Geddon1..2`, `fam 22/sub 0..1 -> fam 13/sub 59..60`)
  - `84..87` (`LifeAura..WoodAura`, `fam 10/sub 4..7 -> fam 13/sub 61..64`)
  - `108..111` (`BstrGard..BstrPnch`, `fam 21/sub 0..3 -> fam 13/sub 71..74`)
  - `130..132` (`BblWrap1..3`, `fam 10/sub 1..3 -> fam 13/sub 65..67`)
  - `146` (`LeafShld`, `fam 10/sub 8 -> fam 13/sub 68`), `147` (`Barrier`, `fam 10/sub 0 -> fam 13/sub 69`)
  - `202..221` (`Z-Canon1..O-Lance`, `fam 15/sub 0..19 -> fam 13/sub 75..94`)
  - `222..229` (`B-Bomb..S-Quake`, `fam 20/sub 0..7 -> fam 13/sub 95..102`)
  - `230` (`PwrCanon`, `fam 14/sub 0 -> fam 13/sub 70`)
  - `238` (`Double Rockman`, `fam 63/sub 0 -> fam 13/sub 57`)
  - `239` (`Double Hero 2`, `fam 63/sub 0 -> fam 13/sub 58`)
- **Decoded OSS `ChipNames` (`OV0 @ 0x020B017C`) for New / Repurposed Entries**:
  - `35`, `36`, `144`: `76 76 E7` (`XX` placeholder)
  - `154`: `12 35 59 12 29 3A E7` (`クロックマン`, `ClockMan`)
  - `155`: `12 35 59 12 29 3A 74 03 E7` (`クロックマン V2`, `ClockMan V2`)
  - `156`: `12 35 59 12 29 3A 74 04 E7` (`クロックマン V3`, `ClockMan V3`)
  - `200`: `71 71 35 59 12 29 3A E7` (`SSロックマン`, `SS Rockman`)
  - `201`: `4C 31 0C E7` (`ブライ`, `Rogue`)
  - `238`: `45 4C 33 35 59 12 29 3A E7` (`ダブルロックマン`, `Double Rockman`)
  - `239`: `45 4C 33 25 5E 35 5E 03 E7` (`ダブルヒーロー2`, `Double Hero 2`)

### D. All `43` `lock_on_cat` (`+0x0C`) Populated Chips

| Category | Count | `ChipTable` IDs (`+0x0C`) | Behavior (`OV0 @ 0x02070AC8`, `0x02085D58`) |
| :---: | :---: | :--- | :--- |
| `Cat 1` | `12` | `1..3` (`Cannon..M-Cannon`), `10..12` (`Spreader..Heater`), `14..15` (`Shotgun`, `CrossGun`), `31` (`Dash`), `37..39` (`TriArrow..TriLance`) | Cursor target only (`0x02085D6D = [0x7F]`; no warp before firing, `0x0206F40A`) |
| `Cat 2` | `20` | `4..6` (`Sword..LongSwrd`), `16..18` (`ShokWave..DynaWave`), `25..27` (`FireSwrd..AquaSwrd`), `28..30` (`GutsPnch..FtrSword`), `32..33` (`KngtSwrd`, `HeroSwrd`), `36` (Internal SS Attack), `52` (`Hammer`), `58..60` (`Ratton1..3`), `136` (`Muramasa`) | Warps ahead of locked enemy (`dx = -1, -2, -3, -4, -5`, `0x02085D6E`) if destination panel exists and is valid |
| `Cat 3` | `3` | `40..42` (`Typhoon`, `Huricane`, `Cyclone`) | Warps ahead of locked enemy (`dx = -2, -3, -4, -5`, `0x02085D74`) |
| `Cat 4` | `8` | `7..9` (`LilBomb..BigBomb`), `13` (`MiniBomb`), `22..24` (`Quake1..3`), `43` (`Howitzer`) | Warps ahead of locked enemy (`dx = -3, -4, -5`, `0x02085D79`) |

---

## 3. Programmatic `ProgramAdvanceTable` Diff (`AREJ` vs `B6XJ`)

`ProgramAdvanceTable` (`OV9 @ 0x021D0088`) expands from **`82`** total recipes (`41 + 7 + 34`) in `AREJ` (`0x0807C910`) to **`169`** total recipes (`42 + 93 + 34`) in `B6XJ` (`PA3 @ 0x021D0730`, `PA4 @ 0x021D0884`, `PA5 @ 0x021D0C28`). Note that `PA3` entries use an `8`-byte stride (`3 x {u8 id, u8 code} + u16 pa_id`), `PA4` uses a `10`-byte stride (`4 x {u8 id, u8 code} + u16 pa_id`), and `PA5` uses a `12`-byte stride (`5 x {u8 id, u8 code} + u16 pa_id`).

### Summary Table

| Table | Address (`B6XJ`) | `AREJ` Count | `B6XJ` Count | Removed | Added |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `PA3` (3-chip, `8` B) | `OV9 @ 0x021D0730` | `41` | `42` | `3` | `4` |
| `PA4` (4-chip, `10` B) | `OV9 @ 0x021D0884` | `7` | `93` | `0` | `86` |
| `PA5` (5-chip, `12` B) | `OV9 @ 0x021D0C28` | `34` | `34` | `0` | `0` |
| **Total** | | **`82`** | **`169`** | **`3`** | **`90`** |

### Exact PA Recipe Diffs

1. **`PA3` (`41 -> 42`, `-3 / +4`)**:
   - **Removed (`3`)**: `LifeSavr` (`236`) recipes using `Barrier[147] R + AquaAura[85] R + Roll / Roll2 / Roll3 [160..162] R` (because `Barrier` became `*`-only).
   - **Added (`4`)**:
     - `LifeSavr` (`236`, `3` recipes): `Barrier[147] * + AquaAura[85] R + Roll[160] R / Roll2[161] R / Roll3[162] R`
     - `GtsShoot` (`235`, `1` recipe, ATK nerfed `500 -> 400`): `MetGuard[34] G + Dash[31] G + GutsMan[163] *`
2. **`PA4` (`7 -> 93`, `-0 / +86`)**:
   - **`PwrCanon` (`230`, `+4` `*` variants)**:
     - `Shotgun[14] K + CrossGun[15] * + Spreader[10] K + M-Cannon[3] K`
     - `Shotgun[14] * + CrossGun[15] K + Spreader[10] K + M-Cannon[3] K`
     - `Shotgun[14] * + CrossGun[15] * + Spreader[10] K + M-Cannon[3] K`
     - `Shotgun[14] * + CrossGun[15] * + Spreader[10] L + M-Cannon[3] L`
   - **4-Chip Omega (`O-*`) Variants (`212..221`, `+80` recipes = `8` per PA)**:
     - Every Omega PA (`O-Canon1..3 [212..214]`, `O-Spread [215]`, `O-Raton1..3 [216..218]`, `O-Arrow [219]`, `O-Spear [220]`, `O-Lance [221]`) gained `8` 4-chip ascending recipes across its base 5-code span `[c0, c1, c2, c3, c4]` (`c0 c0 c1 c2`, `c0 c1 c2 c2`, `c0 c1 c2 c3`, `c1 c1 c2 c3`, `c1 c2 c3 c3`, `c1 c2 c3 c4`, `c2 c2 c3 c4`, `c2 c3 c4 c4`). Thus all `10` Omega PAs activate from either `4` or `5` matching chips.
   - **New OSS Program Advances (`+2`)**:
     - **`Double Rockman` (`238`, `500` ATK)**: `Barrier[147] * + FtrSword[30] S + BstrSwrd[110] S + SS Rockman[200] S` -> `DimSetup[54]` (`0x021B7B94`) / `gDimmingChipJumpTable[57]` (`0x021B4740`) -> `Act[100]` (`0x021CF8F4`)
     - **`Double Hero 2` (`239`, `450` ATK)**: `FtrSword[30] B + KngtSwrd[32] B + HeroSwrd[33] B + Rogue[201] B` -> `DimSetup[55]` (`0x021B7C90`) / `gDimmingChipJumpTable[58]` (`0x021B4768`) -> `Act[79]` (`0x021CCB84`)
3. **`PA5` (`34 -> 34`, unchanged)** and **Timers / Queues (unchanged vs `AREJ`)**:
   - `Zeta / Omega` table (`OV9 @ 0x021D1F28`, `20 x 4` B): **`300` frames** (`0x012C`) for Zeta (`202..211`), **`600` frames** (`0x0258`) for Omega (`212..221`).
   - `Beta / Sigma` burst queues (`OV9 @ 0x021D24D4`, `8 x 10` B): **`6`** queued chips (`2+2+2`) for Beta (`222..225`), **`9`** queued chips (`3+3+3`) for Sigma (`226..229`).

---

## 4. OSS Rules & Mechanics Diffs vs EXE1

### A. Folder Building Rules (`OV10 @ 0x021A64E0`, `0x021A6AB8`)

| Rule | `AREJ` (EXE1) | `B6XJ` (OSS) | Verification |
| :--- | :--- | :--- | :--- |
| Folder Size | `30` chips | `30` chips | `0x021A64FE: cmp r0, #0x1E (30)`, `0x021A6AF4: cmp r2, #0x1E` |
| Max Copies per Standard Chip | `10` | **`5`** | `0x021A6AEC: cmp r3, #5; bge 0x021A6AFC` |
| Max Copies per Navi Chip | `5` (shared with Standard/Navi cap) | **`1` per Navi ID** | `0x021A6AC6: cmp r7, #0x94 (148)` + `0x021A6ACC: cmp r7, r4; beq 0x021A6AFC` (`r1 = 6`) |
| Max Total Navi Chips | `5` (`id >= 148`) | **`5`** (`id >= 148`) | `0x021A6AE0: cmp r0, #5; bge 0x021A6AFC` (`r1 = 5`) |
| `*` Code Wildcard | Absent | **Present (`39` chips)** | `CustomCanSelectChip` (`0x020681E4`): `0x02068214/822E/8236` match code `0x1B` (`*`) |

*(Replacing an existing Navi chip already in the target slot skips incrementing the total Navi counter at `0x021A6AD8: cmp r5, #0x94`.)*

### B. Custom Screen, `ADD` Limit & `L` Escape (`OV0 @ 0x02067300..0x02068300`)

1. **`ADD` Hand Size Cap Reduced (`15` -> `10`)**:
   - In `AREJ`, `ADD` raised `[gBattleState+0x10]` by `+5` up to `15` (`5 -> 10 -> 15`).
   - In `B6XJ`, `CustomAddConfirm` (`0x02067538`) tests `cmp r1, #0xA (10); bge 0x0206756A` (`0x02067562`) AND `CustomExit` (`0x02067834..0x0206783E`) adds `+5` clamped at **`10`** (`cmp r0, #0xB; bmi ...; mov r0, #10`). Thus `ADD` scales `5 -> 10` (one `ADD` maximum), still skips `0x020681BC` hand discard, still clears queued chips (`0x0206757E..0x020675A0`), and offsets dialogue by `+0x10` when `0x0205CE1C` detects Shooting Star MegaMan form.
2. **`L` Button Escape Activated on Custom Screen (`0x02067F58` -> `0x020676F0` -> `0x02067F74`)**:
   - Unlike `AREJ`/`AREE` (where state `0x18` was unreachable dead code and `L` did nothing), `B6XJ` checks `keys & 0x0200` (`L`) at `0x0206750C -> 0x02067F58`, enters `CustomJT[6]` (`0x18`, `0x020676F0`), blocks unrunnable/wireless fights (`[0x020B9C18] & 0x8F`), prompts Yes/No (`0x02067710`), and evaluates **`CanFlee` (`0x02067F74`)**:
     - Checks `[gBattleState+0x84]` (failed escape count) `>= 2` -> `r3 = 0` (`255/256`, guaranteed on the 3rd attempt; `0x0206775E` increments `+0x84` on failure, so failed attempt `1` sets `+0x84 = 1`, failed attempt `2` sets `+0x84 = 2`, and attempt `3` takes `r3 = 0`).
     - Otherwise compares player level tier (`gPlayerState[+0x20] / 10`) vs encounter tier (`[gBattleState+0x86]`): `diff > 9` -> `r3 = 1` (`229`), `|diff| <= 9` -> `r3 = 2` (`153`), `diff < -9` -> `r3 = 3` (`76`).
     - Rolls `(rng & 0xFF) <= [0x0207CF94 + r3]` where `0x0207CF94 = [255, 229, 153, 76]` (`~100%`, `~89.8%`, `~60.2%`, `~30.1%`). Sets `[gBattleState+0x85]` on flee (`0x020677AE`).

### C. Custom Gauge, Turn-16 MAX MODE, Turn Reset & Icon Masking (`OV0`)

- **Custom Gauge (`0x0206CC00`) & `SloGauge` / `FstGauge` (`Dim[26]` `0x021B5F84`)**: Cap remains `0x4000` (`16384`), incremented per active frame by `navi[+0x12]` (`32`/f base = `512`f, unchanged; `Dim26` speed table `0x021D21A0` = `[0x10 (16), 0x40 (64), ...]` for `SloGauge` `1024`f and `FstGauge` `256`f).
- **[Turn-16 MAX MODE](notes/link-and-display.md#turn-16-and-max-mode)**: `0x0206BFDE` tests mode and turn. At mode 9 or higher and turn 16, `0x0206CE90` selects state `0x1C`, flag `0x32` is set and the battle continues with the gauge frozen.
- **Bass / Rogue Icon Masking (`0x0206C018..0x0206C058`)**: Masks chip icon `0x3BB` (`955` = `Bass`) until event flag `0x4B0` is set, and `0x3BD` (`957` = `Rogue`) until flag `0x4B1` is set, displaying `0x3BE` (`958`) instead.
- **`CustomStartNaviReset` (`0x0206CF7E..0x0206D00E`, `0x0206F226..0x0206F336`)**: Still clears active `Invis` / `Shadow` (`navi[+0x0D]`, `navi[+0x36]`, `obj[+0x62]`), `IronBody` (`navi[+0x34]`, `obj[+0x6C] & 0x40`), active `Barrier` / `Aura` (`0x0206EE86`), and field summons (`0x0206EEC6`) on turn transition/reset.

### D. Combat Diffs (`IronBody`, `Aura` Timer, `Armors`, `Wind`)

| Mechanic | `AREJ` (EXE1) | `B6XJ` (OSS) | Address Proof |
| :--- | :--- | :--- | :--- |
| **Drain on movement** | 10 HP every completed step (`AREJ 0x080568CC`, `AREE 0x08056B0C`) | **10 HP every third completed step** (3, 6, 9, …) | OV0 `0x0206EB3E..0x0206EB48` tests hit bit `0x00800000`. Each application at `0x0206F1C0` loads 600 ticks into `navi+0x36` and zeros `obj+0x6B`. On step completion, `0x0206E498` checks `obj+0x6C & 2`, increments `obj+0x6B` and skips damage below 3. At 3 it resets the counter and writes 10 to `navi+0x0E` for intake at `0x0206E9A0`. |
| **`IronBody` Reduction** | `(dmg + 7) >> 3` (`1/8` up) | **`(dmg + 3) >> 2` (`1/4` up)** | `OV0 @ 0x0206EA52..0x0206EA5E` (`add r0, #3; lsr r0, r0, #2`) |
| **`IronBody` Duration** | `1800` frames (`30.0` s) | **`900` frames (`15.0` s)** | `OV0 @ 0x0206F19C` (`0x0384 = 900` into `navi[+0x34]`; still grants `60`f `Invis` on expiry at `0x0206ED2E`) |
| **`Aura` (`Life/Aqua/Fire/Wood`) Duration** | Unlimited (until broken) | **`1800` frames (`30.0` s)** | `OV0 @ 0x0206F144` writes `0x0708` (`1800`) to `navi[+0x3A]` for `obj[+0x63] <= 3`; `0x0206E608..0x0206E622` ticks down and calls `ClearSelfBarrierAura` (`0x0206EE86`) |
| **Aura Thresholds (`CheckAuraBreak`)** | `100` / `10`+Elec / `40`+Aqua / `80`+Fire | Unchanged | `OV9 @ 0x021C543C..0x021C54BA` |
| **Player armor** | AREJ `0x08056E74` maps the equipped armor byte (`navi+0x0F`) to an element | Both playable forms initialize to Null | OV0 `0x0206DCD2` calls `0x0206ECC8`. Its entire body writes zero to `obj+0x1A` and returns. The matrix at `0x02085548` remains in the binary, but at `0x0206EA46` the player passes column zero, which leaves every bucket at full power. |
| **Wind vs Barriers/Auras** | Does NOT strip Barriers/Auras | **Does NOT strip Barriers/Auras** | Neither `Atk[0x43]` (`0x021B0200`) nor `Storm` Actor `0x36` (`0x021C7300`) nor `CheckCollision` calls `ClearSelfBarrierAura` (`0x0206EE86` has only `7` callers, all reset/damage/KO/BblWrap) |
| **Dimming Attacks vs Obstacles (`Atk25`)** | Actor-only pre-filter masks (`0x00180000` / `[0x00100000, 0x00080000]`) spare cubes/arena rocks | **13 dimming attack masks expanded to `[0x000008A0, 0x00000850]`** (opposing actors + `0x0800` obstacles) | `OV9`: `WoodMan` (`0x021D0E80`), `GutsMan` (`0x021D106C`), `ColorMan` (`0x021D10F4`), `FireMan` (`0x021D1110`), `IceMan` (`0x021D150C`), `NumbrMan` (`0x021D03D0`), `BombMan` (`0x021D0558`), `PharoMan` (`0x021D1CA4`), `Bass` (`0x021D1D4C`), `StoneMan` (`0x021D3290`; boulder candidate filter `0x021D3274` still excludes `0x0800`), `BgStrait` (`0x021D1920`, `0x021D3AA0`), `GtsShoot` (`0x021D3AD8`), and `OV0 0x02075088` (`Storm`, `2xHero`, `Double Rockman`, `Double Hero 2`). `Battle_SpawnPanelDmg` (`OV0 0x0205F208` -> `OV9 0x021AA5D6`) and `Atk25` (`OV9 0x021AC26C`) also set `col[+0x08] = 1` so `CheckCollision` (`OV0 0x0206D582`) matches dimmed strikes. Exceptions kept actor-only / obstacle-stopped: `MagicMan` (`0x021D1D00`), `BloodSuk` (`0x021D1DC0`), `Drain` (`0x021D3C2C`) retain `[0x00100000, 0x00080000]`; `SharkMan` (`0x021C8A74`, mask `0x021D3DC8 = [0x000000A0, 0x00000050]`) still terminates fins on `0x0800`. |
| **Battle Banner OAM Coords** | `AREE 0x08017B80`: `OAM_X=0x28, OAM_Y=0x38` -> `(56, 64)`; `ADVANCE!` `(20, 24)` | `OV0 0x0206A8BE`: `OAM_X=0x30, OAM_Y=0x50`; `ADVANCE!` (`0x0206A92A`) `OAM_X=0x0E, OAM_Y=0x10` | Matches DS `256x192` viewport offset (`+8` px X, `+16` px Y centering + `+8` px `PanelToCoords` shift = `+24` px Y -> same relative `(56, 64)` in `240x160` GBA space) |

---

## 5. Shooting Star MegaMan (`B6XJ` Playable Form, Boss & Navi Chip)

### A. Form Switch & `5/5/5` Story Stat Override

- The player constructor at OV0 `0x0206DC06..0x0206DC1E` loads sprite 0 or 116 according to `navi+0x10` and starts animation 1 for both. `0x0206F3C0` returns the same sprite pair.
- `0x0206E6D6` reads held, pressed and released from `navi+0x24`, `+0x26` and `+0x2A`. `0x0206E798` checks held B, so holding it repeats fire and releasing it starts auto-charge. `0x0206E6FE` tests pressed Y (bit 11) and `0x0206E70C` tests pressed X (bit 10), producing virtual bits 12 and 13 respectively.

- **Form Switch (`OV0 @ 0x0205CD80..0x0205CE52`)**: Reads story/form flags `0x09..0x0C` via `0x0206714C` / `0x020670F0`; in battle `navi[+0x10]` stores `0` (`EXE1 MegaMan`) vs `1` (`Shooting Star MegaMan`).
- **`5/5/5` Override (`OV0 @ 0x0206ED54..0x0206ED70`)**: Preserved from `AREJ`; if flag `0x26` (`38`) or `0x32` (`50`) is active, forces Attack, Rapid, and Charge (`navi[+0x09..+0x0B]`) to `5`.

### B. Mega Buster: Rapid Fire, Auto-Charge & Charge Shot

1. **Startup & Shot Power (`OV0 @ 0x0206F600..0x0206F694`, `0x0206ED74`, `0x02085978`, `0x02085990`)**:
   - Startup remains `2` frames (`0x0206F602`); base Shot Power tables (`0x02085978` EXE1, `0x02085990` SS) both store `(base, 1)` = `[(1,1), (2,1), (3,1), (4,1), (5,1), (6,1)]` for indices `0..=5`.
   - SFX on SS MegaMan (`0x0206F678`): uncharged (`sub_tier + 1 == 1`) plays `250` (`0xFA`), charged (`tier 2`) plays `251` (`0xFB`); EXE1 MegaMan plays `110` (`0x6E`).
2. **Rapid Table Comparison (`0x02085916` EXE1 vs `0x02085946` SS MegaMan, `6 x 8` frames by `rapid x dist`)**:
   - **EXE1 MegaMan (`0x02085916`)**:
     - `Lv 0`: `[4, 8, 12, 16, 20, 24, 24, 24]`
     - `Lv 1`: `[3, 7, 10, 14, 17, 20, 20, 20]`
     - `Lv 2`: `[3, 6, 9, 12, 15, 17, 17, 17]`
     - `Lv 3`: `[2, 5, 7, 10, 13, 15, 15, 15]`
     - `Lv 4`: `[2, 4, 6, 8, 10, 12, 12, 12]`
     - `Lv 5`: `[2, 2, 2, 2, 2, 2, 2, 2]`
   - **Shooting Star MegaMan (`0x02085946`)** (slower rapid fire at all levels):
     - `Lv 0`: `[11, 16, 22, 22, 22, 22, 22, 22]`
     - `Lv 1`: `[9, 14, 18, 18, 18, 18, 18, 18]`
     - `Lv 2`: `[7, 12, 16, 16, 16, 16, 16, 16]`
     - `Lv 3`: `[6, 10, 14, 14, 14, 14, 14, 14]`
     - `Lv 4`: `[5, 6, 10, 10, 10, 10, 10, 10]`
     - `Lv 5`: `[5, 5, 5, 5, 5, 5, 5, 5]`
3. **Auto-Charge & Faster Charge Rate (`0x0206E724..0x0206E8B8`, `0x020859B4`)**:
   - **`0x0206E724`**: When `navi[+0x08] == 0` and `navi[+0x10] != 0` (SS MegaMan), runs `0x0206E798`, which **automatically sets virtual charge bit `0x0200` whenever `B` (`bit 1`) is NOT held**, and releases (`0x0800`) when `B` is pressed.
   - **`0x0206E7CC..0x0206E7DA`**: If SS Lock-On cursor (`navi[+0x12] != 0`) is toggled active while `0x02070A08 != 0`, Auto-Charge resets/suspends (`0x0206E852`).
   - Initial charge hold delay remains `10` frames (`0x0206E7EE: cmp r0, #0xA`).
   - **`ChargeIncTable` (`0x020858BC` pointers)**:
     - **EXE1 (`0x020859A8`)**: `[0, 262, 327, 436, 655, 655]` (`126f..51f` to `0x8000`; `251f..101f` to `0xFFFF`).
     - **SS MegaMan (`0x020859B4`)**: **`[327, 409, 546, 819, 1638, 2184]`**. With `10`f startup, reaching **`0x8000`** takes `10 + ceil(32768 / inc)` = **`111 / 91 / 71 / 51 / 31 / 26` frames** for Charge `0..5`.
4. **Charge Multiplier & linear Charge Shot (`0x0206E878..0x0206E8BC`, `OV9 @ 0x021AA0A0`)**:
   - **`0x0206E878`**: For EXE1 MegaMan (`navi[+0x10] == 0`), `0x8000..0xFFFE` yields `tier 1` (**`8x`**) and `0xFFFF` yields `tier 2` (**`16x`**).
   - For **SS MegaMan (`navi[+0x10] != 0`)**, `>= 0x8000` immediately yields **`tier 2` with `0x00060000` (`6x`) multiplier** (`0x0206E892..0x0206E8A8`), spawning `Atk[0x12]` `sub = 3` (`0x021AA0A0`).
   - Check the OV0 dispatch table `0x0207D1FC` by **attack ID**. `0x0206F650` calls OV9 `0x021AA0A0` with `r4 = tier + 1`. The spawner requests ID `0x12` at `0x021AA0A4`. Its entry at `0x0207D244` is `0x021A9FB5`, with states at `0x021D112C`. All four variants use a single linear collision. `0x021AA076` checks for a hit, requests the impact effect and ends the attack. `0x021D1124` stores pairs (step interval, effect) = (1,9), (1,25), (1,7), (1,8). The SS full charge uses effect 8 and does not crack panels.
   - `0x021AA0C4` belongs to attack `0x13`. The nine offsets at `0x021D116C` are read at `0x021AA202`, the fourth state of attack `0x16` (entry `0x0207D254`, dispatcher `0x021AA194`, states `0x021D115C`). `0x021A4384` requests effect 0 through `0x0205FB68`. `0x0206D9B0` scans opposing actors by coordinates and writes a 40-tick timer. Those calls alone do not establish terrain damage.

### C. SS Shield (`Y` Button / `Chip[35]` `fam 6, sub 1`)

Verified at `OV0 @ 0x0206FA30..0x0206FB0C`, `OV9 @ 0x021A8DD0..0x021A8EFA`, `0x021D0F08`:
- `0x0206FA46` passes subtype 2 in `r4` and stores it to `navi+0x82`. `0x021A8EDC` requests ID 7. Entry `0x0207D218` dispatches to `0x021A8DD0`. The sprite lookup at `0x021A8DF0` uses bytes 124, 191, 220 at `0x021D0F08`, so the player Y shield uses 220. The next routine `0x021A8EFC` handles ID 8.
- **Frame Timing (`[obj+0x61] == 1`)**:
  - **Startup**: **`8` frames** (`0x0206FA60`, plays SFX `0x101` = `257`).
  - **Active**: **`60` frames** (`0x0206FAA2`, sets `obj[+0x68] = 1`, ignores `A`/`B` hold release checks). On hit intake (`0x0206EA3A..0x0206EA40 -> 0x0206EA96`), zeroes damage and sets `[shield+0x05] = 1` (block SFX 258 at `0x021A8E3E` for subtype 2, throttled for 16 frames). The guard does not emit a shockwave.
  - **Endlag**: **`15` frames** (`0x0206FADE`).
  - **Cooldown**: **`80` frames** written to `navi[+0x38]` (`0x0206FB00`).
- *(Contrast with standard Guard/Shield `[obj+0x61] != 1`: `8`f startup, up to `180`f holdable via `A|B`, `1`f endlag, SFX `140`.)*

### D. SS Lock-On (`X` Button, `OV0 @ 0x02070962..0x02070B74`, `0x0206F3E4..0x0206F59E`)

- **Toggle input (`0x02070962`)**. X (`0x2000` in the virtual input word) flips `navi[+0x12]`. For SS (`navi+0x10 != 0`), `0x02070A08` checks the current finite PA queue entry (`navi+0x60` indexed by `+7`), the timed PA's chip at `+5` if `+0x20` is nonzero, or the next selected chip (`0x020708CE`), in that order. It needs a nonzero category at `ChipTable+0x0C`. `0x020709D4` handles cancellation after chip use.
- **Reticle (`OV9 0x021A7D54`)**. Sprite 319 uses animation 0 over the player while searching (`0x021A7DC0`, SFX 252 every 19 frames). Animation 1 tracks the selected target at `navi+0x7C` (`0x021A7E24`, SFX 253 on acquisition). The height offset is 12 pixels for the player target (`OV0 0x02085D80`).
- **Target Acquisition (`0x02070A48..0x02070ABC`)**: Scans the `3` enemy slots (`0..2`) on the **same row (`[r5+0x19] == [r3+0x19]`)** strictly ahead of MegaMan (`1 <= (enemy_x - my_x) * facing <= 6`), selects the closest target `[navi+0x7C]`, and saves `(target_x, target_y)` at `navi[+0x80..+0x81]`.
- **Warp Resolution (`0x02070AC8..0x02070B40`, `0x0206F3E4..0x0206F570`)**:
  - `Cat 1`: `[0x7F]` (`0x02085D6D`), never warps (`state 8`, fires in place).
  - `Cat 2` tests distances 1 to 4, `Cat 3` tests 2 to 5 and `Cat 4` tests 3 to 5. The loop at `0x02070B28` limits each list to four entries even if the list has more offsets. Each candidate must pass `0x0205EFA0`, exclude the side's bits at `0x02085D50` (`0x02000C20` / `0x02000C10`) and include bit 0 (`0x02085D48`).
  - `0x0206F416` skips the warp while flag `0x40` (IronBody) is active. A different valid destination causes `0x0206F45E` to save the original panel through `navi+0x78`. Departure (animation 3) and arrival (animation 2) take four frames each in sprite 116. After the chip, `0x0206F526..0x0206F59C` repeats this pair for the return.
- **Damage during warp**. At `0x0206F4D2`, `obj+0x62 = 0x14` selects the hit handler via `0x0206E9D0` and the byte-indexed function table at `0x0208587C`. The handler `0x0206EC0C` lets damage below 60 (`u16 navi+0x30`) continue the attack with 78 frames of mercy. At 60 or above it sets animation 20 and state `0x20` (`0x0206E380`). The state initializes a 120-frame countdown at `0x0206E3B4` and calls `0x02070B4C` to restore the original panel at expiry. During the stun `obj+0x62 = 0x10` dispatches `0x0206EBF0`, which grants 78 frames of mercy only on follow-up damage of at least 10 and leaves the countdown alone.

### E. Shooting Star MegaMan Boss (`Enemy[164]` / `Act[85]`) & Navi Chip `200` (`Act[86]`)

- **Boss Stats (`OV0 @ 0x02087200`)**: `HP = 700`, `Element = Null (0)`, `Act[85]` (`0x021CE3B4`, jump table `0x021D491C`), `spr 116` (`0x74`).
- **AI & Attacks (`0x021CE3B4..0x021CF398`, weighted tables `0x021D4780..0x021D48F0`)**:
  - **Movement (`0x021CE720`)**: Teleports via `anim 3` / `anim 2` across valid side panels (`0x021D4984`).
  - **Buster / Charge Shot (`Atk1`, `0x021CE8F0`)**: Charges `60`f (`SFX 181`), releases `anim 2` (`20`f), then fires `0x021CF130` -> `70`-damage horizontal shot (`0x021CEA02`) if player shares row & `3`-panel check passes, with `30`f recovery.
  - **Mega Attack / `3x3` Blast (`Atk2`, `0x021CEA58` & `Atk3`, `0x021CEB78`)**: `Atk2` tracks player's `(x, y)` for `90`f max, aims `8`f, teleports to `(target_x + 1..2, target_y)`, and executes a `2x3` (`6`-panel) `Sword` slash (`0x021CECE4`, table `0x021D490C = [-1,-1, -2,-1, -1,0, -2,0, -1,1, -2,1]`) dealing `200` (`0xC8`) Null damage (`0x021CEDCE`) and cracking MegaMan's panel (`0x021CED7E`); `Atk3` (`0x021CEB78`) charges `20`f (`anim 39` + `spr 0x79` VFX), spawns `100`-dmg (`0x64`) multi-panel blasts (`0x021AA5B4` at `0x021CEBF6`) + cracks panels (`0x021A4814`).
  - **Shield (`0x021CEE40`)**: Activates `Atk[0x07]` Shield (`8`f startup, `SFX 140`, **`80`f (`0x50`) active** guard flag `obj[+0x04] |= 0x40` at `0x021CEE9C`, `1`f exit).
- **`SS Rockman` Navi Chip `200` (`DimSetup[53] @ 0x021B7A88 -> Act[86] @ 0x021CF3A0`)**:
  - `ATK = 100`, code `S`, Null. [SS MegaMan](notes/chips-and-dispatch.md#ss-megaman-and-the-two-new-pas) uses sprite 116. Overlapping panels in the opening two-column cut and final forward sweep accumulate damage.

---

## 6. ClockMan (`Enemy[161..163]`, `Act[83]`, `Act[84]`) & Remaining New Chips (`201`, `238`, `239`)

### A. ClockMan Boss (`Enemy[161..163]` -> `Act[83] @ 0x021CD78C`)

- **Stats (`OV0 @ 0x020871A0..0x020871E0`)**: `ClockMan` (`700` HP), `ClockMan V2` (`800` HP), `ClockMan V3` (`900` HP), `Element = Null (0)`, `Act[83]`, `sub = 0..2`, `spr 117` (`0x75`).
- **Back-Clock Gauge & Hands (`Effect 0x4F` `0x021A77EC`, `0x55` Hour `0x021A804C`, `0x56` Minute `0x021A80F0`)**:
  - Battle init (`0x021CD818`) spawns persistent `Effect 0x4F` (`spr 0x13D`) plus rotating hands (`spr 0x13A`, `0x01FF9A44` affine rotation synced to `0x021A7818`/`0x021A782C`).
  - Phase countdown uses `V1/V2/V3` timer table `0x021D4688` (`120/90`, `105/75`, `90/60`), `dur = 250` (`0x021D4698`), move cadence `[30, 20, 10]`f (`0x021D469E`), windup `[32, 24, 16]`f (`0x021D4694`).
  - Note that scanning all `0x02102F74` (`gBattleState`) literals in `Act[83]` confirms **`Act[83]` does NOT trigger `gBattleState+0x13` screen freeze**; instead, when the back-clock reaches `0` (`0x021CDA36 -> 0x021CE100`), it plays `SFX 273`, triggers `Effect 0x4F` tracking phantom warp strikes (`0x021A79AE..0x021A79FC` warping to `(player_x + 1, player_y)` and hitting via `0x021AA5B4`), and switches ClockMan's pattern selector (`0x021CDA36 -> 0x021D4578`) while `[0x4F + 0x7C] == 1`.
- **Attack Set (`0x021CDCE4..0x021CE0F0`, `0x021D46E8..0x021D4736`)**:
  - **`Atk_A` (`0x021CDCE4` -> `Atk[0x5C]` `0x021B3E58`)**: `12`f windup + `20`f (`0x021D46E8`) delay, fires `60`-damage (`0x021D46EE`) projectile at speed/param `[60, 75, 90]` (`0x021D46F4`).
  - **`Atk_B` (`0x021CDD88` -> `Effect 0x4D` `0x021A7398` + Warp Slash)**: Spawns `Effect 0x4D` (`spr 0x139`, `SFX 263 = 0x107`), fires `3..5`-column horizontal time beam (`0x021A74C0 -> 0x021AA5B4`), then teleports (`anim 9/10/11`, `0x021CDEF8`) for close-range slash (`sub1 = 5`, `sub2 = 40`).
  - **`Atk_C` (`0x021CDF4C` -> `Effect 0x4E` `0x021A7530` & `Effect 0x50` `0x021A7A00`)**: `0x4E` launches bouncing/sweeping clock gear (`SFX 267/275`) cracking panels (`0x021A4384` flags `53`/`57`) and dealing `100` (`0x021D4710`) damage at `[20, 15, 10]`f (`0x021D470C`) cadence; `0x50` spawns `[3, 4, 5]` strikes (`0x021D4716`, `SFX 264/265`) across `3`-panel row segments (`-4, +20, +44` px via `0x021A7C60`) dealing `200` (`0x021D4722`) damage (`V1/V2/V3`).
  - **`Atk_D` (`0x021CE04C` -> `3x Effect 0x51` `0x021A7B80`)**: Summons `3` row sweeps (`0x021CE0B6..0x021CE0DC`), `10`f wait, `80`-param (`0x021D472E`) dealing **`150` damage** (`0x021D4732`).
- **`ClockMan 1..3` Navi Chips `154..156` (`DimSetup[52] @ 0x021B799C -> Act[84] @ 0x021CE228`)**:
  - `ATK = 120 / 140 / 160`, code `C`, Null. [Effects `0x57` and `0x53`](notes/chips-and-dispatch.md#clockman) attack two adjacent columns.

### B. Remaining New Playable Chips (`201`, `238`, `239`)

- **`Rogue` (`201`, `ブライ`, Code `B`, `Null`, `ATK = 60`, `lib = 181`, `DimSetup[56] @ 0x021B7D94 -> Act[115] @ 0x021CFBB4`)**:
  - [Attack `0x61`](notes/chips-and-dispatch.md#rogue) at `0x021B46C4` loads sprite 323, strikes three rows at triple power, then travels forward at single power.
- **`Double Rockman` (`238`, `ダブルロックマン`, PA `ATK = 500`, `Dim[54] @ 0x021B7B94 -> Act[100] @ 0x021CF8F4`)**:
  - `Barrier[*] + FtrSword[S] + BstrSwrd[S] + SS Rockman[S]`. [Attacks 0x5E to 0x60](notes/chips-and-dispatch.md#ss-megaman-and-the-two-new-pas) include the hit scan at `0x021B41A0`.
- **`Double Hero 2` (`239`, `ダブルヒーロー2`, PA `ATK = 450`, `Dim[55] @ 0x021B7C90 -> Act[78]/Act[79] @ 0x021CC89C/0x021CCB84`)**:
  - `FtrSword[B] + KngtSwrd[B] + HeroSwrd[B] + Rogue[B]`. `Dim[55]` passes `r4 = 1` to `Act[78]` (`0x021D43D8[1] = spr 0x74` SS MegaMan + `0x021D4408[1] = SFX 250` `ss-buster`) and `Act[79]` (`0x021D4418[1] = spr 0x13D` Rogue + `0x021D4458[1] = Fx00[0x38]` `spr 0x144`), both scanning strictly ahead via `0x0205F894`.

---

## 7. Additional Verified Battle Mechanic & Timing Diffs (`AREJ` vs `B6XJ`)

| Mechanic | `AREJ` (`exe1.gba`) | `B6XJ` (`exe1oss.nds`) | Verified Anchors |
| :--- | :--- | :--- | :--- |
| **Dimming Attack Settlement** | `UpdateActorPool`/`UpdateAttackPool` freeze objects lacking `obj+0x00 & 0x04`; dimming hits (`Atk18`/`Atk19`) settle after undim fade (`SetDimmingEnd @ 0x08006A38`). | `ObjectShouldUpdate` (`OV0 0x0206BF28`) also updates active objects with `obj+0x26 != 0` (`SpawnBattleMegaMan` `0x0206B788`, `Atk25` `0x021AC26C`, `SpawnAtk19_PanelHitbox_Dimmed` `0x021AA5D6`). `CheckCollision` (`0x0206D582`) matches while dimmed if `col+0x08 != 0`, and `Act00_TickAndIntake` (`0x0206E92C`) applies HP loss and deletion live during dimming while pausing BblWrap/mercy timers. | `OV0 0x0206BF28`, `0x0206D582`, `0x0206E92C`, `OV9 0x021AA5D6` |
| **Invis1..3 & LifeSavr Invis** | `Invis1..3`: `300 / 480 / 600`f (`0x080991D8`). `LifeSavr`: `1800`f (`30`s), silent. | `Invis1..3`: **`180 / 300 / 420`f** (`OV9 0x021D2074`). `LifeSavr`: **`480`f (`0x1E0`, `8`s) + `SFX 145`** (`OV9 0x021B76B8..0x021B76C4`). | `OV9 0x021D2074`, `0x021B76B8` |
| **TimeBom1..3 HP** | `50 / 100 / 200` HP (`0x080723AC`). | **`40 / 75 / 150` HP** (`OV9 0x021D1268`). | `OV9 0x021D1268` |
| **SharkMan1..3 Fin Speed** | `[5, 7, 9]` px/f (`AREJ 0x0806A140`). | **`[3, 5, 7]` px/f** (`OV9 0x021D3D90`). | `OV9 0x021C8892`, `0x021D3D90` |
| **IceMan1..3 Ownership Gate** | `Atk2B` requires opposing actor AND enemy-owned panel. | `Atk2B` mask `0x021D150C = [0x8A0, 0x850]` hits any opposing actor or obstacle on a solid panel regardless of panel ownership; `ColAttr[22]` carries freeze bit `0x00200000`. | `OV9 0x021ACD88`, `0x021D150C` |
| **ShadowMan1..3 Shuriken** | `Atk55` 15f impact timer (`AREJ 0x0807A3EC`), `z = 0`. | `Atk55` **8f** impact timer (`OV9 0x021B2F1A`), `z = 0`; shuriken 3 submits combined `damage * count` at `0x021B2FB8`. | `OV9 0x021B2F1A`, `0x021B2FB8` |
| **Snakegg1..3 Drop Timing** | Egg falls while dimmed (`run_while_dimmed` kept). | `Atk4E` clears `run_while_dimmed` on init (`OV9 0x021B203A`) so the egg drops after dimming ends. | `OV9 0x021B203A` |
| **PA Countdown OAM Y** | `Y = 0x18` (`24` px) (`AREE 0x08018094` / `0x0801820C`). | **`Y = 0x20` (`32` px)** (`OV0 0x0206AD48` / `0x0206AEE4`), matching OSS telop's `+8` px shift. | `OV0 0x0206AD6C`, `0x0206AF08` |
| **Player Sprite Swap in PAs/Chips** | Fixed MegaMan (`spr 0`). | `GetPlayerSpriteId` (`OV0 0x0206F3C0`) returns `0` (EXE) or `0x74` (SS) across 7 `OV9` actors (`PwrCanon`, `BgStrait`, `GtsShoot`, `Storm`, `Drain`/`Mosquito`, `HvyStamp`, `BloodSuk`), plus Escape `Eff00[0x33/0x34]`. | `OV0 0x0206F3C0` |
| **Double Rockman (`238`)** | N/A | `Act[100]` spawns `Atk5E` (EXE MegaMan, `spr 0`), `Atk5F` (SS MegaMan, `spr 0x74`), and `Atk60` (War-Rock, `spr 0xDE`, `z=+20`). Both MegaMans attach `sword` (`0x79`) on `anim 6`, `Atk5E` fires `Fx00[0x37]` (`0x141`) + `Effect 0x5B` (`0x142`, `vx=8`), and `Atk60` scatters `Fx00[0x36]` (`0x13E`) + `SFX 260` (`0x104`). | `OV9 0x021B3F2C`, `0x021B4214`, `0x021B4418`, `0x021A8460` |
| **Deletion VFX, SFX & `Eff[0x0D]` Orbs** | `SFX 0x73` (player death), `0x71` (hurt), `0x70` (enemy/obstacle death). `Eff00[0]` = `spr 0xCE` (17f), `Eff00[0x15]` = `spr 0xE2` (`r4=0x000F0015` -> 15f). `Act00_Deletion` (`0x08056820`): 22f white flash, hide + 8 spiraling `Eff[0x0D]` (`spr 0xDB`, `r+=0x240`, `angle+=1`/f via `PolarToXY`, checkerboard blink) + 60f wait. | Same core SFX/VFX & spiraling `Eff[0x0D]` (`radius+=0x240`, `angle+=1`/f via `PolarToXY 0x0205EDF8`, checkerboard blink, `IsSpriteInViewX(64)`). Sprite IDs shift to `Eff00[0] = 0xDF` (17f), `Eff00[0x15] = 0xF3` (15f), `Eff[0x0D] = 0xEC`. `Act00_PlayDeathSfx` (`0x0206E524`) layers death voice `0x1D5` (EXE) / `0x20B` (SS) on top of `SFX 0x73`, and `Act00_PlayHurtSfx` (`0x0206E548`) layers 50% hurt voice on `SFX 0x71`. | `OV0 0x0206E120`, `0x0206E524`, `0x0206E548`, `OV9 0x021A5008`, `0x021CFE24` |
| **Muramasa (`136`) Damage Cap** | `Act00_Chip03_Sword` (`AREE 0x08057924`): `max_hp - cur_hp` stored directly to `navi[+0x18]` with no explicit clamp (`0..999` at 1000 max HP). | `OV0 0x0206F7E0..0x0206F7F0`: `max_hp - cur_hp` is explicitly clamped to **`400` (`0x0190`)** (`[0x0206F808] = 0x00000190`) before storing to `navi[+0x1E]`. | `AREE 0x08057924`, `OV0 0x0206F7E0..0x0206F7F0` |
