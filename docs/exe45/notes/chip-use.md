# EXE4.5 chip use (`BR4J`)

Read 2026-12-14 from `BR4J`. The chip record is [chip-table.md](../chip-table.md). Flag `0x1E30` is [rom-map.md](../rom-map.md).

`+0x1F` is the chip's use category while flag `0x1E30` is clear. `+0x0D` is the category while the flag is set. Both bytes index one table of 48 routines.

## 1. The slot

`gChipUseSlot` (`0x0203A4A0`) is `0x10` bytes a side. The side is the actor's `+0x16`.

| Offset | What |
|---|---|
| `+0x00` u16 | Byte offset into the category's routine list. `BeginChipUse` stores 0. A routine stores 4 to take the next routine on the following call. |
| `+0x02` u8 | Running. `DispatchChipUse` stores 1 before it calls the category. A routine stores 0 when this call is finished. |
| `+0x03` u8 | Result, 0 or 1, stored by the routines below. |
| `+0x04` u16 | The chip id. |
| `+0x08` u32 | The word `BeginChipUse` was given. |

`BeginChipUse` (`0x0800FCBC`) takes the chip id in `r0`, a word in `r1` and the actor in `r5`. It stores the id at `+0x04` and the word at `+0x08`, and zeroes `+0x00` and `+0x03`.

`DispatchChipUse` (`0x0800FBB8`) takes the actor in `r5`. It points `r7` at that side's slot, stores 1 at `+0x02`, and reads the chip at `+0x04` through `GetChipRecord`. `IsFlag0x1E30Clear` picks the byte: `+0x1F` when it returns 1, `+0x0D` when it returns 0. The byte times 4 indexes `gChipUseCategories` (`0x0800FBFC`, 48 pointers, indexes `0x00` through `0x2F`). The routine is called with `r7` still the slot. `DispatchChipUse` then returns `+0x02` in `r0`, `+0x03` in `r1` and the chip id in `r2`.

Across the `0x186` records, `+0x0D` runs from 0 to 45 and `+0x1F` from 0 to 47. Indexes `0x2E` and `0x2F` occur only in `+0x1F`.

## 2. Who starts a use

Three `bl`s reach `DispatchChipUse`.

- `0x080B86C0`, in the operated idle. `0x08024806` reads the confirmed hand's halfword at `+2` (`GetConfirmedHand`), unless `[actor + 0x58] + 0x3A` is nonzero or `0x080139EE` returns a word with bit `0x1000`, when it returns `0xFFFF` and this path starts nothing. Otherwise `0x0800F470` walks the index kept at `[[r5 + 0x58] + 0x17]` and returns the first nonzero word `0x0800F498` reads from the state struct at `[r10 + 0x18]`. That word is `BeginChipUse`'s `r1`.
- `0x08028466` and `0x080B89EC`. Each loads a chip and calls `0x080259AA`, and calls `BeginChipUse` only when record `+0x16` has bit `0x80` clear and `0x080259AA` returned nonzero.

`0x0800F498` takes the index in `r0` and reads `[r10 + 0x18]`. The other side is the actor's `+0x16` xor 1.

- Index 0 returns the word at `other_side * 0xC + 0x70`.
- Index 1 returns the word at `0x44 + ((other_side xor [struct + 0xD]) << 2)`.
- An index of 2 or more returns the word at `0x48 + (index - 2) * 4`.

## 3. The 48 routines

**A list, 33 categories.** The routine is six instructions. The byte at slot `+0x00` is an offset into the category's own pointer list, and that word is called. The second routine is `ChipUseAdvance` (`0x08025F18`), except in five categories. `0x09`, `0x10`, `0x14` and `0x28` name `0x08026292`, `0x080268B4`, `0x08026B36` and `0x08027502`. Those four are the same five instructions: store 0 at `+0x02`, store 1 at `+0x03`, and return. They do not call `ChipUseObjectClear`. `0x09` is サイレンス, トップウ, スイコミ, ストーンキューブ, オウエンカ, ディスコード, ティンパニー, ビッグハンマー1–3, オジゾウサン, ポイズンアヌビス, シグナルレッド and ポイズンファラオ. Its first routine is `0x08026244`. The panel one column ahead of the actor, the step from `0x0800B3E4`, passes immediately when its word at `+4` has bit `0x10` and its byte `+0` is not 8: the routine stores 0 at `+0x02` and 1 at `+0x03`. Otherwise `0x0802629C` counts panels with the two words from `0x0800CF28`. Bit `0x10` clear in `0x080139EE`: side 0 uses `0x10` and `0x0F8800A0`, side 1 uses `0x30` and `0x0F880080`. Bit `0x10` set: side 0 uses `0` and `0x0F8800A0`, side 1 uses `0x20` and `0x0F880080`. A counted panel is kept when the panel one step ahead has bit `0x10` and a byte `+0` other than 8. One kept panel is chosen with `0x08001392`, and `0x0800D57A` writes that panel's column and row at `[AIData + 0x70] + 0x16` and `+0x17`. The slot's `+0x00` becomes 4. No kept panel calls `0x0800FF70` instead. Either way the routine then calls `0x0800CBE0` and `0x0800D57A`. `0x10` is ダークホール. Its first routine (`0x0802688C`) counts with the same `0x0800CF28` words and keeps a panel when the panel one step ahead is on the field and its byte `+0` is not `0x0B`. One kept panel is chosen with `0x08001392`. Nonzero stores 4 at slot `+0x00`; zero calls `0x0800FF70`. Either way it then calls `0x0800CBE0` and `0x0800D57A`.

`0x14` is ワラニンギョウ. Its first routine (`0x08026B08`) counts the same way and steps each panel's column by 3 times the side step. The cell is kept when `0x0800A2E2` has bit `0x10` and lacks `0x0F880080`. A choice stores 4 at `+0x00`. None stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. Either way it then calls `0x0800CBE0` and `0x0800D57A`.

`0x28` is ダークライン. `0x0802750C` walks rows 1 through 3 and keeps a row only when none of its six panels has byte `+0` equal to `0x0B`. On a kept row, `0x0800A96A` saves each column 1 through 6 for which `0x0800A708` returns nonzero with the `0x0800CF28` words. A saved cell is chosen with `0x08001392`. None leads to `0x0802755C`, which keeps a row that is not entirely byte `0x0B` and uses the same column test. A choice stores 4 at `+0x00`. Neither search finding one stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. The routine then calls `0x0800CBE0` and `0x0800D57A`. Category `0x0E` is バリアブルソード and ネオバリアブル. Its four routines are `0x080266FC`, `0x0802672E`, `0x0802679E` and `ChipUseAdvance`.

