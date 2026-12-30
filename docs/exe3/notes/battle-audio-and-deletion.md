# EXE3: Battle Audio, Navi Deletion & Weapon Bug Findings

- **Verified ROM**: `bn3.gba` (`A6BE`, White US)
- **Audit date**: 2026-12-02
- **Key addresses (`A6BE`)**:
  - `0x080B0B38` — `PlayerAction_Delete` (Navi deletion sequence)
  - `0x080EDFF4` — `BarrierVisualTable` (16B rows; row 5 `BubbleWrap` at `0x080EE044`)
  - `0x0800FB78` / `0x0800FC00` — `HudUpdate_LowHpAlarm` / `HudLowHpAlarm_Check` (`0xD7` alarm)
  - `0x080FDAF4` / `0x080EED0C` — `Dim_Balance` (`0x134`) / `Eff0E_Table`
  - `0x080B0F20` / `0x080B1040` / `0x080B10BC` — `Action_WeaponBugShot` / `WeaponBugSfxTable` (`0x164..0x166`)
  - `0x080D684C` / `0x080D678A` — `SpawnSimpleAttackObj` / `AttackObj[0x07]` (`AtkLo[0x07]`)
  - `0x08148B6C` — `gSongTable` (M4A player assignments)

---

## 1. Navi Deletion VFX & SFX (`0x080B0B38..0x080B0C18`)

- **Phase `0` (`0x080B0B5C`)**:
  1. Disables collision (`0x080AF0B6`, `0x080AF0A8`) and signals any barrier visual to vanish (`[r7+0x60]+5 = 1`).
  2. Guards on `IsTimeFreeze()` (`0x080149BE`). Once un-dimmed, runs cleanup (`0x080B572A`, `0x080B5750`), clears status/flag bits, plays **`PlaySFX(0x73)`** (`0x080B0B94`, NOT `0x70`), sets `anim = 9` (`[r5+0x10] = 9`), and spawns **`SimpleFx[0x19]` once** (`0x080EDB88 + 0x19*4 = 14 03 00 00` = `14-03` anim 0, pal 0) via `SpawnSimpleEffect` (`0x080EDD90`) with `r4 = (0x15 << 16) | 0x19` (**21 steps** at `SimpleFx+0x06`, `0x080EDD5A`).
  3. Sets `[r5+0x20] = 21` and advances to Phase `4`.
- **Phase `4` (`0x080B0BB8`)**: Counts `[r5+0x20]` down `21 -> 0`, then transitions to Phase `8` (`0x080B0BCC`).
- **Phase `8` (`0x080B0BCC..0x080B0C18`)**: Runs `t = 1..32`, updating mosaic (`t >> 1`) and alpha fade (`16 - (t >> 1)`).
- **M4A instrument profile (`0x73` vs `0x70`)**: `gSongTable[0x73]` (`0x081746B0`, `ms = me = 1`, 2 tracks, priority `0x80`, voicegroup `0x08147E50`) uses **PSG Square 1** (`type = 0x09`, sweep `0x1F`) + **PSG Square 2** (`type = 0x0A`, pitch-bent sweep), whereas `gSongTable[0x70]` (`0x08174598`, `ms = me = 5`, 1 track, priority `0x60`) is a **DirectSound PCM** explosion used for virus deletion.

---

## 2. BubbleWrap Summon & Break SFX (`0x080EE044`, `BarrierVisualTable[5]`)

- `BarrierVisualTable` (`0x080EDFF4`, 16 bytes/row; init loads `init_sfx` from `+0x07` at `0x080EE10E`):
  - Rows `1..4` (`Barrier`, `Barr100`, `Barr200`, `500Barr`) and Rows `6..8` (`Aura`, `LifeAura`, `DarkAura`): `init_sfx = 0xCE`.
  - **Row `5` (`BubbleWrap` at `0x080EE044`)**: `08 02 01 00 02 00 00 93 00 00 B0 03 AD 00 00 00` -> sprite `08-02` anim `1`, **`init_sfx = 0x93`** (`fade`), **`down_sfx = 0xAD`** (`bubble-pop`).

---

## 3. Low-HP Alarm (`0xD7`) Cadence & Gates (`0x0800FB78`, `0x0800FC00`)

- Called from fighting (`0x08006752`) and pause/result (`0x08006828`) battle loops.
- `HudUpdate_LowHpAlarm` (`0x0800FB82`) unconditionally increments `[r5+0x2C]` (`u16` at `0x0200F870 + 0x2C`) every tick regardless of HP, dimming, or battle-over state.
- `HudLowHpAlarm_Check` (`0x0800FC00..0x0800FC4C`) plays **`PlaySFX(0xD7)`** only if all of the following hold:
  - `hp != 0` and `hp <= (max_hp >> 2)` (`0x0800FC0C..0x0800FC1A`)
  - `[r5+0x2C] % 42 == 0` (`swi 6` with `r1 = 0x2A = 42` at `0x0800FC20..0x0800FC28`)
  - `!IsBattlePaused()` (`0x0801497C`), `!IsTimeFreeze()` (`0x080149BE`), and `!IsBattleOver()` (`0x0801493A`)
  - `[[r5+0x34] + 0x0] != 8` (`BattleState` `0x02006CA0` mode `8` = battle result / fade-out `0x08006808`, not `NaviAction::Flinch`)

---

## 4. Balance (`0x134`, `Dim[0x4C]` `0x080FDAF4` & `Eff[0x0E]` `0x080EED0C`)

