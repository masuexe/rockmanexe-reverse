# A89J round 22: Navi 201 hit, miss, heal and the 145 Barrier

This note continues [round 20](round20-navis.md) and [round 21](round21-navis.md).
The measurements use field 0 of the A89J ROM image.  The left side holds
Navi 201 and the right side holds Navi 200, or the reverse.  Sample:
`docs/exegp/samples/round22-roll/samples.json` (18 runs).  Frozen
prediction: `docs/exegp/samples/round22-roll/prediction.json` (3 seeds).

A *Navi* is a record for chip 200 or chip 201.  A *draw* is one step of the
battle generator.  The *word* is the 16-bit generator state at `0x020070F8`.
The *gauge* is the byte pair at `0x0200B99A`.  A *settle* row has stage
`04 00 03 01`.  *Chip 145* is the Barrier.

## Reproduction

Run these commands from an empty directory.  `$R` is the worktree.  `$ROM`
and `$SAVE` are one-time copies of the image and the test save.

```sh
R=/path/to/worktree
ROM=/path/to/image.gba
SAVE=/path/to/test.sav
D=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1
python3 -B "$R/scripts/exegp_round22_roll_predict.py" --mode freeze --out "$D/prediction.json"
python3 -B "$R/scripts/exegp_round22_roll_capture.py" --rom "$ROM" --save "$SAVE" --out "$D/capture.json" --workers 2
python3 -B "$R/scripts/exegp_round22_roll_build.py" --samples "$D/capture.json" --prediction "$D/prediction.json" --out "$D/samples.json"
python3 -B "$R/scripts/exegp_round22_roll_check.py" --dir "$D"
python3 -B "$R/scripts/exegp_round22_roll_check.py" --dir "$D" --tamper
```

The predict step writes the frozen file before the capture starts.  The
capture step copies the image and the save into a temporary directory and
writes 18 runs.  The build step adds three blocks to the capture output.
The check step recalculates the model from the seed.  The tamper flag runs
the negative tests.

Frame convention: frame N means that the key mask for N is set and one
`runFrame` call returns.  The opening is the round-17 opening: install at
2419, then press A at 2420 + 31k.  Every frame number below is the counter
after the call.

The sample has 6 groups: natural 5, barrier 2, kill 2, heal 5, chain 1 and
blind 3.  Each run holds the initial state, the event rows, the writes and a
truncation flag.  The build step adds `barrier_observed` to each run, plus
`blind_test`, `barrier_note` and `groups` to the document.

## 1. Navi 200 acts first

Navi 200 has SP 30.  Navi 201 has SP 20.  The high SP acts first in both
layouts.  Navi 200 uses 3 draws and deals 50 damage.  Navi 201 uses 4 draws
and deals 50 damage.

| Run | Turn-1 first row | Turn-1 second row | Roll | HP after turn 1 | Last row |
| --- | --- | --- | ---: | --- | --- |
| nat-200-201-1A2B | 200 at 2807, 3 draws | 201 at 3355, 4 draws | 87 | 450 / 400 | 15073, left 0 |
| nat-201-200-1A2B | 200 at 2807, 3 draws | 201 at 3324, 4 draws | 87 | 400 / 450 | 15042, right 0 |
| nat-200-201-2B3C | 200 at 2807, 3 draws | 201 at 3355, 4 draws | 92 | 500 / 400 | 15631, left 50 |
| nat-201-200-2B3C | 200 at 2807, 3 draws | 201 at 3324, 4 draws | 92 | 400 / 500 | 15631, right 50 |
| edge-7704 | 200 at 2807, 3 draws | 201 at 3355, 4 draws | 91 | 500 / 400 | 15631, left 50 |

The round-17 formula gives the 201 cutoff against 200 as 90 (100 + 79 - 89).
Observed: a 50-damage hit occurs at roll 90.  The natural control `edge-7704`
gives roll 91 at frame 3355 and misses (7859 to 39F9, right HP 350 to 400).
Misses also occur at rolls 92, 93, 97 and 98.  The boundary is pinned: roll
90 hits and roll 91 misses.  The formula value 90 matches that boundary.
`edge-7704` is a known-boundary natural control, not a blind seed.

The two 2B3C runs give this miss on both layouts.  Navi 201 still adds 50 HP
to itself after the miss.

Each action row with an actor adds 5 to both gauge values, up to 100.  Rows
without an actor do not change the gauge.

## 2. The Barrier absorbs one attack

