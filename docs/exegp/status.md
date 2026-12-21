# EXEGP (A89J): milestone status

This page records what each milestone has, and what it still lacks. It is a map, not a
claim of completeness.

Round 3 has its own pages: [ROUND3-ACCEPTANCE.md](ROUND3-ACCEPTANCE.md) (the eight
deliverables) and [ROUND3-PROGRESS.md](ROUND3-PROGRESS.md) (mechanisms and evidence).

## M2.0 Dynamic validation

Done: [notes/battle-flow.md](notes/battle-flow.md) records the screens on the save ->
battle intro route, the state 17 sub-sub index, and the forced step that reaches the
battle start screen (HP 500, TURN 1).

Done: [notes/dynamic-validation.md](notes/dynamic-validation.md) records the libmgba
ctypes harness (`scripts/exegp_dyn.py`): one frame per call, a per frame button
mask, a 397312 byte state save and restore, RAM reads and a screen capture. It
records the route from the save to the battle intro screen and corrects the
state 12 claim.

Done: [notes/battle-structures.md](notes/battle-structures.md) records a live battle: the
HP halfwords 0x0200B832 / 0x0200B8C2 (500 at the start) and the stage state word.

Done: the battle start is reached (battle-flow.md section 4). Open: the natural
trigger for the 469C = 5 to 4 step (0x0803FDF0) is not read, and the turn loop is not
read.

## M2.1 Tooling and the ROM map

Done:

- `scripts/rom_re.py` resolves the `exegp` ROM and disassembles Thumb.
- [rom-map.md](rom-map.md) records the boot, the IWRAM and EWRAM anchors, the frame state
  and the random mixer.

Done: [regions.md](regions.md) records the JP/US comparison: the mapped anchors, the US chip and text tables, the 76 KiB block that moved by 0x250, and the tables that are identical.

Open: the US text ids and the card field meanings are not decoded; see regions.md.

## M2.2 Chip tables, navi tables and the program deck

Done:

| Item | Note |
|---|---|
| Chip and navi names | [notes/names.md](notes/names.md) |
| Per chip description | [notes/chip-descriptions.md](notes/chip-descriptions.md) |
| 16-byte chip data record | [notes/chip-data.md](notes/chip-data.md) |
| Chip field names HP/AP/MB | [notes/chip-field-semantics.md](notes/chip-field-semantics.md) |
| Program deck | [notes/program-deck.md](notes/program-deck.md) |
| Chip table overview | [chips.md](chips.md) |
| Navi id range | [navis.md](navis.md) |
| 20-byte chip record table | [notes/chip-records.md](notes/chip-records.md) |
| 174 record chip effect table | [notes/chip-effect-table.md](notes/chip-effect-table.md) |

The typed accessor at `0x0802400C` is also recorded: its key top nibble selects one of
four kinds, and kind 3 indexes the 20-byte chip record table at `0x082A3FC4` directly.
Three more accessors read the same table.

Open: the chip data fields +0x00/+0x04/+0x06 are HP/AP/MB (notes/chip-field-semantics.md);
the other fields have no name, and no separate navi table was found.

## M2.3 The battle loop, the formulas and the link protocol

Done:

- [notes/battle-loop.md](notes/battle-loop.md): scene state 12 reaches the object at
  0x02003670 (a menu state, not the battle state; see dynamic-validation.md), its
  nested table of nine routines, the settings array and its handler selector, and the
  object spawner.
- [notes/battle-state.md](notes/battle-state.md): how the code reaches the battle object,
  and the field offsets named beside the reference.
- [notes/battle-stage.md](notes/battle-stage.md): the battle stage record at `0x0200B810`,
  its 5 entry state table at `0x082A8394`, and the five state handlers.
- [notes/damage-and-status.md](notes/damage-and-status.md): the core battle record fields
  that carry a value, and a search that did not find a health pool.
- [notes/link-battle.md](notes/link-battle.md): the serial port setup and its busy poll.

Done: [notes/turn-resolution.md](notes/turn-resolution.md) records the turn counter
(0x0200B82C) and the observed turn boundaries (03000201).

Done: [notes/damage-formula.md](notes/damage-formula.md) compares the damage numbers
with the chip AP field (8 of 10 match); the formula is still open.

Done: [notes/battle-rng.md](notes/battle-rng.md) records the battle random halfword
0x02004828 (49 changes in the 283-press run; a write of it does not change the HP trace).

Done: [notes/slot-in.md](notes/slot-in.md) records a first pass at the Slot-In entry:
an L press sets the スロットインエントリー text and changes the HP trace in short,
non-continuous windows.

Done: [notes/battle-hud.md](notes/battle-hud.md) records the battle HUD elements and the
bottom gauge.

Done: [notes/battle-animation.md](notes/battle-animation.md) records the input-gated
pause and the typed message text.

Open: the turn order, the three path choices, the slot-in rule, the damage formula,
the element table, the status list and the link packet format. (The turn counter,
the slot-in entry window and the damage/AP comparison have notes.)

## M2.4 The chip effect handlers

Done: [notes/chip-effects.md](notes/chip-effects.md) records the dispatcher at
`0x080309B0`, the 255-entry jump table at `0x080309C4`, the byte the dispatcher reads
(from a record field at +0x1B2), and the chip data field +14, a complete 0 to 173
range.

Also done: of the 255 table entries, 162 point at the fallback `0x080335CC` and 93 are
distinct handlers. The field +14 getter `0x080243D4` indexes a 174-record 20-byte
field table at `0x08334380` (see [notes/chip-effect-table.md](notes/chip-effect-table.md)).

Open: the 93 handler bodies are not named. The link from the chip data field +14 to the
dispatcher byte is not shown: no writer of the dispatch byte reads the field.

## M2.5 Graphics, fonts, text and sound

Done:

| Item | Note |
|---|---|
| Text archive | [notes/text-archive.md](notes/text-archive.md) |
| How a text id selects a string | [notes/text-render.md](notes/text-render.md) |
| The 51 records at `0x08708280` | [notes/font-atlas.md](notes/font-atlas.md) |
| What follows the encoding lists | [notes/text-tail.md](notes/text-tail.md) |
| The `0x0805` asset records | [notes/asset-records.md](notes/asset-records.md) |
| Battle backgrounds | [notes/battle-backgrounds.md](notes/battle-backgrounds.md) |
| M4A players and songs | [notes/sfx.md](notes/sfx.md) |
| Asset tables for an extractor | [extract-map.md](extract-map.md) |

Open: the glyph bitmaps themselves, the Japanese font, the battle HUD tables, and which
sound each battle event plays.

## How to check this page

`python3 scripts/verify_kb.py` checks every link and every symbol row. Each note named
above has a script that asserts its numbers with `--check`.