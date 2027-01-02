# Rockman EXE Mobile (PoN & LoN) Reverse-Engineering Index

Target titles (NTT DoCoMo DoJa / i-mode Java ME):
- **PoN** — *Rockman EXE: Phantom of Network* (`JP` `1.00.00`, `EN` fan translation)
- **LoN** — *Rockman EXE: Legend of Network* (`JP` `1.00.01`, `EN` fan translation)

> **Public Repo Safety**: Never commit `.jar`, `.sp`, `.jam`, `.mld`, `.sav`, or translation text dumps.

## Contents

1. **Formats, ScratchPad TOC, Audio & Capcom i-mode Protocol**:
   - [formats-and-protocol.md](formats-and-protocol.md) — `.sp` binary TOC, `sdat` PK chunks, CP932 text tables, MFi2/MFi3/MFi5 (Yamaha MA-3/MA-5), Capcom HTTP endpoints (`dataget.php`, `isr.php`, `iexe_score.php`)
   - [Sprite tables and panel coordinates](notes/sprite-tables.md) covers entry 0, motion layers, mirrored placement and the static panel pass.
   - [Program slots and modifiers](notes/navicust.md) covers program data, equipment capacity, element selection, battle effects and stat recalculation.
   - [PoN player updates](notes/pon-player-updates.md) covers movement checks, buster release, queued fire and recovery after a normal hit.
   - [PoN straight shots and damage](notes/pon-shot-contacts.md) covers projectile timing, level scaling, flinch and deletion.
   - [PoN folders and selection](notes/pon-folders.md) records folder limits, draw order, advances and sword reach.
2. **PoN vs LoN Bytecode, Combat Engine & Trance Mechanics**:
   - [pon-vs-lon-bytecode.md](pon-vs-lon-bytecode.md) — Class/method differences, `Attack`/`Ene`/`Tip`/`Folder` field layout shifts, chip/skill counts, LoN `Trance` (`Arm`) exact frame timeline (`arm_cnt = 1..55` & `100..120`), JP vs EN differences
3. **DoJa Bytecode Survey Reports** (`surveys/`):
   - [pon_jp_survey.md](surveys/pon_jp_survey.md) / [pon_survey.md](surveys/pon_survey.md)
   - [lon_jp_survey.md](surveys/lon_jp_survey.md) / [lon_survey.md](surveys/lon_survey.md)
4. **Class Symbol Maps** (`symbols/`):
   - [pon_jp_symbols.toml](symbols/pon_jp_symbols.toml) / [pon_symbols.toml](symbols/pon_symbols.toml)
   - [lon_jp_symbols.toml](symbols/lon_jp_symbols.toml) / [lon_symbols.toml](symbols/lon_symbols.toml)
5. **Analysis Tooling**:
   - `scripts/mobile/survey_doja.py` — Zero-dependency Python 3 DoJa `.jar` / `.sp` / `.jam` bytecode & resource survey generator

## BattleChip data

- [LoN JP battle tables](notes/lon-battle-tables.md) covers folder codes, advance recipes, packed stats, attacks, patterns and trajectories (entries 20–25 and 39).
- [LoN JP player and Custom Screen](notes/lon-player-updates.md) covers movement, charge and flinch timing, folder words, Trance, palettes and StoneCube.
- [Cannon and GigaCannon](notes/cannon-chip-data.md) covers power, regular memory, codes, PA recipes and standard shot timing in the Japanese builds (entries 20–24).
- [Shot chip action timings](notes/shot-chip-timings.md) covers `rock_mo` / `wait_data` / `g_data` / `waza_kouka` decoding and verified spawn/idle tick timings for Spreader, Vulcan1–3 / SuperVulcan, and LoN TankCannon1–3 (entries 0, 24–26, 36, 41).
