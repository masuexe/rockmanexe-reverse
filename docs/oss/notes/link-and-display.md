# B6XJ link battle state and display tables

Verified on B6XJ Japanese revision 0, 2026-12-13. Addresses below are Thumb code or data in OV0 unless specified. All overlay file numbers are physical OVT9 IDs. Resolve logical IDs through `gOverlayMap` first.

## Turn 16 and MAX MODE

`0x0206BFDE` tests mode (`+0x0F >= 9`) and turn (`+0x0C == 16`). Its three battle callers do not declare a draw. `0x0206723C` bypasses the next Custom selection, fills six bytes at `+0x78` with `0xFF` and calls `0x02067818`. `0x0206CB36` skips the normal gauge setup. `0x0206CC06` bypasses the addition to the gauge at `+0x3E`.

The state transition determines the outcome.

1. `0x0206CCD6` increments the turn. `0x0206CE6E` starts with the normal next state `8`, checks the same mode and turn at `0x0206CE84`, then writes `0x1C` to `+2` for turn 16.
2. `0x0206CAE8` indexes `0x0208541C` by the byte at `+2`. Entry `+0x1C` is `0x0206CF01`. Its handler `0x0206CF00` dispatches on `+3` via `0x020854A8`. The five addresses are `0x0206CF14`, `0x0206CF28`, `0x0206D018`, `0x0206D03C` and `0x0206D068`.
3. `0x0206CF28` waits on the fade, requests sound `0x117`, spawns an effect at each player, sets event flag `0x32` at `0x0206CF78`, and calls `0x0206CFA4` for both player objects. `0x0206ED54` forces Attack, Rapid and Charge to 5 under this flag or story flag `0x26`.
4. After a 30-tick timer and the banner (`0x0206D026`, argument `0x0C`, sound `0x118`), the last handler writes `8` back to `+2` at `0x0206D082`. Combat resumes. No result code is set by the turn transition.

## Battle graphics

- The background descriptor base is **`0x0207C544`**, stored at `0x0207BF1C`. `0x0207C548` is its first palette word. There are **18** 12-byte records in the order tiles, palette, map. `0x0207C61C` holds 18 logical IDs `755..772` resolving to OV482..499 at `0x022B5300`. These are separate from the secondary-screen graphics selected through `0x0208532C`.
- All 18 descriptor sets were checked against their own decompressed overlay. At the tiles pointer, word 0 counts output words and word 1 locates an LZ10 stream (`+0x24`). The palette word points to a byte count followed by BGR555 colors. Each map is 46 by 36 cells with an LZ10 payload at `+0x10`, decoding to `0x26D0` bytes in three planes. The first plane is a 16-bit tilemap. Background 1 selects palette 6.
- `0x02082B1C` and `0x02082BF4` likewise contain 18 field DMA records and 18 logical IDs. Entry 17 returns to logical 747 (OV239), a transfer of `0x118` words. `0x02084F84` has 26 panel-block pointers for the first field, with 15 map cells per block. The empty panel at index 25 points to `0x02084E7C` in OV0.
- The battle code at `0x0206C652` loads logical 248 (OV210) at `0x022B0340`. The transfer list at `0x0207CD60` includes the Custom tiles at `0x022B0DA0` and `0x022B0360`. The window map is at `0x022B18C0` (`0x02067870`). Icon reads at `0x02067B72`, `0x02067BAA` and `0x02067C66` refer to `0x022B23B4`, `0x022B2534` and `0x022B2434`. OV211 is a different image at the same address, selected by logical 249 at OV9 `0x021A51A2`.
- `SpritePointersList[58]` loads OV759. The type-0x10 stream expands to `0x10898` bytes, including its four-byte prefix. Read all 24 size bits to reach the nine-animation StoneMan archive.
