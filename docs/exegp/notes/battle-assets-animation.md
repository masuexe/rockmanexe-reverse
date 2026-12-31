# EXEGP (A89J): navi animation state — R4-S01 first pass

This note continues notes/battle-assets.md (commit 440e5fa). It records the
animation state that selects the 20-byte navi descriptor records, the 23
script programs per navi, the token-to-record map, and the first non-idle
pixel validation.

Machine-readable files are
[samples/battle-assets/animation_state.json](../samples/battle-assets/animation_state.json),
[samples/battle-assets/animation_episodes.json](../samples/battle-assets/animation_episodes.json)
and [samples/battle-assets/animation_validation.json](../samples/battle-assets/animation_validation.json).
The ROM-only reader is [scripts/exegp_battle_assets_anim.py](../../../scripts/exegp_battle_assets_anim.py).

See [battle-assets-action-timing.md](battle-assets-action-timing.md) for the hit-stop
writer and the first verified sound call.

## 1. The two state objects and their fields

At 0x0200530C is the player navi state object and at 0x02005280 the opponent
state object (same snapshot, before and after the first animation). The
fields below were read by single stepping the update and by diffing the
object before and after the animation starts.

| Offset | Width | Meaning | Evidence |
|---:|---:|---|---|
| 0x1C | u8 | navi graphical group | indexes 0x081CC950; 200 has 0, 239 has 1 |
| 0x1D | u8 | sub-list within the group | 200 has 0, 239 has 39 |
| 0x1E | u8 | current script token | becomes 4, 34, 35 at the first Shotgun frames |
| 0x1F | u8 | face flags | 0 for 200; 1 for 239. The 239 composite uses the mirror path (section 3) |
| 0x70 | u32 | animation script pointer | 0x084406E4 for 200; 0x08443168 for 239 |
| 0x74 | u8 | script index | 0..22; 0 is idle |
| 0x75 | u8 | current cursor in that script | one u16 word |
| 0x12 | u8 | secondary countdown (hit stop candidate) | set to 6 at frame 5921 and counts down to 0 |

The update that reads these fields is 0x0800D7AC. It reads the script word
through the pointer at object +0x70 and the cursor at +0x75, sets +0x1E, and
queues a 20-byte descriptor record at 0x08002440. The record pointer comes
from the token entry described below. The object address is the address the
update receives as r0; this snapshot has the two values above.

## 2. The generic resolution path

For any state object, the group byte g and the sub byte s give the token and
descriptor table with the same arithmetic the update uses:

    groupbase = u32(0x081CC950 + 4*g)
    tokenlist = u32(groupbase + 4*s)

    200: g=0, s=0  -> groupbase 0x08443644 -> token list 0x084436E4 -> 37 tokens
    239: g=1, s=39 -> groupbase 0x08443644 -> token list 0x08455E08 -> 30 tokens

    rb = u32(0x081CCA5C + 4*g)
    rb = rb + 4*s
    record_table = rb + u32(rb)
    200: 0x081CCA5C[0] -> 0x08457644; +0 -> 0x084576E4 (32 records)
    239: 0x081CCA5C[1] -> 0x08457644; +0x9C -> 0x084576E0; u32 0x0010C754
         -> 0x08563E34 (23 records)

The g,s pair is in the unit state object. It is not a navi-id lookup table:
no static 49-id to pair table was found. The pairs for 200 and 239 are
read from their two objects in this snapshot.

A token entry is 8 bytes: +0 u32 part-list pointer; +4 u8 part count;
+5 u8 descriptor index. The descriptor index is NOT the token. Rockman
token 34 and token 35 both point to record 30. This is why a tile-only record
match looked like a run of one record: the real stream is token 34, token 35,
token 34, token 35, token 4, token 0.

### Parts

The part list has part_count 12-byte entries. Each entry is six signed
16-bit words:

| Word | Meaning |
|---:|---|
| 0 | x * 256 (signed 8.8 fixed point) |
| 1 | y * 256 (signed 8.8 fixed point) |
| 2 | (size_index << 8) | shape (same meaning as OAM attr0 shape/attr1 size) |
| 3 | base tile (add the navi tile base: 0 for 200, 0x10 for 239) |
| 4 | 0 in all observed parts (not used) |
| 5 | 1 only on the wide-horizontal parts; 0 otherwise |

For 200 the screen position is (60 + sx, 80 + sy). For 239 the part is
mirrored: w is the part width, x = 241 - (60 + sx) - w, y = 80 + sy, and the
pixels are flipped per 8x8 tile and the tile columns are reversed. This is
the full screen mirror rule. Losing the per-tile column reversal leaves
hundreds of wrong pixels. The lower part index wins an overlap at equal
priority (the same rule as the round-1 OAM layer). The tile lookup is
tile + sx + sy*32. The palette is the descriptor record first palette.
The octet at state +0x1F is 0 for 200 (normal) and 1 for 239 (mirror).

## 3. Scripts, tokens and durations

