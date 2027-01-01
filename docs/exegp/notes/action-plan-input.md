# Changing the Action Plan and ordering two Slot-Ins

A89J, 2026-12-31. Tested in libmgba 0.10.2. The Action Plan is the
three-slot route drawn before the turn banner. Slot-In is a separate
operation during combat. The same shoulder buttons serve both purposes.

## Changing the route

Hold L and R together while the route is on screen with at least 50%
gauge. One sampled frame of overlap suffices. Confirm Yes with A to
spend the entire gauge and show the new route. Down then A selects No
and continues with the original route. B cancels and can also toggle
automatic text. The choice waits for input even with red arrows.

The display setup at `0x080302A2` and `0x080302C6` checks each gauge
against 49. For a local side it enables the joint mask `0x300`. The call
at `0x08030306` polls `0x08034A48` during the route. With stage base
`S = 0x0200B810`, the poll requires all of the following.

- `S[6] & 0x88 == 0`.
- The side's halfword at +0x14 or +0x16 equals 0x1000.
- The held mask at `0x02002F50` contains both bits. Pressing L then R
  without overlap fails. Holding one and adding the other works.
- The side's byte at +0x18A or +0x18B is greater than 49.

The poll writes 4 to the side's nibble at +0x190 (low for left, high
for right). The script at `0x08030394` presents the question. In solo
play the Yes branches call the selector at `0x0803040E` and
`0x08030444` and clear the corresponding gauge. The link branch
exchanges a choice at `0x080304EC` and `0x08030506`. After receiving it,
the code checks left then right at `0x08030562` and `0x080305A2`.
Each requested side gets a fresh path and zero gauge. This last
description follows the instructions, without a live cable capture.

## How the new route is drawn

The calls pass 1 in r3 to `0x08028F44`. This takes the loop at
`0x08028F68`, distinct from the [opening draw](round6-selection-rule.md).
Each row consumes one draw from `0x0803FDC8`. A repeat path is possible.

```text
previous = 0
for row in 1, 2, 3
    lo = previous + row
    bits = draw() & 3
    if HP[lo] != 0 and HP[lo + 1] == 0
        offset = int(bits == 0)
    else
        offset = bits >> 1
    previous = lo + offset
    emit previous
```

Only the live lower slot paired with a zero-HP higher slot gets the
three-out-of-four preference. Reversing their health gives the ordinary
two-out-of-four split. The test reads record HP at +2. It does not
check SP or require the new route to avoid blanks.

## Reproduction and timing

Use disposable copies with [the round 17 harness](round17-neutral-navis.md).
Use opening seed 0x3F52, install 200 vs 239 with DENSE at frame 2419.
Frame +0 is 2420, sampled after input. Set the left gauge **before**
opening the route so the displayed button hint and the poll agree.

- With gauge 80, pulse B at +0. The red arrows persist. Without further
  input, the route starts at +33 and the turn banner starts at +116.
  One-frame L+R at +32 fails, +33 and +115 succeed, +116 fails.
  With B again at +60 the green arrows persist and the route waits.
  In that wait, L or R alone fails. L+R at +161 works at 50, 80 and
  100, and fails at 0 and 49. See [arrow timing](turn-callout.md).
- With B at +0, L+R at +60, and A at +360, the stage returns to
  03 00 02 00 at +375. Left 1-4-8 becomes 1-3-6, right stays 1-3-7,
  word AC25 becomes 0D5C and 80 becomes 0. Down at +360 then A at +370
  preserves both routes, word and gauge. B at +360 also preserves them
  and changes red arrows to green.
- Restore the question at +360 before A. Set the word to each of 0–15
  and the nine left program HP values to 100 or 0 according to each
  pattern 111111111, 101010101, 010101010, 000000000. At +380 all 64
  path and word pairs match the loop above.
- For a later turn, use 200 vs 200 with nine chip 1 records and R/L
  4/9 per side. Set both Navi HP to 999 before +0. Pulse only B at +0.
  Both gauges grow naturally to 80 by turn 3 at +3424. At +3534 the
  banner has started with red arrows. Pulsing L+R at +3506 instead
  enters the change prompt. A pulse one frame later at +3507 spends
  the left gauge on a normal Slot-In request.
- As a separate control, set S[6] to 0x30 at frame 2419, pulse A at
  +0 and B at +95. The route waits at +295 with green arrows.
  A or B at +296 advances to 03 00 02 05 by +341 with green arrows.
  Leaving input released keeps the route open. Forcing this flag
  exercises only part of link play.

## Two manual R requests

Use the same opening with 200 vs 200, nine chip 1 records and R/L 4/9.
Keep the original Navi HP. Pulse B at +0. At +335 replace the two R
records with the catalog rows below, set both gauges to 100 and set
bit 0x10 in S[6] to suppress AI. For each R pulse set only the intended
side's controller halfword to 0x1000 and the other to zero. Pulse at
+336 and +347, then repeat with the seats reversed in time.

