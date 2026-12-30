# Slot-In presentation and sound timing (A89J)

Verified 2026-12-30 with the [round 16 player input fixture](round16-player-slot-in.md), mGBA 0.10.2 and the Japanese cartridge. Frame numbers are post-step. Keep the one-frame A pulses every 31 frames starting at 2420. Use L at 3135 with gauge 65 (success) or 5 (miss). These dialogue timings depend on input.

## Audio and state dispatch

BattleSlotInStep dispatches on stage byte +3 through the ten pointers at 0x08033B74. The successful branch starts at state 4, the miss at state 1. Read the active song header pointers at 0x0200CFD0 and 0x0200D010 and match against the song table at 0x08160658 (stride 8).

| Frame | Event | Song | Header | Play call |
| --- | --- | --- | --- | --- |
| 3135 | L registered, both runs | 114 | 0x081C7194 | |
| 3139 | Miss, state 1 | 108 | 0x081C707C | 0x08033C5E |
| 3139 | Success, state 4, operator line | 163 | 0x081C79D0 | 0x08033D80 |
| 3210 | Successful portrait object initialized | 110 | 0x081C70DC | 0x0801CC46 |

The miss does not show the full-height portrait. Song 108 is not the successful portrait cue. On success the operator speaks first, then the portrait crosses the screen, then the chip insertion message appears. The following attack starts at 3384 in this run.

## Portrait motion

The object at 0x020065E0 in this fixture has kind 0x0B, operator byte +0x10 and side +0x11. The lookup at 0x080244A8 accepts 50 through 56. A non-portrait operator can switch speedlines without showing the large portrait. The side selects blue (0x3D) or orange (0x3E).

With bit 2 of 0x0200481E set, track the three OAM regions at y = 0, 64 and 128. The left portrait appears for 82 frames (3211–3292 inclusive). Its signed left edge starts at −34, then −12, 5, 18, 27 and 34. It reaches 55 at 3227 and 56 at 3247. The entrance flash fades through 3239. A second brightening affects the background behind the portrait from 3247 as the speedlines take over. At 3279 it moves **right**, through 59, 64, 71, 80, 91, 104, 119, 135 and onward to 231. The chip report state begins at 3293.

The entrance at 0x0801CD10 uses 8.8 coordinates, adding the arithmetic right shift of the remaining distance by two, substituting one unit for a zero step. Arrival sets a 30-tick counter. Exit speed starts at 1 pixel/tick and grows by 2 before each move, capped at 16 (0x0801CD6A).

Right-side control only, not a natural opponent trace: populate opponent R/L with 4/9, redirect the successful request before 3139 from stage +0x194 to +0x198 (0 and 2), with deck reference 0x3002 at +0x16. The observed object has operator 0x56 and skips the portrait. Forcing its operator byte to 53 just before initialization at 3210 produces a right-side portrait entering at x = 211, holding at 121, exiting **left** from 3276 and reaching −54 at 3289. Do not assume identical frame counts on both sides or across display modes.

## Automatic confirmation and dialogue assets

Replayed on 2026-12-30 with B at frame 3138 and no further input. Frame +0 is the decision at 3138. With the same player L fixture at gauge 65, the first operator line becomes visible at +24 and the second at +25. Song 110 starts at +49. The left portrait is visible at +50 through +131. A black background pixel at (220,35) rises from 0 to 239 at +50, returns to 0 at +79, and brightens again from +86. The chip page enters state 12 at +133 and its three lines appear at +144, +145 and +146. The next action starts at +164. Gauge 5 instead enters state 14 at +1, shows the two-line miss at +24 and +25 and advances at +49. Both paths show the L entry badge at column 1 of row 19, followed immediately by eight text tiles (map words 0x3211 through 0x3219).

The success and miss tables below each have six pointers to null-terminated lists of line pointers, in operator order. Word 0x0200 inserts the Navi name. The American success pages for operators 53 and 55 have three lines. Other operators use the generic pages. These are cartridge data checks for both regions, not an A89E timing measurement.

| Table | A89J | A89E |
| --- | --- | --- |
| Success | 0x082A8BDC | 0x0822E6B4 |
| Miss | 0x082A8BF4 | 0x0822E6CC |
| First operator face | 0x0839B3A4 | 0x0838ADC4 |
| First operator palette | 0x080769B4 | 0x080775C4 |