`0x080266FC` divides the value `0x08001392` returns by 6, or by 4 when the chip is `0x0D9`. It stores the remainder at operation-state `+0x12`. The value is the word at `0x02003F6C` after that routine updates it, with the top bit clear. A remainder of 4, or of 1 when the chip is `0x0D9`, stores 8 at slot `+0x00`. Any other remainder stores 4.

`0x0802672E` reads the byte at `0x080267E4 + remainder`, or 6 bytes later when the chip is `0x0D9`. For バリアブルソード the six bytes are `0x09`, `0x03`, `0x08`, `0x0B`, `0x20`, `0x07`. For ネオバリアブル the four are `0x10`, `0x20`, `0x0B`, `0x07`. `0x08025E52` walks that byte's list of signed pairs until `0x7F`. A pair matches when the actor's column plus the first byte times the side step, and the actor's row plus the second byte, are the object's column and row. A match and `ChipUseObjectClear` returning 1 stores 0 at `+0x02` and 1 at `+0x03`. A match and a 0 from that call stores 0 at both and calls `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`. No match calls `0x08010150` with the object's column, its row and the side. Nonzero stores `0x0C` at slot `+0x00`. Zero calls `0x0800F4CA`, stores 0 at `+0x02` and `+0x03`, then the same three calls.

`0x0802679E` uses the same byte and calls `0x0802634A` with the object's column and row. The remainder that reaches this routine is the one whose byte is `0x20`, the wide-shot check. Nonzero then uses `ChipUseObjectClear` the same way. Zero calls `0x0800F4CA` and stores 0 at `+0x02` and `+0x03`.

`ChipUseAdvance` stores 0 at `+0x02` and calls `0x08025E3C` with the word at `+0x08`. That routine puts the word in `r5` and returns 1 when `[[r5 + 0x54] + 0x64]` (`0x080139EE`) has none of the bits `0x02`, `0x08` and `0x200` set. Any of those bits makes it return 0. A 1 stores 1 at slot `+0x03` and returns. A 0 calls `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`, and does not write `+0x03`.

**Immediate, category `0x05` (`0x080260F8`).** It stores 0 at `+0x02` and 1 at `+0x03` and returns. 39 records whose two category bytes are equal name this category, among them ステルスマイン, パネルスチール, エリアスチール, ヘビーゲージ, クイックゲージ, the three デスマッチ, ブラインド, アタック+10, ナビ+20, the three サーチボム, サンクチュアリ and フルカスタム.

Categories `0x1D`, `0x1F` and `0x25` use the same pass and fail as `0x15`: a pass stores 1 at `+0x03`, and a fail stores 0 there and calls `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`. Each stores 0 at `+0x02` first.

- `0x1D` (`0x08026E74`) is カキゲンキン, ダイコウズイ, ヒライシン, マヨイノモリ, ナビスカウト, カワリミ, シラハドリ and バッドメディスン. The queued attack's action halfword (`GetQueuedAttack`) passes when it is 0 or one of `0x8C` through `0x8F`.
- `0x1F` (`0x08026F60`) is ライトニング1–3 and the three ジャンクマン. It walks columns 1 through 6 and rows 1 through 3. A panel word from `0x0800A2E2` with bit `0x03800000` set passes.
- `0x25` (`0x08027334`) is バグシュウセイ and バグチェーン. `0x0804586C` reads nine bytes of side 0's NaviStats. A byte that equals one value in its list adds one to the count, and a count other than 0 passes. The offset and the values, with a 0 ending each list, are `0x0D` = `0x20`, `0x10`, `0xFF`; `0x0E` = `0x0A`, `0x06`, `0x03`; `0x0F` = `0x06`, `0x04`, `0x03`; `0x1B` = `0x03`, `0x04`; `0x15` = `0x01`; `0x08` = `0x04`, `0x08`, `0x0A`; `0x18` = `0xFF`; `0x0A` = `0x1F`, `0x20`, `0x21`; `0x19` = `0x01`.

Categories `0x15` through `0x1B` each store 0 at `+0x02`. A passing check stores 1 at `+0x03` and returns. A failing check stores 0 at `+0x03` and calls `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`.

- `0x15` (`0x08026BC0`), リペア. It walks the three words at `[[r10 + 0x18] + 0x68 + side*0xC]`. Passing is any nonzero word whose object's halfword `+0x24` is below its `+0x26`.
- `0x16` (`0x08026C1C`), スチールリベンジ and スチールパニシュ. `0x08026C4A(side)` counts panels. Side 0 counts a panel whose word from `0x0800A2E2` lacks bit `0x20`. Side 1 counts a panel whose word has that bit. Passing is a count of 8 or less.
- `0x17` (`0x08026C78`), パネルリターン. It walks columns 1 through 6 and rows 1 through 3. `0x0800A318` returns the panel. Passing is a panel whose byte `+1` equals the side and whose byte `+0` is neither 2 nor 9.
- `0x18` (`0x08026CD8`), カラーポイント and ダブルポイント. The same count as `0x16`. Passing is a count of 9 or more.
- `0x19` (`0x08026D08`), インビジブル and ユカシタ. Passing is `0x080139EE` having neither bit `0x02` nor bit `0x04`.
- `0x1A` (`0x08026D38`), バリア, バリア100, バリア200, ドリームオーラ and ブラックバリア. Passing is the byte at `[[r5 + 0x54] + 4]` being 0.
- `0x1B` (`0x08026D64`), スーパーキタカゼ. The word is at game-state `+0x44 + 4*((byte +0xD) xor (side xor 1))`. Passing is that word nonzero and the byte at `[[that word] + 0x54] + 4` nonzero. The loop count is 1 or 3 from the same index, and the address does not advance, so the count repeats that one word. Flag `0x1E30` set uses the count from `0x08026640`; clear uses `0x0802665C`. Those two swap which index gets 1 and which gets 3.

Category `0x0A` (`0x08026314`) reads the chip id at slot `+0x04` and the object's bytes `+0x12` and `+0x13`. Record `+0x17` selects the check. `0x20` is ワイドショット1–3 and スーパーワイド1–3: the object is strictly ahead of the actor (`(object column - actor column)` times the side step from `0x0800B3E4`, which is 1 for side 0 and -1 for side 1), and the rows differ by at most 1. `0x22` is サークルガン1–3: the object's row is 1 or 3, or its column is 4 or 6 on side 0 and 1 or 3 on side 1. `0x21` is ツインファング1–3 and マッドファング1–3, and only their `+0x0D`: the object is not behind the actor, and the rows differ by exactly 1. Their `+0x1F` is `0x00`. A byte below `0x20` branches to itself at `0x0802636A`. The check returning 0 calls `0x0800F4CA` and stores 0 at `+0x02` and `+0x03`. Returning nonzero calls `ChipUseObjectClear`: a 1 stores 0 at `+0x02` and 1 at `+0x03`, and a 0 stores 0 at both.

