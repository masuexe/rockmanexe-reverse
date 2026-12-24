# A89J round 21: chip 36 third-draw target, turn scale and new-seed prediction

Continuation of [round 20](round20-swords.md).  Field 0, 200 vs 200.
Sample: `docs/exegp/samples/round21-swords/samples.json` (15 probes) plus
`prediction.json` (two new-seed rows).

## Reproduction and frame convention

Use the R17/R20 opening: at 2419 install both record sets, then pulse A
for one frame at 2420 + 31k.  Frame N means that the key mask for frame N
is set, then one runFrame call: c.frames() reads N after that call and
N-1 before it.  The probe state is saved after frame 3137
(`state_before.frames` = 3137).  The write is made at c.frames() = 3137
and the next runFrame has `action_frame` = 3138 = the R20 frame number.
The old rows reported state_frame 3138 and event.frame 3139 because the
counter after the call was used for both: the numbers were one higher.
`opening2807` is a separate 200 vs 200 empty-grid snapshot at
c.frames() = 2806, before its 2807 action.

Run this block from the worktree root, with SAITO_EXEGP_ROM and SAVE set
to one-time copies of the image and the test save.  The predict --check
step only recomputes the word chain from the pre-action state; the full
check is exegp_round21_swords_check.py --dir.

```sh
D=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/exegp_round21_swords.py --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/samples.json"
python3 scripts/exegp_round21_swords_predict.py --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/prediction.json"
python3 scripts/exegp_round21_swords_predict.py --check "$D/prediction.json" --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/unused.json"
python3 scripts/exegp_round21_swords_check.py --dir "$D"
```

The prediction script writes a frozen file per seed before its runFrame:
`$D/freeze-6D2B.json` and `$D/freeze-8E4F.json`.  Each holds seed,
state_frame, state_before and prediction only (no actual).  It then reads
the frozen file back to compare the next actual.  It uses the capture
functions opening/install/advance/snapshot/event_after and the sample
base layout.  These are the same two prior-round seeds: this is a
re-check, not a fresh blind test.

The script uses a TemporaryDirectory for the ROM/save copies and takes
both paths from the command line.  `state_before` and every
`state_after_write` carry word, turn, stage, gauge, defense, barrier
(null: no 145 program is installed), paths and 24 [record, HP, SP] rows.
Each probe lists its writes (address, width, field, before, to) and the
event (frame, word before/after, draws, actor, targets, chip_hp, chip_sp,
navi_hp, gauge before/after).  The `writes.before` value was read from
the restored memory and the state comparison checks the neighbours.

## 1. The third draw selects the path index

At the state the right path is [1,3,7].  With the word rewritten for the
frame, the last (third) draw modulo 3 equals the extra-target path index:

| probe | word in | word after | draws | target record (slot) | index | last%3 |
|---|---:|---:|---:|---|---:|---:|
| s36-base | CEB8 | E33D | 3 | 12 (slot 1) | 0 | 0 |
| s36-idx1-w0003 | 0003 | 8245 | 3 | 14 (slot 3) | 1 | 1 |
| s36-idx2-w0005 | 0005 | 7C46 | 3 | 18 (slot 7) | 2 | 2 |

`s36-idx0-w0001` repeats index 0 (word 0001 to 8844).  The hit branch
also changes the Navi 11 (500 to 470) in all four rows.
SP 0 does not exclude a slot: at the base state the record 12 has SP 0
(it acted at 2807) and is still hit; `s36-sp0-index0` writes SP 0 and is
also hit.  A HP-only dead slot (`s36-dead-hp0-index0`: HP 60 to 0, ID
kept) and a fully zero empty slot (`s36-empty-index0`: six fields to 0)
each still consume 3 draws (word after E33D) but change only the Navi:
no re-draw and no chip hit.  The two are different constructions.
A miss by accuracy (word 0002, `s36-miss-w0002`) has 2 draws and no HP
change, so it does not take the third target draw.

## 2. Turn multiplier, cap and the turn-10 byte write

The turn byte 0x0200B82C is written to t at c.frames() = 2806 (action
frame 2807), with right Navi HP set 2000 (before -> to in writes):
damage is 30 x t: t=1 30,2 60,4 120,10 300,20 600,34 1020,100 ends at 0
(3000 expected).  So no cap is seen at 34; the older "999" was only the
999-HP target clipping (damage >= 999 is all it proved).  The state has
both gauge +5 per actor (cap 100) and no change otherwise.  Turn 10 = 300
is a byte-write intervention, not a natural turn-10 action.  At t=100 the
word has 4 draws: the 3 normal + 1 KO extra draw after HP becomes 0.

## 3. New-seed prediction

Two old seeds 6D2B and 8E4F (not 51C0..51C5).  From the pre-action
snapshot (c.frames() 4501 / 5627) the prediction was frozen before its
run: action frame 4502 / 5628, turn 2, word 2E3D->D4EB / 354F->9E5A,
draws 3, target index 0 (slot 1, record 12 60 to 0) / 2 (slot 9, empty),
hp 11 450 to 390 (30 x 2), SP 0 30->0, gauge 15->20 / 25->30.  Both seeds
match all fields; the paths differ (6D2B [1,3,6], 8E4F [2,5,9]).
For 8E4F the target slot 9 is empty: there is no HP change; its index 2
is inferred from the word chain and path only (not from an observed
slot change).  The frozen content is in $D/freeze-6D2B.json and
$D/freeze-8E4F.json.

## 4. Limits

Only E2EA snapshot state 3138 for the index row; the two prediction
seeds are 6D2B/8E4F (same seeds and pre-state as before, not blind).
No other paths/seeds; no barrier; turn 10 is a write; 201/37/38 not covered.

Files: `scripts/exegp_round21_swords.py`, `scripts/exegp_round21_swords_check.py`,
`scripts/exegp_round21_swords_predict.py`,
`docs/exegp/samples/round21-swords/samples.json`,
`docs/exegp/samples/round21-swords/prediction.json`, this note.
