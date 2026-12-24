# A89J round 34 — Roll vs elemental Navis

These mGBA observations use the Japanese A89J game on field 0 with
both R/L sockets empty. The four opponents of Roll (201) are IceMan
(208), FireMan (209), ElecMan (210) and WoodMan (211). Each opening
ran in both orientations. The tables put Roll on the left. Seeds, RNG
words and result bytes use hexadecimal.

## Order and accuracy

In the Navi phase all four opponents act before Roll, even WoodMan
with 10 SP against Roll's 20. Each uses four draws. The fourth gives
a roll of `word % 99 + 1`. A hit deals base AP. Roll deals 50 on
an unblocked hit and recovers up to 50, capped at 400 HP, even after
a miss, a blocked attack or a KO.

[Round 28](round28-normal-navi.md) showed Roll skipping the accuracy
draw against defense 75. Here she spends three draws against defense
77 and 73, and four against 96 and 88. The limits below are
100 + accuracy − defense. Draw counts exclude the left victory draw.

| Opponent | Limit against Roll | Last hit / first miss seeds | Roll's limit | Roll's last hit / first miss seeds |
|---|---|---|---|---|
| IceMan | 90 | 001F / 00D7 | 83 | 0062 / 0006 |
| FireMan | 89 | 00CC / 001F | 102 | skipped |
| ElecMan | 87 | 0010 / 0021 | 91 | 0046 / 00A4 |
| WoodMan | 87 | 0010 / 0021 | 106 | skipped |

Leave both grids empty. In the third column Roll hits in both runs.
In the last column the opponent hits in both. At 0037 and 0033
against FireMan or WoodMan the unused fourth draw would give rolls
1 and 99 respectively. The actual reply ends after three draws.

## Empty grids at E2EA

Selection ends at frame 2496 with B957. The opponent hits at frame
2807, leaving E533. Roll replies at 3138 (3324 against ElecMan).
HP pairs below list Roll first.

| Opponent | Roll HP before → after reply | Reply word | Last turn | Last frame | Final HP | Final word |
|---|---|---|---|---|---|---|
| IceMan | 340 → 390 | C54C | 10 | 13275 | 360 / 0 | 6994 |
| FireMan | 340 → 390 | E82D | 10 | 13275 | 350 / 0 | 02A1 |
| ElecMan | 380 → 400 | C54C | 9 | 13399 | 400 / 0 | 6408 |
| WoodMan | 320 → 370 | E82D | 10 | 13863 | 250 / 100 | 02A1 |

Against IceMan the last action changes Roll from 310 to 360 HP and
IceMan from 50 to 0 in the same frame. Against WoodMan both survive.
Roll has lost 150 HP and WoodMan 500. The [decision](round23-decision.md)
returns 12 for Roll on the left and 22 for Roll on the right, with
the same final word in both orientations.

## Recovery behind Barrier

Give the opponent Barrier (145) in slots 1 and 2 and leave every
other slot empty. Only one of those slots enters the opening path.
At 000A against IceMan, Roll's reply rolls 83 and consumes the
shield. At 0009 she rolls 84 and the shield survives the attack.
Both replies restore 340 → 390 HP. Against ElecMan use 0014 and
0046 for rolls 91 and 92. Both restore just 20 HP, from 380 to 400.

## Swords

Place the sword in slot 1 on one side and Barrier in slot 1 on
the other, leaving all other slots empty. The selected seeds make
both paths start at 1.
The shield activates at 2807. The sword at 3230 changes no HP on
either side of its accuracy cutoff. The subsequent Navi attack
reveals whether the sword consumed the shield.

Against Roll, swords 36 and 37 hit through 75 and 66 respectively.
The four branches of 38 hit through 70, 77, 77 and 79. Against
WoodMan, branch 3 has limit 101 and skips the accuracy draw.
The [round 30 sword rules](round30-elemental-swords.md) apply in
either direction.

For example, give Roll sword 36 and IceMan Barrier. At 0756 the
sword rolls 74 and consumes the shield. Roll's reply at 4192
leaves HP at 390 / 450 (4142). At 002E the sword rolls 75 and
misses. The shield blocks the reply at 4006, leaving HP at
390 / 500 (B98C). IceMan deals 60 and Roll heals 50 in each run.

For a two-shield example put 145 in slot 1 and 38 in slot 3 on
both sides. At E2EA with Roll on the left and IceMan on the right,
Roll arms her shield first (2807) and IceMan follows (3230).
IceMan's sword acts first (3665), then Roll's (4285). Both shields
are gone when IceMan attacks at 4905, taking Roll to 340. At 5246
Roll restores 50 HP and takes IceMan to 450 (8B44 → 9CE7).

## Verification

The 440 distinct openings produced 19,527 event records.
There were 233 KOs and 207 decisions (4 on destroyed chips,
161 on HP lost and 42 by lottery). Both orientations
used separate runs with the same pre-selection word. The 192
sword-versus-Barrier openings cover each sword and all four branches of
Variable Sword on either grid. The other 248 openings include empty
grids, shields on either or both sides, spent chips and mixed attacks.
