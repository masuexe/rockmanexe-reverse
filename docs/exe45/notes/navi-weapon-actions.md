# Controller-3 weapon actions (BR4J)

Checked 2026-12-18. The table at `0x080B4550` is a table of Thumb pointers
indexed by action, separate from the [command tables](controller3-navis.md)
that prepare the attack block. Entry 7 is `0x080B48BD`, entry 8 is
`0x080B49FB`. The phases below use the block at [actor+0x58]+0x70.
The initial timers here run **after** the command charge gate.

| Action | Handler | Observed phase behavior |
|---|---|---|
| 0x2D | 0x080B8F16 | Animation 7, countdown 10 with a positive branch. The launch phase starts a 6-count timer and loads a height of 36. |
| 0x44 | 0x080B99B2 | Animation 10. Start at 40, invoke 0x08097EB8 and 0x08094B72 at 20 on the square ahead. The latter uses 0x04050601 and r7 of 1 or 3 depending on flag 0x1E30. |
| 0x46 | 0x080B9B5E | Animation 7. Start at 16, decrement through zero, then set the repetition count to 5. Each iteration starts at 10, checks for 7 before decrement, continues through zero and then decrements the repetition count. A nonzero variant calls 0x080AA5F6. |
| 0x4B | 0x080BAE54 | Animation 15 during the countdown from block+0x10, then animation 10 for the flame. The argument word is 0x00F03C05, or 0x00F03C03 when the flag is clear and actor+0x0F is zero. |
| 0x8B | 0x080BEE34 | Animation 16. The timer starts at 4 and decrements through zero. 0x080BEE86 looks up the target at launch, then the recovery timer is 16. |
| 0x8D | 0x080C0BB4 | Animation 17, repetition count 8 in block+0x20. Two calls to 0x080A2498 per iteration, 8 ticks apart between iterations. The recovery reads block+0x18. |

The buster gauge table at `0x0802397C` is 2 for navi 0 and 1 for all
other playable indices. MetalMan's separate routine uses 1 directly.

## Native operator paths

Checked in BR4J, flag 1E30 clear. At 0802810E the dispatcher indexes
08028140 with the navi index and actual command slot. Guard and the two
wind commands use 080284A8. The other playable commands, including
Poltergeist, Barrier and invisibility, use 08028254. The test at 080282AA
jumps to 08028350 until 08028528 reports ready. This bypasses CannonAim
but leaves the forward threat check active. A normal return at 080283D4
with r1 zero and r0 nonzero calls 080284BC to clear both stance bytes.
The regular busters and Guts Machine Gun return r0 zero. ProtoMan's sword
returns r1 one and takes a separate path.

- **MetalMan**. Buster command 08023CE8 passes row 16 of the nine-byte
  table at 080945DC to action 8. Its collision indices are 6 and 5,
  modifier 0, spark 0A and sprite category FF (no flight image). The
  muzzle attachment still uses NaviStats +23. Action 66 (080BD0B8) uses
  animations 4, 3, 7, 16. At 51 remaining of 60 it plays AB and calls
  080A5E38. Attack 8F uses sprite 0C-09, height 16, collision 7/5,
  modifier 3. Speed table 080A5DE0 starts at 4 pixels per tick. Paths at
  080A5E04 depend on row. In the middle it continues straight offscreen.
  From an edge it reaches the far column, crosses to the opposite edge,
  then reverses horizontally. Action 68 highlights the next square four
  times and hits with 15050A01 at 56 remaining, calling 0800A44C on
  solid panels in native mode.
- **JunkMan**. Action 6F starts with 4, 3, 7 (40-count hold) then 10
  with sound 14A. Animation 15 spawns 08094194 in native mode. Attack 69
  uses sprite 10-3A, positioned 80 pixels ahead. The collision probe
  starts 48 pixels ahead and advances 10 pixels per update in the same
  row. It hits once on entering each new panel, 06050A01 with modifier 3.
  The later shake and A2 occur at 28 remaining of 50.
- **ShadowMan**. Action 76 variant 1 (080BF068) vanishes with B1 for 15
  ticks, emerges 48 pixels up with animation 3, switches to animation 16
  and plays AB. 080BF168 reads the selected target at throw time. One
  attack 5C (080A0B88) dives to that panel. Both 080A0AFE and 080A0B22
  request sound 95 on the landing tick. The command passes zero as the
  parameter governing panel cracking. Recovery uses 20 and 50 counts.
  Action 20 variant 3 calls 0800D258 with 120 ticks, flag 2 and sound 109.
- **Forte**. For action 8D the first shot selects the target for 12 of
  16 draws when it is ahead, otherwise a cardinal neighbor. The second
  uses the eight surrounding squares (080C0C6C, 080C0CB8, 08010540).
  Attack 72 variant 2 has a one-count delay, no warning, a solid-panel
  check, effect 57 (10-54), modifier 1 and sound BB. Action 8F (080C0D64)
  attaches row 1E animation 32, waits 20 ticks then travels for eight
  ticks to (4-side,2). Occupancy mask 0F800000 cancels the blast. On
  success it plays FC, uses animation 15 and effect 59 (08-19 animation
  35), then returns after a 60-count hold. 080C0F5E starts one square
  beyond the landing panel and reads the six offsets via 08013030.
  Each of the two far columns receives three 1705FF01 hits, modifier 3.
  0800A348 is skipped on already cracked panels.

### Additional projectile checks

