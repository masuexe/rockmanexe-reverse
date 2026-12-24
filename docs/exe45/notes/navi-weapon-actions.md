# Controller-3 weapon actions (BR4J)

Checked 2026-12-18. The table at `0x080B4550` is a table of Thumb pointers
indexed by action, separate from the [command tables](controller3-navis.md)
that prepare the attack block. Entry 7 is `0x080B48BD`, entry 8 is
`0x080B49FB`. The phases below use the block at [actor+0x58]+0x70.
The initial timers here run **after** the command charge gate.

| Action | Handler | Observed phase behavior |
|---|---|---|
| 0x2D | 0x080B8F16 | Animation 7, counter window 20 at t=0, countdown 10 (t=0..9). At t=10 restarts animation 7, spawns Attack 0x0B row 6 (`0x08095A0C`, sprite 0C-10, collision 8/5 chip-destruction, mod 3, spark 9, highlight 1, range 8, speed 4 px/tick) at height 36 with sound 0x132, holds 6 ticks (t=10..15). At t=16 switches to animation 0 and exits at t=45. |
| 0x44 | 0x080B99B2 | Animation 10, counter window 20 at t=0. Start at 40, invoke 0x08097EB8 and 0x08094B72 at t=20 on the square ahead. The latter uses 0x04050601 and r7 of 1 or 3 depending on flag 0x1E30. Switches to animation 0 at t=41 and exits at t=71; spawned falling rocks (Attack 0x1D) emit a 64-tick AI warning at `0x08097F84`. |
| 0x46 | 0x080B9B5E | Animation 7 wind-up (t=0..16), counter window 20 at t=16. Sets repetition count to 5 (t=17..71, 11 ticks per shot). On each shot start (t=17, 28, 39, 50, 61) restarts animation 7 and emits a 10-tick region-6 AI warning (3 panels ahead, `0x080B9BD8`); 3 ticks later plays sound 0xA7 and spawns Attack 0xB6 (`0x080AA5F6`) when variant is nonzero. Switches to animation 0 and exits at t=82. |
| 0x4B | 0x080BAE54 | Animation 15 during the countdown from block+0x10 (counter window 20 at t=0), then animation 10 for the flame. The argument word is 0x00F03C05, or 0x00F03C03 when the flag is clear and actor+0x0F is zero. Exits at t=72. |
| 0x8B | 0x080BEE34 | Animation 16, no counter window. Timer starts at 4 (launches Attack 0xA5 at t=4 via `0x080BEE86` target lookup), then 16-tick recovery, switching to animation 0 and exiting at t=21. |
| 0x8D | 0x080C0BB4 | Animation 17, counter window 20 at t=0, repetition count 8 in block+0x20. Two calls to 0x080A2498 per iteration, 8 ticks apart between iterations. The recovery reads block+0x18; exits at t=84. |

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
  animations 4, 3, 7, 16 (moving flag during t=0..7, counter window 15 at
  t=34). At 51 remaining of 60 it plays AB and calls 080A5E38. Attack 8F
  uses sprite 0C-09, height 16, collision 7/5 (`slash` / `hits_navis`),
  modifier 3, spark 6 (080A5C6E..080A5C7A). On init, it registers
  collision on MetalMan's panel (`080A5C74..080A5C7E`) before calling
  `080A1032` with `-26` (`-0x1A`) at `080A5C92` (shifting visual X by
  `+facing * 26 px`); the first update (`080A5D0C` + `080A5CDA..080A5CDE`)
  selects the first waypoint without moving and calls `0800B3D0` to
  transfer collision onto `owner.panel_x + facing`. Speed table 080A5DE0
  starts at 4 pixels per tick. Paths at 080A5E04 depend on row. In the
  middle it continues straight offscreen. From an edge it reaches the far
  column, crosses to the opposite edge, then reverses horizontally;
  waypoint arrival (`080A5D78..080A5DC8`) tests `|target - pos| <= speed`,
  snaps to the waypoint center, and resets `[r5+9] = 0` so the next update
  runs `080A5D0C` to arm the next segment without advancing. Action 68
  (080BD304: holds `moving` 0x40 from `080BD354` through `080BD4F2`,
  captures the strike column at `080BD3C0`, counter window 10 at t=41)
  highlights the captured square four times and hits with 15050A01 at 56
  remaining, calling 0800A44C on solid panels in native mode.
