# Rockman EXE WS (WSC) — Sound Driver & BGM Specification

- **Verified ROM**: *Rockman EXE WS (J)* (`.wsc`, `4,194,304` bytes)
- **Footer (`0x3FFFF0..0x3FFFFF`)**: Reset `JMP 0xF000:0x0000`, Publisher `0x01` (Bandai), Color `0x01`, Game ID `0x35`, Rev `0x00`, ROM Size `0x06` (32 Mbit), Save `0x02`, Flags `0x04`, Mapper `0x00`, Checksum `0x90A0`
- **Audit Date**: 2026-12-25

---

## 1. Driver Layout & Entry Points

Unlike *Rockman EXE N1 Battle* (Capcom custom driver), *Rockman EXE WS* uses Bandai's WonderSwan Color sound driver located in the fixed `F000:xxxx` segment (`0x3F0000..0x3FFFFF`), with working RAM in `DS = 0x0000` (`0x0180..0x0341`: global state at `0x0180..0x019F`, 8 channel structs of `0x34` bytes each at `0x01A1..0x0340` — slots `0..3` for SFX, slots `4..7` for BGM).

| Far Address | File Offset | Purpose |
| :--- | :--- | :--- |
| `0xF000:0x3861` | `0x3F3861` | **Init**: disables Sound DMA (`0x4A..0x52`), writes `0x47` to `0x90` (`SND_CTRL`), `0x00` to `0x94` (HyperVoice off), `0x07` to `0x91` (`SND_OUT`), `0x18` to `0x8E` (`SND_NOISE_CTRL`), `0x03` to `0x8F` (`SND_WAVE_BASE`, wave RAM at `0x00C0`), and resets all 8 channel slots. |
| `0xF000:0x39C8` | `0x3F39C8` | **Play (`AX = song_id`)**: resolves `song_id` via directory `F000:2980`, switches ROM1 (`port 0xC3`), and loads each 6-byte track record `(ch_struct_off, hw_ch, track_off)` from segment `0x3000`. Called by BGM wrapper `0xF000:0x3761` and deduplicating game wrapper `0xF000:0x20BC`. |
| `0xF000:0x3B9D` | `0x3F3B9D` | **Frame Tick**: updates all 8 channel slots (`0..3` SFX first, masking `4..7` BGM on shared hardware channels) and writes WonderSwan PSG hardware registers (`0x80..0x90`). |
| `0xF000:0x37F7` | `0x3F37F7` | **Stop SFX** (`slots 0..3`); `0xF000:0x37D0` stops SFX immediately. |

### Frame Timing
The VBlank interrupt handler (`INT 6` at `0xF000:0x0172`, `out 0x40, $0xB6`) calls `0xF000:0x3B9D` every VBlank — including on lag frames when `SS:[0x0141] != 0` (`0x3F01E1` and `0x3F01F9`). With standard WonderSwan timing (`159` lines × `256` cycles @ `3.072 MHz`), the sequencer runs at **`3,072,000 / 40,704 ≈ 75.4717 Hz`**.

---

## 2. Internal Tables (`F000:xxxx`)

| Offset | File Offset | Size | Contents |
| :--- | :--- | :--- | :--- |
| `0x2980` | `0x3F2980` | 12 B | Song bank directory: `[0]` `(limit=24, table_off=0x0000, rom1_bank=0xC0)` -> physical `0x000000` (all 24 BGM slots); `[1]` `(limit=0xFFFF, table_off=0x0000, rom1_bank=0xC1)` -> physical `0x010000` (SFX). |
| `0x2992` | `0x3F2992` | 15 B | Ch 3 signed sweep step lookup table (`1..=15` -> `0x7F, 0x50, 0x3A, 0x25, 0x15, 0x0B, 0x05, 0x00, 0xFA, 0xF4, 0xEA, 0xDA, 0xC5, 0xAF, 0x80`). |
| `0x29A1` | `0x3F29A1` | 2560 B | 160 WonderSwan 32×4-bit waveforms (`16` bytes each; copied to wave RAM `0x00C0 + hw_ch * 16` on demand). |
| `0x33A1` | `0x3F33A1` | 162 B | Volume envelope bank pointer table (`1` entry -> `0x33A3`) + 10 volume envelopes × 16 bytes (`0x33A3..0x3443`; high nibble = level `0..15`). |
| `0x3443` | `0x3F3443` | 286 B | 143-entry `u16` WonderSwan 11-bit period table indexed by `(octave << 4) | semitone` (`semitone 0..=11`; `12..=15` are rests). |
| `0x3561` | `0x3F3561` | 256 B | `(env_high_nibble \| base_vol)` -> scaled volume high nibble lookup table. |
| `0x3661` | `0x3F3661` | 256 B | 16 vibrato tables × 16 signed `i8` period deltas, indexed by `((vib_id - 1) << 4) \| (frame_cnt & 0x0F)`. |
| `0x433C` | `0x3F433C` | 192 B | Opcode jump table for `0xA0..=0xFF`. |

