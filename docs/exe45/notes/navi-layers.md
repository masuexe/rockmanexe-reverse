# Playable navi layers in BR4J

Verified 2026-12-18. The sprite pair in [the navi asset table](controller3-navis.md)
gives the base actor. At 0x0801120E the player also calls 0x0800E920.
It indexes 0x0800E938 by NaviStats +0x23. This table is separate from
the [stat hooks](controller3-navis.md#init-hooks) at 0x0800E784 (Controller 3) and 0x0800E668 (Controller 2).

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

## Standing layers

Actor 0x5C uses the four sprite pairs at 0x08091294. Its init at
0x080912BC uses the first parameter as a row index. The common
update at 0x0809134C copies the owner's position and shade. The
dispatch at 0x08091518 hides the layer for nonzero owner animations.
WindMan's two layers also watch the word pointed to by their +0x60
to choose animation 0 or 1.

| ID | Player | Hook | Sprite | Owner slot |
|---|---|---|---|---|
| 3 | WindMan | 0x0800E99A | 10-28 and 10-29 | +0x64 and +0x68 |
| 8 | NumberMan | 0x0800EA50 | 10-06 | +0x74 |
| 11 | AquaMan | 0x0800EAE4 | 10-0C | +0x74 |

WindMan passes the address of his +0x60 to both children. NumberMan's
animation 0 starts with 25 ticks of blank tiles before the digits.
MetalMan (9) uses effect 0x31 instead. With flag 0x1E30 clear, the
branch at 0x0800EA84 calls 0x0808C264, storing its result at +0x74.
It uses row 5 at 0x080AE99C (10-39, animation 0, palette 0). The
initial coordinates are the actor's X and Z with Y minus one pixel.

## Held weapons

The Vulcan handler at 0x080B5C0A has first phase 0x080B5C2C.
0x080B5C42 reads NaviStats +0x23 and puts three times this byte
in the next byte of r4, with row 0x0D or 0x31 in the low byte.
0x08094A72 creates attack 2, writing its owner at +0x4C and the
link address at +0x60. For this call the link is the owner's +0x4C.

The 0C-1D sheet has 69 animations. Each of the 23 navi IDs has
a three-animation group, including the gaps at IDs 13 and 14.
For ShadowMan the group starts at 48. Using 0 places the barrel
near his feet. Other BR4J weapon sheets use one (0C-00, 0C-01,
0C-06), two (0C-19, 0C-2A) or three (0C-1E, 0C-39, 0C-3B)
animations per ID.