Category `0x06` (`0x08026104`) is カウンター1–3 and メットガード1–3, both category bytes. It stores 0 at `+0x02`. The byte at `[[slot + 0x08] + 0x54] + 0xB` is 0: it calls `0x0800F4CA`, `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`. The byte is nonzero and `ChipUseObjectClear` returns 1: it stores 1 at `+0x03`. The byte is nonzero and that call returns 0: it returns without writing `+0x03`.

Category `0x07` (`0x0802613C`) is リカバリー10 through リカバリー300 and ダークリカバリー, both category bytes. It stores 0 at `+0x02`. It divides the actor's halfword `+0x26` by 10 (SWI `0x06`). When the actor's halfword `+0x24` is greater than that quotient it calls `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`. Otherwise it stores 1 at `+0x03`.

Category `0x08` (`0x08026168`) is モコラッシュ1–3, both category bytes. It stores 0 at `+0x02` and reads bytes `+0x12`, `+0x13` and `+0x16` of the object at slot `+0x08`. `0x080261B4` steps the first byte by `0x0800B3E6` of the third (1 when the side is 0, -1 when it is 1). A step whose column is outside 1 through 6, or whose row is outside 1 through 3, makes it return 0 (`0x0800A6F4`). A step still on that range returns 1 when the word from `0x0800A2E2` lacks bit `0x10`, and steps again when the bit is set. `0x080261E6` steps the same way and returns 1 when that word has a bit of `0x01800000` for side 0 or `0x02800000` for side 1. Either of those two calls returning nonzero makes category `0x08` call `0x0800F4CA`, `0x0800FF70`, `0x0800CBE0` and `0x0800D57A`. Both returning 0 falls through to `ChipUseObjectClear`, and a 1 from that stores 1 at `+0x03`.

### The panel test

`0x0800A708(column, row, require, exclude)` reads the word `0x0800A2E2` returns. It returns 1 when that word is nonzero, has no bit of `exclude`, and has every bit of `require`. A word of 0 returns 0 even when `require` is 0. `0x0800A85C` uses the same two comparisons and does not reject a word of 0 first.

`0x0800F4CA` adds 1 to the byte at `[AIData + 0x17]`. The sum is stored while it is at most 4 when the battle type is below `0x46` and the actor's side is 0, and while it is at most 1 otherwise. A larger sum is stored as 0.

`0x0800FF70` counts with `0x0800A820`. That walk matches `0x0800A85C` and skips the actor's own column and row. Side 0's words are `0x10` and `0x0F8800A0`. Side 1's are `0x30` and `0x0F880080`. A counted cell is chosen with `0x08001392` and returned as the column and the row. No cell returns the actor's `+0x12` and `+0x13`.

`0x0800CBE0` reads the byte at NaviStats `+0x23` and returns the byte at `0x0800CF0F` plus that index. The first 23 bytes are 4 and the next 3 are 0. `0x0800D57A` stores the column at `[AIData + 0x70] + 0x16`, the row at `+0x17`, and this byte as the halfword at `+0x18`. It then stores 7 at the actor's `+9`, 0 at halfword `+0xA`, and 0 at `[AIData + 0x70] + 0`. `0x080B48BC` calls the routine that byte selects from the five pointers at `0x080B4C28`, so this path runs `0x080B4C3C`. That routine stores 4 at `+0`. Byte `+4` of the block is 0, or `0x0800B5C6` returns 0: it returns. `0x0800B5C6` returns 0 when `0x080139EE` has a bit of `0x00005040`, and also when the actor's panel byte `+0` is `0x0A` and that word lacks bit `0x20`. Otherwise it returns 1. The panel two side steps ahead of the actor is then tested with `0x0800A708`, require `0x00010000` and exclude `0x0F800000`. A miss stores 4 at the actor's `+0x10` and `0xC` at the block's `+0`. A hit calls `0x0800B540`, which returns the actor's side. `0x0800C318` then reads the pair at `gNaviSpritePairs` for NaviStats `+0x23`. When that byte is 0 and byte `+0x24` is not `0x0F`, it adds `+0x24` to the pair's second byte. The packed word is the side shifted left 16, plus that second byte, shifted left 8, plus the pair's first byte. `0x080AE0F8` passes `0x28`, the three words at the actor's `+0x34`, and that packed word to `0x08002D1C`. Type 4 takes a free slot of `0xC8` bytes from `0x02035780` up to `0x02037080`, marked in the word at `0x020354E0`. The block is `0x10` bytes into the slot. Its `+0` is `0x19`, `+1` is `0x28`, `+4` is the packed word, and `+0x34`, `+0x38` and `+0x3C` are those three words. `0x7C` bytes at `+4` are zeroed first. No free slot returns 0. When the word at `0x02010A7C` is nonzero and is not the actor minus `0x10`, the actor minus `0x10` is linked between that word and the word at its `+4`. Otherwise `0x08002D7C` stores the actor minus `0x10` at `0x0200F9E0`, the old word there at the new pointer, and `0x0200F9E0` at the new pointer's `+4`. `0x08002B04` sets `[0x0200F290 + 4]` to `0x0200F9E0` and `[0x0200F9E0]` to `0x0200F290`. `0x08002B24` reads `[0x0200F290 + 4]` once. After the call, and on either skip, the next node is that node's `+4`. The walk stops when the node is `0x0200F9E0`. The actor is the node plus `0x10`, and the node is stored at `0x02010A7C`. The call is skipped when `[r10 + 0x40] + 9` is nonzero and the actor's `+0` lacks bit `0x04`, and when `0x08007E7C` returns nonzero and `+0` lacks bit `0x10`. `0x08007E7C` returns bit `0x04` of `0x08007FC0`. Otherwise the low nibble of the actor's `+2` selects a pointer at `0x08002B90`. Indexes 1, 3 and 4 are `0x080032A8`, `0x080034F4` and `0x08003874`. Indexes 0 and 2 are 0. The byte at `+1` indexes that pointer's words, and the word is called. `0x08002D94` inserts at the head: the actor minus `0x10` becomes `[0x0200F290 + 4]`, the old head is the new node's `+4`, `0x0200F290` is the new node's `+0`, and the new node is stored at the old head. `0x08002D00` calls it after a type-3 allocation when `r5` is nonzero. Group 1, the pointer `0x080032A8`, has 42 words and then a 0. Index 0 is `0x0807875C`, which calls `0x080B44FC`. The other indexes call `0x08014EA8`, `0x08014EF2`, or `0x080110F6` before their own body.

