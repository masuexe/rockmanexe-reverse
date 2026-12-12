# BoyBomb1–3 placement and push requirements

Verified on Red Sun (US, B4WE) by Thumb disassembly and table inspection, 2026-12-12.
The chip uses effect 0x67 and the nonzero variant of attack object 0x3E. The ordinary
buster damages the bomb in place. AirShot can push it one square.

## Placement

The controller's effect at `0x080E9510` calls `0x080E956C` with the controller's
side at +0x16. The user's coordinates do not enter the selection.

* `0x0800A244` visits rows 1 through 3, scanning x from 6 down to 1 for side 0
  and from 1 up to 6 for side 1. At the first panel owned by the side, it checks
  the masks with `0x08009EAC` and ends that row even if the check fails. Accepted
  coordinates occupy one byte each, `(y << 4) | x`, in row order.
* The mask pairs at `0x080E95C0` are (required 0x10, forbidden 0x0F8800A0) for
  side 0 and (0x30, 0x0F880080) for side 1. This prefers solid, free row fronts.
  A stolen panel can change the front of one row independently of the others.
* If the list is empty, `0x080E95A4` zeroes both masks for a second pass.
  The address formed just before that from `0x080E95D0` is never dereferenced.
  An empty second pass returns zero.
* With at least one candidate, `0x080E9586` calls the positive RNG2 routine
  (`0x08001B16`) and takes the remainder modulo the count with SWI 6.
  The chosen byte is unpacked to x in r0 and y in r1.

## Hit and fuse

Attack object 0x3E starts with 150 HP (`0x080D4FB2`). The placement sound is
0xAA. The fade timer starts at 15 and exits on underflow after 16 updates.
On a valid panel, `0x080D5312` starts a 60-tick fuse, clears moving (0x40),
sets move complete (0x80000) and copies the current panel to the destination.
The countdown at `0x080D5110` takes the chip variant to `0x080D5164` on zero
for the 3×3 blast (region 0x0F, packed word 0x0405FF0F, sound 0xBC).

The hit path explains why a damage flash alone does not imply motion.

1. At `0x08012C40` the incoming collision's modifier byte (+0x0C) is ORed
   into the receiving collision's final modifier (+0x0D).
2. The bomb update calls `0x0801393E` at `0x080D504E`. After processing
   move completion, `0x08013970–0x08013992` requires a nonzero
   `modifier & 0xFC`, a clear moving bit and a set `modifier & 1` before
   setting the pushed flag (0x100). Damage is retained.
3. Projectile row 0 at `0x080CD2A8` has modifier 0x00 at +2. AirShot's row 4
   at `0x080CD2CC` has 0x21, which passes both modifier checks.

EXE5 handles ordinary buster hits differently. See the
[EXE5 obstacle push routine](../../exe5/rom-map.md) at 0x08017A78 and 0x08017AD8.
