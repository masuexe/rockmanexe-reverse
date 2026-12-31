# Battle Chip GP (`EXEGP`) Reverse-Engineering Index

Target ROMs

- `A89J` — Rockman EXE Battle Chip GP (JP)
- `A89E` — Mega Man Battle Chip Challenge (US)

## Quick Lookup Order

- [JP/US comparison](regions.md)
- [Regional name encoding, icons, Navi graphics and backgrounds](notes/regional-graphics.md)

1. **Machine-readable symbols & tables**: [symbols.tsv](symbols.tsv) (use `python3 scripts/rom_re.py lookup exegp <address or name>`)
2. **The ROM against itself, from the boot down**: [rom-map.md](rom-map.md) (the ARM boot `0x080000C0`, the
   Thumb entry `0x0800033C`, the IWRAM and EWRAM anchors, the frame state `0x02003250`, the two frame callbacks
   `0x08000624` and `0x08000630`, and the random mixer `0x08002910`)
3. **Asset tables for an extractor**: [extract-map.md](extract-map.md) (the 0x0805 asset block and its 200
   pointers, and the reader that scales the VRAM bank)
4. **What each milestone has, and what it lacks**: [status.md](status.md)
   - **Deliverable overview, one line per milestone**: [OVERVIEW.md](OVERVIEW.md)
   - **Round-2 acceptance summary (the 11 questions)**: [ROUND2-ACCEPTANCE.md](ROUND2-ACCEPTANCE.md)
   - **Round-3 progress summary (mechanisms and evidence)**: [ROUND3-PROGRESS.md](ROUND3-PROGRESS.md)
   - **Round-3 acceptance summary (the eight deliverables)**: [ROUND3-ACCEPTANCE.md](ROUND3-ACCEPTANCE.md)
   - **Round-3 final report**: [ROUND3-FINAL-REPORT.md](ROUND3-FINAL-REPORT.md)
   - **Round-4 acceptance summary**: [ROUND4-ACCEPTANCE.md](ROUND4-ACCEPTANCE.md)
   - **Round-5 acceptance summary**: [ROUND5-ACCEPTANCE.md](ROUND5-ACCEPTANCE.md)
   - **Round-6 acceptance summary** [ROUND6-ACCEPTANCE.md](ROUND6-ACCEPTANCE.md)
   - **Round-7 acceptance summary** [ROUND7-ACCEPTANCE.md](ROUND7-ACCEPTANCE.md)
   - **Round-8 acceptance summary** [ROUND8-ACCEPTANCE.md](ROUND8-ACCEPTANCE.md)
   - **Round-9 acceptance summary** [ROUND9-ACCEPTANCE.md](ROUND9-ACCEPTANCE.md)
   - **Round-10 acceptance summary** [ROUND10-ACCEPTANCE.md](ROUND10-ACCEPTANCE.md)
   - **Round-11 acceptance summary** [ROUND11-ACCEPTANCE.md](ROUND11-ACCEPTANCE.md)
   - **Round-12 field phase** [ROUND12-ACCEPTANCE.md](ROUND12-ACCEPTANCE.md)
5. **The chip tables**: [chips.md](chips.md) (the chip name pointer array `0x082A6248`, the
   description master `0x082A6A18`, the 16-byte chip data record at `0x082A1AE0`, and the id space);
   the navi id range is in [navis.md](navis.md)
