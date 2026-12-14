# EXE4.5 battle type (`BR4J`)

Read 2026-12-14 from `BR4J`. `0x08008532` returns the byte at `[[r10 + 0x18] + 0xF]`.

Battle entry reaches `0x08007FD8` from `0x08006AB0`. At `0x08008014` that routine writes the byte. It is the actor's `+0xB`, unless that byte is `0xFF`, in which case it is byte `+4` of the record at the actor's `+0x2C`. The same store writes the record's byte `+1` at the state struct's `+6`.

`0x080447AC` sets the actor's `+0xB` to `0xFF` and points `+0x2C` at a launch record, through `0x08004E2C`. The records are `0xC` bytes at `0x080C7598`, 100 of them. Byte `+4` is `0x46` in 96 records, `0x47` in records 98 and 99, and `0x44` in records 96 and 97. The link screen's set of flag `0x1E30` installs record 99 (notes/flag-1e30.md), so that start writes `0x47`.

The comparisons with `0x46` put `0x46` and `0x47` on the high side and `0x44` on the low side. The folder copy and the per-id use counter already branch on that compare (notes/folder.md).
