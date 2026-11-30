# EXE3 (Battle Network 3): ROM Map & Battle Core Disassembly

Reference ROM map and core battle disassembly for **Mega Man Battle Network 3 / Rockman EXE 3** (`exe3`).
Extends [../exe4/against-exe3.md](../exe4/against-exe3.md) with cross-version ROM/asset tables verified directly against all four Legacy Collection Vol. 1 ROMs (`A6BE`, `A3XE`, `A6BJ`, `A3XJ`), Thumb-1 disassembly of EXE3's core battle routines, and Capcom's original module taxonomy.

---

## 1. Target ROMs & Legacy Collection Vol. 1 Layout

Steam App ID: **`1798010`** (*Mega Man Battle Network Legacy Collection Vol. 1*).
Archives live under `<install>/exe/data/`; official HD chip artwork (`512×551` PNGs, same binary table format as `vol2.dat`) lives in `<install>/launcher/data/vol1.dat` (3,033 entries).

| Code | Archive & Entry | Version / Region | Header Title | Rev | IWRAM Code Copy (`0x08000214` pool) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `A6BE` | `exe3.dat` → `exe3/rom_e.srl` | White, US | `MEGA_EXE3_WH` | 0 | `0x08235F00` → `0x03005E00` (`0x17AC` B) |
| `A3XE` | `exe3b.dat` → `exe3b/rom_b_e.srl` | Blue, US | `MEGA_EXE3_BL` | 0 | `0x08235F00` → `0x03005E00` (`0x17AC` B) |
| `A6BJ` | `exe3.dat` → `exe3/rom.srl` | White, Japan | `ROCKMAN_EXE3` | 1 | `0x08235B00` → `0x03005E00` (`0x17AC` B) |
| `A3XJ` | `exe3b.dat` → `exe3b/rom_b.srl` | Black, Japan | `ROCK_EXE3_BK` | 1 | `0x08235B00` → `0x03005E00` (`0x17AC` B) |

### 1.1 Legacy Collection Vol. 1 HD Chip Art (`vol1.dat`)

Verified affine-linear IEEE CRC32 `000.png` base hashes inside `launcher/data/vol1.dat` (`base ^ crc32("000.png") ^ crc32("{id:03}.png")` affine-linear IEEE CRC32 scheme, identical to `vol2.dat`):

| Game | `000.png` Base Hash | `001.png` (Cannon) Hash | Matched Chip Entries (`1..=512`) | Max Chip ID |
| :--- | :--- | :--- | :--- | :--- |
| `exe1` | `0xdf7e_f9a9` | `0xe21e_d019` | 175 | 198 |
| `exe2` | `0xe6f3_c56c` | `0xdb93_ecdc` | 266 | 270 |
| **`exe3`** | **`0xf188_d12f`** | **`0xcce8_f89f`** | **287** | **308** |

---

## 2. Verified Cross-ROM Asset & Data Tables

