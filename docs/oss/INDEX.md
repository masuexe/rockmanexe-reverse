# Rockman EXE Operate Shooting Star (`B6XJ`) Reverse-Engineering Index

Target ROM (Nintendo DS crossover release, Japanese, rev 0):
- `B6XJ` — Rockman EXE Operate Shooting Star (`ROCKMAN.EXE`, `16,777,216` B Nitro ROM)

See also [link battle arenas, MAX MODE, background descriptors and shared overlay addresses](notes/link-and-display.md).

See also [main backup, bank CRCs, folder and character selection](notes/main-save.md).

See also [battle voices (`sound_data.sdat` layout, chip/PA/hurt/result call sites)](notes/battle-voices.md).

See also [battle cards, three-turn Steal and back-column protection](notes/chips-and-dispatch.md#steal-and-panel-ownership).

See also [Quake landing, splash and despawn timing](notes/chips-and-dispatch.md#quake-impact).

See also [Y shield, mosquito recovery and Remobit movement damage](notes/chips-and-dispatch.md#y-shield-against-drain-and-remobit).

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup oss <query>` or `python3 scripts/oss_re.py disasm <target> <addr>`)
2. **ROM architecture, overlay manager, battle core & NitroFS layout**: [rom-map.md](rom-map.md) (ARM9 static + ITCM `0x01FF8000` / DTCM `0x027E0000` autoload, `OV0` main engine vs `OV1` Star Colosseum host + `com/download.srl`, scene overlays `OV2..OV10` at `0x021A42E0`, `ChipTable` `240 x 0x20` B, `ProgramAdvanceTable` `169` recipes in `OV9`, `r10 = 0x020747DC` 32-slot manager table)
3. **Overlay slots, container formats, decode verification & audio map**: [extract-map.md](extract-map.md) (`gOverlayMap @ OV0 0x02072238` mapping `1,113` logical IDs across `1,114` `OVT9` overlays in `22` RAM load slots, LZ11 container archives `com/common.bin` & `jpn/localize.bin`, `!jbO` `4bpp`/`8bpp` sprites, `'MSG '` UTF-16LE text banks, `64x56` chip art `OVT9 771..952` + `16x16` `ChipIcons`, GBA-repacked `ITCM` sprites, `sound_data.sdat` & `com/sound_data_dl.sdat`)
4. **Programmatic diff & gameplay changes vs EXE1 (`AREJ`)**: [diff-vs-exe1.md](diff-vs-exe1.md) (generated via `python3 scripts/oss_re.py diff-exe1`: all `54` code changes, `47` ATK changes, `*` wildcard additions, `82 -> 169` PAs including `80` 4-chip Omega recipes + `Double Rockman` / `Double Hero 2`, `5`-copy / `1`-per-Navi folder rules, `ADD` `10` cap, `L` Escape, `IronBody`/`Aura` nerfs, Shooting Star MegaMan Lock-On / Auto-Charge / `Y` Shield / `6x` Charge Shot, ClockMan boss & Navi chips `154..156`, `SS Rockman` `200`, `Rogue` `201`)
