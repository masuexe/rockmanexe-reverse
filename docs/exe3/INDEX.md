# EXE3 (Battle Network 3) Reverse-Engineering Index

Target ROMs (Legacy Collection Vol. 1 & standalone GBA):
- `A6BE` — Mega Man Battle Network 3 White (US) — **primary address baseline**
- `A3XE` — Mega Man Battle Network 3 Blue (US)
- `A6BJ` — Rockman EXE 3 White (JP)
- `A3XJ` — Rockman EXE 3 Black (JP)

[Cannon hit reactions by target](notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe3 <query>`)
2. **Core architecture & battle systems**: [rom-map.md](rom-map.md) (pools, chip record, IWRAM hit registration `0x03007020`, battle flow, Style Change)
3. **Master 4-ROM asset & pointer map**: [extract-map.md](extract-map.md) (all 4 ROM versions' pointers for HUD, custom screen, panels, sprites, fonts, M4A)
4. **Cross-generation lineage vs EXE4**: [../exe4/against-exe3.md](../exe4/against-exe3.md)
5. **All 344 Battle Chips ROM Reference**: [chips.md](chips.md) (verified ROM behavior, addresses, frame timings, collision rows, sprite/SFX IDs & counter-intuitive ROM truths)
6. **Deep-dive topic notes**:
   - [notes/battle-audio-and-deletion.md](notes/battle-audio-and-deletion.md) — Navi deletion sequence, `BarrierVisualTable`, low-HP alarm (`0xD7`), and weapon bug findings
   - [notes/battle-input-and-wind-push.md](notes/battle-input-and-wind-push.md) — Turn-start banner input polling (cross-turn B-charge release) and wind vs. physical obstacle push
   - [notes/bug-style-and-navicust.md](notes/bug-style-and-navicust.md) — Bug Style rolls & NaviCust HP/Custom drain masks
   - [notes/buster-and-poison-trail.md](notes/buster-and-poison-trail.md) — MegaBuster animation/recovery phases and `NaviStats[0x1F]` poison panel trail
   - [notes/chip-hit-and-timer-audit.md](notes/chip-hit-and-timer-audit.md) — Needler, punch variants, ShotMetr, Zeta HUD, PA collision and attack patterns, Roll
   - [notes/giga-mega-audit-findings.md](notes/giga-mega-audit-findings.md) — Giga & Mega chip ROM audit findings, `CollisionMaskTable`, and `Mole1–3` rules
   - [notes/modtools-ex-codes.md](notes/modtools-ex-codes.md) — ModTools EX codes (`0x1E..=0x41`), save byte `0x02001270`, and cross-ROM handler tables
   - [notes/netbattle-stages.md](notes/netbattle-stages.md) — NetBattle weight-class stage pools and stage gimmicks across all 4 ROMs
   - [notes/sand-panels.md](notes/sand-panels.md) — Sand panel 14t landing hold, `FlotShoe`/`ShdwShoe` immunities, `14-02` pal 4 puff, obstacle slide
   - [notes/standard-chips-audit-findings.md](notes/standard-chips-audit-findings.md) — Standard library chips verified ROM mechanics, battle kernel, collision, push, and status rules
   - [notes/style-change-and-barriers.md](notes/style-change-and-barriers.md) — Shield/Shadow styles, `0c-04` barrier break, `0c-06` Invis FX
   - [notes/supports.md](notes/supports.md) — NaviCust Support programs (Rush, Beat, Tango) triggers, interception flags, and conflict bug
   - [notes/timing-guard.md](notes/timing-guard.md) — Timing Guard (`タイミングガード`) 3-tick active window, damage halving, and 30-tick cooldown
   - [notes/verified-chip-mechanics.md](notes/verified-chip-mechanics.md) — Plasma, Roll/BigHeart, BeastMan, FoldrBak, GutsMan, IceWave, sprite shadows
   - [notes/virus-breeder.md](notes/virus-breeder.md) — Virus Breeder saved tiers, battle copies, selection timer, and tier-specific attacks
