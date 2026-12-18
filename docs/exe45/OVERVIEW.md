# EXE4.5 (BR4J): deliverable overview

This page lists the files that the EXE4.5 battle work produced, one line per milestone, and the
points that remain open. It does not repeat the detail of the linked notes.

## 1. Top level

| Page | Contents |
|---|---|
| [INDEX.md](INDEX.md) | the map of every EXE4.5 note |
| [rom-map.md](rom-map.md) | the ROM against EXE4, the tables and the anchors |
| [chip-table.md](chip-table.md) | every chip record, named |
| [navis.md](navis.md) | the 23 navis and their commands |
| [program-advances.md](program-advances.md) | the Program Advance recipes |
| [diff-vs-exe4.md](diff-vs-exe4.md) | what EXE4.5 changed, record by record |
| [symbols.tsv](symbols.tsv) | the symbol register |

## 2. Milestone deliverables

### M1.1 The 21 playable navis and their skills

- [notes/controller3-navis.md](notes/controller3-navis.md): the Controller-3 attack tables, the
  per-navi stats, the 23 entry battle callback table `0x080033F4`, and the navi asset index.
- [notes/controller3-battle.md](notes/controller3-battle.md): the Controller-3 battle loop, inputs,
  the idle, the shuffle and the PA mode.
- [notes/controller3-queue.md](notes/controller3-queue.md): the queue writer `0x0802515C`.
- [navis.md](navis.md), [notes/buster-stats.md](notes/buster-stats.md), [notes/souls.md](notes/souls.md),
  [notes/gauge-and-kind.md](notes/gauge-and-kind.md), [notes/side-keys.md](notes/side-keys.md).

### M1.2 Real Operation HUD and the tactics menu

- [notes/real-op-hud.md](notes/real-op-hud.md): the operation gauge, the 3 slot chip bar, the cursor,
  the PA input slots and the countdown.
- [notes/tactics-menu.md](notes/tactics-menu.md): the UP/DOWN tactics menu `0x0801FC8C`.
- [notes/real-op-chip-bar.md](notes/real-op-chip-bar.md), [notes/real-op-reticle.md](notes/real-op-reticle.md),
  [notes/opening-banners.md](notes/opening-banners.md), [notes/operation-gauge.md](notes/operation-gauge.md).

### M1.3 New chips, bonuses, SP damage and the battle stage

- [notes/exe45-chips-and-bonuses.md](notes/exe45-chips-and-bonuses.md): the ten new chips, the
  chip-use categories and the damage path.
- [notes/stages.md](notes/stages.md): the background ID, the music, the panel grid, the panel word
  masks and the battle SFX ids.
- [notes/flag-1e30-battle-audit.md](notes/flag-1e30-battle-audit.md): what flag `0x1E30` changes in
  a battle.

## 3. Open points

| Point | Where recorded |
|---|---|
| The panel layout table that fills the grid at `0x020386F0` is not found | [notes/stages.md](notes/stages.md) |
| No random field pool was found | [notes/stages.md](notes/stages.md) |
| The battle settings record was not found | [notes/stages.md](notes/stages.md) |
| The SP damage formula was not traced | [notes/exe45-chips-and-bonuses.md](notes/exe45-chips-and-bonuses.md) |
| The damage bonus value is not found | [notes/exe45-chips-and-bonuses.md](notes/exe45-chips-and-bonuses.md) |
| The mode chips' effect on the player's attacks was not traced | [notes/exe45-chips-and-bonuses.md](notes/exe45-chips-and-bonuses.md) |
| The battle start sound has no named source | [notes/opening-banners.md](notes/opening-banners.md) |

## 4. How to check

`python3 scripts/verify_kb.py` checks this page and every link and symbol row.
Each note named here has a script that asserts its numbers with `--check`. On the last run
the 50 check scripts reported 322 assertions in all.

## 5. Size

| Item | Count |
|---|---|
| Top level pages | 7 |
| Notes | 33 |
| Check scripts | 6 |
| Symbol rows | 433 |