# B6XJ link battle state and display tables

Verified on B6XJ Japanese revision 0, 2026-12-13. Addresses below are Thumb code or data in OV0 unless specified. All overlay file numbers are physical OVT9 IDs. Resolve logical IDs through `gOverlayMap` first.

## NetBattle positions and rocks

Verified 2026-12-27 on B6XJ revision 0. The initialization at OV0 `0x0206B3E0` stores a 0–11 arena index in `[r5+0x0D]`. At `0x0206B440..0x0206B448` it reads the first halfword of the structure pointed to by `[r10+0x48]`, divides by 12 via `0x0205CF18` (ARM9 `0x0200052E`, SWI 9) and stores the remainder.

`SpawnBattleSide` at OV0 `0x0206B328` takes the link branch for mode `>= 9`. The index selects both tables below. All 12 position rows and every ordered list of rocks match the [EXE1 arena table](../../exe1/notes/netbattle-arenas.md) in AREE and AREJ revision 0. Only rock order differs within each of the pairs 2/3, 4/5 and 6/7, giving nine distinct visible arrangements.

- `0x02082C3C` holds 12 rows of four bytes (left x/y, right x/y). The first side comes from `[r5+0x1A] != 0`, and the second is its opposite. The calls to `SpawnBattleMegaMan` are at `0x0206B370` and `0x0206B380`.
- `0x02082C6C` holds 12 pointers to lists of four-byte records (x, y, variant, HP). The loop at `0x0206B396..0x0206B3C8` stops on x = `0xFF`, expands zero HP to 500 and passes 200 damage to `0x021AC43A`. The two variants used are 4 (1 HP) and 5 (500 HP).

## Turn 16 and FINAL MATCH (MAX MODE)

`0x0206BFDE` tests mode (`+0x0F >= 9`) and turn (`+0x0C == 16`). Its three battle callers do not declare a draw. `0x0206723C` bypasses the next Custom selection without opening the Custom window, fills six bytes at `+0x78` with `0xFF` and calls `0x02067818`. `0x0206CB36` skips the normal Custom Gauge (`0x02069148`), chip-name HUD (`0x02069288`), and `+0x09 |= 2` (`0x0206C29C`) setup. `0x0206CC06` bypasses the addition to the gauge at `+0x3E`, keeping the gauge hidden and frozen at 0 for the rest of the match.

The state transition determines the outcome.

1. `0x0206CCD6` increments the turn (initialized to `1` at `0x0206B41E`). `0x0206CE6E` starts with the normal next state `8`, checks the same mode and turn at `0x0206CE84`, then writes `0x1C` to `+2` for turn 16.
2. `0x0206CAE8` indexes `0x0208541C` by the byte at `+2`. Entry `+0x1C` is `0x0206CF01`. Its handler `0x0206CF00` dispatches on `+3` via `0x020854A8`. The five addresses are `0x0206CF14`, `0x0206CF28`, `0x0206D018`, `0x0206D03C` and `0x0206D068`.
3. `0x0206CF28` waits on the dim fade (`0x0C`, speed `4`), requests sound `0x117` (279), spawns `Fx00[0x0E]` (`0x0E` for player 1, `0x8E` H-flipped for player 2, with `[fx+0] = 0x0D` to run while paused; `OV9 0x021CFE5C` = sprite `0x00F7` anim `0`) at each player, sets event flag `0x32` at `0x0206CF78`, and calls `0x0206CFA4` for both player objects.
4. `0x0206CFA4` resets each player object for FINAL MATCH:
   - Sets both current HP (`obj+0x20`) and max HP (`obj+0x22`) to `400` (`0x0190`).
   - Calls `0x0206F304(side)` to zero mercy flash (`+0x00`), barrier/stealth types & timers (`+0x0C`, `+0x0D`, `+0x22`, `+0x32`, `+0x34`), clear active Barrier/Aura (`0x0206EE86`), clear IronBody (`0x0206F226`, `obj+0x6C & 0x40`, palette restored to `0`/`4`), clear Drain (`0x0206F254`, `+0x36`, `obj+0x6C & 0x02`, despawns `+0x58`), and restore visibility (`obj+0x0 |= 2`).
   - If `obj+0x6C & 0x20` (paralysis) is set, writes `1` to `obj+0x1C`.
   - Clears `NaviData+0x08` (B-button chip override).
   - Calls `0x0206F032(side)` to clear active PA/chip queues (`+0x20`, `+0x07`, `+0x60..+0x69`) and hide chip/PA banners.
   - Calls `0x0206EEC6(side)` to despawn the per-side summon at `NaviData+0x50` and `0x02068EAC` to despawn all four placed-object slots at `[r10+0x74]` (RockCube, IceCube, Mine), marking each with `[obj+5]=1, [obj+0]|=4`.
   - Fills six bytes at `gBattleState+0x78` and `NaviData+0x6A` with `0xFF` (empty chip hand). Panels and armor element (`obj+0x1A`) are left unchanged.
