# EXEGP (A89J): round-5 determinism control groups

These are the control groups asked by the round-5 prompt. The starting state is the
battle-start natural snapshot; the standard input is 310 A presses (hold 1, 30 blank).

| Group | Change | HP events | First divergence |
|---|---|---:|---|
| identical repeat | none | 17 | none |
| pre-battle wait | 100 blank frames before B,A,A (chip folder) | 17 | none |
| post-start wait | 100 blank frames after the battle start before the first A | 17 | event 0: press 12 -> 10 (same delta order) |
| extra blank per press | 1 blank frame before each A | 17 | event 2: press 48 -> 47 (same delta order) |
| L press at press 20 | one L press | 16 | event 1: 30, -30,0 -> 31, -30,0 |
| deck slot 1 -> 0xFF | one deck byte | 16 | event 0: 12, 0,-30 -> 12, -30,0 |
| write 0x02004828 = 0x1234 | one halfword | 17 | none (round 3) |

Notes:

- identical repeat: the same snapshot and input give the same 17 deltas twice.
- pre-battle wait at the chip folder does not change the turn-1 selection list
  (0/1/2/5/10/50/100 all equal).
- A 100-frame wait after the battle start shifts the press numbers but not the delta
  order: the same action order. This is a timing shift, not an order change.
- An extra frame before each press likewise only shifts.
- The L press and the deck slot change alter the event list (they are not timing).
- A blank 9610-frame input (same total frame count as the 310-press run) leaves the
  state word and HP at the start: the battle is input gated.

## 0x02004828 (not yet a proven random source)

At the battle start it is 0x79C1. In the 310-press run it changes 51 times and ends
back at 0x79C1; a repeated run has the identical sequence. A 100-frame idle or a
blank 9610-frame run leaves it 0x79C1. A write of 0x1234 leaves the HP trace
unchanged (round 3). So it is a changing halfword but no battle effect is shown.

## What this does not give

- Which state decides replay (candidate: the snapshot itself).
- Whether a random source is used for the selection; no selection change was seen
  in the wait groups.
