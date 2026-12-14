# EXE4.5 gauge adds and command kind `+7` (`BR4J`)

Read 2026-12-14 from `BR4J`. The gauge is the halfword at operation-state `+0x28`, capped at `0x4000`. `0x08024B04` adds its second argument and stores `0x4000` when the sum is greater. `0x08024B20` subtracts and stores 0 when the result is negative. The confirm spends the gauge through the subtract (notes/folder.md). The command system is one adder (navis.md): a flag byte without bit `0x80` is added as itself times `0x100`, and with that bit the low 7 bits are subtracted the same way.

## 1. The other adds

`0x0802428A` applies one byte the same way. Bit `0x80` clear, it adds the byte times `0x100`. Bit `0x80` set, it subtracts the low 7 bits times `0x100`. The attack spawns from `0x08023966` through `0x080241C8` call it. The buster spawn at `0x08023966` takes the byte from `0x0802397C` by the navi at NaviStats `+0x23`: 2 for navi 0, 1 for the other 22, so the add is `0x200` or `0x100`. A later spawn passes `0x8B` and so subtracts `0xB00`; the one at `0x080241C8` passes `0x1E` and adds `0x1E00`.

`0x08023264` runs a confirm for side 0 and side 1 when bit 4 of the halfword at `[[r10 + 0x18] + 0x32]` is set. Controller 3 runs `0x08024DC0`. Any other controller runs `0x08024544`. Each adds only when operation-state `+0` is not 0, the byte at `[[r10 + 0x40] + 9]` is 0, and bit 2 of that same halfword is clear.

The amount is the halfword after the first of `0x1500`, `0x2900`, `0x4000` that the gauge is still below. Those three thresholds and the halfwords after them are `0x19`, `0x0C`, `0x0C`, and a gauge already at `0x4000` also gets `0x0C`. The words are at `0x0802474C` and again at `0x08025260`. A nonzero halfword at operation-state `+0x3A` doubles the amount. A nonzero halfword at `+0x3C` then replaces it with one more than it, shifted right by 1.

Controller 3 reads the byte at `+0x50` first. Nonzero, that byte is the amount. Zero, and with `+6` equal to 1, the amount is 0. Otherwise it uses the same thresholds.

`0x08013E80` runs when bit `0x40` of the word at `[[r5 + 0x54] + 0x54]` is set. It calls `0x08000534` with `0x10A`. When flag `0x1E30` is clear it adds `0x2A00` to the other side's gauge and calls `0x08008720` with that side, 7 and 1. The callers are `0x080144F2`, `0x080146F4` and `0x08014862`.

`0x080B60D4` adds `0x580` (`0xB` shifted left by 7) when its object's byte `+1` is not 0, the byte at `[[r5 + 0x54] + 0x26]` is not 0 and does not have bit 1, the word at object `+0x20` is 0, and the byte at object `+3` is 3. It then stores 1 at `+0x20`, so the add happens once. Flag `0x1E30` set with `+3` already 3 leaves before that test.

`0x08008BC4` stores `0x4000` into the gauge of the side at `[r5 + 0x16]`. Flag `0x1E30` clear, it does that directly. Flag set, it first stores `0x4000` at `[0x02033C90 + 0x24]` and sets the gauge only when NaviStats `+0x26` is 2. The routine is index 7 of the table at `0x080B5D94`. `0x080B5D40` calls that index from the byte at AIData `+0x73` when the byte at AIData `+0x70` is 0, and then stores 4 there.

## 2. Who writes command kind `+7`

The idle passes the byte at `+7` to `OperatedCommand` and does not store it. The store is `0x080090D0`, called from `0x0801FC2A`.

`0x0801FC1A` calls it only when the word at `0x0203C800` and the word at `0x0203C900` are both `0x1A2B3C4D`. It then writes 0 over both of those words. `0x080090D0` copies the byte at `0x0203C804` to side 0's `+6` and the byte at `0x0203C805` to side 0's `+7`. When `0x08008532` returns `0x46` or more it does the same for side 1 from `0x0203C904` and `0x0203C905`.

The operation-state reset `0x08024B4E` does not write `+6` or `+7`. No store of offset 7 that follows `GetOperationState` writes this byte except those two copies.
