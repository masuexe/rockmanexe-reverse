# EXE4.5 hand slot bonus (`BR4J`)

Read 2026-12-14 from `BR4J`. `QueueConfirmedChip` adds operation-state `+0x36` into the new hand slot's `+0x18` when record `+0x09` has bit `0x02`, and adds `+0x38` as well when bit `0x04` is also set. It then writes 0 to both halfwords. The hand write itself is notes/folder.md.

218 records have bit `0x02` without bit `0x04`. The 65 with both run from ロール (`0x0DD`) through ビデオマンDS (`0x118`), plus フォルテ (`0x12D`), フォルテアナザー (`0x132`), ダークメシアネオ (`0x140`), and `0x137` and `0x138`, whose name archive has no text.

`0x080B109E` adds the byte at the actor's `+5` to `+0x36`. That store is reached from `0x080B1058` when the actor's `+6` equals the first result of `0x08001024` and `+7` equals the second. `0x08045280` returns 1, so the branch at `0x080B1064` is taken and the block at `0x080B1066` does not run.

`0x080248E0` reads `+0x36`, and `+0x38` too when bit `0x04` is set, into `r2`, then writes 0 to both halfwords. Its caller `0x080B7FF6` tests `r0` and does not read `r2`. The stores of a nonzero value found for `+0x38` on an operation-state pointer are none: `QueueConfirmedChip` and `0x080248E0` write 0.
