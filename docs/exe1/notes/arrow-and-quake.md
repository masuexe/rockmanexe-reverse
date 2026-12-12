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
