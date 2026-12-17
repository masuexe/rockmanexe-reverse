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

## Pending bonus over the navi

Verified by static inspection of BR4J on 2026-12-17. HUD bit 27 uses update entry
`0x080151E4` and draw entry `0x08015938`. This is separate from the chip name announcement.

- `0x08015834` reads the local side's operation-state halfwords. A nonzero +0x36 selects
  アタック at `0x08770080`. Otherwise a nonzero +0x38 selects ナビ at `0x087700E0`.
  The amount tiles start at `0x08770140 + 0x60 * (amount / 10 - 1)`. Each row contains three
  8×8 tiles followed by a blank tile from `0x08601738`.
- `0x08016570` skips drawing unless the next entry of the local confirmed hand is 0xFFFF
  and at least one bonus is pending. The three selectable chips are a separate list.
  The draw routine uses the projected local actor position and returns if projection fails.
  `0x080165F4` adds the signed byte pair at `0x08016620 + 2 * NaviStats[0x23]`,
  (−8, −55) for RockMan. Two 32×8 objects at that point and eight pixels below use
  OBJ tiles 0x2D4 and 0x2D8, palette 12, bucket 2. The draw test has no label timer.
