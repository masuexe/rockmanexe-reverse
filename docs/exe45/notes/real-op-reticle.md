# Controller 3 battlefield reticle

Verified on BR4J on 2026-12-16 from the Thumb routines and sprite animation records.
The green ring in combat is separate from the [tactics menu](tactics-menu.md) arrow.

## Lifetime and visibility

Controller 3 setup calls `0x080B412A` at `0x08024AB2`. It allocates type `0x82` and copies
the actor's side to byte +0x16. The dispatcher at `0x080B3FFC` runs the state at +8
and calls `ActorAnimGate`. State 0 (`0x080B401C`) loads sprite `10-55`, animation 0,
then enters state 4 (`0x080B4052`) immediately.

State 4 frees the object when `0x08007F46` reports battle over. It calls
`GetOpTarget(side)` for the committed target. A null pointer skips the position
and visibility writes. Otherwise it sets visible bit 1, then clears it if either
`0x0800B99A(side XOR 1)` returns zero (blindness, status mask `0x2000` on the local
player) or `0x080085E6(side)` returns nonzero (the other console's ring).

## Position and animation

Copy the target's XYZ at +0x34. Add a lift to Z in 16.16 units, with the following precedence.

| Target | Lift |
| --- | --- |
| Byte +0x0F = n, n nonzero | `(u8[0x080122A0 + 12*n + 9] - 16) << 15` |
| Byte +0x0F zero, low nibble of +2 equals 1 | `(-s8[0x080B40FC + 2*i + 1] - 16) << 15`, i = opposing NaviStats +0x23 |
| Other | 0 |

For RockMan, i = 0 and the signed entry is -55, giving 19.5 pixels of lift.
The ring table differs from `0x0800C3F4` at indices 6 and 15. The final writes
add 20 to both integer Y and integer Z. This advances depth by 20 and preserves
the projected vertical position.

Animation 0 loops through four six-step frames with tile sets 0, 1, 2, 1.
Each frame has two 16 × 32 parts using the same tiles, at (-16, -16) and
(-1, -16). The second flips horizontally, overlapping the first by one column.
The two green BGR555 entries are `0x03C1` and `0x1B02`.
