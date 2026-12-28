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

## FireMan lowers his hand while Cannon is still visible

Verified on 2026-12-27 by stepping A89J in libmgba 0.10.2 with FireMan
(209, slot 9) on each side. A89E has the same anchor and the same three
Navi scripts and weapon script in the cartridge data.

The Cannon is a separate object. At `0x08011F98` the action handler reads
the signed 8.8 pair at `0x0829E598 + 4 * slot`. FireMan has (0, −2) pixels.
The call at `0x08011FB0` passes it to `0x0801A820` for obj6[22].
The initializer at `0x08019914` starts category 2, sprite 0, script 0 and
applies (−60, 0) at `0x0801996C`. Before screen shake the origin is
(60, 78) on the left or (180, 78) on the right. The tick handler at
`0x0801998C` does not track FireMan's wrist. Recoil is drawn in the
weapon frames.

Count from the start of script 12 and Cannon script 0, after six ticks
of script 11. The two animations advance independently.

| Tick | FireMan | Cannon |
| --- | --- | --- |
| 0–4 | Script 12, arm extended | Blank token 11 |
| 5–11 | Script 12 | Weapon appears |
| 12–17 | Script 13, token 18, arm extended | Flash at +14, impact at +16 |
| 18–20 | Token 9, hand down | Recoiling in front of the torso |
| 21–26 | Token 10, hand down | Weapon still visible |
| 27–28 | Hand down | Blank token 11 |

This leaves **nine frames** with the hand down and the weapon still on
screen. At +20 the right-side blue barrel covers x=153–175, y=45–61.
The cyan wave to its left is part of the weapon sprite.

| Script | A89J | A89E |
| --- | --- | --- |
| FireMan 11 | `0x08441200` | `0x0842FB88` |
| FireMan 12 | `0x08441204` | `0x0842FB8C` |
| FireMan 13 | `0x0844120E` | `0x0842FB96` |
| Cannon 0 | `0x083B94D8` | `0x083A8B78` |

For the right-side capture use the [round 17 opening](round17-neutral-navis.md#capture)
with seed 3F52. During frame 2265 set both right-side sprite selectors
at `0x02005137` and `0x02005135` to 9 as they are initialized, before the
Navi objects load. At frame 2419 install 200 vs 209 with Cannon (1) in
slots 1–9 and empty sockets. Pulse A every 31 frames starting at 2420.
The first (6,1) dispatch sample is 2981. Tick 0 is displayed at 2988,
the hand drops at 3006 and the weapon disappears at 3015.
