# A89J round 15 — acceptance summary

Round 15 follows the opponent automatic Slot-In from the decision to the
return to a normal action.  See [round15-slot-in.md](notes/round15-slot-in.md)
and [samples/round15/samples.json](samples/round15/samples.json).

## 1. Blind checkpoints

The user build (both sides 200, defense 89, HP 500, gauge 0, records
[200,1,0,7,0,0,19,23,0,0,0,0], pre-selection word 0xE2EA, normal field) matches
the Rust prediction at step 5 (4693, HP 370/330, word FAA6), step 9 (6580,
word DE81) and step 23 (11363, HP 170/20, word 175C, gauge 75/75).

## 2. Empty R/L blocks the automatic entry

At step 23 the v1 rule would allow an entry, but both opponent R/L records
(21, 22) are empty.  No Slot-In happens.  The next action is record 11 at
11911, and the gauge is not reset.  Filling opponent R or L makes the entry
happen at 11911.  Filling player R does not.  HP 0 or SP 0 still enters but
produces no inserted action.

## 2b. The entry gate is the record tag

A probe from the step-23 state shows the entry needs a non-zero tag in at
least one opponent R/L record.  With both tags 0 the entry does not happen,
even when record 21 has HP 100.  Clearing record 21 tag alone falls back to
record 22.  HP 0 or SP 0 still enters but runs no inserted action.  The
choice between two non-empty slots (21 in this route, 22 in the R14 184
control) is still open.

## 3. Chip 38 fix

Chip 38 advances the word 3 times (4 draws total).  The mirror predictor now
matches the probe at frame 2806 (B957 -> E533).

## 3b. Short branch and draw accounting

The 03000501 short branch resumes the current turn when actions
remain (188 @ 10640 -> next action 10712) and goes to the turn end after the
tail pair (0x6A51 @ 9462 -> restore 9534 -> selection 9535).  A failed slot
check consumes no draw; the next ordinary action draws from the same word.

## 3c. Post-selection Slot-In and blind openings

Seed 0xC0DE showed a Slot-In right after a selection, before the first action
of the turn (10247 03000504).  Seeds 0x1000 and 0x1014 confirm it (10805 and
10867).  The predictor now checks after a selection.  Frozen blind results:
0x9B21 11/11 match; 0xC0DE failed before the fix and 15/15 after; 0x2F1B
11/11 all fields match; 0x8D43 action 10 chip 85 is fixed and 11/11 match;
0x1000 15/15 and 0x1014 18/18 match.

## 4. Open

- The 21 vs 22 choice is the opponent gauge: <70 selects 22, >=70 selects 21
  when tag(21) != 0; else 22 when tag(22) != 0; else no entry (section 3c).
- Chip 85 has no chip target (measured); the 0x8D43 blind test matches
  after that fix.


## 5. Checks

```sh
python3 -B scripts/exegp_round15_check.py
python3 -B scripts/exegp_round15_check.py --tamper-test
python3 -B scripts/exegp_round14_mirror.py
python3 -B scripts/exegp_round14_check.py --tamper-test
python3 -B scripts/exegp_round13_check.py --tamper-test
python3 -B scripts/verify_kb.py
```
