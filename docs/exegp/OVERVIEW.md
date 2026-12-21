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
| [ROUND2-ACCEPTANCE.md](ROUND2-ACCEPTANCE.md) | the round-2 acceptance summary |
| [ROUND3-PROGRESS.md](ROUND3-PROGRESS.md) | the round-3 progress summary |
| [ROUND3-ACCEPTANCE.md](ROUND3-ACCEPTANCE.md) | the round-3 acceptance summary (the eight deliverables) |
| [ROUND3-FINAL-REPORT.md](ROUND3-FINAL-REPORT.md) | the round-3 final report |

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

- [notes/battle-flow.md](notes/battle-flow.md), [notes/battle-structures.md](notes/battle-structures.md), [notes/turn-resolution.md](notes/turn-resolution.md), [notes/damage-formula.md](notes/damage-formula.md), [notes/battle-rng.md](notes/battle-rng.md), [notes/slot-in.md](notes/slot-in.md), [notes/battle-hud.md](notes/battle-hud.md), [notes/battle-animation.md](notes/battle-animation.md), [notes/effect-dispatch.md](notes/effect-dispatch.md), [notes/effect-handler-catalog.md](notes/effect-handler-catalog.md), [notes/accuracy-evasion.md](notes/accuracy-evasion.md), [notes/deck-legality.md](notes/deck-legality.md), [notes/element-rules.md](notes/element-rules.md), [notes/status-effects.md](notes/status-effects.md), [notes/chip-durability.md](notes/chip-durability.md), [notes/navi-abilities.md](notes/navi-abilities.md), [notes/route-selection.md](notes/route-selection.md), [notes/battle-end.md](notes/battle-end.md), [notes/battle-core-record.md](notes/battle-core-record.md), [notes/field-crosscheck.md](notes/field-crosscheck.md), [notes/ap-causal.md](notes/ap-causal.md), [notes/sp-order.md](notes/sp-order.md), [notes/ap-linear.md](notes/ap-linear.md), [notes/hit-multiplier.md](notes/hit-multiplier.md), [notes/event-messages.md](notes/event-messages.md), [notes/hitrate-field.md](notes/hitrate-field.md), [notes/hitrate-table20.md](notes/hitrate-table20.md), [notes/hitrate-text.md](notes/hitrate-text.md), [notes/battle-determinism.md](notes/battle-determinism.md), [notes/chip-usage.md](notes/chip-usage.md), [notes/sp-tie-slotin.md](notes/sp-tie-slotin.md), [notes/effect-classes.md](notes/effect-classes.md), [notes/chip4-linear.md](notes/chip4-linear.md), [notes/opponent-swap.md](notes/opponent-swap.md), [notes/chip68-linear.md](notes/chip68-linear.md), [notes/heal-fixed.md](notes/heal-fixed.md), [notes/rom-probe.md](notes/rom-probe.md), [notes/usage-repeat.md](notes/usage-repeat.md), [notes/experiment-rebuild.md](notes/experiment-rebuild.md), [notes/navi-sp.md](notes/navi-sp.md), [notes/chip-hp.md](notes/chip-hp.md), [notes/damage-cap.md](notes/damage-cap.md), [notes/cap-edge.md](notes/cap-edge.md), [notes/step300.md](notes/step300.md), [notes/cap-vs-navi-hp.md](notes/cap-vs-navi-hp.md), [notes/cap-per-chip.md](notes/cap-per-chip.md), [notes/cap-source.md](notes/cap-source.md), [notes/cap-table20.md](notes/cap-table20.md), [notes/effect-record-index.md](notes/effect-record-index.md), [notes/effect-record-unused.md](notes/effect-record-unused.md), [notes/cap-computed.md](notes/cap-computed.md), [notes/no-miss.md](notes/no-miss.md), [notes/dead-chip.md](notes/dead-chip.md), [notes/blank-slot.md](notes/blank-slot.md), [notes/ap-quantize.md](notes/ap-quantize.md), [notes/hp-bound.md](notes/hp-bound.md), [notes/hp-bound-lowered.md](notes/hp-bound-lowered.md), [notes/multihit.md](notes/multihit.md), [notes/followup-damage.md](notes/followup-damage.md), [notes/ap-quantize-predict.md](notes/ap-quantize-predict.md), [notes/route-map.md](notes/route-map.md), [notes/deck-not-read.md](notes/deck-not-read.md), [notes/live-words.md](notes/live-words.md), [notes/ram-chip-table.md](notes/ram-chip-table.md), [notes/ram-live-chip.md](notes/ram-live-chip.md), [notes/ram-restore.md](notes/ram-restore.md), [notes/ram-live-map.md](notes/ram-live-map.md), [notes/row-marker.md](notes/row-marker.md), [notes/probe-fields.md](notes/probe-fields.md), [notes/sp-tie-second.md](notes/sp-tie-second.md), [notes/sp-threshold.md](notes/sp-threshold.md), [notes/threshold-scope.md](notes/threshold-scope.md), [notes/timeline-shift.md](notes/timeline-shift.md), [notes/kind-ignored.md](notes/kind-ignored.md), [notes/threshold-fixed.md](notes/threshold-fixed.md), [notes/sp-bands.md](notes/sp-bands.md), [notes/bands-per-chip.md](notes/bands-per-chip.md), [notes/edge-vs-navi.md](notes/edge-vs-navi.md), [notes/band-vs-ap.md](notes/band-vs-ap.md), [notes/band-turn.md](notes/band-turn.md), [notes/sp-latch.md](notes/sp-latch.md), [notes/slot-in-order.md](notes/slot-in-order.md), [notes/attribute-absent.md](notes/attribute-absent.md), [notes/defender-element.md](notes/defender-element.md), [notes/pred-chip68.md](notes/pred-chip68.md), [notes/heal-ap.md](notes/heal-ap.md), [notes/heal-raw.md](notes/heal-raw.md), [notes/row14-state.md](notes/row14-state.md), [notes/heal-names.md](notes/heal-names.md), [notes/heal-band.md](notes/heal-band.md), [notes/max-hp-search.md](notes/max-hp-search.md), [notes/max-hp-search2.md](notes/max-hp-search2.md), [notes/left-hp-bound.md](notes/left-hp-bound.md), [notes/turn3-rows.md](notes/turn3-rows.md), [notes/attribution-status.md](notes/attribution-status.md), [notes/task-chips-text.md](notes/task-chips-text.md), [notes/hitrate-dist.md](notes/hitrate-dist.md), [notes/rom-vs-ram-path.md](notes/rom-vs-ram-path.md), [notes/row1-press48.md](notes/row1-press48.md), [notes/mult-per-row.md](notes/mult-per-row.md), [notes/two-records.md](notes/two-records.md), [notes/dual-record-scope.md](notes/dual-record-scope.md), [notes/row-classes.md](notes/row-classes.md), [notes/state-sequence.md](notes/state-sequence.md), [notes/chip4-press151.md](notes/chip4-press151.md), [notes/row4-press70.md](notes/row4-press70.md), [notes/state-rows-check.md](notes/state-rows-check.md), [notes/state-rows-speed.md](notes/state-rows-speed.md), [notes/damage-row-sp.md](notes/damage-row-sp.md), [notes/row2-sp.md](notes/row2-sp.md), [notes/band-edge-recheck.md](notes/band-edge-recheck.md), [notes/sp-edges-more.md](notes/sp-edges-more.md), [notes/edge-vs-hp.md](notes/edge-vs-hp.md), [notes/ram-reload.md](notes/ram-reload.md), [notes/rewrite-per-turn.md](notes/rewrite-per-turn.md), [notes/turn3-write.md](notes/turn3-write.md), [notes/row4-13-reload.md](notes/row4-13-reload.md), [notes/method.md](notes/method.md), [notes/heal-recheck.md](notes/heal-recheck.md), [notes/ap-vs-sp-edge.md](notes/ap-vs-sp-edge.md), [notes/heal-once.md](notes/heal-once.md), [notes/sp-edge-map.md](notes/sp-edge-map.md), [notes/multihit-partial.md](notes/multihit-partial.md), [notes/multihit-hp-bound.md](notes/multihit-hp-bound.md), [notes/heal-ceiling.md](notes/heal-ceiling.md), [notes/ceiling-probe.md](notes/ceiling-probe.md), [notes/no-miss-repeat.md](notes/no-miss-repeat.md), [notes/table-extra.md](notes/table-extra.md), [notes/table-end.md](notes/table-end.md), [notes/row20-match.md](notes/row20-match.md), [notes/row-hp-field.md](notes/row-hp-field.md), [notes/hp-edge-rows.md](notes/hp-edge-rows.md), [notes/hp-ignored.md](notes/hp-ignored.md), [notes/w6-word.md](notes/w6-word.md), [notes/regression.md](notes/regression.md), [notes/dead-row.md](notes/dead-row.md), [notes/blank-row.md](notes/blank-row.md), [notes/w10-word.md](notes/w10-word.md), [notes/w10-rows.md](notes/w10-rows.md), [notes/navi-hp-ceiling.md](notes/navi-hp-ceiling.md), [notes/row-independence.md](notes/row-independence.md), [notes/effect-offsets.md](notes/effect-offsets.md), [notes/extra-attack.md](notes/extra-attack.md), [notes/inert-high-ap.md](notes/inert-high-ap.md), [notes/navi-ap.md](notes/navi-ap.md), [notes/navi-sp-band.md](notes/navi-sp-band.md), [notes/navi-hp-band.md](notes/navi-hp-band.md), [notes/w6-rows.md](notes/w6-rows.md), [notes/w10-all-rows.md](notes/w10-all-rows.md), [notes/w6-all-rows.md](notes/w6-all-rows.md), [notes/hp-all-rows.md](notes/hp-all-rows.md), [notes/sp-all-rows.md](notes/sp-all-rows.md), [notes/ap-all-rows.md](notes/ap-all-rows.md), [notes/field-response-map.md](notes/field-response-map.md), [notes/state-row-sp-band.md](notes/state-row-sp-band.md), [notes/state-row-sp-band-2.md](notes/state-row-sp-band-2.md), [notes/state-row-11-hp-band.md](notes/state-row-11-hp-band.md), [notes/state-row-hp-bands-2.md](notes/state-row-hp-bands-2.md), [notes/battle-sfx.md](notes/battle-sfx.md), [notes/battle-loop.md](notes/battle-loop.md), [notes/battle-state.md](notes/battle-state.md),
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
| The chip data fields +0x00/+0x04/+0x06 are HP/AP/MB; the rest have no name | [notes/chip-field-semantics.md](notes/chip-field-semantics.md) |
| No separate navi data table was found | [status.md](status.md) |
| The turn counter and boundary are read; the turn order and the three path choices are not | [notes/turn-resolution.md](notes/turn-resolution.md) |
| The slot-in entry window is measured; its rule is not read | [notes/slot-in.md](notes/slot-in.md) |
| The damage numbers match the chip AP; no code formula is traced | [notes/damage-formula.md](notes/damage-formula.md) |
| No element multiplier table was found | [notes/damage-and-status.md](notes/damage-and-status.md) |
| No status table was found | [notes/damage-and-status.md](notes/damage-and-status.md) |
| No link packet format was found | [notes/link-battle.md](notes/link-battle.md) |
| The 93 effect handlers are not named | [notes/chip-effects.md](notes/chip-effects.md) |
| The writer of the effect dispatch byte is not known | [notes/chip-effects.md](notes/chip-effects.md) |
| The battle random halfword 0x02004828 changes in battle; the logic random source is not found | [notes/battle-rng.md](notes/battle-rng.md) |
| The battle stage record field meanings are partly read (HP, turn) | [notes/battle-structures.md](notes/battle-structures.md) |
| The object vtable method bodies are only skimmed | [notes/objects.md](notes/objects.md) |
| The record that carries the object dispatch table is not located | [notes/dispatch.md](notes/dispatch.md) |
| The glyph bitmaps and the battle HUD tables were not found | [status.md](status.md) |
| No per event sound map was found | [status.md](status.md) |

## 4. How to check

`python3 scripts/verify_kb.py` checks this page and every link and symbol row.
Each note named here has a script that asserts its numbers with `--check`. On the last run
the check scripts reported 992 assertions in all.
## 5. Size

| Item | Count |
|---|---|
| Top level pages | 10 |
| Notes | 209 |
| Check scripts | 216 |
| Symbol rows | 322 |