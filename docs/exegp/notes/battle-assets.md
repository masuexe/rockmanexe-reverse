# EXEGP (A89J): battle sprite assets — the R4-S01 navi idle frame

This note records the first ROM-only reconstruction of the R4-S01 battle navi
layer. It uses only the ROM for pixels. The local mGBA frame is the reference
for the pixel comparison and is not stored in this repository.

Field names in brackets are the fields of
[samples/battle-assets/navi_descriptors.json](../samples/battle-assets/navi_descriptors.json).
The observed R4-S01 frame is in
[samples/battle-assets/r4s01_frames.json](../samples/battle-assets/r4s01_frames.json).
The comparison result is in
[samples/battle-assets/validation.json](../samples/battle-assets/validation.json).

See [battle-assets-animation.md](battle-assets-animation.md) for the second-round
navi animation state, script/token map and non-idle pixel checks.

## 1. Status

| Item | Status |
|---|---|
| 32-record Rockman descriptor table and record 0 | verified |
| 23-record Normal Navi descriptor table and record 0 | verified |
| tile bytes, palette bytes, record layout, upload path | verified |
| 10-piece OAM composition and its draw order | verified |
| 1506 opaque idle pixels against the local mGBA frame | 1506 match, 0 mismatch |
| R4-S01 Shotgun order 1 | state and HP verified; no navi sprite change |
| full 240x160 scene from ROM only | not done (BG2 and HUD remain) |
| per-event sound id | not verified |

## 2. The settled R4-S01 idle frame

R4-S01 has player navi 200 (ロックマン) and opponent navi 239 (ノーマルナビ).
Both are present in the battle record at 0x0200B830 (+0x00 = 200) and
0x0200B8C0 (+0x00 = 239). The measured snapshot is after 3000 blank frames
from the natural battle start (state word 03000117, HP 500/500).

The PPU control registers at this frame are:

| Register | Value |
|---|---:|
| DISPCNT (0x04000000) | 0x3600 |
| DISPSTAT (0x04000004) | 0x0029 |
| BG0CNT (0x04000008) | 0xC008 |
| BG1CNT (0x0400000A) | 0x0405 |
| BG2CNT (0x0400000C) | 0x260E |
| BG3CNT (0x0400000E) | 0x4204 |
| WININ / WINOUT | 0x003F / 0x000A |
| BLDCNT / BLDALPHA | 0x3F3F / 0x060A |

DISPCNT 0x3600 is mode 0 with BG1, BG2, OBJ and WIN0 enabled. BG0 and BG3 are
disabled. BG1CNT 0x0405 gives screen base 0x06002000 and character base
0x06004000. BG2CNT 0x260E gives screen base 0x06003000 and character base
0x0600C000. The OBJ tiles are at 0x06010000 and the 2-D tile mapping is used.

A live write probe supports the layer split. Zeroing the BG1 character block
removes the HUD. Zeroing the BG2 map or the BG2 character block removes the
field and floor. Zeroing the OBJ block removes the two navies. The HUD, field
and floor are therefore not part of the navi decoder. The BG2 scroll registers
are write-only: busRead16 returns the open-bus value 0x7838. HBlank DMA0 also
writes 0x04000018 (BG2HOFS) from 0x02000ED0 and 0x02001ED0. The per-line value
is not decoded.

## 3. The navi frame descriptor

Each navi frame is one 20-byte record. The record address is record_size *
frame_index plus the table base.

| Offset | Type | Name | Meaning |
|---:|---|---|---|
| 0x00 | u32 | tile_offset | add to the record address: tile source address |
| 0x04 | u32 | tile_bytes | low 22 bits: raw 4bpp tile byte count |
| 0x08 | u16 | chunk_bytes | size of one upload chunk (0x80 = 4 tiles, 0x100 = 8 tiles) |
| 0x0A | u16 | copy_flags | bit 0 is the direct-copy flag. ((v >> 3) & 0x1F) << 8 is the byte step of the destination tile index |
| 0x0C | u32 | palette_offset | add to the record address: palette block address |
| 0x10 | u32 | palette_bytes | byte size of the palette block |

The two tables that the R4-S01 queue names are:

| Navi id | Name | Table | Records | Tile base tile | Record 0 values |
|---:|---|---:|---:|---:|---|
| 200 | ロックマン | 0x084576E4 | 32 | 0x00 | off 0x280, 0x400 bytes, chunk 0x80, flags 0x21, palette 0x674, 0x100 |
| 239 | ノーマルナビ | 0x08563E34 | 23 | 0x10 | off 0x1CC, 0x600 bytes, chunk 0x100, flags 0x21, palette 0x7C0, 0x140 |

Record 0 of the Rockman table resolves to tile source 0x08457964 and palette
block 0x08457D58. Record 0 of the Normal Navi table resolves to tile source
0x08564000 and palette block 0x085645F4. The first palette of a block starts
at block + 12. For Rockman this is 0x08457D64 and matches OBJ palette bank 0
at 0x05000200. For Normal Navi this is 0x08564600 and matches OBJ palette bank
1 at 0x05000220. The palette bytes expand to GBA colour with
(c << 3) | (c >> 2) per 5-bit channel.

