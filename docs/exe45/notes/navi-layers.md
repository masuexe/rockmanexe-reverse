# Playable navi layers in BR4J

Verified 2026-12-18. The sprite pair in [the navi asset table](controller3-navis.md)
gives the base actor. At 0x0801120E the player also calls 0x0800E920.
It indexes 0x0800E938 by NaviStats +0x23. This table is separate from
the stat hooks at 0x0800E668.

## Actor 0x57

Three entries call 0x08090BA2 with a sprite pair in r4 and store the
result at actor +0x60. Both upper bytes are zero, including the
animation offset. The playable Forte cape is independent of the Bass
chip's 08-19 sheet.

| ID | Player | Routine | r4 | Sprite | Layer |
|---|---|---|---|---|---|
| 5 | FireMan | 0x0800E9C4 | 0x0810 | 10-08 | head flame |
| 17 | KnightMan | 0x0800EB00 | 0x4710 | 10-47 | spiked ball |
| 22 | Forte | 0x0800EB18 | 0x5310 | 10-53 | cape |

0x08090BA2 sets the owner at +0x4C and copies the side to +0x16.
0x0809093C loads the sprite from +4 and +5, the owner's palette and
the owner's animation plus +7. At 0x08090A00 the layer copies the
owner's animation, position, visibility, palette and shading. During
[target selection](tactics-menu.md) 0x08020EC4 writes the selected
actor's shade through 0x08002862. Both the update at 0x08090A34
and the paused path at 0x080909EC read the owner's shade through
0x0800286E and apply it to the layer through 0x08002862.

In the table at 0x0800EB40 FireMan and Forte call 0x08090BC8 to
invalidate the loaded animation at +0x11. KnightMan calls 0x08090BD2
to set the layer's +0x60 to 1. With flag 0x1E30 clear, 0x0800EFEE
dispatches through 0x0800F010. The three routines at 0x0800F08C,
0x0800F0D4 and 0x0800F0EA call 0x08090BC2 on a non-null +0x60
to set the layer's lifecycle word to 8.
