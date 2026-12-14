# EXE4.5 per-side keys (`BR4J`)

Read 2026-12-14 from `BR4J`. `0x08007EB4(side)` returns `0x020356C0 + side * 8`. Battle entry `0x08006A70` zeroes the `0x10` bytes there, both sides.

`0x08007E98(side, halfword)` stores that halfword at the record's `+2`. It stores the bits set in the new halfword and clear in the previous `+2` at `+4`. The callers are `0x08019282` (side 0) and `0x080192B8` (side 1). Each passes the halfword at `0x02038690` or `0x020386A0`, and only when a bit of `0xFC00` is set. What writes those two halfwords was not read.

The local pad at `[r10 + 4]` uses the same bit positions. `0x08000398` reads `0x04000130`, inverts it, and stores that at `+0`. `+2` is the bits pressed now that were clear in the previous `+0`. `+4` is the bits that survive the repeat count. `0x080082E4` and `0x08008356` read the per-side `+4` and test `0x40`, `0x80` and `0x30`, which are up, down, and left-or-right in that pad word. Bit `0x200` is L.

The confirm reads the per-side `+2` (`0x08024712`). Bit `0x200` set selects the flat gauge cost `0x1500` (notes/folder.md).
