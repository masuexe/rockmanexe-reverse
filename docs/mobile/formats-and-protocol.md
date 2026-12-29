# DoJa Mobile Formats, ScratchPad Layout & Capcom i-mode Protocol (PoN / LoN)

Verified against preserved NTT DoCoMo DoJa releases of *Rockman EXE: Phantom of Network* (`PoN`) and *Rockman EXE: Legend of Network* (`LoN`).

---

## 1. Distribution Package Structure

Each DoJa release consists of three files:
1. **`.jam`** — Text descriptor (`AppClass=app.AppMain`, `DrawArea=240x240`, `AppParam=10000` [PoN] / `10001` [LoN], `SPsize=511900` [PoN] / `512000` [LoN]).
2. **`.jar`** — Standard JVM `.class` bytecode (14 classes in PoN, 13 classes in LoN — `app/Mail` removed in LoN) plus bundled non-class resources.
3. **`.sp` (ScratchPad)** — Persistent binary storage containing episodic game data, text tables, audio, GIF sprites, and save slots at fixed byte offsets.

### Native Loop Timing
- Fixed logic loop inside `app/CpCanvas` at ~15–16 Hz (`1000 / 16 = 62 ms` per tick), using integer speeds and tick counters with no delta-time scaling.

---

## 2. ScratchPad (`.sp`) Binary Container & Text Tables

### Outer TOC Header
The preserved PoN payload is 511,900 bytes and the LoN payload is 512,000 bytes. A 64-byte SDK header may precede either. Determine the header length by subtracting the title’s payload length from the file length. In particular, headerless PoN is not a multiple of 1,024 bytes.

Read the size words as big-endian `u32` from payload offset 0. The header also stores other fields, including the scenario base at word 48. The image directory below only needs the first four words. Do not sum the entire header or search player save data for a ZIP signature.

### ScratchPad GIF packs

Verified on the Japanese and English translation samples of both games. The first resource (entry 0) starts at payload offset 3,544 in PoN and 3,664 in LoN. Entry `i` for `1 ≤ i ≤ 3` starts at that base plus the sum of the first `i` size words. Slice exactly the number of bytes given by word `i`.

| Game | Entry 1 | Entry 2 | Entry 3 | Total sheets |
| --- | --- | --- | --- | --- |
| PoN | 42 raw | 16 ZIP | 22 raw | 80 |
| LoN | 56 ZIP | 14 ZIP | 24 raw | 94 |

- Each ZIP contains one deflated member named `data.dat`. Japanese samples use a ZIP data descriptor with signature `PK 07 08`. English translation samples put CRC-32 and sizes in the local header. Verify the compressed length, decompressed length and CRC-32 before using the result.
- Each uncompressed pack begins with one big-endian `u32` byte length per sheet, followed by consecutive GIFs in slot order. There is no count prefix. The table and all GIF lengths exactly consume the pack.
- These samples contain single-frame indexed GIFs with full-canvas frames. Preserve palette indices and the optional transparent index. LoN entry 3, zero-based slot 16 fails the Rust gif 0.14.2 strict LZW end-code check. The default decoder produced the complete raster.
- Cross-checking all 348 sheets across the four samples against ImageMagick yielded identical dimensions and RGBA CRC-32 values. PoN entry 3 has 265,832 pixels across the Japanese sheets and 216,002 across the English sheets. Derive sizes from the selected version.

### `sdat` Sub-Container Format
- Starts with `N` big-endian `uint32` chunk sizes (`N = first_PK_offset / 4`), followed immediately by `N` concatenated `PK\x03\x04` streams.

### Verified ScratchPad Text Table Indices (CP932 / Shift-JIS, NUL-padded fixed records)

