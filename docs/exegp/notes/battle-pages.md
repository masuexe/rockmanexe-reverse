# Battle message pages

Verified with A89J and A89E in libmgba 0.10.2 on 2026-12-27.

## Capture

Use disposable copies and the [round 17 setup](round17-neutral-navis.md#capture).
Write seed `0x3F52` at frame 2265. Save the pre-selection state at 2419.
Install Navis 200 and 239 with the same chip in all nine slots on each side,
empty sockets. Source the 16-byte records from `0x082A1AE0` on A89J or
`0x0822740C` on A89E. Pulse A for one frame at 2420 + 31k. Read the scene
byte at `0x02005144` after each frame. Durations depend on input.

## Opening and action sequence

The first state 14 greets the player before path selection. There is a
[separate announcement](turn-callout.md) after each turn banner.
The first Cannon attack on A89J goes through these states.

| Scene | First frame | Page or action |
| --- | ---: | --- |
| 14 | 2742 | First turn announcement |
| 12 | 2807 | Acting Navi card and name |
| 12 | 2888 | Cannon card and launch text |
| 6 | 2981 | Attack dispatch |
| 12 | 3024 | Damage report |

With this input sequence the first two glyphs appear at +11 and +16.
The A pulse at +16 completes the text at +17. The prompt is visible
from +18 through +48 inclusive.

For an R insertion, install chip 4 in R, write 100 to `0x0200B99A`, and
also pulse R at 2699 + 4k through 3099. State 7 starts at 2808. State 12
shows the inserted chip at 2953, its user at 3043 and the launch at 3136.
State 6 begins at 3229.

## Text reveal speed

Verified on A89J and A89E with libmgba 0.10.2 on 2026-12-28. Use the
[capture setup](#capture) with IceMan (208) on both sides, LifeAur3 (154)
in slot 1 and BigBomb (19) in slots 2–9. Count +0 from the first sample
of each state 12. Compare the 8×16 cells against the completed page to
find the frame on which each glyph becomes visible.

| Input | First IceMan action page on A89J | Same page on A89E |
| --- | --- | --- |
| Manual, no A during printing | +11, +16, +21, …, +66 | +11 through +46, second line +56 through +86 |
| A every 31 frames from 2420, landing at +16 | Two glyphs, remainder at +17 | Same, including line 2 |
| First A on this page at +24 | Three glyphs, remainder at +25 | Same, including line 2 |
| B at 2420 only, automatic | Whole line at +11 | Whole lines at +11 and +12 |

In manual mode each glyph takes five frames. Spaces and line breaks
each consume one such interval. A during printing fills the rest of the
page on the next frame. On the LifeAur3 use page the first glyphs appear
at +14, +19 and +24. A at +24 fills both lines at +25 on both versions.

In [automatic mode](turn-callout.md#automatic-confirmation-and-the-lower-gauge-arrows)
each successive frame reveals one complete line. On both versions the
LifeAur3 use page prints at +14 and +15, and the placement report prints
at +14, +15 and +16. The first line of the next actor page starts at +21.
The delay before printing can change even within one turn.

### Card changes, prompts and switching modes

In the same automatic run on both versions, compare the first complete
line at y=96 with the final line image before the prompt disappears.

| Card transition | First text | Example |
| --- | ---: | --- |
| Window opens | +11 | First IceMan action after Mr. Prog |
| Same card | +5 | Second placement report to third action, guard to no damage |
| New card on the same side | +14 | IceMan to LifeAur3 and back |
| Other side | +21 | First placement report to second action, BigBomb to opposing guard |

The timing above covers pages without HP loss. For a damage report,
install Navis 200 and 239 and give both sides nine copies of the same
chip. Keep automatic mode on. Count the lit segments in the 48-pixel
green bar at y=148, starting at x=8 or 184. Both versions display the
pre-hit bar at +17, remove the first segment at +21 and remove one more
every three frames. The first line appears three frames after the last
segment disappears. The following Cannon actor page reuses the damaged
Navi's card and starts printing at +5.

| Chip ID | First hit | HP bar | First line |
| ---: | ---: | ---: | ---: |
| 4 | 30 | 24 → 22 | +27 |
| 1 | 60 | 24 → 21 | +30 |
| 2 | 80 | 24 → 20 | +33 |
| 54 | 90 | 24 → 19 | +36 |
| 3 | 120 | 24 → 18 | +39 |

Sample the small green prompt in the bottom-right 16×16 pixels of the
window. In automatic mode the first actor, chip and placement pages
show it for ten frames beginning one frame after the last line. In
manual mode the first actor prompt starts at +72 on A89J and +92 on
A89E with no A during printing, or at +18 on both with A at +16.

* Enter the first actor page in manual mode using the A pulses through
  frame 2761. Press B once at +18. The first line completes at +19 and
  A89E adds the second at +20. The prompt again lasts ten frames.
* With B at 2420, press B again at +15 on the first actor page. Both
  versions keep the full text and prompt through +200 without input.

## Selecting the text

| Resource | A89J | A89E |
| --- | --- | --- |
| Greeting pointer | `0x082A83AC` | `0x0822DE1C` |
| Greeting text | `0x0814F554` | `0x080F3860` |
| Actor message group | `0x082A84C4` | `0x0822DF3C` |
| Program dispatch | `0x0802F340` | `0x0802F5E8` |
| First and last handlers | `0x0802F638–0x0802F654` | `0x0802F8E0–0x0802F8FC` |
| Navi attack names | `0x082A3EFC` | `0x08229828` |

The 190 dispatch words use index `chip_id - 1`. Each points to a Thumb
`MOVS r1, #message` instruction. The handlers are four bytes apart.

| Message | Meaning | Entries per version |
| --- | --- | ---: |
| 0x19 | Use | 59 |
| 0x23 | Fire | 34 |
| 0x24 | Throw | 25 |
| 0x25 | Slice | 17 |
| 0x30 | Punch | 5 |
| 0x31 | Smash | 2 |
| 0x32 | Set | 47 |
| 0x42 | AirShoes | 1 |

For each of IDs 1–190, reload the checkpoint, change the nine slots and
sample the second state 12 at +52. The text masks outside the colored name
fields distinguish the groups on both versions. ID 115 (Catcher) has a
0x32 entry but the tested action bypasses it and shows a Navi attack.
The 49-entry move table uses index `navi_id - 200`. Examples include
ChgShot for 200 and NormBstr for 239. Code 0x87 in the move for 220
represents a period.

## Card window and glyphs

The active card occupies 64 pixels at the side of its owner. The 22-column
window starts at (64,88) for a left card or (0,88) for a right card. The
first text cell is at (72,96) or (8,96) with a 16 px line stride. The
first seven left-edge tiles are indices 0, 1, 2, 3, 4, 1, 5 from the six
32-byte tiles at `0x0830CAA0` on both versions. The bottom-left corner
uses `0x0830CA40`. The HP gauge shows 24, 21, 18 and 15 ticks for
500, 440, 380 and 320 HP out of 500.

Index the 512 halfwords at `0x0805C264` (A89J) or `0x0805C55C` (A89E)
by script glyph code. Multiply the result by 64 and add the font base
`0x0805C704` or `0x0805C9FC`. For example, A89J 発 maps from 0x1BB
to 0x197 and 射 from 0x1D1 to 0x1AA. Names change both ink (3) and
shadow (2) with the side.

## Reports and end of battle

- A dodge and the absence of damage occupy two pages. Barrier (145)
  against MegaCannon shows the block, no damage, expiry and removal separately.
- With A89J field byte `0x0200B82D` set to 1 or 6 in the Cannon setup,
  state 13 starts at 5804 with an empty portrait area. Individual card
  reports start at 5876.
- A knockout reports damage, then critical damage, then the logout banner
  in state 10.
- Set `0x0200B82C` to 10 at frame 2419. With Cannons, state 10 starts at
  5804 (time up). State 14 introduces the judgment at 5923, compares
  deleted chip counts at 6000 and compares Navi HP lost at 6062. State 12
  shows the winning card at 6124. With Sword (23), unequal deletion counts
  skip the HP comparison. With Barrier (145), both comparisons tie and an
  additional page announces the draw of lots.