- `Dim_Balance` (`0x080FDAF4..0x080FDBE2`) contains **zero** direct `PlaySFX(0xBB)` calls.
- All `0xBB` sound cues come from `Eff[0x0E]` (`0x080EED8E`), which reads `Eff0E_Table` (`0x080EED0C`, 2B/row `{simple_fx_row, sfx}`):
  - Row `2` (`Balance`) = `{0x2C, 0xBB}` -> spawns `SimpleFx[0x2C]` (`0c-2c` lightning) and plays `0xBB` on each bolt of the two storms spawned at `t=0` and `t=110`.
- At `t=90`, `Dim_Balance` performs palette flash + camera shake with no storm and no `0xBB` SFX.

---

## 5. Weapon Bug Lv 1–3 (`0x080B5544` -> Chips `0x164..0x166`, `0x080B1040..0x080B1124`)

- Entry `0x080B0F20` sets player animation `0x14 + style` in `00-00` (`5` frames `[1, 1, 1 (flag=0x01), 2, 1 (flag=0x80)]`, `6t` total) and transitions to `Action_WeaponBugShot` (`0x080B1040`).
- Wait for keyframe (`0x08002C3C & 0x81`), which triggers on frame `f2` (`flag=0x01`):
  - **Forgot-`lsl` quirk on `WeaponBugSfxTable` (`0x080B1050..0x080B1058`, table `0x080B10BC`)**:
    Table bytes at `0x080B10BC` are `00 00 00 00 93 00 26 01 8C 00` (intended for `u16` indices `0, 1, 2, 3, 4` = `[0, 0, 0x93, 0x126, 0x8C]`), but `0x080B1052` executes `ldrh r0, [r0, r1]` **without `lsl r0, r0, #1`**:
    - `sub=2` (`DlayCube`, `0x164`): reads `0x080B10BE` -> `0x0000` (no SFX), spawns `AttackObj[0x12]` RockCube (`0x080D7CA2`, no spawn SFX), waits `10t + 20t`.
    - `sub=3` (`DlayWatr`, `0x165`): reads unaligned odd `0x080B10BF` -> ARM7TDMI `ldrh` rotates halfword at `0x080B10BE` (`0x0000`), yielding `0x0000` (no table SFX); then `0x080B1078` plays **`0x8C` (`shield`)** and attaches `0x080B10A8[3] = 0x0C180000` (`0c-18` `bug-water`, `20t`, bit 7 = `0` -> self-despawns after 1 loop at `0x080D5C8A`). After `10t` (`0x080B10C8..0x080B10FE`), spawns **`AttackObj[0x07]`** (`SpawnSimpleAttackObj` `0x080D684C`) at `(x + facing, y)` with `r0 = [r7+0xC]` (`element = 2` Aqua -> `sparks.aqua` via `0x080ADB80`), `r3 = 0x18 << 16` (`z = 24`), `r4 = 0x01020801` (or `0x1B020801` when `BrakChrg` `NaviStats[0x0E] != 0`), `r6 = 100` dmg, `r7 = 3` (`hit_mod = 3`), **no SFX** (`0x080D678A..0x080D6846` has zero `PlaySFX` calls; note `0x7A` at `0x080D697A` is `AttackObj[0x08]`), then waits `20t`.
    - `sub=4` (`DlayFlwr`, `0x166`): reads `0x080B10C0` -> **`0x0093` (`fade`)**, falls through to `0x080B1078` playing **`0x8C` (`shield`)** and attaching `0x080B10A8[4] = 0x0C170080` (`0c-17` `spice`, `7t`, bit 7 = `0x80` -> `0x080D5C84` skips auto-despawn so it loops across `10t + 20t` until action exit).

---

## 6. Custom Screen SFX Player IDs (`gSongTable` `0x08148B6C`)

- Custom screen SFX (`0x66..0x6D`, `0xBE`, `0xC0`, `0xC3`, `0xE3`) all have `ms = me = 8` in `gSongTable` (`0x08148B6C`).
- `bn3.gba` has no Dark Chips and its custom-screen close routines (`0x08096F0A..0x080970A0`) issue no `m4aMPlayVolumeControl` restore calls.

## Escape sample retained at SFX 0x7C

Verified 2026-12-30. Follow the header pointer at `gSongTable + 8 * 0x7C`, then the voice group at header + 4 and the sample pointer at voice 0 + 4. All four EXE3 versions use the same non-looping 7,379-byte PCM payload as EXE1 (AREE, AREJ) and EXE2 (AE2E, AE2J) Escape. The sample rate field is 10,512 Hz × 1024. Compare bytes starting 16 bytes after the sample header.

| ROM | Song table | Sample header |
| --- | --- | --- |
| A6BE | 0x08148B6C | 0x0818C6E4 |
| A3XE | 0x08148C6C | 0x0818C7E4 |
| A6BJ | 0x08149408 | 0x0818CF80 |
| A3XJ | 0x08149518 | 0x0818D090 |

The EXE3 track uses a shorter note and waits than EXE1/2. The shared sample alone does not establish an in-game trigger or identical playback duration.

A whole-ROM search for the complete PCM payload found no exact match in B4WE/B4BE/B4WJ/B4BJ, BR4J, BRBE/BRKE/BRBJ/BRKJ/BRBP/BRKP or BR5E/BR6E/BR5J/BR6J. This test cannot exclude modified or re-encoded sounds.