A script is a pointer array entry at 200 script table 0x084406E4 or 239
script table 0x08443168: 23 pointers each. The pointed script is a sequence
of u16 words. Low byte is the token; high byte is the count (duration).
0xFF00 ends a script. When a script ends, the script index advances.

The word is read at pointer + 2*cursor by 0x0800D7F0-0x0800D806. We observed
count as the frame length in the normal case: script13 22 02 23 02 04 03 00
01 00 ff gives token34 two frames, token35 two frames, token4 three frames
and token0 one frame. The count is active frames. At frame 5921 a six-frame
secondary countdown at state +0x12 starts and the cursor stays at script12
cursor1, extending that one-count word to 7 total frames. This is a hit-stop
candidate; do not report the script count as exact wall time when this counter
is non-zero.

The two navi script tables are data, not a navi-id property:

| Navi | Script table | Scripts | Token list | Tokens |
|---:|---:|---:|---:|---:|
| 200 | 0x084406E4 | 23 | 0x084436E4 | 37 |
| 239 | 0x08443168 | 23 | 0x08455E08 | 30 |

### Observed action programs (R4-S01, after the 3000-blank gate)

The source is animation_episodes.json. Frames are the local sample frames;
each episode is one contiguous script activity of either or both navi.

| # | First frame | Last | Action seen | Scripts (200 / 239) |
|---:|---:|---:|---|---|
| 0 | 5918 | 5953 | ロックマンは ショットガンをはつしゃした (turn-1 order 1) | 200:11,12,13; 239:3 |
| 1 | 6476 | 6506 | ノーマルナビは ショットガンをはつしゃした (order 2) | 239:11,12,13; 200:3 |
| 2 | 7034 | 7102 | ロックマンは トリプルニードルをはつしゃした (order 3) | 200:11,12 / 239:3 (repeated) |
| 3 | 7767 | 7796 | ロックマンは サテライト3を セットした | 239:3 only |
| 4 | 8367 | 8397 | ノーマルナビの ノーマルスター | 239:11,12,13; 200:3 |
| 5 | 8677 | 8750 | ロックマンの チャージショット | 200:8,9,10; 239:3 |
| 13 | 13544 | 13565 | ノーマルナビは ミニボムを なげた | 239:15,16 |
| 15 | 14598 | 14647 | ロックマンは エレキブレードで きりかかった | 200:2,1,18,19 / 239:3 |
| 6,7,8,9,11,12 | see JSON | | same script families as above | |

These script numbers are generic pose programs, not chip ids: script 11-13
is also the opponent attack and the normal star; script 3 is the shared
hurt reaction. The same script uses a different token sequence because 200
and 239 have different token tables.

### What the records mean

The 20-byte records are frame art only. The semantic frame comes from the
script token (token entry byte 5). For the first Shotgun episode:

    script 11: token 4
    script 12: token 34, 35
    script 13: token 34, 35, 4, 0
    record path: 4 -> 30 -> 4 -> 0

The 16 episodes in animation_episodes.json contain 230 transition rows.
Collapsing consecutive duplicate tokens in the first hurt episode for each navi
gives the following walks. A token change can reuse the same art record.

| Navi | Script 3 tokens | Art records |
|---|---|---|
| 200 | 8,9,10,9,10,9,11,12,0 | 8,9,9,9,9,9,10,11,0 |
| 239 | 1,2,20,2,20,2,1,3,0 | 1,2,2,2,2,2,1,3,0 |

## 4. Pixel validation of two non-idle frames

| Navi | Token | Record | Captured screen | Opaque | Match | Mismatch |
|---:|---:|---:|---|---:|---:|---:|
| 200 | 4 | 4 | frameCounter 5919 (sample 5918) | 809 | 809 | 0 |
| 239 | 7 | 7 | frameCounter 6477 (sample 6476) | 778 | 778 | 0 |

The comparison is exactly the decoded alpha=255 pixel set (not a rectangle).
The bounding boxes are 43..88 x 42..85 for 200 and 152..196 x 42..83 for 239.
The first unexplained difference is null. Both frames are the first
non-idle frame of their navi attack program. The 1506-pixel round-1 idle
test still passes unchanged (see round-1 validation.json).

Commands:

    python3 scripts/exegp_battle_assets_anim.py --rom ROM --check
    python3 scripts/exegp_battle_assets_anim.py --rom ROM --json animation_state.json
    python3 scripts/exegp_battle_assets_decode.py --rom ROM --check
    python3 scripts/exegp_battle_assets_verify.py --rom ROM --check

## 5. What remains

- The on-screen BG2 background, HUD and message box are still not rebuilt from
  ROM. No full 240x160 frame comparison is claimed.
- The state +0x12 six-frame counter is a hit-stop candidate; its writer was
  not followed.
- The unused script ids and unused descriptor records were not assigned to
  actions. The observed 16 episodes cover the whole R4-S01 route.
- Guard, guard-hit, defeat and win poses remain unverified. The
  episode 15 Elec Blade sequence is the last observed action before the
  battle-end state, but a winner pose was not seen in the 310 press window.
- The per-event M4A sound table is not verified.
