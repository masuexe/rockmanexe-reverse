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
a pointer from a slot.  The record number is still not derived.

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

## 5. Open

- The R/L record choice rule (21 in the R15 probe, 22 in the R14 184 control).
  The non-empty test is the record tag (3a); +0x198 is part of the branch
  state (3b); the choice between two non-empty slots is open.
- The 03000501 recovery rule comparison (188 10640, 6A51 short branch).
- Two new frozen blind openings.