| TOC Index | Content | Record Line Width | Lines / Record | Games |
| :---: | :--- | :---: | :---: | :--- |
| `9` | Mail titles | 30 B | 1 | PoN only |
| `10` | Mail bodies | 30 B | 3 | PoN only |
| `11` | System messages | 30 B | 3 | PoN, LoN |
| `12` | Chip descriptions | 30 B | 2 | PoN, LoN |
| `13` | NaviCust program descriptions | 30 B | 2 | PoN, LoN |
| `19` | NaviCust program names | 16 B | 1 | PoN, LoN |
| `22` | BattleChip names | 16 B | 1 | PoN, LoN |
| `29` | Enemy names | 16 B | 1 | PoN, LoN |
| `35` | Menu help messages | 30 B | 3 | PoN, LoN |

### Raw Asset Slices in ScratchPad (excluding 64-byte SDK header)

| Virtual Download Path | Offset | PoN Length | LoN Length |
| :--- | :---: | :---: | :---: |
| `data/data*` | `3396` (`0x0D44`) | `365,281` B | `364,096` B |
| `data/mld/mld*` | `420,624` (`0x66B10`) | `19,841` B | `22,474` B |

### 2.1 Persistent Save Slot vs. Scenario / Quest ScratchPad Region (`dat[48]`)

Verified from `app/CpCanvas` bytecode (`writeSP`, `Save`, `Load`, `GetData`, `GetScenario`, `QDawn`, `QClear`, `MapSet`, `IventRead`, `IventMain`, `Option`):

| ScratchPad Region (excluding 64-byte SDK header) | PoN | LoN | Contents |
| :--- | :---: | :---: | :--- |
| `writeSP()` header table (`dat[]`) | `pos=0, len=300` (75 × BE32) | `pos=0, len=400` (100 × BE32) | TOC sizes, active scenario/quest sizes, `dat[48]` scenario base offset, `dat[49]` init flag |
| Local save slot (`Save(0)` / `Load(0)`) | `pos=300`, 437 × BE32 (`1,748` B) | `pos=400`, 548 × BE32 (`2,192` B) | Player stats, folders, chips, `sina_no`, `sina_flg`, `quest_no`, `talk_flg`, `item_flg`, `tobi_flg`, `chara_flg`, `dat[58..63]` |
| Active scenario & quest payload (`dat[48]`) | `pos=dat[48]` (`368,677` JP / `354,573` EN) | `pos=dat[48]` (`367,492` JP) | In-place `m.dat` (machi + map objects/NPCs), `e.jar` (events), `s.dat` (scenario dialogue), active quest `m.dat`/`e.jar`/`s.jar` |

