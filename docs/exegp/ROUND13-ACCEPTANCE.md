# A89J round 13 — acceptance summary

Round 13 connects the end of the three player/opponent pairs to the next
selection.  The checked primary route is the [R12 188 + 31 route](ROUND12-ACCEPTANCE.md)
with the E2EA start word.  It starts at frame 2419 and follows the route
through the second selection at 6797 and the third selection at 9809.  All
numbers below use the [round-13 continuity note](notes/round13-continuity.md).

## 1. The continuous path

Absolute frame is the mGBA `frameCounter()` value.  Battle-relative frame is
`frame - 2419`.  The first A pulse is at absolute 2420.  The run uses A held
for one frame at 2420 + 31 k and released on all other frames.  Values are
read after the frame.

| frame | r | event | `0x020070F8` | Navi HP (player/opponent) | field | other state |
|---:|---:|---|---:|---|---:|---|
| 2807 | 388 | record 12, chip 4, 1 draw | B957 -> 9762 | 500/500 -> 470/500 | 0 | r5 chip HP 120 -> 90 |
| 3355 | 936 | record 0, chip 188, 1 draw | 9762 -> CEB8 | 470/500 -> 470/500 | 0 -> 6 | SP 0: 60 -> 0 |
| 3633 | 1214 | record 2, chip 31, 3 draws | CEB8 -> E33D | 470/500 -> 470/410 | 6 | r12 chip HP 40 -> 0 |
| 4290 | 1871 | record 14, chip 119, 1 draw | E33D -> 1534 | 470/410 -> 470/460 | 6 | SP 14: 130 -> 0 |
| 4595 | 2176 | record 5, chip 68, 1 draw | 1534 -> E82D | 470/460 -> 470/400 | 6 | r14 chip HP 80 -> 20 |
| 5215 | 2796 | record 11, chip 239, 4 draws | E82D -> 22A9 | 470/400 -> 440/400 | 6 | SP 11: 50 -> 0 |
| 5524 | 3105 | record -1, chip 200, 3 draws | 22A9 -> 8B44 | 440/400 -> 440/350 | 6 | r14 chip HP 20 -> 0; SP -1: 30 -> 0 |
| 6150 | 3731 | field phase, 1 draw | 8B44 -> 387C | 440/350 -> 420/330 | 6 | 0: 10->0, 2: 130->110, 5: 90->70 |
| 6796 | 4377 | turn-end SP restore, 0 draws | 387C | 420/330 | 6 | SP restored: -1,0,2,5,11,12,14 |
| 6797 | 4378 | selection 2, 8 draws | 387C -> 2F8F | 420/330 | 6 | slots 1/3/6,1/3/7 -> 1/3/7,1/4/8 |
| 7085 | 4666 | record 2, chip 31, 3 draws | 2F8F -> DE81 | 420/330 -> 420/240 | 6 | SP 2: 90 -> 0 |
| 7601 | 5182 | record 15, chip 5, 1 draw | DE81 -> 691C | 420/240 -> 370/240 | 6 | r6 chip HP 40 -> 0; SP 15: 100 -> 0 |
| 8257 | 5838 | record 11, chip 239, 4 draws | 691C -> 1D5A | 370/240 -> 370/240 | 6 | damage 0; SP 11: 50 -> 0 |
| 8686 | 6267 | record -1, chip 200, 3 draws | 1D5A -> F39D | 370/240 -> 370/190 | 6 | r15 chip HP 70 -> 20; SP -1: 30 -> 0 |
| 9307 | 6888 | field phase, 1 draw | F39D -> F585 | 370/190 -> 350/170 | 6 | 2: 110->90, 15: 20->0 |
| 9808 | 7389 | turn-end SP restore, 0 draws | F585 | 350/170 | 6 | SP restored: -1,2,11,15 |
| 9809 | 7390 | selection 3, 8 draws | F585 -> 1DA5 | 350/170 | 6 | slots 1/3/7,1/4/8 -> 2/5/9,2/5/8 |

