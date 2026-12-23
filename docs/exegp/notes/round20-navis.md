# A89J round 20: Navi 201 and 203 against 200

Recorded 2026-12-23. Measured on the Japanese A89J image, field 0.  Navi 201 and Navi 203 are
tested on the left and on the right against 200.  All R/L socket pairs are
empty; the ordinary grids are empty or the sparse grid
[1,0,7,0,0,19,23,0,0].

## 1. Setup, initial snapshot and reproduction

Use the [round 17 opening](round17-neutral-navis.md#capture) and install both
complete record sets at frame 2419 from the 16-byte rows at 0x082A1AE0.
Set both defense bytes from the Navi row.  Then pulse A for one frame at
2420 + 31k.  The sample is `docs/exegp/samples/round20-navis/samples.json`
(26 runs: 4 pairings x empty/sparse x seeds E2EA, 428D, A731; plus 2 new
prediction seeds).

Check the published sample offline with
`python3 scripts/exegp_round20_navis_check.py --dir docs/exegp/samples/round20-navis`.

After install, before the first frame, `initial` stores frame 2419, word,
gauge, both defense bytes, actual paths, paths_pred (paths_of(seed)),
paths_read_frame 2419, and hp_sp (24 [record, HP, SP] rows).  The actual
paths equal paths_pred in every run and are readable at 2419.  All gauge
bytes start 0 and all sockets zero: these are constants here.
An event has frame, turn, stage, word_before, word_after, draws, gauge
before/after, actor, navi_hp, chip_hp, chip_sp, targets.  A target is
[side, physical slot] = divmod(record+1,12).  targets is derived from
chip_hp only: an HP change is not proof of a hit.  Turn 1 starts at the
first event; a selection event with positive draws increments the turn.

## 2. Defense and order

The catalog defense bytes are 200 = 89, 201 = 95, 203 = 93; the initial
defense pair is [89,95] etc.  On the empty grids the higher-SP Navi acts
first: 200 (SP 30) before 201 (SP 20), and 203 (SP 40) before 200.
Of the 179 sampled 200 actions, 176 deal 50 to the opponent; the 3 settle
actions deal 20, 30 and 20 (nv-203-200-sparse-428D 10360, nv-201-200-sparse-
A731 8438, nv-203-200-sparse-A731 13988).  Do not say the 200 action always
deals 50.  203's 72 action events all deal 60.  No tied SP occurs here.

## 3. Navi 201: heal and damage, with counter-examples

At 200 vs 201 empty (E2EA): frame 2807 record -1 (200) does 50 to the
right Navi (400 to 350).  At 3355 record 11 (201) has two HP changes in
one event: left Navi 500 to 450 and its own HP 350 to 400.  The event
does not show their order.  In this empty pair 201 did not damage the
opponent in every turn: 4657, 9958, 12655, 15352 show only its own
350 -> 400.  Over all 26 runs, 201 actions: 88 include an opponent HP drop, 18 do not
(these 18 have only the self +50; their start HP is not always 350).  All
106 self-heal rows gain 50.  No heal above 400 was observed (catalog HP
400); this is not proof of a cap because a heal at a higher HP was not
tried.  We did not identify a miss; calling a no-HP-change action a miss
is not established.
A 201 kill with a heal also occurs: nv-201-200-sparse-E2EA at 14329 (actor
-1: left 50 to 100, right 20 to 0), nv-200-201-sparse-428D at 12562 and
nv-200-201-sparse-A731 at 11322, plus nv-200-201-empty-5C3A at 15073.
No 145 Barrier case was captured.

## 4. Navi 203: one extra target and draw counts

200 vs 203 empty: 203 acts first (SP 40 vs 30) and hits 60.  On the sparse
grid, 203 at 5432 (200 left) has 5 draws, deals 60 to the left Navi (370
to 310) and 60 to record 0 (left slot 1, 60 to 0); on the swapped side it
hits record 12 (right slot 1).  Such an extra chip record appears in 7
of 81 203 actor events.  81 = 72 action events (all 5 draws) + 9 settle
events (5 have 5 draws, 4 have 6: nv-203-200-sparse-E2EA 11394 and
nv-203-200-empty-E2EA / 428D / A731 13719).  Do not say "5 draws" for
every 203 event.
203 action often has no chip HP change (e.g. 8325, 5 draws).  This does
not show that an empty or dead slot was drawn; the target is unobserved.
The index that selects an extra target is not fixed by these runs: the
last draw modulo 3 agrees at 5432 but fails at other events.

## 5. Blind prediction, re-capture and limits

Seeds 428D and A731 were re-captured but were read before (not blind).
The two new seeds 5C3A and 7D21 check the 200 vs 201 empty first action:
before the run, `exegp_round20_navis_predict.py --mode freeze` wrote
`prediction.json` from the seed only: initial word = adv(seed,8); first
action at 2807 record -1, 3 draws, word_after adv(seed,11), damage 50 to
11 (400 to 350), SP 30 to 0, navi_hp [500,350].  Both seeds match 12/12 fields.  Coverage stops at this first action.
Limits: field 0, 201/203 only against 200, no 145 Barrier, no turned
field.  Next probes: a forced-word probe before a 201 action; 145 on the
target; sweep the 203 extra draw's 3 indices.

Prediction commands (from the worktree root; use a fresh temp dir for a
re-sample and point --dir at that same directory, not only at the shipped
sample).  The default seeds for this matchup are 5C3A and 7D21.

For a fresh capture, set `ROM` to the A89J image path and `SAVE` to the
test save path used for the round 17 opening.

```sh
D=$(mktemp -d)
python3 scripts/exegp_round20_navis_predict.py --mode freeze --seeds 5C3A,7D21 --out $D/frozen.json
python3 scripts/exegp_round20_navis.py --rom "$ROM" --save "$SAVE" --out $D/samples.json
python3 scripts/exegp_round20_navis_check.py --dir $D
python3 scripts/exegp_round20_navis_predict.py --mode compare --seeds 5C3A,7D21 --samples $D/samples.json --out $D/compare.json
```

A fresh --mode compare recomputes the prediction from the seeds; it is not
a check of the shipped frozen prediction.json file.

## 6. Files

- `scripts/exegp_round20_navis.py` — capture (26 routes).
- `scripts/exegp_round20_navis_check.py` — offline checker.
- `scripts/exegp_round20_navis_predict.py` — frozen prediction generator.
- `docs/exegp/samples/round20-navis/samples.json` — the sample.
- `docs/exegp/samples/round20-navis/prediction.json` — frozen prediction and comparison.
- `docs/exegp/notes/round20-navis.md` — this note.
