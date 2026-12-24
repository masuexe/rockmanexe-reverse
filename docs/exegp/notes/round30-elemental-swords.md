# A89J round 30 — Swords in MegaMan vs elemental Navi battles

Verified on 2026-12-24 in mGBA with Japanese A89J, field 0 and empty
R/L slots. The four opponents are IceMan (208), FireMan (209),
ElecMan (210) and WoodMan (211). Seeds and RNG words are hexadecimal.

## Sword accuracy against Barrier

Place the sword in slot 1 of one grid and Barrier (145) in slot 1
of the other. Each column names the defender. MegaMan (200) wields
the sword against the four elemental Navis. All four wield it against
200 using the same seeds. Each opening was also tested with sides swapped.

Each cell gives the seed for the exact hit limit followed by the seed
for one roll higher. The last three entries for WoodMan are exceptions
described below. Compute the limit as `100 + accuracy − defense`.
Chip 36 has accuracy 70 and Muramasa (37) has 61. The second draw of
[Variable Sword (38)](round22-variable.md) modulo four selects the branch.

| Sword | 200 (DEF 89) | 208 (96) | 209 (77) | 210 (88) | 211 (73) |
|---|---|---|---|---|---|
| 36 | 0145 / 0091 | 00EE / 002E | 0A76 / 006D | 0091 / 0153 | 01C5 / 0026 |
| 37 | 0008 / 0352 | 0157 / 00DE | 009F / 021E | 0352 / 00EE | 0169 / 009D |
| 38 branch 0 (65) | 095C / 04EF | 04D5 / 000C | 02F4 / 046E | 04EF / 01A5 | 0085 / 05B4 |
| 38 branch 1 (72) | 05A2 / 053E | 008D / 0435 | 0607 / 0C09 | 053E / 0544 | 0BC6 / 0DAD |
| 38 branch 2 (72) | 0151 / 0226 | 00FC / 02EC | 0884 / 0833 | 0226 / 0275 | 0817 / 09C0 |
| 38 branch 3 (74) | 07A8 / 0EEA | 0425 / 1489 | 0E12 / 1905 | 0EEA / 0010 | 0C1D / 0014 |

Barrier activates at frame 2807 and the sword acts at 3230. Neither
a miss nor absorption damages the defender or draws a target. In these
openings the sword user's subsequent Navi attack lands if the sword
spent the shield. A missed sword leaves the shield to block that attack.

## WoodMan and the accuracy draw

The four limits against WoodMan are 92, 99, 99 and 101. Branches 1
and 2 take the accuracy draw even at limit 99, as in the
[Normal Navi control](round29-normal-swords.md). Both 98 and 99 hit.
Branch 3 ends at draw two against Barrier. The next words at seeds
0C1D and 0014 would give 1 and 99 respectively if used for accuracy.

To locate the target draw, give 200 only chip 38 in slot 6 and 211
chip 4 in slots 1, 3 and 6. Both select 1/3/6. The three chips have
already acted when the sword strikes at 4440. Each is still a target.
The final word modulo three indexes the original path from zero.
Draws three and four select different slots in all four openings.
The selected chip drops from 40 to zero HP.

| Seed | Branch | Damage | Draws | Word in → out | Slot | HP 200 / 211 |
|---|---|---|---|---|---|---|
| 026D | 0 | 70 | 4 | 5BF2 → E3B4 | 6 | 410 / 530 |
| 006D | 1 | 80 | 4 | FC1E → EC3A | 1 | 410 / 520 |
| 0099 | 2 | 90 | 4 | 7916 → 1E68 | 6 | 410 / 510 |
| 008F | 3 | 180 | 3 | 64F4 → 2F94 | 1 | 410 / 420 |

## Follow-up attacks

All 304 openings put the elemental Navi first in the first Navi phase,
even WoodMan with SP 10 against MegaMan's 30. In the Barrier table the
elemental attack consumes four draws and the charge shot consumes three.
The hits deal base damage, consistent with [round 18](round18-navi-combat.md).

With MegaMan on the left using 38 against WoodMan's 145, seed 05B4
rolls 93 on branch 0. The sword leaves word 3491 and the shield
absorbs the charge shot at 4006. WoodMan retains 600 HP. At 0014,
branch 3 spends the shield in two draws (6E2B → 766F). WoodMan acts
at 3851. The charge shot at 4192 takes WoodMan to 550 HP and the
spent Barrier chip from 120 to 70.

With MegaMan on the left using 145 and ElecMan on the right using 36,
both of ElecMan's follow-up attacks pass accuracy. The shield protects
both the Navi and its own spent chip if the sword misses.

| Seed | Sword roll | ElecMan frame | Word in → out | MegaMan HP | Chip 145 HP |
|---|---|---|---|---|---|
| 0145 | 81 | 3851 | 7FEE → BDDA | 480 | 100 |
| 0091 | 82 | 3665 | 927F → 2B0E | 500 | 120 |

## Spent slots and gaps

Give 200 only chip 36 in slot 6 against 208 with chip 4 in slots 1,
3 and 6. At seed 006D both select 1/3/6. At frame 4440 the sword
uses three draws (FC1E → B168), hits the spent chip in slot 6 for
30 (40 → 10) and leaves IceMan at 470 HP. Empty the middle slot
and use seed 014B. The same paths now give a sword hit at frame 3882
(476C → B83C). Draw three picks slot 3. IceMan still falls to 470 HP
and neither remaining chip takes damage.

## Reproduction

Use the [round 22 image and disposable save](round22-variable.md#1-reproduction)
and `scripts/exegp_round20_navis.py`. Call `opening` with the listed seed
and `install` both complete `side` records at frame 2419. Leave unspecified
slots empty. Run `capture` to KO or decision with limit 55001 and A pulses
at 2420 + 31k. Make no state edits after installation. Frames count
completed runFrame calls. Watch the word at 0x020070F8, result byte at
0x0200B814 and Navi HP at 0x0200B832 and 0x0200B8C2. Add 12 times the
slot number to the corresponding Navi HP address for program HP.