The 184 control uses the same edits except `0x02007480 = 184`.  Its turn-1
actions match through 5524.  At 6150 the lava field phase subtracts 50 from
both Navi HP (440/350 -> 390/300) with one draw 8B44 -> 387C and no selected
program HP change.  Its SP restore is at 6423 and selection 2 at 6424, which
also gives 2F8F and slots 1/3/7,1/4/8.  After that the field-1 route diverges
and is not predicted.

The field switch at 3355 is a selected record action (chip 188, one draw).
The field damage at 6150 and 9307 is `gApplyFieldPhase` at 0x0802F684 after
the tail actions.  The field byte is already 6 and does not change there.

## 2. Draw derivation and checks

The predictor starts from 0xE2EA and consumes these draws without reading a
measured later word:

- selection 1 reads 8 and gives B957.
- turn-1 action draws 1,1,3,1,1,4,3,1; selection 2 reads 8 and gives 2F8F.
- turn-2 action draws 3,1,4,3,1; selection 3 reads 8 and gives 1DA5.

Thus 31 draws from E2EA give 2F8F, and 20 more give 1DA5.  The checker
recomputes every step.  The start word and the frame-2419 opening records are
the only numeric inputs.  No measured turn-2 or turn-3 word enters the
predictor.

The independent inputs are: four A-cadence variants (period 29,30,32,33 at
first frame 2420), the 184 field control, and one frozen blind route
(188 + 30, E2EA, slot 3 <-> slot 8).  All four rhythm variants give the same
ten-event state sequence and selection-2 result at frames 6660, 6716, 6874
and 6980.  The blind prediction was written before its run; its SHA-256 is
`4dae1e2c19c0fba4d178a6797b5c6b45cd9a4115b93bf0ed7613289c464f5d22`,
and the ten-event run matched.

## 3. Random calls and Navi actions

The dynamic LR at 0x0803FDCA for each primary frame is in the sample.  Every
ordinary action starts with 0x0802EDEB.  Chip 31 adds 0x0802F2E1 and
0x0802C8F9.  Record 11 adds 0x0802F1DB, 0x0802F239 and 0x0802F2E1.  Record -1
adds 0x0802F1DB and 0x0802F239.  The field phase has one LR 0x0802EDEB.  The
six common selection draws return to 0x08028FD1; the two last ones are
0x0802EAD9 and 0x0802EBA3.  These last two consumers remain unknown.

Record 11 is the ordinary opponent Normal Navi action (chip 239, 4 draws,
damage 30 or 0 by `adv(word,4) % 99 + 1` <= 81; no chip target).  Record -1 is
the player Charge Shot (chip 200, 3 draws, damage = its AP, and it also hits
the last positive-HP selected record).  In the baseline run the press-101
(frame 5555) and press-230 (frame 9555) events are both record -1, chip 200,
3 draws, -50 and chip HP targets 12 and 13.  A direct record -1 AP write at
0x0200B836 makes both 101 and 230 use that AP; the old round-5 claim that
press 101 does not use chip-200 AP conflicts with this measurement.

State across the turn boundary: field, HP, dead records and the live word
persist; SP returns to the opening value for the current selection plus
records -1 and 11; the slot bytes change only at the selection frame; a
record -1 AP write is restored to 50 at the turn boundary.

## 4. Offline check and reproduction

```sh
python3 -B scripts/exegp_round13_check.py
python3 -B scripts/exegp_round13_check.py --tamper-test
python3 scripts/exegp_round13_capture.py --rom "$ROM" \
  --save "$SAVE" --out "$OUT"
```

The check matches 17 primary events, 10 control events, 4 rhythm cases, 10
blind events and 20 baseline evidence rows.  The tamper test rejects six
mutations.  The capture script reproduces the event arrays from a temporary
ROM and save copy, and hashes both sources before and after the run.

The checked coverage is through the third selection (9809).  The first
turn-3 action at 10123 also matches; frame 10640 is the first divergence
(the simulated next action is record 1 chip 52, one draw to 9C56; the game
has two draws from 1D58 to 92D1 and stage 03000501).  Slot-In trigger,
record choice, R/L windows and the gauge are not solved.  Only the baseline
record 21 MiniBomb insertion and the 184 record 22 insertion are recorded.
No new KO or winner test is added in this round.
