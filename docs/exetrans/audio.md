# Rockman EXE Transmission — GameCube Audio Layout (`main.dol`, DSP ADPCM, THP)

- **Audit date**: 2026-12-23
- **Verified images**:
  - `GREJ08` (*Rockman EXE Transmission*, Japan Rev 1)
  - `GREE08` (*Mega Man Network Transmission*, USA)

---

## 1. `main.dol` BGM Descriptor Table

Both `GREJ08` (Rev 1) and `GREE08` store an identical 30-entry BGM descriptor table in `main.dol`, terminated by `id = 9999` (`0x270F`).

- **`GREJ08` (JP Rev 1)**: file offset `0x38C0E4` (VA `0x8038F0E4`), `PlayBGM(ctx, id)` at `0x8008A9E8`
- **`GREE08` (USA)**: file offset `0x38DC44`, `PlayBGM(ctx, id)` at `0x801C10C4`
- **Region/revision-agnostic anchor**: locate the NUL-terminated string `"audio/BM20_04_L.dsp\0"` in `main.dol`, map its file offset to its DOL section VA, then search `main.dol` for the 4-byte big-endian pointer to that VA; the table begins at `hit - 4`.

### Entry Structure (20 bytes, big-endian)

| Offset | Size | Type | Field | Notes |
| :---: | :---: | :---: | :--- | :--- |
| `+0x00` | 2 | `u16` | `id` | Song ID (`0..29`; `9999` terminates table) |
| `+0x02` | 2 | `u16` | `pad0` | Zero padding |
| `+0x04` | 4 | `u32` | `left_path_va` | Pointer to FST path string (`audio/*_L.dsp`) |
| `+0x08` | 4 | `u32` | `right_path_va` | Pointer to FST path string (`audio/*_R.dsp`) |
| `+0x0C` | 1 | `u8` | `volume` | Native playback volume (`105..=125` out of `127`) |
| `+0x0D` | 1 | `u8` | `loop` | `1` = seamless loop, `0` = one-shot |
| `+0x0E` | 2 | `u16` | `pad1` | Zero padding |
| `+0x10` | 4 | `u32` | `loop_byte_off` | Byte offset into ADPCM data after the `0x60`-byte `.dsp` header |

### Key Verified Invariants

- **Loop metadata lives in `main.dol`, NOT in the `.dsp` headers**: every single one of the 60 `audio/*.dsp` files has `loop_flag = 0` in its `0x60`-byte header. The game's streaming driver reads `loop` and `loop_byte_off` exclusively from this `main.dol` table.
- **Exact frame alignment**: every looping entry has `loop_byte_off % 8 == 0`, so the loop point falls on an exact 8-byte DSP ADPCM frame (`loop_frame = loop_byte_off / 8`, `loop_sample = loop_frame * 14`).
- **JP/US parity**: all 60 `audio/*.dsp` filenames, byte sizes, and `main.dol` BGM table fields (`id`, `volume`, `loop`, `loop_byte_off`) are identical between `GREJ08` (Rev 1) and `GREE08`.

---

## 2. `audio/*_{L,R}.dsp` Stream Format

- Standard Nintendo GameCube mono DSP ADPCM (`format = 0`, `sample_rate = 32000 Hz`, `0x60`-byte big-endian header followed by 8-byte frames of 14 samples each).
- Left and right channels are stored as separate paired FST files (`audio/<stem>_L.dsp` and `audio/<stem>_R.dsp`).
- Total raw size across all 60 `.dsp` files: `90.04 MiB`.

---

## 3. Complete 30-Track DSP BGM Table & OST Cross-Reference

Cross-referenced against `PlayBGM` callers in `main.dol` and the official *ROCKMAN EXE TRANSMISSION SOUND TRACK* (SuperSweep, `SRIN-1105`, 28 tracks):

