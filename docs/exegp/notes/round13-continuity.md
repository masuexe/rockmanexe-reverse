# A89J round 13 — turn-edge continuity and random-state carry

This note records the round-13 route.  The machine-readable data is in
[samples/round13/samples.json](../samples/round13/samples.json).  The offline
checker is `scripts/exegp_round13_check.py`.  The replay capture is
`scripts/exegp_round13_capture.py`.

## 1. Frame convention, inputs and sampling

The frame number is the mGBA `frameCounter()` value after one `runFrame` call.
The frame-2419 snapshot is the reference.  The table also gives
`r = frame - 2419`.  Read a state after the listed frame, before the next
input.  `word` is the u16 at `0x020070F8`.  `HP` is player/opponent Navi HP
from records -1 and 11.  `sp` lists record:before->after.  `chp` lists
non-Navi record:before->after for selected program HP.

The standard input sequence starts from a disposable copy of the research save:

- Load the save.  Run 200 frames.  Replay the fixed save -> battle-intro path
  with `exegp_dyn.REPLAY_STEPS` (these end at frame 926).
- Press A eighteen times (hold 1 frame, 30 blank frames).  The chip-folder
  snapshot is frame 1484.
- At frame 1484 write `0x02007480 = 188` (entry 0 -> setter 188) and swap the
  bytes at `0x02007470` and `0x02007471` (slot 2 <-> slot 3; the player
  selection 1-3-6 then has 188, 31, 68).
- Press B, A, A (1 frame held, 30 blank each).  The frames after these presses
  are 1515, 1546 and 1577.
- Run to frame 2265.  Write `0x020070F8 = 0xE2EA`.  Advance one frame to
  2266 (the turn-1 selection frame).  Run to the frame-2419 snapshot.
- From frame 2420 hold A for one frame every 31 frames: 2420, 2451, ... and
  no key on the other frames.  The capture sets the key before `runFrame` and
  releases it after.

The 184 control is the same sequence with `0x02007480 = 184` and the same
slot swap.  The 188+30 blind route uses `0x02007480 = 188` and swaps
`0x02007471` with `0x02007476` (slot 3 <-> slot 8).

## 2. Primary 188 + 31 route, frame 2419 through the third selection

The first selection at 2266 consumes 8 draws and sends E2EA to B957.  It gives
player record path 0/2/5 (slot bytes 1/3/6) and opponent node path 12/14/18
(slot bytes 1/3/7), with root record 11.  The following table starts at 2419.

Call site tokens are the low 24 bits of the LR at the generator entry
(0x0803FDCA): 2EDEB means 0x0802EDEB, 2F2E1 means 0x0802F2E1, and so on.
The 17 rows were captured by instruction stepping only at these frames.

