# EXEGP (A89J): round-8 acceptance summary

> **Follow-up.** [Two-sided draw tests](notes/round8-chip68-side.md) found an extra draw for opponent chip 68. Chips 30 and 31 have variable counts. Keep the fixed table below scoped to its recorded scenarios.

## Answers

1. **Predict pair 2 and pair 3 pre-action random state, effective records and
   first actor without future state?** Yes for the measured turn-1 route while
   the action draw counts are covered by the measured chip table and no selected
   record's chip HP reaches 0. The predictor uses the pre-selection word, the 8
   selection draws, opening records and the element/SP/live-word rule. It matched
   21/21 pair pre-action live words, 21/21 first actors and 35/35 actions across
   baseline T1, baseline T2, two new legal builds, legal swap 1/7 and C1/C2.
   First deviation: none in those scenarios.
2. **Turn 2:** closed from the T2 pre-selection word 0x8B44 and the T2 opening
   records: 3/3 pair live words, 3/3 first actors and 5/5 actions matched. The
   T1-to-T2 bridge is not predicted because the navi records 11 and -1 draw rules
   are unknown.
3. **Held-out same-path batch:** next 20 stride-17 selection words with first six
   bits 000001 matched 20/20 predicted action live words and first actors.
   First deviation: none.
4. **Local comparison with known live state:** element matrix 150/150 and trace
   pair-action inputs 46/46 matched. First deviation: none.

## Freeze order

The predictor wrote all scenario predictions to disk before the blind runs. The
sample file keeps the frozen predictions apart from the observations, and the
checker recomputes each prediction from the opening input only.

## Required counterexamples

- **0x0093 vs 0x01CB:** both have 8 low bits 00000100. Action live words are
  0x18AC and 0xD634; two updates give 0x1F05 (bit 1 -> record 12) and 0x9E50
  (bit 0 -> record 0). The old draw-7/turn parity rule is rejected.
- **Element swap:** legal swap slots 1 and 7 puts chip 8 (water, SP 160) against
  chip 4 (neutral, SP 180); record 0 acts first. Second water chip swap slots 1
  and 8 puts chip 30 (water, SP 90) against chip 4; record 0 acts first. Both
  +8 words clear 0x4000. The 150-case matrix covers both directions.
- **Baseline tie:** live 0xB957, two updates -> 0xCEB8 (bit 0), record 0 acts
  first. Chip 31 extra draws are localized to call sites 0x0802F2E1 and
  0x0802C8F9. Chip 68 is electric and has no extra draw; chip 30 is water and has
  the same two extra sites as chip 31. The extra draws are effect-path draws, not
  element or tie draws. Their count can vary with the live word (2 or 3).

## Verified rules

- Element beats neutral; fire > wood > electric > water > fire; equal and
  diagonal pairs compare SP; ties use the live word before the action frame with
  two R6 updates, second low bit 0 player / 1 opponent.
- Ordinary action consumes 1 generator draw at 0x0802EDEB; a pair tie adds 1 draw
  at 0x08029639 for the first actor; measured per-chip extra draws are in the
  sample draw table.
- Record -1 at 0x0200B830 is the player navi (chip 200, HP 0x0200B832, SP 30);
  record 11 is the opponent navi (chip 239, HP 0x0200B8C2, SP 50). The press-101
  and press-230 charge shot is the record -1 action.

## Rechecks

- R7-BL02 record 11 zero HP change: same 4 draws and call sites; a 36-word
  live-word sweep produces both -30 and 0 damage with 4 draws, so this is an
  effect roll, not the scheduler.
- R7-U01 record 15 mid-turn destruction: frame 11487 chip 31 destroys record 15
  (HP 70 -> 0). A 24-word live-word sweep can destroy record 15, record 13 or
  none and uses 2 or 3 draws. Rule unknown; stop condition.
- R7-B03 early termination: frame 12004 record 3 kills the opponent, word becomes
  04000301, extra draw call site 0x0802C4AD, pair-2 record 7 and navi records are
  truncated.

## Remaining blockers

- Navi record 11 and record -1 draw counts (observed 4 and 3) and whether they
  are compared as a pair.
- Chip-HP deletion target/count rule (R7-U01 #15, #13).
- KO extra draw at 0x0802C4AD.
- Slot-In record 21 entry (frame 10242) and action draw rules.
- Exact conditions for the variable extra draws of chips 30, 31 and 239.
- Exact purposes of effect call sites 0x0802F1DB, 0x0802F239, 0x0802F2E1,
  0x0802C8F9.

## Minimal safe scope for Saito

- Safe to attach: local pair comparison given the current record HP/SP/element
  and the live word 0x020070F8 immediately before the action frame. This covers
  the element priority, SP comparison and live-word tie.
- Safe to attach for turn-1/turn-2 pairs 0-2: continuous prediction from the
  pre-selection word and opening records for decks whose chips are in the
  measured draw table, provided the predictor stops at chip-HP deletion, out-of-
  table chips, root/navi actions, charge shot, Slot-In and KO.
- Do not attach yet: navi record order/draws, chip-HP deletion prediction, KO
  extra draw, Slot-In scheduling, or cross-turn T1->T2 word prediction.

## Deliverables and checks

- [notes/round8-live-initiative.md](notes/round8-live-initiative.md)
- [notes/round8-traces.md](notes/round8-traces.md)
- [notes/round8-samples.md](notes/round8-samples.md)
- [samples/round8/samples.json](samples/round8/samples.json)
- `scripts/exegp_round8_check.py`

Checks:

- `python3 scripts/exegp_round8_check.py`: all checks held (local 150/150 and
  46/46; continuous 21/21 live, 21/21 actors, 35/35 actions; held-out 20/20;
  18 call-count frames).
- `python3 scripts/exegp_round8_check.py --tamper-test`: 3 tampered copies
  rejected.
- `python3 scripts/exegp_round7_check.py`: 31 samples, 11 checks held.
- `python3 scripts/exegp_round7_check.py --tamper-test`: rejected.
- `python3 scripts/exegp_r6_samples.py --check`: OK.
- `python3 -B scripts/verify_kb.py`: OK.
