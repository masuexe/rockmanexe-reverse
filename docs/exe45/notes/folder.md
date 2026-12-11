# EXE4.5 folder rules and the operated chip confirm (`BR4J`)

Generated from the EXE4.5 ROM by `scripts/exe45_folder.py`. Do not edit by hand.
Read 2026-12-12. The chip record is the one in chip-table.md (`0x2C` bytes at `0x0801AF0C`).
Class is record `+0x08`. The byte at `+0x1E` is not the folder's copy limit.

## 1. The folder and the pack

`GetNaviFolder` (`0x0803F058`) returns `[r10+0x74] + navi*0x3C`. The navi is the byte
`0x08000CEC` returns (game state `+1`). `0x3C` is 30 halfwords. `SplitPackedChip`
(`0x0801A908`) takes one halfword: the id is the low 9 bits (`0x1FF`), the code is the
rest (`>> 9`). Code `A` is 0, and every EXE4.5 chip that has a code has the code `A`
(chip-table.md), so a filled slot's high bits are 0 and the halfword is the id.

The pack is `[r10+0x50] + id*0xC`. `PackSlot` (`0x0801AA94`) picks the byte of the first
four whose value equals the code (the first byte, when none does). `PackTake`
(`0x0801A9BA`) subtracts `n` from that byte and returns 0. It returns 1 when the byte was
already 0, and 2 when the byte is less than `n`; neither of those changes the byte. A
subtract that lands on 0 also calls `0x080461CC`. `PackAdd` (`0x0801A954`) adds `n`, not
past 99, and sets event flag `0x28C0+id` (`0x08028722`). The add's own result is the
helper at `0x0801A984`: 1 when the byte was already 99, 2 when the add was cut down to 99,
0 otherwise.

`PackSum` (`0x0801AAC0`) walks ids `0` to `0x13F`. An id counts when `MirrorOk`
(`0x08005D10`) leaves Z set, and then only its code bytes that are not `0xFF` and only
when record `+0x09` has bit `0x20` clear. `MirrorOk` compares `[[r10+0x84]+id]` with
`(byte at 0x02003950+id) XOR 0x2D`. The sum's second result is the part of that total
whose class is 2. `0x140` records at `0xC` bytes each are `0xF00` bytes; ids `0x140` and
up are outside this sum.

## 2. The folder editor