---

## 3. Track Format, Timing & Bytecode

### Song Header & Track Header
Bank `0xC0` (`0x000000..0x00FFFF`) begins with a `u16` pointer table for songs `0x00..=0x17`. Each song header is a sequence of 6-byte records `(ch_struct_off: u16, hw_ch: u16, track_off: u16)` ending when the reader reaches the first record's `track_off`.

Each track begins with a 4-byte header:
- `+0`: `speed_flags` — low nibble `0..15` = Bresenham skip rate; bit 4 (`0x10`) = half-step mode.
- `+1`: initial `wave_id` (`0..159`), or `noise_tap` (`0..7`) when `(hw_ch == 1 || hw_ch == 3) && hdr[3] == 1`.
- `+2`: initial `base_vol` (`0..15`).
- `+3`: initial Ch 3 sweep (`hw_ch` even) or noise/voice mode flag (`hw_ch` odd).

### Bresenham Speed Accumulator (`0x3F3D58`)
On each VBlank tick (after updating vibrato and volume envelope), the channel adds `(speed_flags & 0x0F) * speed_scale` (default `speed_scale = 0x80`) to its 16-bit `speed_acc` (`+0x32`). If `speed_acc >= 0x0800`, it subtracts `0x0800` and **skips** stepping the sequencer on that VBlank; otherwise it decrements `duration` and fetches the next event(s) when `duration == 0`. Thus `speed = 8` steps on `8/16` VBlanks (`37.7358 Hz`), `speed = 5` steps on `11/16` VBlanks, and `speed = 11` steps on `5/16` VBlanks.

### Bytecode Opcodes (2-byte words `(op, arg)`, except `0xAC` which is 4 bytes)
- `0x00..=0x9F, dur`: Note if `(op & 0x0F) < 12` (loads `pitch_table[op]`, resets `env_pos = 0`, latches waveform if changed, enables channel in `0x0181`, resets Ch 4 LFSR via `port 0x8E = tap | 0x18` when noise is enabled); Rest if `(op & 0x0F) >= 12` (sets `base_pitch = 0`, `cur_vol = 0`).
- `0xA0, vol`: Set `base_vol` (`0..15`).
- `0xA1, sweep`: Set Ch 3 sweep (`0` clears port `0x8C`).
- `0xA2, id`: Select waveform `id` (`0..159`) or Ch 4 `noise_tap` (`0..7`) when noise mode is enabled.
- `0xA3, arg`: Vibrato (`0xFE` disables; otherwise `vib_id = (arg >> 4) + 1`, `vib_delay = (arg & 0x0F) << 1`).
- `0xA4, flag`: Enable/disable Ch 4 noise (`0` = wave, `1` = LFSR noise) or Ch 2 voice mode.
- `0xA5, clamp`: Stereo L/R max volume clamp (`high nibble = L max`, `low nibble = R max`; default `0xFF`).
- `0xA6, gain`: Hardware speaker shift (`port 0x91` bits `1..2`).
- `0xA7, dur`: Tie / sustain current note for `dur` steps.
- `0xA8, bank`: Select envelope bank (`0` in this ROM).
- `0xA9, arg`: Branch variable / jump table (`0xF0` inc, `0xF1` dec, `0xFE`/`0xFF` indirect jump).
- `0xAA, _`: No-op.
- `0xAB, scale`: Set `speed_scale` (`+0x30`).
- `0xAC, count, target_u16`: Call subroutine at byte offset `target_u16` (`pc = target_u16 >> 1`) `count` times; `0xAD` returns to `0xAC` until the counter expires.
- `0xAD, _`: Return from `0xAC` subroutine.
- `0xAE, flags`: Set bit 4 of `speed_flags`.
- `0xAF, speed`: Set low nibble of `speed_flags`.
- `0xB0, arg`: If `(arg & 0xF0) == 0xF0`, unconditional loop jump to marker slot `arg & 0x0F`; otherwise presets loop counter `slot = arg >> 4` to `arg & 0x0F`.
- `0xB1..=0xBF, arg`: Repeat block from marker slot `arg & 0x0F` (`(op & 0x0F)` extra repeats = `(op & 0x0F) + 1` total passes).
- `0xC0..=0xCF, len`: Select volume envelope `op & 0x0F` (`0` = off, `1..=10` = curves in `0x33A3`) with VBlank length `len`.
- `0xD0..=0xDF, rate` / `0xE0..=0xEF, rate`: Volume fade-in / fade-out.
- `0xFD, arg`: Record loop marker for slot `arg & 0x0F` (`0..2`).
- `0xFF, _`: End of track (sets `pc = 0xFFFF` and clears channel enable bit in `port 0x90`).

