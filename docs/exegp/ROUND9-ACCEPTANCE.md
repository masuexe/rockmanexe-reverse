# EXEGP (A89J) round 9 — action effects

On the measured stage-0 route we can propagate chip 30/31 actions through
a miss, a hit on an empty position and destruction of a selected record.
Chip 68's extra draw depends on the defending stat. See the
[effect rules and reproduction steps](notes/round9-action-effects.md).

## Blind checks

An exact action requires the actor, draw count, post-action word, both
Navi HP values and the full chip HP change (record, old HP, new HP, or
no change) to agree. Counts below apply to **each** field. Targets with no
HP change cannot be identified from an HP delta alone. The last column
counts actions with directly observable chip damage.

| Stage 0 | Player exact | Opponent exact | Changed record exact, player / opponent |
|---|---:|---:|---:|
| One action from live state | 79/79 | 76/76 | 41/41 • 55/55 |
| Continuous from selection | 60/60 | 36/36 | 44/44 • 26/26 |

- Single actions include 140 new chip 30/31 probes, 12 chip 68 controls
  and three previously known U01 regression cases. Among the 143 chip 30/31
  attempts, player and opponent respectively produced 36/50 changed records,
  21/5 hits without chip damage and 16/15 misses.
- First batch, 16/16 continuous runs and 80/80 actions. Two legal builds at
  four selection words each, then the same eight inputs with a controlled
  second-pair tie. Only 0xE2EA leaves the selection word untouched.
- Follow-up batch, 4/4 runs and 16/16 actions. Two additional selection
  words chosen by prediction to delete record 12 or 14 early on both builds.
  No future HP overrides. Across both batches, the first actors of pairs
  2 and 3 matched 36/36 player and 4/4 opponent, including 4/4 each in
  the controlled ties. All 20 opening actors were player record 0.
- No stops or deviations within stage 0. The original 175 single-step
  forecasts **including stage 2** matched 165/175. At stage 2 the initial
  forecasts matched 10/20, with six errors on player attacks and four on
  opponent attacks. First deviation
  was `31-left-10` at frame 2807. Record 0 took three draws, ended at
  0xCA41 and destroyed record 12 as predicted, but opponent HP fell to
  350 instead of 410. All ten chip 31 probes at this stage dealt 150.
  Chip 30 dealt 90 in its ten probes. Only the defending Navi HP differed.
  The safe checker stops on all 20 nonzero-stage inputs (10 per side).
  The original forecasts and failures remain in the regression data.

## Evidence and offline check

The initial model was checked against 1,728 exploratory observations
(1,024 chip 30/31 non-ties, 256 chip 31 ties, 320 chip 68 and 128 chip 4).
Those were calibration data. The committed [sample](samples/round9/samples.json)
keeps each subsequent forecast array in execution order, paired by index
with a separate observation array. For each batch, the forecast file was
created before running its emulator trials and the runner checked the
following SHA-256 over sorted-key compact JSON before collecting results.

| Forecast array | Observation array | Rows | Forecast SHA-256 |
|---|---|---:|---|
| freeze | observed | 191 | `56fdb45e4c35f2d50a6fae2f12be1bc01ae4219221304a4c130b82ae96174cfc` |
| extra | extra-observed | 4 | `9eb2a61b4cf16bf3fc479f7ddb5397288a52990c89c6b6bf6fc8cc0b6c767179` |

Run from the knowledge-base root without a ROM.

```sh
python3 scripts/exegp_round9_check.py
python3 scripts/exegp_round9_check.py --tamper-test
```

Only `inputs` enters the predictor. Each event encodes
`[actor, draws, wordAfter, playerHP, opponentHP, chipChange]`.
Observations add absolute emulator frames. The checker also replays the
original stage experiment separately and pins both observation arrays.
Eight negative controls mutate the selection seed, frozen count, observed
actor, word, Navi HP, record index, chip HP and an excluded result.

Limit application to the measured catalog effects and unmodified battle
conditions. Stop before an unsupported effect, KO, Navi action, Slot-In
or turn transition. No next-turn or frame-timing prediction is claimed.
