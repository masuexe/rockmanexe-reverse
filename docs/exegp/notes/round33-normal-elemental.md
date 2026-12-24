# A89J round 33 — Normal Navi vs elemental Navis

Verified on 2026-12-24 with Japanese A89J in mGBA on field 0. R/L are
empty. Seeds, RNG words and result bytes are hexadecimal. The four
opponents of Normal Navi (239) are IceMan (208), FireMan (209),
ElecMan (210) and WoodMan (211). Each opening also ran with sides
swapped.

## Empty grids

The elemental Navi acts first even when slower than Normal Navi's
50 SP. In particular WoodMan acts first with just 10 SP. Against
defense 75 the hit limits are 110, 109, 107 and 107 respectively.
All skip the accuracy draw. Each spends three draws and deals base
AP, consistent with [round 18](round18-navi-combat.md#order-and-damage).
Normal Navi uses its fourth draw to check accuracy and deals 30 on
a hit. These counts exclude the left victory draw.

At E2EA selection ends at frame 2496, word B957. The elemental attack
at 2807 leaves 7CCD. Normal Navi replies at 3169 (3355 against
ElecMan), leaving E82D with the elemental Navi on the left. All four
replies hit. These are the terminal states with the grids still empty.

| Left vs 239 | Last turn | Frame | HP left / right | Word | Finish |
|---|---|---|---|---|---|
| 208 | 9 | 11053 | 380 / 0 | BE4E | KO |
| 209 | 9 | 10960 | 350 / 0 | BE4E | KO |
| 210 | 10 | 14608 | 270 / 300 | 02A1 | 12 left on HP lost |
| 211 | 7 | 8728 | 450 / 0 | 180E | KO |

ElecMan starts at 450 and loses 180. Normal Navi starts at 500 and
loses 200. With zero destroyed chips on each side, the
[second criterion](round23-decision.md) gives ElecMan the win despite
having less HP remaining. With the sides reversed the battle ends at
14050, word 02A1, HP 300 / 270 and result 22.

## Normal Navi accuracy

The limit is 100 + 70 − defender defense. Each cell gives the seeds
for the last hit and first miss. For each protected side fill slots
1 and 2 with Barrier (145), leaving all other slots empty. In the
element-only shield case the reply either consumes the shield or
leaves it to expire. When only 239 has a shield, the elemental attack
spends it before the reply. With both sides protected, neither Navi
loses HP on the opening turn.

| Opponent | Rolls | Empty | Element only | 239 only | Both |
|---|---|---|---|---|---|
| 208 | 74 / 75 | 0079 / 0085 | 008B / 0078 | 008B / 0078 | 0030 / 0011 |
| 209 | 93 / 94 | 005E / 006B | 00A2 / 0064 | 00A2 / 0064 | 0067 / 0014 |
| 210 | 82 / 83 | 0027 / 00F7 | 0024 / 0062 | 0024 / 0062 | 00BF / 007A |
| 211 | 97 / 98 | 0058 / 001B | 000F / 0023 | 000F / 0023 | 003A / 0037 |

## Sword and shield boundaries

Place chip 36 in slot 1 on one side and Barrier in slot 1 on the
other, leaving all other slots empty. At frame 2807 the shield arms.
The sword at 3230 takes two draws whether it spends Barrier or misses.
The first seed in each cell hits exactly at the limit and the second
misses by one. In these openings both Navi attacks pass accuracy.
A missed sword leaves the shield to absorb the sword user's attack.

| Opponent | 36 held by 239 | Rolls | 36 held by opponent | Rolls |
|---|---|---|---|---|
| 208 | 04ED / 002E | 74 / 75 | 0228 / 00E6 | 95 / 96 |
| 209 | 0A7E / 006D | 93 / 94 | 0228 / 00E6 | 95 / 96 |
| 210 | 0141 / 0153 | 82 / 83 | 0228 / 00E6 | 95 / 96 |
| 211 | 01C5 / 0026 | 97 / 98 | 0228 / 00E6 | 95 / 96 |

[Variable Sword](round30-elemental-swords.md) follows the defender's
limit in both directions. The 180-damage branch against 239 has limit
99 and consumes an accuracy draw even at roll 99. The same branch
against WoodMan has limit 101 and skips accuracy. Against an active
shield the sword therefore takes three draws in the first case and
two in the second, with no draw for a target in either case.

## Two shields and two swords

At E2EA put Barrier (145) in slot 1 and Variable Sword (38) in slot 3
on both grids. Left Barrier goes first at 2807 (B957 → CEB8) and right
Barrier follows at 3230 (CEB8 → 7CCD). The right sword wins the separate
tie at 3665 (7CCD → E82D). The left sword follows at 4285 (E82D → FAA6).
Each sword consumes the opposing shield.

The elemental Navi acts at 4905 in either orientation (FAA6 → 19BB).
ElecMan reduces Normal Navi to 480 HP and the two spent chips to
100 and 140. Normal Navi's reply ends at 3A58, a roll of 87. This
misses against IceMan and ElecMan and hits FireMan and WoodMan for 30.

## Reproduction

Use the [round 22 image and disposable save](round22-variable.md#1-reproduction)
with `scripts/exegp_round20_navis.py`. Call `opening` with the seed,
then `install` both full `side` records at frame 2419. Leave unspecified
slots empty. Call `capture` with limit 55001, one-frame A pulses at
2420 + 31k and no further state edits. Frames count completed runFrame
calls. Track the word at 0x020070F8, result byte at 0x0200B814 and
Navi HP at 0x0200B832 and 0x0200B8C2. For chip HP add 12 times the
slot number to that side's Navi HP address.