The layout puts chip 145 in right slot 1.  The 145 record arms at 2807 with
1 draw.  Its SP goes from 200 to 0.

| Frame | Actor | Draws | Observation |
| --- | --- | ---: | --- |
| 2807 | record 12 | 1 | Arm.  Gauge 0 to 5. |
| 3230 | record 11 | 3 | Navi 200 hits 201.  Left HP 400 to 350. |
| 3758 | record -1 | 4 | Navi 201 hits with roll 24.  Right HP stays 500. |

The left Navi has HP 350 before its own attack and HP 400 after it.  The
201 attack was absorbed and the self-heal still applied.

In `bar201-miss-3F40` the same row has roll 97.  The shot misses.  Right HP
stays 500 and the heal applies.  A blank row follows at 4347.  The blank row
has 1 draw, no HP change and no SP change.  Its stage is `03000301`.  The
restore row follows at 4359 and turn 2 starts at 4360.  The 201 attack at
5184 deals 50 damage.  An unused barrier does not protect the next turn.

### What the sample can and cannot show

Navi 201 acts last in every turn of these runs.  Navi 200 has SP 30 and
Navi 201 has SP 20.  So the sample has no attack after a 201 attack in the
same turn.  A same-turn follow-up that tests the Barrier state is not
observable here.

The turn boundary gives two different outcomes:

- After the absorbed 201 hit at 3758, no blank row occurs.  The restore row
  at 4502 carries its 1 draw itself.
- After the 201 miss at 3758 in `bar201-miss-3F40`, the blank row at 4347
  occurs.  The same happens at 8935 after the roll 93 miss at 8346, and at
  20033 after the roll 98 miss at 19444.
- In `bar201-hit-1A2B` the roll 59 hit at 10206 gives no blank row.  The
  roll 71 hit at 13492 gives no blank row.

The sample has 3 blank rows.  Each follows a 201 miss.  No blank row follows
an absorbed 201 hit.  Round 17 read the blank row as an unused Barrier at
settlement.  With that round-17 result, the boundary signal says that the
201 hit consumed the Barrier and the 201 miss left it armed.  This is an
inference, not a same-turn measurement.

After the absorbed hit at 3758, the 201 attack at 5308 (roll 49) deals 50
damage.  Settlement also expires an armed Barrier (round 17), so this row
alone does not separate consumption from expiry.

The chain route has chip 227 (a Navi chip) in left slots 1 and 3.  Turn 1:
2807 chip 227 deals 10 damage; 3355 the 145 arms; 3789 chip 227 deals 0
damage; 4409 Navi 200 deals 50 damage; 4967 Navi 201 deals 50 damage.  Chip
227 is not an ordinary attack chip, and its two attacks use 2 and 1 draws.
This route is not direct evidence for the Barrier state after a 201 hit or
a 201 miss.

## 3. Navi 201 adds 50 HP to itself

Navi 201 adds 50 HP to its own record on each attack.  The addition occurs
on a hit, on a miss and on an absorbed hit.  The addition stops at 400, the
maximum HP of Navi 201.

| Left HP at 2419 | Left HP after the 201 attack |
| ---: | ---: |
| 349 | 399 |
| 350 | 400 |
| 351 | 400 |
| 399 | 400 |
| 400 | 400, no row |

The heal runs write the left 201 HP at 2419.  The write uses 2 bytes at
`0x0200B832` and only byte 1 changes.  The left 201 holds the 145 chip.  The
right attack at 3230 is absorbed.  The left attack at 3851 heals and deals
50 damage.

The natural runs show the same addition without a barrier.  In
`nat-200-201-1A2B` the right 201 goes from 350 to 400 at 3355.  In
`nat-200-201-2B3C` the right 201 misses at 3355 and still goes from 350 to
400.

## 4. The barrier delays a kill

Both kill runs write right Navi HP to 50 at 2419.  The write uses 2 bytes at
`0x0200B8C2`.

| Run | Barrier | Turn-1 201 attack | Result |
| --- | --- | --- | --- |
| kill-ctl-1A2B | no | 3324, 5 draws | Right Navi 50 to 0.  Settle at 3324. |
| kill-bar-1A2B | yes | 3758, absorbed | HP stays 50.  The kill is at 5308, turn 2. |

The barrier moves the kill from turn 1 to turn 2.  These runs write no other
value.

## 5. Frozen prediction

