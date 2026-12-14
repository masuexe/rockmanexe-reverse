# EXE4.5 controller-3 chip queue (`BR4J`)

Read 2026-12-14 from `BR4J`. `0x0802515C(side, chip, selector)` is the accept `0x08024DC0` calls at `0x08024E7C`, after the gauge compare. A hand that already holds 5 returns 0, and the caller does not spend the gauge. Otherwise it writes the chip the same way `QueueConfirmedChip` does: the id at the next hand slot, the record's `+0x1A` at that slot's `+0xC`, and 0 at `+0x18` and `+0x24`, then adds one to the hand count.

`0x080251FE(side, selector)` follows. Selector 0 returns at once. A nonzero selector copies the halfword at `0x0203A0A0 + side*0x42 + 6` into slot `(selector - 1)`, writes `0xFFFF` at `+6`, and packs the next `0x1E` halfwords so a `0xFFFF` moves to the end (`0x08000CB2`).

When the side is 0 and the selector is 0, it sets event flag `0x2AC0 + chip` (`0x08028722`) and calls `0x08005E94`. That walks the `0x200` flags from `0x2AC0`. For each one that is set, it stores the byte at `0x02004310 + i`, xored with `0xD5`, at `[[r10 + 0x88] + i]`. It then returns 1.

The chip and the selector come from `0x080250CC`. The caller stores the returned id, masked with `0x1FF`, at operation-state `+0x24`, and passes the other return as the selector. An id of 0 leaves at `0x08024E2E` and never reaches the queue.

- When `+0x2C` is not `0xFFFF`, the halfword at `0x080242B8 + id*2` is the chip if it is below `0x170`, and the selector is 0. The first `0x127` halfwords, ids 0 through `0x126`, are all below `0x170`. The halfword for `0x53` is `0x55`. The next halfword is the push at `0x08024506`.
- When byte `+0x4C` is nonzero, the id is 0.
- Bit `0x1` of the side's rising-edge keys (`+4`, notes/side-keys.md) reads one of the three halfwords at the `0x42`-byte record. `+0x3E` of 0, 1 or 2 selects `+0`, `+2` or `+4`. A value other than `0xFFFF` is the chip, and the selector is 1, 2 or 3. `CountChipUse` runs only for selector 0 (`0x08024E56`).

`0x08024F9E(side, src)` fills the `0x1E` halfwords at `+6` with `0xFFFF` (`0x08000998`, a 16-bit CpuSet with the source fixed) and then copies `src`'s three halfwords to `+0`, `+2` and `+4`. It copies `0x36` bytes from `src + 6` over the start of that list, so the last three halfwords stay `0xFFFF`.

`0x08009122` does this for side 0 from `0x0203C804` and for side 1 from `0x0203C904`. The only caller is `0x08007024`, and only when the words at `0x0203C800` and `0x0203C900` are both `0xF1F1F1F1`. That caller then stores 0 in both words.

`0x08025270` packs every halfword that is not `0xFFFF`, the three slots first and then the list up to the first `0xFFFF`. `0x08000AE6` swaps entries in that buffer `count` times. Each swap's two indexes are the remainder of `0x08001392()` divided by the count (SWI `0x06`). The caller writes the buffer back into the slots that were occupied, and then into the list. It runs from `0x0802537A` when the byte at operation-state `+0x4E`, divided by 10, leaves remainder 9.
