# Rockman EXE N1 Battle (WSC) — Sound Driver & BGM Specification

- **Verified ROM**: *Rockman EXE N1 Battle (J)* (`.wsc`, `4,194,304` bytes)
- **Footer (`0x3FFFF0..0x3FFFFF`)**: Reset `JMP 0xFF80:0x0000`, Publisher `0x36` (Capcom), Color `0x01`, Game ID `0x01`, Rev `0x01`, ROM Size `0x06` (32 Mbit), Save `0x02`, Flags `0x04`, Mapper `0x00`, Checksum `0x85B7`
- **Audit Date**: 2026-12-23

---

## 1. Driver Layout & Entry Points

At reset (`0x3FF800`), the cartridge maps ROM0 (`port 0xC2 = 0xF2` -> physical `0x320000`) and ROM1 (`port 0xC3 = 0xF3` -> physical `0x330000`). The entire sound driver resides at the end of Bank `0x33` (`0x33E950..0x33FFFF`, length `0x16B0` bytes, segment `0x3E95:0000`) with working RAM at `DS = 0x0FC3` (`0x0FC30..0x0FD6F`).

| Far Address | File Offset | Purpose |
| :--- | :--- | :--- |
| `0x3E95:0x0348` | `0x33EC98` | **Init**: writes `0x0F` to ports `0x90` (`SND_CTRL`) and `0x91` (`SND_OUT`), `0x20` to `0x8F` (`SND_WAVE_BASE`, wave RAM at `0x0800`), then invokes command `0x0000` (silence) and one tick. |
| `0x3E95:0x0000` | `0x33E950` | **Command / Play (`AX = song_id`)**: loads song header tracks from table `0x0B47` (or drum sub-song table `0x0CE3` when `DS:[0x0139] != 0`). Called by game C wrapper `0x2000:0x0192` (`0x320192`). |
| `0x3E95:0x0141` | `0x33EA91` | **Frame Tick**: updates drum control track, priority channels `0..3`, and BGM channels `4..7`, then flushes dirty hardware registers. |

### Frame Timing
The Line Compare interrupt handler at `0x2000:0x00B0` (`0x3200B0`, INT4 / scanline `0`) saves `port 0xC0` (`BANK_ROM_LINEAR`), switches `port 0xC0 = 0xFF` (mapping linear `0x40000..0xFFFFF` to physical `0x340000..0x3FFFFF`), calls `0x3E95:0x0141`, and restores `port 0xC0`. With standard WonderSwan timing (`159` lines × `256` cycles @ `3.072 MHz`), the sequencer runs at **`3,072,000 / 40,704 ≈ 75.4717 Hz`**.

---

## 2. Internal Tables (`0x3E95:xxxx`)

| Offset | File Offset | Size | Contents |
| :--- | :--- | :--- | :--- |
| `0x00D9` | `0x33EA29` | 20 B | Track command jump table (`0` = end, `1..=4` = priority ch `0..3` + mask BGM ch `4..7`, `5..=8` = BGM ch `4..7`, `9` = drum control track) |
| `0x03F5` | `0x33ED45` | 32 B | Drum control track opcode jump table (`0xF0..=0xFF`) |
| `0x0552` | `0x33EEA2` | 192 B | 96-entry `u16` WonderSwan 11-bit period table (`notes 0x00..=0x5F`, `f = 3,072,000 / (32 * (2048 - P))`) |
| `0x063A` | `0x33EF8A` | 34 B | Voice track opcode jump table (`0xEF..=0xFF`) |
| `0x06D2` | `0x33F022` | 8 B | Hardware volume I/O port map (`0x88, 0x89, 0x8A, 0x8B` × 2) |
| `0x06DA` | `0x33F02A` | 8 B | Hardware pitch I/O port map (`0x80, 0x82, 0x84, 0x86` × 2) |
| `0x0890` | `0x33F1E0` | 48 B | Drum note -> drum macro ID (`1..=5`) map |
| `0x08C0` | `0x33F210` | 10 B + data | 5 relative-offset pitch envelopes (`(delay_ticks: u8, offset: i16)`, `0xF0` relative loop, `0x00` end) |
| `0x097C` | `0x33F2CC` | 160 B | 10 WonderSwan 32×4-bit waveforms (`16` bytes each; low nibble = even sample, high nibble = odd sample) |
| `0x0A1C` | `0x33F36C` | 22 B + data | 11 relative-offset volume envelopes (`(delay_ticks: u8, attenuation: u8)`, `0x00` end) |
| `0x0B27` | `0x33F477` | 32 B | Signed pan (`-16..=+15`, centered at `0x0B37`) -> attenuation byte (`high nibble = L`, `low nibble = R`) |
| `0x0B47` | `0x33F497` | 412 B | 103-entry main song/SFX far pointer table `(seg: u16, off: u16)`; all entries use `seg = 0x7E76` (`0x37E760..0x387ECC`) |
| `0x0CE3` | `0x33F633` | 24 B | 6-entry drum macro far pointer table; all entries use `seg = 0x7E68` (`0x37E680..0x37E760`) |

