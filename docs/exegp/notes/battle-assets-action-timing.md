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

This animation capture records the HP transition at frame 5759. The short
HP-only replay in [the idle study](battle-assets.md) uses different input
timing and records it at 5744. Use the frame numbers below only for this
animation capture.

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

The captured list includes five entries. Only entries 1 through 4 are
covered by record 0x083C7CE0. Their tiles start at 0x100, 0x120 and 0x140,
loaded in three 0x40-byte chunks from 0x083C7F50, 0x083C7F90 and 0x083C7FD0.
They use palette bank 2 (0x083C7D30). The 114 opaque pixels from these four
entries match the captured frame. Entry 0 uses tile 0x210 and bank 6. Its
tile source remains unresolved and the validation excludes it. The sample
preserves it separately in `excluded_oam`. The OAM list comes from the capture.

## 6. Validated Triple Needle effect (frame 7065)

The frame-7065 Triple Needle effect is descriptor 0x083DDA84: tile_offset
0x14, tile_bytes 0x9A0, copy_flags word 0x00210160 (chunk 0x160), palette
offset 0x9A8, palette_bytes 0x100. The six extra OAM entries 0..5 use tiles
0x180/0x1A0/0x1C0/0x100/0x104. A decode from that record and the OAM entries
paints 399 opaque pixels and matches the independent frame-7065 capture 399 of
399 (0 mismatched). The palette block first palette is at block+12 and matches
OBJ palette bank 2.

## 7. Charge Shot effect (frame 8703), partly validated

The frame-8703 Charge Shot effect is descriptor 0x083FB7A4 in the cluster at
0x083FB740 (21 records). The descriptor gives tile_offset 0x15E0, tile_bytes 0x600, chunk 0xC0,
palette offset 0x1BD4, palette_bytes 0x20. Its tile bank matches VRAM exactly.
The five extra OAM entries 0..4 are decoded with palette bank 2 (ROM
0x083C7D30). The effect layer alone gives 350 opaque pixels with 344 matched
and 6 mismatched. All six differences are inside OAM entries 1 and 2 at
(48,90), (56,90), (56,91), (56,92), (74,88) and (81,88). Those two entries
have the OAM mosaic bit (a0 bit 12) set, and no mosaic size tried (1..5 in
both axes) reduced the mismatch. The likely cause is a pixel written by
another layer at those six points, not the effect art. This is the first
unexplained difference and it is bounded to 6 pixels.

## 8. Non-attack effect: Recovery 50 (negative result)

The turn-1 order-4 event is ノーマルナビ using リカバリー50 (chip 119). The HP
halfword 0x0200B8C2 changes from 410 to 460 at frame 7255. The visible OAM
count is 10 both before and after, and the ten entries are the same two navi
composites. The OBJ tile hash of 0x10000..0x12000 is unchanged. No recovery
sprite was found in the OBJ layer for this event. This is a measured
negative result, not a missing sample. A healing effect may be drawn by
another layer (HUD, BG or a screen effect) and that layer was not decoded.

## 9. Validated Satellite 3 effect (frame 7769, chip 68)

The frame-7769 Satellite 3 effect draws 13 extra OAM entries 0..12 with
palette bank 6. The tile data is not selected through a 20-byte descriptor
record. The upload log shows 16 raw blocks of 0x160 bytes:

    083D9028 -> 06013000    08426E48 -> 06013200
    083D9188 -> 06013400    08426FA8 -> 06013600
    083D92E8 -> 06013800    08427108 -> 06013A00
    083D9448 -> 06013C00    08427268 -> 06013E00
    084273C8 -> 06014200    08427528 -> 06014600
    08427688 -> 06014A00    084277E8 -> 06014E00
    08427948 -> 06015200    08427AA8 -> 06015600
    08427C08 -> 06015A00    08427D68 -> 06015E00

The palette comes from record 0x084268B4 palette block 0x08427EBC, first
palette at block+12. A decode with those ROM tiles, that ROM palette and the
captured OAM entries paints 1796 opaque pixels and matches the independent
frame-7769 capture 1796 of 1796 (0 mismatched).

So two effect formats exist:

| Format | Example | Tile source |
|---|---|---|
| 20-byte descriptor record | Shotgun, Triple Needle, Charge Shot | record + tile_offset, chunked |
| direct block upload | Satellite 3 | raw 0x160-byte ROM blocks |

The direct-block path does not use the record's tile_offset field. This is a
measured format difference, not a guess.

## 10. Post-KO flow states (first look)

After the 310-press route the state word is 04010301 at frame 15028 (HP 320/0).
No input leaves it there for at least 400 frames. Further A presses advance
it: 13 press units -> 04020606 at frame 15821 (OAM drops from 10 to 5, both
navi script/token fields are 0, screenshot shows バスティングレ), then
04020608, 0402060a. The victory pose / defeat pose is not identified.
