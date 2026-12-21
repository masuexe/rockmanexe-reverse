# A89J pair initiative at the action frame

This follow-up corrects the priority and tie hypotheses in the
[original R7 report](../ROUND7-ACCEPTANCE.md). The 31 historical samples and
their checker remain unchanged for reproducibility. Passing that checker
alone cannot distinguish the two models.

## What to implement

Use the three path positions in order. Read current HP, SP and the high
nibble of the halfword at +8 from each 12-byte record at 0x0200B83C.
Exclude zero HP and zero SP. A single eligible record acts by itself.

1. Every tested element beats neutral. Fire (1) beats wood (3), wood beats
   electric (4), electric beats water (2), and water beats fire.
2. For equal elements, fire vs electric and wood vs water, higher SP acts first.
3. If still tied, start with the live halfword at 0x020070F8 immediately
   before the action frame. Apply the [R6 update](round6-selection-rule.md)
   twice. Each update adds 0x8D94, multiplies by five, keeps the low 16 bits
   and swaps the bytes. The second result's low bit selects player (0) or
   opponent (1). This is a prediction of the actor from the pre-frame word.
   The number of updates through the end of the action can vary.

Check eligibility again as play continues. Track attempts by SP becoming
zero, including attempts without a Navi HP delta. Record 11 follows the
pairs when eligible in the measured route. A KO can truncate the list
(R7-B03). Charge shots and Slot-In need separate handling.

## Reproduction

Use the R7 chip folder at frame 1484, B, A, A, then wait to absolute frame
2265. Apply a selection word there for the next frame. Continue to 2419.
Relative frame +1 is the first A frame, with one A frame every 31 frames.
For each intervention restore the snapshot immediately before the indicated
frame. Use a disposable save.

### A legal swap that defeats the bit test

Swap physical slots 1 and 7 in the folder before battle (entries 0 and 2).
Keep the baseline selection word 0xE2EA. Player record 0 now holds chip 8
(water, SP 160, +8 = 0x2010). Opponent record 12 holds chip 4 (neutral,
SP 180, +8 = 0x0010). Both clear 0x4000. Record 0 goes first. The SP
transitions were records 0, 12, 2, 14, 5, 11 at zero-based press indices
12, 30, 48, 60, 70, 91. The bit test misses this case.

### Controlled element comparisons

Restore the unmodified route before +388 (records 0/12), +1494 (2/14)
and +2176 (5/18). Replace both complete records using catalog chips
4, 12, 8, 20, 31 respectively for neutral, fire, water, wood, electric.
Copy the tag, HP, AP and both effect words. Vary SP and the live word,
run one frame and check both SP fields.

All 450 first actors matched across three positions, 25 ordered combinations,
SP pairs (60,180), (180,60), (180,180) and live words 0xB957 and 0x18AC.
With chip 31 acting, the end word advanced two extra updates relative to
the ordinary one update (two on a tie). This experiment covers one chip
per element. The extra updates still need to be localized to a mechanism.

### Selection bits alone lose information

On the original deck the first pair ties at SP 180. The word after eight
selection draws persisted until the opening comparison on this route.

| Before selection | Eight low bits | Before +388 | First record |
|---|---|---|---|
| 0xE2EA | 00000111 | 0xB957 | 0 |
| 0x0093 | 00000100 | 0x18AC | 12 |
| 0x01CB | 00000100 | 0xD634 | 0 |

Even all eight bits agree in the last two rows. For a separate check, take
the first 20 unsigned 16-bit words at stride 17 starting at zero whose
first six bits are 000001. The turn/parity rule predicted 12/20 opening
actors. The live-word rule predicted 20/20.

### Intervene just before the attempt

At +388 and +936 use records 0/12, at +1494 use 2/14, at +4139 and +4687
use 0/13, and at +5245 use 2/15. Restore SP even for already spent records.
For each frame set both SP fields to 150 and sweep the 32 live words
from zero through 65535 at stride 2053. All 192 tied attempts matched the
second update (15 player and 17 opponent per frame). All 576 controls
with SP (120,150), (180,150), (0,150) matched the expected actor and a
single update. These are controlled frame edits.

For second-pair ties on the baseline route, turn 1 selection 0xE2EA gives
live 0x7CCD (opponent). Turn 2 selection 0x8B44 gives 0x5932 (player)
and 0x0007 gives 0xBCDD (opponent). Use these only for the corresponding
fixtures. Predicting later ties on arbitrary decks requires tracing earlier
effects and live HP/SP changes.