---

## 3. Channel Structure & Bytecode

Each of the 8 voice channels occupies `0x26` bytes (`0x00..0x12F` in `DS = 0x0FC3`); the drum control track occupies `0x130..0x13C`.

### Song Header Format
Sequence of `(cmd: u8, rel_off: u16)` records terminated by `cmd == 0x00`. Track start offset is `(offset_after_rel_off) + rel_off`.

### Voice Track Opcodes (`cmd 1..=8`)
- `0x00..=0x5F, dur`: Play note `(b + transpose)` for `dur` ticks (`base_pitch = pitch_table[note] + detune`). If followed immediately by `0xF8`, sets tie flag (`0x0004`) so the next note keeps running envelopes without retriggering.
- `0x60..=0x7F, dur`: Rest for `dur` ticks (mutes output and sets `0x0100`).
- `0xEF, mode`: Channel 4 noise mode (`0` = wave, `1..=8` = LFSR noise tap `mode - 1`, writes `0x30 | (mode - 1)` to port `0x8E` and bit 7 of port `0x90`).
- `0xF0, rel16`: Relative jump (backward jump = track loop).
- `0xF1, rel16`: 1-level subroutine call (saves return offset in `+0x0A`).
- `0xF2`: Subroutine return.
- `0xF3`: Mark repeat loop start (`+0x1D`).
- `0xF4, count`: Repeat `count` times (returns to `+0x1D` while counter > 0).
- `0xF5, id`: Select pitch envelope `id` (`0..4`).
- `0xF6, id`: Select waveform `id` (`0..9`).
- `0xF7, id`: Select volume envelope `id` (`0..10`).
- `0xF8`: Tie / no-op if encountered standalone.
- `0xF9, delta`: Transpose (`0` resets transpose to `0`; non-zero adds signed `i8`).
- `0xFA, delta`: Signed 8-bit detune added directly to 11-bit period register.
- `0xFB, pan`: Signed pan (`-16..=+15`) looked up at `0x0B37 + pan`.
- `0xFC, gate`: Key-off threshold; when `duration == gate` and not tied, mutes channel (`0x04E2`). `0` = full sustain.
- `0xFD, vol`: Set base channel volume (`0..15`).
- `0xFE` / `0xFF`: End of track (sets `FLAG_STOPPED | FLAG_DIRTY_VOL`, zeroes volume).

### Drum Control Track (`cmd 9`)
Reads `0x00..=0x5F, dur` (triggers `drum_map[b + transpose]` from table `0x0CE3`, which plays on priority channel 3 / hardware channel 4) and supports `0xF0` jump, `0xF1`/`0xF2` call/ret, `0xF3`/`0xF4` repeat, `0xF8` nop, `0xF9` transpose, `0xFD` skip 1 byte, and stop on other `>= 0xF5` opcodes.

---

## 4. BGM Catalog (`0x02..=0x11`)

