# EXE4.5 souls (`BR4J`)

Read 2026-12-14 from `BR4J`. The sixteen records `0x160` through `0x16F` are the souls': empty names, family `+0x07` = `0xF`, class `+0x08` = 3, action `+0x0B` = `0x0D`, and both use-category bytes `+0x0D` and `+0x1F` are 0. Record `0x171` (`????` in chip-table.md) is the same shape, family `0xF` included. No other record has family `0xF`.

## 1. A soul chip in the hand

`SoulIndexFromChip` (`0x0800C332`) reads the record's `+0x07`. When it is `0xF` the result is the chip id minus `0x160`. Otherwise `r0` is still the record pointer.

Its one caller is `0x0800BFFA`, in `ApplyHandSoul` (`0x0800BFC0`). The battle update at `0x080143B4` calls that. `r7` there is `[r5 + 0x58]`.

- When `0x08007E7C` returns nonzero, `ApplyHandSoul` returns without writing.
- When `0x080139EE` has bit `0x10000` set, it stores `0xFF` at `[r7 + 0x10]` and returns.
- Otherwise it reads the confirmed hand (`GetConfirmedHand`). The byte at `+0` is the index; the halfword at `+2 + index * 2` is the chip. A chip other than `0xFFFF` whose family is `0xF` stores `id - 0x160` at `[r7 + 0x10]` and returns.
- If that chip is not a soul chip, it reads NaviStats `+0x24`.
  - `0`: store `0xFF` at `[r7 + 0x10]`.
  - `0xF`: the signed halfword at `[r7 + 0x2C]` is counted down by 1 when it is positive. The call that reaches 0 stores 0 at `[r7 + 0x10]` and ORs `0x40` into `[r7 + 0x44]` (`0x0800C974`). Any other value of that halfword ends with `0xFF` at `[r7 + 0x10]`.
  - Anything else: when `[r7 + 0x18]` is not `0xFF` and is greater than or equal to `[r7 + 0x19]`, store 0 at `[r7 + 0x10]` and OR `0x40` the same way. Otherwise store `0xFF`.

## 2. NaviStats `+0x24`

The sprite routine adds this byte to MegaMan's sprite index unless the byte is `0xF` (navis.md). `CopyWeaponsToAIData` (`0x0800C6BC`) reads it too. Nonzero, it copies the word at `0x08019C38 + soul * 4` to `[AIData + 0xC]` and returns without copying `+0x09`, `+0x0A` and `+0x0C`. The sixteen words, in memory order, are:

`ff00ff01 ff00ff22 ff00ff24 ff6bff09 ff00ff0a ff00660c ff00ff58 ff000f3e ff00ff11 ff0b0d13 ff00ff61 ff001523 ff00ff57 ff00ff19 ff00ff1a ff00ff01`

`0x0800E27E` clears `0x40` bytes and then writes the new block's other fields. It does not write `+0x24`, so a new block's soul is 0. `NaviStatsInit` does not write it either. None of the 35 calls of `NaviStats_SetByte` pass offset `0x24`.

`0x0800C34A` would store a halfword from `0x080197D0`, indexed by `+0x24`, at `[AIData + 0x2C]`. Entries `0x01` through `0x0E` are `0x0258`; entry `0x0F` is `0x03C0`; entry `0` is 0. Nothing calls `0x0800C34A`, and no word in the ROM points at it.

## 3. The bulk copy

Battle entry `0x08006A38`, `0x08006A3E` and `0x08006A44` each call `0x0800E250` for side 0 and side 1. That runs `0x0800E27E` on `0x0203A330 + side * 0x40`. The clear leaves `+0x24` at 0, and no later `NaviStats_SetByte` is passed offset `0x24`. The uses of offset `0x24` next to the NaviStats helpers are reads through `NaviStats_GetByte`.

`0x08008EEC` then copies `0x40` bytes from `0x0203C80C` onto `0x0203A330` and again onto `0x0203A130`. When `0x08008532` returns `0x46` or more it copies `0x0203C90C` onto `0x0203A370` and `0x0203A170`. The caller is `0x08006FBC`, and only when the words at `0x0203C800` and `0x0203C900` are both `0x12345678`. `0x08000968` sets CpuSet bit 26 and shifts the byte count right by 2. Bit 26 is the 32-bit size. The fixed-source bit is bit 24, and this call does not set it, so the `0x40` bytes are copied, not one word repeated. Offset `0x24` of that block, `0x0203C830`, is what lands at NaviStats `+0x24`. The only literals of `0x0203C80C` are this copy. `0x08009216` fills the `0x200` bytes at `0x0203C800` with `0xAAAAAAAA` before a transfer (`0x080009B8`, bits 24 and 26, a 32-bit fill).

The source array is read at two offsets. `0x080AF608` copies `+0x0A` into the battle block, and `0x080237C2` copies `+0x06`. Nothing reads the source's `+0x24`.

## 4. What does not hand one out

Neither Program Advance list's result is in `0x160`..`0x16F`. The starter folder at `0x0801A818` is thirty halfwords, and none of them is that high: the largest is `0x00F2`.

These records are class 3. The folder editor's per-class limits are `3, 1, 1, 0, 0` (notes/folder.md). A limit of 0 is already less than or equal to a count of 0, so `FolderCanPlace` refuses the first copy.

A chip id of `0x160` or more takes the reject exit at `0x08008D0A` instead of `MirrorOk` (`0x08008CFE`). The custom screen's second graphic (`0x0801F55C`) is skipped when the chip's low 9 bits are `0x160` or more. When the hand's next chip is from `0x160` through `0x16F` inclusive, the draw at `0x08015B36` uses `0x0000A6D4` rather than `0x0000A6D0`. A following chip of family `0xF` or `0xE` is left out of the add at `0x0800F3B8`.
