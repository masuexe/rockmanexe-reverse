# EXEGP (A89J): round-7 the SP action scheduler and the tie rule

> **Correction.** The [live initiative experiments](round7-live-initiative.md) supersede the 0x4000 priority and draw-7 tie hypotheses below. The original report documents the R7 fixtures.

## 1. The rule

The scheduler does not sort all selected records by SP. It processes three pairs.
Pair i (i = 0, 1, 2) holds the i-th player selected record and the i-th opponent
path-node record. The opponent selected list is [root 11, node 1, node 2, node 3];
the root record 11 is appended after the three pairs.

For each pair:

1. Skip a record when its HP is 0 or its SP is 0.
2. Compare bit 0x4000 of the record word at +0x08 (the priority bit).
   If one record has the bit and the other does not, that record goes first.
3. Else compare SP. The higher SP goes first.
4. Else the SP values are equal. The player wins when
   `tie_bit == ((turn + i) & 1)`.
   `turn` is 1-based and `i` is 0-based. `tie_bit` is the low bit of the 7th
   generator draw at the turn selection frame (bits[6] of the eight draws).

Then the other eligible record of the pair acts. After the three pairs, opponent
root record 11 acts if it is eligible.

The scheduler reads the live record table. A mid-turn SP write changes a later
pair, and a restored SP lets a record act again. No stored action-order array was
found in EWRAM; only the pointer lists at 0x0200B96C and 0x0200B984 exist.

## 2. Selection frames and the tie bit

The generator 0x0803FDC8 reads the u16 at 0x020070F8 and advances eight times per
selection frame. Draws 1-3 give the player path, draws 4-6 the opponent path, and
draw 7 is the tie seed. Draw 8 did not change the pair-1 tie in the forced tests;
its purpose is unknown.

The selection frame for turn 1 is frame 2266 (state 0xE2EA -> 0xB957). For turns 2
and 3 the transition is at frames 6243 -> 6244 (0x8B44 -> 0x8F0F) and
11198 -> 11199 (0xCF97 -> 0xF9A1) from the battle-start snapshot.

## 3. Same-speed reversal (first six bits fixed)

The forced states below share the first six generator bits with the baseline. The
slot arrays and pointer lists were read back and matched the baseline paths.

| Sample | Turn | Forced state | bits | tie_bit | observed actor order |
|---|---:|---|---|---:|---|
| R7-T01 | 1 | 0xE2EA | 00000111 | 1 | 0, 12, 2, 14, 5, 11 |
| R7-T03 | 1 | 0x007D | 00000110 | 1 | 0, 12, 2, 14, 5, 11 |
| R7-T02 | 1 | 0x0093 | 00000100 | 0 | 12, 0, 2, 14, 5, 11 |
| R7-T04 | 1 | 0x0145 | 00000101 | 0 | 12, 0, 2, 14, 5, 11 |
| R7-T05 | 2 | 0x8B44 | 00010111 | 1 | 13, 0, 2, 15, 5, 11 |
| R7-T07 | 2 | 0x001B | 00010111 | 1 | 13, 0, 2, 15, 5, 11 |
| R7-T06 | 2 | 0x0007 | 00010100 | 0 | 0, 13, 2, 15, 5, 11 |
| R7-T08 | 2 | 0x0009 | 00010100 | 0 | 0, 13, 2, 15, 5, 11 |

Draw 8 differs inside the same tie_bit group (for example 0xE2EA has 11 and 0x007D
has 10). It does not change the result.

Pair-2 ties also follow the same formula. With turn 2 and record 15 SP set to 160
(pair 1 tie), tie_bit 1 gives 13, 0, 2, 15 and tie_bit 0 gives 0, 13, 15, 2.

## 4. What the old "SP bands" were

The chip 52 edge at 131 is the comparison with the paired opponent record 14.
Record 14 sits in pair 1 with record 2. When record 14 SP is 130, record 2 wins at
131 and above and record 14 wins at 130 and below. When record 14 SP moves, the
boundary moves with it:

| record 14 SP | record 2 SP | order | winner of pair 1 |
|---:|---:|---|---|
| 100 | 100 | 0, 12, 14, 2, 5, 11 | record 14 |
| 100 | 101 | 0, 12, 2, 14, 5, 11 | record 2 |
| 120 | 120 | 0, 12, 14, 2, 5, 11 | record 14 |
| 120 | 121 | 0, 12, 2, 14, 5, 11 | record 2 |
| 130 | 130 | 0, 12, 14, 2, 5, 11 | record 14 |
| 130 | 131 | 0, 12, 2, 14, 5, 11 | record 2 |
| 160 | 160 | 0, 12, 14, 2, 5, 11 | record 14 |
| 160 | 161 | 0, 12, 2, 14, 5, 11 | record 2 |
| 180 | 180 | 0, 12, 14, 2, 5, 11 | record 14 |
| 180 | 181 | 0, 12, 2, 14, 5, 11 | record 2 |

So SP 1 to 129 looked flat only because every value below 130 gives the same
relative order in that pair. It is not a fixed speed tier. The note
[round7-sp-bands](round7-sp-bands.md) has the details.

## 5. The priority bit

Word +0x08 bit 0x4000 overrides the SP comparison. Chip 31 has 0x4030 and chip 68
has 0x4010; chip 4, 52 and 119 do not have the bit.

| Sample | Change | observed actor order |
|---|---|---|
| R7-P01 | record 0 SP 90, no bit | 12, 0, 2, 14, 5, 11 |
| R7-P02 | record 0 SP 90, +0x08 = 0x4000 | 0, 12, 2, 14, 5, 11 |
| R7-P03 | record 12 +0x08 = 0x4000 | 12, 0, 2, 14, 5, 11 |

A flagged record also beat SP 255 in the probe. When both records of a pair have
the bit, the normal SP comparison applies. With SP 0 the flagged record still does
not act.

## 6. Counterexamples and limits

- **Not a global SP sort.** With record 0 SP set to 50, record 0 still acts second:
  12, 0, 2, 14, 5, 11 (R7-C01). A global descending sort would put record 0 after
  record 5. The pair structure holds.
- **Turn-2 SP 100 is not a tie.** Record 15 (pair 1) and record 5 (pair 2) both
  have SP 100. Their adjacency is the pair order, not a tie comparison.
- **Turn-3 SP 90 is not a tie.** Player records 1 and 3 are in pair 0 and pair 1.
  Record 1 also has the priority bit. In the baseline both opponent records 13 and
  15 have HP 0 and are skipped.
- **Turn-3 restored HP.** With record 13 HP restored and opponent HP raised, the
  order is 1, 13, 3, 7, 11. Record 1 goes before record 13 because chip 31 has the
  priority bit. Record 15 becomes HP 0 when record 1 acts, so it is skipped.
- **Attempt versus hit.** The SP field goes to 0 when a record acts, even when the
  HP delta is 0. In blind sample R7-BL02 record 11 acts with delta (0, 0). The
  SP zeroing marks the action attempt, not the hit.
- **Root record 11 and charge shot.** Record 11 is not compared with a pair. It
  acts after the three pairs. The charge shot acts after the pairs in turns 1 and
  2. Record 21 is an opponent Slot-In in turn 2 and acts after the charge shot. Its
  scheduling is outside the selected-list pairs.
- **KO truncation.** Turn 3 ends at record 3 when opponent HP reaches 0. Records 7
  and 11 are predicted but not observed.

## 7. What is still unknown

- The game meaning of the priority bit 0x4000 (the field is called w6 in the notes).
- The purpose of generator draw 8.
- The rule that places the charge shot after the pairs.
- The scheduling of the Slot-In record 21 and its trigger.
- Whether the same rule holds for other decks or opponents. Only the legal slot
  swaps R7-BL01 and R7-BL02 were tested.

## 8. Reproduction

The offline checker reads the committed sample file and recomputes all predictions:

```
python3 scripts/exegp_round7_check.py
python3 scripts/exegp_round7_check.py --tamper-test
```

The sample file is [samples/round7/samples.json](../samples/round7/samples.json).
It holds 31 samples with record state, selection state, observed events and the
blind predictions. See [round7-samples](round7-samples.md).