| ID | Asset Stem | Vol | Loop | Duration | Loop Start | OST # | Official Japanese Title | English Title | Notes / Callers |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |
| `0` | `BM20_04` | 105 | 1 | 46.34s | 33.10s | 01 | タイトル | Title | Title screen |
| `1` | `BM01_06` | 105 | 1 | 110.77s | 17.81s | 03 | デンサンエリア | Densan Area | Den Area 1–3 |
| `2` | `BM01_07` | 107 | 1 | 48.49s | 1.66s | 04a | 火事のインターネット | Net on Fire | Opening fire stage |
| `3` | `BM03_08` | 115 | 1 | 70.59s | 0.00s | 06 | 庭園の電脳世界 | Garden Cyberworld | Garden Comp |
| `4` | `BM04_09` | 110 | 1 | 122.71s | 14.23s | 07 | 電気街の電脳世界 | Electric Town Cyberworld | Elec Town Comp |
| `5` | `BM05_10` | 120 | 1 | 106.01s | 18.71s | 08 | 水道局の電脳世界 | Waterworks Cyberworld | Waterworks Comp |
| `6` | `BM06_11` | 115 | 1 | 115.21s | 12.80s | 09 | 銀行の電脳世界 | Bank Cyberworld | Bank Comp |
| `7` | `BM07_12` | 120 | 1 | 113.56s | 10.32s | 11 | ゲームセンターの電脳世界 | Arcade Cyberworld | Arcade Comp |
| `8` | `BM08_13` | 113 | 1 | 104.35s | 4.20s | 12 | 発電所の電脳世界 | Power Plant Cyberworld | Power Plant Comp |
| `9` | `BM09_14` | 113 | 1 | 91.98s | 0.00s | 14 | 旧世代エリア | Old Generation Area | Old Area |
| `10` | `BM10` | 110 | 1 | 143.99s | 26.18s | 15 | 重力異常エリア | Gravity Anomaly Area | Strange Gravity Area |
| `11` | `BM11_16` | 115 | 1 | 147.15s | 12.39s | 16 | 無重力エリア | Zero-Gravity Area | Zero-Gravity Area |
| `12` | `BM12_17` | 125 | 1 | 176.05s | 0.00s | 17 | ゼロアカウント | Zero Account | Zero Account (`b0c`) |
| `13` | `BM14_19` | 115 | 1 | 123.86s | 10.30s | 22 | WWW跡地の電脳世界 | WWW Ruins Cyberworld | Stage `b0d` (Vacant WWW Comp, ShadowMan) |
| `14` | `BM13_18` | 117 | 1 | 118.03s | 17.70s | 21 | 伝説のWWWエリア | Legendary WWW Area | Stage `b0e` (PharaohMan; `0x800F27A4` near `b0ebyonh`) |
| `15` | `BM15-20` | 110 | 1 | 189.49s | 0.00s | 23 | ウラインターネット | Undernet | Undernet (`b0f`/`b11`) |
| `16` | `BM20_01` | 110 | 1 | 56.09s | 7.48s | 10a | ナビバトル | Navi Battle | Default boss BGM (`0x8013E670`) |
| `17` | `BM12_22` | 110 | 1 | 91.41s | 14.09s | 18 | vs.ゼロ | VS. Zero | Boss `C0c` (`0x8013E640`) |
| `18` | `BM15_23` | 113 | 1 | 58.18s | 11.64s | 24 | ファイアウォール | Firewall | Firewall boss (`0x802AF160`) |
| `19` | `BM15_24` | 115 | 1 | 130.50s | 11.41s | 25 | ドリームウイルスR | Dream Virus R | Boss `C19` (`0x8013E650`/`0x8013E660`) |
| `20` | `win` | 117 | 0 | 5.86s | — | 10b | クリア | Clear | Stage/boss clear fanfare |
| `21` | `eye` | 120 | 0 | 5.21s | — | 04b | アイキャッチ | Eye-Catch | Stage intro eyecatch |
| `22` | `room` | 110 | 1 | 16.00s | 0.00s | 05 | 熱斗の部屋 | Lan's Room | Netto's room / hub |
| `23` | `BM20_32` | 125 | 0 | 15.93s | — | — | — | Unused Track (`BM20_32`) | Soft electric-piano one-shot; no direct `PlayBGM(23)` caller found |
| `24` | `BM20_26` | 115 | 1 | 86.74s | 3.82s | 02 | 平和イベント | Peaceful Event | Upbeat story event |
| `25` | `BM20_28` | 113 | 1 | 78.17s | 0.00s | 13 | 怪しいイベント | Suspicious Event | Eerie story event |
| `26` | `BM20_29` | 120 | 1 | 80.02s | 8.00s | 19 | 脅威の出現イベント | Threat Appearance Event | Called in `b11bossx` and crisis cutscenes (OST 1:22, Shinji Hosoe) |
| `27` | `BM20_31` | 107 | 1 | 74.23s | 9.49s | 20 | 新たな決意 | New Determination | Mid-game resolve cutscene (OST 2:00, Ayako Saso) |
| `28` | `BM20_27` | 113 | 1 | 45.61s | 7.21s | 26 | ゼロの復活 | Revival of Zero | Ending cutscene (OST 1:36 = 2 loops + fade, Ayako Saso) |
| `29` | `gameover` | 110 | 0 | 8.86s | — | 28 | ゲームオーバー | Game Over | Game over jingle |

> Note: IDs `13` (`BM14_19`) and `14` (`BM13_18`) are swapped relative to their internal filenames and OST track numbers (`#22` vs `#21`).

---

## 4. `THPFiles/*.thp` Movie Audio (OP / ED)

Movie cutscenes use Nintendo THP v1.1 (`magic = "THP\0"`, `version = 0x00011000`) with JPEG video + 48,000 Hz stereo DSP ADPCM audio packets (each frame's audio block starts with an 80-byte header: `u32 chan_size`, `u32 num_samples`, `16x i16 coefs_l`, `16x i16 coefs_r`, `i16 yn1_l, yn2_l, yn1_r, yn2_r`, followed by `chan_size` bytes L ADPCM and `chan_size` bytes R ADPCM).

| FST Path | Regions | Frames | Rate | Duration | Audio-Only Size | Description |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `THPFiles/i20advtz.thp` | **JP only** (`GREJ08`) | 2,788 | 48,000 Hz | 93.03s | ~5.10 MiB | Vocal attract/OP movie (*Kaze wo Tsukinukete* / 風を突き抜けて); absent on `GREE08` |
| `THPFiles/i21opnng.thp` | JP & US | 1,800 | 48,000 Hz | 60.06s | ~3.30 MiB | Game Opening movie (regional voiceover + SFX + BGM) |
| `THPFiles/i23sroll.thp` | JP & US | 3,746 | 48,000 Hz | 124.99s | ~6.86 MiB | Ending / Staff Roll (**OST #27 `エンディング`**; clean BGM) |
