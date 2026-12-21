# A89J turn 2 record attribution by isolated AP changes

The R5-S01 sample shares the R4-S01 HP trace. Four opponent hits respond
to four distinct attack power fields. Record 21 contributes even though
the opponent selection list for turn 2 contains only 11, 13, 15 and 19.
Membership alone cannot identify all damage sources.

## 1. Replay conditions

Use the [natural route](natural-entry.md) from a disposable A89J research
save. At stage word 03000117 (frame 2418), advance one blank frame, then
press A for one frame followed by 30 blank frames, 124 times. Save this
state and reload it separately for every trial. Keep the input unchanged
for the next 138 presses. The first of these has zero-based index 124.

For each trial, change just the AP halfword of one record in emulator
memory at `0x0200B83C + 12 * record + 6`. Compare HP after each complete
press cycle with a reload without changes. The table gives damage magnitudes
at the original press index. Each AP and damage pair is a separate run.
Earlier HP events were unchanged. Later actions can shift or disappear,
so do not align all subsequent actions by press index after a divergence.

| Press | Actor | Record | Chip | Original AP → damage | Changed AP → damage |
|---:|---|---:|---:|---|---|
| 133 | Opponent | 13 | 4 | 30 → 30 | 21 → 20, 47 → 40 |
| 151 | Player | 0 | 4 | 30 → 30 | 45 → 40 |
| 169 | Player | 2 | 52 | 20 → 60 | 33 → 90 |
| 181 | Opponent | 15 | 5 | 50 → 50 | 39 → 30, 67 → 60 |
| 199 | Player | 5 | 68 | 60 → 60 | 49 → 40 |
| 219 | Opponent | 11 | 239 | 30 → 30 | 28 → 20, 57 → 50 |
| 258 | Opponent | 21 | 16 | 10 → 10 | 19 → 10, 37 → 30, 58 → 50 |

A second run using the [held-out slot 2/4 swap](round4-blind.md) reproduced
four predictions written before that run. Records 13, 15, 11 and 21 with
AP 37, 44, 44 and 42 gave 30, 40, 40 and 40 damage at indices 133, 181,
219 and 258 respectively, again one change per trial.

## 2. Scope

In these encounters the observed damage is ten times the integer quotient
of AP divided by ten, with a further factor of three for chip 52. This
does not establish a damage rule for other opponents or elements.
In particular the two chip 4 records at indices 12 and 13 have the same
catalog AP. Changing record 13 identifies the second-turn source.

The turn counter and [selected pointer lists](round5-selected-record-lists.md)
changed together at frames 3825 and 8780 relative to the warm-up frame.
These are per-frame readings. The JSON sample uses absolute emulator
timestamps after key cycles. The opponent setup record IDs from 11 through
21 were 239, 4, 4, 119, 5, 1, 1, 0, 0, 1 and 16. The zero records remain
in the selected lists when referenced.

The [charge shot at press 101](round5-p1-leftover-events.md) still lacks
an independently established source. This experiment supplies no rule
for selecting the next records or deciding when an action fires.
