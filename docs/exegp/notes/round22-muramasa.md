# A89J round 22: chip 37 (Muramasa) — missing-HP damage

Field 0, 200 vs 200.  Left slot 1 holds chip 37; the right grid is empty
unless stated.  Sample: `docs/exegp/samples/round22-muramasa/samples.json`
(40 probes).  Prediction: `docs/exegp/samples/round22-muramasa/prediction.json`
(two new frozen seeds) plus `freeze-1007.json` and `freeze-100B.json`.
This extends [round 20](round20-swords.md) section 3.

## Reproduction

Run from the worktree root.  `$SAITO_EXEGP_ROM` and `$SAVE` are one-time
copies of the image and the test save; `D` is a new empty directory.
Frame N means: set the key mask for N, then one runFrame.  c.frames()
reads N after the call and N-1 before it.  The round-17 opening gives
the standard 2419 install; the A pulse is at 2420 + 31k.

```sh
D=$(mktemp -d)
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/exegp_round22_muramasa.py --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --out "$D/samples.json"
python3 scripts/exegp_round22_muramasa_predict.py --mode freeze --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --freeze-dir "$D"
python3 scripts/exegp_round22_muramasa_predict.py --mode verify --rom "$SAITO_EXEGP_ROM" --save "$SAVE" --freeze-dir "$D" --out "$D/prediction.json"
python3 scripts/exegp_round22_muramasa_check.py --dir "$D"
python3 scripts/exegp_round22_muramasa_check.py --dir "$D" --tamper
```

The freeze step computes only from the pre-action state and writes
`$D/freeze-1007.json` and `$D/freeze-100B.json` before any action runs.
The verify step reads those files, rebuilds the same pre-action state,
runs one frame, and compares.  `freeze_sha256` in prediction.json is the
sha256 of the frozen file.  The old 7B3D/5E7B rows are kept only under
`historical_controls`; they are ordinary old controls, not frozen
predictions.

Every probe stores `state_before` (frames, word, turn, stage, gauge,
defense, barrier null = no 145, paths, 24 [record,HP,SP] rows), its
`writes` (address, width, field, before, to), `state_after_write` and the
one action event (frame, turn, stage, word before/after, draws, actor,
chip_hp, chip_sp, targets, gauge before/after, navi_hp, kind).  Write
`before` values were read from the restored memory.  Every write also
stores a `window` readback: frame, addr-1, width+2 and the raw hex bytes
before/after.  The centre decodes to `before`/`to` and both neighbours
are equal.  The verify step records the same window check for the 1007
HP write under `actual_evidence.window_checks` in prediction.json.  The
base state is captured after frame 2806 (empty layout; action frame
2807) or after 3137 (sparse layout; action 3138).

## 1. Missing-HP boundary, floor, hit vs miss

All rows below use the known hit word (state word B957, no word write)
at state 2806 / action 2807.  The HP write is applied at state 2806
(2 bytes at 0x0200B832 for record -1), not at 2419.  A hit has 3 draws
and actor 0; SP 10 -> 0.

| HP before | 500 | 499 | 498 | 491 | 490 | 489 | 481 | 480 | 479 | 11 | 10 | 9 | 1 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| damage | 10 | 0 | 0 | 0 | 10 | 10 | 10 | 20 | 20 | 480 | 490 | 490 | 490 |

For missing 10..499 the damage is 10 * floor(missing / 10): missing
10->10, 11->10, 19->10, 20->20, 21->20, 489->480, 490->490, 491->490,
499->490.  Missing 1, 2 and 9 give 0; these are still hit rows: they
have the same 3 draws and word chain as HP 490 (B957 -> 7CCD).  One
point does not fit the floor rule: at full HP 500 the damage is 10
(not 0).  We report that observation without a formula for it.

The hit boundary also explains the forced-miss control.  Chip 37
accuracy is 61, so cutoff = 100 + 61 - 89 = 72.  The value after two
draws modulo 99 plus 1 is the roll.  Seeds 1007 and 100B (section 4)
miss with defense 89: rolls 97 and 77.  Thus a miss needs only the
random word, not a defense change.  The boundary-miss probes that write
defense_right 0x0200B819 89->99 (1 byte) and word 0001 are a separate
controlled contrast (cutoff 62); its result (2 draws, no HP, SP 10->0)
is limited to that condition.

## 2. Extra-target draw order and pre-hit