`0x08014EA8` returns when `[[r10 + 0x40] + 9]` is nonzero, when actor `+0` lacks bit `0x01` or has bit `0x08`, when `+0` lacks bit `0x10` and `0x08007E7C` is nonzero, or when `[actor + 0x54]` and actor `+0x18` are both nonzero. Otherwise, if `+0x10` and `+0x11` differ, it calls `0x08002750` and `0x0800217C` and copies `+0x10` to `+0x11`. It then calls `0x0800219C`. `0x08014EF2` uses the first three of those returns and skips the `0x10` and `+0x54` tests. When `+0x10` and `+0x11` are equal it calls `0x0800219C` and does not call `0x0800217C`. `0x080110F6` returns when `+0` has bit `0x08`, when `0x08007E7C` is nonzero, when halfword `+0x24` is 0, when `0x080139EE` has a bit of `0x00100C00`, or when `[[actor + 0x54] + 0x68]` has bit `0x08`. Otherwise it makes the same `+0x10` copy and calls `0x0800219C`.

`0x0800217C` adds the high nibble of `+2`, times 16, to `r5`, then branches to `0x030063D9`. That is `0x081EF2D8` once it has been copied to IWRAM. When its `+3` lacks bit `0x80`, the routine stores `[r5 + 0x18] + [[r5 + 0x18]]` at `+0x1C`. The word at `+8` of that sum, plus `[r5 + 0x18]`, plus the word selected by `+0` times 4, is stored at `+0x20`. Bytes `+1` and `+2` of that last sum are written to `+1` and `+2`. When bit `0x80` is set, `+1` and `+2` come from bytes `+0x10` and `+0x12` of the `+0x1C` sum instead.

`0x080B44FC` uses actor `+8` as a byte offset into `0x080B4514`. Offset 0 is `0x080111B4`. It reads NaviStats `+0x23` and `+0x24` through `0x0800C318`, calls `0x080021BC` with `0x80`, then `0x0800217C`. When `+0x23` is `0x0A` it also calls `0x08002922`. It stores 0 at actor `+0x10` and calls `0x08002750` and `0x0800217C` again. `0x08012EC6` then takes a free bit in the word at `0x02033EE4`, starting from bit 31, and a block of `0x90` bytes at `[r10 + 0x30]` plus `0x90` times the bit's place. It zero-fills `0x78` bytes there, stores 1 at the block, stores the block at actor `+0x54`, and returns it. No free bit returns 0, and `0x08002DAC` stores 0 at actor `+0`, clears the bit `1 << 31` shifted by actor `+3` in the word selected by the low nibble of `+2` from `0x08002AD4`, and unlinks actor minus `0x10`. A block was returned: if NaviStats `+0x24` is nonzero, byte `+0x18` of `0x020333C0 + side * 0xC0` becomes `0xFF`. `ClearOneOperation` runs, and the word 4 is stored at actor `+8`. `0x080B44FC` then calls `0x08014FD4`.

`0x08011268` is the pointer at `0x080B4558` in the list `0x080B4520` passes to `0x080144E4`. NaviStats `+0x23` is 0 and `+0x26` is not 1: it calls `0x0800275C` and dispatches on byte `+0xA`. Otherwise it dispatches only while flag `0x1E30` is clear, and calls `0x0801178C` while the flag is set. The byte is an offset into `0x080112A0`. Offset 0 stores halfword 4 at `+0xA`. Offset 4, when `0x08007E7C` returns 0, stores 0 at `+0x4C` and `+0x18`, stores 0 at `[AIData + 0x60]`, stores halfword `0x15` at `+0x20` and halfword 8 at `+0xA`. A nonzero return leaves `+0xA` as it was. Offset 8 subtracts 1 from halfword `+0x20` and, when that halfword reaches 0, stores 0 there and halfword `0xC` at `+0xA`. Offset `0xC` adds 1 to `+0x20`. At `0x20` it clears bit `0x02` of actor `+0` and stores the word 8 at `+8`.

Actor `+8` equal to 8 is `0x0801137C`, which only calls `0x08010EEC`. That releases `[actor + 0x54]` through `0x08012EF8`: a nonzero block has its first byte set to 0, and the word at the block's `+0x78` is cleared out of `0x02033EE4`. Actor `+5` is 0: it calls `0x08002DAC` and then `0x08007EC4`. Actor `+5` is nonzero and `[actor + 0x78]` is nonzero: the word at `[[actor + 0x78] + 0x68]` loses 1, and 0 is stored at that object plus `([actor + 0x7C] << 2) + 0x60`. `0x08002DAC` runs. Its return is `0x080026FE`'s return. When byte `+0x11` has neither of its low two bits set, that return is the byte, so a 0 skips `0x08007EC4`. Otherwise `0x08002DAC` runs again and `0x08007EC4` subtracts 1 from the byte at `[r10 + 0x18] + side + 4`.

Offset 4 is `0x080B4520`. It calls `0x0800BE60`, `0x0800F5F4`, `0x080142EC`, `0x0800F0F8`, then `0x080144E4` with the pointer list at `0x080B4550`, then `0x08024C26`, `0x0800E5AC`, `0x0800CA4C` and `0x080137BA`. It does not write actor `+8`. When `0x08007E7C` returns 0, `0x08024C26` subtracts 1 from each nonzero halfword at `[AIData + 0x3C]` through `+0x42`. When the operation byte `+0` is nonzero, it does the same for `+0x2E`, `+0x3A`, `+0x3C` and `+0x16`, and a nonzero `+0x16` also calls `0x0800B8E8` with 2 after the subtraction. `0x080137BA` ORs the word at `[actor + 0x54] + 0x54` into the word at `+0x80`. When `0x08007E7C` returns 0 it then writes 0 to byte `+0xD`, byte `+0x26` and the word `+0x80`. It writes 0 to byte `+0xF` either way, calls `0x080008EC` with the block plus `0x28` and length `0x30`, and calls `0x080132E4` with the block. `0x080AE0F8` stores the actor pointer at the actor's `+0x4C`, `0x0000FFE0` at `+0x60`, `0x01010014` at `+0x64`, and the side at `+0x16`. It then stores the tested column and row at the actor's `+0x12` and `+0x13`. `0x0800B3C0` stores `(column * 0x28 << 16) + 0xFF740000` at `+0x34` and `(row * 0x18 << 16) + 0xFFEC0000` at `+0x38`, after sign-extending each byte. `0x080137F2` copies the column and row to `[actor + 0x54] + 8` and `+9`. The byte at `+0xA` is 4 when the column grew, 3 when it shrank, 2 when the row grew, 1 when it shrank, and 0 when both stayed.

### Category 0x00

Category `0x00` (`0x08025EB4`) reads byte `+0x17` of the chip record and passes it to `0x08025E52` with the object's column and row. A match and a 1 from `ChipUseObjectClear` store 0 at `+0x02` and 1 at `+0x03`, then return. A match and a 0 from that call store 0 at both and call `0x0800FF70`. No match calls `0x08010150` with the object's column, row and the actor's side. Nonzero stores 4 at slot `+0x00`. Zero calls `0x0800F4CA` and then the same two stores and `0x0800FF70`. Those paths call `0x0800CBE0` and `0x0800D57A`.