- **JunkMan**. Action 6F starts with 4, 3, 7 (40-count hold) then 10
  with sound 14A. Animation 15 spawns 08094194 in native mode. Attack 69
  uses sprite 10-3A, positioned 80 pixels ahead. The collision probe
  starts 48 pixels ahead and advances 10 pixels per update in the same
  row. It hits once on entering each new panel, 06050A01 with modifier 3.
  The later shake and A2 occur at 28 remaining of 50.
- **ShadowMan**. Action 76 variant 1 (080BF068, no counter window)
  spawns the vanish puff at `pos.z + 32` (`080BF0C8`), lifts ShadowMan to
  height 160 (`0xA0_0000`) with sound B1, and skips the boss 15-tick wait
  via `080BF09A` (`cmp r0, #0; bne 0x080BF10A`), so Phase 0 lasts only
  **2 ticks** (t=0..1). On tick 2 he emerges at height 48 (`0x30_0000`)
  with animation 3; on tick 6 he switches to animation 16, plays AB, and
  reads the selected target via `080BF168`. One Attack 5C (`080A0B88`)
  emits a 15-tick AI warning (`080A0AB4`) and dives to that panel; with
  `param1 == 0`, `080A0ADA` skips the mid-air puff. Both 080A0AFE and
  080A0B22 request sound 95 on the landing tick. ShadowMan lands at tick
  43 (animation 0) and completes his 50-tick recovery at tick 93.
  Action 20 variant 3 calls 0800D258 with 120 ticks, flag 2 and sound 109.
- **Forte**. For action 8D the first shot selects the target for 12 of
  16 draws when it is ahead, otherwise a cardinal neighbor. The second
  uses the eight surrounding squares (080C0C6C, 080C0CB8, 08010540).
  Attack 72 variant 2 has a one-count delay, no warning, a solid-panel
  check, effect 57 (10-54), modifier 1 and sound BB. Action 8F (080C0D64)
  attaches row 1E animation 32, waits 20 ticks then travels for eight
  ticks to (4-side,2). Landing table 080C0E88 checks `require = 0` and
  `exclude = 0F800000` (so occupancy cancels the blast, while broken/hole
  panels do not). On
  success it plays FC, uses animation 15 and effect 59 (08-19 animation
  35), then returns after a 60-count hold. 080C0F5E starts one square
  beyond the landing panel and reads the six offsets via 08013030.
  Each of the two far columns receives three 1705FF01 hits (`thrown_piercing_break`,
  breaks guard and pierces invisible), modifier 3, each with hitbox timer `[r0+0x20] = 10`
  (080C0FBC).
  0800A348 is skipped on already cracked panels.

### Additional projectile checks

- ThunderMan 56 (080BB724) uses animations 4, 3, 0 and 10. The native
  launch at 080BB83C looks up the selected target for each of three
  bolts spaced 30 ticks apart. 080A2388 spawns attack 71 with parameter
  zero, so the bolt does not run through dimming or shatter the panel.
- StarMan 8B calls 080A8286 with the panel and r4 = 20 hex (Confusion
  status base `0x20`). Attack A5 emits a 40-tick AI warning on the target
  panel (`080A81BC`), starts at a horizontal offset of minus 128 times
  the facing and height 160, with sprite 10-40 and sound 1CF. It waits
  eight ticks then moves four pixels horizontally and descends five per
  tick. On landing (`080A82A8`..`080A82AE`), it spawns a single-panel
  hitbox at height 5 with Confusion status `0x20` and spawns Effect 17
  (`0x080ACAE4` via `0x080ACB24`), a 30-tick sparkle shower that emits
  2–3 sprite 10-17 sparkles every 4 ticks around the landing point (no
  fire burst).
