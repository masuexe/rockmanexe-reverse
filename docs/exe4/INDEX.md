# EXE4 (Battle Network 4) Reverse-Engineering Index

Target ROMs:
- `B4WE` — Mega Man Battle Network 4: Red Sun (US) — **primary address baseline**
- `B4BE` — Mega Man Battle Network 4: Blue Moon (US)
- `B4WJ` — Rockman EXE 4: Tournament Red Sun (JP)
- `B4BJ` — Rockman EXE 4: Tournament Blue Moon (JP)

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe4 <query>`)
2. **Routine map against EXE5 & EXE6**: [rom-map.md](rom-map.md) (IWRAM `0x03005800` overlay, battle routines, and differences vs. EXE5/EXE6)
3. **Lineage against EXE3**: [against-exe3.md](against-exe3.md) (system-by-system ancestry of EXE4's battle engine from EXE3)
4. **US vs. JP battle code differences**: [regions.md](regions.md) (`B4WE`/`B4BE` vs. `B4WJ`/`B4BJ`)
5. **Other Navis under direct control**: [navis.md](navis.md) (ROM Navi data, attacks, and direct-control findings)
6. **Deep-dive topic notes**:
   - [B+Left cards 039 and 068](notes/reader-039-068.md) — Chinese reader text and attack selection in all four EXE4 builds
   - [notes/boybomb.md](notes/boybomb.md) — BoyBomb1–3 placement and push requirements (`B4WE`)
   - [notes/tournament-intro.md](notes/tournament-intro.md) — Tournament battle intro choreography (Effect `#2` Variant 4, `B4WE`)
