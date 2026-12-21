# EXEGP (A89J): round-6 SP order candidate from all three turns

Using the now-complete record-owner map (notes/round5-turn2-ap.md), the observed
action order in all three turns is non-increasing in the record SP:

| turn | observed actions (owner, SP) |
|---:|---|
| 1 | rec0 180 (P), rec12 180 (O), rec2 160 (P), rec14 130 (O), rec5 100 (P), rec11 50 (O), then charge |
| 2 | rec13 180 (O), rec0 180 (P), rec2 160 (P), rec15 100 (O), rec5 100 (P), rec11 50 (O), charge, rec21 40 (O) |
| 3 | rec1 90 (P), rec3 90 (P) |

So a descending-SP sort (model A) fits every turn. But:
- Round 3 found SP is banded (chip 52: 1..129 one pattern, 130, 131+), not a plain
  numeric order, so the comparison may be on a band class.
- The ties are not resolved by side or by record index: turn 1 has rec0 (P) then
  rec12 (O) at 180, turn 2 rec13 (O) then rec0 (P) at 180, and turn 2 rec15 (O)
  then rec5 (P) at 100. No common tie key found.
- The charge shot's place differs: after all in turn 1, before rec21 (40) in turn 2.

Conclusion: model A is the best fit but the tie rule and the band mapping are
still unknown; no full scheduler rule.