At the sparse E2EA state before 3138 (left HP 440, paths
[[1,3,6],[1,3,7]]) the 37 action has 3 draws and also damages one
program.  Rewriting the word gives the same index rule as chip 36:
the last (third) draw modulo 3 is the index in the defender path, i.e.
state paths[1] = [1,3,7] (not the attacker's paths[0]).

| probe | word in | word after | last%3 | target record (slot) | chip_hp |
|---|---:|---:|---:|---|---|
| x37-base | CEB8 | E33D | 0 | 12 (slot 1) | 11 500->440, 12 60->0 |
| x37-idx0-w1 | 0001 | 8844 | 0 | 12 (slot 1) | same |
| x37-idx1-w3 | 0003 | 8245 | 1 | 14 (slot 3) | 14 150->90 |
| x37-idx2-w10 | 000A | ED5C | 2 | 18 (slot 7) | 18 40->0 (target HP caps) |

The extra target is damaged too.  The base row is also the "hit before
attack" case: at 2807 record 12 dealt 60 to the left Navi (500->440),
so at 3138 its HP is 440 and the damage is 60 = 10*floor(60/10).  The
damage follows the current HP, not the start-of-turn HP.

## 3. Max-HP basis, upper bound, KO

We changed the attacker to Navi 203 (catalog HP 550) with slot 1 = 37.
With HP 550 -> 10 (full-HP point), 549 -> 0, 540 -> 10, 500 -> 50.
At the sampled missing-HP points this is 10*floor((550 - HP)/10).  At
HP 500 the 200 attacker gives 10 (500 -> 490) and HP 499 gives 0; the
203 attacker gives 50 at HP 500 and 10 at HP 550.  Thus the rule uses
the attacker's own max HP.  The floor expression is not claimed at the
full-HP points beyond these observations; both fresh predictions are
misses, so no hit-damage branch is validated there.  With target HP
written to 999 (not truncated):
200 HP 1 gives 999 -> 509 (490 damage), 203 HP 1 gives 999 -> 459
(540 damage).  The highest damage measured is 540.  Do not call this
an upper limit: Navi 211 has HP 600 and was not tested (we did not
expand to other Navis).  Do not read a cap from a 500-HP target:
h203-11/10/1 with target 500 end at 0 and stage 04000301 (KO rows).
KO probe: attacker HP 1, target HP 490 gives 490 damage at 2807, stage
04000301, 4 draws (3 + 1 KO extra), 11 490->0, turn 1.

## 4. Frozen prediction: two fresh unused seeds

Seeds 1007 (HP written 500 -> 480 at state 2806) and 100B (HP 500)
were never measured before; they avoid R20/R21 seeds, 51C0..51C5 and
6200..62FF.  From the pre-action state 2806 the prediction was written
to freeze-1007.json / freeze-100B.json before any action ran.  Both
are misses: cutoff 72, rolls 97 (1007) and 77 (100B) > 72.  The
prediction is: action 2807, turn 1, actor 0, stage 03000301, hit
false, draws 2, word CAEB->862E (1007) / AE40->BB78 (100B), damage 0,
chip_hp [], chip_sp [[0,10,0]], gauge [0,0]->[5,5], navi_hp
[480,500] / [500,500], targets [].  Both match every actual field.
1007 is also the non-full-HP case (HP 480).  Freeze hashes:
1007 a17ab8e7eb150c04563935ccc15dfe98529a980e64ea8035fdfb4b58fce9ff2e,
100B 7b8ba62e1eb661b0f94959cd7deec12a0a559ef2f3d3c9958a90654fa1f06646.
The historical controls 7B3D and 5E7B predate this freeze procedure.
For both sets of runs, the model supplies the cutoff and roll. The
actual rows report HP loss from the emulator and infer hits from draw
counts. Earlier notes listed the attacker path for the controls.  The defender path is state paths[1]: [2,4,8] for 7B3D
and [2,5,8] for 5E7B.  For an empty slot the target index computed as
word_after%3 is algorithmic inference from the path, not an observed
target.

## 5. Limits

Only field 0, 200 vs 200 except the 203 max-HP probe; left slot 1
only; empty or one sparse grid; one seed for all boundary probes.
The full-HP 10 point is not explained.  No Barrier was tested; no other
chip, seed, HP-modifier or natural turn sequence.  The maximum 540 is
measured, not proven as a limit (Navi 211 has HP 600, untested).
Both new frozen seeds are misses, so the hit-damage branch (and any
non-full-HP hit) is not validated.  This is partial for the chip-37
mechanism.

## 6. Files

- `scripts/exegp_round22_muramasa.py` — capture (40 probes).
- `scripts/exegp_round22_muramasa_predict.py` — freeze and verify.
- `scripts/exegp_round22_muramasa_check.py` — offline checker (--tamper).
- `docs/exegp/samples/round22-muramasa/samples.json`
- `docs/exegp/samples/round22-muramasa/prediction.json`
- `docs/exegp/samples/round22-muramasa/freeze-1007.json`
- `docs/exegp/samples/round22-muramasa/freeze-100B.json`
- `docs/exegp/notes/round22-muramasa.md` — this note.
