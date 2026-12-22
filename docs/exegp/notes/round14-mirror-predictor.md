# A89J round 14 — mirror-route predictor to battle end

This note records the first continuous predictor in round 14.  It starts from
the frame-2419 mirror opening and predicts the whole 200/200 route through the
KO.  The script is `scripts/exegp_round14_mirror.py`; the input records are
`mirror_route.opening` in [samples/round14/samples.json](../samples/round14/samples.json).

## Inputs

- opening records at 2419 (the 200/200 neutral install from
  [round14-mirror-navi.md](round14-mirror-navi.md)).
- pre-selection word 0xE2EA.
- inserted Slot-In record 22 (the record choice is not decoded; it is an input).

## Rules used

- selection 8 draws; element/SP compare and the tie branch as in the round-13
  state machine.
- accuracy draw when 100 + accuracy - 89 < 100; damage = AP for every chip that
  appears (all neutral against a neutral Navi in this route).
- target rules from the main-branch neutral-programs note: ids 1-3 no chip
  target; 4-7 last positive; 16-19 all three; 23-25, 30-31, 36-38 use word%3
  with one extra target draw; 8/85 last positive.
- chip 200: 4 draws as record 11, 3 draws as record -1; damage 50 and last
  positive chip target.
- field 0 turn end: one settlement draw; SP restore for the selection and
  navis; then 8-draw selection.
- after every action: if opponent gauge 0x0200B99B >= 60, evaluate
  v1=nxt(word)%100; entry if v1<50.  sub3 table: 0x08150EBC[gauge//5].
  On success the opponent gauge becomes 0; the inserted record 22 acts next.
- KO: one extra draw at 0x0802C4AD when HP reaches 0.

## Result

The predictor reproduces all 19 observed actions (actor, draws, word, HP) and
the KO word E32D at 12660.  It stops at KO before the post-battle sequence.
The frozen prediction digest is
`44b33b7e20a95809807ed191fcfc1deae42d2042d1b230f07dcf66bfd42fa394`.

## Seed blind tests

- seed 0x1B7D: predicted 16 actions; all 16 matched the emulator, final HP
  200/0 (digest d609e8c9...).
- seed 0x6A51: first frozen prediction missed at action 2 because chip 36's
  0x0032 target draw was not modelled.  After adding it the model predicts 18
  actions vs 15 observed and diverges at action 5 (attack order after record
  11).  This seed is a recorded failure, not a success.

## Coverage and missing

Success: 200/200 mirror route from the frame-2419 install (seed E2EA) to the
KO frame 12660 and its word E32D.  Not predicted: post-KO state machine
(13396/13775 draws), reward/settlement text, turn limit, simultaneous KO.
The slot record choice (21 vs 22) is an input, not predicted.
