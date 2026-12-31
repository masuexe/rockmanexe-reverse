# EXEGP (A89J): idle battle frame layer reconstruction (BG1/BG2)

Measured at frame 5418 of the local R4-S01 snapshot (state 03000117).

## Registers

| Register | Value | Meaning |
|---|---:|---|
| DISPCNT | 0x3600 | mode 0, BG1 + BG2 + OBJ + WIN0 |
| BG0CNT | 0xC008 | BG0 disabled |
| BG1CNT | 0x0405 | screen 0x06002000, char 0x06004000, 4 bpp |
| BG2CNT | 0x260E | screen 0x06003000, char 0x0600C000, 4 bpp |
| BG3CNT | 0x4204 | BG3 disabled |

## BG1 (HUD/text): 100% pixel match

Render the 4 bpp text map at 0x06002000 with chars at 0x06004000 and
palette bank 15. No scroll. Result: 20254 opaque pixels, 20254 match,
0 mismatch, against the independent frame-5418 capture.

## BG2 (field): 100% match after removing covered pixels

BG2 uses the screen map at 0x06003000 and chars at 0x0600C000. The visible
map rows use a 4x4 tile pattern (tile indexes 82..97 with the flip bit).
All 16 tiles match one 512-byte ROM block at 0x0878AB54 (tile 82 at +0).
The map itself has no match in the 57 ROM background banks, so the map is
written at run time; a 4x4 rule matches only the first visible rows.

BG2 has a per-scanline scroll. HBlank DMA0 copies the 0x02000ED0 table to
0x04000018. Rows 68..99 use (h=8, v=156), all other rows use (0,0). Render
the map with that scroll and compare only the pixels that are covered by
neither BG1 opaque pixels nor any OAM rectangle: 13761 pixels, 13761 match,
0 mismatch. Without the scroll the same comparison fails.

JSON: samples/battle-assets/bg_layer_validation.json.

## Not done

The message box, the WIN0 rectangles, the seven field backgrounds and the
HUD text source are still not decoded.

## Full 240x160 composite: 100% match

Draw the BG2 field (per-line scroll), then BG1 opaque pixels, then the two
navi OBJ layers from the round-1 decoder. All 38400 pixels are covered and
all 38400 match the independent frame-5418 capture, 0 mismatched. This is the
first full-frame layer reconstruction of the idle battle screen.
