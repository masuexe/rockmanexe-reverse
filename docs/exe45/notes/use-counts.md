# EXE4.5 chip use counts (`BR4J`)

Read 2026-12-14 from `BR4J`. `CountChipUse` keeps one byte an id. When the battle type is `0x46` or more the byte is at operation-state `+0x60 + id`. Otherwise it is at `0x020001B0 + id`. The bytes at `+0x60` run through id `0x16F`: `0x60 + 0x170` is `0x1D0`, the size of one side.

`0x0800090C(dest, bytes)` fills that many bytes with 0. It is a 32-bit CpuSet fill (`0x080EC144`) of a zero word, with the byte count shifted right by 2.

Battle entry `0x08006A38` and `0x08006A3E` call `0x08024AC2`. That fills `0x3A0` bytes at `0x02034EF0`, both sides, so both `+0x60` ranges are cleared. Entry `0x08006A44` calls `0x08024AE0` instead, and that fills only the first `0x60` bytes of each side, so the counts stay. Both of those also set flags `0x1E28` and `0x1E2C`.

`0x08024A4A`, called from `0x08011256`, fills one side. Flag `0x1E30` set, the length is `0x1D0` and the counts go with it. Flag clear, the length is `0x60` and the counts stay. `0x08024B4E` does not write `+0x60`.

`ClearChipUseCounts` (`0x080250B8`) zeroes the `0x170` bytes at `0x020001B0`. Its callers are `0x080043D0`, `0x0802CF2C` and `0x08046736`.