- Guts Machine Gun 46 uses its nonzero variant. 080B9C14 passes the next
  panel's center at height 28 to 080AA5F6. Attack B6 (`0x080AA4BC`) reads
  16-byte row 0 at `0x080AA4AC` (collision 4/5, mod 0, elem 0, spark 0,
  sprite 10-15 anim 0, highlight 1, limit 2, shadow 0, speed 19 px/tick).
  On init it stores its spawn column `start_x` at `+0x60` (`0x080AA530`);
  when crossing a panel center (`0x080AA590`), it checks
  `|panel_x - start_x| >= limit` (`0x080AA598..0x080AA5A8`), so rounds
  cover all 3 panels ahead (`owner.x + 1..3`) before spawning effect row
  0x56 and despawning at `start_x + 2 * facing`. Command `0x08023A6C`
  computes damage as `(Attack + 1) * 2` (`0x08023A88: add r0, #1; add r1, r0, r0`).
  The hammer 44 calls 08097EB8 with r4 = 100 hex, then a native hit with
  modifier 3. 08097AF6 selects the one-panel crack routine, waits 30
  ticks and uses 08097D4C for the normal operator's rocks.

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

### WoodMan and KnightMan jumps

Checked 2026-12-18 in BR4J, native Controller 3. Tick zero below is the
first call to the handler. At 08024BAC the ordinary step is replaced
by 6A (080BE2A8, WoodMan) and 7D (080BF458, KnightMan). Only 7D is
called immediately here. The separate chip placement entry 0800D57A
always uses action 7.

- Reserve the destination at +14/+15 and store the origin in the action
  block at +16/+17. Start animation 4 and set flag 40. The six-count
  delay starts decrementing on the following tick.
- Ticks 7 through 41 perform 35 integrations at 080BE35E or 080BF542.
  In 16.16 units X advances by column delta times 0x12492 and Y by row
  delta times 0xAF8A. Add vertical velocity to Z before subtracting
  0x8000 from it, starting at 0x88000. The peak is 76.5 pixels. Update
  panel coordinates from position, remove the region and set flag 20.
  KnightMan calls 08094B72 at five remaining with 0600FF01 and zero damage.
- At landing, process the trail on the origin, snap to the destination,
  release the reservation, restore region 1 and clear flag 20. Shake
  (2,15), sound A2 and animation 3. After nine ticks clear 40 and set
  02000000. The next phase restores animation 0 and counts down the
  supplied lag before 0800D60E.

### KnightMan's two iron balls

BR4J, 2026-12-18. Both commands use variant 1, bypassing the boss
delay. On tick 1 both call 08090BDC to suppress the worn 10-47 via
actor 57's +60 word (08090B70). Both attacks use 10-47 animation 19,
collision 6/5, modifier 3 and spark 0A. After a hit the region clears
until a panel change. Both light their current panel.

- Slot 1 (08023F94) uses action 7F, animation 10. Attack AD starts
  40 pixels ahead at height 42, spawns effect 2 and advances immediately.
  Row zero of 080A94F0 advances four pixels per tick until the integer
  X coordinate is outside [-150,150]. Launch sound 8C. The 90-count
  recovery re-enables the worn ball at seven remaining (tick 86).
- Slot 2 (08023FD8) uses action 80, animation 15. Attack AE starts
  at height 16 with sound 1D0. 080A972C places it relative to its user
  at (-facing × 30 × cosine, 30 × sine) in pixels. The angle advances
  by 8 before each placement and the attack ends at 256. The worn
  ball returns at the end of the 58-count recovery.

### PlantMan's vine

