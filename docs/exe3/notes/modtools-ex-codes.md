# EXE3: ModTools EX Codes — Save Storage & Handler Table

- **Verified ROMs**: `A6BE` (White US), `A3XE` (Blue US), `A6BJ` (White JP), `A3XJ` (Black JP)
- **Active EX code EWRAM / save byte**: `0x02001270` (save offset `0x1270`, identical across all 4 ROMs)
  - `0x00`: no EX code active
  - `0x1E..=0x41` (`30..=65`): active EX code ID; handler index is `id - 0x1E` (`0..=35`)

## Cross-ROM Addresses

| Routine / Table | `A6BE` (White US) | `A3XE` (Blue US) | `A6BJ` (White JP) | `A3XJ` (Black JP) |
| :--- | :--- | :--- | :--- | :--- |
| `ClearModToolsExCode` | `0x0803CCF8` | `0x0803CCE0` | `0x0803D1B0` | `0x0803D198` |
| `ReapplyModToolsExCode` | `0x0803CD00` | `0x0803CCE8` | `0x0803D1B8` | `0x0803D1A0` |
| `SetAndApplyModToolsExCode` | `0x0803CD0C` | `0x0803CCF4` | `0x0803D1C4` | `0x0803D1AC` |
| `ModToolsExCodeHandlerTable` (36×ptr) | `0x0803CD38` | `0x0803CD20` | `0x0803D1F0` | `0x0803D1D8` |

## Execution Order

During NaviCust / Style recalculation (`A6BE` `0x0803787E..0x0803788A` and `0x08015B52..0x08015B5E`):
1. `NaviStatsInit` (`0x0804735E`)
2. NaviCust program effects (`0x0803C754`)
3. NaviCust bugs & `BugStop` (`0x0803C388`)
4. `ReapplyModToolsExCode` (`0x0803CD00`) — runs **after** `BugStop`, so EX side-effect bugs (`0x0803CDDC` Custom −1, `0x0803CE1C` Custom −2, `0x0803CE00` Poison Panel Trail `ns[0x1F] = 1`) cannot be suppressed by `BugStop`.

## 36-Entry EX Code Table (`0x0803CD38`, `id = 0x1E + idx`)

| Raw ID | Idx | US Code | Effect (`NaviStats` write) | Side Effect |
| :---: | :---: | :--- | :--- | :--- |
| `0x1E` | 0 | `JIEU1AWT` | `HP+100` (`ns[0x2C] += 20`) | none |
| `0x1F` | 1 | `U2IEOSKW` | `HP+150` (`ns[0x2C] += 30`) | none |
| `0x20` | 2 | `ASK3IETN` | `HP+200` (`ns[0x2C] += 40`) | none |
| `0x21` | 3 | `SIE1TMSD` | `HP+250` (`ns[0x2C] += 50`) | none |
| `0x22` | 4 | `SEIUT1NG` | `HP+300` (`ns[0x2C] += 60`) | none |
| `0x23` | 5 | `GJHURIE2` | `HP+350` (`ns[0x2C] += 70`) | none |
| `0x24` | 6 | `AWE3ETSW` | `HP+400` (`ns[0x2C] += 80`) | `Custom -1` (`0x0803CDDC`) |
| `0x25` | 7 | `3MZNBXH1` | `HP+450` (`ns[0x2C] += 90`) | `Custom -1` |
| `0x26` | 8 | `2YTIWOAM` | `HP+500` (`ns[0x2C] += 100`) | `Custom -1` |
| `0x27` | 9 | `O3IUTNWQ` | `HP+550` (`ns[0x2C] += 110`) | `Custom -1` |
| `0x28` | 10 | `ZMJ1IGIE` | `HP+600` (`ns[0x2C] += 120`) | `Custom -2` (`0x0803CE1C`) |
| `0x29` | 11 | `SRUEIT3A` | `HP+650` (`ns[0x2C] += 130`) | `Custom -2` |
| `0x2A` | 12 | `AKZ21UMW` | `HP+700` (`ns[0x2C] += 140`) | `Custom -2` |
| `0x2B` | 13 | `KTEIUE2D` | `SprArmor` (`ns[0x01] = 1`) | none |
| `0x2C` | 14 | `SI1IEMGO` | `BrakBust` (`ns[0x06] = 1`) | `Custom -2` |
| `0x2D` | 15 | `SKDSHUEO` | `BrakChrg` (`ns[0x0E] = 1`) | `Custom -1` |
| `0x2E` | 16 | `GKHU1KHI` | `ShdwShoe` (`ns[0x02] = 1`) | none |
| `0x2F` | 17 | `PEOTIR2G` | `FlotShoe` (`ns[0x02] = 2`) | none |
| `0x30` | 18 | `ZN3UDOIQ` | `AirShoes` (`ns[0x03] = 1`) | `Custom -1` |
| `0x31` | 19 | `SKJGURN2` | `UnderSht` (`ns[0x04] = 1`) | none |
| `0x32` | 20 | `ZBKD1UEW` | `Block` (`ns[0x0F] = 2`) | none |
| `0x33` | 21 | `EIR3BM3I` | `Shield` (`ns[0x0F] = 4`) | none |
| `0x34` | 22 | `SK13EO1M` | `Reflect` (`ns[0x0F] = 6`) | `Custom -1` |
| `0x35` | 23 | `L3KJGUEO` | `AntiDmg` (`ns[0x0F] = 8`) | `Custom -1` |
| `0x36` | 24 | `JDKGJ1U2` | `MegFldr+1` (`ns[0x14] = min(+1, 10)`) | none |
| `0x37` | 25 | `3DIVNEIQ` | `MegFldr+2` (`ns[0x14] = min(+2, 10)`) | `Custom -1` |
| `0x38` | 26 | `XBCJF2RI` | `FstGauge` (`ns[0x18] = 1`) | `Custom -2` |
| `0x39` | 27 | `UIEU2NGO` | `SneakRun` (`ns[0x1A] = 1`) | none |
| `0x3A` | 28 | `SJH1UEKA` | `Humor` (`ns[0x22] = 1`) | none |
| `0x3B` | 29 | `DMGEIO3W` | `HP+800` (`ns[0x2C] += 160`) | `Poison Trail` (`0x0803CE00`, `ns[0x1F] = 1`) |
| `0x3C` | 30 | `SM2UIROA` | `HP+900` (`ns[0x2C] += 180`) | `Poison Trail` |
| `0x3D` | 31 | `CNJDU2EM` | `HP+1000` (`ns[0x2C] += 200`) | `Poison Trail` |
| `0x3E` | 32 | `URY33RRO` | `MegFldr+3` (`ns[0x14] = min(+3, 10)`) | `Poison Trail` |
| `0x3F` | 33 | `FFIM1OWE` | `MegFldr+4` (`ns[0x14] = min(+4, 10)`) | `Poison Trail` |
| `0x40` | 34 | `SKFBM3UW` | `MegFldr+5` (`ns[0x14] = min(+5, 10)`) | `Poison Trail` |
| `0x41` | 35 | `KSIK1EIG` | `GigFldr+1` (`ns[0x15] = min(+1, 10)`) | `Poison Trail` |