5. `0x0206ED54` runs each tick in `Act00` and forces Attack (`+0x09`), Rapid (`+0x0A`) and Charge (`+0x0B`) to `5` under flag `0x32` or story flag `0x26` (EXE1 MegaMan: `ShotPow=6`, `Rapid=2f`, `Charge=655/f`; SS MegaMan: `ShotPow=6`, `Rapid=5f`, `Charge=2184/f`). In `Act00_HitHandlers[0]` (`0x0206EB08`), normal hits without status/knockback/IronBody check `final_damage < 10` at `0x0206EB74` (skipping both flinch and mercy flash when `< 10`); hits `>= 10` check `NaviData+0x0B == 5` at `0x0206EB78`, suppressing flinch while still granting 78-frame mercy flash (`0x4E`).
6. After a 30-tick timer (`0x1E`), `0x0206D018` displays banner `0x0C` (`FINAL MATCH`, `0x022A9CB4`, 60 ticks including entry, then 8 exit ticks) and requests sound `0x118` (280). Once the banner finishes, `0x0206D03C` starts the undim fade (`0x0B`, speed `4`), and `0x0206D068` writes `8` back to `+2` at `0x0206D082` (entering `StartTurn` at `0x0206CB34`, which skips gauge/chip-HUD setup, waits 30 ticks, displays `BATTLE START!` banner `0x00`, and resumes fighting in state `0x0C`). No result code is set by the turn transition.

### FINAL MATCH and BATTLE START! timing

Verified on B6XJ revision 0, 2026-12-17 (OV0). Both banners draw for **68 ticks each** when polled continuously. The 60-tick countdown includes the entry animation.

| Phase | Polls after display | Behavior |
| --- | --- | --- |
| Init | 1 | `0x0206A7FC` copies `0x020829F8[id]` into `slot+7` and zeroes the scale index at `slot+6`. |
| Entry and hold | 2–61 | `0x0206A820` draws using `0x02082A08` and decrements the countdown on each call at `0x0206A834`. The first 9 draws traverse the scale table. The next 51 repeat its final scale. |
| Exit | 62–69 | `0x0206A850` draws all 8 scales at `0x02082A14`. The scale helper at `0x0206A884` checks the next byte for `0xFF` and still draws the current one. |
| Cleanup | 70 | `0x0206A86C` releases the affine slot, clears `slot+4` and returns zero. |

`Banner_Display` loads the graphics via `0x02082880` and `0x0206A7BC`. The callers poll ID 12 at `0x0206D042` and ID 0 at `0x0206CB80`. Both call `0x0206A774` with the keep flag set internally. The table at `0x020828BC` sends both IDs to `0x0206A7EC`, which dispatches through `0x020829E8`. ID 3 (ADVANCE!) bypasses the decrement at `0x0206A830` while kept active.

### START in link battles

Verified on B6XJ revision 0, 2026-12-16. At `0x0206CCF4` the fight loop calls `BattlePauseRequest` and enters state `0x10` only on a nonzero result. The check at `0x0206D1C6` returns zero for battle modes `[gBattleState+0x0F] >= 9` on every turn, including FINAL MATCH. The branch for lower modes reads the local START edge (mask `8`) at `0x0206D1FA`. Neither branch falls through to the two-pad code at `0x0206D1D0`.

## Battle graphics