BR4J, 2026-12-18. Slot 2 at 0802411C selects 83 and sets block +0D
to 1. After animation 15 of 08-20 (2, 6, 3, 2 steps) ends, animation
10 holds for a ten-count. 080C0864 then locks a solid target panel
via 080C0B52. Under status mask A000, 080C0A96 picks an eligible
enemy panel via 0800A820 and the masks at 080C0ACC. No candidate
ends the action. The twenty-count warning flashes via 080C0A78 and
calls 080B41AC with ten remaining. At zero, 080AA484 places attack
B5, 0800A620 writes type 6 (grass) and sound 1CD plays. Recovery
uses +18 (10).

B5 checks flag 10 at init. It uses 10-4F, collision 0A/05, modifier
zero, status 10 (90-tick paralysis) and spark 4. An untriggered vine
counts from 40 through zero. A hit disables the region and starts
a separate 200-count. Animation 1 follows animation 0's 40 steps.
The vine leaves when that transition has occurred and the timer is
below 140. The timers pause during dimming.

### ThunderMan's cloud

BR4J, 2026-12-18. 0800E9D4 skips controller 2. Native Controller 3
passes damage word zero to 0808850C. Actor 33 spawns attack 6A via
080A18D0 at waypoint 4. The twelve pairs at 080884E0 trace columns
1 through 5 along row 1, down to row 3, back to column 1 and up.
Side zero mirrors columns via 7 minus X. The high bit of the row marks
corners that snap to the panel center. Level zero uses one pixel per
tick (080884FC). The controller tests mask 03800000 on the next and
current waypoints, retreating or waiting when blocked.

Attack 6A uses 10-2D animation 0 with ground shadow. In native mode
it uses collision 4/5, modifier zero, status 10 and no spark. A hit
removes its region until it changes panels or the 100-count expires.
The branch after 08045280 at 080A17EC skips the 6F firing path.
Action 56's separate bolts register a 40-tick single-panel warning
at 080A22E2 before their four flashes.

### WoodMan's attack leap and machine gun

BR4J, checked 2026-12-18. Tick 0 is the first call to the action
handler. The Controller 3 commands at 08023E9A and 08023E5E set
different action blocks.

- Action 6B (080BE4B0) uses callback 080B9C78, which returns the
  user's own panel. 080BE4DC checks status mask 5040, reserves that
  panel, sets animation 4 and starts a six-count. 080BE584 integrates
  54 times on ticks 7 through 60. Z starts at zero, velocity starts at
  27 pixels per tick and decreases by one after each addition. The
  peak is 378 pixels. Animation 15 starts on tick 33. The collision
  region is removed in flight. Landing snaps Z to zero, releases the
  reservation, restores region 1 and sets animation 7 with shake
  (2, 15) and sound A2. Sprite 08-0C animation 7 lasts 1 + 3 + 3
  steps. Animation 10 follows, then 080BE65A counts from 10 past zero.
- 080BE688 chooses 3 + (RNG & 1) panels. Masks at 080BE754 check
  enemy ownership alone. 0800A820 excludes the user. 08000A7E
  shuffles the candidates with one pair of draws per candidate.
  With more than three candidates the opposing navi's current panel
  (0800A9EE) moves to the front if present. 0809544E spawns attack
  07 on each selected panel in reverse order, modifier 3, element 4.
  Each gets a 70-count AI warning via 080B41AC. The operator requests
  one set and recovers for a ten-count. The dimming chip at 0808E2B0
  instead picks 4 or 5 and uses modifier 1 through 08095470.
  A tower checks solid ground and mask 03840000 after the warning
  flashes (08095358). Only the final spawn plays sound 13E on rising.
- Action 6C (080BE764) holds animation 18 at its first frame on
  ticks 0 through 10. The value 4 at action block +0C indexes
  080BE824 to select variant 1C. The shot count at +12 is three.
  080BE7DC fires on ticks 11, 28 and 45 with sound 8F and restarts
  animation 18 each time. Recovery ends on tick 56. Each round starts
  32 pixels forward at height 32. Attack 0B row 1C at 08095B6C uses
  sprite 10-3D animation 0, collision 4/5, modifier 0, element 4,
  spark 0, range 8 and speed 4 pixels per tick including the spawn
  tick. It has a ground shadow and no panel highlight.

