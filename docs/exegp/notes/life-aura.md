# LifeAura and Cannon timing

Verified 2026-12-27 on A89J by Thumb inspection and frame stepping with
libmgba 0.10.2. Only the script 11 durations below were also checked on A89E.

## Where the sphere appears

LifeAura 1–3 (chips 152–154) all select defense action 2, sub 0. The remap at
`0x0829E574` selects record 0 at `0x082A0A68`, category 3, sprite 1, palette 0.
The scripts for the three stages are **0, 0, 1**.

The reaction handler at `0x08015AA4` takes the signed 8.8 offset `(ax, ay)`
from `0x0829E598 + 4 * navi_slot`. At `0x08015B8A` it passes
`(-55 + ax, ay)` in pixel units, encoded as 8.8, to `0x08017AB0`.
The descriptor contributes zero displacement for LifeAura. Reflection changes
the sign of the arena X coordinate. The arena origin is (120, 80).

For KnightMan (220, slot 20), the offset is (+14, −4). The object anchors
are (79, 76) on the left and (161, 76) on the right. The visible sphere is
higher and sits forward of the body. Its first frame covers 2,122 colored
pixels at x=51–106 or x=134–189, y=33–83. The OAM parts use normal OBJ mode
(bits 10–11 of attr0 are zero). The bright center is opaque RGB555 (30,18,31).

## When the sphere appears

The Guard Box alone is visible while the Cannon message types. On a block,
the first visible frame of the sphere coincides with the start of the
attacker's script 11. A second run with a missed M-Cannon showed the dodge
and retained Guard Box without spawning the sphere.

`0x0801791C` updates the defense object. Its state byte is at +0x0D, the
countdown at +0x12 and the shared sync pointer at +0x2C. The getter
`0x08017224` reads the sync byte at +0x11 of the pointed-to record.

1. State 0 waits for animation status 3 or 4 at +0x77 or nonzero sync.
   LifeAura script 0 at `0x084087F8` loops after 9 ticks (three poses of 3).
2. The handler restarts script 0 and sets the counter to 25. State 1 counts
   down. State 2 first polls sync on the following tick, at +35 in this run.
3. Sync above 6 starts script 1 at `0x08408800` (19 ticks including blank
   frames). State 3 releases the object after animation completion. The wait
   can extend past +35 depending on the attack.

## KnightMan mirror trace

Use the [round 17 opening](round17-neutral-navis.md#capture) with a disposable
save, seed 3F52, KnightMan in both battle records and both sprite slots,
LifeAura3 in positions 1–2 and M-Cannon (3) in 3–9, empty sockets. The test
fixture sets the player's deck Navi before entering the battle, sets the
second sprite slot to 20 during initialization and installs the battle
records at frame 2419. Pulse A every 31 frames from 2420. These absolute
frame numbers depend on the input sequence. The offsets start at the first
visible frame of the defense effect.

| Event | Left defender | Right defender | Offset |
| --- | ---: | ---: | ---: |
| First visible sphere | 4253 | 3819 | 0 |
| Restart script 0 | 4262 | 3828 | 9 |
| Cannon sprite starts | 4271 | 3837 | 18 |
| First muzzle flash | 4285 | 3851 | 32 |
| First visible impact | 4287 | 3853 | 34 |
| First blank of dismissal | 4301 | 3867 | 48 |

The object record leads the displayed pixels by one frame. For the left
defender its update pointer became `0x0801791D` at 4252. Sync reached 6
at 4288, 7 at 4300 and 8 at 4301. The 48-tick interval is specific to
this attack and attacker.

Cannon action 1 (`0x08011F40`) starts script 11, spawns obj6[22] when
it finishes, starts script 12 and then holds script 13 until sync exceeds
6. The handler at `0x080199CC` sets a 15-tick timer, decrements it on the
same update and requests impact 1 and SFX 128 on expiry. The first visible
impact is 16 frames after the Cannon sprite starts. KnightMan's script 11
lasts 18 frames. All 40 script 11 lengths agree across the A89J and A89E
pointer tables at `0x08440644` and `0x0842EFCC`.
