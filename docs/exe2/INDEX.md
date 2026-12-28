# EXE2 (Battle Network 2) Reverse-Engineering Index

Target ROMs (Legacy Collection Vol. 1 & standalone GBA):
- `AE2E` — Mega Man Battle Network 2 (US, rev 0, `MEGAMAN_EXE2`) — **primary US baseline**
- `AE2J` — Rockman EXE 2 (JP, rev 0, `ROCKMAN_EXE2`) — **primary JP baseline**

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe2 <query>`)
2. **Core architecture, battle systems, save & Link (`SIO`) formats**: [rom-map.md](rom-map.md) (IWRAM `0x03006300` overlay, `r10 = 0x0800049C` manager table, 5 object pools, single global RNG, `BattleNaviStats`, 10-turn NetBattle Judge, 64 NetBattle arena layouts, `0x3A78` SRAM save format)
3. **Master dual-ROM asset & pointer map**: [extract-map.md](extract-map.md) (`AE2E` & `AE2J` pointers for sprites, `316 × 0x20` `ChipTable`, 2-bank text archives & US/JP encodings, 10 panel types & uncompressed `FieldTiles`, 33 battle backgrounds, HUD/12 banners/fonts/chatbox, Custom Screen, M4A sound bank & verified SFX IDs)
4. **Complete verified chip & PA behavior reference**: [chips.md](chips.md) (4-column verified ROM specification for `MegaBstr`, all playable Standard/Mega/Giga/Secret chips `1..=265, 270`, internal helper slots `266..=269, 271, 304..=315`, and all 32 Program Advances `272..=303`)
5. **Deep-dive topic notes**:
   - [notes/combat-and-auras.md](notes/combat-and-auras.md) — IWRAM `0x03007478` hit registration, damage intake order, all 10 Barriers & Elemental/Life Auras (infinite duration & Wind immunity), panel modifiers, `1800`f broken regen, statuses, movement/buster/charge frame counts
   - [notes/style-change-and-custom.md](notes/style-change-and-custom.md) — Active Style byte `(level << 6) | (type << 3) | elem`, 2-Style PET inventory cap, Normal/Guts/Custom/Team/Shield/HubStyle mechanics, PowerUPs, `5×` Charge & V1–V3 Elemental Charge Shots, 5-copy folder rules, `*` 2-bit selection mask, permanent Custom `ADD`
   - [notes/program-advances.md](notes/program-advances.md) — PA scan order, asymmetric `*` wildcard normalization (`<= 1` `*` on consecutive Zeta/Omega vs any `*` on multi-chip), binary table layout, and all 32 PA recipes (`IDs 272..=303`)
   - [notes/battle-sprites-and-sfx.md](notes/battle-sprites-and-sfx.md) — Sprite category boundaries, shadow/palette/flip/depth rules, Navi companions, `gEffect00SpriteTable`, battle SFX ground truth, and hit sparks
