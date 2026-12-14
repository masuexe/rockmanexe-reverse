# EXE4.5 per-side keys (`BR4J`)

Read 2026-12-14 from `BR4J`. `0x08007EB4(side)` returns `0x020356C0 + side * 8`. Battle entry `0x08006A70` zeroes the `0x10` bytes there, both sides.

`0x08007E98(side, halfword)` stores that halfword at the record's `+2`. It stores the bits set in the new halfword and clear in the previous `+2` at `+4`. The callers are `0x08019282` (side 0) and `0x080192B8` (side 1). Each passes the halfword at `0x02038690` or `0x020386A0`, and only when a bit of `0xFC00` is set.

`0x0804A770` writes those buffers. It runs from `0x0804A6F4` when link byte `+1` is 1 and byte `+2` is 0, 3 or 4. The source is `0x0200F360`. It looks at the four bytes at `0x02016F8A`. A byte other than `0xFF` records the offset then being tried, `0`, `2`, `4` or `6`. The first such offset is read for `0x02038690` and each later one for `0x020386A0`; an offset that was never recorded stays 0. Each step stores one halfword from the source at that offset, then adds 8 to the source and 2 to the destination. The step count is the halfword at link `+0x20` divided by 2.

`0x080191BE` stores `0x10` at that halfword, selects table entry 0 and sets link `+2` to 0, so the copy is eight halfwords and the two buffers are `0x02038690` and `0x020386A0`. It does this when the battle type is `0x46` or more. Below that it does it only when both `0x08024B6C` and `0x08045934` return nonzero.

`0x080191D8` copies `0x10` bytes from `0x02035640` into `0x02038690` and the same into `0x020386A0` (`0x08019246`, through `0x08000968`). It does that when the byte at `0x0203DBBC` is 0, and also when `0x08045934` returns 0 and the battle type is below `0x46`.

The local pad at `[r10 + 4]` uses the same bit positions. `0x08000398` reads `0x04000130`, inverts it, and stores that at `+0`. `+2` is the bits pressed now that were clear in the previous `+0`. `+4` is the bits that survive the repeat count. `0x080082E4` and `0x08008356` read the per-side `+4` and test `0x40`, `0x80` and `0x30`, which are up, down, and left-or-right in that pad word. Bit `0x200` is L.

The confirm reads the per-side `+2` (`0x08024712`). Bit `0x200` set selects the flat gauge cost `0x1500` (notes/folder.md).
