# A89J round 22: chip 38 (変化剣) variable sword

Field 0, 200 vs 200.  Left slot 1 holds chip 38 (変化剣).  This continues
[round 20](round20-swords.md) section 4.  Sample:
`docs/exegp/samples/round22-variable/samples.json` (72 probes).  Prediction:
`docs/exegp/samples/round22-variable/prediction.json` and six
`freeze-<seed>.json` files.

## 1. Reproduction

Run this block from the worktree root.  ROM and SAVE are caller-supplied
paths to one-time copies of the A89J image and the test save.  The scripts
copy both into a TemporaryDirectory and store no local path.  The inputs are
identified by SHA-256: image
6c3ac853d06b0fa70d9ac5a0705841ddb4f0e06cd246894e60bcb1cf824ef025 and save
547c62986be41b522db80cf8fc5cdc747113bd719500c9d885a5a477c5ea8021.  The run
checked these checksums at the start and at the end.

```sh
: "${ROM:?set ROM to a one-time copy of the A89J image}"
: "${SAVE:?set SAVE to a one-time copy of the test save}"
D=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1
python3 -B scripts/exegp_round22_variable.py --rom "$ROM" --save "$SAVE" --out "$D/samples.json"
python3 -B scripts/exegp_round22_variable_predict.py --mode freeze --rom "$ROM" --save "$SAVE" --freeze-dir "$D"
python3 -B scripts/exegp_round22_variable_predict.py --mode verify --rom "$ROM" --save "$SAVE" --freeze-dir "$D" --out "$D/prediction.json"
python3 -B scripts/exegp_round22_variable_check.py --dir "$D"
python3 -B scripts/exegp_round22_variable_check.py --dir "$D" --tamper
```

The shipped sample and prediction are the output of these commands.
`--tamper` runs 42 negative cases and rejects all of them.  They include
missing files, duplicate seed, altered target, HP, SP, word chain, state,
writes, prediction and actual changed together, and the four same-group row
mismatches (v38-scan-00 from 01; v38-edge-0-out from in; v38-xempty-1 from
xdead-1; v38-ko-180 from 181) rejected by the per-id expected-intervention
rule.  The sample checker binds each id to its expected intervention (field,
address, width, value, order) and checks the six cleared fields of the empty
records; it does not accept a row copied from the same group.

The sample files hash: samples.json
b1786f504ec233a5e4c4776b286ecfa0f6ad64d4215498b32c7ac8b09b509b31; prediction.json
2600eb034204166056f4ca81fc9b701b1f22d6d58ef179676ba5006514f75b0d.

Frame N means: set the key mask for N, then one runFrame; `c.frames()` reads N
after the call and N-1 before it.  Use the round-17 opening; at 2419 install
both complete record sets (empty records included); an A pulse is one frame
at 2420 + 31k.  The empty-right-grid state is at frame 2806 (action 2807).
The sparse-right-grid state is at frame 3137 (action 3138); the right grid is
[1,0,7,0,0,19,23,0,0].  `state_refs` in the sample holds both full snapshots
(24 [record, HP, SP] rows, both paths, defense, gauge, word, turn, stage,
barrier null).  `opening_2419` holds the snapshot after the 2419 install.

Each probe loads a snapshot and advances one frame. The script applies
the listed writes before that frame in 71 probes. The `v38-xbase` control
uses the snapshot unchanged. A probe stores seed, state_frame, action_frame, state_before, state_after_write
(frames, word, turn, stage, gauge, defense, barrier null, paths, 24
[record, HP, SP] rows), writes (addr, width, field, before, to, window), and
one event (frame, turn, stage, word_before, word_after, draws, actor, chip_hp,
chip_sp, targets, gauge_before, gauge_after, navi_hp).  The window is the
addr-1, width+2 byte readback: the centre equals before/to and both neighbours
are equal before and after.

## 2. The variable branch is the second draw

For the state at 2806 (word 47447 = B957), replace the pre-action word W and
run one frame.  Let D1 = step(W), D2 = step(D1), D3 = step(D2), D4 = step(D3),
where step is the round-6 generator: t = (x + 0x8D94) * 5, then byte swap.

The word scan `v38-scan-00` to `v38-scan-1F` sets W = 0x00 to 0x1F.  For all 32
rows the branch index is D2 % 4.  The four branches are:

| branch index | damage | accuracy | cutoff = 100 + accuracy − 89 | matching catalog row |
|---:|---:|---:|---:|---:|
| 0 | 70 | 65 | 76 | 23 |
| 1 | 80 | 72 | 83 | 24 |
| 2 | 90 | 72 | 83 | 25 |
| 3 | 180 | 74 | 85 | 178 |

