# EXEGP (A89J): round-7 recheck of the chip 52 SP boundary

## 1. The old result

Round 3 reported four patterns for the chip 52 row: SP 0, SP 1 to 129, SP 130 and
SP 131 or more. It also reported that raising chip 68 SP did not change the fight.
Round 6 found the selected-record pairs but left the SP comparison open.

## 2. The comparison is pairwise

The chip 52 record (record 2) is in pair 1 with the opponent record 14 (chip 119).
Changing record 14 SP moves the boundary:

| record 14 SP | record 2 SP | pair-1 winner |
|---:|---:|---|
| 100 | 100 | record 14 |
| 100 | 101 | record 2 |
| 120 | 120 | record 14 |
| 120 | 121 | record 2 |
| 130 | 130 | record 14 |
| 130 | 131 | record 2 |
| 160 | 160 | record 14 |
| 160 | 161 | record 2 |
| 180 | 180 | record 14 |
| 180 | 181 | record 2 |

At equal SP the opponent record 14 wins in turn 1 pair 1. That is the tie rule
`tie_bit == ((turn + i) & 1)` with tie_bit 1, turn 1 and i = 1.

## 3. Why the low range looked flat

For record 2 SP 1 to 129, record 14 with SP 130 is higher, so record 14 acts first.
The relative order inside the pair is the same for every value in 1 to 129. That
is one shared pattern, not a fixed speed tier. The same holds for record 68:
record 5 is in pair 2 with the empty record 18 (SP 0, HP 0), so raising record 5 SP
does not change its pair order.

## 4. What this corrects

- The edge at 131 is not a fixed chip 52 threshold. It is the opponent record 14 SP
  (130) plus one.
- Consecutive equal action orders do not prove a fixed speed band.
- The comparison is on SP inside a pair, not on a global SP sort.

## 5. Reproduction

All 11 boundary samples are in
[samples/round7/samples.json](../samples/round7/samples.json) with kind
`adjacent_sp_boundary`. The checker verifies each group:

```
python3 scripts/exegp_round7_check.py
```