| i | F | r | kind | actor:chip | draws | word | HP P/O | field | SP change | chip HP change | call sites |
|---:|---:|---:|---|---|---:|---|---|---|---|---|---|
| 0 | 2807 | 388 | action | 12:4 | 1 | B957->9762 | 500/500->470/500 | 0->0 | 12:180->0 | 5:120->90 | 2EDEB |
| 1 | 3355 | 936 | action | 0:188 | 1 | 9762->CEB8 | 470/500->470/500 | 0->6 | 0:60->0 | - | 2EDEB |
| 2 | 3633 | 1214 | action | 2:31 | 3 | CEB8->E33D | 470/500->470/410 | 6->6 | 2:90->0 | 12:40->0 | 2EDEB,2F2E1,2C8F9 |
| 3 | 4290 | 1871 | action | 14:119 | 1 | E33D->1534 | 470/410->470/460 | 6->6 | 14:130->0 | - | 2EDEB |
| 4 | 4595 | 2176 | action | 5:68 | 1 | 1534->E82D | 470/460->470/400 | 6->6 | 5:100->0 | 14:80->20 | 2EDEB |
| 5 | 5215 | 2796 | action | 11:239 | 4 | E82D->22A9 | 470/400->440/400 | 6->6 | 11:50->0 | - | 2EDEB,2F1DB,2F239,2F2E1 |
| 6 | 5524 | 3105 | action | -1:200 | 3 | 22A9->8B44 | 440/400->440/350 | 6->6 | -1:30->0 | 14:20->0 | 2EDEB,2F1DB,2F239 |
| 7 | 6150 | 3731 | field_phase | - | 1 | 8B44->387C | 440/350->420/330 | 6->6 | - | 0:10->0; 2:130->110; 5:90->70 | 2EDEB |
| 8 | 6796 | 4377 | restore | - | 0 | 387C->387C | 420/330->420/330 | 6->6 | -1:0->30; 0:0->60; 2:0->90; 5:0->100; 11:0->50; 12:0->180; 14:0->130 | - | - |
| 9 | 6797 | 4378 | selection | - | 8 | 387C->2F8F | 420/330->420/330 | 6->6 | - | - | 28FD1 x6,2EAD9,2EBA3 |
| 10 | 7085 | 4666 | action | 2:31 | 3 | 2F8F->DE81 | 420/330->420/240 | 6->6 | 2:90->0 | - | 2EDEB,2F2E1,2C8F9 |
| 11 | 7601 | 5182 | action | 15:5 | 1 | DE81->691C | 420/240->370/240 | 6->6 | 15:100->0 | 6:40->0 | 2EDEB |
| 12 | 8257 | 5838 | action | 11:239 | 4 | 691C->1D5A | 370/240->370/240 | 6->6 | 11:50->0 | - | 2EDEB,2F1DB,2F239,2F2E1 |
| 13 | 8686 | 6267 | action | -1:200 | 3 | 1D5A->F39D | 370/240->370/190 | 6->6 | -1:30->0 | 15:70->20 | 2EDEB,2F1DB,2F239 |
| 14 | 9307 | 6888 | field_phase | - | 1 | F39D->F585 | 370/190->350/170 | 6->6 | - | 2:110->90; 15:20->0 | 2EDEB |
| 15 | 9808 | 7389 | restore | - | 0 | F585->F585 | 350/170->350/170 | 6->6 | -1:0->30; 2:0->90; 11:0->50; 15:0->100 | - | - |
| 16 | 9809 | 7390 | selection | - | 8 | F585->1DA5 | 350/170->350/170 | 6->6 | - | - | 28FD1 x6,2EAD9,2EBA3 |

At 6797 the byte arrays become player 1/3/7 and opponent 1/4/8, i.e. player
records 0/2/6 and opponent nodes 12/15/19.  At 9809 they become player 2/5/9
and opponent 2/5/8, i.e. player records 1/4/8 and opponent nodes 13/16/19.

## 3. Field switch and end-of-turn field damage

These are two different frames and two different code paths.

- Frame 3355 is the selected record 0 action, chip 188.  It spends one draw at
  0x0802EDEB and writes field byte `0x0200B82D`: 0 -> 6.  It has no accuracy
  roll and no target draw.  It changes no HP.  Record 0 SP is 60 -> 0.
- Frame 6150 is the field phase, `gApplyFieldPhase` at 0x0802F684.  It runs
  after the pair actions and after record 11 and record -1.  The field byte is
  already 6 and stays 6.  It spends one draw and applies 20 damage to both
  Navi HP and to the three selected program records on each side.
  Player record 0 HP 10 -> 0, record 2 130 -> 110, record 5 90 -> 70.
  Opponent records were already zero.
- Frame 9307 is the same field phase on turn 2.  Player record 2 110 -> 90 and
  opponent record 15 20 -> 0.  The field remains 6.
- Frame 6796 and 9808 are the turn-end SP restore.  They consume no draw and
  change no HP and no field byte.

The field-1 control at 6150 spends one draw 8B44 -> 387C and gives 440/350 ->
390/300 to the two Navi HP.  No selected program HP changes.  Its turn-end
restore is at 6423 and its selection is at 6424, with the same post-selection
word 2F8F and the same path as the primary route.  The one-draw settlement and
the next selection therefore agree.  The 184 route then diverges in turn 2
because field 1 persists; turn 2 of the 184 route is not predicted here.

