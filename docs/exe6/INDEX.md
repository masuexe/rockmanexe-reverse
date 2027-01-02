# EXE6 (Battle Network 6) Reverse-Engineering Index

Primary address baselines:
- `BR6E` — Mega Man Battle Network 6 Cybeast Falzar (US) — `engine/` specs
- `BR6J` — Rockman EXE 6 Dennoujuu Falzar (JP) — `../context/exe6f-*` & `../research/exe6f-*`

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Engine Specifications (`engine/`)
- [battle-flow.md](engine/battle-flow.md) — Battle state machine, turns, round end, link handshake
- [objects-and-player.md](engine/objects-and-player.md) — Object pools, `BattleObject` layout, player update
- [field-collision-damage.md](engine/field-collision-damage.md) — Panels, collision records, hit kernel, damage word
- [chips.md](engine/chips.md) — Chip data, hand block, attack framework
- [chip-table.md](engine/chip-table.md) — Full ROM chip inventory
- [standard-chips.md](engine/standard-chips.md) / [shot-chips.md](engine/shot-chips.md) / [beast-chips.md](engine/beast-chips.md)
- [dimming-chips.md](engine/dimming-chips.md) / [dimming-chip-effects.md](engine/dimming-chip-effects.md)
- [custom-screen.md](engine/custom-screen.md) — Custom screen state machine & deal
- [field-objects.md](engine/field-objects.md) / [object-kinds-pvp.md](engine/object-kinds-pvp.md) / [field-names.md](engine/field-names.md)
- [link-navis.md](engine/link-navis.md) / [patch-cards.md](engine/patch-cards.md) / [audio.md](engine/audio.md)
- [jp-differences.md](engine/jp-differences.md) — US vs JP differences
- [side-symmetry.md](engine/side-symmetry.md) / [completeness.md](engine/completeness.md) / [unverified.md](engine/unverified.md)

## JP Falzar (`BR6J`) Specific Context & Research
- [../context/exe6f-battle-ranges.tsv](../context/exe6f-battle-ranges.tsv) & [../context/exe6f-battle-functions.json](../context/exe6f-battle-functions.json)
- [../research/exe6f-battle-buster.md](../research/exe6f-battle-buster.md) & [../research/exe6f-input-update.md](../research/exe6f-input-update.md)

## Topic Notes (`notes/`)
- [notes/slashcross-acharge-sonicboom.md](notes/slashcross-acharge-sonicboom.md) — SlashCross A-charge (`action 0x41`), 19-entry SonicBoom descriptor table (`T3 #0x96`), OOB behavior & `sub 0x0B` stack quirk
- [notes/drag-oob-form-change.md](notes/drag-oob-form-change.md) — Cross-game (EXE4/5/5DS/6) forced-movement (drag) OOB via turn-transition form changes, `arrived()` asymmetry, clear masks, EXE5DS fix, MagCoil `+y` OOB & recovery
