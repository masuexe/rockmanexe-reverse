# EXEGP (A89J) round 10 — field and Navi checks

The [damage and accuracy rules](notes/round10-stage.md) explain all 20
previous stage-2 probes, including the ten chip 31 discrepancies.
R9 fixtures and the original conservative checker are unchanged.

| Check | Player | Opponent | Deviations |
|---|---:|---:|---:|
| R9 stage 2, replay from pre-action inputs | 10/10 | 10/10 | 0 |
| New single actions (462 and 459 hits) | 500/500 | 500/500 | 0 |
| Continuous actions from 40 openings | 120/120 | 60/60 | 0 |
| Of those, changed record and chip HP | 100/100 | 30/30 | 0 |

All 40 routes completed. No early stop, KO or first deviation. The
single-action comparisons check the acting record, draw count, final
word, defending Navi damage and three chip HP deltas. The continuous
comparison checks ordered actors, draw counts, post-words, both Navi HP
values and every selected record change. Frames are supporting evidence.
Stage after each action was outside the freeze. A separate constant-stage
check failed on four routes, first player 200, chip 30, stage 1, seed
0x0A92 at frame 2807. The checker now verifies the observed water clear
separately. No action prediction was changed.

## Freeze and reproduction

Run `python3 scripts/exegp_round10_check.py --tamper-test` with Python
3.10+ from the repository root. No ROM is required. The checker reconstructs
the independent input and prediction arrays with `freeze()`. Before either
batch ran, the sorted-key compact JSON forecast had SHA-256
`92866d18f03a6423c0fd167f4e48fea5b0b5d05d9a2f6ccf2758c77b238e12f6`.
The [observations](samples/round10/samples.json) are separate arrays in
that order. Five negative controls cover the generator word, Navi and
chip damage, acting record and stage log.

- **probes**. Restore the [R9 snapshot](notes/round9-action-effects.md)
  at frame 2806. The input order is chip, side, stage, acting and
  defending Navi elements, defending byte, live word, target element.
  Set the actor at 0 or 12 to the complete catalog entry, the opposite
  record to chip 4 with SP zero. Give the three defending path positions
  400 HP each, including the normally empty position. Set their element
  nibbles together. Both Navis start at 500 HP. Run one frame. Record
  `[actor, draws, postWord, NaviLoss, loss0, loss1, loss2]`.
- **routes**. Inputs are player Navi, opening chip, stage and seed.
  At 1484 set 0x0200746D and apply the R9 two-swap build for 30 or
  31. Follow the R8 B, A, A schedule. Set the seed just before selection
  with state byte 0x0200B810 equal to 2. Leave 0xE2EA untouched.
  Selection occurs at frame 2266 for 200/239, 2262 for 208 and 2256
  for 210. A first attempt to inject at a universal 2265 failed the
  pre-action word check for 208. Keep the first ten completed runs,
  realign the remaining injections and use the original frozen forecasts.
  At 2419 set only the stage byte. Press A for one frame every 31 frames
  from 2420. Collect SP transitions until no selected chip has positive
  HP and SP. Each row holds the R9 event list and a parallel list of
  `[absoluteFrame, stage]` pairs. The opponent is 239 on every route.

These are controlled RAM interventions on disposable copies. The results
do not establish natural stage selection or a universal selection frame.
