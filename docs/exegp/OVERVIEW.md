# EXEGP (A89J): deliverable overview

This page lists the files that the EXEGP work produced, one line per milestone, and the
points that remain open. It does not repeat the detail of the linked notes.

## 1. Top level

| Page | Contents |
|---|---|
| [INDEX.md](INDEX.md) | the map of every EXEGP note |
| [status.md](status.md) | what each milestone has, and what it lacks |
| [rom-map.md](rom-map.md) | the boot, the memory layout and the anchors |
| [chips.md](chips.md) | the chip table overview |
| [navis.md](navis.md) | the navi id range |
| [extract-map.md](extract-map.md) | the asset tables for an extractor |
| [symbols.tsv](symbols.tsv) | the symbol register |

## 2. Milestone deliverables

### M2.0 dynamic validation

- [notes/dynamic-validation.md](notes/dynamic-validation.md) and `scripts/exegp_dyn.py`.

### M2.1 tooling and the ROM map

- `scripts/rom_re.py` resolves the `exegp` ROM and disassembles Thumb.
- [rom-map.md](rom-map.md).

### M2.2 chip tables, navi tables and the program deck

- [notes/names.md](notes/names.md), [notes/chip-descriptions.md](notes/chip-descriptions.md),
  [notes/chip-data.md](notes/chip-data.md), [notes/chip-field-semantics.md](notes/chip-field-semantics.md), [notes/chip-records.md](notes/chip-records.md),
  [notes/chip-effect-table.md](notes/chip-effect-table.md), [notes/program-deck.md](notes/program-deck.md),
  [chips.md](chips.md), [navis.md](navis.md).

### M2.3 the battle loop, the formulas and the link protocol

- [notes/battle-flow.md](notes/battle-flow.md), [notes/battle-structures.md](notes/battle-structures.md), [notes/turn-resolution.md](notes/turn-resolution.md), [notes/damage-formula.md](notes/damage-formula.md), [notes/battle-rng.md](notes/battle-rng.md), [notes/slot-in.md](notes/slot-in.md), [notes/battle-loop.md](notes/battle-loop.md), [notes/battle-state.md](notes/battle-state.md),
  [notes/battle-stage.md](notes/battle-stage.md), [notes/damage-and-status.md](notes/damage-and-status.md),
  [notes/link-battle.md](notes/link-battle.md).

### M2.4 the chip effect handlers

- [notes/chip-effects.md](notes/chip-effects.md) and `scripts/exegp_chipfx.py`.

### M2.5 graphics, fonts, text and sound

- [notes/text-archive.md](notes/text-archive.md), [notes/text-render.md](notes/text-render.md),
  [notes/font-atlas.md](notes/font-atlas.md), [notes/text-tail.md](notes/text-tail.md),
  [notes/asset-records.md](notes/asset-records.md), [notes/battle-backgrounds.md](notes/battle-backgrounds.md),
  [notes/sfx.md](notes/sfx.md), [extract-map.md](extract-map.md).

## 3. Open points

These are the boundary points a later pass must close. Each one is a record of a search
that did not succeed, so the same search is not repeated.

| Point | Where recorded |
|---|---|
| The US text id column and the card field meanings are not decoded | [regions.md](regions.md) |
| The chip data fields other than +4 have no name | [notes/chip-data.md](notes/chip-data.md) |
| No separate navi data table was found | [status.md](status.md) |
| The turn structure and the three path choices were not read | [status.md](status.md) |
| The slot-in window was not read | [status.md](status.md) |
| No damage formula was traced | [notes/damage-and-status.md](notes/damage-and-status.md) |
| No element multiplier table was found | [notes/damage-and-status.md](notes/damage-and-status.md) |
| No status table was found | [notes/damage-and-status.md](notes/damage-and-status.md) |
| No link packet format was found | [notes/link-battle.md](notes/link-battle.md) |
| The 93 effect handlers are not named | [notes/chip-effects.md](notes/chip-effects.md) |
| The writer of the effect dispatch byte is not known | [notes/chip-effects.md](notes/chip-effects.md) |
| No battle random source was found (no RNG call in the battle code) | [rom-map.md](rom-map.md) |
| The battle stage record field meanings are not read | [notes/battle-stage.md](notes/battle-stage.md) |
| The object vtable method bodies are only skimmed | [notes/objects.md](notes/objects.md) |
| The record that carries the object dispatch table is not located | [notes/dispatch.md](notes/dispatch.md) |
| The glyph bitmaps and the battle HUD tables were not found | [status.md](status.md) |
| No per event sound map was found | [status.md](status.md) |

## 4. How to check

`python3 scripts/verify_kb.py` checks this page and every link and symbol row.
Each note named here has a script that asserts its numbers with `--check`. On the last run
the check scripts reported 347 assertions in all.
## 5. Size

| Item | Count |
|---|---|
| Top level pages | 8 |
| Notes | 56 |
| Check scripts | 59 |
| Symbol rows | 320 |