`prediction.json` holds three rows.  The first frozen file also held seed
C4E7.  That prediction failed (see below).  After the correction the file
was frozen again using 6B12 for the Barrier check. [Round 18](../samples/round18/samples.json)
already used this opening in `barrier_after_miss_routes` for 208 against
239. Round 22 reuses the paths for a different matchup. The build step
records the file SHA-256 in `samples.json` at `blind_test.sha256`.

Model: initial word = adv(seed, 8); paths from the seed; a hit when roll <=
100 + accuracy - defense; the 145 arms only when the turn-1 path includes
slot 1.

| Seed | Initial word | Paths | Predicted rows | Actual |
| --- | ---: | --- | --- | --- |
| A7C3 | 24517 | [1,4,8] [2,4,8] | 2807 -1 3d; 3355 11 4d roll 71 | Match |
| 5D18 | 35627 | [2,4,8] [2,5,8] | 2807 11 3d; 3324 -1 4d roll 47 | Match |
| 6B12 | 14983 | [2,4,8] [1,4,8] | 2807 12 1d; 3230 11 3d; 3758 -1 4d roll 60 | Match |

A7C3 and 5D18 were in the first frozen file, and they matched there.  6B12
was frozen after the correction.  These rows are not a first-pass blind
success for the corrected rule.  The actual damage, the heal and the word
chain match the prediction in all three runs.  Seed 6B12 also matches the
absorbed row: 0 damage at 3758.

Seed C4E7 was the first barrier blind seed and it failed.  The model
predicted an arm at 2807.  The actual run started with a 200 attack.  The
turn-1 right path [2,5,9] excludes slot 1, so the 145 was not selected.  The
model now gates the arm on the path.  C4E7 is a failed blind prediction, not
a successful one.  `prediction.json` keeps the C4E7 record in the
`divergence` field.

## 6. Offline check

`scripts/exegp_round22_roll_check.py` reads the sample and the prediction.
It recalculates the word chain, the draw counts, the 24 record HP and SP
tracks, the actor, targets, gauge steps, turn and frame order, the initial
records, the writes, the barrier observations and the blind predictions.
It also recomputes the current path from the opening seed and each selection
word, and it checks that each ordinary-slot actor is in that side path.
The `--tamper` flag runs 22 negative cases and reports each rejection.

## 7. Observed and inferred

Observed:

- Navi 200 uses 3 draws and deals 50 damage.
- Navi 201 uses 4 draws and deals 50 damage.
- Navi 201 adds 50 HP to itself on a hit, on a miss and on an absorbed hit.
- The 201 addition stops at 400.
- Chip 145 arms with 1 draw and SP 200 to 0.
- A hit at roll 90 deals 50 damage.  `edge-7704` misses at roll 91.  Rolls
  92, 93, 97 and 98 also miss.
- After an absorbed 201 hit no blank row appears at the turn boundary.
- After a 201 miss a blank row appears at the turn boundary.  The sample has
  3 blank rows; all 3 follow a 201 miss.
- After the absorbed 201 hit at 3758, the next 201 attack at 5308 deals 50.

Inferred:

- The blank row is the unused Barrier expiry (round 17).
- The 201 hit consumes the Barrier and the 201 miss leaves it armed.
- The cutoff 90 equals 100 + accuracy - defense and the measured boundary:
  roll 90 hits and roll 91 misses.
- An absorbed attack skips one draw.  Chip 227 uses 2 draws at 2807 and 1
  draw at 3789.  This is not confirmed for an ordinary chip.

## 8. Limits

- One layout family: Navi 200 against Navi 201.
- Seven seeds: 1A2B, 2B3C, 3F40, A7C3, 5D18, 6B12 and 7704.
- The 145 samples use slot 1 only. The `blind-D` label identifies a
  post-correction check with the previously observed 6B12 opening.
  Only A7C3 and 5D18 count as successful first-pass blind predictions.
- A same-turn follow-up after a 201 attack is not observable.  Navi 201 is
  the last actor of the turn.
- Roll 91 rests on one natural control row (edge-7704); it is not a blind seed.
- The chain run uses the Navi chip 227, not an ordinary attack chip.
- The barrier state conclusion uses the round-17 blank-row result.
- The chain run does not explain the draw count of the absorbed 227 attack.
- This round assigns no code address.  The word, the gauge, the HP, the SP
  and the stage addresses come from earlier rounds.
- The sample does not include the C4E7 layout.  Only the divergence record
  refers to it.
