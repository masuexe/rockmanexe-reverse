# Real Operation gauge marks, colors and chimes

Verified by static analysis of BR4J on 2026-12-16. See also [gauge changes](gauge-and-kind.md)
and the [Controller 3 hand](real-op-hud.md). These HUD tasks use bit 16.

## Levels

`0x080155C8` copies HUD byte +0x1D to +0x1E and classifies the halfword at +0x24.
With flag `0x1E30` clear, it calls `0x08000534` only when the new level exceeds the old one.
It indexes the halfwords at `0x0801561C` by the **destination** level minus one.
A jump to full plays a single chime. Spending and staying at a level are silent.

| Gauge | Level | Fill width in pixels | BG9 palette | Sound on rise |
|---|---|---|---|---|
| 0..0x14FF | 0 | 0–41 | 0x087202FC (pale blue) | — |
| 0x1500..0x29FF | 1 | 42–83 | 0x0872035C (yellow) | 0x1E2 |
| 0x2A00..0x3FFF | 2 | 84–127 | 0x0872037C (blue) | 0x1E3 |
| 0x4000 | 3 | 128 | 0x0872039C (red) | 0x1E4 |

The native startup path at `0x0801780E` sets +0x24 to 0x1500 and both level bytes to 2.
The first classification therefore changes 2 to 1, selecting yellow without a chime.
Song table `0x08135214` maps the three entries to headers `0x08147F30`, `0x08147F78`
and `0x08147F94`, all on player 20.

## Frame and fill

The list at `0x08017850` loads 0x380 bytes from `0x0872141C` at tile 0x18C and
0x180 bytes from `0x0872179C` at tile 0x1A8. `0x08016E44` indexes the pair at
`0x08016E74` with the result of `IsFlag0x1E30Clear`. The second pointer selects
`0x08017BD4`, an 18 × 2 BG3 map at tile (6,0). Its top row has marks centered at
screen x = 55, 98, 141 and 184. Columns 7–10 within the frame carry CUSTOM.
The border uses palette 13 and the 16 inner cells use palette 9.

`0x080161B8` draws when `0x0800853A` returns zero. It clears 16 cells from (7,1)
to tile 0x18C, writes `value >> 10` copies of 0x194, and below full writes tile
`0x18C + ((value >> 7) & 7)` in the next cell. The full bar keeps all 16 solid cells.
On any level change, including a decrease, the routine copies 32 bytes to
`0x03002B70` from the palette above. This recolors the entire fill and its unfilled track.
