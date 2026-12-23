# A89J Navi combat on field 0

The [100 traces](../samples/round18/samples.json) contain 2,436 word changes.
Use the [round 17 opening procedure](round17-neutral-navis.md#capture) on
disposable copies. At frame 2419 install separate left and right grids from
each trace. Each grid lists slots 1–9, R and L. Use the two Navi IDs for
slot 0 and both defense bytes. Use zeros for empty records. Only pulse A for
one frame at 2420 + 31k after installation.

Each event follows the file's `event_fields` order. Record indices are
12 × side + slot − 1, so the Navis are −1 and 11. Selection is either the
two new paths or the string `selection`. The Slot-In group labels a lethal
action `ko`. The label `end` means the recorder stopped on a word change
without a recognized action. Check the turn and the stage before interpreting
it. SP changes on a frame without a draw require a separate watch.

| Group | Traces | Events | Scope |
| --- | ---: | ---: | --- |
| elemental_routes | 39 | 819 | Sparse programs, 13 ordered pairs on E2EA, 428D and A731 |
| navi_only_routes | 5 | 120 | Empty grids on E2EA |
| blind_routes | 12 | 320 | Empty grids on 1B7C and C4D9 |
| barrier_routes | 6 | 181 | Left Barrier against programs |
| barrier_navi_routes | 6 | 146 | Left Barrier against Navi attacks |
| barrier_miss_routes | 18 | 441 | Includes two stops at shield expiry |
| barrier_after_miss_routes | 10 | 261 | 208 against 239, two more stops at expiry |
| slot_in_routes | 4 | 148 | Opponent R against empty-socket controls |

## Order and damage

Water beats fire, fire beats wood, wood beats electric and electric beats
water. The advantaged Navi acts first. An element also acts before neutral
without gaining damage. Otherwise compare SP, higher first. In the measured
equal-element, equal-SP ties, bit 0 of the second draw from the start of the
Navi phase selects the first actor (0 left, 1 right). Only that actor uses
an extra draw. For a weakness hit multiply AP by 1.6 and round up to a
multiple of ten. Apply this independently to surviving targets before HP
clamping. The observed attacks use no same-element boost.

Use the [round 17 targets and accuracy rules](round17-neutral-navis.md).
Navi 210 can damage spent programs with positive HP. Barrier blocks damage
to the Navi and to all selected programs. The 12 frozen predictions compare
Navi order, turn, words, draw counts and Navi HP on empty grids. They do
not measure sockets or program damage.

## Barrier

For 208/239 at 1B7C, left chip 145 arms at frame 5070. Right chips 1 and 23
miss at 5494 and 6362. At 7168 the right Navi rolls 44 against cutoff 74.
The attack deals zero damage. The next chip 1 lands for 60 at 8077.
The miss leaves protection available in the same turn. A successful
attack consumes it even when it deals zero damage.

The four early `end` events occur at frames 8904 and 6486 (200 against 211
and 239 at 1B7C), and 4564 and 4037 (208 against 239 at 9C28 and 4A31).
In follow-up runs SP returned 12 frames later without another word change.
See [unused Barrier at settlement](elemental-programs.md#unused-barrier-at-the-turn-boundary).

## Opponent R on E2EA

Both grids are empty except for chip 16 in the right R slot in the second
run of each pair. Entry follows both Navi actions on turn 7. It consumes
two draws (55062 to 46946), resets the right gauge from 70 to 0 and leaves
the left gauge at 70. Record 21 then uses one draw to 52824 and deals 10
to 200. The gauges become 75/5. The winning side is unchanged, but HP and
the final word differ.

| Pair | Entry frame | Attack frame | Left HP at KO, empty | Left HP at KO, R |
| --- | ---: | ---: | ---: | ---: |
| 200/239 | 10888 | 11041 | 290 | 310 |
| 200/210 | 11849 | 12002 | 320 | 330 |

The single entry frame in the file's `slot_in_probe` summary refers to
200/239. The traces do not establish L priority, player input or a socket
attack into an active Barrier.

## Mixed opponent R and L

The [56 follow-up traces](../samples/round18/mixed-slots.json) cover 1,803
word changes through first KO. Four repeat the E2EA controls above. Each
trace includes the full grids and follows the event format above. Selection
contains the actual paths and a lethal action retains its record number.

Use the opening procedure above with 200 on the left and 239 or 210 on the
right. Leave the player's sockets empty. For each pair run the opponent
with empty R/L, R only (16), L only (1) and both (16/1). For E2EA, 428D
and A731 test empty ordinary grids and matching sparse ordinary grids
`[1, 0, 7, 0, 0, 19, 23, 0, 0]`. For 000F use empty ordinary grids.
The last seed was selected to let both sockets reach gauge 70.

All 41 entries use two draws and reset the right gauge. Of those, 13 lead
to record 21 attacks and 20 to record 22 attacks. The other eight consume
the entry without an inserted attack. A fresh watch on both socket records
confirms that HP clears at the end of the turn **after** registration,
including short entries. SP drops only on attack. There are 25 such clears
in the traces. The remaining fights end before that settlement.

| 200 vs 239, empty grid | Gauge | Entry frame | Next action | Socket HP clears |
| --- | ---: | ---: | --- | ---: |
| E2EA, both | 60 | 9710 | L at 9863, 60 damage | 11384 |
| 000F, both | 70 | 10671 | R at 10824, 10 damage | 12500 |
| 428D, L only | 60 | 9782 | Right Navi, L retains 150 SP | 11880 |
| A731, R only | 70 | 10888 | SP restoration, R retains 40 SP | 12128 |

With both sockets eligible at 70 the right side chooses R. Removing R
alone makes L fire on 000F at the same entry frame. At 60 or 65 only L
can enter. These results cover automatic entries with the indicated
chip assignments. Neither manual controls nor active Barrier were involved.

On the sparse A731 layout, 200/210 with R only inserts at 11599. The hit
reduces left Navi HP from 50 to 40 and records 0 and 2 from 40/130 to
30/120. With 200/239 and both sockets, the L hit at 9336 reduces left HP
from 40 to 0 and ends the fight.

## Turn 10

Follow-up captures used the same opening and watched 0x0200B810 and the
turn byte at 0x0200B82C. For 200/200 give each side 145 in slots 1 and 2
and leave all other slots empty. Both sides remain at 500 HP. After the
last attack on turn 10, stage bytes change from 03 00 00 00 to 04 00 03 01
and SP returns. No turn 11 selection occurs. The empty 239 mirrors show
the same transition with different HP totals.

| Pair | Seed | Result frame | HP | Word before | Word after | Draws |
| --- | --- | ---: | --- | --- | --- | ---: |
| 200/200 | E2EA | 26388 | 500/500 | DE34 | 664C | 2 |
| 200/200 | 1B7C | 26388 | 500/500 | CFFE | 030A | 2 |
| 200/200 | C4D9 | 26388 | 500/500 | 77A9 | 66B9 | 2 |
| 239/239 | E2EA | 12283 | 260/230 | B51C | 704D | 1 |
| 239/239 | 1B7C | 12159 | 230/230 | 8792 | F17B | 2 |
| 239/239 | C4D9 | 12066 | 200/230 | 1E15 | 4D5A | 1 |

A KO can still occur on turn 10. For 200/239 at 000A, with only 145 in
left slot 1, frame 17646 ends at 380/0. The winner rule when both Navis
survive and the meaning of the extra result draw remain unresolved.
