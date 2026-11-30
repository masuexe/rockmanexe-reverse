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
- If `len(sp) % 1024 != 0`, a **64-byte** SDK/emulator header precedes the payload; otherwise offset `0`.
- Immediately following is a **60-entry big-endian `int32` size table** (`>60i`, 240 bytes).
- Starting at the first `PK\x03\x04` signature, chunks for each TOC entry `idx` with `size > 0` are stored sequentially. Chunks beginning with `PK\x03\x04` are ZIP local-file-header streams (compression method `0` = stored, `8` = raw DEFLATE `-15`).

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

---

## 3. Audio Format (MFi / MLD, Yamaha MA-3 / MA-5)

- Music and SFX use NTT DoCoMo **MFi2 / MFi3 / MFi5** (`.mld`, `melo` magic) targeting Yamaha **MA-3 (`YMU762`)** / **MA-5 (`YMU765`)** FM sound chips.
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
