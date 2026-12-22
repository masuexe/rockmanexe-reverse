# A89J action draw counts on both sides

> [Round 9](round9-action-effects.md) identifies the conditional accuracy draw. The side difference below holds for the original defending stats.

The original [R8 measurements](round8-live-initiative.md) covered player
chip 68. At the same comparison, **opponent chip 68 advances the generator
one additional time**. This changes a later tie. The R8 baseline and
historical fixtures remain valid on their measured paths.

## Controlled intervention

Use the [R8 frame base and input schedule](round8-traces.md), including
the 0xE2EA selection and the frame 2419 snapshot. Restore the pre-action
snapshot immediately before absolute frame 2807. Set both records 0 and 12
to the same catalog chip, copying the ID and tag, HP, AP and both effect
words. Override SP with one of (120,150), (150,150), (180,150). Set the
live word at 0x020070F8 to each of the 32 unsigned 16-bit values starting
at zero with stride 2053. Advance one frame. Identify the actor by the
SP transition and count the R6 updates from the input to the output word.

All 1,152 actor checks matched. The following counts include the ordinary
draw. Add one if this is the first attempt of a tie.

| Chip | Player draws | Opponent draws |
|---|---:|---:|
| 4, 5, 6, 8, 12, 16, 20, 52, 119 | 1 | 1 |
| 68 | 1 | 2 |
| 30, 31 | 2 or 3 | 2 or 3 |

For chip 68 the 32 ties split into 15 player actions (two draws) and
17 opponent actions (three draws). For 30 and 31 a constant count would
produce incorrect later states. The held-out first-actor check in R8
cannot detect an incorrect number of draws after the actor is chosen.

Repeat at relative frames +388, +1494 and +2176 with record pairs
0/12, 2/14 and 5/18. Use chip 68 at SP 180 against chip 4 at SP 120 in
both directions. Test eight words starting at zero with stride 8195.
For the Navi records use the original pair, 200/200, 239/239, 239/200
and 201/216. For injected Navi records use 500 HP and SP 30/50.
All 240 attempts showed one draw for the player or two for the opponent.
This is an empirical count on this route. The effect call site for the
extra draw has not been isolated.

## Continuous check

At frame 2419 replace the six selected program records with complete
catalog entries, keeping the selection and using catalog SP. Set both
later pairs to chip 52. For each of chips 4, 52, 68 and 119, use it on
the player side against chip 4, the opponent side against chip 4, and
both sides. Keep the inputs unchanged and watch for SP going to zero.
The 12 trials matched all 72 actor and before/after word predictions.
The three chip 4 controls duplicate the same opening.

When both sides use chip 68, the trace is as follows.

| Pair | Actor record | Before | After | Draws |
|---|---:|---|---|---:|
| 1 | 0 | B957 | CEB8 | 2 |
| 1 | 12 | CEB8 | E533 | 2 |
| 2 | 2 | E533 | 1534 | 2 |
| 2 | 14 | 1534 | E82D | 1 |
| 3 | 5 | E82D | 609E | 2 |
| 3 | 18 | 609E | FAA6 | 1 |

Omitting the opponent's extra draw would predict 7CCD and record 14
at the second pair, contradicting this trace.

Four further controls used chip 4 in pair 1 and chip 52 in pairs 2 and 3.
Set either both HP fields or just the player HP field to zero in pair 1
or pair 2 before starting. All 18 remaining attempts matched. An empty pair
cost no draws and a single eligible record had no tie draw.

These tests predict order and generator words only. Static previews assume
the selected records survive until their attempts. Stop carrying the word
through unmeasured effects, a chip deletion or KO. A fresh live comparison
word can resume local tie evaluation. The root, charge shot, Slot-In and
the next selection remain outside this model.
