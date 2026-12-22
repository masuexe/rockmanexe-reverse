# EXEGP (A89J): action timing and the hit-stop writer

This is the round-2 continuation of battle-assets-animation.md. It records the
single writer of the animation hit-stop counter and the first verified sound
call beside it.

## 1. The hit-stop counter at state +0x12

The action update near 0x08012000 reaches a damage-show branch. At
0x080120C6 it sets r0 to 0xA4 and calls 0x0804A080 (gPlaySound). At
0x080120CC it sets r0 to 6 and 0x080120CE stores the byte to the state object
at +0x12. This is the only write seen when the counter changes from 0 to 6.

Single-step trace, from the settled idle after 3000 blank frames:

| Sample frame | state +0x12 | What the animation cursor does |
|---:|---:|---|
| 5920 | 0 | script 12, cursor 1, token 35 |
| 5921 | 6 | script 12, cursor 1, token 35 (unchanged) |
| 5922 | 5 | same |
| 5923 | 4 | same |
| 5924 | 3 | same |
| 5925 | 2 | same |
| 5926 | 1 | same |
| 5927 | 0 | script 13, cursor 0 (the next script is loaded) |

At 5927 the branch at 0x080120E8 sets r1 to 0xD (script 13) and calls
0x0800D79C. When the counter is not zero, this branch does not run. The
script cursor therefore stays on the same word for the six extra frames.
This is the hit-stop candidate. The write is at 0x080120CE and the count value
comes from the instruction at 0x080120CC.

The observed timeline for the first Shotgun episode is therefore:

| Event | Frame | Difference from episode start |
|---|---:|---:|
| damage becomes 500/470 in memory | 5759 | -159 |
| episode start (script 11, token 4) | 5918 | 0 |
| hit-stop counter first 6 | 5921 | +3 |
| hit-stop count 0 and script 13 loads | 5927 | +9 |
| last script frame | 5953 | +35 |
| token state returns to 0 | 5954 | +36 |

The HP halfword 0x0200B8C2 changes before this episode, not at its start. The
animation cannot be used as the damage timestamp. The damage memory write
path itself was not traced in this round.

## 2. The sound call at the hit

The same block calls 0x0804A080 with r0 = 0xA4 = 164 at 0x080120C8, just
before writing the counter. The path to the block is proved by the counter
change; the call argument comes from the instruction at 0x080120C6.
This is one verified event-to-SFX observation for the first Shotgun hit.

Other event sound ids remain unknown. In particular the previous round tried
to find a PC equal to 0x0804A080 and saw none; a PC check is not a reliable
trace here. This round relied on static instruction order plus the observed
state write. Do not treat the earlier negative PC observation as evidence.

## 3. Still open

- The action-to-script mapping for all chip/effect IDs.
- The other script setter sites (0x0800D79C has hundreds of call sites,
  including text code; they are not resolved by id).
- The writer of the HP change and all damage effect parameters.
- The chip effect sprites; no new effect resource was decoded this round.

## 4. Candidate effect descriptor lead (not validated)

At frame 5925 the visible OAM rises from 10 to 12 entries and uses palette
banks 2, 6 and 14. Those extra entries are effect sprites, not navi frames.
A 20-byte record cluster with the same field shape starts at 0x083C7CA4 and
has four records through 0x083C7CE0. For example record 0x083C7CE0 has
tile_offset 0x270, tile_bytes 0xC0, copy_flags word 0x00210040, palette offset
0x324 and palette_bytes 0x20. Record + 0x270 = 0x083C7F50, which is the
ROM source of the tile at tile index 0x100 in the frame-5925 OAM.
The palette size is 0x20 instead of the navi record's 0x100/0x140. This is a
candidate lead for the Shotgun hit effect. The OAM part list that accompanies
these records was not decoded and no pixel validation is claimed.

The frame-5925 upload log confirms the tile source link: SWI 0C r0=083C7F50
r1=06012000 r2=00000010 r3=00000040, then 083C7F90 to 06012400, then
083C7FD0 to 06012800. Record 083C7CE0's three 0x40 byte chunks fill OBJ
tiles 0x100, 0x120 and 0x140. The static tile bank equals the VRAM bytes.
The palette block and the OAM part list for this effect are still not matched.

## 5. Validated Shotgun hit-effect frame (frame 5925)

The frame-5925 OAM entries 0..4 are the Shotgun hit effect. They are drawn
from the 0x083C7CE0 tile bank (tiles 0x100, 0x120, 0x140) after the record's
three chunks (0x40 bytes each at 0x083C7F50/90/D0) and from palette bank 2
(ROM 0x083C7D30) and bank 6 (ROM 0x08421DC4). A decode using those ROM
bytes and the five observed OAM records produces 114 opaque pixels and
matches the independent frame-5925 capture 114 of 114 (0 mismatched).
The OAM record list itself is still taken from the captured frame (its
static table was not found). The palette-bank base is a convention: the
captured screen uses bank 2 for four parts and bank 6 for one part.
