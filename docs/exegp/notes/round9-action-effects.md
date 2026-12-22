# A89J — effect draws and record destruction

> [Round 10](round10-stage.md) identifies the acting Navi element and the stage-2 damage bonus.

## One action

Use the [R8 comparison](round8-live-initiative.md) with the current HP,
SP and live word. Filter out records with zero HP or SP before comparing.
An empty pair takes no draws. Clear the actor's SP on the attempt, even
on a miss. Apply HP changes immediately, then check eligibility again.
The table lists Thumb LR values captured at the generator 0x0803FDC8.

| Order | LR | Condition and use |
|---|---|---|
| 1 | 0x0802EDEB | One ordinary draw per attempt |
| 2 | 0x08029639 | First attempt of a tied comparison only. Low bit of this second word selects player (0) or opponent (1) |
| 3 | 0x0802F2E1 | Accuracy if the signed limit is below 100. New word modulo 99 plus one |
| 4 | 0x0802C8F9 | On a hit by chip 30 or 31. New word modulo 3 indexes the opposing selected path in order |

At 0x0802F2A8 the low bytes of r0 through r3 give accuracy, defending
stat, a source field and stage. Limit = 100 + r0 - r1. Subtract 15 if
r3 equals 2 and r2 differs from 2. In these traces r2 was 0 even for
chip 30. At limit 100 or above the function returns 0 directly.
Otherwise a roll at or below the limit returns 0 (hit), higher returns
1 (miss). At 99 the draw is still consumed. A miss changes neither HP.

The acting record's tag high byte gives accuracy, 69 for chip 30, 68
for 31, 85 for 68 and 112 for 4. On the default route the defending
player byte at 0x0200B818 is 89, the opponent byte at 0x0200B819 is 75.
Stage at 0x0200B82D is 0. A 68 against 75 skips the draw. A 68 against
89 takes it. With the live word fixed at zero, changing just 75 to 86
adds the draw for a player attack. Changing just 89 to 85 removes it for
an opponent attack. The 0x6A51 probes independently bracket 85/86 on
both sides. Repeating the [68 mirror](round8-chip68-side.md) with
selection 0xE2EA, 68 vs 68 then two 52 vs 52 pairs gives 0xB957 →
0xCEB8 → 0xE533. Record 2 acts first at frame 3975.

For 30/31 with catalog AP 90 on stage 0, a hit removes 90 Navi HP and
subtracts 90 from the indexed chip HP, floored at zero. A spent record
can take damage. An empty or destroyed position absorbs the chip target
without a reroll. At live word 0x0505, player 31 against chip 4 rolls
99 against limit 93 and misses after two draws. At 0x0000 the same
matchup rolls 47, takes a third draw and damages position 1 (zero-based).
For the supporting effects on these builds, 4 and 68 hit the last
positive-HP position for 30 and 60 respectively without a target draw.
Chip 119 restores 50 Navi HP up to 500 here. Other modifiers, caps,
nonzero stages and arbitrary AP are outside this model.

## Three counterexamples and two builds

Repeat [U01](round8-traces.md) at absolute frame 11487 with player
record 1 (chip 31), Navi HP 320/500 and opposing path 13/15/18 at
40/70/0 HP. Only change the pre-action word. All three attempts use
three draws and opponent Navi HP ends at 410.

| Live | Roll | Target word | Index | Observed chip change |
|---|---:|---|---:|---|
| F9A1 | 53 | A840 | 1 | 15, 70 → 0 |
| CF97 | 41 | C6A5 | 0 | 13, 40 → 0 |
| 1534 | 19 | 609E | 2 | none |

The last row rules out sampling only surviving records. As a separate
post-run control, replace record 18 with chip 4 at HP 110 and SP 0.
The same three words in table order leave its HP at 110, 110 and 20.
This exposes the target of the third hit. Compare with the two-draw
miss above. On the legal builds the separate 0x0A92
selection deletes 12 before it can answer, leaving actors 0, 2, 14, 5.
Selection 0x0293 deletes 14 before the next pair, leaving 0, 12, 2, 5.

In the chip 31 build with 0xE2EA, record 0 hits empty position 2 and
leaves 0x7CCD. Record 12 takes one draw to 0xE533. With the controlled
second-pair tie, record 2 wins. Omitting the target draw would start
pair 2 at 0x7CCD and incorrectly choose 14. With 0xE4DB the opening
attack misses and record 14 wins the controlled tie.

## Reproduction

Use a disposable A89J copy with the [R8 route](round8-traces.md).
For each [sample](../samples/round9/samples.json) start from a fresh
snapshot. Records start at 0x0200B83C + 12 × index, with HP at +2 and
SP at +4. Navi HP halfwords are at 0x0200B832 and 0x0200B8C2.

1. At chip folder frame 1484 exchange bytes at 0x0200746E plus each
   slot number in order. Use (1,2),(2,3) for 31 or (1,8),(8,3) for 30.
   Press B, A, A for one frame each with 30 released frames after each.
   Run to 2265. Leave 0xE2EA alone or set the specified selection word
   at 0x020070F8. Advance through selection at 2266 to 2419.
2. The eight selection draws yield paths 0/2/5 and 12/14/18 on these
   inputs. Verify the ordered catalog records against the input triples
   [ID, HP, SP]. In tie variants only, substitute catalog chip 4 for
   record 14 at 2419 before checking. Pulse A at 2420 + 31k.
3. Single probes instead use the unmodified R8 timeline. Restore frame
   2806 (U01 uses 11486). Set the listed IDs using full catalog records,
   then HP, SP, defending bytes, stage, Navi HP and live word. Advance
   one frame. For generator attribution step through that frame and
   log LR at generator entry and the four argument bytes at 0x0802F2A8.
4. Detect each positive-to-zero SP transition. Record the absolute frame,
   both Navi HP values and all six chip HP deltas. Match the word before
   and after that frame against successive R6 updates to count draws.
   End continuous trials when no selected record has both HP and SP.
   The offline prediction takes no intermediate observations.

See [acceptance and deviations](../ROUND9-ACCEPTANCE.md) for the freeze
order and supported scope.
