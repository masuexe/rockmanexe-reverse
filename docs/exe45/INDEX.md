# EXE4.5 (Rockman EXE 4.5) Reverse-Engineering Index

Target ROM:
- `BR4J` — Rockman EXE 4.5 (JP, header title `ROCKEXE4.5RO`, 8 MiB), built on EXE4's engine (docs/research/engine-lineage.md)

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

0. **Deliverable overview, one line per milestone**: [OVERVIEW.md](OVERVIEW.md)

1. **Machine-readable symbols**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe45 <address or name>`)
2. **The ROM against EXE4, its tables, its functions, and what is not read yet**: [rom-map.md](rom-map.md)
   (IWRAM overlay `0x03005800` from `0x081EE700`, `chip table 0x0801AF0C`, `name archives 0x08765190 / 0x08765B18`,
   `recipe lists 0x08021BC4 / 0x08021DB0`, `CheckProgramAdvance 0x0801F7F8`, `TestEventFlag 0x080287B2`)
3. **Every chip record, named**: [chip-table.md](chip-table.md) (generated: `0x186` records `0..=0x185`, each field, the
   Japanese and the EXE4 US name, and where the icon, the picture and the palette are)
4. **Program Advance recipes, EXE4.5's two lists and EXE4's one**: [program-advances.md](program-advances.md)
   (generated: `37` recipes unchanged from EXE4, and `34` sequences of EXE4.5's own)
5. **What EXE4.5 changed, record by record**: [diff-vs-exe4.md](diff-vs-exe4.md) (generated against Red Sun `B4WJ`:
   one code `A` on every chip, `52` library number changes, no damage or action change)
6. **The navis and their commands**: [navis.md](navis.md) (generated: the 23 navis by name with their sprites, sounds
   and waits; every navi's three commands with the action, the damage and the flag of each; the one idle, the buster
   and the charged shot; `OperatedCommand` `0x080232A4`, `gCommandRoutinesKind1` `0x08023414`,
   `gNaviNames` `0x08778A7A`)
7. **The folder and the operated chip confirm**: [notes/folder.md](notes/folder.md) (generated: 30 halfwords a
   folder, class limits 3/1/1/0/0, the pack, and `+0x1E` as the confirm's per-id cap; `GetNaviFolder` `0x0803F058`,
   `FolderCanPlace` `0x0803EEE0`, `CountChipUse` `0x08025404`)
8. **Chip use, and what `+0x0D` and `+0x1F` select**: [notes/chip-use.md](notes/chip-use.md) (`gChipUseSlot`
   `0x0203A4A0`, `DispatchChipUse` `0x0800FBB8`: flag `0x1E30` clear reads `+0x1F`, set reads `+0x0D`; 45 records
   change category, and Cannon's clear-flag routine is `0x2E`; of `+0x16`, only bits `0x02`, `0x20` and `0x80` are loaded. `0x08025E3C` returns 1 when bits `0x02`, `0x08` and `0x200` of `[[r5+0x54]+0x64]` are clear. Categories `0x06` to `0x08` are the counter, recovery and mole checks, and `0x0A` is the wide, circle and fang placement. Categories `0x15` through `0x1B` are repair, the two steals, panel return, the point chips, invisible, the barriers and the wind. `0x1D`, `0x1F` and `0x25` are the emotion chips, lightning and the bug chips. Cannon's `0x08025528` and magbolt's `0x08027B72` return the column and row compared with the actor's `+0x12`)
9. **Where flag `0x1E30` is set and cleared**: [notes/flag-1e30.md](notes/flag-1e30.md) (screen byte `0x18` at
   `0x08043FF0`; leaving it and one link block clear the flag, and a block whose `+0x0A` has reached `0x10`
   sets it and installs launch record 99)
10. **The soul records**: [notes/souls.md](notes/souls.md) (`0x160`..`0x16F` and `0x171`, family `0xF`; a soul chip
    in the confirmed hand stores `id - 0x160` at AIData `+0x10`; a new NaviStats block leaves `+0x24` at 0)
11. **Buster attack, rapid and charge**: [notes/buster-stats.md](notes/buster-stats.md) (NaviStats `+0x05`, `+0x06`,
    `+0x07`; the saved BusterUP count, per-navi fixed pickups and shot damage in link battles)
12. **The operated confirm's Program Advance**: [notes/custom-screen.md](notes/custom-screen.md) (up to five chips
    at operation-state `+0x18`; flag `0x1E30` clear walks list 2 alone, set walks EXE4's list alone.
    `0x080172A2` shows the remaining-use script, index `0x10` when none remain)
13. **Chip record `+0x18`**: [notes/chip-sort.md](notes/chip-sort.md) (a halfword stored in the high half of a
    folder or pack list entry's `+0x04`; 285 records differ from EXE4)
14. **Chip `0x185`, イワ1**: [notes/iwa1.md](notes/iwa1.md) (the same record as ガッツマシンガン except the picture
    and palette; nothing loads the id)
15. **Link-screen messages `0x1E`, `0x1F`, `0x25`**: [notes/link-messages.md](notes/link-messages.md) (one LZ77
    archive a navi, decompressed to `0x02024000`; the other side is still preparing, the link failed, or this
    mode battles EXE4)
16. **Gauge adds and command kind `+7`**: [notes/gauge-and-kind.md](notes/gauge-and-kind.md) (`0x08024B04`
    adds and stops at `0x4000`; the kind byte is copied from `0x0203C805` when a header word is `0x1A2B3C4D`)
17. **The six bulletin boards**: [notes/bbs.md](notes/bbs.md) (LZ77 list and posts at `0x0804B380`; text command
    `0xFB` subcommand 4 opens scene `0x20`)
18. **Navi Select order, weapon names and folder-limit messages**: [notes/folder-messages.md](notes/folder-messages.md) (same chip 3, mega 1 and 5,
    giga 1; one archive a navi, decompressed to `0x0202BA7C`)
19. **Operated mode behaviours**: [notes/mode-behaviours.md](notes/mode-behaviours.md) (`+0xB` 0 to 3 runs
    Cannon, Cannon Ball, Sword and Final Gun while that chip or an empty hand is pending)
20. **Battle type**: [notes/battle-type.md](notes/battle-type.md) (`[[r10+0x18]+0xF]`, from the launch
    record's `+4` when the actor's `+0xB` is `0xFF`; `0x46` on 96 records, `0x47` on 98 and 99)
21. **Per-side keys**: [notes/side-keys.md](notes/side-keys.md) (`0x020356C0 + side*8`; bit `0x200` of `+2`
    is L and selects the flat `0x1500` chip cost; the halfword is copied from `0x0200F360`)
22. **Controller-3 queue**: [notes/controller3-queue.md](notes/controller3-queue.md) (`0x0802515C` writes
    the hand; the three slots and the list are copied from `0x0203C804` and `0x0203C904` when both
    header words are `0xF1F1F1F1`)
23. **Chip use counts**: [notes/use-counts.md](notes/use-counts.md) (battle entries `0x08006A38` and
    `0x08006A3E` zero both `+0x60` ranges; entry `0x08006A44` leaves them)
24. **Folder spare**: [notes/folder-spare.md](notes/folder-spare.md) (a 0 return opens the shortage
    screen; `[[r10+0x44]+6]` starts at 1 and gains 1 when a new group is stored)
25. **Pack stamps**: [notes/pack-stamp.md](notes/pack-stamp.md) (the other eight bytes are four halfwords,
    one per code, taken from a counter at `0x0200C6E0` that starts at `0x7FFF`)
26. **Hand slot bonus**: [notes/hand-bonus.md](notes/hand-bonus.md) (Controller 3 reads Atk+ and Navi+ at chip execution
    through `0x08024870` and clears both pending bonuses after starting the chip)
27. **Root pointer**: [notes/r10.md](notes/r10.md) (`r10` is one of 32 addresses at `0x08000628`; index `0x1F` is
    `0x02017D00`)
28. **Battle backgrounds and music**: [notes/battle-backgrounds.md](notes/battle-backgrounds.md) (35 background IDs, player 31 song ranges and tournament music by round)
29. **Controller-3 battle loop, inputs & idle**: [notes/controller3-battle.md](notes/controller3-battle.md) (`Controller3Idle` `0x080B87A4`, `gController3Behaviours` `0x080B8838`, L/R/A/B/SELECT/D-pad bindings, shuffle countdown, PA mode `+0x50`, and per-navi attack tables `0x08023814`)
    - [Playable navi HP](notes/navi-hp.md) covers HP growth and limits by navi.
    - [Weapon action phases](notes/navi-weapon-actions.md) covers move timings after charging.
    - [Controller-3 charge glow](notes/charge-glow.md) covers the two thresholds, sounds and per-navi position.
    - [Playable navi layers](notes/navi-layers.md) covers Forte’s cape, FireMan’s flame and KnightMan’s spiked ball.
30. **Controller-3 navi attacks, stats & assets**: [notes/controller3-navis.md](notes/controller3-navis.md) (generated:
    the three attack tables `0x08023820`/`0x0802387C`/`0x080238D8`, all 36 distinct routines decoded with their
    action, attack block, damage, gauge, chip-use mark and returns; the R/L slot loadout from NaviStats
    `+0x38`/`+0x39`; the charge table `0x08024228`; the three HP tables `0x0800EEF0`/`0x0800EF60`/`0x0800EFC0`;
    the buster levels `0x0800C3BC`; the movement pause `0x080241F4`; the 23 battle callbacks `0x080033F4`; and the
    sprite, sound, element and init-hook tables)

31. **Real Operation HUD**: [notes/real-op-hud.md](notes/real-op-hud.md) (generated: the operation gauge
    `0x08024B38` and its 0x4000 cap, the 60-frame refused-action flash `0x08017870`, the three-chip bar
    `0x0203A0A0 + side*0x42`, the cursor at op-state `+0x3E`, the confirmed hand `0x02033550 + side*0x50`, the
    Program Advance input at `+0x50`, the shuffle, the R/L indicators and the deck count)
32. **The UP/DOWN tactics menu**: [notes/tactics-menu.md](notes/tactics-menu.md) (generated: the gate
    `0x08008304`, the record `0x02035290`, the three top-level states `0x0801FCB8` and the eight sub-states
    `0x0801FE3C` with their nested tables, the 10-gauge cost `0x0801FE76`, and the 4.5-vs-4 advice menu
    `0x0801FA0C`)

33. **The chips EXE4.5 adds, and the damage bonuses**: [notes/exe45-chips-and-bonuses.md](notes/exe45-chips-and-bonuses.md)
    (generated: the ten records `0x119`..`0x122` with every field, their chip-use categories `0x00` and `0x05`
    with the routines behind them, `ReadHandDamage` `0x0800E074`, the two multiplier bits `0x0800D016` and
    `0x0800D060`, and the bonus halfword NaviStats `+0x36`)
34. **The battle stages**: [notes/stages.md](notes/stages.md) (generated: `SelectBattleBackground` `0x08064AE0`,
    the 35-entry tables `0x08064B48`/`0x08064D7C`/`0x080652D0`, and the M4A song table `0x08135214`)
35. **What flag 0x1E30 changes in a battle**: [notes/flag-1e30-battle-audit.md](notes/flag-1e30-battle-audit.md)
    (generated: all 158 call sites counted, the fourteen battle routines listed with what each changes, and the
    six that change a mechanic outright)

36. **Real Operation opening banners** — [Round announcement, tactics and combat](notes/opening-banners.md)
    covers the two calls to `0x08017112`, their number arguments and the blue bars.

37. **Controller 3 chip bar and cursor** — [Slot frames, names and cursor animation](notes/real-op-chip-bar.md)
    covers the two background layers, six gauge-dependent frames and three cursor objects.

38. **Controller 3 battlefield reticle** — [Target tracking, visibility and ring animation](notes/real-op-reticle.md)

39. **Real Operation gauge** — [Marks, colors and level chimes](notes/operation-gauge.md)

40. **Operation chip effects and positioning** — [Marking, powers, BlackWeapon and Final Gun](notes/operation-chips.md)

41. **SRAM save format** — [Save image, XOR mask, shift, checksum and `r10` block table](notes/savefile.md) (`0xC7A8` bytes, mask `0x3C84`, shift `0x3C80`, `ROCKMANEXE4RO 040607` at `0x4BA8`, checksum `+0x38` at `0x4B88`, `gSaveBlockOffsets` `0x080059FC`)

42. **Per-navi visual & attack offset tables** — [Barriers, auras, status marks, BugChain, BugCurse, and Elem flames](notes/navi-visual-offsets.md) (`0x080AB56C`, `0x080AB59A`, `0x080AB394`, `0x080AF9F4`, `0x080A427C`, `0x080B77EC`, `0x080B58B4`)

43. **Netbattle stages & random stage pool** — [Panel layout table, actor list diffs vs EXE4, and flag-stage exclusion](notes/netbattle-stages.md) (`0x0800AC80`, `0x080C7598`, `0x0803C8A8`, `0x0803C8E0`, `0x0803C8E8`, `0x0800837C`, `0x080083B2`)

44. **Native chip actions** — [Warp layers, Forte volleys, input branches and description archives](notes/chip-actions.md)

## Regenerating the tables

`python3 scripts/exe45_tables.py` asserts what the three documents say of the ROMs and writes them; `--check`
runs the assertions alone. `python3 scripts/exe45_navis.py` does the same for navis.md. `python3 scripts/exe45_folder.py` does the same for
notes/folder.md. `python3 scripts/exe45_controller3.py` does the same for notes/controller3-navis.md.
`python3 scripts/exe45_realop.py` does the same for notes/real-op-hud.md and notes/tactics-menu.md.
`python3 scripts/exe45_chips_bonus.py` does the same for notes/exe45-chips-and-bonuses.md, notes/stages.md and
notes/flag-1e30-battle-audit.md.