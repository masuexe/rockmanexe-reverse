# Round 37 — MegaMan mirrors with only R/L chips

Verified 2026-12-24. With both ordinary grids empty, a MegaMan
mirror can still register and use R/L chips. A manual entry can
change the opponent's entry draw and reverse the eventual winner.

## Natural A89J controls

Use the [round 17 opening](round17-neutral-navis.md#capture) on field 0
with disposable inputs. Install Navi 200 on each side at frame 2419,
defense 89, nine empty ordinary records per side, R = 16, L = 1.
Use the pre-selection word E2EA. Pulse A on frames 2420 + 31k.
Frame numbers refer to the state after the indicated frame has run.
Only the optional one-frame button pulse differs between branches.

At frame 10175 on turn six, both Navis have 200 HP and both gauges
read 60. The word is 947D. With no button press the opponent enters
L at 10702 (3670), hits at 10855 (082C) and leaves the player at
140 HP. The opponent wins at 14763 with 50 HP left and word 8E98.

With L at 10176 the player saves gauge 60 at 0200B99C, clears
0200B99A and sets 0200B9A4 to 01. This consumes no draw. The two
Cannon records have equal speed. The first attack takes an extra
draw to break the tie.

| Frame | Event | Gauges | HP | Word |
|---|---|---|---|---|
| 10702 | Player enters L | 0 / 60 | 200 / 200 | 55AA |
| 10948 | Opponent enters L | 0 / 0 | 200 / 200 | 14D4 |
| 11103 | Player hits | 5 / 5 | 200 / 140 | 8088 |
| 11446 | Opponent misses | 10 / 10 | 200 / 140 | 4281 |
| 13243 | Turn seven settlement clears both L records | 20 / 20 | 150 / 90 | 63D6 |
| 14897 | Player wins by KO | 35 / 35 | 100 / 0 | A012 |

With R instead at 10176, the entry words stay the same. The
opponent's Cannon acts before the player's slower MiniBomb.
The opponent wins with 90 HP left and word C422.

For two short entries, leave the opponent's R/L empty. Press L at
2808, then R at 3428. The decisions at 3355 and 3944 advance to
E33D and 609E respectively. Neither chip spends SP. At 5400 the
two player socket records lose 120 and 60 HP respectively.

## Coverage

150 A89J battles reached KO. Across the two decks all 15 nonempty
R/L occupancy patterns occurred. The 80 manual attempts produced
64 insertions and 16 short entries. The 88 automatic attempts
produced 84 insertions and four short entries.

For each of IDs 1–32, 40–45, 48, 55–57, 66–68, 85 and 98–100
run two E2EA controls with only the specified socket populated.

- Give the player the chip in R and pulse R at 3356. The gauge
  is 10 and the entry draw C54C has residue 8, below 20.
- Give the opponent the chip in L and send no manual input.
  The entry at gauge 60 reaches 3670.

All 49 chips hit in both controls. For a lethal insertion, give
the player only chip 23 in R and press R at 14268. Both Navis
then have 50 HP. The inserted attack at 15040 ends the fight
with word DC8C before either Navi can act again.

## Slot-In decision in A89J and A89E

The [round 16 cutoffs](round16-player-slot-in.md) occur once per
image as 21 bytes starting with zero. The [MMBCCDecomp function map](https://github.com/Adeelshah001/MMBCCDecomp/blob/407524b80053b76f7c0788755d251f795541678f/decompdecomp.json#L13049)
lists the US entry as sub_08033DE4. Each routine copies the local
table before dispatching on the byte at stage +3.

| Location | A89J | A89E |
|---|---|---|
| Thumb entry | 08033B3C | 08033DE4 |
| Table | 08150EBC | 080F56B4 |
| Pointer literal | 08033B6C | 08033E14 |
| State 0 | 08033B9C | 08033E44 |
| Stop after clearing saved gauge | 08033C50 | 08033EF8 |

The player status byte is at stage +194, opponent at +198
(offsets in hex). The low nibble represents L and the high
nibble R. A nibble equal to 2 selects the decision path.
Player takes precedence if both sides qualify. The corresponding
saved gauges are at +18C and +18D. The routine indexes the table
by integer gauge / 5, consumes one [battle draw](round35-blues-elemental.md)
and writes 4 to stage +3 if draw modulo 100 is strictly below
the cutoff, otherwise 1. It clears only the chosen saved gauge.
The opponent's preceding automatic eligibility check is separate.

To reproduce the state-zero check in Unicorn, map each unmodified
cartridge at 08000000, EWRAM at 02000000 and IWRAM at 03000000.
Call the Thumb entry with SP 03007F00 and r0 = 0200B810.
Clear 0x200 stage bytes and start with bytes 03 00 05 00.
Use these player/opponent status pairs in hex:
02/00, 20/00, 00/02, 00/20, 02/20 and 20/02.
For each pair set the chosen saved gauge to each multiple of 5
from 0 through 100 and the other to 100 minus that value.
For each combination set 020070F8 to an initial word giving
each of the 100 possible residues on the next draw. Stop at
the address above and compare stage +3, both saved gauges and
the updated random word.

Both regions matched all 12,600 controls, including 7,764 results
of 4 per region. These controls include synthetic pending flags
and gauge zero. They isolate the decision after registration.
The 16-byte catalog records for the 49 tested chips and Navi 200
also agree between regions. Full battle traces here are A89J only.
