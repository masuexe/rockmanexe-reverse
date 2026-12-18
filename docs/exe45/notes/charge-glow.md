# Controller-3 charge glow (BR4J)

Verified 2026-12-18. The blue [stance pulse](controller3-battle.md) and
effect 5 are independent. An immediate command can pulse without a glow.

## Clock and source

At `0x080280D0` the active shoulder button selects a [weapon slot](controller3-navis.md).
A nonzero delay sets request 0x80 and flag 0x10 at AIData +0x4C, stores
source 2 at +9 and the delay at +0x36. Both buttons use this source.
FinalGun (`0x08027EBE`) sets the same bits and source with a 120-tick
delay. The alternate hand chip path clears the charge at `0x08027EB8`.

`0x0800BE82` calls the controller dispatch at `0x0800C592`. Entry 3 at
`0x0800C5B8` points to `0x0800C638`, which increments the halfword at
AIData +0x32 only if both bits are set and `0x08007E7C` is clear.
Then `0x0800C564` updates levels +0x0A and +0x0B for sources 1 and 2.
The latter compares +0x32 against +0x36 before testing the ten-tick
threshold. The ready check at `0x08028528` reads this same level.

| Elapsed charge ticks (positive slot delay) | Level | Effect animation |
|---|---|---|
| 0 through 9 | 0 | absent |
| 10 through delay minus 1 | 1 | 0 |
| delay or later | 3 | 2 |

For MegaMan this gives 10 and 60 as the two thresholds. A zero-delay
slot never arms source 2. Hand-chip dispatch at `0x08028108` and weapon
release at `0x080283E0` call `0x08024FE0`, clearing source, levels,
counters and request 0x80. `0x0800D5CE` and `0x0800D5F4` also clear
the counters and levels at attack exit.

## Effect 5

The actor tail at `0x080146B0` calls `0x0800C6FC` before dispatching the
action. With a nonzero level and a vacant link at AIData +0x58 it calls
`0x080AB24E`. The new object holds the owner at +0x4C, a pointer to the
link at +0x60, the owner's side at +0x16 and a visibility byte at +0x0C.
`0x080AB26C` and `0x080AB272` hide and show it.

Effect dispatch `0x080AB100` starts at `0x080AB120`. Source 2 loads
sprite 14-08, other nonzero sources 14-15. Sound 0x71 plays on creation.
The first update runs immediately. Update `0x080AB176` checks side
visibility and +0x0C, unlinks and frees if the source changes or its
level is zero, and selects animation level minus one. Only a transition
to animation 2 plays 0x72. Both calls use `0x08000534`.

The owner position is copied before applying signed pixel offsets
from `0x080AB220` indexed by NaviStats +0x23. Add the first byte to
X times (1 − 2 × side) per `0x0800B3E4`. Add the second byte to Z.
Y is unchanged. IDs 13 and 14 retain their two slots.

| ID | X | Z | ID | X | Z |
|---|---:|---:|---|---:|---:|
| 0 | 0 | 0 | 12 | -3 | 10 |
| 1 | 0 | 8 | 13 | 0 | 0 |
| 2 | 0 | 0 | 14 | 0 | 0 |
| 3 | -4 | 20 | 15 | 0 | 10 |
| 4 | 0 | 0 | 16 | 3 | 24 |
| 5 | 0 | 8 | 17 | 4 | 16 |
| 6 | 0 | 8 | 18 | 0 | 10 |
| 7 | 0 | 0 | 19 | 0 | -8 |
| 8 | 0 | 0 | 20 | 3 | 16 |
| 9 | 0 | 16 | 21 | 0 | 13 |
| 10 | 0 | 0 | 22 | 8 | 16 |
| 11 | 0 | -10 | | | |
