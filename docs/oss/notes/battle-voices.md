# B6XJ Battle Voices (`sound_data.sdat` & Call Sites)

Verified on B6XJ Japanese revision 0, 2026-12-14. Addresses are Thumb code/data in `OV0`, `OV9`, or `OV10` as noted.

## `sound_data.sdat` `SEQARC_SE` Voice Layout

`DispatchSoundID` (`OV0 0x020586B8`) routes IDs `300..=552` (`0x12C..=0x228`) to the voice path `OV0 0x02057658` (distinct from `100..=280` SSAR SFX on `BANK[0..=2]`).

- `104` populated voice clips reside in `SEQARC_SE` across `BANK[3..=106]` (`WAVEARC[1..=104]`, all 12,000 Hz IMA-ADPCM):
  - `300..=339` (`0x12C..=0x153`, `BANK[3..=42]`, player `27`): `V_NET_*` (Lan) — Capcom/Title (`300..=301`), field jack-in (`302..=305`), PA banner `"Program Advance!"` (`306` / `0x132`), PA names `V_NET_PA_001..030` (`307..=336` / `0x133..=0x150`), NetBattle start (`337` / `0x151`), Navi select (`338..=339` / `0x152..=0x153`).
  - `450..=480` (`0x1C2..=0x1E0`, `BANK[43..=73]`, player `28`): `V_ROCK_*` (EXE MegaMan) — Capcom/Title/Sys (`450..=455`), Battle Start `BT_01..04` (`456..=459` / `0x1C8..=0x1CB`), Attack cries `BT_05..07` (`460..=465` / `0x1CC..=0x1D1`), Hurt cries `BT_08..10` (`466..=468` / `0x1D2..=0x1D4`), Deletion `BT_11` (`469` / `0x1D5`), Win rank lines `BT_12..17` (`470..=475` / `0x1D6..=0x1DB`), NetBattle start/win/lose `NT_02..06` (`476..=480` / `0x1DC..=0x1E0`).
  - `500..=529` (`0x1F4..=0x211`, `BANK[74..=103]`, player `28`): `V_SSR_*` (Shooting Star MegaMan) — Capcom/Title/Sys (`500..=504`), NetBattle start/win/lose `NT_02..06` (`505..=509` / `0x1F9..=0x1FD`), Battle Start `BT_01..04` (`510..=513` / `0x1FE..=0x201`), Attack cries `BT_05..07` (`514..=519` / `0x202..=0x207`), Hurt cries `BT_08..10` (`520..=522` / `0x208..=0x20A`), Deletion `BT_11` (`523` / `0x20B`), Win rank lines `BT_12..17` (`524..=529` / `0x20C..=0x211`).
  - `550..=552` (`0x226..=0x228`, `BANK[104..=106]`, player `28`): `V_DB_TITLE_1..3` (dual title call).
- **Double-tracked SSAR header**: All 104 entries open a secondary track (`FE 02 00 93 01 <off24>`) before `81 00 3C 7F 00 FF`. Track 1 (`0x0B57` / `0x0B72`) layers the same `prog 0` sample at velocity `0x36` (`54`) in sync with Track 0 (`vel = 0x7F`) to boost DS hardware loudness.

## Battle Voice Call Sites

### 1. Battle Start (`OV0 0x0206D400` & `OV10 0x021A8178` / `0x021A79C0`)
- Standard battle (`mode < 9`, turn 1, `OV0 0x0206D400`): selects `rng & 3` from `0x02085508` (`[0x1C8, 0x1C9, 0x1CA, 0x1CB]`, EXE) or `0x02085510` (`[0x1FE, 0x1FF, 0x200, 0x201]`, SS via `IsSSSelected 0x0205CE38`).
- NetBattle pre-battle (`OV10`): `0x021A817C` plays `0x151` (`V_NET_NT_01`), followed at `0x021A79C2..0x021A79CE` by `0x1DC` (`V_ROCK_NT_02`, EXE) or `0x1F9` (`V_SSR_NT_02`, SS).

### 2. Program Advance Formation (`OV9 0x021A4AB4`, `0x021A4C78 -> 0x021A4FF0`)
- When the Program Advance banner opens (`OV9 0x021A4AB4`), `0x021A4ACE` requests `0x132` (`V_NET_PA_000`) and sets a 20-tick wait.
- When the PA chip name renders (`OV9 0x021A4C78`), `0x021A4CA6` calls `PA_PlayNameVoice` (`0x021A4FF0`), indexing `0x021D00A8` (`u16[38]`) by `chip_id - 202` (`202..=239` -> `0x133..=0x150`):
  - `202..=204` (`Z-Canon1..3`): `0x133`; `205` (`Z-Spread`): `0x134`; `206..=208` (`Z-Raton1..3`): `0x135`; `209..=211` (`Z-Arrow/Spear/Lance`): `0x136..=0x138`
  - `212..=214` (`O-Canon1..3`): `0x139`; `215` (`O-Spread`): `0x13A`; `216..=218` (`O-Raton1..3`): `0x13B`; `219..=221` (`O-Arrow/Spear/Lance`): `0x13C..=0x13E`
  - `222..=225` (`B-Bomb/Sword/Wave/Quake`): `0x13F..=0x142`; `226..=229` (`S-Bomb/Sword/Wave/Quake`): `0x143..=0x146`
  - `230` (`PwrCanon`): `0x147`; `231` (`HvyStamp`): `0x148`; `232` (`BgStrait`): `0x149`; `233` (`BloodSuk`): `0x14A`; `234` (`Storm`): `0x14B`; `235` (`GtsShoot`): `0x14C`; `236` (`LifeSavr`): `0x14D`; `237` (`2xHero`): `0x14E`; `238` (`DblRock`): `0x14F`; `239` (`DblHero2`): `0x150`.