5. **Deep-dive topic notes**:
   - [Battle message pages](notes/battle-pages.md) — Actor cards, program dispatch, glyph indices, field reports and judgment.
   - [Mr. Prog’s turn announcement](notes/turn-callout.md) — Timing after path selection, native 8×16 text, mouth animation and prompt phase.
   - [Action Plan input and paired Slot-Ins](notes/action-plan-input.md) — L+R threshold, reroll probabilities, timing and attack order.
   - [Battle dialogue and attack sequence](notes/battle-launch.md) — Input-controlled timing for Barrier, Cannon, Sword and two Navi attacks.
   - [LifeAura and Cannon timing](notes/life-aura.md) — KnightMan mirror match, sphere coordinates, misses, sync timing and FireMan’s nine-frame Cannon overlap.
   - [Neutral program targets](notes/neutral-programs.md) — controlled hits, misses, empty slots and continuous traces for IDs 1–7, 16–19 and 23–25.
   - [Elemental programs and Barrier](notes/elemental-programs.md) — field changes, multi-hit attacks, recovery and one-use protection.
   - [notes/tasks.md](notes/tasks.md) — The cooperative task system: the 24-byte control blocks at `0x030023C8`,
     the 0xA00-byte stacks from `0x03000FA0`, and the context switch `0x08000300`
   - [notes/scene.md](notes/scene.md) — The 20 scene states, the mixed dispatch-and-data sub-tables (odd entry =
     routine, even = record), and the record fields the states read
   - [notes/dispatch.md](notes/dispatch.md) — The 29-routine object dispatch table `0x082A0E84`, the 17-entry
     window `0x082A0EB4` that is entry 12 of it, and the two readers; the routines are text draws
   - [notes/text.md](notes/text.md) — The font table `0x08708280`, the parallel encoding table `0x08709A80`
     whose records are a pointer word, u16 codes and a `0xFE00` terminator, and the renderer
   - [notes/text-tables.md](notes/text-tables.md) — The three-level string table: 201 master entries at
     `0x081CC844`, a pointer list per group, and a string of a pointer word, two header bytes, u16 codes and a
     `0xFF00` terminator
   - [notes/text-groups.md](notes/text-groups.md) — The 201 entries are three identical 67-group bands, each with
     the same seven shared lists at the same relative positions
   - [notes/resources.md](notes/resources.md) — The 38-entry resource descriptor table `0x081CC334`: 14 code
     pointers and 24 data bases across four regions, which is why the region tables have no literal reference
   - [notes/text-ids.md](notes/text-ids.md) — The text id format from a live mGBA trace: a halfword of group and
     index, verified by breaking at the reader `0x0800D5B0`
   - [notes/chip-search.md](notes/chip-search.md) — The six tests that excluded chip-table candidates, what each
     excluded, and the two emulator routes that remain. **The chip table is not found.**
   - [notes/tracing.md](notes/tracing.md) — What the mGBA trace can reach: the harness is sound, but it cannot
     leave the opening screen, and four of five openings fail for a stated reason
   - [notes/gdb-stub.md](notes/gdb-stub.md) — The mGBA GDB stub on port 2345: the protocol, breakpoints that
     answer OK and never fire, and the drive-and-poll harness that the stub plus the SDL input preload enable
   - [notes/drive-log.md](notes/drive-log.md) — The scene record 0x020070F0 read after a scripted drive: the
     record changes with input, and the drive reached states 1, 3, 5 and 4
   - [notes/state4.md](notes/state4.md) — `0x02002F50` is the pressed-button mask (idle `0xFC00`), and state 4
     waits for Start to be held about one second before it goes to state 19
   - [notes/transitions.md](notes/transitions.md) — The measured scene chain through states 1, 3, 5, 4, 19 and 6,
     and why state 6 stops: a gate byte at `0x02004E44` whose low nibble is not zero
   - [notes/gate.md](notes/gate.md) — The low-nibble gate at `0x02004E40 + 4`, its two readers, and two drives
     that measured it as open — which withdraws the earlier claim that it blocked state 6
   - [notes/watchpoints.md](notes/watchpoints.md) — The stub accepts all five Z packets but only the `Z4` access
     watchpoint fires; `Z2` write and `Z3` read never stop, and a watch stop does not resume
   - [notes/sfx.md](notes/sfx.md) — The M4A song table carries a player index per record: 100 songs on player 0
     and 70 on players 1 to 6, which are the SFX channels
   - [notes/text-use.md](notes/text-use.md) — Two negative results: the text master table has no code reference,
     and an access watchpoint on it does not fire on the driven screens
   - [notes/exclusions.md](notes/exclusions.md) — Two more chip-table candidates excluded: the `0x0805` asset
     records are sprite index lists, and the local save is empty
   - [notes/curve.md](notes/curve.md) — The fixed-point curve at `0x0804DD86`: 128 signed entries peaking at 256,
     stored twice, and not the HP table an earlier pass took it for
   - [notes/tile-map.md](notes/tile-map.md) — The 13-by-12 tile-index map at `0x0815F5F8`: each run ascends by
     one and starts 16 lower, the shape of a 4bpp tile map
   - [notes/sample-bank.md](notes/sample-bank.md) — The PCM reading withdrawn: `0x08708280` is a font,
     settled by the record size law `4 + span * rows * 2`
   - [notes/alphabet.md](notes/alphabet.md) — The encoding-code runs: 150 runs of six or more, 48 terminated, but
     repetitive (20 of 48 have three or fewer distinct codes) so whether they are text is not established
   - [notes/chunk-directory.md](notes/chunk-directory.md) — An ascending 55-record base list at `0x081D939C`
     (stride `0x20`), purpose unknown
   - [notes/state6.md](notes/state6.md) — Two state 6 gates passed by writing memory: the gate byte moves
     sub-state 1 to 2, and `0x0200B7B2 == 0x8004` moves sub-state 2's counter
   - [notes/savefile.md](notes/savefile.md) — The 32768-byte save: the `INTIZU` signature, a 12-byte record list
     at `0x28`, and the scene states measured with it loaded
   - [notes/text-calls.md](notes/text-calls.md) — The text-id call sites: one wrapper with 102 callers, only 26
     with a literal id, and none in a chip-name range
   - [notes/e1e-table.md](notes/e1e-table.md) — The 453-record table at `0x081E0894`: contiguous ids 620 to 1072,
     stride `0x20`, eight halfwords ever used, reached by base plus offset
   - [notes/cards.md](notes/cards.md) — The 148-record table at `0x081EEA1A`: two separate ascending columns
     (`+0x16` and `+0x1A`), and why neither is a text id
   - [notes/text-archive.md](notes/text-archive.md) — The text archive at `0x08140000`: 3601 zero-terminated
     strings whose 16-bit codes are byte-swapped, and the lottery string that proves it
   - [notes/names.md](notes/names.md) — The chip and navi name tables: the pointer array at `0x082A6094`,
     its three groups, and the length byte that ends every entry
   - [notes/chip-descriptions.md](notes/chip-descriptions.md) — The per chip description table at
     `0x082A6DFC`: 249 pointer groups, one per chip id
   - [notes/chip-data.md](notes/chip-data.md) — The per chip data record table at `0x082A1AE0`:
     249 records of 16 bytes, the twelve field getters, and the +4 field
   - [notes/chip-field-semantics.md](notes/chip-field-semantics.md) — The screen PARAMETER fields:
     chip data +0x00 = HP, +0x04 = AP, +0x06 = MB
   - [notes/chip-records.md](notes/chip-records.md) — The 20-byte chip record table at `0x082A3FC4`:
     249 records, the +0x10 name index, and the four accessors
   - [notes/chip-card-art.md](notes/chip-card-art.md) — The 174-record 64×56 4bpp chip/Navi card art & multi-palette descriptor table at `0x08334380` (`A89J`) / `0x0832B6C0` (`A89E`), indexed by `+0x0E` and `+0x0F`
   - [notes/chip-effect-table.md](notes/chip-effect-table.md) — Earlier structural dump of the 174 record table at `0x08334380` that
     the chip data field `+0x0E` indexes
   - [notes/program-deck.md](notes/program-deck.md) — The program deck: three 0x90-byte records, the
     12 slot bytes, the 30-entry chip table, and the capacity rule
   - [notes/chip-effects.md](notes/chip-effects.md) — A lead: a 255-entry code pointer table at
     `0x080309C4` and the chip data field +14, a complete 0 to 173 id range
   - [notes/battle-state.md](notes/battle-state.md) — How the code reaches the battle state record
     `0x02003670`: 111 references, and the field offsets named beside them
   - [notes/battle-loop.md](notes/battle-loop.md) — Scene state 12 and the object at `0x02003670`:
     its 14 routines, the nested table of 9 at `0x082AD098`, and the opening sequence
   - [notes/dynamic-validation.md](notes/dynamic-validation.md) — The libmgba ctypes frame-stepped
     harness: frame input, state save and restore, screen capture, and the save to battle route
   - [notes/battle-flow.md](notes/battle-flow.md) — The screens on the save -> battle intro route
     and the state 17 sub-sub index at record+0x469C
   - [notes/battle-structures.md](notes/battle-structures.md) — A live battle: the two HP halfwords
     at 0x0200B832 / 0x0200B8C2 and the battle stage state word
   - [notes/turn-resolution.md](notes/turn-resolution.md) — The turn counter at 0x0200B82C and the
     observed turn boundary (state word 03000201) with the HP events of each turn
   - [notes/damage-formula.md](notes/damage-formula.md) — The damage numbers against the chip AP
     field (+0x04): 6 of 8 match a deck AP
   - [notes/battle-rng.md](notes/battle-rng.md) — The battle random halfword 0x02004828: 0 before
     the battle, 0x79C1 at the start, 49 changes in the 283-press run
   - [notes/slot-in.md](notes/slot-in.md) — The battle Slot-In entry: an L press sets a short
     window; the screen shows スロットインエントリー and the stage word 03000502
   - [notes/round16-player-slot-in.md](notes/round16-player-slot-in.md) — Player R/L timing, one-draw outcomes and full-gauge probes
   - [notes/round17-neutral-navis.md](notes/round17-neutral-navis.md) — Five neutral-field matchups against 200, accuracy cutoffs and targets through KO
   - [Round 18 Navi combat](notes/round18-navi-combat.md) — Elemental matchups, Barrier, opponent R entry and the turn-10 boundary
   - [Round 20 sword chips](notes/round20-swords.md) — Chips 36–38 in slot 1 and first-action predictions for chip 36
   - [Round 20 Navi combat](notes/round20-navis.md) — Navis 201 and 203 against 200 on both sides, with empty and sparse grids
   - [Round 21 sword targeting](notes/round21-swords.md) — Chip 36 third-draw target selection, turn-scaled damage and two replay checks
   - [Round 21 Navi targeting](notes/round21-navis.md) — Navi 203 fifth-draw targeting on spent, destroyed and empty slots
   - [Round 22 Roll](notes/round22-roll.md) — Navi 201 hit threshold, healing on misses and Barrier observations
   - [Round 22 Muramasa](notes/round22-muramasa.md) — Chip 37 damage at full and reduced HP, path targeting and KO draws
   - [Round 22 Variable Sword](notes/round22-variable.md) — Chip 38 damage branches, hit thresholds and targeting of empty, destroyed and spent slots
   - [Round 23 time-up decisions](notes/round23-decision.md) — Destroyed chips, missing Navi HP, lottery and the result byte
   - [Round 24 sword and Barrier interactions](notes/round24-sword-barrier.md) — Accuracy boundaries for 36–38 and the missing target draw for shielded Navi 203 attacks
   - [Round 25 Roll and swords](notes/round25-roll-swords.md) — Recovery, intervening damage and sword accuracy against Barrier on both sides
   - [Round 26 Roll against ProtoMan](notes/round26-roll-blues.md) — Paired accuracy boundaries, spent and empty targets, shield expiry and Muramasa
   - [Round 27 Navi mirrors](notes/round27-navi-mirrors.md) — Roll and ProtoMan tie order, accuracy, healing and slot targeting
   - [Round 28 Roll and ProtoMan against Normal Navi](notes/round28-normal-navi.md) — Skipped accuracy draws, Muramasa against Barrier and fourth-draw targeting
   - [Round 29 Normal Navi swords and shields](notes/round29-normal-swords.md) — Sword limits, independent ties, interruption and lottery draws after shield expiry
   - [Round 30 Elemental Navi swords](notes/round30-elemental-swords.md) — MegaMan vs 208–211, WoodMan targeting at limit 101 and ElecMan after Barrier
   - [Round 31 Swords between elemental Navis](notes/round31-elemental-matchups.md) — Six pairs, weakness vs SP order, Barrier and ElecMan path damage
   - [Round 32 Elemental Navi mirrors](notes/round32-elemental-mirrors.md) — Independent ties, empty grids, late shield expiry and chip losses before HP
   - [Round 33 Normal Navi vs elemental Navis](notes/round33-normal-elemental.md) — Priority, reply accuracy with four shield layouts and a win on HP lost
   - [Round 34 Roll vs elemental Navis](notes/round34-roll-elemental.md) — Recovery on misses, shielded hits and KOs, skipped accuracy and net HP loss
   - [Round 35 ProtoMan vs elemental Navis](notes/round35-blues-elemental.md) — Fourth or fifth draw for targeting, spent slots and JP/US automatic selection
   - [Round 36 empty grids](notes/round36-empty-grids.md) — All 64 ordered pairings and the US time-up decision
   - [Round 37 socket-only mirrors](notes/round37-sockets.md) — Manual and automatic R/L entries, simultaneous attacks and JP/US cutoffs
   - [Round 38 manual Slot-In windows](notes/round38-slot-windows.md) — Post-selection, post-inserted-attack and post-short windows plus JP/US registration parity
   - [Round 39 all-Navi neutral sockets](notes/round39-all-navi-sockets.md) — Neutral R/L Slot-In across all 64 pairings, Barrier/sword interaction and RestoreTurnRecords socket cleanup timing
   - [Round 40 elemental single-hit programs](notes/round40-elemental-programs.md) — Additive same-element and weakness scaling across all 23 elemental IDs in ordinary slots and R/L sockets
   - [Round 41 recovery and multi-hit programs](notes/round41-recovery-multihit.md) — Recovery (117–124) in ordinary slots and multi-hit attacks (51–54, 75–77) in ordinary slots and R/L sockets across all eight verified Navis
   - [Round 42 fields, setters and Hole Slot-In suppression](notes/round42-fields.md) — All seven fields (0–6), field setters (184–190), elemental clearing from programs/sockets/Navis, AI Hole suppression (0x0803FC2C) and separate end-of-turn settlement rules
   - [notes/battle-hud.md](notes/battle-hud.md) — The battle HUD elements and the bottom gauge
     (0% at the start, 30% at press 121)
   - [notes/battle-animation.md](notes/battle-animation.md) — The battle waits for input (3000 idle
     frames no change) and the message text is typed out
   - [notes/effect-dispatch.md](notes/effect-dispatch.md) — The chip effect dispatch byte 0x0200B9C2
     stays 0xFE/0xFF in a whole battle (the dispatcher is not reached)
   - [notes/effect-handler-catalog.md](notes/effect-handler-catalog.md) — The 93 non-fallback
     effect handlers by dispatch id; all status unknown
   - [notes/accuracy-evasion.md](notes/accuracy-evasion.md) — Accuracy and evasion: the text side
     (命中率/かいひ率) only; no miss in the battle trace
   - [notes/deck-legality.md](notes/deck-legality.md) — Deck legality / capacity: the observed
     deck record numbers (+0x0E 160, +0x10 80, MB sum 270)
   - [notes/element-rules.md](notes/element-rules.md) — Element rules: the attribute word only;
     no multiplier table
   - [notes/status-effects.md](notes/status-effects.md) — Status effects: a negative first pass
   - [notes/chip-durability.md](notes/chip-durability.md) — Chip durability: the one text clue and
     the negative attempts
   - [notes/navi-abilities.md](notes/navi-abilities.md) — Navi abilities: the navi scan screen and
     the record facts
   - [notes/route-selection.md](notes/route-selection.md) — Early route search with A only
   - [notes/battle-end.md](notes/battle-end.md) — The battle end paths: win and defeat state tails
   - [notes/battle-core-record.md](notes/battle-core-record.md) — The core battle record 0x0200BD20 is
     zero-filled at the battle-start snapshot
   - [notes/field-crosscheck.md](notes/field-crosscheck.md) — Round 3: the chip record fields against
     the Trill field map and the fan translation lines
   - [notes/ap-causal.md](notes/ap-causal.md) — Round 3: patching the ROM chip AP changes the damage
     (causal, not only a correlation)
   - [notes/sp-order.md](notes/sp-order.md) — Round 3: lowering a chip SP swaps two events in a turn
     (SP is causal for the order)
   - [notes/ap-linear.md](notes/ap-linear.md) — Round 3: one multi-hit chip deals AP x 3, linear over
     eight patched AP values
   - [notes/hit-multiplier.md](notes/hit-multiplier.md) — Round 3: the multiplier is per chip (52 uses 3,
     4 uses 1)
   - [notes/event-messages.md](notes/event-messages.md) — Round 3: the message forms behind the HP
     events (plain damage, 3 hits, restore)
   - [notes/hitrate-field.md](notes/hitrate-field.md) — Round 3: the hit-rate letter is not one of the
     seven record fields (negative)
   - [notes/hitrate-table20.md](notes/hitrate-table20.md) — Round 3: the hit-rate letter is not a byte of
     the 20-byte table either (negative)
   - [notes/hitrate-text.md](notes/hitrate-text.md) — Round 3: the hit-rate letter is part of the
     description text at 0x08148700
   - [notes/battle-determinism.md](notes/battle-determinism.md) — Round 3: the fight is deterministic
     from one snapshot; only input timing varies it
   - [notes/chip-usage.md](notes/chip-usage.md) — Round 3: only 3 of the 11 deck chips fire in the
     round-2 fight (AP-zeroing test)
   - [notes/sp-tie-slotin.md](notes/sp-tie-slotin.md) — Round 3: an SP tie keeps the order; an L
     slot-in changes the event list
   - [notes/effect-classes.md](notes/effect-classes.md) — Round 3: seven behaviour classes read from
     the 249 description lines (text only)
   - [notes/chip4-linear.md](notes/chip4-linear.md) — Round 3: chip 4 deals AP x 1, linear to AP 300
   - [notes/opponent-swap.md](notes/opponent-swap.md) — Round 3: the opponent identity changes the fight
     but no clean attribute multiplier appears
   - [notes/chip68-linear.md](notes/chip68-linear.md) — Round 3: chip 68 also deals AP x 1
   - [notes/heal-fixed.md](notes/heal-fixed.md) — Round 3: the heal is fixed at 50; AP and HP patches do
     not move it
   - [notes/rom-probe.md](notes/rom-probe.md) — Round 3: the reusable ROM-patch battle probe tool
   - [notes/usage-repeat.md](notes/usage-repeat.md) — Round 3: the chip-usage result repeats on a second
     run
   - [notes/experiment-rebuild.md](notes/experiment-rebuild.md) — Round 3: the snapshots rebuild from the
     save and reproduce the baseline
   - [notes/navi-sp.md](notes/navi-sp.md) — Round 3: the navi own SP also moves the fight
   - [notes/chip-hp.md](notes/chip-hp.md) — Round 3: the chip HP field does not act as durability in
     this fight
   - [notes/damage-cap.md](notes/damage-cap.md) — Round 3: the damage of one chip caps at 320
   - [notes/cap-edge.md](notes/cap-edge.md) — Round 3: the cap binds between AP 109 and 110, and the
     amount stops at 300 just below it
   - [notes/step300.md](notes/step300.md) — Round 3: the 300 step is not a limit from the remaining HP
   - [notes/cap-vs-navi-hp.md](notes/cap-vs-navi-hp.md) — Round 3: the 320 cap is not a fraction of the
     opponent navi HP
   - [notes/cap-per-chip.md](notes/cap-per-chip.md) — Round 3: the damage cap is per chip (52: 320,
     4: 350, 68: 260)
   - [notes/cap-source.md](notes/cap-source.md) — Round 3: no 16-byte record field carries the cap
     (negative)
   - [notes/cap-table20.md](notes/cap-table20.md) — Round 3: the 20-byte table does not carry the cap
     either (negative)
   - [notes/effect-record-index.md](notes/effect-record-index.md) — Round 3: +0x0E is a byte that indexes
     the 174 effect records
   - [notes/effect-record-unused.md](notes/effect-record-unused.md) — Round 3: zeroing the chip 52 effect
     record changes nothing (negative)
   - [notes/cap-computed.md](notes/cap-computed.md) — Round 3: no stored cap found; it is most likely
     computed in the handler (negative)
   - [notes/no-miss.md](notes/no-miss.md) — Round 3: five battle variants and no miss event (P2 blocker)
   - [notes/dead-chip.md](notes/dead-chip.md) — Round 3: a dead chip behaves like a zero-damage
     chip; the HP field is not read
   - [notes/blank-slot.md](notes/blank-slot.md) — Round 3: blanking the no-data chip record changes
     nothing (negative; the empty-slot rule stays open)
   - [notes/ap-quantize.md](notes/ap-quantize.md) — Round 3: AP is rounded down to a multiple of 10
     before the multiplier; this answers the 300 step
   - [notes/hp-bound.md](notes/hp-bound.md) — Round 3: the damage cap is the remaining HP, not a
     per-chip constant (correction)
   - [notes/hp-bound-lowered.md](notes/hp-bound-lowered.md) — Round 3: lowering the HP confirms the
     bound follows the HP
   - [notes/multihit.md](notes/multihit.md) — Round 3: the chip 52 three-hit settles in one frame
   - [notes/followup-damage.md](notes/followup-damage.md) — Round 3: the 追加30/60 text names the
     back-row chips, not this HP trace
   - [notes/ap-quantize-predict.md](notes/ap-quantize-predict.md) — Round 3: a blind prediction test
     of the damage formula (8 of 8)
   - [notes/route-map.md](notes/route-map.md) — Round 3: WITHDRAWN — the deck record is not what the
     fight reads
   - [notes/deck-not-read.md](notes/deck-not-read.md) — Round 3: patching the deck record in RAM
     leaves the fight unchanged (correction)
   - [notes/live-words.md](notes/live-words.md) — Round 3: two live RAM words at 0x0200B854 and
     0x0200B85C; they are battle state, not chip fields
   - [notes/ram-chip-table.md](notes/ram-chip-table.md) — Round 3: the battle reads a chip table in
     RAM at 0x0200B84A (partly corrected)
   - [notes/ram-live-chip.md](notes/ram-live-chip.md) — Round 3: the +0x30 row passes both tests
     (corrected by ram-restore.md)
   - [notes/ram-restore.md](notes/ram-restore.md) — Round 3: four live rows, not one (correction)
   - [notes/ram-live-map.md](notes/ram-live-map.md) — Round 3: the full live-row map (8 live, 6 inert)
   - [notes/row-marker.md](notes/row-marker.md) — Round 3: no byte in a row decides whether it is live
   - [notes/probe-fields.md](notes/probe-fields.md) — Round 3: the live set depends on which field you
     probe (AP and SP disagree on one row)
   - [notes/sp-tie-second.md](notes/sp-tie-second.md) — Round 3: a second sample that equal SP does not
     reorder
   - [notes/sp-threshold.md](notes/sp-threshold.md) — Round 3: the chip SP has a threshold at 131; it is
     not a plain sort
   - [notes/threshold-scope.md](notes/threshold-scope.md) — Round 3: the 131 threshold is not global, and
     row 11 is not a chip record
   - [notes/timeline-shift.md](notes/timeline-shift.md) — Round 3: a timeline shift marks a state field,
     not a chip record
   - [notes/kind-ignored.md](notes/kind-ignored.md) — Round 3: the kind word of a RAM chip copy is
     ignored, so no break-chip test can be built this way
   - [notes/threshold-fixed.md](notes/threshold-fixed.md) — Round 3: the 131 SP edge does not move with
     the other chip
   - [notes/sp-bands.md](notes/sp-bands.md) — Round 3: the chip SP selects one of four bands (refines
     the 131 threshold)
   - [notes/bands-per-chip.md](notes/bands-per-chip.md) — Round 3: the band structure is per chip
   - [notes/edge-vs-navi.md](notes/edge-vs-navi.md) — Round 3: the 131 edge does not depend on the navi
     SP either
   - [notes/band-vs-ap.md](notes/band-vs-ap.md) — Round 3: the SP bands do not depend on AP
   - [notes/band-turn.md](notes/band-turn.md) — Round 3: the SP band takes effect from turn 2, not
     turn 1
   - [notes/sp-latch.md](notes/sp-latch.md) — Round 3: the SP value is latched at the battle start
   - [notes/slot-in-order.md](notes/slot-in-order.md) — Round 3: slot-in changes the order, and the
     press timing decides whether it does
   - [notes/attribute-absent.md](notes/attribute-absent.md) — Round 3: the attribute nibble changes
     nothing on either the ROM or the RAM side
   - [notes/defender-element.md](notes/defender-element.md) — Round 3: the defender element changes
     nothing either, so the element question is closed for this pair
   - [notes/pred-chip68.md](notes/pred-chip68.md) — Round 3: the quantised damage formula holds for
     chip 68 as well
   - [notes/heal-ap.md](notes/heal-ap.md) — Round 3: the heal amount is the AP of the heal chip
     (correction to heal-fixed.md)
   - [notes/heal-raw.md](notes/heal-raw.md) — Round 3: the heal is the raw AP, with no floor
   - [notes/row14-state.md](notes/row14-state.md) — Round 3: row 14 does not behave like a damage chip
   - [notes/heal-names.md](notes/heal-names.md) — Round 3: the heal chip name carries its AP value
   - [notes/heal-band.md](notes/heal-band.md) — Round 3: the heal chip has its own SP band boundary at
     160
   - [notes/max-hp-search.md](notes/max-hp-search.md) — Round 3: no max HP field found; the HP clamp
     happens at a damage event (negative)
   - [notes/max-hp-search2.md](notes/max-hp-search2.md) — Round 3: the other five candidates fail too;
     the clamp sets HP to 500
   - [notes/left-hp-bound.md](notes/left-hp-bound.md) — Round 3: the HP bound also holds on the player
     HP side
   - [notes/turn3-rows.md](notes/turn3-rows.md) — Round 3: the per-turn event map (corrected: row 1 owns
     press 48, row 4 is a state row)
   - [notes/attribution-status.md](notes/attribution-status.md) — Round 3: which events have an owner and
     which four do not
   - [notes/task-chips-text.md](notes/task-chips-text.md) — Round 3: the numbers in the five task-chip
     descriptions equal their AP
   - [notes/hitrate-dist.md](notes/hitrate-dist.md) — Round 3: the hit-rate letter distribution over the
     239 chip text lines
   - [notes/rom-vs-ram-path.md](notes/rom-vs-ram-path.md) — Round 3: the ROM patch and the RAM patch hit
     different events
   - [notes/row1-press48.md](notes/row1-press48.md) — Round 3: RAM row 1 owns press 48 and uses the x3
     rule
   - [notes/mult-per-row.md](notes/mult-per-row.md) — Round 3: the multiplier is per row (x1, x1, x3), and
     row 4 is a state row
   - [notes/two-records.md](notes/two-records.md) — Round 3: the ROM record and the RAM row of chip 52 are
     independent
   - [notes/dual-record-scope.md](notes/dual-record-scope.md) — Round 3: only chips 52 and 68 have two live
     records; chip 4 has one
   - [notes/row-classes.md](notes/row-classes.md) — Round 3: the full classification of the 16 RAM rows
     (five damage rows, three state rows)
   - [notes/state-sequence.md](notes/state-sequence.md) — Round 3: the state word sequence of the baseline
     fight (28 changes, 7 words)
   - [notes/chip4-press151.md](notes/chip4-press151.md) — Round 3: chip 4 owns press 151 with the x1 rule
   - [notes/row4-press70.md](notes/row4-press70.md) — Round 3: RAM row 4 owns press 70 with the x1 rule
     (corrects the state-row reading)
   - [notes/state-rows-check.md](notes/state-rows-check.md) — Round 3: rows 11, 12 and 14 stay in the state
     group
   - [notes/state-rows-speed.md](notes/state-rows-speed.md) — Round 3: the state rows carry speed in SP, not
     damage in AP
   - [notes/damage-row-sp.md](notes/damage-row-sp.md) — Round 3: a damage row reads both AP and SP
     (corrects the one-field reading)
   - [notes/row2-sp.md](notes/row2-sp.md) — Round 3: row 2 reads its SP too; the HP bound hid it
   - [notes/band-edge-recheck.md](notes/band-edge-recheck.md) — Round 3: the chip 52 SP edge at 131
     survives a longer fight
   - [notes/sp-edges-more.md](notes/sp-edges-more.md) — Round 3: the SP edges of rows 0, 4 and 13 in a
     longer fight
   - [notes/edge-vs-hp.md](notes/edge-vs-hp.md) — Round 3: the chip 52 SP edge does not depend on the
     opponent HP
   - [notes/ram-reload.md](notes/ram-reload.md) — Round 3: the RAM rows reload from the ROM record at a
     turn start
   - [notes/rewrite-per-turn.md](notes/rewrite-per-turn.md) — Round 3: rewriting before each turn reaches
     the turn 2 event
   - [notes/turn3-write.md](notes/turn3-write.md) — Round 3: rows 0 and 2 keep a single write (the reload
     is per row)
   - [notes/row4-13-reload.md](notes/row4-13-reload.md) — Round 3: rows 4 and 13 reload at a turn start
   - [notes/method.md](notes/method.md) — Round 3: the six method rules and the wrong reading behind each
   - [notes/heal-recheck.md](notes/heal-recheck.md) — Round 3: the heal tracks the written AP (recheck after
     the reload work)
   - [notes/ap-vs-sp-edge.md](notes/ap-vs-sp-edge.md) — Round 3: the SP edge does not move with the row AP
   - [notes/heal-once.md](notes/heal-once.md) — Round 3: the heal fires once per fight
   - [notes/sp-edge-map.md](notes/sp-edge-map.md) — Round 3: the SP edge map for this fight (131, 160, and
     three rows without an edge)
   - [notes/multihit-partial.md](notes/multihit-partial.md) — Round 3: the last hit equals the HP before it
     (corrects an earlier partial-hit reading)
   - [notes/multihit-hp-bound.md](notes/multihit-hp-bound.md) — Round 3: the fine sweep behind that
     correction
   - [notes/heal-ceiling.md](notes/heal-ceiling.md) — Round 3: the heal is capped by the HP ceiling
   - [notes/ceiling-probe.md](notes/ceiling-probe.md) — Round 3: the ceiling stays at 500 through the max
     HP candidates (negative)
   - [notes/no-miss-repeat.md](notes/no-miss-repeat.md) — Round 3: twelve repeats give one value and no miss
   - [notes/table-extra.md](notes/table-extra.md) — Round 3: the 12-byte table extends past row 15, and
     the next live record is a state row
   - [notes/table-end.md](notes/table-end.md) — Round 3: the chip rows end at index 20; a pointer table
     follows
   - [notes/row20-match.md](notes/row20-match.md) — Round 3: a three-field match does not prove the row
     owner (negative)
   - [notes/row-hp-field.md](notes/row-hp-field.md) — Round 3: the row HP field is a survival value, not
     damage
   - [notes/hp-edge-rows.md](notes/hp-edge-rows.md) — Round 3: the HP survival edge is per row
   - [notes/hp-ignored.md](notes/hp-ignored.md) — Round 3: rows 0 and 2 ignore the HP field
   - [notes/w6-word.md](notes/w6-word.md) — Round 3: the w6 word is live on row 0 but not on row 2
   - [notes/regression.md](notes/regression.md) — Round 3: the regression baseline (17 changes, end HP
     320 / 0)
   - [notes/dead-row.md](notes/dead-row.md) — Round 3: a dead row does not fire, whatever its AP
   - [notes/blank-row.md](notes/blank-row.md) — Round 3: a dead row and a blanked row agree on two rows
     of three
   - [notes/w10-word.md](notes/w10-word.md) — Round 3: the row 13 difference comes from the word at +0x0A
   - [notes/w10-rows.md](notes/w10-rows.md) — Round 3: the +0x0A word matters on three of five damage
     rows
   - [notes/navi-hp-ceiling.md](notes/navi-hp-ceiling.md) — Round 3: the navi HP field does not set the
     ceiling (negative)
   - [notes/row-independence.md](notes/row-independence.md) — Round 3: each damage row acts on its own
   - [notes/effect-offsets.md](notes/effect-offsets.md) — Round 3: the effect records hold offsets, not
     effect ids
   - [notes/extra-attack.md](notes/extra-attack.md) — Round 3: the extra-attack chip gives one hit in this
     fight
   - [notes/inert-high-ap.md](notes/inert-high-ap.md) — Round 3: the seven inert rows stay inert at a high
     AP
   - [notes/navi-ap.md](notes/navi-ap.md) — Round 3: the navi chip 200 AP drives the press 230 hit
   - [notes/navi-sp-band.md](notes/navi-sp-band.md) — Round 3: the navi SP selects a band too
   - [notes/navi-hp-band.md](notes/navi-hp-band.md) — Round 3: the navi HP field selects timing bands
   - [notes/w6-rows.md](notes/w6-rows.md) — Round 3: the w6 word is live on four of five damage rows
   - [notes/w10-all-rows.md](notes/w10-all-rows.md) — Round 3: the +0x0A word also matters on rows 9,
     10 and 11
   - [notes/w6-all-rows.md](notes/w6-all-rows.md) — Round 3: the w6 word also matters on rows 11, 12
     and 14
   - [notes/hp-all-rows.md](notes/hp-all-rows.md) — Round 3: the HP field also acts on state rows 11, 12
     and 14
   - [notes/sp-all-rows.md](notes/sp-all-rows.md) — Round 3: SP 0 also changes state rows 11, 12 and 14
   - [notes/ap-all-rows.md](notes/ap-all-rows.md) — Round 3: AP 0 also changes state rows 11, 12 and 14
   - [notes/field-response-map.md](notes/field-response-map.md) — Round 3: which rows each field
     changes, 16-row sweep map
   - [notes/state-row-sp-band.md](notes/state-row-sp-band.md) — Round 3: state row 11 has its own SP
     bands
   - [notes/state-row-sp-band-2.md](notes/state-row-sp-band-2.md) — Round 3: state rows 12 and 14 have
     their own SP bands too
   - [notes/state-row-11-hp-band.md](notes/state-row-11-hp-band.md) — Round 3: state row 11 HP also
     selects bands
   - [notes/state-row-hp-bands-2.md](notes/state-row-hp-bands-2.md) — Round 3: state rows 12 and 14 HP
     also select bands
   - [notes/natural-entry.md](notes/natural-entry.md) — Round 4: the natural path from the chip folder
     into battle, and the difference from the forced 469C write
   - [notes/record-table-alignment.md](notes/record-table-alignment.md) — Round 4: the record table
     starts at 0x0200B83C, and the deck slot to record map
   - [notes/turn1-actions.md](notes/turn1-actions.md) — Round 4: the seven turn-1 events, the
     screen-named chip, the record owner and the actor order
   - [notes/round4-samples.md](notes/round4-samples.md) — Round 4: the machine-readable sample
     file samples/round4/samples.json (baseline and three deck variants)
   - [notes/program-deck-grid.md](notes/program-deck-grid.md) — Round 4: the Program Deck grid
     hypothesis from a public description (three columns 2/3/4, one path per turn)
   - [notes/round4-blind.md](notes/round4-blind.md) — Round 4: one held-out deck (slot 2/4 swap)
     prediction 17/17, first divergence none
   - [notes/round5-slot-selection-probe.md](notes/round5-slot-selection-probe.md) — Round 5:
     turn-1 selection is by slot position (1, 3, 6), not chip; pre-battle wait no effect
   - [notes/round5-selected-record-lists.md](notes/round5-selected-record-lists.md) — Round 5:
     the selected-record pointer lists at 0x0200B96C (3) and 0x0200B984 (4) and their turn changes
   - [notes/round5-determinism-control.md](notes/round5-determinism-control.md) — Round 5: the
     determinism control groups (repeat, wait, L press, deck slot change) and 0x02004828
   - [notes/round5-samples.md](notes/round5-samples.md) — Round 5: the exegp-round5-sample-v1 file
     samples/round5/samples.json (R5-S01 with the three turn selections)
   - [notes/round5-turn2-ap.md](notes/round5-turn2-ap.md) — Single-record damage tests for seven turn-2 hits, including record 21 outside the selected list.
   - [notes/round5-p1-leftover-events.md](notes/round5-p1-leftover-events.md) — Round 5: press 230
     is the chip 200 AP attack; press 101 is not (separate)
   - [notes/round6-record21-slotin.md](notes/round6-record21-slotin.md) — Round 6: record 21 is an
     opponent Slot-In MiniBomb inserted at press 256 (R スロットインエントリー!!)
   - [notes/round6-path-candidates.md](notes/round6-path-candidates.md) — Round 6: the slot arrays
     hold only 1-3-6 / 1-3-7 (t1) and 2-4-8 / 2-4-7 (t3); four candidate paths unseen
   - [notes/round6-selection-rule.md](notes/round6-selection-rule.md) — Round 6: the slot
     selection rule (0x08028F44 + generator 0x0803FDC8, state 0x020070F8, 3 bits fill the grid)
   - [notes/round6-selection-vectors.md](notes/round6-selection-vectors.md) — Round 6: the three
     verified state -> path test vectors and the generator call counts
   - [notes/round6-samples.md](notes/round6-samples.md) — Round 6: the exegp-round6-sample-v1 file
     samples/round6/samples.json (R6-S01 with selection_state and executed_records)
   - [notes/round6-sp-schedule.md](notes/round6-sp-schedule.md) — Round 6: all three turns are
     non-increasing in SP; ties unresolved; charge shot position differs
   - [notes/round6-blind-selection.md](notes/round6-blind-selection.md) — Round 6: selection-rule
     blind check on the R4-S02 deck: predicted 1-3-6, observed 1-3-6 (1/1)
   - [notes/round7-live-initiative.md](notes/round7-live-initiative.md) — corrected element priority
     and live tie sampling with independent counterexamples
   - [notes/round7-sp-scheduler.md](notes/round7-sp-scheduler.md) — historical R7 pairing model
     and superseded priority and tie hypotheses
   - [notes/round7-sp-bands.md](notes/round7-sp-bands.md) — Round 7: the chip 52 SP boundary moves
     with opponent record 14 SP; no fixed speed tiers
   - [notes/round7-blind.md](notes/round7-blind.md) — Round 7: held-out legal slot swaps R7-BL01
     and R7-BL02, predictions, hit counts and first divergences
   - [notes/round7-samples.md](notes/round7-samples.md) — Round 7: the exegp-round7-sample-v1 file
     samples/round7/samples.json and the offline checker
   - [notes/round11-fields.md](notes/round11-fields.md) — field programs and attacks blocked on holes
   - [notes/round10-stage.md](notes/round10-stage.md) — accuracy, defending stats and damage bonuses
   - [notes/round9-action-effects.md](notes/round9-action-effects.md) — chip 30/31 targeting,
     hit checks, chip 68 draw threshold and mid-turn destruction
   - [notes/round8-chip68-side.md](notes/round8-chip68-side.md) — R8 follow-up on opponent
     chip 68, variable draws and continuous tie checks
   - [notes/round8-live-initiative.md](notes/round8-live-initiative.md) — Round 8: element priority,
     live-word tie, action draw model, navi records -1 and 11, continuous pair prediction
   - [notes/round8-traces.md](notes/round8-traces.md) — Round 8: per-frame action tables, generator
     call counts, rechecks BL02/U01/B03 and the local reproduction recipe
   - [notes/round8-samples.md](notes/round8-samples.md) — Round 8: the exegp-round8-sample-v1 file
     samples/round8/samples.json and the two-layer offline checker
   - [notes/battle-sfx.md](notes/battle-sfx.md) — The battle SFX sound-id search: a negative scan
   - [notes/battle-stage.md](notes/battle-stage.md) — The battle stage record at `0x0200B810`: 12 literals,
     a 5 entry state table at `0x082A8394`, and the fields beside them
   - [notes/damage-and-status.md](notes/damage-and-status.md) — The core battle record's timer at `+0xA2`
     (300 at setup, minus one per call) and the counter at `+0x22`
   - [notes/link-battle.md](notes/link-battle.md) — The link battle: the serial port setup at `0x08001BE4`
     and the busy poll at `0x08001C04`
   - [notes/asset-records.md](notes/asset-records.md) — The 200 records of the `0x0805` asset block: 49
     u16 index lists and 151 single values
   - [notes/text-render.md](notes/text-render.md) — How a text id selects a string: a one byte id scaled
     by four into the two parallel tables, and the staging buffer `0x03002420`
   - [notes/font-atlas.md](notes/font-atlas.md) — The 51 records at `0x08708280` are a text font: a four
     byte header with a column span, then a bitmap of 2 to 13 rows
   - [notes/text-tail.md](notes/text-tail.md) — What follows the encoding lists: 64 bytes of padding,
     then a 120-byte block at `0x08709F80` holding 29 ascending record offsets
   - [notes/objects.md](notes/objects.md) — The battle-object framework: the 8-by-3 vtable `0x081CC47C`, the
     kind remap table `0x081CC438`, and the object state `0x02003670`
   - [notes/battle-backgrounds.md](notes/battle-backgrounds.md) — Battle backgrounds, animation timing, BG2 layout, and M4A music tables (`A89J`)

