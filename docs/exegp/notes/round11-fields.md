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