The editor's two lists are named by the words at `0x0803EDB0`: `0x02024000` (the folder,
30 entries of `0x20` bytes) and `0x02024780` (the pack's list). `0x0803E634` stores 30 in
the screen's entry count (`[r5+0x1C]`, from `0x3C >> 1`), reads the current folder, and
for each of the 30 slots calls `PackTake(id, code, 1)`. Opening the editor takes those
chips out of the pack. Each list entry's word at `+0x14` is built as a count of 1 in the
high halfword over the chip key in the low halfword; with code `A` the key is `id << 7`
and the high halfword stays the count.

`FolderCanPlace` (`0x0803EEE0`) is called from two sites.

- `0x0803EA8A`, in the move (`0x0803EA04`). The key is the source entry's first halfword,
  the chip is `(entry+8) >> 7`, and the third argument is the other entry's chip. A
  result of 0 continues the move. A result of 2 is passed on; any other result is turned
  into 0. Either refusal calls `0x0803EFA4` and then `0x08000534` with `0x69`.
- `0x0803ECD0`, in the place (`0x0803EC1C`). It scans the folder list for an entry whose
  first halfword is 0. If the 30 entries are all nonzero it calls `0x08000534` with `0x69`
  and does not call `FolderCanPlace`. A free entry is tested with the third argument 0
  (nothing is being replaced). Success calls `0x08000534` with `0x7E`.

`FolderCanPlace` itself:

1. Same key already in the list: the count is the high halfword of that entry's `+0x14`.
   The class is record `+0x08` of the chip at `(entry+8) >> 7`. The limits at `0x0803EF98`
   are `3, 1, 1, 0, 0` for classes 0 to 4. When the limit is less than or equal to the
   count, it returns 1. Otherwise it returns 0.
2. Key not in the list. Class 0 returns 0. Class 1 sums the counts of class-1 entries
   (`0x0803EFEC`); if the replaced chip is also class 1, that sum loses 1. A sum of 5 or
   more returns 2, with `r1 = 5` and `r2` the class. Any other class sums class-2 entries
   (`0x0803F020`) the same way against 1, and returns 2 with `r1 = 1` when the sum is
   already 1. Otherwise it returns 0.

The message routine (`0x0803EFA4`) indexes `47, 46, 49` by the value the caller left in
`r0`, then adds the class when that value is not 1. The move and the place pass 0 for a
per-chip refusal and 2 for a group refusal, so a per-chip refusal asks for message
`0x47+class` and a group refusal asks for `0x49+class`. The strings were not read.

The editor's one `cmp` against 30 is at `0x0803DB44`. It follows an add of 2 to the
halfword at `[r5+0x18]`, and the draws under it subtract that halfword from 30. It is a
cursor, not a count of chips. Nothing in the editor requires the 30 slots to be full
before it closes.

## 3. What the classes are

Of the `0x186` records, class 0 has 197, class 1 has 87, class 2 has 12, class 3 has 64
and class 4 has 30.

- Class 0, limit 3, no group cap. Cannon (`0x001`, キャノン) is one. So are the dark
  chips `0x0BB` to `0x0C2` except Dark Vulcan (`0x0BE`), which is class 1. 109 of the
  class-0 records have `+0x1E = 3` and 88 have `+0x1E = 1`. ヒライシン (`0x08E`) is class
  0 with `+0x1E = 1`: the folder accepts three, and the confirm below accepts one.
- Class 1, one of that chip, and at most five in the folder. Dark Vulcan, the navi chips,
  the attack-plus chips.
- Class 2, one of that chip, and at most one in the folder. The twelve are `0x122` and
  `0x12D` to `0x137` (ファイナルガン through the empty record `0x137`).
- Class 3, limit byte 0. A chip of this class that is already in the list cannot be
  added. One that is not in the list is tested against the class-2 count, the same test
  as a class-2 chip, and is refused when a class-2 chip is already there.
- Class 4, the same limit byte and the same not-in-list test. These 30 are `0x140` to
  `0x15D`, every one family `0x0E` (the program advances). The confirm's cost for class
  3 and class 4 is `0xFFFF` (below).

`+0x1E` is 1 or 3 on every record. The folder editor never reads it. The old note that a
standard chip's `+0x1E` of 3 is what lets three copies into the folder does not hold:
the folder reads the class, and a class-0 chip is allowed three times whether `+0x1E` is
3 or 1.

## 4. Confirming a chip while the navi is operated

`0x08023264` reads NaviStats `+0x26` (the controller, navis.md) for side 0 and again for
side 1. Controller 3 runs `0x08024DC0`. Any other controller runs `0x08024544`.

Both compare the gauge at operation-state `+0x28` with a cost taken from the class.
The two tables (`0x080246FC` and `0x08024F70`) are the same five halfwords:
`0x1500`, `0x2A00`, `0x4000`, `0xFFFF`, `0xFFFF`. `0x08024B04` adds into that gauge and
stops at `0x4000`. The command system is one adder: a flag byte without `0x80` goes in as
itself times `0x100` (navis.md). A cost of `0xFFFF` is never met, so class 3 and class 4
do not pass this compare.

`+0x1E` is the cap on a per-id counter. `CountChipUse` (`0x08025404`) reads it. When
`[[r10+0x18]+0xF]` is `0x46` or more the counter is the byte at
`GetOperationState(side)+0x60+id`; otherwise it is the byte at `0x020001B0+id`. The
routine adds one when the byte is below the cap and returns how many uses remain after
that add. At the cap it returns `0xFF` and does not add. What `[[r10+0x18]+0xF]` is, and
what clears the counter, was not read. `0x08024DC0` calls `CountChipUse` at `0x08024E5C`
and `0x08024EE4` and leaves the confirm when the result is `0xFF`.

`0x08024544` does the same compare itself, at `0x080245F8` and again at `0x08024676`,
against the byte at operation-state `+0x60+id`. The second of those runs when a halfword
reached through `0x08007EB4(side)` has bit `0x200` set, and the cost it requires is the
fixed `0x1500` rather than the class table. On that path a class-3 or class-4 chip is not
blocked by the `0xFFFF` cost.

When the counter had room and `0x0802475C(side, id)` returns nonzero, `0x08024544`
subtracts the class cost from the gauge and stores 0 if the subtract went below 0. A
counter already at the cap skips that subtract. `0x08024DC0` subtracts the class cost the
same way after `0x0802515C` returns nonzero, except when record `+0x16` has bit 0, in
which case it does not subtract. `0x0802475C` and `0x0802515C` were not read past the
fact that the gauge moves only when they accept.

## 5. Chips that have to stay

`FolderSpare` (`0x0803C944`) is called from `0x080050D0` only. It runs `PackSum`. When
that total is 30 or less it returns 1. Otherwise it walks the 23 folders, skipping navis
13 and 14, and for each class-2 slot it sees it takes one off the class-2 sum. It then
returns 0 when its argument is less than or equal to `pack total - 21*30 - that sum`,
and 1 when the argument is greater. The caller's use of the 0, at `0x0804DD28`, was not
read. The walk stops when its byte index reaches `[[r10+0x44]+6] * 30`. What the
byte at `+6` holds was not read, so this is not by itself a proof that each folder is
treated as 30 chips there.

## 6. Not read

- The other eight bytes of a pack record, past the four code counts.
- The text of messages `0x47+class` and `0x49+class`.
- What else adds to the gauge, besides the command flag byte (navis.md), and what clears the use counter.
- What `[[r10+0x18]+0xF]` is, and what the halfword bit `0x200` from `0x08007EB4` is.
- `0x0802475C` and `0x0802515C`, past the branch that spends the gauge.
- Whether a battle starts with a folder slot of 0. The editor does not refuse one.
