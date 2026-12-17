# EXE4.5 hand slot bonus (`BR4J`)

Read 2026-12-14 from `BR4J`. `QueueConfirmedChip` adds operation-state `+0x36` into the new hand slot's `+0x18` when record `+0x09` has bit `0x02`, and adds `+0x38` as well when bit `0x04` is also set. It then writes 0 to both halfwords. The hand write itself is notes/folder.md.

218 records have bit `0x02` without bit `0x04`. The 65 with both run from ロール (`0x0DD`) through ビデオマンDS (`0x118`), plus フォルテ (`0x12D`), フォルテアナザー (`0x132`), ダークメシアネオ (`0x140`), and `0x137` and `0x138`, whose name archive has no text.

`0x080B109E` adds the byte at the actor's `+5` to `+0x36`. That store is reached from `0x080B1058` when the actor's `+6` equals the first result of `0x08001024` and `+7` equals the second. `0x08045280` returns 1, so the branch at `0x080B1064` is taken and the block at `0x080B1066` does not run.

`0x080248E0` reads `+0x36`, and `+0x38` too when bit `0x04` is set, into `r2`, then writes 0 to both halfwords. Its caller `0x080B7FF6` tests `r0` and does not read `r2`.

## Controller 3 in a native link battle

Verified on BR4J on 2026-12-17. [Controller 3](controller3-queue.md) queues each chip with zero bonus.
It reads the pending bonuses when the chip starts, so queueing both chips before the first action runs works.

- Action 0x20 dispatches variant 4 through the pointer at `0x080B5DA4` to `0x0800D26E`.
  `IsRealOperation` returns 1, taking the branch at `0x0800D274` past the sparkle.
  `0x0800D2A2` adds the attack block's halfword +8 to the user's operation-state halfword at
  `+0x36 + 2 * attack[0x0C]`. The selector comes from chip record +0x10.
  Atk+10 and Atk+30 select 0 (+0x36), Navi+20 selects 1 (+0x38).
- `0x08024870` reads the confirmed hand's first chip and bonus. When chip record +9 has bit 0x02,
  it adds +0x36. Inside that branch only, bit 0x04 also adds +0x38. The element handler runs next.
  `0x080249B6` writes the resulting bonus to attack +6 and the damage to attack +8.
- Both the normal path at `0x080B8A08` and the forced use at `0x080B8A46` start the action, shift the hand
  and clear **both** halfwords, even for a chip without damage. The plus action itself writes its bonus
  when its spawner runs afterwards. Thus a second plus chip consumes the first pending bonus and supplies
  its own. A PA ingredient never runs its own action.
