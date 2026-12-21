# EXEGP (A89J): round-7 held-out legal slot-swap checks

## 1. R7-BL01: swap deck slot 1 and slot 2

Entry: chip folder snapshot (frame 1484). Swap slot 1 (entry 0, chip 4) with
slot 2 (entry 4, chip 31). The natural route is B, A, A, then wait 841 to the
battle start. The route reads the deck in the setup, so the swap changes the
record table.

Selection prediction before the run: the generator state is 0xE2EA, so the paths
are player 1-3-6 and opponent 1-3-7. Selected records are player 0, 2, 5 and
opponent 11, 12, 14, 18. Record 0 is now chip 31 (HP 130, SP 90, w6 0x4030).

The pre-run prediction used the SP-only rule and predicted pair 1 as record 12
then record 0 (SP 180 vs 90). The full actor order prediction was
12, 0, 2, 14, 5, 11, charge shot, with deltas
(12, -30, 0), (0, 0, -90), (2, 0, -60), (14, 0, +50), (5, 0, -60),
(11, -30, 0), (charge, 0, -50).

Observed at the battle start: the selected records and SP match the prediction.
The actor order is 0, 12, 2, 14, 5, 11, charge shot. Events:

| press index | actor | left delta | right delta |
|---:|---:|---:|---:|
| 12 | 0 | 0 | -90 |
| 29 | 12 | -30 | 0 |
| 47 | 2 | 0 | -60 |
| 59 | 14 | 0 | 50 |
| 69 | 5 | 0 | -60 |
| 89 | 11 | -30 | 0 |
| 99 | charge | 0 | -50 |

First divergence: event 0 (pair 1 order). Actor hits 5 of 7, delta hits 5 of 7.
The miss exposed the priority bit: chip 31 record 0 has w6 0x4030 with bit 0x4000.
The corrected rule predicts the observed order 0, 12, 2, 14, 5, 11.

## 2. R7-BL02: swap deck slot 1 and slot 4

Entry: chip folder snapshot. Swap slot 1 (entry 0, chip 4) with slot 4 (entry 1,
chip 6). Run the same natural route. Record 0 is now chip 6 (HP 90, SP 90,
w6 0x0010).

Prediction before the run with the corrected rule: paths 1-3-6 and 1-3-7. Pair 0
is record 0 (SP 90) vs record 12 (SP 180), so record 12 then record 0. Pair 1 is
record 2 (160) vs record 14 (130), so record 2 then record 14. Pair 2 is record 5
then empty record 18. Root record 11 follows. Predicted actor order:
12, 0, 2, 14, 5, 11, charge shot. Predicted deltas:
(12, -30, 0), (0, 0, -60), (2, 0, -60), (14, 0, +50), (5, 0, -60),
(11, -30, 0), (charge, 0, -50).

Observed actor order: 12, 0, 2, 14, 5, 11, charge shot. Events:

| press index | actor | left delta | right delta |
|---:|---:|---:|---:|
| 12 | 12 | -30 | 0 |
| 30 | 0 | 0 | -60 |
| 49 | 2 | 0 | -60 |
| 61 | 14 | 0 | 50 |
| 71 | 5 | 0 | -60 |
| 91 | 11 | 0 | 0 |
| 105 | charge | 0 | -50 |

Actor order hits 7 of 7; first actor divergence none. Delta hits 6 of 7; first
delta divergence is event 5: record 11 acted but dealt 0 to the player instead of
-30. That is an effect/damage question, not an SP scheduler question.

## 3. Scope

- Turn 2 and turn 3 were not predicted. The turn boundary and the generator state
  after different actions were not derived for these decks.
- Press numbers are reported, but the prediction used actor order and deltas only.
  Press timing depends on the chip effect.
- The two swaps are legal deck edits at the chip folder snapshot. They do not use
  a RAM write.

## 4. Reproduction

The checker verifies both predictions, hit counts and divergences from the
committed sample file:

```
python3 scripts/exegp_round7_check.py
```