- **Separation of flags vs. placement data**: `Save(0)`/`Load(0)` only serializes progress flags (`sina_no`, `quest_no`, `item_flg`, `tobi_flg`, `chara_flg`, `talk_flg`) and never writes `sp[dat[48]..]`. Map object placements (`m_warp`, `m_item`, `m_tobi`, `m_chara`), event scripts, and dialogue are read directly from `sp[dat[48]..]` via `GetData(idx)`.
- **Chapter delta semantics (`GetScenario`)**:
  - PoN ships scenarios `1..8` and quests `1..63`; LoN ships scenarios `1..9` and quests `1..64`.
  - `GetScenario(1)` writes the full base `m.dat` (PoN: `4,424` B = `836` B machi/move/talk tables + `69 × 48` B map records + `276` B initial map flags), `e.jar`, and `s.dat` into `sp[dat[48]..]`.
  - `GetScenario(N)` for `N >= 2` is a **delta patch** on top of scenario 1: in PoN it preserves `m_warp`/`m_item`/`m_tobi` while overwriting the `836` B machi header and the `12` B `m_chara[0..2]` slice (offset `+32` within each 48-byte map record), mutating RAM `item_flg`/`tobi_flg`/`chara_flg`, and wrapping machi quest NPCs with `QGard(0)`/`QGard(1)`.
  - `QDawn(0, quest_no)` (PoN) / `QDawn(quest_no)` (LoN) patches quest slot `m_chara[3]` (offset `+44` in PoN's 48-byte map record), machi quest NPCs, quest `e.jar`, and quest `s.jar` into `sp[dat[48]..]`.
  - Because `GetScenario(N >= 2)` and `QDawn` mutate RAM flags, the original game's `Option()` cloud-save recovery sequence explicitly runs `GetScenario(1)` → `GetScenario(sina_no)` → `QDawn(quest_no)` → `Load(0)` and resets `i_cnt[0..1] = 0` so `IventRead` re-parses the new `e.jar` header.

#### PoN 48-Byte Map Record (`GetData(3)`, stride `48` B × `69` maps, BE32 words)

| Word Offset | Field | Bit Layout (LSB = bit 0) |
| :---: | :--- | :--- |
| `0..1` | `m_warp[0..3]` | Four packed 16-bit warp destinations (2 per word: low16 = `[0]`/`[2]`, high16 = `[1]`/`[3]`) |
| `2..5` | `m_item[0..3]` | `bits[0..4]` type (`0`=chip, `1`=zenny×10, `4`=FullEnrg, `5`=RegUp, `6`=HP Mem, `7`=Slot), `bits[5..13]` value, `bits[14..18]` tile X, `bits[19..23]` tile Y |
| `6..7` | `m_tobi[0..1]` | `bits[0..7]` event1, `bits[8..15]` event2, `bits[16..20]` tile X, `bits[21..25]` tile Y |
| `8..11` | `m_chara[0..3]` | `bits[0..4]` sprite ID (`1..30` visible solid NPC/object, `31` invisible floor trigger), `bits[5..12]` event1, `bits[13..20]` event2, `bits[21..25]` tile X, `bits[26..30]` tile Y (`m_chara[3]` reserved for active quest) |

- **PoN `m_data` tile bitmask** (`24 × 18` grid, 4-bit nibbles in `JarGet(6)` `216` B/map): `MapSet` overlays active `item_flg` as `32 + idx`, active `tobi_flg` as `64 + idx`, and active `chara_flg` (with `spr > 0`) as `(base_tile << 16) + 128 + idx`.
- **PoN `e.jar` (`data.dat`) event script format**: BE32 `N` (event count), `N` BE32 word-lengths (`i_siz`), followed by packed BE32 command words unpacked by `IventMain`:
  - `ivent_set = w & 3` (`0`=dialogue, `1`=effect/audio/wait, `2`=state/flag/battle, `3`=end)
  - `i_id[0] = (w >> 2) & 63`, `i_id[1] = (w >> 8) & 255`, `i_id[2] = (w >> 16) & 1023`, `i_id[3] = (w >> 26) & 31`
  - `ivent_set == 2, i_id[0] == 1` mutates map object flags for `map = i_id[1]`: `i_id[2] = 0..3` → `item_flg`, `4..5` → `tobi_flg[idx-4]`, `6..9` → `chara_flg[idx-6]` set to `i_id[3]`.
- **PoN Save Word Indices (`Save(0)` / `Load(0)`, 437 × BE32)**: `sav[0..5]` = `map_no, map_x, map_y, max_hp, now_hp, zenny`; `sav[16]` = `back_menu`; `sav[286..306]` = `talk_flg[0..20][0..3]` (8 bits/slot); `sav[317..325]` = `item_flg` (1 bit/slot); `sav[326..334]` = `tobi_flg` (2 bits/slot); `sav[335..352]` = `chara_flg` (2 bits/slot, 4 maps/word); `sav[353..356]` = `quest_flg, machi_no, sina_no, sina_flg`; `sav[360]` = `quest_no`.

---

## 3. Audio Format (MFi / MLD, Yamaha MA-3 / MA-5)

- Music and SFX use NTT DoCoMo **MFi2 / MFi3 / MFi5** (`.mld`, `melo` magic, `vers="0500"`, `note=0001`, `exst=0001`) targeting Yamaha **MA-3 (`YMU762`)** / **MA-5 (`YMU765`)** FM sound chips (30 MLDs in PoN, 28 MLDs in LoN inside `data/mld/mld*` at ScratchPad offset `0x66B10`).
- **Pitch Base Convention**:
  - Melodic channels (`mode != 1`): `midi_note = 45 + (status & 0x3F) + octave_shift * 12` (MFi pitch `0` = A2 / MIDI 45; octave bits `00→0, 01→+1, 10→-2, 11→-1`).
  - Percussion channels (`ch == 9`, `FF BA` with `(arg & 7) == 1`, or `FF E1` bank `52`): `midi_note = 35 + (status & 0x3F) + octave_shift * 12` (GM drum map 35–79).
- **Bank & Program (`FF E1` / `FF E0`)**: PoN/LoN use banks `2`, `3` (`GM program = ((bank & 1) << 6) | (arg & 0x3F)`) and bank `52` (percussion).
- **Pitch Bend & Modulation**: `FF E7` sets bend range, `FF E9` latches fine bend (center `32`), `FF E4` executes coarse bend, `FF E8` executes fine bend immediately, and `FF EA` sets vibrato modulation depth (`0..63`).
- **Sampled Audio (`adat` & `0x7F` Resource Events)**: 4 MLDs in PoN and 4 in LoN embed `adat` chunks with `0x81` `adpm` headers (`8 kHz`, `4-bit`, `1 ch`) encoded as **ITU-T G.726 32 kbps ADPCM** (low nibble first). Track `0x7F` events trigger (`cmd=0x00`: `arg1 = (voice << 6) | res_idx`, `arg2 = velocity & 0x3F`) and adjust per-voice volume (`cmd=0x80`) or pan (`cmd=0x81`).
- Features 6-waveform 4-operator FM synthesis (`WS_SINE`, `WS_HALF_SINE`, `WS_ABS_SINE`, `WS_PULSE_SINE`, `WS_ALT_2X_SINE`, `WS_ABS_2X_SINE`), 26-note FM/noise drum kit, stereo panpot, 12-bit pitch bend, vibrato modulation, and MA-5 stereo reflection.

---

## 4. Capcom i-mode HTTP Protocol (`dataget.php`, `isr.php`, `iexe_score.php`)

Game clients communicate via `javax.microedition.io.Connector` / `com.nttdocomo.io.HttpConnection`, expecting `HTTP 200`, `Content-Type: application/octet-stream`, and header `X-CAPCOM-STATUS: OK`.

### 4.1 Asset Download (`CpDataDownload.getDataEx` → `dataget.php`)
- Query parameters: `path`, `offset`, `length` (byte-range slice).
- Paths:
  - `data/rank/<month>` — Monthly ranking course payload
  - `data/mld/mld*` — MFi/MLD audio bundle
  - `data/data*` — Main episodic data bundle

### 4.2 CGI / Cloud Save / Portal Endpoints (`isr.php` & `iexe_score.php`)
- Game ID parameter `k`: **`4420`** = PoN, **`4421`** = LoN (also inferred from `b0=2192` or `exe2`/`exelon` path).
- Action parameter `ty`:

| `ty` | Client Call | Request / Payload | Response Format |
| :--- | :--- | :--- | :--- |
| *(empty)* | `CGI(0, 0)` / `CGI(5, 0)` | — | `0x01` + BE32 `YYYYMMDD` server date |
| `buyreg` | `CGI(4, 0)` | — | `0x01 0x00` (registration / unlock OK) |
| `scck` | `CGI(1, sc)` | Scenario ID | `0x01 0x00 0x65` (episodic scenario unlocked) |
| `pts` | `CGI(2, qt)` | `qt` = points spent | `0x01` + BE16 remaining portal points |
| `fg` / `exefg` | `CGI(3, idx)` / `CGI(6, idx)` | `x0` = rival player ID | `0x01` + 30 × LE16 chip IDs (60 B rival folder) |
| `save` | `DataSave` (POST) | **1,748 B** (PoN) / **2,192 B** (LoN) | `0x03 0x03` (`http_error == 3`, `zan == 3` required!) |
| `load` | `Load(1)` / `Load(2)` | `b0` = expected save size | `0x01` + save bytes, or `0x8C 0x00` (`140`) if absent |
