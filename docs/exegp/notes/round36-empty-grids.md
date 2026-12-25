# Round 36 — empty grids and the US time-up decision

On field 0 both Navis can finish the fight with all eleven chip slots
empty on both sides. This includes MegaMan against himself. The
absence of program actions leaves the Navi phase, turn recovery and
selection intact.

## A89J battle traces

Use IDs 200, 201, 203, 208, 209, 210, 211 and 239 in both positions,
including mirrors. At the pre-selection word E2EA the 64 ordered
pairs produced 2,176 records in mGBA. There were 48 KOs, 14 decisions
on HP lost and two lotteries. The matrix combines 29 earlier traces
with 35 new ones. Selected endings follow, with HP in left/right order.

| Left | Right | Turn | HP | Final word | Outcome |
|---|---|---:|---|---|---|
| MegaMan | MegaMan | 10 | 50 / 0 | CF83 | Left by KO |
| MegaMan | Normal Navi | 10 | 290 / 0 | 02A1 | Left by KO |
| WoodMan | ElecMan | 4 | 540 / 0 | 3C7F | Left by KO |
| FireMan | ElecMan | 10 | 300 / 30 | 02A1 | Left lost 200 HP, right lost 420 |
| Roll | Roll | 10 | 350 / 350 | 65F5 | Right by lottery |

WoodMan acts before ElecMan despite their speeds of 10 and 160.
The elemental advantage also raises 80 damage to 130 on a hit.
In the MegaMan mirror the first attack takes four draws including
the tie and leaves 500 / 450 HP at E533. The reply takes three,
leaving 450 / 450 at E82D. Both skip the accuracy draw. After
nine turns both are at 50 HP. The first hit of turn ten ends
the fight at step 37, before any time-up decision.

The tie is resolved again each turn. The second draw of the Navi
phase selects the first actor, even for left and odd for right.
Four more MegaMan mirrors cover the possible opening and final orders.

| Seed | First on turn 1 | First on turn 10 | Final HP | Final word |
|---|---|---|---|---|
| 0002 | Left | Left | 50 / 0 | 5760 |
| 0007 | Left | Right | 0 / 50 | BB89 |
| 0001 | Right | Left | 50 / 0 | 5E98 |
| 0003 | Right | Right | 0 / 50 | 4DDF |

Another 88 traces cover MegaMan against 208–211 and 239, plus
each distinct pair among 208–211. For each of these eleven pairs,
swap sides and probe both actors. Use the fourth draw of the
actor's first action to test the hit cutoff (100 + accuracy − defense)
and one above it. For cutoffs of 100 or more, choose seeds where
the hypothetical fourth roll would be 1 and 99. The action ends
after three draws in both cases. Together the 35 matrix additions,
four mirrors and 88 probes give 127 new traces and 3,892 records.

## Verifying BattleTimeUpDecision in A89E

The [round 23 decision](round23-decision.md) starts at 0802E7BC in A89J.
The regional labels in Prof9's [JP](https://github.com/Prof9/MegaManBCC-ChipControl/blob/aca44b706abf7450691902d8cf54f26a6d34b47c/address_jp.asm#L70-L88)
and [US](https://github.com/Prof9/MegaManBCC-ChipControl/blob/aca44b706abf7450691902d8cf54f26a6d34b47c/address_en.asm#L70-L88)
files suggest a local shift of 0x2A8. The [MMBCCDecomp map](https://github.com/Adeelshah001/MMBCCDecomp/blob/407524b80053b76f7c0788755d251f795541678f/decompdecomp.json#L12959)
lists a 442-byte function at 0802EA64. Comparing the two local
images confirmed that all bytes match outside nine Thumb BL calls.
Check each call destination before excluding the displacements.

| Calls | JP target | US target |
|---:|---|---|
| 6 | 0802D4F8 | 0802D7A0 |
| 2 | 080242B8 | 08024554 |
| 1 | 0803FDC8 | 080400A8 |

The final row is the [round 35 generator](round35-blues-elemental.md).
All eight 16-byte Navi records at file offset 2A1AE0 (JP) or
22740C (US) plus 16 times the ID also match.

To reproduce the function test in Unicorn, map each unmodified ROM
at 08000000, EWRAM at 02000000 and IWRAM at 03000000. Call the
regional entry in Thumb mode with SP 03007F00, LR set to a return
sentinel and r0 set to 0200B810. Run all callees directly.
Clear 0x400 bytes at r0 before each case. The two slot-zero records
start at offsets 0x20 and 0xB0. Set ID at +0 and current HP at +2
in each 12-byte record. For every ordered pair run these 30 cases.

- Set HP lost to (0, 0), (100, 100), (99, 100) and (101, 100).
  Try each with the generator halfword at 020070F8 set to 0001
  and 0101. The smaller loss wins with reason 2 and no draw.
  Equal losses use one draw and reason 3.
- With word 0001, set one chip to ID 1 and zero HP in each of
  slots 1–11 in turn, on each side separately. Give that side
  zero HP loss and the other side 100. The side without the
  destroyed chip wins with reason 1 and no draw, including R/L.

All 1,920 tests per region matched the expected packed result in r0
and final generator word, including all six verdicts 11, 21, 12, 22,
13 and 23 (hex). The US check covers the decision routine in isolation.
The full battle traces above were captured on A89J.
