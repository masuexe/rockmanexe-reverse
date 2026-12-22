# A89J round 15 — opponent automatic Slot-In and R/L gates

This note records the round-15 measurements.  The inputs are in
[samples/round15/samples.json](../samples/round15/samples.json).

## 1. Reproduction of the user build

Both sides use the 200 Navi with defense 89 and HP 500.  The records, in the
order Navi, 01..09, R, L, are [200,1,0,7,0,0,19,23,0,0,0,0].  An empty slot
is the catalog 0 record (all zero).  The pre-selection word is 0xE2EA and the
field is 0.  The standard A pulse (frame 2420 + 31k) is used.  No L or R
input occurs.

The predicted checkpoints match the emulator:

| step | frame | HP | word | gauge | match |
|---:|---:|---|---|---|---|
| 5 | 4693 | 370/330 | FAA6 | 25/25 | yes |
| 9 | 6580 | 320/280 | DE81 | 35/35 | yes |
| 23 | 11363 | 170/20 | 175C | 75/75 | yes |

Step 9 is the word after the second selection.  Step 23 is the player charge
hit in turn 5.

## 2. The opponent automatic Slot-In does not trigger when R and L are empty

At step 23 the opponent gauge is 75 and the word is 175C.  The v1 rule gives
nxt(175C) % 100 = 12, so a Slot-In would be allowed.  No 05xx stage appears.
The next action is at 11911: record 11 (chip 200) takes SP 30 -> 0, the player
Navi goes 170 -> 120, the word goes 175C -> E8B0 and the gauge goes 75 -> 80.
The gauge is not reset.

The gate is the opponent R/L records (records 21 and 22).  Both are empty in
this build.  A probe from the step-23 state fills one slot:

| change | Slot-In | used record |
|---|---|---|
| none | no | - |
| opponent R 21 := chip 16 | yes at 11911, acts at 12064 | 21 |
| opponent L 22 := chip 16 | yes at 11911, acts at 12064 | 22 |
| opponent R := chip 16, L := chip 1 | yes | 21 (R first) |
| opponent R := chip 16, HP 0 | yes | none (no inserted action) |
| opponent R := chip 16, SP 0 | yes | none (no inserted action) |
| player R 9 := chip 16 | no | - |

So the automatic entry needs at least one non-empty opponent R/L record.  HP
and SP control the inserted action, not the entry.  The player R/L records do
not enable the automatic entry.

## 3. Which R/L record is used

When both opponent R and L are valid, this route uses record 21.  The R14
184 control uses record 22 while record 21 is valid with SP 40.  The choice
rule is therefore still open.  The R/L record number must not be an input to
a predictor.

### 3a. The "non-empty" test is the record tag

Probe from the step-23 state with both R and L set to valid chips:

| change | Slot-In | used record |
|---|---|---|
| none | yes | 21 |
| record 21 tag := 0 | yes | 22 (L) |
| record 21 tag := 1 | yes | 21 |
| both tags := 0 | no | - |
| both tags 0 but record 21 HP 100 | no | - |
| record 21 HP := 0 | yes | none (no inserted action) |
| record 21 SP := 0 | yes | none (no inserted action) |
| record 21 w6 := 0 or AP := 0 | yes | 21 |

So the entry gate is a non-zero **tag** (the first 16-bit word) in at least one
opponent R/L record.  HP and SP decide whether the inserted action runs; they
do not gate the entry.  The stage bytes at +0x150, +0x154, +0x164 and +0x1B0
do not change the choice in these probes; the disassembly at 0x08033D76 and
0x08033DE6 tests the nibble of [stage+0x194] and [stage+0x196] and then loads
a pointer from a slot.

### 3c. The 21 vs 22 choice is the opponent gauge

With both R and L valid, the opponent gauge (0x0200B99B) selects the record:

- gauge < 70 selects the L record (22).
- gauge >= 70 selects the R record (21).

The boundary is 69 -> 22 and 70 -> 21 on the R15 step-23 snapshot.  The same
boundary holds on the 184 pre-slot snapshot and the mirror 9740 snapshot.  It
also matches every recorded entry: baseline 10242 (gauge 70) -> 21, 184 9090
(gauge 60) -> 22, mirror 9741 (gauge 65) -> 22, R15 step 23 (gauge 75) -> 21.

The full selection is:

- If gauge >= 70 and tag(21) != 0, use record 21.
- Else if tag(22) != 0, use record 22.
- Else no entry.

A single-valid-slot probe agrees: only R valid at gauge 60 gives no entry,
only R at gauge 70/75 uses 21, and only L at gauge 60/70/75 uses 22.  The
predictor now uses this rule when slot_record is None.

