# EXE1 Atk22 and Atk23 variants

Verified 2026-12-12 in AREE and AREJ, revision 0. Addresses below are in US / JP order.

## Player arrows

TriArrow, TriSpear and TriLance pass sub 1 (`08058264` / `0805800C`) to Atk22. The sprite selector at `08072DD0` / `08072B2C` loads sprite 142 for this sub. That sprite has just animation 0. The chip sequence waits 24 frames, fires three times with a countdown of 20, 14 or 8 frames, and waits the same countdown after the last shot before setting animation 19 with a 7-frame timer. This gives 91, 73 or 55 frames.

Atk22 init dispatches the movement function in the same update. The 4-frame countdown decrements on its first call at `08072ECC` / `08072C28`. On a blocking panel or out of bounds, the store at `08072F00` / `08072C5C` writes **the halfword 8** at +8. This selects outer state 8 and clears the secondary state at +9. On the next update, `08072F9A` / `08072CF6` frees the collision and releases the object. The 8-frame animation 2 and sound 152 belong to the other path, with secondary state 8 and sprite 143.

## Quake splash

Both versions use the signed coordinate bytes `00 FF 00 01 FF 00 01 00` at `0807325C` / `08072FB8`. The byte count table at `08073268` / `08072FC4` is `00 04 08`. The loop at `08073210` / `08072F6C` pre-decrements the count, adds the signed byte to **y**, then pre-decrements again and adds that byte to **x**.

| Chip | Extra panels in visit order |
| --- | --- |
| Quake1 | None |
| Quake2 | (0,+1), (0,−1) |
| Quake3 | (+1,0), (−1,0), (0,+1), (0,−1) |

Only the center receives Atk19 and the crack operation. The solid check after the center hit skips shaking, cracking and all splash on a hole. Each neighbor separately needs a solid panel for Eff04. The projectile goes through sprite 107 animations 2, 3 and 1 (9 frames, 4-frame loop, 6 frames), then sprite 33 animation 4 (28 frames) before the 6-frame drop from 48 px.

### Center effects and timing

Checked AREE and AREJ rev 0 on 2026-12-15. The center hit uses Atk19 with configuration `0x02030019` and duration 1. On contact its default spark is Fx00[0x19] (sprite 248, animation 0, six frames). Fx00 starts the animation and immediately steps it at `0807B4C8` / `0807B224` before calling its update routine at `0807B4DC` / `0807B238`. The Eff04 loop never visits the center.

Even on a miss or a hole, the next update spawns Fx00[0x0F] at the landing point (sprite 231, animation 0, four frames). The value 90 written to +0x1C at `0807324E` / `08072FAA` can be misleading. At `08073274` / `08072FD0`, the unsigned lower-or-same branch after subtracting 1 is **untaken** for 90 → 89. The code immediately calls the effect spawner at `08073280` / `08072FDC` and switches to destruction state 8. [B6XJ uses the same sequence](../../oss/notes/chips-and-dispatch.md#quake-impact).