`0x0801F214` indexes `0x0801F21C`. Each entry is signed `(column, row)` pairs and ends at byte `0x7F`. The column is multiplied by the side step. Indexes `0x13` through `0x20` point at the pairs of index `0x00`.

| `+0x17` | pairs | chips |
| --- | --- | --- |
| `0x00` | `(1,0) (2,-1) (2,0) (2,1)` | ブリザード, ヒートブレス, エレキショック, ウッディパウダー, ホワイトウェブ1–3, ブーメラン1–3, バンブーランス, マグナム, スチールゼリー, ハヤブサギリ1–3, ダークキャノン, ダークランス, ブラックウイング, シェードマン, マーキング, ファイアプラス, サンダープラス, アクアパワー, ウッドパワー, ブラックウエポン, フォルテ, デルタレイエッジ, フォルテアナザー, ダークメシアネオ, ヘルブーメラン1–3, ダークレーザー, ソニックブーム, ノロイ, バチアタリ, クロスソード, スーパーソニック, ダブルドリーム, ハヤオクリ, マキモドシ, カカリゲイコ, ギアチェンジ, ポルターガイスト, アイスキューブ, ラッシュサポート, ビートサポート, タンゴサポート, ファイナルガン, ガッツマシンガン, イワ1 |
| `0x01` | `(2,0)` | トルネード, バウンドノート1–3, バーナーマン, ノイズストーム, ライフシンクロ |
| `0x02` | `(2,-1) (2,0) (2,1)` | フレイムライン1–3, ガンデルソル1–3 |
| `0x03` | `(1,0) (2,0) (3,0)` | エレメントフレア, エレメントアイス, エレメントリーフ, エレメントサンド, エレメントダーク, ファイターソード |
| `0x05` | `(3,0)` | ミニボム, エナジーボム, メガエナジーボム, バグボム, ホウガン, タップマン, メテオレッドサン, ブルームーンレイ |
| `0x06` | `(1,0) (2,-1) (2,0) (2,1) (3,0)` | フレイムクロス1–3 |
| `0x07` | `(1,0)` | ソード, ガッツパンチ1–3, メタルマン |
| `0x08` | `(1,-1) (1,0) (1,1)` | ワイドソード, ワイドブレード, フウジンラケット |
| `0x09` | `(1,0) (2,0)` | ロングソード, ロングブレード, Zセイバー. ムラマサブレード uses it while the flag is clear: its `+0x0D` is `0x24` and its `+0x1F` is `0x00` |
| `0x0A` | `(3,-1) (3,0) (3,1)` | サイドバンブー1–3, サンダーマン |
| `0x0B` | `(1,-1) (1,0) (1,1) (2,-1) (2,0) (2,1)` | ドリームソード. カスタムソード uses it while the flag is clear: its `+0x0D` is `0x0D` and its `+0x1F` is `0x00` |
| `0x0C` | `(2,-1) (2,0) (2,1) (3,-1) (3,0) (3,1) (4,-1) (4,0) (4,1)` | ダークボム |
| `0x0E` | `(2,-1) (2,0) (2,1) (3,-1) (3,0) (3,1)` | ガンデルソルEX |
| `0x0F` | `(1,-1) (1,0) (1,1) (2,-1) (2,1) (3,-1) (3,0) (3,1)` | ウインドマン |
| `0x11` | `(1,0) (2,0) (3,0) (4,0) (5,0)` | メテオレイン1–3, ファイアマン, コールドマン, レーザーマン, ギガキャノン1–3, パイルドライバー. マグボルト1–3 and マグショック1–3 use it while the flag is set: their `+0x0D` is `0x00` and their `+0x1F` is `0x2F` |
| `0x12` | `(2,0) (3,0)` | ビデオマン |
| `0x21` | `(0,-1) (1,-1) (2,-1) (3,-1) (4,-1) (5,-1) (0,1) (1,1)` | ツインファング1–3 and マッドファング1–3 while the flag is clear: their `+0x1F` is `0x00` and their `+0x0D` is `0x0A` |

Indexes `0x04`, `0x0D` and `0x10` are `(2,0)`, `(1,-1) (1,0) (1,1) (2,0)` and `(0,-1) (0,1) (1,0) (2,-1) (2,1)`. No chip's `+0x17` is one of those three. Record `0x171` decodes as question marks and uses index `0x00`. Unnamed records with a category byte of `0x00` use whatever `+0x17` that record holds.

### Vulcan, air shot, and the balls

`0x0800FFBC(column, row, word, word, count)` starts one column behind the given cell, the negated side step, and walks that way while `0x0800A6F4` says the cell is on the field. Side 0's panel mask is `0x01800000` and side 1's is `0x02800000`. A panel whose word has that mask increments a hit count. The walk stops when the hit count exceeds the passed count, and that panel is not added. While the hit count equals the passed count, a cell is added when `0x0800A708` returns nonzero for the two words. Count 0 therefore adds the cells before the first masked panel. Count 1 adds the first masked panel and the cells after it, until the next masked panel. The return is one added cell, chosen with `0x08001392`, or 0 when none were added. The other two results are the column and row of the last masked panel, or 0 when there was none.

Category `0x02` (`0x08025FB0`) is バルカン1–3, スプレッドガン, ヒートショット, バブルショット, ダークバルカン, ダークスプレッド, スーパーバルカン, ヒートスプレッド, バブルスプレッド and ハイパーバースト, and only their `+0x0D`. Their `+0x1F` is `0x2E`. It calls `0x0800FFBC` with the object's column and row and a count of 0. Nonzero stores 4 at slot `+0x00`. Zero calls it again with a count of 1. That result is kept when it is nonzero and the object's column equals the last masked panel's column plus the side step. Otherwise it calls `0x0800F4CA`, stores 0 at `+0x02` and `+0x03`, and calls `0x0800FF70`. Either way it then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x03` (`0x0802602C`) is エアシュート, again only `+0x0D`, and its `+0x1F` is `0x2E`. It tries count 1 first and count 0 second. Either nonzero result stores 4 at `+0x00`. Both zero take the same fail calls as category `0x02`, and the routine ends with the same `0x0800CBE0` and `0x0800D57A`.

Category `0x04` (`0x08026094`) is サンダーボール1–3, エアホッケー1–3, クラックアウト, ダブルクラック, トリプルクラック and ジゴクホッケー1–3, both category bytes. The panel one column ahead of the actor is on the field and its byte `+1` differs from the actor's side: `ChipUseObjectClear` returning 1 stores 0 at `+0x02` and 1 at `+0x03` and returns. Returning 0 stores 0 at both and calls `0x0800FF70`. The panel is off the field, or its byte `+1` equals the side: `0x080101D6` walks each row from column 6 on side 0 and column 1 on side 1, toward the side's own end, and keeps the first panel whose byte `+1` equals the side when `0x0800A708` accepts the `0x0800CF28` words. It then keeps that cell when the panel one step ahead lacks `0x01800000` on side 0 or `0x02800000` on side 1, and has bit `0x00010000`. One such cell stores 4 at `+0x00`. None takes the fail calls. The continuing paths call `0x0800CBE0` and `0x0800D57A`.