- ThunderMan 56 (080BB724) uses animations 4, 3, 0 and 10. The native
  launch at 080BB83C looks up the selected target for each of three
  bolts spaced 30 ticks apart. 080A2388 spawns attack 71 with parameter
  zero, so the bolt does not run through dimming or shatter the panel.
- StarMan 8B calls 080A8286 with the panel and r4 = 20 hex. Attack A5
  starts at a horizontal offset of minus 128 times the facing and height
  160, with sprite 10-40 and sound 1CF. It waits eight ticks then moves
  four pixels horizontally and descends five per tick. 080A82A8 creates
  the hit on landing.
- Guts Machine Gun 46 uses its nonzero variant. 080B9C14 passes the next
  panel's center at height 28 to 080AA5F6. Attack B6 reads 080AA4AC,
  sprite 10-15, speed 19, limit two panels. The hammer 44 calls
  08097EB8 with r4 = 100 hex, then a native hit with modifier 3.
  08097AF6 selects the one-panel crack routine, waits 30 ticks and
  uses 08097D4C for the normal operator's rocks.

### ElecMan Thunder Ball (action 89)

080240DA sets parameters 0, 3 and 10 hex, and a timer of 20 at +18.
080C02B8 uses animation 16. 080C0304 calls 080999EE once for attack
2A one panel forward, height 20, element 3. The 3 in the second
parameter limits travel. 080999CA consumes one unit after each panel.
The third parameter selects 90 ticks of paralysis.

080998D8 initializes sprite 10-11. Hit rows 4 and 5 use modifier zero.
0809993A handles the status and the launch uses sound AD. 08099A0E
updates aim at panel boundaries, moving horizontally at 0xAAAB or
vertically at 0x6666 for 60 ticks. It can turn vertically in the
opponent's column. 08099A9C calls 080B41AC for a 60-tick warning on
the next valid panel.

### Guard placement (action 25)

08023994 writes 0x023C to the attack block at +0x0C. ProtoMan's
08023C7A writes 0x013C. Both reach 080B60BA. At 080B60DC the byte
at NaviStats +0x23 indexes 23 pairs of unsigned bytes at 080B61D4,
including the two reserved indices 13 and 14. The first byte is X
in pixels multiplied by facing. Y stays zero. The second byte is
height above the actor. For example, MegaMan uses (16, 0), ElecMan
(17, 6) and Bass (20, 6). 080B6102 calls 08099C10 to place the shield.

### AquaMan's Aqua Shot (action 52)

08023E1E writes 0x0100 to attack +0x0C and sets the element to 2.
080BDBA6 plays animation 15 for a countdown from 16 through zero,
then 7 for a countdown from 10 through zero and 0 for 20 through zero.
On entering 7, 080BDC2A calls 08098AC8 for attack 23 at X + 24 times
facing and height 12. 080BDC40 spawns effect 23 on the operator.
The two objects use 10-0F animations 1 and 0 respectively.

08098950 creates a type 4/5 collision with modifier 3, spark 2 and
no active region. Sound 9E plays at launch. 080989E8 moves the ball
for 20 ticks, adding signed 0x2CCCC to X and subtracting 0xF5C from
vertical velocity after each move. An intervening body is not a target.

At countdown 10, before the next move, 08098A18 calls 080B41DA with
the **current** panel, a lifetime of 20 and region 2 (flag 1E30 clear).
Effect 83 is an AI warning. It does not light the floor. 080B4160
allocates the record and 08025CEC walks the offsets in 08012FEC,
here (0,0) and (1,0) oriented by side. 08025DD4 folds the registered
records at 020330B0 into the warning grid at 02039FE0. The side masks
at 08025DA4 are 80000000 and 40000000, tested by the opposing actor
at 080255E8. 080B4190 removes the record when the timer goes negative.
The warning therefore persists after impact.

08098A24 checks for a solid landing two panels forward. A failed
check spawns effect 15. Otherwise 08098AB8[0] selects region 2
(landing and one farther panel), 08098A56 draws effect 25 across
that region, and sound 9F plays. With flag 1E30 clear, 08098A6E
substitutes region 1 for the crack call only. 08098AE8 therefore
calls 0800A3AC on the landing panel alone.

### First sprite parts and volley effects

- 08094038 and 080A8184 call 08002922 for Junk Press and StarMan's
  falling star. Draw part zero at sprite height. It contains the
  connecting rod of 10-3A and a 16 × 32 section of 10-40. Metal
  Blade instead calls 080027D6 at 080A5C38 for a ground shadow.
- StarMan's descent calls 080A82D4 before every third move, at
  080A8248. The snapshot uses 10-40, the current animation, the
  side's flip, shader 00C1 and a lifetime of 12. 080A8202 tests
  bit 2 of the incremented timer before highlighting the target.
- Forte 8D uses animation 17 of 08-21 with 10-53. The rightmost
  body part in frame zero begins at X -6, width 32. In frame one
  it starts at -7 with the same width. The barrel ends at that
  boundary. 080C0D38 takes X + 26 times facing, Z + 40, then
  080150CC jitters both coordinates from one RNG word using mask
  1F (range -15 through +16 per axis). 080C0D5E spawns effect 6D,
  sprite 14-05 animation 8. Attack 72 stores the variant in +4,
  independently of its +8 lifecycle word. Variant 2 indexes both
  080A2410 and 080A2494. Effect 57 here is sprite 10-54 animation
  zero, distinct from EXE4's chip sheet.
