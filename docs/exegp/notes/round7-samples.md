# EXEGP (A89J): round-7 machine-readable sample and checker

## 1. The sample file

[samples/round7/samples.json](../samples/round7/samples.json) has schema
`exegp-round7-sample-v1` and sample id R7-S01. It holds 31 samples:

| Kind | Count | What it covers |
|---|---:|---|
| baseline | 3 | turns 1, 2 and 3 |
| forced_selection_state | 8 | tie-bit reversal with the first six bits fixed |
| forced_selection_state_plus_sp_write | 2 | pair-2 tie under both tie bits |
| adjacent_sp_boundary | 11 | chip 52 vs record 14 SP 100 to 180 |
| pair_model_counterexample | 1 | record 0 SP 50 |
| priority_flag | 3 | w6 bit 0x4000 on record 0 and record 12 |
| turn3_hp_restore | 1 | record 13 HP restored and opponent HP raised |
| blind_slot_swap | 2 | R7-BL01 and R7-BL02 |

Each sample stores:

- `input`: the press unit, press count, frame and RAM writes or deck swap;
- `selection`: state_before, state_after when known, the 8 generator bits,
  tie_bit, other_bit, slots and selected records;
- `record_state`: chip id, HP, SP and w6 for every record used by the sample;
- `predicted_order` and `observed_order`;
- `observed_events` when collected (press index, actor, left and right HP delta);
- `evidence`: the notes that describe the sample.

The blind samples also store `pre_run_prediction`, the observed actor order with
the charge shot, and the recorded divergence and hit counts.

## 2. The checker

`scripts/exegp_round7_check.py` reads the JSON from disk. It recomputes the
generator bits, the path slots, the selected records and the pair order. It checks
the stored predictions, the observed orders, the KO prefix, the same-speed
reversals, the moving boundary, the priority bit and the blind hit counts.

```
python3 scripts/exegp_round7_check.py
python3 scripts/exegp_round7_check.py --tamper-test
```

The tamper test copies the sample file to a temporary file, swaps two entries of
R7-B01 observed_order, and requires the checker to fail. The committed file is
not changed.
