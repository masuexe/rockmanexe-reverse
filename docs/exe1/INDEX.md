# EXE1 (Battle Network 1) Reverse-Engineering Index

Target ROMs (Legacy Collection Vol. 1 & standalone GBA):
- `AREE` — Mega Man Battle Network (US, rev 0, `ROCKMAN_EXE`) — **primary US baseline**
- `AREJ` — Rockman EXE (JP, rev 0, `ROCKMAN_EXE`) — **primary JP baseline**

[Cannon hit reactions by target](../exe3/notes/cannon-hit-reactions.md) compares player and virus damage handling across EXE1–6, EXE4.5 and OSS.

## Quick Lookup Order

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exe1 <query>`)
2. **Core architecture, battle systems, save & Link (`SIO`) formats**: [rom-map.md](rom-map.md) (IWRAM `0x03006800` overlay, `r10 = 0x0800046C` `AREE` / `0x0800045C` `AREJ` manager table, `5` object pools, single global RNG, `BattleNaviStats`, Turn-`16` `MAX MODE` NetBattle rule, `12` NetBattle arena layouts, `SIO` state machine, `0x2308` B SRAM save format with `AREJ` `0x0801FCAC` pedometer fix)
3. **Master dual-ROM asset & pointer map**: [extract-map.md](extract-map.md) (`AREE` & `AREJ` pointers for `345` sprites & `53` portraits, `240 × 0x1C` `ChipTable` & `82` PAs, LZ77 `+4` post-decompress prefix, text archives & US/JP encodings, Normal/Cracked/Broken panels & `PanelBlocks`, `17` battle backgrounds, PET/HUD graphics, M4A `238`-entry song table)
4. **Complete verified chip & PA behavior reference**: [chips.md](chips.md) (verified ROM specifications for all `240` `ChipTable` entries `0..=239`: `Buster`, `127` Standard chips + `49` Navi chips across `17` Navis = `176` playable Library entries `1..=176`, `36` Program Advances `202..=237`, and `27` unused `XX` slots)
5. **Deep-dive topic notes**:
   - [notes/combat-and-armors.md](notes/combat-and-armors.md) — `gCollisionPool` (`32 × 0x18` B), `ColAttr[0..31]` & `CheckCollision`, damage intake order, Normal/Heat/Aqua/Wood armors (`0, 2, 3, 4` — no `ElecArmr` or `UnderShirt`), Normal/Cracked/Broken panels (`900`f regen, permanent `Steal`), Barriers/Auras (turn-end reset, Wind non-stripping proof), obstacles & `1`-per-side summons, `6`f step & `1×/8×/16×` MegaBuster timings
   - [notes/custom-add-and-pa.md](notes/custom-add-and-pa.md) — `10`-copy cap & `5`-Navi folder limit (no `1`-per-Navi restriction), `L`/`R` Custom reopen, `512`-unit Custom Gauge, non-discard `+5` `ADD` draw mechanic up to `15` hand slots, NetBattle Turn-`16` `MAX MODE` & Double-Delete loss, `SIO` Packet `0x02`/`0x04` chip sync, `82` PA recipes (`41` `3`-chip, `7` `4`-chip, `34` `5`-chip)
   - [notes/netbattle-arenas.md](notes/netbattle-arenas.md) — all 12 link arena spawns, Atk25 variants, rock HP and lifetime
   - [notes/program-advances.md](notes/program-advances.md) — measured dimming PA timelines, BloodSuk masks and 2xHero damage on both GBA builds
   - [notes/navi-attacks.md](notes/navi-attacks.md) — deferred hitboxes and measured Navi timelines on both GBA builds
   - [notes/field-summons.md](notes/field-summons.md) — eight summon families, Remobit strikes, Lockon tracking, Snakegg2 Drain and IceMan lock timing
   - [notes/bodyburn.md](notes/bodyburn.md) — stationary five-panel BodyBurn cast and Atk3F offsets in both versions
   - [notes/arrow-and-quake.md](notes/arrow-and-quake.md) — player Atk22 cleanup, Atk23 splash order and solidity checks
