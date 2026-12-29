# DoJa sprite tables and panel coordinates

Checked the Japanese PoN 1.00.00 and LoN 1.00.01 bytecode and the Japanese and English ScratchPad directories. All entry numbers are zero-based. See [ScratchPad formats](../formats-and-protocol.md) for payload offsets and the GIF packs.

## Entry 0

Inflate the ZIP member `data.dat`. Read big-endian signed 32-bit words. The directory contains one byte length per table, with no leading table count. The table bodies follow in directory order. Consume each body exactly.

| Build | Bytes after inflate | Animated + fixed tables | Cuts | Sequences | Steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| PoN JP and EN | 43,188 | 42 + 14 | 903 | 254 | 1,657 |
| LoN JP | 151,652 | 56 + 14 | 1,155 | 712 | 10,025 |
| LoN EN | 151,676 | 56 + 14 | 1,156 | 712 | 10,025 |

- Each table starts with the cut count and that many records of six words `gx, gy, sx, sy, dx, dy`. These specify the source origin, width and height, then the signed destination offset.
- Animated tables continue with the sequence count. Each sequence stores its step count followed by triples `cut, a_dx, a_dy`. A cut index of −1 takes time without drawing. The loader adds the −2 end marker in memory.
- The animated slots correspond to entry 1. The following 14 slots use entry 2. PoN has 16 images in entry 2. Counting all 16 as tables would shift the first body by eight bytes. Entry 3 uses separate scene selection.
- Some cuts have zero area. Source rectangles also overhang the GIF in PoN table 33 and LoN table 28. For a bounded reader, clip the source while preserving the original anchor and extent for reflection. Some LoN slots contain a 1 × 1 placeholder. A raw sheet lookup cannot resolve all runtime images.

## Motion selection

[Shot chip action timings](shot-chip-timings.md) describes the field packing and independent attack timing checks. PoN entry 26 contains 22 raw player motion records. Entry 36 inflates to 45 eight-byte wait records. Repeat endpoints are inclusive. Motion 20 runs steps 0 through 4 five times total, then 5 and 6 once, ending at tick 27. All referenced waits in these player records are finite.

LoN entry 41 inflates to 3,976 bytes for 331 motion records, including effects. `CpCanvas.DrawAni` checks each layer via `Ani2` and responds to the first −2. Six records have unequal layer lengths in the default form. Use the shortest for the completion tick. Bit 14 of the first word requests a loop. With nonzero `Rock.zoku`, `Ani2` substitutes table `38 + zoku` for table 45 before looking up the step.

## Placement

For cell column c and row r, the origin is `(40*c, 105 + 24*r)`. Add any caller displacement separately. In PoN `CpCanvas.Ani` and the seven-argument `drawImg2`, the local offset is the sum of step and cut offsets. A horizontal reflection replaces the local x with `40 - x - width`.

LoN `drawImg6` first adds width to local x for layer flip 1, or height to local y for layer flip 2. A mirrored facing reflects the resulting local x around the cell and toggles the horizontal flip. The vertical flip persists.

For the static pass `BtPanel.Draw(-1, ...)`, `BackDraw` fills 40 × 24 pixels. The first fixed sheet is table 42 in PoN and 56 in LoN. Draw cut `10 * jin` at the cell origin, followed on row 2 by cut `10 * jin + 1` at that same origin. Its own y offset of 24 places the lower edge. The edge is 8 pixels tall in PoN and 6 in LoN. A negative `jou` skips the overlay. Otherwise `BtPanel.img` selects `jou + 2`, adding 10 for the second side only when `jou < 3`.
