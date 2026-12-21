# EXEGP (A89J): round-7 acceptance summary

> **Correction.** The [live initiative experiments](notes/round7-live-initiative.md) supersede the 0x4000 priority and draw-7 tie hypotheses below. The original report documents the R7 fixtures.

## Core question

Given the selected records, the current state and SP, the next actor and record
number are predictable before the turn result. The prediction uses the selected
lists, the record table (HP, SP and w6), the turn number and generator draw 7 from
the selection frame. It does not use the post-turn HP log.

## The rule

1. Pair i (i = 0, 1, 2) is the i-th player selected record and the i-th opponent
   path-node record. Opponent root record 11 is appended after the pairs.
2. Skip a record when HP == 0 or SP == 0.
3. Word +0x08 bit 0x4000 wins over SP. If both have it or neither has it, compare
   SP; the higher SP goes first.
4. On equal SP the player wins when `tie_bit == ((turn + i) & 1)`, where
   `tie_bit` is the low bit of generator draw 7 and `turn` starts at 1.
5. After a record acts, its SP field becomes 0. A restored SP lets it act again.

## The tie cases

- Turn 1 SP 180 record 0 vs record 12: pair 0 tie, tie_bit 1, turn 1 gives player
  first (0 then 12).
- Turn 2 SP 180 record 13 vs record 0: pair 0 tie, tie_bit 1, turn 2 gives
  opponent first (13 then 0).
- Turn 2 SP 100 record 15 vs record 5: not a tie. Record 15 is in pair 1 and
  record 5 is in pair 2.
- Turn 3 SP 90 record 1 vs record 3: not a tie. They are in pair 0 and pair 1.
- Turn 1 pair 1 tie (record 2 vs record 14 at 130) gives opponent first; turn 2
  pair 1 tie (record 2 vs record 15 at 160) gives player first. Both follow the
  same formula.
- Forced tie_bit 0 and 1 states reverse pair 0 in both turns 1 and 2 while the
  first six bits, slots and records stay fixed.

## The chip 52 SP 129, 130, 131 change

It is the comparison with opponent record 14. When record 14 SP is 130, record 2
wins at 131 and above, and record 14 wins at 130 and below. Moving record 14 SP to
100, 120, 160 or 180 moves the boundary to 101, 121, 161 or 181. The old flat
1-129 pattern is the same relative order in the pair, not a fixed speed tier.

## Other labels

- **Opponent R Slot-In record 21:** separate from the selected list; it acts after
  the charge shot in turn 2. It is not in the pair order.
- **Empty records 18 and 19:** HP 0 and SP 0; they are skipped.
- **Charge shot:** observed after the three pairs and root record 11 in turns 1
  and 2. Its placement rule is not derived.
- **KO truncation:** turn 3 ends at record 3. Records 7 and 11 are predicted but
  not observed.

## Deliverables

- Rule and evidence: [notes/round7-sp-scheduler.md](notes/round7-sp-scheduler.md)
- Boundary recheck: [notes/round7-sp-bands.md](notes/round7-sp-bands.md)
- Held-out slot swaps: [notes/round7-blind.md](notes/round7-blind.md)
- Sample and checker: [notes/round7-samples.md](notes/round7-samples.md)
- Sample file: [samples/round7/samples.json](samples/round7/samples.json)
- Checker: `scripts/exegp_round7_check.py`

## Checks run

- `python3 scripts/exegp_round7_check.py`: 31 samples, 11 coverage checks held.
- `python3 scripts/exegp_round7_check.py --tamper-test`: tampered R7-B01 detected.
- `python3 scripts/exegp_r6_samples.py --check`: OK.
- `python3 -B scripts/verify_kb.py`: OK.

## Remaining questions

- The meaning of the priority bit 0x4000.
- The purpose of generator draw 8.
- The charge shot placement rule.
- The Slot-In trigger and scheduling.
- Tests on a second legal deck or opponent beyond the two slot swaps.
- Record 11 in blind R7-BL02 dealt 0 damage instead of -30; the damage rule is
  outside this round.
