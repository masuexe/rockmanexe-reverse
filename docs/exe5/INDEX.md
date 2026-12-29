# EXE5 (Battle Network 5 & Double Team DS) Reverse-Engineering Index

Target ROMs:
- `BRBE` — Mega Man Battle Network 5: Team ProtoMan (US) — **primary GBA address baseline**
- `BRKE` — Mega Man Battle Network 5: Team Colonel (US)
- `BRBJ` — Rockman EXE 5: Team of Blues (JP)
- `BRKJ` — Rockman EXE 5: Team of Colonel (JP)
- EXE5DS — Mega Man Battle Network 5: Double Team DS (`NDS`)

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe5 <query>`)
2. **Routine map against EXE6**: [rom-map.md](rom-map.md) (battle routines, systems, and routine-by-routine differences vs. EXE6)
3. **US vs. JP battle code differences**: [regions.md](regions.md) (`BRBE`/`BRKE` vs. `BRBJ`/`BRKJ`)
4. **EXE5DS map & Party Battle System**: [ds-map.md](ds-map.md) (Double Team DS battle code map and DS-specific Party Battle additions)
5. **Deep-dive topic notes**:
   - [notes/auto-battle-drive-duration.md](notes/auto-battle-drive-duration.md) — Auto-Battle Drive (ABD), DarkInvs, and Last Stand durations across GBA US/JP builds
   - [notes/chip-destruction-ffff.md](notes/chip-destruction-ffff.md) — Same-frame chip destruction (`chip 0xFFFF` / DS `0x01FF`) out-of-bounds execution across GBA JP/US/EU and EXE5DS JP/US/EU
   - [notes/ds-sdat-opdemo.md](notes/ds-sdat-opdemo.md) — EXE5DS `sound_data.sdat` regional `STRM[0] OPdemo` layout (`A5TJ` *Be Somewhere* vs `A5TE`/`A5TP` opening stream)