### Thrown operator weapons

BR4J, checked 2026-12-19. Tick zero is the first handler invocation.
Attacks AF, A8 and AA use 080011D2 for initial velocity. On each
flight tick they integrate position before adding gravity, starting
on the spawn tick. They flash the target when bit 2 of the decremented
timer is set and land one update after the timer reaches zero. On
a non-solid landing they puff away (effect 15).

- IceMan 88 at 080C01E0. 0802408A supplies variant 1 and the same row
  three panels forward. Animation 6, attachment 4 (0C-02), sound 90
  and a 70-count AI warning for region 4. Release at tick 9 from
  X + 4 times the side sign, Z + 48. Recovery ends on tick 26. Attack AF
  (080A976C) uses 0C-02 animation 1, a separate 50-count warning
  on the center, 50 flight ticks and gravity -3000 hex. The flashes
  cover the center and its vertical neighbors. 080A9904 plays 13E
  and creates B0 on solid panels in that order. B0 (080A9964) uses
  10-49, Y + 1 pixel, aqua, collision A/5, modifier 3 and spark 2.
  Hits disable the region. After counting from 24 past zero, variant
  1 plays E5 and writes ice (type 7) even if the region was consumed.
- NapalmMan 8C (080BFCDC). 080BFD00 stores the selected target's
  panel, falling back to the opposing navi. Animation 7 begins on
  tick 1. 080BFD24 warns for two ticks at tick 20. 080BFC9A fires
  AA at tick 22 from X + 8 times the side sign and Z + 56 with sound 8C.
  The action ends at tick 54. AA (080A8C0C) uses 10-45 animation 1,
  45 flight ticks, gravity -A000 hex and a 45-count center warning.
  Variant 1 warns region F with two remaining for four ticks.
  On landing the center uses A/5, the ring uses 4/5 (0405FF10),
  both fire with modifier 3. Sound BC. 080A8E62 shuffles region 10
  with 08000AB2 (secondary RNG). The next tick shows effect 6F
  (10-46) at the center and first half of this list. The remaining
  effects appear four ticks later.
- NapalmMan 8E (080BFD42). Animation 10 starts on ticks 1 and 18.
  080BFAAC samples the selected panel on tick 3. 080BFABC chooses
  an enemy panel outside that first 3x3 on tick 20, falling back to
  all enemy panels. Draw one positive RNG word modulo the candidate
  count. Both A8 shots leave at X + 16 times the side sign, Z + 48 with
  sound 8C. Recovery ends at tick 49. A8 (080A8770) uses 10-45
  animation 0, a 66-count warning, 60 flight ticks and gravity
  -3000 hex. It activates A/5 modifier 3 at landing, plays 70 and
  shows effect 0 at Z + 12. A hit consumes the shot. If still active
  on solid ground 19 ticks later, 0809598A spawns attack A for
  60 ticks, sprite 0C-11, collision 4/5 modifier 3, sound A9.
- NumberMan 50 (080BC8A6). Sound 90 starts with animation 6.
  Release on tick 10, Z + 24, three panels forward. The die warns
  the landing panel in flight (08094F1A) and on each bounce tick
  (08094FD8), then the 3x3 for 60 ticks (08095024). The operator
  recovers through tick 51 independently of the die.
- The chip throw 09 (080B4AE2) uses a separate release on tick 9
  and six recovery ticks after tick 20. Variant dispatch is at
  080B4BB8. The common attack 08 travels for 40 ticks using the
  16.16 constants at 08095648 (X 2E666 times the side sign, gravity -2800,
  initial rise 20666, all hex). It adds gravity before moving.
  0800B3E4 returns 1 minus twice actor byte +16 (alliance). The
  native branch at 080B4B70 multiplies the release offset by this
  sign. 080956B4 copies the alliance into attack 08 and 08095598
  uses the same sign for velocity. Neither uses the sprite flip.