## 4. Draw arithmetic from the first start word

The generator is the round-6 formula:

`nxt(x) = swapbytes(((x + 0x8D94) * 5) mod 2^32)`, low 16 bits.

Do not feed a measured turn-2 or turn-3 word to the predictor.  The route from
E2EA uses these draws:

- selection 1: 8 draws -> B957.
- turn 1 after selection: 2807: 1, 3355: 1, 3633: 3, 4290: 1, 4595: 1,
  5215: 4, 5524: 3, 6150: 1; then selection 2: 8.
  Total from E2EA is 31 draws and the result is 2F8F.
- turn 2: 7085: 3, 7601: 1, 8257: 4, 8686: 3, 9307: 1; then selection 3: 8.
  The 20 draws from 2F8F end at 1DA5.
- From E2EA, 51 draws end at 1DA5.  The path records are then
  [1,4,8] and opponent nodes [13,16,19], i.e. slots 2/5/9 and 2/5/8.

The round-13 checker recomputes every intermediate word.  The second start
word is a result of the first word and the measured draw counts.  It is not an
input.

## 5. Independent validation and blind test

The logical state sequence is the same under four alternate A cadences (first
A frame 2420, period 29, 30, 32 and 33 frames).  Only their absolute frames
move.  Their selection-2 frames are 6660, 6716, 6874 and 6980.  All four have
the same ten-event signed sequence through selection 2 as the standard route.
These are held-out checks of the state sequence; their measured digests are in
the sample.

One blind route was frozen before its emulator run.  It uses setter 188,
blade 30 (slot 3 <-> slot 8) and E2EA.  From the opening state alone the
predictor produced 10 event rows and the selection-2 result.  The sorted-key
compact JSON digest is
`4dae1e2c19c0fba4d178a6797b5c6b45cd9a4115b93bf0ed7613289c464f5d22`.
The later run matched all 10 events and selection 2 (2F8F, slots 1/3/7 and
1/4/8).  The prediction and observation are separate fields in the sample.

## 6. Ordinary Navi action and Charge Shot

The opponent root record 11 is the ordinary Normal Navi action (chip 239).
It runs after the three pairs.  It always spends four draws in this route:
0x0802EDEB, 0x0802F1DB, 0x0802F239, 0x0802F2E1.  It sets SP 50 -> 0.  It
does not change a selected program record HP in these samples.
Its damage is 30 or 0.  The roll is `adv(preword,4) % 99 + 1`.  The old
36-word sweep has 27 hits with roll <= 77 and 9 zeroes with roll >= 82.
New probes at the pre-5215 state fill the gap: roll 78, 79, 80 and 81 all
give -30; roll 82 gives 0.  For the primary turn-2 record 11 action, preword
691C gives roll 90 and damage 0.

Record -1 is the player Charge Shot (chip 200).  It follows record 11.  It
spends three draws: 0x0802EDEB, 0x0802F1DB, 0x0802F239.  It sets SP 30 -> 0.
Its damage is the record -1 AP field and also applies to the last positive-HP
selected program record.  At 5524 it deals 50 to the opponent Navi and record
14 goes 20 -> 0.  At 8686 it deals 50 and record 15 goes 70 -> 20; the field
phase then takes the last 20.

The baseline comparison at press 101 and 230:

| frame | press | record:chip | draws | damage | target |
|---:|---:|---|---:|---:|---|
| 5251 | 91 | 11:239 | 4 | 30 to player | none |
| 5555 | 101 | -1:200 | 3 | 50 to opponent | record 12 40->0 |
| 9219 | 219 | 11:239 | 4 | 30 to player | none |
| 9555 | 230 | -1:200 | 3 | 50 to opponent | record 13 40->0 |

