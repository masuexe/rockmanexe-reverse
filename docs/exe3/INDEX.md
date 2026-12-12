# EXE3 (Battle Network 3) Reverse-Engineering Index

Target ROMs (Legacy Collection Vol. 1 & standalone GBA):
- `A6BE` — Mega Man Battle Network 3 White (US) — **primary address baseline**
- `A3XE` — Mega Man Battle Network 3 Blue (US)
- `A6BJ` — Rockman EXE 3 White (JP)
- `A3XJ` — Rockman EXE 3 Black (JP)

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe3 <query>`)
2. **Core architecture & battle systems**: [rom-map.md](rom-map.md) (pools, chip record, IWRAM hit registration `0x03007020`, battle flow, Style Change)
3. **Master 4-ROM asset & pointer map**: [extract-map.md](extract-map.md) (all 4 ROM versions' pointers for HUD, custom screen, panels, sprites, fonts, M4A)
4. **Cross-generation lineage vs EXE4**: [../exe4/against-exe3.md](../exe4/against-exe3.md)
5. **All 344 Battle Chips ROM Reference**: [chips.md](chips.md) (verified ROM behavior, addresses, frame timings, collision rows, sprite/SFX IDs & counter-intuitive ROM truths)
6. **Deep-dive topic notes**:
   - [Virus Breeder battle selection](notes/virus-breeder.md) — saved tiers, battle copies, selection timer, tier-specific attacks
   - [Chip hit rules and timers](notes/chip-hit-and-timer-audit.md) — Needler, punch variants, ShotMetr, Zeta HUD, PA collision and attack patterns, Roll
   - [notes/bug-style-and-navicust.md](notes/bug-style-and-navicust.md) — Bug Style rolls & NaviCust HP/Custom drain masks
   - [notes/style-change-and-barriers.md](notes/style-change-and-barriers.md) — Shield/Shadow styles, `0c-04` barrier break, `0c-06` Invis FX
   - [notes/sand-panels.md](notes/sand-panels.md) — Sand panel 14t landing hold, `FlotShoe`/`ShdwShoe` immunities, `14-02` pal 4 puff, obstacle slide
   - [notes/verified-chip-mechanics.md](notes/verified-chip-mechanics.md) — Plasma, Roll/BigHeart, BeastMan, FoldrBak, GutsMan, IceWave, sprite shadows