The record fields are self-relative. The tile copy is not compressed: it is
a raw 4bpp block. The code at 0x080022F4 reads the record: it adds the first
word to the record address, takes the low 22 bits of the second word as a
byte count, and copies chunk_bytes at a time to the OBJ tile index. The
destination tile index advances ((copy_flags >> 3) & 0x1F) << 8 bytes. It
calls the shared copy helper 0x0804D82C (the same code logs as BIOS CpuFastSet).
A live log at frame 2269 shows 0x08457964 -> 0x06010000 with 0x20 words and
0x80 byte chunks for Rockman, and 0x08564000 -> 0x06010200 with 0x40 words and
0x100 byte chunks for Normal Navi. The remaining Rockman chunks go to tiles
0x00, 0x20, 0x40, 0x60, 0x80, 0xA0, 0xC0, 0xE0. The Normal Navi chunks go to
tiles 0x10, 0x30, 0x50, 0x70, 0x90, 0xB0.

The 0x02002FB4 VRAM update queue at frame 2268 contains the descriptor pointers
0x08563E34 (normal) and 0x084576E4 (Rockman), each with destination 0x10000 for
Rockman and 0x10200 for Normal Navi. The queue is the proof for the id to
descriptor association of these two ids. It is not a general id table: no
table for all 49 navi ids was found.

## 4. The OAM composition of the idle frame

The settled idle frame has 10 visible OAM entries. The entries use 4bpp,
16-colour sprites. Index 0 of the palette is transparent. There is no affine
transform. The priority is 1 for all ten entries. Equal priority uses the
lower OAM index as the winner. H-flip is set for every Normal Navi entry and
clear for every Rockman entry.

| OAM | Navi | a0 | a1 | a2 | x | y | size | base tile | flip |
|---:|---:|---:|---:|---:|---:|---:|---|---:|---|
| 0 | 200 | 0x102C | 0x0035 | 0x04C3 | 53 | 44 | 8x8 | 0x0C3 | - |
| 1 | 200 | 0x104C | 0x0025 | 0x04C2 | 37 | 76 | 8x8 | 0x0C2 | - |
| 2 | 200 | 0x1024 | 0x403D | 0x04C0 | 61 | 36 | 16x16 | 0x0C0 | - |
| 3 | 200 | 0x1034 | 0x802D | 0x0400 | 45 | 52 | 32x32 | 0x000 | - |
| 4 | 200 | 0x5048 | 0x802A | 0x0480 | 42 | 72 | 32x16 | 0x080 | - |
| 5 | 239 | 0x5045 | 0x90A7 | 0x1454 | 167 | 69 | 32x16 | 0x054 | H |
| 6 | 239 | 0x104C | 0x10C4 | 0x1494 | 196 | 76 | 8x8 | 0x094 | H |
| 7 | 239 | 0x5044 | 0x90A4 | 0x1414 | 164 | 68 | 32x16 | 0x014 | H |
| 8 | 239 | 0x1024 | 0x90A4 | 0x1410 | 164 | 36 | 32x32 | 0x010 | H |
| 9 | 239 | 0x5046 | 0x90A5 | 0x1490 | 165 | 70 | 32x16 | 0x090 | H |

The template rectangle origin is (37,36) for Rockman and (164,36) for Normal
Navi. These are the top-left bounds of the OAM rectangles. The opaque pixels
are narrower. The measured opaque bounding boxes are 43..76 x 42..85 for
Rockman and 164..196 x 39..83 for Normal Navi. OAM 5 has no opaque pixel in
record 0. The x and y are top-left OAM screen coordinates; the OAM hardware
renders tile + sx + sy*32 for a sub-tile. A lower OAM index wins an overlap at
the same priority. Draw in reverse index order, then let the lower index
overwrite.

No timed navi animation was found. From the settled state, 3000 blank frames
give the same OAM, tile and palette bytes. After the first Shotgun HP change,
400 frames give the same OAM and navi tile/palette. The descriptor record has
no duration or loop field in the fields read here. All 32 Rockman and 23 Normal
Navi records are in the JSON, but only record 0 is mapped to a scene action.
A duration or loop rule for the other records is not verified.

## 5. Decoder and pixel comparison

