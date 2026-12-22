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
  with one extra target draw; 8/85 last positive.
- ids 36-38 (effect words 0x0032/0x0033/0x0034) are not in the neutral
  table.  A controlled probe at frame 2806 (mirror install, opponent path
  id 19 at 300 HP and SP 0, record 0 acts) measured these rules:

  | id | draws | Navi damage | chip target |
  |---:|---:|---:|---|
  | 36 | 3 | AP x turn | path index 2 only, if it has HP |
  | 37 | 3 | AP | path index 2 only, if it has HP |
  | 38 | 4 | 70 (fixed; AP 0; AP 0/30/60/90 did not change it) | path index 1 only, if it has HP |

  The index is fixed, not word%3 and not last-positive.  With path HP
  (300,0,300) id 36 leaves index 1 alone and hits index 2; with (300,300,0)
  nothing is hit.  A KO adds the usual extra draw.
- **id 36 damage is AP x turn.**  Probe at frame 2806 with the turn counter
  (0x0200B81C) set to 1..6: 30, 60, 90, 120, 180 for AP 30.  Only id 36
  scales; ids 37, 38 and all other tested ids do not.  This explains the
  0x6A51 frame 10918 hit: turn 3, 30 x 3 = 90 (HP 70 -> 0).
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
- seed 0x6A51: after the chip 36-38 rules and the id 36 turn scaling, the
  predicted 15 actions match the observed 15 (actor, word, HP) and the final
  HP is 180/0.  Earlier failures during this round: action 5 (tail pair tie),
  action 12 (sub3=1 ends the turn), and the id 36 damage (AP x turn).

## Coverage and missing

Success: 200/200 mirror route from the frame-2419 install (seed E2EA) to the
KO frame 12660 and its word E32D.  The FIRST unpredicted frame is 12661.
The missing rule is the post-KO state machine: the stage sequence that runs
from 04010301 to 00000000 at 13522, the two word changes (13396: 3 draws;
13775: 1 draw) and the reward and settlement text.  Also not predicted: the
10-turn limit and a simultaneous lethal action hit.  The slot record choice
(21 vs 22) is an input, not predicted.