---

## 4. BGM Catalog (`0x01..=0x10`)

Slots `0x00` and `0x11..=0x17` are empty/silence placeholders. None of the 16 BGM tracks use Ch 2 PCM voice or Ch 3 hardware sweep; all 16 use standard 4-channel WonderSwan PSG wavetables + Ch 4 LFSR noise. Stage/event assignments below are verified directly from the stage script table (`0x340000`, opcode `0x06 0x00 <id>`), cutscene table (`0x344C54`, opcode `0x10 0x00 <id>`), mode event scripts (`F000:73B0`, opcode `0x20 <u16 id>`), and direct screen calls (`0x3FACFB` / `0x3FAE84`).

| Song ID | Bank `0xC0` Offset | Speed | Loops | Verified ROM Usage | Track Description |
| :--- | :--- | :---: | :---: | :--- | :--- |
| `0x01` | `0x005E` | 8 | No | Mode 2 (`F000:9688`), Cutscenes 7 & 14 | Title Screen / Opening (*Kaze wo Tsukinukete*) |
| `0x02` | `0x08EC` | 8 | Yes | Stages 2–4 entry (`stage_idx 16–17, 32–33, 48–50`) | Internet Area |
| `0x03` | `0x10D4` | 8 | Yes | Stages 2B / 3A / 4A (`stage_idx 24–26, 34–37, 51–54`) | MagicMan Stage / Cyber Area |
| `0x04` | `0x1734` | 8 | Yes | Stage 1 (`0–9`), Stage 5A (`64–71`) | FireMan Stage |
| `0x05` | `0x213C` | 11 | Yes | Stage 2A (`18–22`), Stage 5B (`72–77`) | ElecMan Stage |
| `0x06` | `0x2898` | 8 | Yes | Stage 6 (`80–95`) | WWW Area |
| `0x07` | `0x30DE` | 9 | Yes | Stage 7 (`96–100`) | Undernet |
| `0x08` | `0x369E` | 8 | Yes | Boss rooms (`10, 23, 27, 45, 55, 60, 92`) | Boss Battle |
| `0x09` | `0x4006` | 11 | Yes | Peaceful cutscene scripts (`0x344C54`) | Peaceful |
| `0x0A` | `0x476A` | 9 | Yes | Crisis cutscene scripts (`0x344C54`) | Suspense |
| `0x0B` | `0x4D34` | 7 | Yes | Modes 1, 5, 9 (`F000:8E10, 9EC8, A9B0`) | Customize Screen / Menu |
| `0x0C` | `0x543E` | 5 | Yes | Ending screen (`0x3FACFB`, `0x3FAE84`) | Staff Roll |
| `0x0D` | `0x6166` | 8 | Yes | Stage 3B (`38–44`) | PharaohMan Stage |
| `0x0E` | `0x6ACA` | 9 | Yes | Stage 4B (`56–59, 62`) | SnakeMan Stage |
| `0x0F` | `0x78D2` | 8 | Yes | Final boss rooms (`101–102`) | VS. Gospel / Final Battle |
| `0x10` | `0x84DA` | 8 | Yes | EX Mode (`112–124`) | EX Mode |