### 3b. stage+0x198 changes the entry branch

The byte at stage+0x198 is 0 before the entry and is written during the entry
frame.  In the baseline entry (10242) it becomes 0x20; in the 184 entry (9090)
it becomes 0x02; the mirror entry (9741) also becomes 0x02.

If the byte is set before the entry frame on the baseline snapshot:

| +0x198 before entry | entry stage | record used |
|---:|---|---|
| 0 | 03000504 | 21 |
| 1 | 03000501 | (short branch) |
| 2 | 03000504 | 22 |
| 3 | 03000504 | not measured |

So +0x198 is part of the branch/record state, not a simple R/L selector: the
game itself writes it during the entry.  Which earlier state produces 0x20 vs
0x02 is not decoded.  The slot path bytes and the player/opponent selection
lists do not change the 21/22 choice.

## 4. Chip 38 draws

The round-14 mirror model advanced the word once for chip 38 while adding two
draws.  The probe at frame 2806 shows B957 -> E533, which is 4 draws total
(base 1 + 3).  The model now advances the word three times.  Chip 36/37 are
unchanged (B957 -> 7CCD, 3 draws).

## 5. The short branch recovery

The 03000501 short branch returns to the current turn when actions
remain.  It goes to the turn end when both navis have acted.

| route | context | chain |
|---|---|---|
| 188 @ 10640 | mid-turn, after record 13 chip 4 | 10640 03000501, word 1D58 -> 92D1, gauge 60/0; 10641 03000502; 10711 03000000; 10712 record 1 chip 52, word 92D1 -> F9A1 (1 draw), HP 320/170 -> 320/110, gauge 65/5 |
| 0x6A51 @ 9462 | after the tail pair | 9462 03000501, word 882E -> 00B8, gauge 60/0; 03000502; 9533 03000000; 9534 02000000, word 00B8 -> 7CC7 (1 draw); 9535 03000200, word 7CC7 -> 817C (8 draws); 9536 03000201 |

A failed slot check consumes no draw.  The next ordinary action draws from the
same word.  In the round-14 outcome table a row with r1 >= 50 has draws 1 and
after = v1; that single draw is the ordinary action draw.  Do not count it
twice.

## 6. A Slot-In can trigger right after a selection

The seed 0xC0DE blind test showed a Slot-In before the first action of a
turn: 10246 03000000, 10247 03000504 with word 0920 -> 995C and gauge 65 -> 0,
then the chain 03000504..03000507 and the inserted action at 10390.  The
predictor now checks the opponent gauge after a selection as well.

Two more seeds confirm it.  Seed 0x1000 has a post-selection Slot-In at 10805
(word 64111 -> 11282, stage 03000504); seed 0x1014 at 10867 (word 52128 ->
39643, stage 03000504).  Both match the prediction on all actions.

## 7. Blind openings

| seed | frozen actions | result |
|---|---:|---|
| 0x9B21 | 11 | all 11 match (the KO action has stage 04000301) |
| 0xC0DE | 15 | the frozen prediction failed at action 13 (missing post-selection Slot-In); after the fix all 15 match |
| 0x2F1B | 11 | all fields match: actor, draws, word, HP, SP, chip HP, gauge |
| 0x8D43 | 11 | action 10 chip 85 matches actor, draws, word, HP, SP, gauge; predicted chip target 15 did not change |
| 0x1000 | 15 | all 15 actions match; post-selection Slot-In at 10805 |
| 0x1014 | 18 | all 18 actions match; post-selection Slot-In at 10867 |

## 8. Chip 85 has no chip target

A controlled probe at frame 2806 gives chip 85 the same path HP configurations
as the earlier chip probes.  Chip 85 damages the opposing Navi (500 -> 380,
120 damage, 2 draws) and leaves the path HP unchanged in every case:

| path | after |
|---|---|
| [300,300,300] | [300,300,300] |
| [0,0,0] | [0,0,0] |
| [300,0,0] | [300,0,0] |
| [0,300,0] | [0,300,0] |
| [0,0,300] | [0,0,300] |
| [300,300,0] | [300,300,0] |

So chip 85 has no chip target.  The 0x8D43 blind test failed at action 10
because the model gave chip 85 a last-positive chip target.  After the fix
all 11 actions match.

## 9. Open

- The 21 vs 22 choice is the opponent gauge (3c); the non-empty test is the
  record tag (3a).
- The post-selection Slot-In is now seen on 0xC0DE, 0x1000 and 0x1014; the
  exact trigger timing is consistent with the after-selection check.