### Joint, black bomb, custom sword, and iaido

Category `0x0B` (`0x080263F8`) is カンケツセン, both category bytes. It counts panels with the `0x0800CF28` words and steps each column by 3 times the side step. The cell is on the field and its panel word lacks bit `0x10`: `0x0801013E` tries the eight cells around it, `(0,-1) (0,1) (1,0) (-1,0) (1,-1) (-1,1) (1,1) (-1,-1)`, with the actor's own side step. Side 0's word is `0x04000000` and side 1's is `0x08000000`. Any of those cells making `0x0800A708` nonzero keeps the counted panel. A choice stores 4 at slot `+0x00`. None stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. The routine then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x0C` (`0x080264DC`) is ブラックボム, both category bytes. The first search is the same three-column step, and it keeps the counted panel when the panel there has byte `+0` equal to 8. None leads to the words at game-state `+0x44`, the same list `0x0802662C` returns. The flag set walks 3 words when byte `+0xD` xor the other side is 0, and 1 word otherwise. The flag clear swaps those two lengths. A nonzero word is an object. The first retry keeps it only when its byte `+0x17` is 1. The second retry keeps any of them. The cell is that object's column minus 3 times the side step, and its row, and `0x0800A708` must accept the `0x0800CF28` words. A choice stores 4 at `+0x00`. All three searches empty take the same fail calls, then `0x0800CBE0` and `0x0800D57A`.

Category `0x0D` (`0x08026694`) is カスタムソード's `+0x0D`, so it runs while the flag is set. `0x0801AD32` reads the halfword at that side's operation state `+0x28` and shifts it right by 7. The result is at least 100 only when the halfword is `0x3100` through `0x3FFF`. Below that, or at `0x4000` and above, the routine stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. Inside the range, `0x08010150` applies shape `0x0B` around the object's column and row, multiplied by the other side's step, using the `0x0800CF28` words. A cell that passes stores 4 at `+0x00`. None takes the fail calls. The routine then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x0F` (`0x0802680C`) is イアイフォーム, both category bytes. `0x0800A85C` counts a panel when its word has every bit of the first word and no bit of the second. Side 0 uses `0x04000000` and `0x20`. Side 1 uses `0x08000020` and `0`. A nonzero count stores 1 at `+0x03` and returns. Zero stores 0 at `+0x02` and `+0x03`, calls `0x0800FF70`, then `0x0800CBE0` and `0x0800D57A`.

Category `0x11` (`0x0802694C`) is ボーイズボム1–3, both category bytes. `0x0800AAA0` walks each row from column 6 on side 0 and column 1 on side 1 toward the side's own end, and keeps the first panel whose byte `+1` equals the side when `0x0800A708` accepts the two words. Side 0 passes `0x10` and `0x0F8800A0`. Side 1 passes `0x30` and `0x0F880080`. A nonzero count stores 1 at `+0x03` and returns. Zero stores 0 at `+0x03`, calls `0x0800FF70`, then `0x0800CBE0` and `0x0800D57A`.

Category `0x12` (`0x080269C4`) is カモンスネーク, both category bytes. `0x0800A85C` uses `0` and `0x30` on side 0, so a panel is counted when its word lacks bits `0x30`. Side 1 uses `0x20` and `0x10`: the word has bit `0x20` and lacks bit `0x10`. A nonzero count stores 1 at `+0x03` and returns. Zero takes the same fail calls as category `0x11`.

Category `0x13` (`0x08026A3C`) is カウントボム and ギガカウントボム, both category bytes. `0x080ADE6C` walks columns from 1 toward 6 on side 0 and from 6 toward 1 on side 1. Side 0 stops at the first column with a row whose panel word has bits `0x30`. Side 1 stops at a word that has bit `0x10` and lacks bit `0x20`. That column is then checked on rows 1 through 3. Side 0 accepts a word that has bits `0x30` and lacks `0x0F880080`. Side 1 accepts a word that has bit `0x10` and lacks `0x0F8800A0`. One such row stores 1 at `+0x03` and returns. No column, or no such row, takes the same fail calls as category `0x11`.

Category `0x1C` (`0x08026DD0`) is ホーリーパネル, both category bytes. It counts panels with the `0x0800CF28` words and steps each column by the side step. The cell is kept when it is on the field, its panel byte `+1` equals the actor's side, and its byte `+0` is not 9. One kept panel is chosen with `0x08001392` and stored as 4 at slot `+0x00`. None stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. The routine then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x1E` (`0x08026ED0`) is プロペラボム1–3, both category bytes. A row is kept when none of its six panel words has a bit of `0x0F880080`. On a kept row, `0x0800A96A` saves each column for which `0x0800A708` returns nonzero with the `0x0800CF28` words. A saved cell is chosen with `0x08001392` and stores 4 at `+0x00`. None takes the same fail calls, then `0x0800CBE0` and `0x0800D57A`.

