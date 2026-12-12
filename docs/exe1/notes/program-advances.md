# EXE1 dimming Program Advances

Verified 2026-12-12 on AREE and AREJ. Addresses below are US / JP. These are measurements from mGBA using RAM-only battles with MegaMan at (2,2) and an enemy at (5,2). The clock starts when the dim controller enters its action phase, excluding the chip banner and initial fade. Times are zero-based video frames. The last column is when the controller first enters its exit state, before the final fade. A new object allocated ahead of its pool's iterator can run on its creation frame.

## Timeline

| ID | Observation | Exit |
| --- | --- | --- |
| 230 PwrCanon | Act0B starts at 0. Atk16 checks the adjacent panel at 81, steps one panel per tick, enters state 12 on contact at 83, creates Atk19 and the 3×3 spark pattern at 84. | 192 |
| 231 HvyStamp | Crouch at 31, moves over the selected target at 35, hovers at 38, lands with a ring at 66, retracts at 155, single 400 attack at 158. | 160 |
| 232 BgStrait | Adjacent check and the first extended fist at 10, subsequent fists at 14 and 18. These are spaced four ticks apart. Each extended fist lasts 18 ticks. | 96 |
| 233 BloodSuk | Arm at 31. Three curtains start at 64 from column 3, moving 4 pixels per tick across all rows. The middle curtain enters column 5 at 78, detects the actor at 79, flickers for 30 ticks. The heal check is at 167. | 167 |
| 234 Storm | Arm changes animation at 0, 24 and 144. Sixty wind effects at 26, 28, …, 144. The final scan spawns one 200 attack per enemy at 156. | 192 |
| 235 GtsShoot | GutsMan and MegaMan (sprites 34 and 0) at 0. Throw pose at 59, release at 73, flight at 6 pixels per tick, contact at 91 and one 500 attack. GutsMan exits at 117. | 192 |
| 236 LifeSavr | Roll (sprite 99) at 0, heart at 74, glow and full heal at 88, animation 6 at 188, animation 1 at 228. Roll's actor retires at 251, timed Invis starts at 252 for 1800 ticks. No shield is granted. | 252 |
| 237 2xHero | Both actors appear at 30 (sprites 0 and 72). Charge phases start at 90, 123 and 155. Beginning at 186, MegaMan performs 35 five-frame firing cycles and ProtoMan performs ten seventeen-frame slash cycles. Single 400 hit per target at 397. | 398 |

The Atk19 boxes have flags `0x09`. As with [dimmed Navi attacks](navi-attacks.md), damage is processed when the attack pool resumes. During the fade the visual effects can be over and the target can still have its original HP.

## Actor masks and BloodSuk

Atk5A indexes the pair of 32-bit masks at `0x0807B330` / `0x0807B08C` by side. The values are `0x00100000` and `0x00080000`. They test opposing actor presence. Crossing an empty enemy-owned panel leaves `gDimController[2]` clear. The latch is set at `0x0807B30A` / `0x0807B066` before damage intake. The 200 HP recovery is applied at most once.

To isolate contact from damage, direct Act51 from column 5 toward the player's body after using Invis3 or Barrier in a RAM encounter. On both builds the curtain detects the body, the latch becomes 1 and the heal changes caster HP from 400 to 600. Direct the curtains away from all actors and HP stays 400. The body mask function at `0x0805762E` / `0x080573D6` loads the barrier byte with `ldsb` then compares to positive 255. A signed byte can never equal 255, so the clear branch is unreachable. The OR path at `0x08057666` / `0x0805740E` keeps the actor bit set, including under Invis. The actual damage checks are independent.

## Effect type and variant

All of these are variants of effect type 0. In the four-byte records of `Fx00_Table` at `0x0807B4E4` / `0x0807B240`, the first halfword is the sprite index and the second is the animation. The similarly numbered effect dispatch entries 0x2E through 0x31 are separate code.

| Variant | Sprite | Animation | Use |
| --- | --- | --- | --- |
| 0x01 | 211 | 0 | PwrCanon, 2xHero shot |
| 0x2A | 172 | 0 | Storm |
| 0x2E | 183 | 0 | LifeSavr heart |
| 0x2F | 183 | 1 | LifeSavr glow |
| 0x30 | 121 | 0 | 2xHero slash |
| 0x31 | 262 | 0 | HvyStamp ring |

In Act4E, `0x0806E804` / `0x0806E580` scatters the shot effect using the two halfwords of one RNG draw for column and row. The damage loop at `0x0806E862` / `0x0806E5DE` enumerates opposing actors, obtains their panels and calls the attack spawner at `0x080010DA` / `0x080010CA`. The random effects cannot multiply or redirect the damage.
