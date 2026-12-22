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
  target; 4-7 last positive; 16-19 all three; 23-25 and 30-31 use word%3
  with one extra target draw; 8/85 last positive.  Ids 36-38 (effect word
  0x0032/33/34) are NOT in that verified table and are not modelled.
- chip 200: 3 + tie draws for either actor (4 when first in a tie, 3
  otherwise); damage 50 and last positive chip target.
- field 0 turn end: one settlement draw; SP restore for the selection and
  navis; then 8-draw selection.
- the tail pair ((record 11, opponent) then (record -1, player)) follows the
  same element/SP tie rule: both SP 30 here, so adv(word,2)&1 picks the first
  actor, and that first actor gets one tie draw.  This was found while fixing
  the 0x6A51 seed.
- after every action: if opponent gauge 0x0200B99B >= 60, evaluate
  v1=nxt(word)%100; entry if v1<50.  sub3 table: 0x08150EBC[gauge//5].
  On success the opponent gauge becomes 0.  sub3=4: the inserted record 22
  acts next.  sub3=1: no record action; the turn goes to its settlement draw
  and the next selection (found from the 0x6A51 seed at 9462/9534/9535).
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
  0x0032 target draw was not modelled.  Next divergences: action 5 (tail pair
  tie, fixed), action 12 (sub3=1 ends the turn without a record action;
  fixed), then action 14.  The model now stops at chip 36 because ids 36-38
  are outside the verified neutral table.  Observed at 10918: 4 draws
  A087 -> 4FAE, 70 damage to the player Navi (180 -> 110? no: 180/70 ->
  180/0 at the KO), record 4 SP 30 -> 0, record 11 HP 70 -> 0.  An earlier
  round-14 attempt guessed a word%3 target draw for 36-38; that guess was
  removed because it has no verified support.  This seed is a recorded
  failure, not a success.

## Coverage and missing

Success: 200/200 mirror route from the frame-2419 install (seed E2EA) to the
KO frame 12660 and its word E32D.  Not predicted: post-KO state machine
(13396/13775 draws), reward/settlement text, turn limit, simultaneous KO.
The slot record choice (21 vs 22) is an input, not predicted.
