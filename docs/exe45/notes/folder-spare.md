# EXE4.5 folder spare (`BR4J`)

Read 2026-12-14 from `BR4J`. `FolderSpare` has one caller, `0x080050CC`. That is called from `0x08051AEA` with the byte at `[r4 + 2]`, and only when that byte is not 1. A nonzero return makes `0x080050CC` return 1. The caller then continues at `0x08051B06`.

A 0 return calls `0x0804DD28` with the same byte. That zeroes `0x58` bytes at `0x02010780`, stores the byte at `+0x30`, copies the actor's halfword `+4` to `+0xC`, and calls `0x08055C3E`. `0x08055C84` walks 24 records of `0x58` at `0x0200E000` and calls `0x08055C64` when a record's `+0` is nonzero. `0x08055B5C` then zeroes the `0x840` bytes and writes `0x20` at `+2` and 0 at `+3` of each record. `0x080050CC` sets the actor's `+0` to `0x28`, calls `0x08005424(0xC, 0x10)`, and returns 0. The caller stores 1 at `[r5 + 4]`, calls `0x0804FD60(1)`, and returns 0. The other branch of this screen, `0x080050A0`, sets the actor's `+0` to `0x24`.

`[[r10 + 0x44] + 6]` is stored as 1 at `0x08004296`. `0x080460B8`, called from `0x08051B70` with the same `[r4 + 2]`, adds 1 when it writes that value into an empty byte of the three at `0x02004820`. A value whose high nibble already matches one of those bytes does not add.

`FolderSpare` stops a folder's chip walk when the byte index reaches this byte times 30. The index steps by 2, so one unit is 15 chips. `0x080C169E` uses the same byte times 30 as a chip count: that many halfwords from `[r10 + 0x4C]` go through `PackTake`, then `0x08000968` fills `0xF00` bytes at `[r10 + 0x50]` with the word at `0x0203CC40`, then the same count goes through `PackAdd`.
