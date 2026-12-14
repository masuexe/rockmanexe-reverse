# EXE4.5 pack record past the counts (`BR4J`)

Read 2026-12-14 from `BR4J`. A pack record is `0xC` bytes. Bytes `+0` through `+3` are the four code counts. The other eight bytes are four halfwords, at `+4`, `+6`, `+8` and `+0xA`, one per code. Code slot `s` is the halfword at `+4 + s*2`.

`0x0801A918` adds to the count byte and then stores the halfword at `0x0200C6E0` into that code's halfword, and subtracts 1 from `0x0200C6E0`. `0x080461F4` sets that halfword to `0x7FFF`. Init calls `0x080461D8` and then `0x080461F4` (`0x080043A4`, `0x080043A8`). `0x080461D8` writes 0 to all four halfwords of all `0x140` records and does not touch the counts. `0x0803DD58` sets the counter to `0x7FFF` without that clear. `PackAdd` (`0x0801A954`) adds to the count and does not write the halfword.

`PackTake`, when the count byte becomes 0, stores 0 in that code's halfword (`0x080461CC`).

`0x080461BC` reads the halfword. The three callers put it in the high half of a list word at `+0x1C`: `0x0803C772` (entries at `0x02024000`), `0x0803E892` (entries at `0x02024780`) and `0x0804EBB2`.
