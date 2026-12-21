# EXEGP (A89J): round-5 slot selection probes (first pass)

## 1. Pre-battle wait

After the chip folder snapshot, wait 0, 1, 2, 5, 10, 50 or 100 frames before B, A, A.
All seven give the same turn-1 HP event list (12, 30, 48, 60, 70, 91, 101). So the
wait does not change the selection.

## 2. Slot swaps at the chip folder snapshot

Swap the deck entry bytes of two slots (same class as the round-4 deck edits) and
read the turn-1 HP events:

| Swap | Turn 1 changed? | Example |
|---|---|---|
| 1 <-> 2 | yes | first delta -30 -> -90 |
| 3 <-> 4 | yes | third event 48 -60 -> 48 +30 |
| 6 <-> 7 | yes | 70 -60 -> 70 -20 |
| 4 <-> 5 | no | baseline |
| 7 <-> 8 | no | baseline |
| 8 <-> 9 | no | baseline |

The chosen positions are 1, 3, 6 in all cases: the swap changes the chip in the
chosen slot, not the choice. A swap outside them does nothing.
This fits the column split slots 1-2 / 3-5 / 6-9 with 1, 3, 6 the first of each.
It does not prove the columns; it says the turn-1 choice is by position, not by
chip.

## 3. Status

Observed only. The selection state field and the rule are still unknown.
Next: record state at the turn boundary, and the turn-2 selection.
