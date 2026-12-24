# A89J round 21: Navi 203 fifth draw, target path index, new-seed prediction

Continuation of [round 20](round20-navis.md).  Field 0: 200 on the left
against 203 on the right, sparse right/left grid [1,0,7,0,0,19,23,0,0],
all R/L sockets empty.  Sample
`docs/exegp/samples/round21-navis/samples.json` (7 probes) plus
`prediction.json` (two new-seed rows).

## Reproduction and frame convention

Use the R17/R20 opening: at 2419 install, then A at 2420 + 31k.  Frame N
means the key mask for N is set and one runFrame is called: c.frames()
reads N after the call and N-1 before it.  The probe state is saved after
frame 5431 (`state_before.frames`=5431); the write is at c.frames()=5431
and the next runFrame has `action_frame`=5432 (the R20 frame number).  The
old pairs 5432/5433 were one high because the counter after the call was
used for both.  `opening2807` is a separate 200 vs 203 empty-grid
snapshot at c.frames()=2806.

Run this block from the worktree root, with SAITO_EXEGP_ROM and SAVE set
to one-time copies of the image and the test save.  The predict --check
step only recomputes the word chain from the pre-action state; the full
check is exegp_round21_navis_check.py --dir.

```sh
D=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/exegp_round21_navis.py --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/samples.json"
python3 scripts/exegp_round21_navis_predict.py --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/prediction.json"
python3 scripts/exegp_round21_navis_predict.py --check "$D/prediction.json" --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/unused.json"
python3 scripts/exegp_round21_navis_check.py --dir "$D"
```

The prediction script writes a frozen file per seed before its runFrame:
`$D/freeze-2A17.json` and `$D/freeze-4C83.json`.  Each holds seed,
state_frame, state_before and prediction only (no actual).  It then reads
the frozen file back to compare the next actual.  It uses opening/install/
advance/snapshot/event_after with the sample base layout.  These are the
same two prior-round seeds: this is a re-check, not a fresh blind test.

The script takes --rom/--save and copies them inside a TemporaryDirectory;
no absolute path is in any file.  `state_before` / `state_after_write`
have word, turn, stage, gauge, defense, barrier (null: no 145), paths,
24 [record,HP,SP] rows.  Every probe lists writes (address, width, field,
before, to) and the event fields including targets, chip_hp, chip_sp,
navi_hp, gauge before/after.

## 1. The fifth draw selects the path index

Defender path [1,3,6].  The last (fifth) draw modulo 3 equals the extra
target path index:

| probe | word in | word after | draws | target record (slot) | index | last%3 |
|---|---:|---:|---:|---|---:|---:|
| n203-base | FAA6 | 387C | 5 | 0 (left slot 1) | 0 | 0 |
| n203-idx1-w1000 | 1000 | 5416 | 5 | 2 (left slot 3) | 1 | 1 |
| n203-idx2-w0001 | 0001 | 05DE | 5 | 5 (left slot 6) | 2 | 2 |

The hit branch changes the left Navi (-1) 370 to 310 in all three rows.
At base record 0 has SP 0 (already acted) and is still hit.
`n203-dead-hp0-index0` (HP 60 to 0 only) and `n203-empty-index0` (all six
fields zero) both use 5 draws and change only the Navi: no re-draw.
`n203-sp0-index0` writes SP 0 and is still hit.
A miss was forced by writing the left defense BYTE
0x0200B818 as 8-bit 89 to 95 (not 16-bit; the right defense 0x0200B819
stays 93) plus word 0002: 4 draws and no HP change.  A miss drops the
fifth/target draw.

## 2. New-seed prediction

Old seeds 2A17 and 4C83 (not 51C0..51C5).  From the pre-action snapshot
(c.frames() 3571 / 4191) predict then compare: action frame 3572 / 4192,
turn 1, word 88E2->183C / 11EF->CFAF, draws 5, target index 0 (slot 1,
record 0 60 to 0) / 1 (slot 3, record 2 150 to 90), hp -1 500 to 440,
SP 11 40->0, gauge 10->15 / 15->20.  Both match, and their paths differ
([1,4,7] / [1,3,7]).  The frozen content is in $D/freeze-2A17.json and
$D/freeze-4C83.json.

## 3. Limits

One E2EA state at 5432, three word values; prediction seeds 2A17/4C83
are the same as the prior check (not blind); no other path, seed or
matchup; barrier not tested; items 201/37/38 not covered here.

Files: `scripts/exegp_round21_navis.py`, `scripts/exegp_round21_navis_check.py`,
`scripts/exegp_round21_navis_predict.py`,
`docs/exegp/samples/round21-navis/samples.json`,
`docs/exegp/samples/round21-navis/prediction.json`, this note.
