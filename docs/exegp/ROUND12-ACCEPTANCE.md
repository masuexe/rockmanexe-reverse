# A89J round 12 — the field phase

## Timing

Use the [round 11 deck route](ROUND11-ACCEPTANCE.md) with setter 188,
blade 31 and opening word E2EA. Pulse A every 31 frames from 2420.
The first three selected pairs finish by frame 4595 with Navi HP
470 / 400. The opponent and player then act at 5215 and 5524, leaving
440 / 350 and destroying the opponent's remaining selected recovery chip.
At 6150 the field phase yields 420 / 330. The player's selected programs
go from 10 / 130 / 90 to 0 / 110 / 70. The opponent's three positions
stay at zero. Field 6 persists into the following action at 7085.
Replacing 188 with 184 gives 390 / 300 at 6150 without the chip losses.
The field takes effect [during selection combat](notes/round11-fields.md)
but this later HP change requires the state **after** the Navi actions.

## Function and limits

A frame trace hits 0x0802F684 with r0 = 0x0200B810. The field byte
is at +0x1D. The Navi pointers are at +0x158 and +0x174, followed on
each side by the three selected pointers in this setup.

| Field | Navi HP | Selected program HP |
| --- | --- | --- |
| 3 Grass | Wood heals 50 up to its catalog maximum | unchanged |
| 1 Lava | 50 damage except for fire | unchanged |
| 6 Poison | 20 damage to both sides | 20 damage each, saturating at zero |
| 0, 2, 4, 5 | unchanged | unchanged |

The damage branches have an unusual boundary. When current Navi HP
is at most the nominal damage, the game uses the low byte of HP minus
10 as damage. HP 10 through the threshold thus finish at 10. One HP
above the threshold finishes at 1. Forced positive inputs below 10
finish at zero. No universal floor applies. Fire immunity uses element
1. Grass checks element 3. Poison calls 0x0802CC24 for both sides with
r2 = FF and r3 = 14 hex. The field byte and unselected chip HP stay
unchanged on this frame.

These results cover one field phase with ordinary records. They do
not predict intervening Navi actions, phase scheduling on other routes,
the next selection, special effects, R/L or the winner after a KO.
Small and non-multiple-of-ten HP are controlled boundary tests.

## Reproduction and acceptance

Restore frame 6149 independently per case. Use the ordered inputs
from [probes()](../../scripts/exegp_round12_check.py). Set the field,
Navi IDs and +8 words from the catalog, leaving spent SP intact.
Write HP in record order -1, 11, 0, 2, 5, 12, 14, 18. Give empty
selected records ID 68 to test chip loss. Release keys, advance one
frame and read HP in the same order. Compare all unselected chip HP
and the field to their pre-frame values. Six Navi pairs cover all five
elements. Nineteen HP cases per pair cover both damage thresholds,
recovery limits and rotating chip HP values.

All 798 [observed rows](samples/round12/ticks.json) matched the
precomputed predictions across seven fields. The offline checker
compares every HP column and pins the input and output digests.
It rejects five modified values and a missing row.

```sh
python3 -B scripts/exegp_round12_check.py --tamper-test
```
