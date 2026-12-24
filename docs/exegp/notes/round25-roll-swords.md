# A89J round 25 — Roll, Muramasa and Barrier

Verified 2026-12-24 on Japanese A89J in mGBA. Field 0, Roll (201)
against 200, R/L empty. All observations below use the original HP,
defense, speed and accuracy records, with no edits during the fight.

## Damage before and after recovery

[Chip 37](round22-muramasa.md) uses Roll's own 400 HP maximum and her
HP **when the sword acts**. A [Roll attack](round22-roll.md) that hits
Barrier still recovers up to 50 HP. This can lower the next sword's
damage. Faster attacks before that sword can raise it again.

Use seed E2EA with Roll on the left. Give her 37 in slots 1 and 2
and 145 in slots 3, 4 and 5. Put chip 3 in right slot 1 and 145 in
right slot 3. Leave other slots empty. Frames are counted after runFrame.

| Frame | Action | Roll HP | 200 HP | Word after | Draws |
|---:|---|---:|---:|---|---:|
| 2807 | Chip 3 hits Roll | 280 | 500 | CEB8 | 2 |
| 3138 | First 37 hits 200 and its slot 1 (150 → 30) | 280 | 380 | E33D | 3 |
| 3758 | Right 145 wins the speed tie | 280 | 380 | E82D | 2 |
| 4192 | Left 145 | 280 | 380 | C54C | 1 |
| 4626 | Left shield blocks 200 | 280 | 380 | 22A9 | 3 |
| 5246 | Right shield blocks Roll, who recovers 50 | 330 | 380 | 387C | 4 |
| 5990 | Restore | 330 | 380 | 50DE | 1 |
| 5991 | Paths 1/4/7 and 2/5/9 | 330 | 380 | AFB1 | 8 |
| 6279 | Same slot 1 sword now deals 70 | 330 | 310 | 691C | 3 |

At 5246 the accuracy roll is 7, within Roll's cutoff of 90. There is
no damage and no separate unused-shield expiry. The HP gain and word
advance occur in the same frame.

Two controls at E2EA separate shield effects, healing and new damage.

* Remove the right 145. Roll heals 280 → 330 and damages 200 for 50 at
  4812 (19BB). The next sword still deals 70 at 5597 (5932).
* Swap sides in that control. The HP pair is again 330/330 at 4812.
  Only the left path contains slot 1 on turn two. Chip 3 acts at 5566
  (8F0F → AFB1), taking Roll down to 210. Her slot 2 sword at 5928
  (AFB1 → 691C) takes 200 from 330 to 140. This gives 190 damage with
  exactly the same incoming and outgoing words as the 70-damage hit at
  6279 above.

For a full-health control keep the left Roll grid, use seed 0145 and
give 200 only chip 4 in slot 1. Roll recovers 370 → 400 at 4843.
At 5597 her slot 2 sword deals 10. Substituting chip 7 gives 330 → 380
at 4874 and 20 damage at 5659. Both swords use 7673 → 232E in three draws.

## Sword accuracy against shields

Each row uses just one occupied slot on each side, slot 1. Roll stays on
the left. Put the named sword on the attacking side and 145 on the other.
Each pair of hex seeds yields the exact cutoff followed by one over it.
The two columns use defenses 89 and 95 respectively.

| Sword | Roll attacks, cutoff | Seeds | 200 attacks, cutoff | Seeds |
|---|---:|---|---:|---|
| 36 | 81 | 0145 / 0091 | 75 | 002E / 00FA |
| 37 | 72 | 0008 / 0352 | 66 | 00DE / 002C |
| 38 branch 0 | 76 | 095C / 04EF | 70 | 000C / 01C5 |
| 38 branch 1 | 83 | 05A2 / 053E | 77 | 0435 / 07B8 |
| 38 branch 2 | 83 | 0151 / 0226 | 77 | 02EC / 074C |
| 38 branch 3 | 85 | 07A8 / 0EEA | 79 | 1489 / 053A |

In all 24 runs, 145 acts at 2807. The sword spends SP at 3230 without
HP changes. Both outcomes use two draws for 36/37 or three for 38,
including the [branch selection](round22-variable.md) on draw two.
The next action starts at 3851 for absorption or 3665 for a miss.

With 37 on the left, the 0008 and 0352 rolls are 72 and 73. In both
runs 200 hits Roll for 50, then she recovers 350 → 400. At 0008 she
deals 50 at 4440 (1D1F, roll 31). At 0352 the remaining shield absorbs
her attack at 4254 (A2B3, roll 72). Both rolls pass accuracy. Shield
consumption is inferred from the follow-up, as in [round 24](round24-sword-barrier.md).

## Reproduction

Use the image and disposable save identified in
[round 22](round22-variable.md#1-reproduction). Follow the
[round 20 procedure](round20-navis.md) with
`scripts/exegp_round20_navis.py`. Call `opening` with the seed above,
then `install` at frame 2419 with the two `side` records and `capture`
with limit 55001. Pulse A at 2420 + 31k. Read the word at 0x020070F8,
left and right Navi HP at 0x0200B832 and 0x0200B8C2, and slot HP at
the corresponding HP address plus 12 times the slot number.
These observations cover ordinary slots on field 0 only.
