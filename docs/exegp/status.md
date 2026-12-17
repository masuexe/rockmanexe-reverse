# EXEGP (A89J): milestone status

This page records what each milestone has, and what it still lacks. It is a map, not a
claim of completeness.

## M2.1 Tooling and the ROM map

Done:

- `scripts/rom_re.py` resolves the `exegp` ROM and disassembles Thumb.
- [rom-map.md](rom-map.md) records the boot, the IWRAM and EWRAM anchors, the frame state
  and the random mixer.

Open: no `regions.md` exists, because no JP and US difference was measured.

## M2.2 Chip tables, navi tables and the program deck

Done:

| Item | Note |
|---|---|
| Chip and navi names | [notes/names.md](notes/names.md) |
| Per chip description | [notes/chip-descriptions.md](notes/chip-descriptions.md) |
| 16-byte chip data record | [notes/chip-data.md](notes/chip-data.md) |
| Program deck | [notes/program-deck.md](notes/program-deck.md) |
| Chip table overview | [chips.md](chips.md) |
| Navi id range | [navis.md](navis.md) |

The typed accessor at `0x0802400C` is also recorded: its key top nibble selects one of
four kinds, and kind 3 indexes the 20-byte chip record table at `0x082A3FC4` directly.

Open: the chip data fields other than +4 have no name, and no separate navi table was
found.

## M2.3 The battle loop, the formulas and the link protocol

Done:

- [notes/battle-loop.md](notes/battle-loop.md): scene state 12 is the battle state, its
  nested table of nine routines, the settings array and its handler selector, and the
  object spawner.
- [notes/battle-state.md](notes/battle-state.md): how the code reaches the battle object,
  and the field offsets named beside the reference.

Open: the turn structure, the three path choices, the slot-in window, the damage formula,
the element table, the status list and the link packet format. No `damage-and-status.md`
or `link-battle.md` exists.

## M2.4 The chip effect handlers

Done: [notes/chip-effects.md](notes/chip-effects.md) records the dispatcher at
`0x080309B0`, the 255-entry jump table at `0x080309C4`, and the chip data field +14, a
complete 0 to 173 range. The 174 used ids reach 93 of the 94 handlers.

Open: the 93 handler bodies are not named, and the offset between the field +14 value
and the dispatcher's id was not found.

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