The damage and accuracy pairs equal the 16-byte catalog rows at
0x082A1AE0 + 16 * id (id 23, 24, 25, 178).  This is a match to catalog fields,
not a code read.

Examples from the scan: W = 0000 gives branch 3 and 180; W = 0001 gives branch 0
and 70; W = 0002 gives branch 1 and 80; W = 0007 gives branch 2 and 90.
A second, larger scan (words 0..0x3FF, not shipped) saw only these four damage
values: 70:205, 80:219, 90:213, 180:212, and no damage:175.

The hit boundary probes give the exact cutoff.  `v38-edge-<b>-in` puts the
after-3-draw roll at the branch cutoff and hits.  `v38-edge-<b>-out` puts it
at cutoff + 1 and misses:

| branch | in word | roll | out word | roll |
|---:|---|---:|---|---:|
| 0 | 01A9 | 76 | 00F1 | 77 |
| 1 | 014A | 83 | 0006 | 84 |
| 2 | 016B | 83 | 0167 | 84 |
| 3 | 00A8 | 85 | 00A4 | 86 |

`v38-def90-75` and `v38-def90-76` write defense_right 89 to 90 (1 byte): the
branch 0 cutoff falls from 76 to 75.  The word with roll 75 hits and the word
with roll 76 misses.  This supports cutoff = 100 + accuracy − defense.

## 3. Hit, miss, draws and the draw order

The accuracy roll is R = (D3 % 99) + 1.  If R <= cutoff, the action is a hit.
If R > cutoff, the action is a miss: 3 draws, no HP change, and SP 20 still
goes to 0.  A hit takes 4 draws.

The four draws of a hit are, in order:

1. D1: no observed branch, hit or target use.  This is the one ordinary draw
   per attempt from round 9.
2. D2: branch index = D2 % 4 (section 2).
3. D3: accuracy roll = D3 % 99 + 1 against the branch cutoff.
4. D4: target index = D4 % 3 (section 5).

The first 3 draws happen for both hit and miss.  A miss stops after D3.
A hit that makes the opposing Navi HP reach 0 takes one more draw (draws 5) and
stage 04000301.  Otherwise a hit has stage 03000301.  `v38-ko-180` (HP 180):
draws 5, stage 04000301, word_after D0E0.  `v38-ko-181` (HP 181) ends at 1 HP,
draws 4, stage 03000301.  `v38-ko-100` (HP 100) also has draws 5.

The action consumes SP 20 (record 0, 20 to 0) and actor is 0.  At the 2806
state both gauge values rise from 0 to 5; at the 3137 sparse state they rise
from [5,5] to [10,10].  These fields are the same on a miss.

## 4. Damage

On a hit the damage equals the branch damage in the table above (70, 80, 90 or
180).  It is not multiplied by turn: `v38-turn-4` writes the turn byte 1 to 4
and the same state word B957 still deals 70.  It is not capped by the target
HP: `v38-hp999` sets the right Navi HP to 999 and 999 falls to 929 (70 lost).
When HP is below the damage it stops at 0 (v38-ko-180).  Damage applies to the
opposing Navi (record 11) and, when the target slot is valid, to that record
too (section 5).  `v38-hp999` also shows the amount is a subtract, not a set.

## 5. Target, and empty / dead / already acted slots

On a hit the fourth draw gives the target index D4 % 3.  It indexes the
defender path `paths[1]` (three slot numbers) and the record is 12 + slot − 1.
At the sparse state `paths` is [[1,3,6],[1,3,7]].  The three indices point to
three different HP records:

| probe | word | branch damage | index | target record | chip_hp |
|---|---:|---:|---:|---|---|
| v38-xidx-0 | 0001 | 70 | 0 | 12 | 60 -> 0 |
| v38-xidx-1 | 000F | 90 | 1 | 14 | 150 -> 60 |
| v38-xidx-2 | 0000 | 180 | 2 | 18 | 40 -> 0 |

`v38-xidx-2` also separates the two paths: paths[0][2] = 6 (record 17) and
paths[1][2] = 7 (record 18).  The hit is record 18, so the target uses the
defender path, not the attacker path.  `v38-xbase` has no write (it is the
3137 sparse state without a word rewrite; its word is CEB8, branch 3,
index 1, record 14 150 -> 0, right Navi 500 -> 320).

Special slots, with the same word (v38-xidx-0 or -1) and one state edit:

- Dead slot: `v38-xdead-0` sets record 12 HP 60 to 0 and `v38-xdead-1` sets record 14
  HP 150 to 0.  The same 4 draws and the same word_after occur.  Only the Navi
  loses HP.  No second target and no re-draw.
