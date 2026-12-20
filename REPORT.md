# Reverse-engineering report: EXE4.5 (BR4J) and EXEGP (A89J)

This is the short overall report. The detailed pages are the two deliverable overviews:
[docs/exe45/OVERVIEW.md](docs/exe45/OVERVIEW.md) and [docs/exegp/OVERVIEW.md](docs/exegp/OVERVIEW.md).

## Phase 1: EXE4.5 (BR4J)

| Milestone | Deliverables |
|---|---|
| M1.1 the 21 navis | [notes/controller3-navis.md](docs/exe45/notes/controller3-navis.md), [notes/controller3-battle.md](docs/exe45/notes/controller3-battle.md), [notes/controller3-queue.md](docs/exe45/notes/controller3-queue.md), [navis.md](docs/exe45/navis.md), [notes/buster-stats.md](docs/exe45/notes/buster-stats.md), [notes/souls.md](docs/exe45/notes/souls.md) |
| M1.2 the Real Operation HUD and tactics menu | [notes/real-op-hud.md](docs/exe45/notes/real-op-hud.md), [notes/tactics-menu.md](docs/exe45/notes/tactics-menu.md), [notes/real-op-chip-bar.md](docs/exe45/notes/real-op-chip-bar.md), [notes/real-op-reticle.md](docs/exe45/notes/real-op-reticle.md), [notes/opening-banners.md](docs/exe45/notes/opening-banners.md) |
| M1.3 the new chips, bonuses and stages | [notes/exe45-chips-and-bonuses.md](docs/exe45/notes/exe45-chips-and-bonuses.md), [notes/stages.md](docs/exe45/notes/stages.md), [notes/flag-1e30-battle-audit.md](docs/exe45/notes/flag-1e30-battle-audit.md) |

## Phase 2: EXEGP (A89J)

| Milestone | Deliverables |
|---|---|
| M2.0 the dynamic validation harness | [docs/exegp/notes/dynamic-validation.md](docs/exegp/notes/dynamic-validation.md), `scripts/exegp_dyn.py` |
| M2.1 the ROM and RAM map | [docs/exegp/rom-map.md](docs/exegp/rom-map.md), [docs/exegp/regions.md](docs/exegp/regions.md) |
| M2.2 the chip, navi and deck tables | [docs/exegp/chips.md](docs/exegp/chips.md), [docs/exegp/navis.md](docs/exegp/navis.md), [docs/exegp/notes/program-deck.md](docs/exegp/notes/program-deck.md) |
| M2.3 the battle loop, the formulas and the link protocol | [docs/exegp/notes/battle-loop.md](docs/exegp/notes/battle-loop.md), [docs/exegp/notes/battle-state.md](docs/exegp/notes/battle-state.md), [docs/exegp/notes/battle-stage.md](docs/exegp/notes/battle-stage.md), [docs/exegp/notes/damage-and-status.md](docs/exegp/notes/damage-and-status.md), [docs/exegp/notes/link-battle.md](docs/exegp/notes/link-battle.md) |
| M2.4 the chip effect handlers | [docs/exegp/notes/chip-effects.md](docs/exegp/notes/chip-effects.md), [docs/exegp/notes/chip-effect-table.md](docs/exegp/notes/chip-effect-table.md) |
| M2.5 the graphics, fonts, text and SFX | [docs/exegp/extract-map.md](docs/exegp/extract-map.md), [docs/exegp/notes/text-render.md](docs/exegp/notes/text-render.md), [docs/exegp/notes/sfx.md](docs/exegp/notes/sfx.md) |
| M2.6 the dynamic battle study | [docs/exegp/notes/battle-flow.md](docs/exegp/notes/battle-flow.md), [docs/exegp/notes/battle-structures.md](docs/exegp/notes/battle-structures.md), [docs/exegp/notes/turn-resolution.md](docs/exegp/notes/turn-resolution.md), [docs/exegp/notes/damage-formula.md](docs/exegp/notes/damage-formula.md), [docs/exegp/notes/battle-rng.md](docs/exegp/notes/battle-rng.md), [docs/exegp/notes/slot-in.md](docs/exegp/notes/slot-in.md), [docs/exegp/notes/chip-field-semantics.md](docs/exegp/notes/chip-field-semantics.md), [docs/exegp/notes/battle-hud.md](docs/exegp/notes/battle-hud.md) |

## The few boundary points to confirm by hand

- EXE4.5: the panel layout table that fills the grid at 0x020386F0 is not found; no random field pool; no battle settings record; the SP damage formula; the damage bonus value; the mode chips' effect; the battle start sound source.
- EXEGP: the 93 effect handler bodies are not named; the writer of the effect dispatch byte is unknown; the battle-logic random source is not found; the turn order, the slot-in rule, the damage formula, the element table, the status list and the link packet format are open; the glyph bitmaps and the battle HUD tables; no per event sound map. The dynamic study now reaches a real battle (battle-flow.md) and records the HP, turn, slot-in and random-halfword first passes.
- Both the JP `A89J` and the US `A89E` releases are at hand; docs/exegp/regions.md records the comparison (mapped anchors, US tables, the 76 KiB block at +0x250, identical tables).

## Verification

- `python3 scripts/verify_kb.py`: 9 symbol tables (3626 rows), all INDEX/README links, 320 tracked files clean.
- All 60 `scripts/exegp_*.py --check` scripts pass (349 assertions).
- Every change is committed and pushed to origin main; no ROM, save or local path is tracked.
