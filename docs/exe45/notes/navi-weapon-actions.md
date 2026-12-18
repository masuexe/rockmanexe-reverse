# Controller-3 weapon actions (BR4J)

Checked 2026-12-18. The table at `0x080B4550` is a table of Thumb pointers
indexed by action, separate from the [command tables](controller3-navis.md)
that prepare the attack block. Entry 7 is `0x080B48BD`, entry 8 is
`0x080B49FB`. The phases below use the block at [actor+0x58]+0x70.
The initial timers here run **after** the command charge gate.

| Action | Handler | Observed phase behavior |
|---|---|---|
| 0x2D | 0x080B8F16 | Animation 7, countdown 10 with a positive branch. The launch phase starts a 6-count timer and loads a height of 36. |
| 0x44 | 0x080B99B2 | Animation 10. Start at 40, invoke 0x08097EB8 and 0x08094B72 at 20 on the square ahead. The latter uses 0x04050601 and r7 of 1 or 3 depending on flag 0x1E30. |
| 0x46 | 0x080B9B5E | Animation 7. Start at 16, decrement through zero, then set the repetition count to 5. Each iteration starts at 10, checks for 7 before decrement, continues through zero and then decrements the repetition count. A nonzero variant calls 0x080AA5F6. |
| 0x4B | 0x080BAE54 | Animation 15 during the countdown from block+0x10, then animation 10 for the flame. The argument word is 0x00F03C05, or 0x00F03C03 when the flag is clear and actor+0x0F is zero. |
| 0x8B | 0x080BEE34 | Animation 16. The timer starts at 4 and decrements through zero. 0x080BEE86 looks up the target at launch, then the recovery timer is 16. |
| 0x8D | 0x080C0BB4 | Animation 17, repetition count 8 in block+0x20. Two calls to 0x080A2498 per iteration, 8 ticks apart between iterations. The recovery reads block+0x18. |

The buster gauge table at `0x0802397C` is 2 for navi 0 and 1 for all
other playable indices. MetalMan's separate routine uses 1 directly.
