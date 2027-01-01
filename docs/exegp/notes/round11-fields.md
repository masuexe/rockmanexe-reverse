# A89J — changing fields and the hole check

The field byte is at 0x0200B82D. A field program changes it on the
frame the program spends its SP. The program takes one ordinary draw,
plus one if it wins a tied comparison. No accuracy or target draw is
needed. This includes a setter for the current value. The later setter
wins when both sides change the field in a pair.

| Chip | Record +8 | Field after attempt | Meaning |
|---|---|---:|---|
| 184 | 00E1 | 1 | Lava |
| 185 | 00E2 | 2 | Ice |
| 186 | 00E3 | 3 | Grass |
| 187 | 00E4 | 4 | Aluminum |
| 188 | 00E6 | 6 | Poison |
| 189 | 00E5 | 5 | Holes |
| 190 | 00E0 | 0 | Normal |

All seven have 10 HP, 60 SP and zero AP in the catalog. The field
number matches the low nibble of the effect word. The last two hazards
are reversed relative to ID order. Field stores in this path include
0x0802C39E, 0x0802C3D6, 0x0802C40C, 0x0802C43C and 0x0802C470.
The [R10 changes](round10-stage.md) also apply, including chip 30
clearing lava on a miss.

## Why chip 31 stops on field 5

The ordinary draw and any initiative draw have already happened by the
time 0x0802989C checks for field 5. At 0x080298AC the game passes the
acting record's +8 halfword to 0x0803F6B8. A positive result takes the
blocked path under the tested conditions. The actor spends SP. HP and
field stay fixed. Neither the accuracy function 0x0802F2A8 nor the
random path target draw runs. A failed accuracy roll can also leave
HP unchanged, but would consume a different number of draws.

| Effect word (hex) | Catalog program IDs blocked in the ordinary setup |
|---|---|
| 0031 | 23–25, 177–179 |
| 1030, 2030, 4030 | 26/29, 27/30, 28/31 respectively |
| 0032, 0033, 0034 | 36, 37, 38 respectively |
| 0040 | 40–42 |
| 0805 | 46, 84–86 |
| 2800 | 47 |
| 0011 | 55–57 |
| 1022 | 62 |
| 0821 | 81–82 |
| 1040, 3030 | 172, 175 respectively |

**Counterexample to an element check.** On frame 2807 with live word
zero, field 5 and only the player eligible, electric 31 (4030) is
blocked. Electric 68 (4010) deals 60. Swapping only their +8 words
in separate trials lets 31 deal 90 and blocks 68. The return value
observed at 0x080298B0 follows the word. The 31 catalog IDs above
were tested for blocking only. Normal attack effects remain unverified
for most of them.

## Scope

The [R11 trials](../ROUND11-ACCEPTANCE.md) cover ordinary selected
programs. A special comparison involving 0x00D4 at 0x080298BC has
not been resolved. No claim is made for active special effects or for
Navi actions. In particular, poison's lack of immediate damage on
the setter frame says nothing about later phase damage. The field
checks at 0x0802F694 and following, including the field-6 branch at
0x0802F812, need separate timing and KO tests. Stop after the three
selected pairs. No field tick is included here.

## Sword failure on holes

Verified 2027-01-01 in mGBA on A89J. Use the opening in
`scripts/exegp_round17_capture.py` with seed 0x3F52. At frame 2419
install Navi 200 on each side, nine copies of chip 177 on the left,
nine copies of chip 1 with SP set to 1 on the right, and R/L 4/9
on both sides. Change only 0x0200B82D between trials. This isolates
the field check without reloading the background. Press B on frame
2420 (+0) and release for the remaining frames. The left route is
1, 4, 8. Slot 1 spends 140 SP at +270 in both trials.

| Field | Target HP at +270 | Attacker and sound sequence |
|---|---|---|
| 0 | 500 → 350 | SFX 152 at +332, body OBJ x moves from 45 to 99 by +340, SFX 129 at +351 and 118 at +405 |
| 5 | 500 → 500 | Body stays at (45, 52). SFX 108 at +333, then an overhead purple burst with an exclamation mark. No advance, slash or shield. |

The mark is one 32×32 OBJ in palette bank 2 at (76, 22), or
(133, 22) with the decks and SP adjustment reversed. It is visible
for 30 frames, +335 through +364 inclusive. The large pose (OBJ tile
256) appears at +335–336 and +339–340. The small pose (tile 384)
appears at +337–338 and stays from +341 through +364. The OBJ is gone
at +365. Sound IDs come from matching the active player header in
the player table at 0x08160604 to the song table at 0x08160658.

The two poses share a graphics record in category 2, sub-ID 26
(also indexed under category 8). Script 0 plays poses 0, 1, 0, 1
for two frames each. The final pose stays on screen beyond the
eight scripted frames. On A89J, the four 128-byte rows per pose in
OBJ VRAM, spaced 1024 bytes apart, match the contiguous source data
at 0x083D6424 and 0x083D6624. Visible palette entries match 0x083D6824.

| ROM | Script 0 | Pose table | Graphics record |
|---|---|---|---|
| A89J | 0x083B97B8 | 0x083BC73C | 0x083D6410 |
| A89E | 0x083A8E58 | 0x083ABDDC | 0x083C5A58 |

A89E has matching script, tiles and palette. Frame timing was tested
only on A89J. Chips 23 and 179 also produced the mark and SFX 108.
Putting AirShoes (125) in slot 4 with 1 SP did not help the first
sword. With 125 in slot 1 at catalog SP and 177 in slot 4, AirShoes
activated at +270, then the sword reduced HP from 500 to 350 at +672
on field 5. SFX 152 and 129 followed at +753 and +772.
