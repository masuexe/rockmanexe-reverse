# EXE4.5 custom screen and Program Advances (`BR4J`)

Read 2026-12-14 from `BR4J`. The recipe lists are [program-advances.md](../program-advances.md). Flag `0x1E30` is [flag-1e30.md](flag-1e30.md).

There is no separate custom-screen manager in the addresses that touch the selection buffer. A confirm appends the chip to the operation state's sequence and runs the advance check on that sequence.

## 1. The sequence

`gOperationState` is `0x02034EF0`, `0x1D0` bytes a side (navis.md). `0x08024B4E` resets one side: `+0x03` and `+0x2A` to 0, and the three words at `+0x18`, `+0x1C` and `+0x20` to `0xFFFFFFFF`. That is six halfwords of `0xFFFF`, so the five chip slots and the halfword after them start empty.

`AppendConfirmedChip` (`0x080247E2`) takes the side and a chip. While `+0x03` is below 5 it writes the chip at `+0x18 + count * 2`, adds 1 to the count, and returns 1. At 5 it returns 0 and writes nothing. `0x080251D0` does the same and then calls `0x080251FE` with the side and its third argument.

Both operated confirms call it and then pass `operation state + 0x18` to `TryProgramAdvance`. The first confirm is `0x080246A4` (it later queues with `QueueConfirmedChip`). The second is `0x08024F10` (it later calls `0x0802515C`). Each confirm has already counted the use against record `+0x1E`.

## 2. The check

`TryProgramAdvance` (`0x0801F9C0`) copies the `0xFFFF`-ended halfwords into `gCustomScreenSelection` (`0x02032000`). The number of chips, not counting the terminator, is stored at `[0x02032060 + 0x12]`. `r5` for the check is `0x02032060`. It calls `CheckProgramAdvance`.

`CheckProgramAdvance` needs that count to be 3 or more. It keeps one list. Flag `0x1E30` clear selects entry 1 of `gProgramAdvanceLists` (`0x0801F954`), the 34 sequences at `0x08021DB0`. The flag set selects entry 0, EXE4's 37 recipes at `0x08021BC4`. It walks that list's pointers until a word of 0. Each list has that 0 immediately after its last recipe (`0x08021C58`, `0x08021E38`), so the walk does not enter the other list and does not read the code that follows the two-entry table. For each start of the selection it loads the same list again. A match stores the start at `[r5 + 0x1B]`, the recipe's count at `[r5 + 0x1C]`, and the result chip at `[r5 + 0x3E]` and at the head of the selection. No match returns 0.

The 30 result chips are `0x140` through `0x15D`. With the flag clear, only list 2's 34 sequences are tried. With the flag set, only list 1 is tried: its 29 code runs cannot be met, because every coded chip has the one code `A`, and its 8 sequences are the ones it shares with list 2.

On a match, `TryProgramAdvance` calls `0x080085E6` with the side the caller left in `r4`. That returns the side XOR the byte at `[[r10 + 0x18] + 0x0D]`. When the XOR is 0 it calls `0x0801F95C`, which sets event flag `0x2A00 + (result - 0x140)`. The halfwords at `0x0801F980` are `0x2A00` through `0x2A1F`, so the addition is the table. It then returns the result chip, the start, the count, and the caller's list pointer.

The confirm stores the result at operation-state `+0x2A`, the start at `+0x04` and the count at `+0x05`. A nonzero result calls `0x080ACCE4` and then queues the result chip.

Before the append, the confirm calls `0x080085E6` with the side and, when that returns 0, calls `0x080172A2` with the uses still remaining after the add. The block is `0x02033C90`. When the word at `+0x48` has bit `0x40` and the byte at `+0x1A` is 0, it returns. When that bit is set and the byte is not 0, it first calls `0x08016A06(0x40)`. It then stores `0x3C` at `+0x0F` and 2 at `+0x1A`, and stores the remaining count at `[[r10 + 0x38] + 4]`. A remaining count of 0 selects halfword index `0x10` of `0x08766060`; any other count selects `0x0F`. `0x080554A4` adds that halfword to the table and calls `0x03006825`, with `r2` = `0x02039B90`, `r3` = `0x06009380`, `r4` = `0x0A`, `r5` = 1, `r6` = `0x08601738` and `r7` = 0. It then calls `0x080167CC(0x40)` and `0x08016D6C(0x40)`.

## 3. The other use of the selection buffer

`0x0804B814` is the only other load of `0x02032000`. `0x0804B7FC` decompresses a bulletin board into it. The two words and the six boards are [bbs.md](bbs.md).

## 4. Controller 3 PA timeout

Verified on BR4J on 2026-12-17. `0x08024B4E` clears the sequence and PA mode and initializes +2 to 180.
After the append at `0x08024F04`, every unsuccessful recipe check branches to `0x08024F46` and writes 180
to +2 again, including the fifth miss. There is no immediate failure on reaching five. Behaviour 9
(`0x08028650`) decrements +2. When it reaches zero, `0x08028664` checks +3 and zeroes the gauge only
if the sequence contains a chip. It then calls `0x08024B4E`.

### Two refills on a match

For the three-slot controller a successful match passes the **same selector** to two refill calls.
`0x08024DDA` saves the selector in the stack slot. `0x08024F02` reloads it for `0x080251D0`,
which appends the ingredient and calls `0x080251FE` at `0x080251F2`. If a recipe matches,
`0x08024F34` reloads that stack slot for `0x0802515C`, which queues the PA and calls
`0x080251FE` at `0x080251A6` if the hand had space. With two or more deck chips left, the first
replacement in the last ingredient's slot is therefore overwritten by the second. A zero selector
skips both refills. A full hand prevents the second refill but does not prevent the gauge reset
at `0x08024F42`.