Both orders give left request 0x20 and right 0x10 at +487, then left
0x30 and right 0x20 at +653. Both are 0x30 at +737. Read spent SP at
S+0x9C and S+0x12C to distinguish attack order from entry animation.

| Left R | Right R | First SP cleared at +737 | Other SP cleared |
| --- | --- | --- | --- |
| 16 | 4 | Right | +1004 |
| 4 | 16 | Left | +1016 |
| 4 | 4 | Left for this seed | +1016 |
| 180 | 123 | Left | +976 |
| 123 | 180 | Right | +961 |

The pending request dispatch checks left before right at `0x08028E1C`.
The action path calls the [initiative comparison](full-battle-engine-and-assets.md)
at `0x080290C4`. See also the [solo control](round16-player-slot-in.md).
With two pending successes, the earlier button does not guarantee the
first attack.

Timing matters. With 16 vs 4 and left at +336, right at +424 registered.
Right at +537 during the first cut-in left the right gauge at 100 and
request byte at zero. S[6] was 0xB0 and the mask at `0x08028A56`
blocked registration. Repeating without bit 0x10 accepted right at +537
with S[6] = 0x20. These are controlled single-core tests. They do not
establish how two linked consoles exchange or synchronize requests.

## HUD motion, evasion and lethal damage

A89J, 2026-12-31. Use the opening above with frame 2420 as +0.
The green manual arrows alternate tiles every eight frames. After B
at +0 the red automatic arrows alternate about every four frames.

For the entry strip, use Navi 200 on both sides, nine copies of chip 1
per side and R/L 4/9. Pulse B at +0, set the left gauge to 85 at +333
and pulse R at +336. Count columns from zero within the left 12-tile
strip, excluding its outside cap. Relative to the R pulse the badge
occupies columns 9, 7, 6, 5, 4, 3, 2, 1, 0 on frames 2 through 10.
On frames 255 through 260 it moves through 3, 6, 8, 9, 10, 11 and
then disappears.

Run the same decks again without R or the gauge edit. Set both Navi HP
to 10 at frame 2419 and pulse B at +0. Right Cannon hits left at +350.
The number reads 60 even though only 10 HP remain. The defender is a
white silhouette from +350 through +359, regains color, turns white
again at +374 and is gone by +416.

With normal HP and zero accuracy in the nine right program records,
the attack misses. The left sprite moves from OAM x=45 to x=25 for
+338 through +366, rises from y=52 to y=47 near the middle and returns
by +369. No separate MISS badge appears.

## Manual draw speed and deletion sequence

Measured 2027-01-01 on A89J in libmgba 0.10.2, using the opening above
with 200 vs 200, nine Cannons and R/L 4/9 per side. The frame timings
below use the first frame of scene 4 as zero for the deck and the
first white frame of the lethal hit as zero for deletion.

With 500 HP, pulse A at opening +100 to enter the deck at +115 in
manual mode. In a separate run pulse only B at opening +0 to enter
at +33 in automatic mode. Read the M4A player header and clock at
offsets 0 and 12 via 0x08160604, matching headers against 0x08160658.
The clock restarts even on successive calls for the same sound.

| Mode | SFX 114 restarts | Close SFX 163 | First turn banner frame |
|---|---|---|---|
| Manual | 19, 42, 65, 88 | A at 165 | 182 |
| Automatic | 9, 21, 32, 44 | 73 | 83 |

The automatic draw advances about twice as fast. Switching back to
manual with B at opening +60 shifts the last two ticks to 38 and 61.
In manual mode an A pulse at deck +60 does not dismiss the deck.
A at +90 advances to the banner at +107. In automatic mode A at +44
advances to the banner at +54.

For deletion, set both Navi HP to 10 and pulse B at opening +0.
Right Cannon hits left at +350. The first damage pose sequence returns
to idle at hit +22. At +23 the digits show 60 and pose 8 returns. Pose
9 holds from +29 to +63. The last white frame at +64 uses the idle
pose. The Navi is absent from +65 onward.

- From +24 through +59, category 3 sub-ID 6 plays at (60, 80) in OBJ
  palette bank 4. Script 0 loops after 22 frames, so the expanding ring
  and diagonal streaks restart at +46. The damage digits disappear with
  the effect. The seven 192-byte rows at 0x06014000, stride 1024, match
  the source at 0x0840F8E0. The palette matches 0x0840FE20.
- Sound 127 starts at +63. The damage page starts at +68, static and
  sound 167 at +106, the critical damage page at +110 and the logout
  banner scene at +134. Scene 10 runs for 119 frames. Pressing B at
  opening +462 holds the critical damage page for manual confirmation.
- For the mirrored control set all right program SP to 1 before play.
  The ring now starts at x=181 on the right. The 36-frame duration and
  three-frame gap from effect removal to sound 127 are unchanged.

A89E has the same graphics and looping script. Its graphics record
and script are at 0x083FE254 and 0x083F7224. The corresponding A89J
addresses are 0x0840F8CC and 0x0840889C. Only A89J was timed here.
