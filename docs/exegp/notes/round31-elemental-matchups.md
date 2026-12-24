# A89J round 31 — Swords between elemental Navis

Verified on 2026-12-24 in mGBA with Japanese A89J. Field 0, empty R/L.
Seeds and RNG words are hexadecimal. All six pairs of distinct Navis
among IceMan (208), FireMan (209), ElecMan (210) and WoodMan (211)
were tested in both orientations.

## A sword against Barrier, followed by a Navi attack

Put chip 36 in slot 1 of the first Navi and Barrier (145) in slot 1
of the second. The first four rows have an elemental advantage. The
last two use SP order. Barrier activates at frame 2807. The sword at
3230 takes two draws in either case, with no damage or target draw.

In each row the first seed rolls exactly the sword's hit limit and
consumes Barrier. The first Navi then deals the listed damage at frame
3851. The second seed rolls one higher. Barrier remains in place until
it blocks the same Navi attack at 3665. The two final words are those
immediately after that Navi attack with the sword on the left.

| First → second | SP | Seeds | Sword rolls | Navi damage | Navi draws | Words |
|---|---|---|---|---|---|---|
| Ice → Fire | 30 / 40 | 0B05 / 006D | 93 / 94 | 100 | 3 | 76AC / B168 |
| Fire → Wood | 40 / 10 | 01C5 / 0026 | 97 / 98 | 100 | 3 | 521C / 5A17 |
| Wood → Elec | 10 / 160 | 0091 / 0153 | 82 / 83 | 130 | 4 | 2B0E / 3DE7 |
| Elec → Ice | 160 / 30 | 0756 / 002E | 74 / 75 | 40 | 4 | 7F67 / 4C51 |
| Ice → Wood | 30 / 10 | 01C5 / 0026 | 97 / 98 | 60 | 3 | 521C / 5A17 |
| Elec → Fire | 160 / 40 | 0A76 / 006D | 93 / 94 | 20 | 3 | B7C1 / B168 |

The [round 18 weakness rule](round18-navi-combat.md#order-and-damage)
applies to the advantaged Navi's own attack. Multiply AP by 1.6 and
round up to a multiple of ten before clamping to each target's HP.
The neutral sword keeps its own damage and accuracy. Its owner does
not pass on the weakness bonus.

The 288 single-sword and Barrier openings cover each pair with either
Navi holding the sword, both orientations, and two seeds for 36, 37 and
each branch of 38. The [round 30 accuracy limits](round30-elemental-swords.md)
also hold when the wielder has the elemental advantage. With FireMan
using 38 against WoodMan at 0DAD, branch 1 rolls 99 in three draws
(DF85 → ED71). At 0014, branch 3 skips accuracy and takes two draws
(6E2B → 766F). Both spend Barrier and FireMan then deals 100. For
ElecMan using 37 against IceMan, 0157 rolls 65 and spends Barrier.
At 00DE the roll is 66 and Barrier absorbs ElecMan's attack.

## ElecMan and the three selected chips

At E2EA give left ElecMan only 36 in slot 1. Give the right Navi chip 4
in slots 1, 3, 6 and 7. The right path is 1/3/7. Against both IceMan
and FireMan, chip 36 at frame 3355 takes three draws (9762 → E533).
It deals 30 to the Navi and slot 3, leaving them at 470 and 10 HP.
All three selected chips have acted by frame 4502. ElecMan attacks at
5029 from word 1534. Slot 6 is outside the selected path.

| Defender | Draws | Word after | Navi HP | Slot HP 1 / 3 / 7 |
|---|---|---|---|---|
| IceMan | 4 | FAA6 | 430 | 0 / 0 / 0 |
| FireMan | 3 | 609E | 450 | 20 / 0 / 20 |

Against FireMan, ElecMan's accuracy 82 exceeds defense 77. This skips
the accuracy draw. With the [round 18](round18-navi-combat.md) sparse
grid on both sides (1, 7, 19, 23 in slots 1, 3, 6, 7), the same pair
at E2EA also gives ElecMan priority. At 5432, C54C → 22A9 takes three
draws. FireMan drops from 330 to 310 and the two surviving selected
chips drop from 20 and 110 to 0 and 90.

## Muramasa before WoodMan's attack

Give left WoodMan and right ElecMan chip 1 in slot 1 and Muramasa (37)
in slot 3 at E2EA. The two Cannons leave HP at 540 / 390. WoodMan's
sword at 3479 deals 60 (E533 → C54C). ElecMan's sword at 4135 uses
the new deficit of 120 (C54C → 22A9). At 4657 WoodMan acts first
despite SP 10 against 160, taking four draws to 387C and dealing 130.
HP is now 420 / 200.

## Separate ties with two shields

At E2EA give left ElecMan and right IceMan Barrier in slot 1 and
Variable Sword (38) in slot 3. The left shield acts first at 2807.
The right shield follows at 3230. The right sword wins the next tie
(3665, 7CCD → E82D), then the left sword acts (4285, E82D → FAA6).
Both shields are spent. ElecMan hits at 4905 (FAA6 → 8B44) for 40
on each of IceMan, Barrier and Variable Sword, leaving 460, 80 and
120 HP respectively.

## Reproduction

Use the [round 22 image and disposable save](round22-variable.md#1-reproduction)
and `scripts/exegp_round20_navis.py`. Call `opening` with the seed, then
`install` both full `side` records at 2419. Leave unspecified slots empty.
Run `capture` with limit 55001 and A pulses at 2420 + 31k, without further
state edits. Frames count completed runFrame calls. Observe 0x020070F8
for the RNG word, 0x0200B814 for the result and 0x0200B832 / 0x0200B8C2
for left / right Navi HP. Add 12 times the slot number to either HP
address to read that side's program HP.