### 3. Chip Attack Cries (`OV0 0x020709C0`)
All 17 player-action voice call sites in `OV0` call `Act00_PlayChipVoice(r0=exe_id, r1=ss_id)` at `0x020709C0`, which checks `[[r5+0x74]+0x10]` (`0` = EXE, nonzero = SS) and forwards to `RequestSound` (`0x0205E5F8`). Actions are indexed by `ChipTable[+0x06] >> 2` in `0x020859F0`:

| EXE / SS ID | `V_*` | `Act00` action(s) & callers | Chips |
| --- | --- | --- | --- |
| `0x1CC` / `0x202` | `BT_05` | `Act[3]` (`0x0206F7FC`) | `Sword`, `WideSwrd`, `LongSwrd`, `FireSwrd`, `ElecSwrd`, `AquaSwrd`, `FtrSword`, `KngtSwrd`, `HeroSwrd`, `Muramasa` |
| `0x1CD` / `0x203` | `BT_06` | `Act[5]` (`0x0206F9D8`), `Act[23] sub>=3` (`0x0207032E`), `Act[25]` (`0x02070480`) | `Spreader`, `Bubbler`, `Heater`, `Shotgun`, `CrossGun`, `Thunder1..3`, `Ratton1..3` |
| `0x1CE` / `0x204` | `BT_06A` | `Act[2]` (`0x0206F75E`), `Act[8]` (`0x0206FBE6`), `Act[17]` (`0x0206FFD6`), `Act[23] sub<3` (`0x02070354`), `Act[26]` (`0x020704E4`) | `Cannon`, `HiCannon`, `M-Cannon`, `ShokWave`, `SoniWave`, `DynaWave`, `TriArrow`, `TriSpear`, `TriLance`, `RingZap1..3`, `Wave`, `RedWave`, `BigWave` |
| `0x1CF` / `0x205` | `BT_06B` | `Act[9] sub<3` (`0x0206FCBA`), `Act[19]` (`0x020701C2`), `Act[28]` (`0x0207063C`) | `FireTowr`, `AquaTowr`, `WoodTowr`, `Dash`, `Typhoon`, `Huricane`, `Cyclone` |
| `0x1D0` / `0x206` | `BT_06C` | `Act[4]` (`0x0206F8DC`), `Act[9] sub>=3` (`0x0206FD3C`) | `LilBomb`, `CrosBomb`, `BigBomb`, `MiniBomb`, `Quake1..3`, `Howitzer`, `GutsPnch`, `IcePunch` |
| `0x1D1` / `0x207` | `BT_07` | `Act[18]` (`0x02070078`), `Act[27]` (`0x0207052C`), `Act[29]` (`0x020706D2`) | `Hammer`, `BodyBurn`, `Gaia1..3` |

Buster shots (`Act[1]`), Guard/Shield (`Act[6]`), support/field chips (`Act[13]`), and dimming/Navi chips (`Act[16]`) do not call `0x020709C0`.

### 4. Hurt & Deletion Cries (`OV0 0x0206E548` & `0x0206E524`)
- `Act00_PlayDeathSfx` (`0x0206E524`): plays SFX `0x73` (`115`), then `0x1D5` (EXE `V_ROCK_BT_11`) or `0x20B` (SS `V_SSR_BT_11`).
- `Act00_PlayHurtSfx` (`0x0206E548`): plays SFX `0x71` (`113`), then checks `(rng & 0xFF) < 0x80` (50% chance) and selects table `0x02085868` (`[0x1D2, 0x1D3, 0x1D4]`, EXE) or `0x0208586E` (`[0x208, 0x209, 0x20A]`, SS) using damage thresholds `< 70`, `< 140`, `>= 140`.
  - **ROM assembly bug at `0x0206E568`**: `Act00_DamageIntake` (`0x0206EA62`) stores final damage at `[r7+0x30]`, but `0x0206E568` encodes `0x8638` (`strh r0, [r7, #0x30]`) instead of `0x8E38` (`ldrh r0, [r7, #0x30]`), overwriting `[r7+0x30]` with the `0`/`1` character flag in `r0` before `cmp r0, #0x46` (`70`) and `cmp r0, #0x8C` (`140`). Consequently, retail B6XJ always selects tier 0 (`0x1D2` / `0x208`) even though tiers 1 and 2 (`BT_09`, `BT_10`) are present in both tables and `sound_data.sdat`.

### 5. Battle Win & NetBattle Result Voices (`OV9 0x021A5E68` & `OV10 0x021A82A6`)
- Standard battle win (`OV9 0x021A5E68`, `mode < 9`): indexes 24-entry `u16` table `0x021D0364` (EXE) or `0x021D0394` (SS) by `(rank << 1) | (rng & 1)`:
  - Ranks `0..=3`: `0x1DA..=0x1DB` (EXE) / `0x210..=0x211` (SS)
  - Ranks `4..=7`: `0x1D8..=0x1D9` (EXE) / `0x20E..=0x20F` (SS)
  - Ranks `8..=11`: `0x1D6..=0x1D7` (EXE) / `0x20C..=0x20D` (SS)
- NetBattle result (`OV10 0x021A82A6`, switching on `gPlayerState+0x10`):
  - Win (`0`): 50/50 `0x1DD` / `0x1DE` (EXE) or `0x1FA` / `0x1FB` (SS)
  - Lose (`1`): 50/50 `0x1DF` / `0x1E0` (EXE) or `0x1FC` / `0x1FD` (SS)
  - Draw (`3`): silent.