The decoder is [scripts/exegp_battle_assets_decode.py](../../../scripts/exegp_battle_assets_decode.py).
It reads only the ROM and the OAM template. Its flow is:

    record(rom, nid, i):
        if i < 0 or i >= count[nid]: raise IndexError
        rec = table[nid] + 20 * i
        if rec + 20 > len(rom): raise ValueError
        if rec + tile_off + (tile_bytes & 0x3fffff) > len(rom): raise ValueError
        if rec + palette_off + palette_bytes > len(rom): raise ValueError
        if chunk_bytes == 0 or chunk_bytes % 32: raise ValueError
        if not copy_flags & 1 or ((copy_flags >> 3) & 31) == 0: raise ValueError
        return tile_off, tile_bytes, chunk_bytes, copy_flags, palette_off, palette_bytes

    tile_bank(rom, nid, i):
        tiles = {}
        for k in range(0, tile_bytes, chunk_bytes):
            dest = tile_base[nid] + (k // chunk_bytes) * ((((copy_flags >> 3) & 31) << 8) // 32)
            block = rom[record + tile_off + k: record + tile_off + k + chunk_bytes]
            for j in 0 .. chunk_bytes/32 - 1:
                tiles[dest + j] = block[j*32:(j+1)*32]
        return tiles

    draw(nid, i):
        out = 240 x 160 RGBA
        for (a0, a1, a2) in reversed(oam[nid]):
            (w, h) = size_table[(a0 >> 14) & 3, (a1 >> 14) & 3]
            if a0 mode is hidden: continue
            x = sign9(a1); y = a0 & 255; tile = a2 & 0x3ff
            pal = ((a2 >> 12) & 15) - palette_bank[nid]
            if pal < 0: continue
            for yy in 0 .. h-1, xx in 0 .. w-1:
                (sx, sy) = flip_tile_if_hv((xx // 8, yy // 8), hf, vf)
                t = tile + sx + sy * 32
                if t not in tiles: continue
                ci = (tiles[t][(yy % 8) * 4 + (xx % 8) // 2] >> (4 * ((xx % 8) & 1))) & 15
                if ci == 0: continue
                colour = expand15(read_u16(palette_block + 12 + pal*32 + ci*2))
                if 0 <= x + xx < 240 and 0 <= y + yy < 160: set_pixel(x + xx, y + yy)

The run and check commands are:

    python3 scripts/exegp_battle_assets_metadata.py --rom ROM --check
    python3 scripts/exegp_battle_assets_decode.py --rom ROM --check
    python3 scripts/exegp_battle_assets_decode.py --rom ROM --navi 200 --frame 0 --out rockman0.png
    python3 scripts/exegp_battle_assets_decode.py --rom ROM --navi 239 --frame 0 --out normal0.png
    python3 scripts/exegp_battle_assets_verify.py --rom ROM --check
    python3 scripts/exegp_battle_assets_verify.py --rom ROM --save SAVE --live --json out.json

The live check holds the same snapshot for 3000 blank frames and compares the
240x160 mGBA screen bytes with the decoder's 1506 opaque pixels. The comparison
region is the set of pixels where the decoder alpha is 255, not a rectangle.
The alignment is the top-left OAM coordinate, with no offset. The result for
Rockman is 737 of 737 matched; for Normal Navi it is 769 of 769 matched.
The union is 1506 of 1506, 0 different, and 0 unexplained. The opaque
bounding box is 43..196 x 39..85. The same test at the Normal Navi id is the
general cross-check: it uses a different descriptor table, 0x08563E34, and
the same decoder. The first unexplained difference is therefore not in the
OBJ layer. The full 240x160 scene is not yet built from the ROM.

## 6. The Shotgun action of R4-S01

The round-4 sample R4-S01 names order 1 as chip id 4 (ショットガン): press 12,
target opponent, right HP 500 -> 470. In the measured route after the 3000
blank frames, the state is 03000117. After 10 press(A,1,30) calls the frame
is 5728 and the state is 03000209. The next A press gives frame 5743 state
03000000 and frame 5744 state 03000301. At frame 5744 the HP pair is
500/470: this is the first HP change. The action is the same order-1 event.

The OAM bytes, the navi tile bytes and the OBJ palette are equal to the idle
frame. The navi index stays 0. So this Shotgun event has no dedicated navi
sprite frame in this scene. The decoder returns the same two navi layers for
the Shotgun state as for idle. A damage number and a hit effect sprite were
not found: OAM has the same 10 entries throughout. This is a negative result,
not a candidate asset.

## 7. HUD, message box and sound

The HUD is the BG1 layer (screen base 0x06002000, character base 0x06004000)
and its top-left HP digits, top-centre TURN and PROGRAM and bottom bars are on
that layer. The message box and the speaking portrait replace part of the
screen after the first press. Their tile addresses and drawing rules are not
decoded here. The measured 240x160 coordinates and layer evidence are in
r4s01_frames.json. These are screen observations, not verified ROM fields.

The sound side remains a candidate. notes/sfx.md has the M4A table: ids 100 to
169 are the 70 SFX songs. notes/battle-loop.md records 50 calls to the
wrapper 0x0804A080 in the battle code. In the local Shotgun path I single
stepped from frame 5729 for 100 frames (9,873,403 instructions) and did not
reach PC 0x0804A080. This is a negative result. No event to M4A number or
trigger frame is verified. No sound id is asserted.

## 8. What this does not read

- The full 240x160 BG2 background, its HBlank BG2HOFS stream and the BG1 HUD
  from the ROM.
- The general 49-id navi to descriptor table (only ids 200 and 239 are proved).
- An action frame for the 31 unused Rockman records or the 22 unused Normal
  Navi records.
- A damage number, hit effect, message box or any sound id.