The native die clears its collision region at 08094E14. The fork at
08094F46 skips the low-height reactivation below 25 pixels. Bouncing
and showing the face leave this unchanged. The actual burst at
08095056 uses 0405FF0F and multiplies the damage halfword by the face.

### Passive callbacks and JunkMan

BR4J, checked 2026-12-19. The operator init table at 0800E938 and
per-frame callbacks at 0800F110 have distinct roles. In native mode
MetalMan takes the branch from 0800EA64 to 0800EA84, skipping gear
setup. ProtoMan's 0800F17E checks actor +64, set from the table at
0800EA44 indexed by NaviStats +25. This index is the halfword at
NaviStats +34 divided by 100 and capped at 10 in native mode
(0800F420). The damage cancellation in 0808A83C also requires actor
+68. The setter 080BBD28 is called by actions 5C and 5D and only
during a bounded timer window. Do not infer a permanent guard from
the nonzero level alone.

JunkMan's 0800EA9C calls 0808DB68, which draws a direction, initializes
the timer to one and clears row history. Native damage word 0080000A.
0800F192 excludes controller 2. While fighting outside dimming,
0808DD9A decrements the timer and on zero reloads 120 for link battles.
Choose at most one piece per row. Prefer the row from three spawns ago
when available and the low nibble of 08001392 is outside 1, 6, 8, D
(table 0808DE64). Otherwise scan rows 1 through 3 ascending. When
more than one is free, use the low byte of a new draw modulo the count.
Spawn on column 2 for side zero, 5 for side one via 080A6A7C.

Attack 96 at 080A6870 uses 10-3C, random horizontal flip, collision
C/D, modifier 3, spark 6, one HP. Sound A0 on entry. Animation 0
changes to 1 when finished. After 21 stationary ticks, play BF and
choose a forward speed from 20000, 30000, 3C000 hex by the low
byte of 08001392 modulo three. A lethal hit switches to animation
2, 10 HP, guard bit 1 and speed C000 hex. Do not reroll speed if
broken before moving. A second lethal hit explodes. Release the row
on removal. Dimming stops motion but allows damage processing.

080BD94A creates the press at tick 55, opens a 16-count counter
window and warns region 8 for 50 ticks. 08094090 copies the owner's
visibility. End of animation changes the probe handler to 0809414C,
a no-op. The artwork stays until the owner clears byte +73 on
recovery (080BD9B4) or another action (0808DD84).

During dimming, 080AA314 and 08014FAA skip the vine and cloud sprite
steps. 080A17EA skips cloud motion but still reaches 080A1834, the
rearm timer. Region changes and rearming reset the count and increment
it to one in the same update. Effect 83 inherits flags 19 from pool
four at 08002C8E. 080B4190 still decrements its warning during dimming.

### SearchMan and FireMan

BR4J, checked 2026-12-19. SearchMan command 08023B86 passes five
rounds to action 3C at 080BA7FE. Animations 4, 3, F start on ticks
0, 4, 8. On tick 8 open the 20-count counter window and acquire one
panel via 080BA8DE. The selected target gets a 70-count warning.
Effect 31 variant 0 (080AEA4C) draws 10-23 at height 10, playing
128 for its first 20-count and 12F for its second 30-count. Each
volley cycle starts animation A and sound BB on ticks 29, 39, 49,
59, 69. Four ticks after each sound call 080A0304 with the saved
panel and type 19. Attack 57 uses modifier 3 and spark zero.
Recovery ends at tick 110.

FireMan command 08023BC4 supplies 10 for the initial countdown at
080BAE78. Flame starts on tick 11. 080BAEF4 plays sound A8 when
the low nibble of the remaining count equals C, on ticks 11, 27,
43 and 59. Return to idle on tick 72.

### Counter windows and action durations across all 24 Controller-3 weapon actions