## Regenerating the tables

`python3 scripts/exegp_rommap.py` asserts what rom-map.md says of the ROM and writes it; `--check` runs the
assertions alone. `python3 scripts/exegp_objects.py` does the same for notes/objects.md, and
`python3 scripts/exegp_tasks.py` for notes/tasks.md, and `python3 scripts/exegp_scene.py` for notes/scene.md, and `python3 scripts/exegp_dispatch.py` for
notes/dispatch.md, `python3 scripts/exegp_text.py` for notes/text.md, `python3 scripts/exegp_texttables.py` for
notes/text-tables.md, `python3 scripts/exegp_groups.py` for notes/text-groups.md, `python3 scripts/exegp_resources.py` for
notes/resources.md, `python3 scripts/exegp_textids.py` for notes/text-ids.md, `python3 scripts/exegp_chipsearch.py` for
notes/chip-search.md, `python3 scripts/exegp_tracing.py` for notes/tracing.md, `python3 scripts/exegp_gdb.py` for
notes/gdb-stub.md, `python3 scripts/exegp_drive.py` for notes/drive-log.md, `python3 scripts/exegp_state4.py` for
notes/state4.md, `python3 scripts/exegp_transitions.py` for notes/transitions.md, `python3 scripts/exegp_gate.py` for
notes/gate.md, `python3 scripts/exegp_watch.py` for notes/watchpoints.md, `python3 scripts/exegp_sfx.py` for notes/sfx.md, `python3 scripts/exegp_textuse.py` for notes/text-use.md, `python3 scripts/exegp_exclude.py` for
notes/exclusions.md, `python3 scripts/exegp_curve.py` for notes/curve.md, `python3 scripts/exegp_tiles.py` for notes/tile-map.md, `python3 scripts/exegp_samples.py` for
notes/sample-bank.md, `python3 scripts/exegp_alphabet.py` for notes/alphabet.md, `python3 scripts/exegp_chunks.py` for
notes/chunk-directory.md, `python3 scripts/exegp_state6.py` for notes/state6.md, `python3 scripts/exegp_savefile.py` for
notes/savefile.md, `python3 scripts/exegp_textcalls.py` for notes/text-calls.md, `python3 scripts/exegp_e1e.py` for
notes/e1e-table.md, `python3 scripts/exegp_cards.py` for notes/cards.md, `python3 scripts/exegp_archive.py` for
notes/text-archive.md, `python3 scripts/exegp_names.py` for notes/names.md, `python3 scripts/exegp_chipdescs.py` for
notes/chip-descriptions.md, `python3 scripts/exegp_chipdata.py` for notes/chip-data.md,
`python3 scripts/exegp_chipfield.py` for notes/chip-field-semantics.md,
`python3 scripts/exegp_chiprecords.py` for notes/chip-records.md,
`python3 scripts/exegp_chipfxdata.py` for notes/chip-effect-table.md,
`python3 scripts/exegp_deck.py` for notes/program-deck.md,
`python3 scripts/exegp_chipfx.py --check` for notes/chip-effects.md,
`python3 scripts/exegp_battle.py` for notes/battle-state.md,
`python3 scripts/exegp_battleloop.py` for notes/battle-loop.md,
`python3 scripts/exegp_dyn.py --check` for notes/dynamic-validation.md,
`python3 scripts/exegp_flow.py` for notes/battle-flow.md,
`python3 scripts/exegp_battle_struct.py` for notes/battle-structures.md,
`python3 scripts/exegp_turn.py` for notes/turn-resolution.md,
`python3 scripts/exegp_damage_formula.py` for notes/damage-formula.md,
`python3 scripts/exegp_battle_rng.py` for notes/battle-rng.md,
`python3 scripts/exegp_slotin.py` for notes/slot-in.md,
`python3 scripts/exegp_battle_hud.py` for notes/battle-hud.md,
`python3 scripts/exegp_battle_animation.py` for notes/battle-animation.md,
`python3 scripts/exegp_effect_dispatch.py` for notes/effect-dispatch.md,
`python3 scripts/exegp_effect_catalog.py` for notes/effect-handler-catalog.md,
`python3 scripts/exegp_accuracy_evasion.py` for notes/accuracy-evasion.md,
`python3 scripts/exegp_deck_legality.py` for notes/deck-legality.md,
`python3 scripts/exegp_element_rules.py` for notes/element-rules.md,
`python3 scripts/exegp_status_effects.py` for notes/status-effects.md,
`python3 scripts/exegp_chip_durability.py` for notes/chip-durability.md,
`python3 scripts/exegp_navi_abilities.py` for notes/navi-abilities.md,
`python3 scripts/exegp_route_selection.py` for notes/route-selection.md,
`python3 scripts/exegp_battle_end.py` for notes/battle-end.md,
`python3 scripts/exegp_battle_core_record.py` for notes/battle-core-record.md,
`python3 scripts/exegp_field_crosscheck.py` for notes/field-crosscheck.md,
`python3 scripts/exegp_ap_causal.py` for notes/ap-causal.md,
`python3 scripts/exegp_sp_order.py` for notes/sp-order.md,
`python3 scripts/exegp_ap_linear.py` for notes/ap-linear.md,
`python3 scripts/exegp_hit_multiplier.py` for notes/hit-multiplier.md,
`python3 scripts/exegp_event_messages.py` for notes/event-messages.md,
`python3 scripts/exegp_hitrate_field.py` for notes/hitrate-field.md,
`python3 scripts/exegp_hitrate_table20.py` for notes/hitrate-table20.md,
`python3 scripts/exegp_hitrate_text.py` for notes/hitrate-text.md,
`python3 scripts/exegp_battle_determinism.py` for notes/battle-determinism.md,
`python3 scripts/exegp_chip_usage.py` for notes/chip-usage.md,
`python3 scripts/exegp_sp_tie_slotin.py` for notes/sp-tie-slotin.md,
`python3 scripts/exegp_effect_classes.py` for notes/effect-classes.md,
`python3 scripts/exegp_chip4_linear.py` for notes/chip4-linear.md,
`python3 scripts/exegp_opponent_swap.py` for notes/opponent-swap.md,
`python3 scripts/exegp_chip68_linear.py` for notes/chip68-linear.md,
`python3 scripts/exegp_heal_fixed.py` for notes/heal-fixed.md,
`python3 scripts/exegp_rom_probe_note.py` for notes/rom-probe.md (the tool itself is `scripts/exegp_rom_probe.py`),
`python3 scripts/exegp_regions.py` for regions.md,
`python3 scripts/exegp_usage_repeat.py` for notes/usage-repeat.md,
`python3 scripts/exegp_rebuild.py` for notes/experiment-rebuild.md,
`python3 scripts/exegp_navi_sp.py` for notes/navi-sp.md,
`python3 scripts/exegp_chip_hp.py` for notes/chip-hp.md,
`python3 scripts/exegp_damage_cap.py` for notes/damage-cap.md,
`python3 scripts/exegp_cap_edge.py` for notes/cap-edge.md,
`python3 scripts/exegp_step300.py` for notes/step300.md,
`python3 scripts/exegp_cap_hp.py` for notes/cap-vs-navi-hp.md,
`python3 scripts/exegp_cap_perchip.py` for notes/cap-per-chip.md,
`python3 scripts/exegp_cap_source.py` for notes/cap-source.md,
`python3 scripts/exegp_cap_table20.py` for notes/cap-table20.md,
`python3 scripts/exegp_effect_records.py` for notes/effect-record-index.md,
`python3 scripts/exegp_effect_unused.py` for notes/effect-record-unused.md,
`python3 scripts/exegp_cap_computed.py` for notes/cap-computed.md,
`python3 scripts/exegp_no_miss.py` for notes/no-miss.md,
`python3 scripts/exegp_dead_chip.py` for notes/dead-chip.md,
`python3 scripts/exegp_blank_slot.py` for notes/blank-slot.md,
`python3 scripts/exegp_ap_quantize.py` for notes/ap-quantize.md,
`python3 scripts/exegp_hp_bound.py` for notes/hp-bound.md,
`python3 scripts/exegp_hp_bound2.py` for notes/hp-bound-lowered.md,
`python3 scripts/exegp_multihit.py` for notes/multihit.md,
`python3 scripts/exegp_followup.py` for notes/followup-damage.md,
`python3 scripts/exegp_ap_predict.py` for notes/ap-quantize-predict.md,
`python3 scripts/exegp_route_map.py` for notes/route-map.md,
`python3 scripts/exegp_deck_unused.py` for notes/deck-not-read.md,
`python3 scripts/exegp_live_words.py` for notes/live-words.md,
`python3 scripts/exegp_ram_chips.py` for notes/ram-chip-table.md,
`python3 scripts/exegp_ram_live.py` for notes/ram-live-chip.md,
`python3 scripts/exegp_ram_restore.py` for notes/ram-restore.md,
`python3 scripts/exegp_ram_map.py` for notes/ram-live-map.md,
`python3 scripts/exegp_row_marker.py` for notes/row-marker.md,
`python3 scripts/exegp_probe_fields.py` for notes/probe-fields.md,
`python3 scripts/exegp_sp_tie2.py` for notes/sp-tie-second.md,
`python3 scripts/exegp_sp_threshold.py` for notes/sp-threshold.md,
`python3 scripts/exegp_threshold_scope.py` for notes/threshold-scope.md,
`python3 scripts/exegp_timeline_shift.py` for notes/timeline-shift.md,
`python3 scripts/exegp_kind_ignored.py` for notes/kind-ignored.md,
`python3 scripts/exegp_threshold_fixed.py` for notes/threshold-fixed.md,
`python3 scripts/exegp_sp_bands.py` for notes/sp-bands.md,
`python3 scripts/exegp_bands_per_chip.py` for notes/bands-per-chip.md,
`python3 scripts/exegp_edge_vs_navi.py` for notes/edge-vs-navi.md,
`python3 scripts/exegp_band_vs_ap.py` for notes/band-vs-ap.md,
`python3 scripts/exegp_band_turn.py` for notes/band-turn.md,
`python3 scripts/exegp_sp_latch.py` for notes/sp-latch.md,
`python3 scripts/exegp_slotin_order.py` for notes/slot-in-order.md,
`python3 scripts/exegp_attribute_absent.py` for notes/attribute-absent.md,
`python3 scripts/exegp_defender_element.py` for notes/defender-element.md,
`python3 scripts/exegp_pred68.py` for notes/pred-chip68.md,
`python3 scripts/exegp_heal_ap.py` for notes/heal-ap.md,
`python3 scripts/exegp_heal_raw.py` for notes/heal-raw.md,
`python3 scripts/exegp_row14_state.py` for notes/row14-state.md,
`python3 scripts/exegp_heal_names.py` for notes/heal-names.md,
`python3 scripts/exegp_heal_band.py` for notes/heal-band.md,
`python3 scripts/exegp_max_hp_search.py` for notes/max-hp-search.md,
`python3 scripts/exegp_max_hp_search2.py` for notes/max-hp-search2.md,
`python3 scripts/exegp_left_hp_bound.py` for notes/left-hp-bound.md,
`python3 scripts/exegp_turn3_rows.py` for notes/turn3-rows.md,
`python3 scripts/exegp_attribution_status.py` for notes/attribution-status.md,
`python3 scripts/exegp_task_chips_text.py` for notes/task-chips-text.md,
`python3 scripts/exegp_hitrate_dist.py` for notes/hitrate-dist.md,
`python3 scripts/exegp_rom_vs_ram.py` for notes/rom-vs-ram-path.md,
`python3 scripts/exegp_row1_press48.py` for notes/row1-press48.md,
`python3 scripts/exegp_mult_per_row.py` for notes/mult-per-row.md,
`python3 scripts/exegp_two_records.py` for notes/two-records.md,
`python3 scripts/exegp_dual_record_scope.py` for notes/dual-record-scope.md,
`python3 scripts/exegp_row_classes.py` for notes/row-classes.md,
`python3 scripts/exegp_state_sequence.py` for notes/state-sequence.md,
`python3 scripts/exegp_chip4_press151.py` for notes/chip4-press151.md,
`python3 scripts/exegp_row4_press70.py` for notes/row4-press70.md,
`python3 scripts/exegp_state_rows_check.py` for notes/state-rows-check.md,
`python3 scripts/exegp_state_rows_speed.py` for notes/state-rows-speed.md,
`python3 scripts/exegp_damage_row_sp.py` for notes/damage-row-sp.md,
`python3 scripts/exegp_row2_sp.py` for notes/row2-sp.md,
`python3 scripts/exegp_band_edge_recheck.py` for notes/band-edge-recheck.md,
`python3 scripts/exegp_sp_edges_more.py` for notes/sp-edges-more.md,
`python3 scripts/exegp_edge_vs_hp.py` for notes/edge-vs-hp.md,
`python3 scripts/exegp_ram_reload.py` for notes/ram-reload.md,
`python3 scripts/exegp_rewrite_per_turn.py` for notes/rewrite-per-turn.md,
`python3 scripts/exegp_turn3_write.py` for notes/turn3-write.md,
`python3 scripts/exegp_row4_13_reload.py` for notes/row4-13-reload.md,
`python3 scripts/exegp_method.py` for notes/method.md,
`python3 scripts/exegp_heal_recheck.py` for notes/heal-recheck.md,
`python3 scripts/exegp_ap_vs_sp_edge.py` for notes/ap-vs-sp-edge.md,
`python3 scripts/exegp_heal_once.py` for notes/heal-once.md,
`python3 scripts/exegp_sp_edge_map.py` for notes/sp-edge-map.md,
`python3 scripts/exegp_multihit_partial.py` for notes/multihit-partial.md,
`python3 scripts/exegp_multihit_hp_bound.py` for notes/multihit-hp-bound.md,
`python3 scripts/exegp_heal_ceiling.py` for notes/heal-ceiling.md,
`python3 scripts/exegp_ceiling_probe.py` for notes/ceiling-probe.md,
`python3 scripts/exegp_no_miss_repeat.py` for notes/no-miss-repeat.md,
`python3 scripts/exegp_table_extra.py` for notes/table-extra.md,
`python3 scripts/exegp_table_end.py` for notes/table-end.md,
`python3 scripts/exegp_row20_match.py` for notes/row20-match.md,
`python3 scripts/exegp_row_hp_field.py` for notes/row-hp-field.md,
`python3 scripts/exegp_hp_edge_rows.py` for notes/hp-edge-rows.md,
`python3 scripts/exegp_hp_ignored.py` for notes/hp-ignored.md,
`python3 scripts/exegp_w6_word.py` for notes/w6-word.md,
`python3 scripts/exegp_regression.py` for notes/regression.md,
`python3 scripts/exegp_dead_row.py` for notes/dead-row.md,
`python3 scripts/exegp_blank_row.py` for notes/blank-row.md,
`python3 scripts/exegp_w10_word.py` for notes/w10-word.md,
`python3 scripts/exegp_w10_rows.py` for notes/w10-rows.md,
`python3 scripts/exegp_navi_hp_ceiling.py` for notes/navi-hp-ceiling.md,
`python3 scripts/exegp_row_independence.py` for notes/row-independence.md,
`python3 scripts/exegp_effect_offsets.py` for notes/effect-offsets.md,
`python3 scripts/exegp_extra_attack.py` for notes/extra-attack.md,
`python3 scripts/exegp_inert_high_ap.py` for notes/inert-high-ap.md,
`python3 scripts/exegp_navi_ap.py` for notes/navi-ap.md,
`python3 scripts/exegp_navi_sp_band.py` for notes/navi-sp-band.md,
`python3 scripts/exegp_navi_hp_band.py` for notes/navi-hp-band.md,
`python3 scripts/exegp_w6_rows.py` for notes/w6-rows.md,
`python3 scripts/exegp_w10_all_rows.py` for notes/w10-all-rows.md,
`python3 scripts/exegp_w6_all_rows.py` for notes/w6-all-rows.md,
`python3 scripts/exegp_hp_all_rows.py` for notes/hp-all-rows.md,
`python3 scripts/exegp_sp_all_rows.py` for notes/sp-all-rows.md,
`python3 scripts/exegp_ap_all_rows.py` for notes/ap-all-rows.md,
`python3 scripts/exegp_field_response_map.py` for notes/field-response-map.md,
`python3 scripts/exegp_state_row_sp_band.py` for notes/state-row-sp-band.md,
`python3 scripts/exegp_state_row_sp_band2.py` for notes/state-row-sp-band-2.md,
`python3 scripts/exegp_state_row_hp_band.py` for notes/state-row-11-hp-band.md,
`python3 scripts/exegp_state_row_hp_band2.py` for notes/state-row-hp-bands-2.md,
`python3 scripts/exegp_round3.py` for ROUND3-PROGRESS.md,
`python3 scripts/exegp_round3_acceptance.py` for ROUND3-ACCEPTANCE.md,
`python3 scripts/exegp_round3_final_report.py` for ROUND3-FINAL-REPORT.md,
`python3 scripts/exegp_round4_acceptance.py` for ROUND4-ACCEPTANCE.md,
`python3 scripts/exegp_round5_acceptance.py` for ROUND5-ACCEPTANCE.md,
`python3 scripts/exegp_round7_check.py` checks samples/round7/samples.json (use `--tamper-test` for the tamper check),
`python3 scripts/exegp_round8_check.py` checks samples/round8/samples.json (use `--tamper-test` for the tamper check),
`python3 scripts/exegp_round9_check.py` checks samples/round9/samples.json (also supports `--tamper-test`),
`python3 scripts/exegp_round10_check.py` checks the R9 stage-2 subset and R10 (also supports `--tamper-test`),
`python3 scripts/exegp_round11_check.py` checks the R11 field trials (also supports `--tamper-test`),
`python3 scripts/exegp_round12_check.py` checks field-phase HP (also supports `--tamper-test`),
`python3 scripts/exegp_natural_entry.py` for notes/natural-entry.md,
`python3 scripts/exegp_record_table_alignment.py` for notes/record-table-alignment.md,
`python3 scripts/exegp_turn1_actions.py` for notes/turn1-actions.md,
`python3 scripts/exegp_r4_samples.py` for notes/round4-samples.md and samples/round4/samples.json,
`python3 scripts/exegp_battle_sfx.py` for notes/battle-sfx.md,
`python3 scripts/exegp_battlestage.py` for notes/battle-stage.md,
`python3 scripts/exegp_damage.py` for notes/damage-and-status.md,
`python3 scripts/exegp_link.py` for notes/link-battle.md,
`python3 scripts/exegp_assets.py` for notes/asset-records.md,
`python3 scripts/exegp_textrender.py` for notes/text-render.md,
`python3 scripts/exegp_font.py` for notes/font-atlas.md,
`python3 scripts/exegp_offsets.py` for notes/text-tail.md, and
`python3 scripts/exegp_extract.py` for extract-map.md.
`python3 scripts/exegp_tables.py --check` asserts the links between the chip tables recorded in
chips.md.
- [Full battle engine, AI Slot-In hooks, all 40 Navi OBJ sprite tables, and all 7 battle stage floor strips](notes/full-battle-engine-and-assets.md) (`A89J` / `A89E`).
- [Slot-In dialogue, cut-in motion and success versus miss sounds](notes/slot-in-presentation.md) (`A89J`).
