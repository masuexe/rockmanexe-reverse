# Round 35 — ProtoMan vs elemental Navis

The battle observations below use Japanese A89J in mGBA, field 0,
empty R/L sockets and both orientations. Examples put ProtoMan (203)
on the left. Seeds and generator words are hexadecimal. The
[regional check](#regional-check) covers two routines in A89J and A89E.

## Initiative and targeting

All four elemental Navis act first, including FireMan at the same
40 SP as ProtoMan and WoodMan at 10 SP. Each checks accuracy on
draw four. ProtoMan has 88 accuracy and 93 defense. Only IceMan
has enough defense to make him check accuracy. The table excludes
the extra draw when the left side wins by KO.

| Opponent | Opponent hit limit | Last hit / first miss seeds, empty grids | ProtoMan hit limit | Target draw on an unblocked hit |
|---|---|---|---|---|
| IceMan (208) | 92 | 0085 / 003C | 92 | 5 |
| FireMan (209) | 91 | 003A / 0085 | 111 | 4 |
| ElecMan (210) | 89 | 00CC / 001F | 100 | 4 |
| WoodMan (211) | 89 | 00CC / 001F | 115 | 4 |

With both grids empty at E2EA the first attack ends at E533 in all
four runs. ProtoMan replies for 60 damage, finishing at 609E against
IceMan and C54C against the other three. ElecMan's defense of 88
puts the limit exactly at 100. The fourth draw selects the target
even when all three positions are empty.

Against IceMan, ProtoMan rolls 92 at 00A4 and hits (5F63 → 5EB7 in
five draws). At 00A2 he rolls 93 and misses (3109 → 51F5 in four).
Put Barrier (145) in IceMan's slots 1 and 2. At 0046 the shield
absorbs roll 92 (05DB → E3BF). At 0003 roll 93 misses and leaves
the shield active (4F81 → 98BA). Both replies take four draws.
Against the other three Navis, a blocked attack takes three.

## Same input, different slots

Leave ProtoMan's grid empty. Put chip 7 in slots 1, 3 and 6 on the
right. At 006D both paths are 1/3/6 and all three chips have acted.
ProtoMan starts at EC3A in both runs. Against IceMan the fourth
draw 6D66 checks accuracy and the fifth E2E6 picks slot 1. Against
ElecMan the fourth draw 6D66 already picks slot 3. Each selected
chip drops from 150 to 90 HP. The [path index](round21-navis.md)
is the target word modulo three.

For each empty case remove just the indicated chip and use the
alternate seed. ProtoMan still deals 60 to the Navi. Both remaining
chips keep 150 HP. The empty target follows from the draw sequence
and the absence of a chip hit.

| Slot | IceMan occupied / empty seeds | ElecMan occupied / empty seeds |
|---|---|---|
| 1 | 006D / 0081 | 0081 / 006D |
| 3 | 0077 / 006D | 006D / 0099 |
| 6 | 0081 / 006F | 01BB / 0081 |

For the shield and sword example put Barrier in slot 1 and Variable
Sword (38) in slot 3 on both sides. At E2EA both swords consume
the opposing shields. At frame 4905 ElecMan hits ProtoMan for 20
and takes the spent chips to 100 and 140 HP (FAA6 → 8B44). At
5524 ProtoMan takes ElecMan to 390 and only the spent Barrier
to 60 HP (8B44 → 9CE7).

The 272 distinct opening runs produced 9,935 events, 228 KOs and
44 decisions (6 on destroyed chips, 30 on HP lost and 8 by lottery).
For each unblocked ProtoMan hit the check tracked the chosen position
on the original path and the chip HP before and after the action.
175 positions held a surviving chip, 31 held a destroyed chip and
1,213 were empty. The 488 blocked attacks and 45 misses skipped
the target draw.

## Regional check

Prof9's [Japanese](https://github.com/Prof9/MegaManBCC-ChipControl/blob/aca44b706abf7450691902d8cf54f26a6d34b47c/address_jp.asm#L70-L88)
and [English](https://github.com/Prof9/MegaManBCC-ChipControl/blob/aca44b706abf7450691902d8cf54f26a6d34b47c/address_en.asm#L70-L88)
labels identify the US counterparts of the two [round 6](round6-selection-rule.md)
routines. The [MMBCCDecomp function map](https://github.com/Adeelshah001/MMBCCDecomp/blob/407524b80053b76f7c0788755d251f795541678f/decompdecomp.json#L12797)
also places the US chooser at 080291EC with size 196.

| Routine | A89J | A89E | Comparison |
|---|---|---|---|
| BattleRandom16 | 0803FDC8 | 080400A8 | Identical 40 bytes including literals |
| gBattleStageArrayInit | 08028F44 | 080291EC | Identical 196 bytes after accounting for two calls |

The chooser's Thumb BL instructions at offsets 26 and 88 (hex)
both call the corresponding regional generator. Check both destinations
before comparing the remaining bytes. The displacements differ
because the two routines moved by different amounts.

To reproduce the execution check in Unicorn 2.1.4, map each local
cartridge at 08000000, EWRAM at 02000000 and IWRAM at 03000000.
Use Thumb mode, SP 03007F00 and a return sentinel. For each of
the 65,536 possible initial halfwords at 020070F8:

1. Call the generator. Compare both r0 and the stored halfword
   with the round 6 recurrence.
2. Reset the initial halfword. Call the chooser with
   (r0, r1, r2, r3) = (0200B960, 0200B830, 0200B950, 0).
   Then call it with (0200B97C, 0200B8C0, 0200B958, 0) without
   resetting the generator.
3. After each call compare the three bytes at r2 entry value + 3,
   the three pointers at r0 entry value + 12, and the updated
   halfword with the expected path, record pointers and generator
   state. Each pointer equals the incoming r1 plus 12 times the slot.

Both regions matched every seed and produced the same frequencies
for all 64 path pairs. At E2EA the paths are 1/3/6 and 1/3/7,
with C2A5 after six draws. This check covers automatic selection
with r3 zero. Full battle traces above are A89J only.

The [mmbccr record layout](https://github.com/drsam94/mmbccr/blob/ffe02050065f6bd51019556d515e256c6de9c360/bccdata.py#L20-L42)
also places the two accuracy-related bytes at offsets 12 and 13 of
each 16-byte record. Read at file offsets 2A1AE0 (JP) and 22740C
(US) plus 16 times the ID, ProtoMan's values are 88 and 93 in
both games. The cutoffs above use the observed rule
100 + attacker accuracy − defender defense.
