# EXEGP (A89J): round-8 machine-readable sample and offline checker

## 1. Sample file

[docs/exegp/samples/round8/samples.json](../samples/round8/samples.json) has
schema `exegp-round8-sample-v1` and sample id R8-S01. It holds:

- `rules`: element codes, beats cycle, live-word tie rule, eligibility, draw
  model and call-site roles;
- `draw_count_table`: 13 catalog chips with non-tie and tie draw counts;
- `call_count_checks`: 18 frames with net steps, PC call count and call sites;
- `continuous_scenarios`: 8 scenarios (baseline T1, T2, T3; builds A and B;
  legal swap 1/7; C1 and C2) with opening inputs, frozen predictions, observed
  pair actions and metrics;
- `heldout_same_path`: the next 20 stride-17 selection words with predicted and
  observed live words and first actors;
- `local_cases`: 150-case element matrix, 3 selection-bit counterexample cases
  and 46 trace pair-action inputs;
- `traces`: per-frame observations for 10 baseline/build/recheck scenarios with
  observed fields and predictor-input columns;
- `rechecks`: R7-BL02 record 11 zero delta, R7-U01 record 15 destruction,
  R7-B03 KO truncation, and the navi record -1/11 discovery.

Observed values are in observed columns (`actor`, `live_to`, `draws`,
`record_hp_changes`, `navi_hp`). Predictor inputs are in separate columns
(`predictor_input.live_before`, `player`, `opponent`).

## 2. Checker layers

`scripts/exegp_round8_check.py` reads the JSON from disk and implements two
layers separately:

- `local_first_actor(live, player_state, opponent_state)`: known real-time state
  and live word comparison;
- `continuous_predict(opening, rules)`: prediction from the pre-selection word
  and opening records only, advancing the live word with the measured draw model.
  It never reads a future trace field or an observed live word.

Default output reports denominators, successes and first deviations for each
layer and each scenario. The tamper test writes temporary tampered copies and
requires the checker to fail.

```
python3 scripts/exegp_round8_check.py
python3 scripts/exegp_round8_check.py --tamper-test
```
