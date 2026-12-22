# A89J round 14 — acceptance summary

Round 14 follows the round-13 third selection and answers the 10640 divergence,
the Slot-In machinery, the 200/200 mirror control, other Navi ids, and the
battle-end boundary.  See [round14-slotin.md](notes/round14-slotin.md),
[round14-mirror-navi.md](notes/round14-mirror-navi.md) and
[samples/round14/samples.json](samples/round14/samples.json).

## 1. 10640 is a Slot-In entry

At 9809 selection 3 leaves word 1DA5.  At 10123 record 13 (chip 4) takes one
draw to 1D58.  At 10640 stage 03000000 goes to 03000501 and word 1D58 goes to
92D1 after two draws: 0x0802EDEB then 0x08033C2B.  The opponent gauge
0x0200B99B goes 60 -> 0.  HP 320/170 and SP do not change.  10641 is
03000502 for 70 frames; 10711 is 03000000; 10712 is the next ordinary
action, record 1 chip 52, one draw 92D1 -> F9A1.  The next actions are 11074
record 16, 11414 record 4, 12071 record 8 (KO 20 -> 0).

If the opponent gauge is 59 at 10639 the slot event disappears: 10640 is the
ordinary 1D58 -> 9C56 action.  With 60 it appears.  Thus 60 is the automatic
entry boundary in this probe.  The live-word rule is now decoded for gauge 60: v1 = nxt(word); no entry
iff v1 % 100 >= 50 (one draw, word v1); otherwise entry with two draws and
v2 = nxt(v1); sub3=4 iff v2 % 100 <= 80 else sub3=1.  All 26 measured words
match, and four new boundary words confirm 49/50 and 80/81.  The sub3 cut
is gauge-dependent (at gauge 70 the cut moves; full table not mapped).

## 2. Gauge and input

The two gauges are 0x0200B99A (player, stage +0x18A) and 0x0200B99B
(opponent, stage +0x18B).  Both start at 0 and gain 5 after every resolved
action.  Field phase and selection do not change them.  A player L or R
press sets the player gauge to 0; an opponent automatic entry sets the
opponent gauge to 0.  The gate in gBattleStageState3 at 0x08028A3C accepts a
player press only after the byte is >4 (the first accepted press follows
the first action, gauge 5).  The automatic boundary is 60 at the 10639 check (59 blocks, 60
allows) and does not depend on the player gauge.  The pair at 12004 is [90,25] (player, opponent): the opponent gauge 25 < 60, so no entry is expected (an earlier reading used the player gauge).  Key hold 1,2,3,5,10
frames at 3040 all give the same entry.  Setting the opponent gauge to 0 at
9740 suppresses the 9741 entry and all later 05xx states to 12650.

A one-frame L press at frame 3040 (A-press index 20) gives 3355
03000501 -> 3356 03000502 -> 3426 03000000 -> 3427 03000301.  The player
gauge falls 5 -> 0.  R and L+R have the same result; no priority difference
was seen.  The next ordinary action is delayed (record 12 at 3427 instead
of 3355).  No new record action appears.  Press indices 0..12 do not enter;
13..70 all enter in this schedule.  Key duration was not swept.

## 3. Records and insertion

At 2419: record 20 = chip 1, HP 60, SP 150, AP 60; record 21 = chip 16,
HP 120, SP 40, AP 10; record 22 = chip 1, same as 20.

Baseline turn 2 uses record 21 at 10421: SP 40 -> 0, 1 draw, 10 to the player
Navi and 10 to each selected player record.  The 184 control uses record 22
at 9243: SP 150 -> 0, 2 draws, 60 to the player Navi, no chip HP change.
The baseline success state chain is 03000504 -> 03000505 -> 03000506 ->
03000507 -> 03000000 -> 03000301; the 184 chain is the same at 9090, 9091,
9163, 9164, 9242, 9243.  The turn-3 entry uses the shorter
03000501 -> 03000502 -> 03000000 path and has no inserted record action.
A successful insertion is an extra action after the normal tail and spends
its own SP; it does not replace a selected action.  Record 20 was not used.

## 4. Mirror route and other Navi ids