- The background descriptor base is **`0x0207C544`**, stored at `0x0207BF1C`. `0x0207C548` is its first palette word. There are **18** 12-byte records in the order tiles, palette, map. `0x0207C61C` holds 18 logical IDs `755..772` resolving to OV482..499 at `0x022B5300`. The additional bank at `0x0208532C` supplies some of their animation scripts and frame data.
- All 18 descriptor sets were checked against their own decompressed overlay. At the tiles pointer, word 0 counts output words and word 1 locates an LZ10 stream (`+0x24`). The palette word points to a byte count followed by BGR555 colors. Each map is 46 by 36 cells with an LZ10 payload at `+0x10`, decoding to `0x26D0` bytes in three planes. The first plane is a 16-bit tilemap. Background 1 selects palette 6.
- `0x02082B1C` and `0x02082BF4` likewise contain 18 field DMA records and 18 logical IDs. Entry 17 returns to logical 747 (OV239), a transfer of `0x118` words. `0x02084F84` has 26 panel-block pointers for the first field, with 15 map cells per block. The empty panel at index 25 points to `0x02084E7C` in OV0.
- The battle code at `0x0206C652` loads logical 248 (OV210) at `0x022B0340`. The transfer list at `0x0207CD60` includes the Custom tiles at `0x022B0DA0` and `0x022B0360`. The window map is at `0x022B18C0` (`0x02067870`). The slot transfer at `0x02067BAA` reads small code letters from `0x022B2534`. The two distinct empty icons are at `0x022B23B4` and `0x022B2434`. OV211 is a different image at the same address, selected by logical 249 at OV9 `0x021A51A2`.
- `SpritePointersList[58]` loads OV759. The type-0x10 stream expands to `0x10898` bytes, including its four-byte prefix. Read all 24 size bits to reach the nine-animation StoneMan archive.

### Panel block selection (B6XJ)