The left dialogue face uses 30 consecutive 4bpp tiles (five columns, six rows) starting at tile 0xED, with BG palette 6. For the six operator miss pages set the player deck reference at stage +0x14 to 0x3000, 0x300F, 0x3002, 0x3068, 0x3024 or 0x300E before the decision. The tile offsets relative to the first face are 0, 0x5E0, 0xBC0, 0x1320, 0x1840 and 0x1EA0. Palette stride is 0x14C. The generic 0x30DC fixture uses offset 0xCB00 and palette index 36. The A89E face blocks match their A89J counterparts byte for byte.

## Speedline BG2 HBlank scroll and palette transition

Verified 2026-12-30 by Thumb disassembly (A89J and A89E byte-identical) and live mGBA 0.10.2 framebuffer and DMA0 table checks on A89J.

When `SlotInPortraitUpdate` requests BG2 ID `0x3D` (left/P1 blue) or `0x3E` (right/P2 orange) via `0x0800BC90(bg_id, 0xFF)`, `gBattleObjectKindTable` (`0x081CC438`) maps `0x3D -> 1` and `0x3E -> 2` into `gBattleObjectVTable` (`0x081CC47C`). Both variants initialize a 32×28 linear BG2 tilemap via `0x0800C150` (every tile row holds tiles `base+0..base+31`, palette bank 4) and use a no-op step (`0x0800C3AC` / `0x0800C45C`). Each frame, `0x0800BBF6` fills a 160-entry `[BG2HOFS, BG2VOFS]` HBlank DMA buffer (sent to `0x04000018` by DMA0: immediate transfer for scanline 0, then HBlank repeat `0xA2600002` for scanlines 1–159, so scanline `y` receives entry `y`).

| Variant | BG ID | A89J | A89E | `y % 32 == 0` seed | `BG2HOFS[y]` output | Scroll direction |
| --- | --- | --- | --- | --- | --- | --- |
| 1 (Blue) | `0x3D` | `0x0800C3B0` | `0x0800C600` | `(base + (y << 1)) & 0xFFFF` | `(0xFF - r3) & 0xFF` | Left-to-right (`->`) |
| 2 (Orange) | `0x3E` | `0x0800C460` | `0x0800C6B0` | `(base + (y << 2)) & 0xFFFF` | `r3 & 0xFF` | Right-to-left (`<-`) |

Let `frame = *(u16*)0x02003670` (increments by 1 per battle frame) and `base = (frame << 2) & 0xFFFF`. `BG2VOFS[y]` is always `0` (so scanline `y` reads pixel row `y & 7` of the 256×8 strip). For `y = 0..159`:

1. If `(y & 0x1F) == 0`, reset `r3` to `(base + (y << shift)) & 0xFFFF` (`shift = 1` for `0x3D`, `shift = 2` for `0x3E`).
2. Compute `band = (y & 0x1C) >> 2` (4-scanline bands within each 32-line period) and update `r3` **on every scanline**:
   - `band == 0` (`y % 32` in `0..3`): `r3 = (r3 + (r3 >> 2)) & 0xFFFF`
   - `band == 2` (`y % 32` in `8..11`): `r3 = (r3 + (r3 >> 4)) & 0xFFFF`
   - `band == 4` (`y % 32` in `16..19`): `r3 = (r3 + (r3 >> 3)) & 0xFFFF`
   - `band == 6` (`y % 32` in `24..27`): `r3 = (r3 + (r3 >> 2) + (r3 >> 3)) & 0xFFFF`
   - `band == 1, 3, 5, 7`: `r3` unchanged (holds a 5-scanline-tall solid band together with the last line of the preceding band).
3. Write `BG2HOFS[y] = (0xFF - r3) & 0xFF` for `0x3D` or `r3 & 0xFF` for `0x3E`, and `BG2VOFS[y] = 0`.

Palette transition (`0x0800B6C0` / `0x0800B95C`): calling `0x0800BC90(bg_id, 0xFF)` fades the old BG2 palette (indices 1–15) toward white over 11 frames (`lvl` steps `32 -> 29 -> ... -> 2 -> 0` by `-3`), swaps BG2 to `0x3D`/`0x3E` on frame +11, and fades the new BG2 palette in from white over 11 frames (`lvl` steps `3 -> 6 -> ... -> 30 -> 32` by `+3`). This transition runs for both portrait and non-portrait operators. At turn end, `0x0803420E -> 0x0800E9A0 -> 0x0801027C` calls `0x0800BC90(saved_stage_bg, 0x00)`, which fades BG2 through black using the same 11+11 frame ramp.