Verified in BR4J (2026-12-24). Each entry records the exact tick (0-indexed from the first handler invocation) where the handler calls `0x0800B884` (`OpenCounterWindow(r0=ticks)`), the counter duration passed, and the tick where the handler calls `0x0800D5EC` (or `0x0800D5BC` for IceMan `0x88`) to return to idle. Actions with `none` never call `0x0800B884`.

| Navi | Action | Handler | Counter window (`open_tick`, `duration`) | Exit tick | Exit routine |
|---|---|---|---|---|---|
| Roll | `0x2D` (Roll Arrow) | `0x080B8F16` | `(0, 20)` | 45 | `0x0800D5EC` |
| GutsMan | `0x44` (Guts Hammer) | `0x080B99B2` | `(0, 20)` | 71 | `0x0800D5EC` |
| GutsMan | `0x46` (Guts Machine Gun) | `0x080B9B5E` | `(16, 20)` | 82 | `0x0800D5EC` |
| SearchMan | `0x3C` (Scope Gun) | `0x080BA7FE` | `(8, 20)` | 110 | `0x0800D5EC` |
| FireMan | `0x4B` (Fire Arm) | `0x080BAE54` | `(0, 20)` | 72 | `0x0800D5EC` |
| ThunderMan | `0x56` (Thunder Bolt) | `0x080BB724` | `(39, 10)` | 150 | `0x0800D5EC` |
| NumberMan | `0x50` (Dice Bomb) | `0x080BC8A6` | `(0, 20)` | 51 | `0x0800D5EC` |
| MetalMan | `0x66` (Metal Blade) | `0x080BD0B8` | `(34, 15)` | 94 | `0x0800D5EC` |
| MetalMan | `0x68` (Metal Fist) | `0x080BD304` | `(41, 10)` | 109 | `0x0800D5EC` |
| JunkMan | `0x6F` (Junk Press) | `0x080BD858` | `(55, 16)` | 105 | `0x0800D5EC` |
| AquaMan | `0x52` (Aqua Shot) | `0x080BDBA6` | `(0, 16)` | 48 | `0x0800D5EC` |
| WoodMan | `0x6B` (Wood Tower) | `0x080BE4B0` | `(68, 20)` | 89 | `0x0800D5EC` |
| WoodMan | `0x6C` (Wood Machine Gun) | `0x080BE764` | `(0, 20)` | 56 | `0x0800D5EC` |
| StarMan | `0x8B` (Shining Star) | `0x080BEE34` | none | 21 | `0x0800D5EC` |
| ShadowMan | `0x76` (Shuriken) | `0x080BF068` | none | 93 | `0x0800D5EC` |
| KnightMan | `0x7F` (Royal Wrecking Ball) | `0x080BF74E` | `(1, 16)` | 92 | `0x0800D5EC` |
| KnightMan | `0x80` (Knight Crush) | `0x080BF826` | `(1, 16)` | 59 | `0x0800D5EC` |
| NapalmMan | `0x8C` (Napalm Bomb) | `0x080BFCDC` | `(1, 16)` | 54 | `0x0800D5EC` |
| NapalmMan | `0x8E` (Vulcan / Fire Bomb) | `0x080BFD42` | none | 49 | `0x0800D5EC` |
| IceMan | `0x88` (Ice Wave / Bomb) | `0x080C01E0` | `(0, 16)` | 26 | `0x0800D5BC` |
| ElecMan | `0x89` (Thunder Ball) | `0x080C02B8` | `(0, 16)` | 21 | `0x0800D5EC` |
| PlantMan | `0x83` (Plant Vine) | `0x080C07E0` | `(13, 16)` | 56 | `0x0800D5EC` |
| Forte | `0x8D` (Shooting Buster) | `0x080C0BB4` | `(0, 20)` | 84 | `0x0800D5EC` |
| Forte | `0x8F` (Darkness Overload) | `0x080C0D64` | `(29, 20)` | 112 | `0x0800D5EC` |