OV0 `0x0206C104` calls `PanelBlockForCell` at `0x0206C150` with a 16-byte panel and a zero-based row. The 64 bytes of `PanelBlockOffsets` at `0x02084EFC` match both GBA versions. See [the selector table](../../exe1/extract-map.md#panel-selector-and-visible-field-variants) for the block IDs. At `0x0206C1AE` the stage index at `r5+0x0F` selects the block table from `0x02084F3C`, independently of the tile transfer. The eight distinct tables start at `0x02084F84`, stride `0x68`.

| Arena ID | Field overlay | Block table index | Palette notes |
| --- | --- | --- | --- |
| 0 through 6 | OV239 through OV245, in order | 0 through 6 | Arena 1 uses slots 0 through 5 for panels and 6 for the backdrop |
| 7 | OV246 | 7 | A distinct front ledge color |
| 8 through 15 | OV246 | 7 | Share one set of panel colors |
| 16 | OV246 | 5 | Rocket uses arena 7's tiles with arena 5's map table, unlike the GBA tile selection |
| 17 | OV239 | 0 | Matches arena 0 |

All 18 tile transfers begin at `0x06208020` (tile `0x201`). Block 25 points to a zero tile at `0x200`. Every other visible panel, crack, ledge and highlight references tiles within the selected DMA range. The palette byte counts are `0xE0` for arena 1, `0x1A0` for arena 17 and `0x120` elsewhere. Arena 17 includes four additional palettes after slot 8. Its panel maps use only slots 1 through 8, which match arena 0 byte for byte. Including palette variants, ten distinct combinations are present.

## Battle background animations

OV0 `0x0206B53A` uses byte `+0x0B` of `[r10 + 8]` to dispatch one of 18 handlers through `0x02082D38`. Rendering the tilemap alone exposes numbered placeholders. The handlers call `0x01FF8AE0` for each transfer script. `0x0206C65E` selects the companion image through a **different** byte (`+4`, subtract `120` when >=128) and the logical ID table `0x0208532C`. The origin for these BG tiles is `0x06204000`. The palette buffer begins at `0x020B8240`.

Each entry below was checked by following the frame lists including their jumps, resolving sources across OV0, the corresponding OV482..499 and the companion overlay. Offsets prefixed by `+` are relative to the companion base `0x022E0E40`. Steps are in sixteenths of a pixel.

| BG | Companion for script/data | Scripts in execution order | Scroll x,y |
| --- | --- | --- | --- |
| 0 | | `020769E4`, `02076DB4` | 0,0 |
| 1 | | `02078750` | 0,0 |
| 2 | | `02079108` for early state or area `85h` (otherwise `020792E8`, `02079330`) | 0,-4 |
| 3 | | `0207A8D8` | 0,0 |
| 4 | | `0207B67C` | 0,0 |
| 5 | OV592 | `+A0` | -8,0 |
| 6 | OV598 | `+50C`, `+5AC` | -8,-4 |
| 7,12 | | `0207B9BC` | -8,-4 |
| 8..11 | OV593 | `0207B820`, `0207B850`, `0207B890`, `0207B8C0` respectively | -8,-4 |
| 13 | OV594 | `0207BA4C` | -8,0 |
| 14 | OV595 | `+98` | -8,-4 |
| 15 | OV596 | `+98` | 8,0 |
| 16 | OV592 | `+158` | -32,0 |
| 17 | OV599 | `+AC`, `+2CC`, `+31C`, `+36C`, `+3BC` | -8,-4 |

- Command 4 resolves each map word of a frame against the tileset in word 0, with horizontal/vertical flips in bits 10 and 11. Word 1 is the VRAM destination. Byte 10 counts tiles.
- Command 0 copies **word 1 × four bytes** per frame to the address in word 0. This can be a palette or VRAM. BG 17 uses four copies of 64 bytes per frame to animate the digits of the clocks.
- `0x01FF8A48`, `0x01FF8A68`, `0x01FF8A7C` and `0x01FF8A90` update scroll accumulators before shifting by four. `0x01FF8AA4` subtracts two **whole** pixels.

## Battle UI

- `0x0207CD60` transfers a total of 89 frame tiles from `0x022B0DA0` and 82 auxiliary tiles from `0x022B0360` (OV210). `0x022B18C0` is the 15 × 23 tilemap. Its tiles begin at `0x280`, palette 12. `0x0207CF28` contains the three cursor corner list pointers.
- The detail code at `0x020680C4` reads `0x02095AC4 + code * 64`. The smaller slot code at `0x02067BAA` uses `0x022B2534 + code * 64`. In both fonts `0x1A` duplicates Z, `0x1B` is the star. `0x1C` is the slot's empty label. The displayed element uses `0x020961C4 + element * 128` (`0x02068094`).
- The HP palettes at `0x022A8374/8394/83B4` (normal, hurt, low) precede `0x022A83D4` (71 tiles). `0x0207D12C` and `0x0207D194` are the HP and gauge maps. Banner DMA records at `0x020828F8` use a stride of 16. Indices 0..3 and 12..14 have data.

### Custom Gauge display

B6XJ OV0, verified 2026-12-13. `0x0206918C` draws zero pixels at zero, otherwise `(counter >> 7) + 1`. The full row appears at `0x3F80`, four normal increments before the counter reaches `0x4000`. An empty or partial draw sets HUD byte +7. A full draw with +7 set requests SFX `0xC8` once and clears +7.

Each full draw increments HUD byte +6, then copies one 16-cell BG3 row to (8, 1). Low nibble 0–6 selects `0x0207D154` and 7–15 selects `0x0207D174`. The [EXE1 row entries](../../exe1/notes/custom-add-and-pa.md#custom-gauge-display) match exactly, including the four center cells for “L or R”.

### Custom window

B6XJ rev 0, verified 2026-12-12 using OV0, OV210 and the first tutorial battle in DeSmuME. Coordinates are zero-based cells of the 15 × 23 map, whose visible origin is (8, 0) pixels. The frame uses palette 12. The auxiliary transfer at `0x0207CD78` starts at BG tile `0x2F2`.

- **Hand.** `0x02067B38` lays out ten 2 × 2 icons at (1 + 2 × column, 15 + 3 × row), with a 2 × 1 code below each. Buffers `0x020FFF14` and `0x02100414` feed tiles `0x3B0` and `0x3D8` respectively. A pick writes its one-based position to `CustomState + 0x40 + slot` at `0x0206735C`. A nonzero position, a missing card or a slot beyond the hand uses `0x022B23B4` and code `0x1C` in palette 12. The bitmask at +0x3E overrides the icon with `0x022B24B4`. Available and incompatible chips use palettes 13 and 14 respectively, with codes still in 12.
- **Picked column.** `0x02067C54` places five 4 × 2 cells at (11, 4 + 2 × index). The empty icon is `0x022B2434` in palette 12. The filled icon uses palette 13. `0x02067AD8` patches the center of each template from `0x0207CF08` with four icon cells. The left edges start at tiles `0x316/318` and the right edges at `0x340/342`. Both sides have distinct shading.
- **Buttons.** `0x02067A48` writes 3 × 2 maps at (11, 17) for OK and (11, 19) for ADD. OK starts at tile `0x31A`, ADD at `0x320` with zero picks or `0x326` otherwise. `0x020674C0` also checks the pick count at +0x0B before allowing DOWN from OK.
- **Cursor.** `0x02067D58/7D7E/7D8C` supply pixel anchors (24 + 16 × column, 128 + 24 × row), (96, 136) and (96, 154). `0x02067D9C` indexes `0x0207CF28` for two lists of four signed x,y offsets and flip flags per target. Every eight ticks the offset list alternates and the OBJ tile cycles through `0x3A8..0x3AB` in palette 13.
- **Emblem.** A pick sets byte +0x1B. While active, `0x02068284` increments +0x1C before indexing `0x0207CFAC`, wraps at 16 and clears +0x1B. The four pointers at `0x0207CFEC` select 2 × 3 maps at (12, 1) over tiles `0x32E..0x33F`. Map 2 reverses the columns of map 0 with horizontal flips. On the last tick step 0 restores the resting emblem.
- **Remaining turns strip (NetBattle).** `CustomDrawRemainingTurns` (`0x020682D8`, called at `0x020673C2` and `0x020674F2`) runs when `mode >= 9`: it uploads 8 base tiles from `OV210 0x022B2174` (`あと  ターン`) to VRAM `0x06213D80` (tiles `0x3EC..0x3F3`), converts `16 - gBattleState[+0x0C]` to BCD (`0x0205EBA2`), overwrites tiles `0x3EF` (ones) and `0x3EE` (tens when nonzero) from `0x022B2174 + (8 + d) * 0x20`, and stamps `0x0207CFFC` (`0xC3EC..0xC3F3`, palette 12) onto BG3 at `(1, 2, 8, 1)` directly beneath and left-aligned with the shifted HP box (`HudDrawHpBox` `0x02069064` stamps `0x0207D12C` onto BG3 at `(1, 0, 6, 2)`, sharing column `1` — i.e., `x = 8` px on the 256 px DS screen / `x = 0` px in 240 px GBA space; `HudClearHpBox` `0x020690D0` clears `(1, 0, 6, 2)`). Custom exit clears `(1, 2, 8, 1)` via `ITCM_FillBgTilemapRect` (`0x01FF8F80`) at `0x02067648`.

### Cut-in flash, banners, PA countdown, and DieBomb overlay

- **Cut-in flash (`Eff00[0x32]`)**: Uses sprite `0x00DD` (`OV9 0x02299424`, anim `0`): 15 frames × 2 ticks = 30 ticks (matching the 30-tick `HAND_OVER` wait at `0x0206B164`).
- **Battle banner scales**: `0x020829F8` stores initial countdowns (`60`f for slots `0..5, 12`); `0x02082A08` slide-in scale table `[64, 48, 32, 16, 14, 12, 12, 14, 16, 0xFF]` (4f zoom + 5f bounce) and `0x02082A14` slide-out `[14, 12, 12, 14, 16, 32, 48, 64, 0xFF]`. `Banner_Hide` (`0x0206A7A0`) clears `[slot+4] = 0` immediately on cut-in (`0x0206B11E`).
- **PA countdown & uses**: `HudDrawTimedPaCountdown` (`0x0206AD48`) and `HudDrawQueuedPaUses` (`0x0206AEE4`) render at `OAM_Y = 0x20` (`32` px), centered in the caster's 120px half (`x0 = half + ((120 - total_w) >> 1)`).
- **NumberMan DieBomb**: `Banner_Display(6 + side, mult, roll)` (`0x0206A740`) and `Banner_DieBombDraw` (`0x0206AB38`) display `"ダイボム"` (`BattleMenuStrings[143]`) and `"<mult> × <roll> = <total>"` (`BattleMenuStrings[140]`) for 90 ticks before detonation (`Atk28_NumbrDie @ 0x021AC820`).

## Sound IDs

OV0 `0x0205E5F8` preserves registers around `0x020586B8`. It dispatches 2..29 to the SSEQ path (`0x0205879C`), 50..51 to streams, 100..280 to SSAR effects (`0x02057644`) and 300..552 to the voice path (`0x02057658`). The SSAR entries use absolute offsets within the shared sequence-data area, including multi-track branches.

- `250..259` cover the SS buster, lock-on, charge and shield. `260..267` include SS slash and ClockMan. `275/276` are the ClockMan chime and motion. `279/280` are MAX MODE effect and logo.
- A zero gate on a one-shot sample such as 110, 167, 181 or 280 lets the PCM finish. Entry 272 (`SE_EV_BLACKOUT`) is a silent ten-tick rest with volume zero.

### OSS title screen and Shooting Star streams (B6XJ)

Verified 2026-12-13. The title screen plays **50**. OV3 `0x021A44D0` loads 50 into r0 and calls `0x021A4E8C`, which forwards to OV0 `0x0205E624`. This stores the BGM ID at `[r10+8]+0x19` and branches into RequestSound. The following call at `0x021A44D8` requests voice ID 550 separately. **51** retains the Star Force title symbol. Its rate, loop start and length match the first Star Force game's Shooting Star stream to within one sample (mono here, stereo there).

In `sound_data.sdat`, the corresponding `INFO` and `SYMB` records are in table 7, indexed by the sound ID. `SEQ[1]` (`s000`) has volume zero and is outside the dispatch range. `SEQ[2..29]` comprise `s001..s022` and the six extra sequences `BGM_WAXA`, `BGM_KANDO`, `BGM_BOSSMAE`, `BGM19KAKUSHI`, `BGM_BATTLE`, `BGM_BOSS` in that order.

| Sound ID | Symbol | Channels | Hz | Loop start | Samples per channel | Volume |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 50 | `STRM_BGM_OPENING` | 2 | 22767 | 489712 | 799268 | 60 |
| 51 | `STRM_BGM01TITLE` | 1 | 26182 | 173736 | 1863837 | 110 |

Both streams loop. Data starts at `0x68`. Each full block holds 512 bytes per channel and decodes to 1016 samples per channel. Each channel's block starts with a fresh four-byte IMA state. Decode low nibble first and do not emit the initial predictor as a sample. The final per-channel block is 350 bytes (692 samples) in 50 and 251 bytes (493 samples) in 51. Stream 51's last nibble is padding. A continuous 80-second decode of each track crosses its loop point.

### Music sequences in the two SDAT archives (B6XJ, verified 2026-12-13)

In `sound_data.sdat`, SSEQ 23 (`s022`) uses `BANK_BGM_KIKAI`. It repeats one machine sample on note 60 with a finite repeat count of 64. The other audible main sequences are 2–22 and 24–29. Comparing the latter with the DS Star Force sequences identifies the following sources.

| Main ID | Source game and SEQ ID | Music |
| --- | --- | --- |
| 24 | RR3 6 | Protectors of Peace |
| 25 | RR3 31 (same composition as RR1 24) | Moving Scene |
| 26 | RR3 27 | Battle Prelude |
| 27 | RR1 19 | Space!? |
| 28 | RR1 27 | Ride On |
| 29 | RR2 28 | Wave Battle |

OV1 uses its own local sequence IDs in `com/sound_data_dl.sdat`. The play routine at `0x0206877C` takes the ID in r1. The stage selector at `0x0206DBE8` requests 6 for the special match, otherwise 2 for stage values 0, 3 or 4 and 1 for the rest. The internal symbols can mislead here. The menu calls request 0 (e.g. `0x0206BB84`), while 1 is a battle track. Sequences 1 and 4 have identical SSEQ data and the same instrument bank, with INFO volumes 65 and 60 respectively.

| Local ID | Symbol | Star Force source | Music |
| --- | --- | --- | --- |
| 0 | BGM_NEW01 | RR2 40 | Network |
| 1, 4 | BGM_WIFI, BGM_CREDIT | RR2 38 | Sky-Hi Coliseum |
| 2 | BGM_SKYWAV | RR2 35 | Sky Wave |
| 3 | BGM_FANFARE | RR2 41 | Winner of Sky-Hi |
| 5 | BGM02FMPLANET | RR1 2 | FM-ian Theme |
| 6 | BGM_LASTBOSS | RR2 29 | Battle Against the Divine |