All 16 BGM tracks share a 1-to-1 correspondence and ordering with *Rockman EXE Battle Chip GP* (`A89J` songs `1, 3..=17`). Slots `0x00` (silence), `0x01`, and `0x12..=0x1F` are empty/control slots; `0x20..=0x66` are sound effects.

| Song ID | ROM Offset | Ticks (75.47 Hz) | Loops | Tracks Used | Sound BOX Disc 6 (`6-17..6-32`) | Battle Chip GP Counterpart |
| :--- | :--- | ---: | :---: | :--- | :--- | :--- |
| `0x02` | `0x37E77E` | 2358 (31.24s) | No | Ch 1–3 + Drum | `6-17` メインテーマ（タイトル） | GP `1` (`6-1` メインテーマ（タイトル）) |
| `0x03` | `0x37F02E` | 2048 (27.14s) | Yes | Ch 1–3 + Drum | `6-18` バトルチップGP開催/フリーバトル | GP `3` (`6-4` バトルチップGP開催) |
| `0x04` | `0x37F30F` | 2880 (38.16s) | Yes | Ch 1–4 (no drum) | `6-20` インターネットエリア | GP `4` (`6-12` キャラクターBGM3（メイル）) |
| `0x05` | `0x37FD78` | 3808 (50.46s) | Yes | Ch 1–3 + Drum | `6-19` メインメニュー | GP `5` (`6-2` キャラクターセレクト/メインメニュー) |
| `0x06` | `0x3807D4` | 3520 (46.64s) | Yes | Ch 1–3 + Drum | `6-21` PETメニュー | GP `6` (`6-5` キャラクターBGM2（デカオ、マリィ）/PETメニュー) |
| `0x07` | `0x380DA4` | 3840 (50.88s) | Yes | Ch 1–3 + Drum | `6-23` バトルチップショップ | GP `7` (`6-6` バトルチップショップ) |
| `0x08` | `0x3814FA` | 4608 (61.06s) | Yes | Ch 1–3 + Drum | `6-25` プログラムデッキ | GP `8` (`6-8` プログラムデッキ) |
| `0x09` | `0x381B3D` | 2816 (37.31s) | Yes | Ch 1–3 + Drum | `6-24` バトルチップGP会場 | GP `9` (`6-7` バトルチップGP会場) |
| `0x0A` | `0x382390` | 3456 (45.79s) | Yes | Ch 1–3 + Drum | `6-22` フレンドバトル大会 | GP `10` (`6-3` キャラクターBGM1（熱斗、快太）) |
| `0x0B` | `0x382B9B` | 2400 (31.80s) | Yes | Ch 1–3 + Drum | `6-28` フォルテ登場! | GP `11` (`6-13` キャラクターBGM4（炎山）) |
| `0x0C` | `0x3831CD` | 3552 (47.06s) | Yes | Ch 1–3 + Drum | `6-26` バトルBGM1 | GP `12` (`6-10` バトルBGM1) |
| `0x0D` | `0x383CC3` | 3408 (45.16s) | Yes | Ch 1–3 + Drum | `6-27` バトルBGM2（準決勝） | GP `13` (`6-11` バトルBGM2（決勝戦）) |
| `0x0E` | `0x384723` | 3132 (41.50s) | Yes | Ch 1–3 + Drum | `6-29` バトルBGM3（決勝戦） | GP `14` (`6-14` バトルBGM3（ファイナルバトル、通信対戦）) |
| `0x0F` | `0x385371` | 2816 (37.31s) | Yes | Ch 1–3 + Drum | `6-30` バトル勝利! | GP `15` (`6-9` 対戦カード/バトル勝利!) |
| `0x10` | `0x38598F` | 3600 (47.70s) | Yes | Ch 1–4 (no drum) | `6-31` バトルチップGP優勝 | GP `16` (`6-15` バトルチップGP優勝) |
| `0x11` | `0x386020` | 3312 (43.88s) | Yes | Ch 1–3 + Drum | `6-32` スタッフロール | GP `17` (`6-16` スタッフロール) |