The 200/200 mirror route reproduces the main-branch neutral table: install
the six records at 2419, both Navi records 200, both defense bytes 89; the
five pair events end at 4693 HP 370/330 word FAA6 gauge 25/25.  Then record
11 (Navi 200) acts at 5432: 4 draws, HP 370/330 -> 320/330, chip 5
230 -> 180.  Record -1 acts at 5990: 3 draws, HP -> 320/280, chip 14
110 -> 60.  The route continues to selection 2 (6580), selection 3 (10858),
and the opponent KO at 12660: stage 04000301, HP 10/0.  The end stage chain
reaches 00000000 at 13522; word leaves at 13775.  The full 26-event
semantic list is in the sample.

Navi id probes at 4693 (after installing the same six records) give:
239 30 damage no chip target; 208 60 no target; 210 20 to all three records;
209 60 no target; 211 80 no target; 208 as player 60; 239 as player 30.
The first-actor order follows the element/SP comparison.  Damage equals the
catalog AP here.  The action kind is fixed by id (200 charge-shot, 239
ordinary Normal Navi); no per-use choice was observed.

## 4b. Battle-end probes

Normal KO: frame 12660, record 3 takes two draws 163D -> E32D, opponent HP
20 -> 0, stage 03000301 -> 04000301 same frame, 12661 04010301.  Post-KO
word changes at 13396 (3 draws) and 13775 (1 draw); end stage 00000000 at
13522.  Field-phase lethal HP 5/5 -> 0/0 at 6150 does not end at 6150; the
end stage 04000301 first appears at 7085 (next action loop) then 04010301
at 7086.  Both-zero takes a defeat-like tail 0402060b, not 04020603.  All
six selected program HP set to zero at 2419 does not end the battle in
5000 frames.  See [round14-end.md](notes/round14-end.md).

## 4c. Full mirror predictor

[round14-mirror-predictor.md](notes/round14-mirror-predictor.md) and
`scripts/exegp_round14_mirror.py` predict the 200/200 mirror route from the
frame-2419 install through the KO: all 19 actions match (actor, draws, word,
HP), KO word E32D. The inserted record 22 is an input. A frozen seed 0x1B7D
blind matched 16/16 actions; seed 0x6A51: after the tail tie, sub3=1 and chip 36-38 rules (incl. id 36
damage = AP x turn) the predicted 15 actions match the observed 15.

## 4d. Machine-readable event stream

`scripts/exegp_round14_events.py` writes one JSON object per line for the
19 mirror actions: `frame`, `side`, `actor`, `chip`, `targets`, `hp_before`,
`hp_after`, `sp_changes`, `field`, `word_before`, `word_after`, `draws`,
`gauges_before`, `gauges_after`, `stage_before`, `stage_after`,
`chip_hp_changes`, `damage`, `ko_draw`.  The rows cross-check the predictor
against the observation.

## 5. Blind tests and checks

Three frozen-before-run tests:

1. New seed 0x6A51: predicted slots [2,5,9]/[2,5,9], postword ABE8, digest
   a81cbcaee721a679099b01ea2c166f953f1bdacd86eb5708771f453212749ebf.  The
   run matched all three fields.
2. Gauge boundary new values: opponent gauge 57 -> stage 03000301 word 9C56;
   63 -> 03000501 word 92D1.  Digest a19d4bdebd25bd363c71c4bbd8448490e18d9387483edf33605b3fdc69ac64cf.
   Both matched.
3. Slot-In rule boundary words: A5D4 -> b2 5, b3 1, E9EB; 72D4 -> 3, 1, 0802;
   0C59 -> 5, 4, E9E8; 21AF -> 5, 1, 0051.  Digest
   fc5acaccf36afb226a144cecbfa59617446deda5970e651e4ff0e00dd400e176.
   All four matched.

```sh
python3 -B scripts/exegp_round14_check.py
python3 -B scripts/exegp_round14_check.py --tamper-test
python3 -B scripts/exegp_round13_check.py --tamper-test
python3 -B scripts/verify_kb.py
```

The round-14 checker matches 26 outcome rows, 26 mirror events and 3 blind
records, and rejects five tampered expectations.  Round 13 still passes.

## 6. Open

The sub3 cut point is gauge-dependent; only the gauge-60 cut is mapped.
The pointer choosing record 21 vs 22 is not decoded.  Key duration and the
full frame-level input window were not measured.  No general Navi attack
model exists beyond the 4693 probe.  The route is captured through battle
end but its later turns have no independent simulator.
