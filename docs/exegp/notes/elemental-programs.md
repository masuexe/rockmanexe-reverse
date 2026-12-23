# A89J elemental programs, repeated hits, healing and Barrier

Verified 2026-12-22 on the Japanese game using controlled R4-S01 records.
Scope is the three program pairs with both Navis alive. These interventions
do not establish legal decks, KO handling, Slot-In, end-of-turn status effects
or animation timing outside the capture.

## Resolution

Use the [ordinary attempt and accuracy rules](round9-action-effects.md)
and [target definitions](neutral-programs.md). Apply the [hole test](round11-fields.md)
before accuracy. On holes, 26–31, 40–42 and 55–57 are blocked. ID 32 can
still hit. Recovery and Barrier activation bypass accuracy.

| IDs | Result when successful |
|---|---|
| 8–15, 55–57, 66–68 | Navi plus last living selected program |
| 20–22, 43–45, 98–100 | Navi plus all living selected programs |
| 26–32 | Navi plus a selected position from one extra draw modulo 3 |
| 40–42, 48 | Navi only in the tested states |
| 51 / 52 / 53 / 54 / 75–77 | Navi only, 2 / 3 / 4 / 3 / 3 hits respectively |
| 117–124 | Add catalog AP to the user's HP up to that Navi's catalog HP |
| 145 | Arm a single barrier on the user |

For the catalog AP tested here, start with AP in tens. Each applicable
condition adds 6 to a scale starting at 10. Multiply the tens by the scale,
divide by 10, round **up** and return to HP units. Apply this loss separately
to the Navi and each targeted program, clamping programs at zero.

- The attack element is nonzero and matches the user's Navi.
- Fire attacks on grass or electric attacks on ice or aluminum.
- Fire against wood, water against fire, wood against electric or electric
  against water, using the defender's Navi element.

Use the original field for the attack. Fire clears grass, water clears lava,
and wood turns aluminum to grass. The field changes also occur on misses
and on absorption. Neutral repeated hits have one accuracy test for the
whole action. A hit subtracts AP times the count with no extra draws.

ID 145 arms a barrier even when already active. Repeating it does not stack.
An attack that passes accuracy consumes the barrier before a random target
draw. It causes no Navi or program damage, including all hits of a repeated
attack. Misses, hole blocks, recovery and field setters leave the barrier in
place. The other side can arm a separate barrier. Do not extrapolate this
to 146 or 147. In separate controls, 31 against 146 and 12 against 147
damaged the Navi and destroyed the barrier program itself.

## Unused Barrier at the turn boundary

Verified on A89J, field 0, 2026-12-23. A miss leaves 145 active for the
rest of the turn. Protection expires at settlement even if no attack
consumed it. A word-only recorder can mistake this event for battle end.

Use the [neutral opening procedure](round17-neutral-navis.md#capture)
with Navi 200 on the left, 145 in left slot 1, Navi 239 on the right and
every other slot empty. Track changes to both the word and record SP on
each frame. After arming at frame 2807, 239 misses at 3230 (cutoff 81).
The shot from 200 at 3665 leaves HP at 500/450 and gauges at 15/15.

| Seed | First roll | Word at 4223 | Word at 4236 | Second roll |
| --- | ---: | --- | --- | ---: |
| 000A | 83 | E85A | 3F0C | 31 |
| 0013 | 98 | 064B | 51E1 | 45 |
| 006C | 85 | 3FD7 | 7C1A | 53 |

At frame 4223 the word advances once. HP, SP and gauges stay fixed and
the bytes at 0x0200B810 are `03 00 03 01`. At 4235 the bytes become
`02 00 00 00` and SP returns to 30, 200 and 50 for the two left records
and the right Navi respectively. The word stays fixed. Selection at 4236
uses eight draws and skips slot 1 on the left. At 4543 the second attack
from 239 reduces left HP from 500 to 470 in all three runs. This establishes
the behavior across turns without assuming an address for the shield flag.

## Reproduction

Follow the [neutral probe setup](neutral-programs.md#reproduction-and-controls)
with disposable files. Restore frame 2806 and run one frame per case.
Set both Navi records and defense bytes from the specified IDs. Use one
eligible record in the first pair. Read back the live word, field, both
Navi HP, defending path HP losses and acting SP. In both matrices below,
cross fields 0–6 with IDs 8–15, 20–22, 26–32, 40–45, 48, 51–57, 63–68,
72–77, 98–100 and 117–124. The additional IDs 63–65 and 72–74 matched
Navi-only and all-target HP respectively. These checks **do not resolve
paralysis** or its effect on later Navi actions.

- Left attacks, words 0000 and 0505, all 25 ordered pairs of Navis from
  200, 209, 208, 211, 210. Set HP to 240 and 400 respectively. Set the
  three defending slots to spent ID 19 at 300 HP. All 19,250 cases matched.
- Right attacks, words B957, 9762, 7CCD, 1534. Use attacker/defender
  211/210, 209/211, 208/209, 210/208, 200/200. Set attacking HP to
  catalog maximum minus 15 and defending HP to 600 to isolate nonlethal
  effects. Defending HP triples are (empty,40,0), (50,11,0), (0,0,0)
  using spent ID 19 for nonempty positions. All 23,100 cases matched.

For barrier controls use 200/200 with defense 89/89 and selected paths
(1,1,7) on each side, replacing the first slot on one side with 145.
Allow it to act, then restore the frame before the next program action.
Replace the other side's first slot, live word and field. Cross both sides,
the 55 IDs above plus 1, 4, 7, 16, 19, 23, 25, all seven fields and words
0000, 0505, 9762, 7CCD. All 3,472 cases matched for field, draw count,
protected Navi and path HP and attacker's SP. Distinguish misses from
absorption by following a second attack in the continuous controls below.

## Continuous controls

Restore 2419, set both Navis to 200 and defense to 89, install the six
catalog records, then pulse A at 2420 + 31k without further intervention.
Use B957 unless specified. The following are the first frames with changed SP.

| Field at start | Left / right path | Frames | Words after each action | Navi HP after each action |
|---|---|---|---|---|
| Grass | 12,52,124 / 29,77,98 | 2807 3522 4099 4471 4842 5649 | 9762 E533 E33D E82D 609E FAA6 | 500/460 410/460 410/400 260/400 250/400 500/400 |
| Normal | 145,52,120 / 23,4,77 | 2807 3230 3851 4409 4780 5091 | 9762 7CCD E533 E33D 1534 C54C | 500/500 500/500 470/500 470/440 500/440 350/440 |

Grass clears at 2807. Final program HP are (30,20,10)/(130,120,140)
and (120,120,50)/(40,40,120) respectively.

With (145,7,1) vs (23,4,1), 4 deals 30 on normal field at B957.
It deals zero on holes or on normal field at word 0003 where 23 misses.
Replacing 23 with 120 or 185 at B957 also leaves 4 absorbed. Replacing it
with 52 absorbs all three hits and 4 deals 30. On normal field at B957,
(145,145,4) vs (120,4,4) ends at 470/470, while (145,4,4) vs (120,145,4)
ends at 500/470.