- Empty slot: `v38-xempty-0` / `-1` zero the six fields (id_acc, hp, sp, ap,
  effect, zero) of record 12 / 14.  The result is the same as the dead slot:
  same draws, Navi only.
- Already acted: record 12 has SP 0 at the 3137 state (it acted at 2807) and
  `v38-xidx-0` still hits it.  `v38-xsp0-1` sets record 14 SP 80 to 0; the
  same word 000F still hits record 14.  SP 0 does not exclude a target.

`v38-xempty-0` writes the six fields to zero and then word 1; it has 7 writes.
The window of each write is recorded as its full byte window (address − 1,
width + 2), with the centre bytes equal to before/to and both neighbours
unchanged.  No probe changes a neighbour byte.

## 6. Frozen prediction: six new seeds

Six opening seeds were never used before: 947F, A5C6, E6FE, B020, E8E5, C3BB.
They avoid the round 20 and round 21 seeds, 51C0..51C5 and 6200..62FF.
Each gives a different opening path (paths_of the seed) whose player path
contains slot 1.

`--mode freeze` writes `freeze-<seed>.json` for each seed from the state at
2806 and the model only.  It executes no action.  `--mode verify` reads the
files back, rebuilds the state from the seed, runs one frame, and compares.
The frozen files are not written again.  The rows are:

| seed | word before | branch | damage | roll | cutoff | hit | draws | word after | target index |
|---|---:|---:|---:|---:|---:|---|---:|---|---:|
| 947F | 77C8 | 0 | 70 | 8 | 76 | yes | 4 | BDFB | 2 |
| A5C6 | 4A35 | 1 | 80 | 76 | 83 | yes | 4 | 5F17 | 1 |
| E6FE | 3DDA | 2 | 90 | 57 | 83 | yes | 4 | 9B50 | 1 |
| B020 | CB40 | 3 | 180 | 46 | 85 | yes | 4 | D23D | 1 |
| E8E5 | 6EB0 | 0 | 70 | 96 | 76 | no | 3 | 005F | - |
| C3BB | B394 | 1 | 80 | 93 | 83 | no | 3 | 45F8 | - |

All 6 rows match the measured fields: frame 2807, turn 1, actor 0, hit,
word_before, word_after, draws, damage, chip_hp, chip_sp, gauge, navi_hp and
targets.  The actual damage and hit come from the before and after snapshot HP
(hp_delta, hp_before, hp_after in actual_evidence), not from the prediction.
The four hit seeds cover the four damage branches; the two misses add miss
coverage.  target_index and target_slot stay in prediction only, listed in
inference_only_fields, and are not in actual or the measured match: the grid
is empty, so no chip HP change can witness a target.  They are an inference
from the word chain and the path.  Freeze hashes are in prediction.json.

A first candidate group (238D, 23A1, 282C, 216E, 2314, 243E) was discarded
before any freeze and is not a row.  Four of its seeds have a player path
paths[0] without slot 1.  One checked case, 238D, gave at 2807 actor -1 and 50
damage (the left Navi), not chip 38.  This failed probe is recorded here only.

## 7. Limits

- All numbers are observations on field 0, 200 vs 200, left slot 1 = 38, with
  empty or the one sparse grid at frames 2806 and 3137.  No code is read, so
  the rules are fitted, not proven.
- Only the four branches at this state are seen.  A fifth branch cannot be
  excluded.  The match of a branch to catalog rows 23/24/25/178 is a match.
- The role of draw 1 is not found; it is named after round 9 only.
- No Barrier is tested (barrier is null in every state).  Defense was changed
  only to 90 (one branch) and turn only to 4.  HP was changed only in the
  v38-hp999 and v38-ko-* probes.  No other Navi, chip slot, stage, element or
  seed was used.
- The target index uses paths[1].  We did not find a working edit of the byte
  path arrays; paths came from the opening seed or from the sparse state.
- Outcomes from the round 20 seeds E2EA/428D/A731 are prior data, not blind.
  Only the six seeds above are frozen predictions.
- The full 1024-word scan is a development check, not shipped.

## 8. Files

- `scripts/exegp_round22_variable.py` — capture (72 probes).
- `scripts/exegp_round22_variable_predict.py` — freeze and verify (six seeds).
- `scripts/exegp_round22_variable_check.py` — offline checker and --tamper.
- `docs/exegp/samples/round22-variable/samples.json`
- `docs/exegp/samples/round22-variable/prediction.json`
- `docs/exegp/samples/round22-variable/verification.json` — command results
- `docs/exegp/samples/round22-variable/freeze-947F.json`, `freeze-A5C6.json`,
  `freeze-E6FE.json`, `freeze-B020.json`, `freeze-E8E5.json`, `freeze-C3BB.json`
- `docs/exegp/notes/round22-variable.md` — this note.
