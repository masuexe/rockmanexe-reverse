# A89J round 26 — Roll against ProtoMan

Verified on 2026-12-24 with Japanese A89J in mGBA, field 0, empty R/L.
Navi 201 (Roll) starts at 400 HP and Navi 203 (ProtoMan) at 550 HP.
The following examples put Roll on the left. The empty-grid, shield
and three-position experiments also ran with the sides swapped.

## Two natural accuracy boundaries

ProtoMan has 40 SP and acts before Roll (20 SP). For each Navi the fourth
draw of its action gives a roll of `word % 99 + 1`. Against Roll, ProtoMan
hits through 93 (100 + 88 − 95). Roll hits through 86 (100 + 79 − 93).
An unblocked ProtoMan hit costs a fifth draw even on an empty grid.
His miss uses four. Roll uses four in all four openings below.

Both grids are empty. ProtoMan acts at 2807. Roll acts at 3324 after a hit
or at 3230 after a miss. Words are hexadecimal, rolls and HP decimal.

| Seed | Rolls 203 / 201 | Before 203 | After 203 | After 201 | Final turn-one HP 201 / 203 |
|---|---|---|---|---|---|
| 199E | 93 / 86 | 5BCD | BF78 | 0DDE | 390 / 500 |
| 2E82 | 94 / 86 | 7EA5 | CA9E | E3B9 | 400 / 500 |
| 5997 | 93 / 87 | CB91 | DF3A | B04B | 390 / 550 |
| 01F0 | 94 / 87 | 8D0F | FC81 | FAEE | 400 / 550 |

At 5997 Roll takes 60 and her missed attack restores 50. At 2E82 her
attack hits but cannot take her above 400. This extends the
[Roll recovery measurements](round22-roll.md) to defense 93.

## Targeting spent and empty slots

Put chip 7 in Roll's slots 1, 3 and 6. Leave ProtoMan's grid empty.
Both paths are 1/3/6. All three chips have spent their SP by 3851.
At 4378 ProtoMan takes Roll from 400 to 340 and one chip from 150 to 90.
In the second series remove just the slot in the first column and use
the alternate seed. The two remaining chips act and ProtoMan attacks
at 3851. Roll still loses 60, neither chip loses HP and there is no redraw.

| Slot | Occupied seed | Word in → out | Empty seed | Word in → out |
|---|---|---|---|---|
| 1 | 0081 | 3020 → 7A3D | 006D | 1238 → EC3A |
| 3 | 006D | FC1E → 0661 | 0077 | 0009 → AD38 |
| 6 | 01AB | 9F3B → 7FF4 | 008F | D680 → C8B1 |

All six actions use five draws. The final word modulo three indexes the
original path, as in [round 21](round21-navis.md). For the empty cases
the index is inferred from the draw sequence.

## Shields and swords

Give Roll 145 in slots 1 and 2. Against an empty ProtoMan grid, 4F66
(roll 93) and 5942 (94) both leave Roll at 400 with four draws by
ProtoMan. At 4F66 the shield absorbs the hit. At 5942 the shield
survives the miss and expires at 4130 (E3B9 → 8136). SP restoration
follows separately at 4142 with zero draws. Giving both Navis 145 in
slots 1 and 2 at 62D3 produces two misses (94 and 87) and just one
expiry draw at 4657 (B0AE → 4A37), before restoration at 4680.

For a sword control, put only 145 in Roll's slot 1 and only 37 in
ProtoMan's slot 1. Roll arms the shield at 2807. Muramasa acts at
3230 with two draws, spending 10 SP without changing HP in both runs.

* **00DE** gives 7190 (roll 66). The sword consumes the shield.
  ProtoMan hits at 3851 (five draws to 2797). Roll misses at 4378
  (F58B, roll 94) and heals 340 → 390. ProtoMan stays at 550.
* **002C** gives EBC5 (roll 67). The sword misses. The shield absorbs
  ProtoMan's attack at 3665 (four draws to ECBF). Roll hits at 4285
  (671C, roll 63) and finishes the turn at 400 against 500.

As in [round 24](round24-sword-barrier.md), shield use is inferred
from follow-up damage, draws and expiry events.

## Reproduction

Use the image and disposable save identified in
[round 22](round22-variable.md#1-reproduction). Follow the
[round 20 opening](round20-navis.md) in `scripts/exegp_round20_navis.py`.
Call `opening` with the listed seed and `install` with both full `side`
records at 2419. Leave unspecified slots empty. Use `capture` with limit
55001, pulsing A at 2420 + 31k. Frame numbers refer to the counter after
runFrame. Track the word at 0x020070F8 and the two Navi HP halfwords
at 0x0200B832 and 0x0200B8C2. Slot HP is at the same address plus 12
times its slot number. There are no edits after installation.
