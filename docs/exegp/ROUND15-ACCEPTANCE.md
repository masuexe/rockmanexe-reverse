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

## 4. Open

- The R/L record choice rule (21 vs 22).
- The choice between two non-empty R/L slots (the non-empty test is the tag).
- The 03000501 recovery comparison.
- Two new frozen blind openings.

## 5. Checks

```sh
python3 -B scripts/exegp_round15_check.py
python3 -B scripts/exegp_round15_check.py --tamper-test
python3 -B scripts/exegp_round14_mirror.py
python3 -B scripts/exegp_round14_check.py --tamper-test
python3 -B scripts/exegp_round13_check.py --tamper-test
python3 -B scripts/verify_kb.py
```