Category `0x20` (`0x08026FD8`) is メタルギア1–3, both category bytes. For each row, `0x0800AA0A` walks forward from column 1 on side 0 and column 6 on side 1. Side 0's words are `0x20` and `0`. Side 1's are `0` and `0x20`. A column it returns is kept when `0x0800A708` of that cell with `0x10` and `0x0F800000` is nonzero, and `0x0800A96A` then saves columns on that row with the `0x0800CF28` words. A saved cell stores 4 at `+0x00`. None stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. The routine then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x21` (`0x080270A8`) is パネルシュート1–3, both category bytes. It counts panels with the `0x0800CF28` words and steps each column forward. The cell is kept when it is on the field, panel byte `+1` equals the side, the word at `+4` has bit `0x10` and lacks `0x0F800000`, and a further panel in that direction has `0x04000000` on side 0 or `0x08000000` on side 1. The kept cell is the counted panel. A choice stores 4 at `+0x00`. None takes the same fail calls, then `0x0800CBE0` and `0x0800D57A`.

Category `0x22` (`0x080271C8`) is アクアアッパー1–3, both category bytes. `0x0800A85C` counts a panel that has every bit of the first word and no bit of the second. Side 0 uses `0x04000060` and `0`. Side 1 uses `0x08000040` and `0x20`. A nonzero count stores 4 at `+0x00` and returns. The routine at that offset is `ChipUseAdvance`. Zero stores 0 at `+0x02` and `+0x03`, calls `0x0800FF70`, then `0x0800CBE0` and `0x0800D57A`.

Category `0x23` (`0x08027240`) is グリーンウッド1–3, both category bytes. `0x0800A85C` uses `0x04000420` and `0` on side 0, and `0x08000400` and `0x20` on side 1. A nonzero count stores 4 at `+0x00` and returns. That offset is `ChipUseAdvance`. Zero takes the same fail calls as category `0x22`.

Category `0x24` (`0x080272B8`) is ムラマサブレード's `+0x0D`, so it runs while the flag is set. It passes when the byte at NaviStats `+0x26` is 2, or when the actor's halfword `+0x26` minus halfword `+0x24` is at least `0x12C`. Otherwise it stores 0 at `+0x02` and `+0x03` and returns. On a pass, shape `+0x17` (`0x09`) matching the object stores 4 at `+0x00` and returns. A miss calls `0x08010150` with that same shape and the other side's step. Nonzero stores 4 and then calls `0x0800CBE0` and `0x0800D57A`. Zero calls `0x0800F4CA`, stores 0 at both result bytes, calls `0x0800FF70`, and then those two calls.

`0x0800EE7A` writes those two actor halfwords. NaviStats byte `+0x26` is 0 or 3: both become the halfword at NaviStats `+0x32`. `0x080085D8` returns the halfword at `0x08019ECF` plus the battle-type byte times 2. Bit 0 of that halfword clear replaces actor `+0x24` with the halfword at NaviStats `+0x30` and leaves `+0x26`. Byte `+0x26` is 1: one of `0x0800EF1E`, `0x0800EF2C` and `0x0800EF8E`, selected by actor byte `+4`, first stores the same `+0x32` halfword in both. `0x0800EF2C` then, when the halfword at `0x0800EF60` plus NaviStats byte `+0x23` times 2 is nonzero, stores byte `+0x25` times 100 plus that halfword in both. Any other byte `+0x26` stores the halfword at `0x0800EEF0` plus NaviStats byte `+0x23` times 2 in both. The first eight of those halfwords are `0x320`, `0x2BC`, `0x3E8`, `0x320`, `0x320`, `0x384`, `0x320` and `0x320`. `0x0800B3EE` subtracts its argument from `+0x24` and stores 0 when the result is below 0. `0x0800B454` adds its argument to `+0x24` and, when the sum is above `+0x26`, stores `+0x26`.

Category `0x26` (`0x0802737C`) is リュウセイグン, both category bytes. `0x0800A85C` uses `0x04000020` and `0` on side 0, and `0x08000000` and `0x20` on side 1. A nonzero count stores 4 at `+0x00` and returns into `ChipUseAdvance`. Zero takes the same fail calls as category `0x22`.

Category `0x27` (`0x080273F0`) is ゴッドハンマー, both category bytes. It counts panels with the `0x0800CF28` words. The cell one column ahead must be on the field and make `0x0800A708` nonzero with `0x10` and `0x0F800000`. The cell two columns ahead must have bit `0x10` in the word at panel `+4`. The kept cell is the counted panel. A choice stores 4 at `+0x00`. None stores 0 at `+0x02` and `+0x03` and calls `0x0800FF70`. Either way the routine then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x29` (`0x08027608`) is ガッツマン, ガッツマンSP and ガッツマンDS, both category bytes. `0x0800AAA0` keeps, on each row, the first panel whose byte `+1` equals the side when `0x0800A708` accepts the `0x0800CF28` words. That panel is kept when the panel one column ahead has bit `0x10`. A choice stores 4 at `+0x00`. None stores 0 at both result bytes and calls `0x0800F4CA` and `0x0800FF70`. Either way it then calls `0x0800CBE0` and `0x0800D57A`.

Category `0x2A` (`0x080276B4`) is ブルース, ブルースSP and ブルースDS, both category bytes. `0x0800A85C` counts a panel whose word has `0x04000000` on side 0 or `0x08000000` on side 1. One such panel, stepped one column back, makes `0x0800A708` nonzero with `0x10` and `0x0F800000`: the routine stores 4 at `+0x00` and returns. That offset is `ChipUseAdvance`. None stores 0 at both result bytes, calls `0x0800FF70`, then `0x0800CBE0` and `0x0800D57A`.

Category `0x2B` (`0x08027758`) is ナンバーマン, ナンバーマンSP and ナンバーマンDS, both category bytes. An object word of 0 fails. Otherwise each of `(1,-1) (1,0) (1,1) (0,1) (-1,1) (-1,0) (-1,-1) (0,-1)` is added to the object's column and row with no side step. That cell must make `0x0800A708` nonzero with `0x10` and `0x0F800000`. The cell three columns back from it, the negated side step times 3, must make `0x0800A708` nonzero with the `0x0800CF28` words. One such backed-up cell is chosen with `0x08001392`.

Category `0x2C` (`0x08027848`) is アクアマン, アクアマンSP and アクアマンDS, both category bytes. An object word of 0 fails. Otherwise the cell three columns back from the object must pass `0x0800A708` twice, first with the `0x0800CF28` words and then with `0x10` and `0x0F800000`. The cell two columns back must pass it with the `0x0800CF28` words. The returned cell is the one three columns back.

Category `0x2D` (`0x080278F8`) is ケンドーマン, ケンドーマンSP and ケンドーマンDS, both category bytes. It walks backward from one column behind the object, the same way `0x0800FFBC` does with a count of 0. Side 0's mask is `0x05800000` and side 1's is `0x0A800000`. It chooses a cell from before the first panel whose word has that mask.

A choice in these three stores 4 at `+0x00`. None stores 0 at `+0x02` and `+0x03`. ナンバーマン and アクアマン then call `0x0800F4CA` and `0x0800FF70`. ケンドーマン calls `0x0800F4CA` and `0x0800FF70` as well. All three then call `0x0800CBE0` and `0x0800D57A`.

### Cannon's two categories

Category `0x01` is キャノン's `+0x0D`, so it runs while the flag is set. Its first routine (`0x08025F5C`) takes the pair `0x0800CF28` returns and bytes `+0x12` and `+0x13` of the object at slot `+0x08`, and calls `0x0800FFBC`. A zero result calls `0x0800F4CA`, stores 0 at both `+0x02` and `+0x03`, and calls `0x0800FF70`. A nonzero result stores 4 at slot `+0x00`. Either way the routine then calls `0x0800CBE0` and `0x0800D57A`.

`0x0800CF28` calls `0x080139EE`. Bit `0x10` of that result selects one of two tables, and the side times 8 selects the pair of words.