The old round-5 note says press 101 is not the chip-200 AP calculation.  Our
direct record -1 AP intervention conflicts with that note.  Write 100 to
0x0200B836 (record -1 AP) at frame 2419: press 101 becomes -100.  At 6243 the
field reads 50 again (the turn boundary restores the opening AP).  A separate
write of 100 at 6244 makes press 230 -100.  Thus both press 101 and press 230
use record -1 AP.  Reproducible experiment wins.  The old probe may have
patched the catalogue record rather than the live record.

## 7. State that persists, resets or is repaired

The turn boundary is frame 6796 for the primary route.  These statements use
the before/after states of all records -1 to 21 and the field byte.

- Persists: the field byte (6 stays 6); Navi HP; selected program HP; a dead
  record stays dead.  The live word 387C persists.  The three slot bytes do not
  change at 6796.
- Restores: SP is set to the opening value for the records in the current
  selection (player slot-1 and opponent slot+11) and for records -1 and 11.
  Primary 6796 changes -1,0,2,5,11,12,14.  At 9808 it changes only -1,2,11,15
  because the turn-2 selection is 0/2/6 and 12/15/19; record 5 stays at zero.
- Does not restore: HP.  Record 0 is 0, record 2 is 110, record 5 is 70.
  The old HP and the field byte remain.
- AP: a record -1 AP write 50 -> 100 before turn 1 is read at press 101 and
  read as 50 again at 6243.  The turn boundary therefore restores at least
  this field to its opening value.  Other records were not AP-probed.
- The slot arrays change only at the next selection frame (6797): 1/3/6 and
  1/3/7 become 1/3/7 and 1/4/8.  At 9809 they become 2/5/9 and 2/5/8.
- Selection consumes 8 draws at 6797 and 9809.  Frame 6796 and 9808 consume
  zero draws.

## 8. Supporting Slot-In observations and limits

The baseline default route reaches the round-6 opponent Slot-In again.  At
10242 the state word has two draws, stage 03000504 and no HP or SP change.
At 10421 record 21 (chip 16, MiniBomb) acts with one draw and sets SP 40 -> 0.
It hits the player Navi for 10 and all three selected player records:
record 0 40->30, record 2 120->110, record 5 10->0.

The 184 control also has a Slot-In.  It differs: its entry is at 9090 (two
draws, stage 03000504); the action at 9243 is record 22, chip 1, with two
draws, damage 60 to the player Navi.  So the inserted record is not always
21.  The selection rule and the R/L entry window and gauge are not solved.
The round-11/12 field damage and the R8 KO case are the only field and KO
evidence; this round did not add a new KO or winner test.

## 9. Failure tests and commands

```sh
python3 -B scripts/exegp_round13_check.py
python3 -B scripts/exegp_round13_check.py --tamper-test
python3 scripts/exegp_round13_capture.py --rom "$ROM" \
  --save "$SAVE" --out "$OUT"
```

The checked run matches primary 17 events, control 10, rhythm variants 4,
blind 10 and baseline evidence 20.  The tamper test rejects six changes to an
observation or a frozen digest.  The capture script replayed all eight cases
from the temporary copies and produced the same event arrays.  It hashes the
ROM and save before and after the run.

## 10. Open items and first divergence

- After the third selection, the predicted first action at 10123 matches
  (record 13 chip 4, one draw, 1DA5 -> 1D58, player HP 350 -> 320, record 8
  100 -> 70).  The next frame, 10640, is the first divergence: the simulated
  next action would be record 1 chip 52 with one draw to 9C56; the game takes
  two draws from 1D58 to 92D1 and sets stage 03000501 with no HP change.
  No model is claimed for that branch.
- The two final selection draws come from 0x0802EAD9 and 0x0802EBA3 in this
  route (the first six are 0x08028FD1).  Their consumers remain unknown.
- Slot-In trigger, record choice, R/L window and gauge are open (section 8).
- Fields other than 1 and 6, other Navi ids, other decks, and turn-3 actions
  are outside the checked model.
