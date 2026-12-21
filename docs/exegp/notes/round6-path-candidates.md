# EXEGP (A89J): round-6 slot-array path candidates

At the battle-start state the two 3-byte slot arrays hold [1,3,6] (0x0200B953) and
[1,3,7] (0x0200B95B). After the turn-3 boundary (p284) they hold [2,4,8] and
[2,4,7]. These four are in the candidate eight-path list. A byte-triple scan of
EWRAM at the battle-start state finds only [1,3,6] and [1,3,7]: the other
candidate paths are not present as bytes.

Observed slot triples: 1-3-6 (turn 1 and 2 chosen), 2-4-8 (turn 3 chosen),
1-3-7 and 2-4-7 (the second array at those states).
The candidate path list is not yet confirmed: four of eight seen, four unseen
(1-4-7, 1-4-8, 2-5-8, 2-5-9). No probability was measured: all runs start from
the same state, so the same choice reappears.

## What this does not give
- The rule that picks a path.
- Whether the second array is a candidate or a future choice; its values do not
  match the later chosen path (turn 3 uses 2-4-8 while the turn-1 second array
  is 1-3-7).