All addresses below were verified across all four Vol. 1 ROMs (and cross-checked against `tangobattle/tango`'s `tango-gamesupport-bn3` / `bn3-dataview` and `ssbmars/BBN3`).

| Table / Routine | `A6BE` (White US) | `A3XE` (Blue US) | `A6BJ` (White JP) | `A3XJ` (Black JP) | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Chip Table** (`0x20` B × 385) | `0x08011510` | `0x08011510` | `0x08011474` | `0x08011474` | 385 valid entries (`1..=312` playable incl. Mega/Giga, `320..=351` PAs) |
| **Chip Names ptrs** | `0x08027AD4` | `0x08027ABC` | `0x08027C34` | `0x08027C1C` | Text archive pointers |
| **Chip Descriptions ptrs** | `0x0800E46C` | `0x0800E46C` | `0x0800E3E8` | `0x0800E3E8` | Text archive pointers |
| **Chip Icon / Elem Palette ptr** | `0x08033134` | `0x0803311C` | `0x080335EC` | `0x080335D4` | Shared icon/element palette |
| **Element Icons ptr** | `0x08033128` | `0x08033110` | `0x080335E0` | `0x080335C8` | Element icon 4bpp tiles |
| **NaviCust Table** (204 parts) | `0x08039420` | `0x08039408` | `0x080398D8` | `0x080398C0` | Ref'd by `0x0803AF6C` (A6BE) / `0x0803B424` (A6BJ) |
| **NaviCust Names ptr** | `0x08027AE4` | `0x08027ACC` | `0x08027C44` | `0x08027C2C` | |
| **NaviCust Descriptions ptr** | `0x0802EA94` | `0x0802EA7C` | `0x0802EF4C` | `0x0802EF34` | |
| **SpritePointersList** | `0x0802477C` | `0x08024764` | `0x080248DC` | `0x080248C4` | Literal at `0x08002704` (US) / `0x080026CC` (JP) |
| **M4A `m4aSongNumStart`** | `0x081335EC` | `0x081336EC` | `0x08133E88` | `0x08133F98` | Standard GBA M4A `m4aSongNumStart` signature |
| **M4A `gSongTable`** (331 entries) | `0x08148B6C` | `0x08148C6C` | `0x08149408` | `0x08149518` | `player_table`: `0x081489EC` / `0x08148AEC` / `0x08149288` / `0x08149398`; sound mode `0x0093D400` |
| **PlaySFX / PlayMusic** | `0x080005B8` / `0x080005C8` | same | same | same | Identical across all 4 ROMs |
| **Round Start Ret** | `0x080059A8` | `0x080059A8` | `0x0800593C` | `0x0800593C` | End of `BattleInit` (`0x0800590C` in A6BE) |
| **Round End Set Win / Loss** | `0x0800946A` / `0x08009472` | same | `0x080093E6` / `0x080093EE` | same | Inside `BattleRoundEnd` (`0x0800942E` in A6BE) |

### 2.1 Sprite Archive Format

EXE3 uses the **exact same Battle Network sprite archive container format** as EXE4/5/6 (`BASE = 4`, `u32` animation offset table, `0x14`-byte frame entries, bit-31 LZ77 compression flag with 4-byte uncompressed size prefix).
`SpritePointersList` holds 9 categories (`+0x00..=+0x20`) with identical slot counts across all 4 ROMs:

| Category | Offset | Slots | `A6BE` Table Addr | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 0 | `+0x00` | 1 | `0x080247A0` | Overworld / special |
| 1 | `+0x04` | 41 | `0x080247A4` | Battle MegaMan / Navis (standard BN sprite archive format) |
| 2 | `+0x08` | 19 | `0x08024848` | Battle sprites (LZ77-compressed entries, confirmed valid) |
| 3 | `+0x0C` | 58 | `0x08024894` | Battle sprites (confirmed valid) |
| 4 | `+0x10` | 102 | `0x0802497C` | Battle attacks / effects (confirmed valid) |
| 5 | `+0x14` | 28 | `0x08024B14` | Battle sprites (confirmed valid) |
| 6 | `+0x18` | 105 | `0x08024B84` | Viruses / bosses |
| 7 | `+0x1C` | 104 | `0x08024D28` | Effects / UI sprites (confirmed valid) |
| 8 | `+0x20` | — | `0x08024EC8` | Portraits / mugshots (confirmed valid) |

---

## 3. Core Battle Systems Disassembly Summary (`A6BE`)

Capcom's original EXE3 source module breakdown (from `StraDaMa/MMBNLC-PC-Function-Offsets` `v1.0.3/EXE3_PC.txt`, 20,543 total functions) confirms the exact battle module boundaries:
`em00atk` (272 fns, MegaMan chip attacks), `custom` (185 fns), `subbug` (156 fns, NaviCust bugs/effects), `subnavi` (115 fns, NaviCust), `cockpit` (88 fns, battle HUD), `obj` (84 fns), `btl` (70 fns), `btlinit` (60 fns), `btlnml` (58 fns), `emsub` (53 fns), `em00` + `em00sub0` (79 fns, battle MegaMan), `result` (37 fns), `btlsub` (34 fns).

### 3.1 Object Pools & Dispatch Tables (`A6BE`)
- **Pools** (from [../exe4/against-exe3.md](../exe4/against-exe3.md) §3.1):
  - Pool 1 (Actors): `0x02037270`, **8 slots** × `0xD4` bytes → Kind update table **`0x0800369C`** (104 entries; `[0] = 0x080B02C9`, Battle MegaMan)
  - Pool 3 (Attacks): `0x020389A0`, **32 slots** × `0xD4` bytes → Kind update table **`0x08003980`** (132 entries)
  - Pool 4 (Effects): `0x02034FC0`, **32 slots** × `0xC4` bytes → Kind update table **`0x08003EBC`** (71 entries)
- **MegaMan Chip Action Table (`em00atk`)**: **`0x080B0DA4`** (62 entries, matching chip record `fam` `+0x07` range `0..=61`).
- **NaviCust Effect / Bug Tables**: **`0x0803C3E8`** (56 entries) and **`0x0803C7FC`** (50 entries).

### 3.2 Chip Record (`0x20` bytes @ `0x08011510`)
- `+0x00..+0x05`: 6 codes (`0..25` = A..Z, `26` = `*`, `0xFF` = none)
- `+0x06`: element (`0` Null [258], `1` Elec [23], `2` Heat [35], `3` Aqua [24], `4` Wood [23], `0xFF` special [22])
- `+0x07` / `+0x08`: `family` (`0..=61`) / `subfamily` (360 unique pairs)
- `+0x09`: rarity, `+0x0A`: MB
- `+0x0C` (`u16`): attack power, `+0x0E` (`u16`): library number
- `+0x13`: flags (Standard / Mega `0x01` / Giga `0x02` / Dimming `0x80` / etc.)
- `+0x14` / `+0x18` / `+0x1C` (`u32`): ROM pointers to icon, chip picture, chip palette
- Legal PvP chip IDs: White `1..=301, 304..=308, 312`; Blue `1..=303, 309..=312`.

### 3.3 Collision, Damage & Hit Registration (IWRAM `0x03007020`, Setup `0x080ACA38`)
Disassembled directly from `A6BE` (`0x08235F00 + 0x1220`):
- **No damage word**: `0x080ACA5C` copies object `+0x2C` (`u16`) directly into collision `+0x14`. No bit-15 doubling, no bit-14 status encoding.
- **Per-element damage buckets**: `0x03007084` accumulates attacker `+0x14` raw into `[target_col + 0x1A + 2 * attacker_elem]`. Elemental weakness and panel scaling happen later during hit intake, not during registration.
- **Body / Invincibility checks**: `0x030070C8` (bits `0x03` vs `0x01`), `0x030070EA` (bit `0x20` vs `0x28`), `0x0300710C` (bit `0x40` vs `0x80`). Side/alignment mask `0xFE000000` at `0x0300704E`. Element `5` bypasses guard bit `0x04` check (`0x03007060`).
- **Hit modifier is a max-index (`0..=5`), NOT a bitfield**: `0x0300708E` computes `target[+0x0B] = max(target[+0x0B], attacker[+0x0A])`. Intake looks up reaction flags in `0x080AF088` / `0x080AF3B0` (no direction push rows in hit modifier).
- **Dual status bytes**: `0x03007098` copies **both** `attacker[+0x0C]` → `target[+0x0E]` and `attacker[+0x0D]` → `target[+0x0F]` when `attacker[+0x0C] != 0`.
- **Reaction nibble**: `0x030070A4` compares `attacker[+0x04]` against `target[+0x11]` (high nibble inequality or low nibble `>`).

### 3.4 Battle Flow, Stages & Style Change
- **Battle Mode State Machine** (`0x080091FC`, 11 states indexed by `[r5 + 1]` in steps of 4): `0x00`..`0x28` (`0x0C` = `0x0800942F` round result → `0x10` win, `0x14` loss, `0x18` draw/timeout).
- **NetBattle Stages** (`0x0803EA98` → weights `0x0803EABC` = 8×`32`, stage IDs `0x0803EAB0` = `[0, 4, 5, 6, 23, 16, 2, 10]`, drawn by SIO master via `GetRNG2`).
- **Style Change** (fixed pre-battle, packed as `(style_type << 3) | element`):
  - `NaviStatsInit` (`0x0804735E`, `0x40`-byte stat block at `0x02037920 + 0x40*side`):
    - `Guts` (`1`): `+0x26 = 2` (buster multiplier), `+0x08 = 1` (SuperArmor / Guts)
    - `Custom` (`2`): `+0x13 = 6` (hand size +1)
    - `Team` (`3`): `+0x14 = 6` (Mega chip limit +1)
    - `Shadow` (`6`): `+0x0D = 0` (vs `1`)
    - Default Giga limit `+0x15 = 1`; base HP memory `+0x2C`.
  - Charge shot & element helper (`0x080B5544` / `0x080B5570`, table `0x080B5980`): sets MegaMan's charge shot chip ID (`[r5 + 0x66]`) and charge shot power by style/element/charge level.
  - **FirstBarrier collision note**: `BattleMegaManInit` (`0x080B048C`) sets barrier ID `8`, HP `100` (note: differs from EXE4–6 where barrier ID `8` is BubbleWrap).

