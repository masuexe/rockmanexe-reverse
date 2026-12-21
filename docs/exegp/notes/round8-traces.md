# EXEGP (A89J): round-8 frame traces, call counts and rechecks

## 1. Frame base and input schedule

Turn-1 selection is frame 2266 from the chip folder snapshot at frame 1484:
press B, A, A (frame 1577), run to frame 2265, write the selection word at
0x020070F8, advance one frame to frame 2266, then continue to the battle-start
snapshot at frame 2419. Relative frame +1 (absolute frame 2420) is the first A
frame and one A frame occurs every 31 frames. Turns 2 and 3 select at frames
6244 and 11199 from the same timeline.

All frame numbers below are absolute emulator frames. Each intervention restores
the snapshot before the frame and runs with the same input schedule.

## 2. Baseline turn-1 action table

| Frame | Press | Actor | Chip | Elem | SP | Live before -> after (draws) | Call sites | Record HP change | Navi HP delta | Class |
|---:|---:|---:|---:|---:|---:|---|---|---|---|---|
| 2807 | 12 | 0 | 4 | 0 | 180->0 | 0xB957 -> 0xCEB8 (2) | EDeb, 9639 | 14: 80->50 | right -30 | attempt hit (tie) |
| 3355 | 30 | 12 | 4 | 0 | 180->0 | 0xCEB8 -> 0x7CCD (1) | EDEB | 5: 120->90 | left -30 | attempt hit |
| 3913 | 48 | 2 | 52 | 0 | 160->0 | 0x7CCD -> 0xE533 (1) | EDEB | none | right -60 | attempt hit |
| 4285 | 60 | 14 | 119 | 0 | 130->0 | 0xE533 -> 0xE33D (1) | EDEB | none | right +50 | attempt recovery |
| 4595 | 70 | 5 | 68 | 4 | 100->0 | 0xE33D -> 0x1534 (1) | EDEB | 14: 50->0 | right -60 | attempt hit |
| 5251 | 91 | 11 | 239 | 0 | 50->0 | 0x1534 -> 0xFAA6 (4) | EDEB, F1DB, F239, F2E1 | none | left -30 | root navi hit |
| 5555 | 101 | -1 | 200 | 0 | 30->0 | 0xFAA6 -> 0x19BB (3) | EDEB, F1DB, F239 | 12: 40->0 | right -50 | player navi hit |

Call sites are written without the 0x0802 prefix: 0x0802EDEB, 0x08029639,
0x0802F1DB, 0x0802F239, 0x0802F2E1. Frame 6243 advances the live word once
(0x19BB -> 0x8B44) and restores SP for records 0, 2, 5, 11, 12, 14. Frame 6244
advances eight times (0x8B44 -> 0x8F0F) and starts turn 2.

Baseline turn 2 repeats the pattern: frame 6558 record 13 tie (2 draws,
0x8F0F -> 0xAFB1), frames 7106, 7664, 8036, 8594 one draw each, frame 9219 record
11 (4 draws), frame 9555 record -1 (3 draws), frames 10242 slot-in entry (2
draws), 10421 record 21 action (1 draw), 11198 end-turn update (1 draw), 11199
selection (8 draws).

Single-step PC counting matched the net live steps for every multi-draw frame in
the sample: 2, 3, 4 and 8 draws all matched the number of calls to the generator
entry and the call sites listed in the sample JSON. Frame 12004 (KO) has two
calls: ordinary 0x0802EDEB and KO 0x0802C4AD.

## 3. Recheck R7-BL02 record 11 zero HP change

In the legal slot 1/4 swap, record 11 acts at frame 5251 with live word
0xE33D -> 0x609E (4 draws, same four call sites as baseline) and SP 50 -> 0,
but the player Navi HP does not change. A live-word sweep at the baseline
pre-5250 state with 36 words shows the same 4 draws for all words: 0x1534 gives
-30 and 0xE33D gives 0, and both outcomes occur across the sweep. So the zero
damage is an effect roll driven by the live word, not a scheduler tie or a
failed attempt.

## 4. Recheck R7-U01 record 15 mid-turn destruction

At turn 3 with record 13 HP restored to 40, record 15 HP restored to 70 and
opponent HP set to 500, record 1 (chip 31) acts at frame 11487:
live 0xF9A1 -> 0xA840 (3 draws), record 15 HP 70 -> 0, opponent Navi HP
500 -> 410. The later observed turn-3 actions are frames 11487 (record 1),
12133 (record 13), 12686 (record 3), 13342 (record 7), 13863 (record 11).
Record 15 never acts. A 24-word chip-31 live-word sweep shows the destroyed
chip is record 15 at 0xF9A1, record 13 at 0xCF97, or none at 0x1534; the draw
count is 2 or 3 depending on the word. The chip-HP deletion rule is unknown and
is a stop condition for continuous prediction.

## 5. Recheck R7-B03 early termination

In baseline turn 3, record 1 acts at frame 11487 (live 0xF9A1 -> 0xA840, 3
draws) and record 3 acts at frame 12004 with opponent HP 60 -> 0. The state
word becomes 04000301 and the frame has a second draw from call site
0x0802C4AD (KO/end path). Pair-2 record 7 and the navi records are not observed:
the KO truncates the list. Continuous prediction stops at the KO draw.

## 6. Reproduction commands and input format

Offline checks (no ROM needed):

```
python3 scripts/exegp_round8_check.py
python3 scripts/exegp_round8_check.py --tamper-test
python3 scripts/exegp_round7_check.py
python3 scripts/exegp_round7_check.py --tamper-test
python3 scripts/exegp_r6_samples.py --check
python3 -B scripts/verify_kb.py
```

Local emulator reproduction uses the disposable save and the chip folder snapshot
(frame 1484) and the battle-start snapshot (frame 2419):

1. Load the save; run the natural route to the chip folder snapshot.
2. Optional deck edit: swap slot bytes at 0x0200746F + (slot - 1).
3. Press B, A, A and run to frame 2265. Write the selection word to 0x020070F8.
   Advance one frame and check slots at 0x0200B953 / 0x0200B95B and pointers at
   0x0200B96C / 0x0200B984.
4. Run to frame 2419. Press A for one frame every 31 frames (frames 2420, 2451,
   ...). Record at every frame: live word 0x020070F8, SP at
   0x0200B83C + 12*r + 4, HP at 0x0200B83C + 12*r + 2, and Navi HP at 0x0200B832
   and 0x0200B8C2.
5. For a controlled record replacement restore the snapshot before the action
   frame and write all six words of the record (tag, HP, SP, AP, w6, w8).
6. Count same-frame generator calls by single-stepping the mGBA core and testing
   PC == 0x0803FDCA, or by the net live-word advance.

The input JSON format is documented in
[round8-samples](round8-samples.md). All frame observations are separated from
predictor-input columns in samples/round8/samples.json.
