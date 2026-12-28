# Mr. Prog's turn announcement

Verified on A89J and A89E with libmgba 0.10.2 on 2026-12-27.

## Position in the battle

After the program paths are selected, state 5 displays the turn banner.
State 14 then presents Mr. Prog's page. The next [state 12](battle-launch.md)
names the actor, and another page describes the chip. The initial state 14
before path selection is a separate message.

Use the [round 17 opening](round17-neutral-navis.md#capture) on disposable
copies, seed `0x3F52`, then pulse A every 31 frames starting at 2420.
For A89J install Navis 200 and 239 with nine Cannons each, empty sockets.
For A89E these samples used a copy of the same starting save with its original
decks. Read the scene byte at `0x02005144` after each frame.

| Version and turn | Selection (4) | Banner (5) | Mr. Prog (14) | Actor (12) |
| --- | ---: | ---: | ---: | ---: |
| A89J 1 | 2497 | 2623 | 2742 | 2807 |
| A89J 2 | 5805 | 5909 | 6028 | 6093 |
| A89E 1 | 2466 | 2592 | 2711 | 2776 |

Setting A89J `0x0200B82C` to 10 at frame 2419 gives FINAL TURN followed
by the same message with two decimal digits.

## Page timing

Count from the first sample of state 14. The following offsets apply to the
A pulses above on turn 1 of both versions.

| Offset | Visible result |
| ---: | --- |
| 0–1 | Clear field |
| 2–8 | Top of the box moves from y=136 to 88 in 8 px steps |
| 11, 16 | First and second glyphs appear |
| 12–16 | Open mouth |
| 20 | A completes the text |
| 21–51 | Prompt arrow |
| 52–55 | Complete text without the arrow |
| 56–61 | Text cleared, box descends from y=104 to 144 in 8 px steps |
| 62–64 | Clear field, state 0 at +64 |

The duration depends on input. With A released before the page starts on
A89J, glyphs appear every five frames from +11 through +66, including a
space at +41. The prompt appears at +72 and waits for input.
In automatic mode the entire first turn announcement appears at +11
on both versions. See [text reveal speed](battle-pages.md#text-reveal-speed)
for the input sequence and the following action pages.

## Automatic confirmation and the lower gauge arrows

Verified with A89J and A89E in libmgba 0.10.2 on 2026-12-28.

The four arrows between the two Slot-In gauges show the confirmation
mode. Green means manual and red means automatic. Press B to switch.
Holding B through the opening, deck, banner and first attacks changes
the mode only once. A advances the current manual prompt without changing
the arrow color. The small arrow inside a message window is separate.

Use the [Cannon setup](battle-pages.md#capture) on both versions. Replace
the A pulses with the inputs below. Frame +0 is 2420. Sample the scene
byte at `0x02005144` after each frame and compare red and green intensity
inside x=110–129, y=153–158 of the framebuffer.

| Input | A89J | A89E |
| --- | --- | --- |
| B at +0, then release | Red +1, deck +33, turn banner +116, attack +332 | Red +1, deck +25, turn banner +108, attack +325 |
| B at +0, +60 and +270 | Green +61, holds deck until red +271, banner +280 | Same |
| B at +0 and +338 | Green +339 during attack, holds damage page from +375 | Green +339 during attack, holds damage page from +368 |

With no input after the second press in the last row the damage page
was still present at +619. The attack completed while the arrows were
green. The same attack and report both had red arrows with only B at +0.

## Text and portrait

| Resource | A89J | A89E |
| --- | --- | --- |
| Turn template | `0x0814F5A8` | `0x080F38DA` |
| 8×16 glyphs | `0x0805C704` | `0x0805C9FC` |
| Box and text palette | `0x0805C664` | `0x0805C95C` |
| Portrait tiles | `0x083B8104` | `0x083A7B24` |
| Portrait palette | `0x0807D558` | `0x0807E168` |

The templates read `{n}ターン!! ファイト!` and `Turn {n}!! Fight!`.
The little-endian word `0x0200` expands to the turn number, with digit
codes 1 through 10 for 0 through 9. The length markers are `0x800C` and
`0x800F`. Text starts at (64,96). Each glyph occupies two stacked 4bpp
tiles at the font base plus 64 times its [mapped index](battle-pages.md#card-window-and-glyphs). Color index 3 is the ink.

The box spans x=0–239, y=88–151. Mr. Prog occupies a 5×6 tile grid at
(8,96). The first 28 cells use tiles 0–27 in order. The last two reuse
tile 4. The open mouth replaces cells 21–23 with tiles 37–39. All 40
tiles match between the two versions.

## Prompt motion

A 2×2 block at (224,136) uses the box palette. The high, middle and
low tile groups start at `0x0830E6A0`, `0x0830E720` and `0x0830E7A0`
respectively on both versions. Green starts at y=140, 141 or 142.

A89J uses the running counter at `0x02003670`. For end-of-frame samples,
`((counter - 2) & 31) >> 3` selects high, middle, low, middle. The
corresponding upper-left tilemap halfwords at `0x02004C58` are
`0xB041`, `0xB045`, `0xB049`, `0xB045` one frame before display.
On turn 1 the visible sequence starts low at +21, middle at +28,
high at +36 and middle at +44. Turn 2 starts high at +21, middle at
+29, low at +37 and middle at +45. Adding 16 to the counter at frame
2755 swapped the high and low positions without changing the page timing.
