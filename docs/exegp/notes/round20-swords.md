# A89J round 20: sword chips 36, 37 and 38 as ordinary-slot chips

Recorded 2026-12-23. Measured on the Japanese A89J image, field 0, 200 against 200.  Left slot 1
holds the tested chip; all other slots are empty unless a run says otherwise.
The right Navi is 200.  All 32 runs use empty R/L sockets and field 0.

## 1. Setup, initial snapshot and reproduction

Use the [round 17 opening](round17-neutral-navis.md#capture).  At frame 2419
install both complete record sets, empty records included.  Take each record
from the 16-byte catalog rows at 0x082A1AE0: id | accuracy<<8, HP, SP, AP,
effect, zero.  Write the defense byte at 0x0200B818 / 0x0200B819 from the
Navi row.  Then pulse A for one frame at 2420 + 31k.

Check the published sample offline with
`python3 scripts/exegp_round20_swords_check.py --dir docs/exegp/samples/round20-swords`.

The sample is `docs/exegp/samples/round20-swords/samples.json` (32 runs).
After install, before the first frame, each run stores an `initial` block:
frame (2419), word, gauge, both defense bytes, actual paths, paths_pred
(paths_of(seed) from the round-6 rule), paths_read_frame (2419), and hp_sp
(24 [record, HP, SP] rows).  The actual paths equal paths_pred in every run
and are readable at frame 2419.  All defense pairs read [89,89], both gauge
bytes 0, and all sockets zero: these are constants in this group.

An event carries: frame, turn, stage, word before/after, draws, gauge
before/after, actor, navi_hp, chip_hp, chip_sp and targets.  A target is
[side, physical slot] = divmod(record + 1, 12).  The record index stays in
chip_hp, chip_sp and actor.  targets is derived from chip_hp: an HP change
proves only that HP changed, not a hit and not an internal order.  Turn 1
starts at the first event and a selection event with positive draws
increments the turn.

## 2. Chip 36 (改装剑) — turn-scaled damage

E2EA, empty right grid, left slot 1 = 36.  Record 0 acts at frame 2807 for
30 damage on the right Navi (500 to 470) and spends its SP 30.  It next
acts at 7457 (turn 4) for 120 (320 to 200).  30 x 1 and 30 x 4 fit damage =
30 x turn number.  In this run the turn-1 and turn-4 selection paths
contain slot 1; the other turn paths do not and record 0 does not act.
The same first-action damage returns for seeds 428D and 9E17/1234 (see 6).

A high-HP probe (both Navi HP 500 -> 999 at frame 2419; edit recorded in
the sample) shows turn 4 = 120 again and a turn 9 use at 14587 with two
draws and no damage.  We did not reach a damage cap.  No separate use
counter was observed.

The sparse right grid [1,0,7,0,0,19,23,0,0] at 3138 adds: 30 to the right
Navi and 30 to record 12 (right slot 1, HP 60 to 30).  Only that record
changed.  A candidate target is the first living selected program; the
sample does not separate first from a random draw.

## 3. Chip 37 (村正) — damage from missing HP

With left slot 1 = 37 the 200 Navi starts at HP 500 (catalog 500).
At frame 2807 record 0 deals 10 (500 to 490) and spends SP 10.
Re-measured probes set only the left (acting) Navi HP at frame 2419 and
leave the right Navi at 500: edit before [500,500], after [x,500] in the
sample.  The table covers only the sampled values:

| HP before | 490 | 450 | 400 | 300 | 250 | 100 | 50 | 10 | 1 | 499 | 498 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Damage | 10 | 50 | 100 | 200 | 250 | 400 | 450 | 490 | 490 | 0 | 0 |

For HP 10 to 490 the damage equals 500 minus HP.  At 1 HP the damage was
490 (not 499); at 499/498 it was 0.  Those edges are unresolved: at 499
and 498 the first action has 3 draws and no HP change (a miss or a
zero-damage hit is not separated - do not define no HP change as a miss).
On the sparse run at 3138, HP 440 (missing 60) gives 60 to the right Navi
and 60 to record 12 (60 to 0).  All numbers above are from single-side HP
probes and do not use a target HP to cap damage.

## 4. Chip 38 (变化剑) — not resolved

E2EA empty right grid: record 0 acts at 2807 for 70 (500 to 430, four
draws, SP 20), at 7457 for 90 (280 to 190) and at 10743 for 70 (90 to 20).
On the sparse right grid at 3138 it deals 180 to the right Navi and 150 to
record 14 (right slot 3, 150 to 0), four draws.  The values vary.  The
action draws 4 where a 200 attack draws 3.  We record the observations
only; no formula is established.

## 5. Re-capture, independence and limits

Seeds 428D and A731 were re-captured for all three chips (empty and sparse)
but were used before: they are not a blind check.  The two new seeds 9E17
and 1234 are the only blind check; it covers the 36 first-action branch
only (section 6).

No seeded prediction exists for 37/38.  Limits: field 0, 200 vs 200, left
slot 1 only, empty or the sparse grid only.  No confirmed miss for 37, no Barrier,
no second seed for the 37 HP table.  Next probes: a forced-miss word for
37, a dead first path slot for 36, a branch sweep for 38.

## 6. Frozen prediction: the 36 first action

Before the new-seed run, `exegp_round20_swords_predict.py --mode freeze` wrote
`prediction.json` from the seed only: initial word = adv(seed,8), path =
paths_of(seed); for the two seeds whose turn-1 path contains slot 1, the
first action is record 0 at frame 2807 with 3 draws, word_after
adv(seed,11), damage 30 (11: 500 to 470) and SP 30 goes to 0.  Seeds 9E17
and 1234 were chosen because their path contains slot 1.  Actual capture:
both match every predicted field (2/2 seeds, 12/12 fields per seed).
This is the hit branch only and only these two seeds: do not infer that
any seed with slot 1 in its path always hits.  No other event was
predicted.

For a fresh capture, set `ROM` to the A89J image path and `SAVE` to the
test save path used for the round 17 opening.

```sh
D=$(mktemp -d)
python3 scripts/exegp_round20_swords_predict.py --mode freeze --seeds 9E17,1234 --out $D/frozen.json
python3 scripts/exegp_round20_swords.py --rom "$ROM" --save "$SAVE" --out $D/samples.json
python3 scripts/exegp_round20_swords_check.py --dir $D
python3 scripts/exegp_round20_swords_predict.py --mode compare --seeds 9E17,1234 --samples $D/samples.json --out $D/compare.json
```

Use a fresh temp dir for a re-sample and point --dir at the same directory,
not only at the shipped sample.  A fresh --mode compare recomputes the
prediction from the seeds; it is not a check of the shipped frozen
prediction.json file.

## 7. Files

- `scripts/exegp_round20_swords.py` — capture (32 routes).
- `scripts/exegp_round20_swords_check.py` — offline checker.
- `scripts/exegp_round20_swords_predict.py` — frozen prediction generator.
- `docs/exegp/samples/round20-swords/samples.json` — the sample.
- `docs/exegp/samples/round20-swords/prediction.json` — frozen prediction and comparison.
- `docs/exegp/notes/round20-swords.md` — this note.