Category `0x2E` is キャノン's `+0x1F`, so it runs while the flag is clear. Its first routine (`0x08027A14`) also starts from `0x0800CF28`'s pair, then calls `0x08025528`. It packs that call's two results into a halfword, the second shifted left 8, and compares the halfword with the actor's `+0x12`. When they match it calls `0x08025E3C` with slot `+0x08`, and a nonzero return stores 0 at `+0x02` and 1 at `+0x03`. When they differ it calls `0x0800A708` with the four words, and one branch stores 4 at slot `+0x00`. It then calls `0x0800CBE0` and `0x0800D57A`.

`0x08025528` reads the word at operation-state `+0x44` (`0x080259AA`). A 0 leaves `r0` at 0. Otherwise that word is an object. The column is its `+0x12` plus the byte at operation-state `+0x0E`, times -1 on side 0 and +1 on side 1. The row is the object's `+0x13`. When `0x0800A318` returns a panel and that panel's byte `+1` equals the side (`0x08025994`), those column and row are the two results. When it returns no panel, side 0 with a column above 1, or side 1 with a column of 1 or less, searches through `0x0800AA0A`. The other case sets the column to 1 on side 0 and 6 on side 1 and uses the same owner test. `0x0800AA0A` starts at column 6 on side 0 and column 1 on side 1, steps toward the other side while `0x0800A6F4` says the cell is on the field, and returns the first column for which `0x0800A708` is nonzero. The two mask words are 0 and `0x20` for side 0, and `0x20` and 0 for side 1. No such column leaves `r0` at 0, and the row is still the object's row.

Category `0x2F` is マグボルト's `+0x1F`. Its first routine (`0x08027B10`) makes the same comparison with the actor's `+0x12`. `0x08027B72` is given the object's `+0x12` and `+0x13`, and the two words `0x0800CF28` left in `r2` and `r3`. It runs the same `0x0800AA0A` search on that row. A column of 0, or a following `0x0800A708` of 0, leaves `r0` at 0. Otherwise the two results are the column it found and the row it was given.

## 4. The 45 records that change category

On these records the clear flag and the set flag call different routines. On the other 345 records the two bytes are equal.

| `+0x0D` | `+0x1F` | Records |
|---|---|---|
| `0x00` | `0x2F` | マグボルト1–3 (`0x023`–`0x025`), マグショック1–3 (`0x155`–`0x157`) |
| `0x01` | `0x2E` | キャノン, ハイキャノン, メガキャノン (`0x001`–`0x003`); ヒートブイ, ヒートサイド (`0x014`, `0x015`); バブルブイ, バブルサイド (`0x017`, `0x018`); サンドリング (`0x02F`); コピーダメージ (`0x094`); ロールアロー1–3 (`0x097`–`0x099`); ナンバーボール1–3 (`0x0AC`–`0x0AE`); ダークソード (`0x0BC`); ホーリードリーム (`0x133`); バグチャージ (`0x136`) |
| `0x02` | `0x2E` | バルカン1–3 (`0x00F`–`0x011`); スプレッドガン (`0x012`); ヒートショット (`0x013`); バブルショット (`0x016`); ダークバルカン (`0x0BE`); ダークスプレッド (`0x0C0`); スーパーバルカン (`0x0DC`); ヒートスプレッド (`0x141`); バブルスプレッド (`0x142`); ハイパーバースト (`0x15D`) |
| `0x03` | `0x2E` | エアシュート (`0x004`) |
| `0x0A` | `0x00` | ツインファング1–3 (`0x045`–`0x047`), マッドファング1–3 (`0x14F`–`0x151`) |
| `0x0D` | `0x00` | カスタムソード (`0x036`) |
| `0x24` | `0x00` | ムラマサブレード (`0x0CA`) |

## 5. What `+0x16` is tested for

Three bits of `+0x16` are tested. The only loads of that byte from the record `GetChipRecord` returns are the four below. `+0x18` is the halfword the folder and pack lists store: [chip-sort.md](chip-sort.md).

- **Bit `0x02`**, at `0x0800D48A` in `0x0800D460`. The test runs when the state struct's `+0xF` (`0x08008532`) is `0x46` or more. It reads NaviStats `+0x18`. When that byte is not `0xFF` and its bit 0 is set, a chip with `+0x16` bit `0x02` clears the bit through `NaviStats_SetByte`. The three records are サイドバンブー3 (`0x050`), インビジブル (`0x085`) and ユカシタ (`0x086`).
- **Bit `0x20`**, at `0x08024782` in `QueueConfirmedChip`. Record `+0x09` bit 0, or this bit, stores the chip at the hand's `+0x4A` and returns 1, which is the dimming slot in [folder.md](folder.md). The five records are マーキング (`0x119`), キャノンモード (`0x11A`), ホウガンモード (`0x11B`), ソードモード (`0x11C`) and ファイナルガン (`0x122`).
- **Bit `0x80`**, at `0x0802844C` and `0x080B89D6`. When it is set, those two starters leave `BeginChipUse` uncalled. 195 records have the bit. The starter at `0x080B86C0` does not test it.

The other bits are set on records and are not read by those loads.

- **Bit `0x01`** alone: エアシュート (`0x004`), ライフシンクロ (`0x01C`), サンドリング (`0x02F`), コピーダメージ (`0x094`), ファイアプラス (`0x11D`), サンダープラス (`0x11E`), アクアパワー (`0x11F`), ウッドパワー (`0x120`). It is also set on マーキング (`0x119`, with `0x20`), インビジブル and ユカシタ (with `0x02` and `0x80`), アタック+10, ナビ+20 and アタック+30 (`0x095`, `0x096`, `0x0CD`, with `0x40` and `0x80`), and on 32 records whose byte is `0x81`: カスタムソード, カウンター1–3, ダークホール, トップウ, スイコミ, メットガード1–3, クラックアウト, ダブルクラック, トリプルクラック, ストーンキューブ, ワラニンギョウ, リペア-, パネルスチール, エリアスチール, ヘビーゲージ, クイックゲージ, パネルリターン, カラーポイント, ブラインド, バリア, スーパーキタカゼ, ホーリーパネル, バグシュウセイ, ダブルポイント, フルカスタム, ジェラシー, ダークライン, レーザーマン.
- **Bit `0x04`** is set only together with `0x10` and `0x80`: フォルテ (`0x12D`), メテオレッドサン (`0x130`), ホーリードリーム (`0x133`), ブラックバリア (`0x134`), バグチャージ (`0x136`).
- **Bit `0x08`** is set only together with `0x10` and `0x80`: デルタレイエッジ (`0x12E`), カースオブバグ (`0x12F`), シグナルレッド (`0x131`), フォルテアナザー (`0x132`), ブルームーンレイ (`0x135`).
- **Bit `0x10`** is also set alone on `0x137` and `0x138`, whose name archive has no text, and with `0x20` on ファイナルガン (`0x122`).
- **Bit `0x40`** is set on アタック+10, ナビ+20 and アタック+30, and alone on `0x184`, whose name archive has no text.
