# A89J — stage, Navi attributes and damage

[Round 9](round9-action-effects.md) stopped at the 90 versus 150 discrepancy.
The difference is reproducible with only the field byte changed. The same
damage applies to the defending Navi and the targeted chip before HP clamps.

## Inputs

At battle setup, the player and opponent Navi records are -1 and 11.
The upper nibble of each +8 halfword gives the corresponding element.
The player and opponent defending bytes at 0x0200B818/19 agree with the
Navi table entry at 0x082A1AE0 + 16 × ID, offset 13. At frame 1484
substitute each player ID 200–248 at 0x0200746D (the byte **before**
the 12-slot map). All 49 entries matched ID, HP, element and defensive
byte on entry. Check after setup, since ID 221 still had no records at
2419 and matched by 2450 after one more A pulse. Only ID 239 was tested
as the natural opponent. Its element is neutral and its defending byte
is 75. Controlled probes changed the defending stat and elements directly.

Stage in these experiments means byte 0x0200B82D. Values 1–4 are
controlled interventions. Their availability through normal play and
how long they persist beyond the three pairs remain unverified.

## Accuracy and damage are separate

On the measured program path the accuracy call at 0x0802DA38 receives
the **acting Navi** element in r2, including when the program has a
different element. Stage 2 subtracts 15 from the R9 hit limit unless
that Navi is water (2). At a limit below 100 use the next draw modulo
99 plus one. On a hit proceed to damage and the R9 target rule.
For example, player chip 68 against 75 with a neutral Navi needs an
accuracy draw on stage 2 but skips it on stage 4. Both hits deal 100.
With a water Navi it skips that draw on both stages.

The call at 0x0802DA8A enters 0x0802D214 with attack element, defending
Navi element, acting Navi element and stage in r0–r3. The next two
arguments are action kind and AP. The observed kind was 3. The program
element is the high nibble at +8. The targeted chip's element does not
replace either Navi element.

For ordinary hits by 4, 30, 31 and 68, start with scale 10. Each of
these conditions independently adds 6.

- 0x0802D198 checks for a non-neutral match with the acting Navi.
  The helper excludes kind 2.
- 0x0802D1B8 gives electric (4) a bonus on stage 2 or 4. Its fire (1)
  branch on stage 3 was seen with a synthetic element override only.
- 0x0802D1E0 checks the defending Navi's weakness. The tested catalog
  cases are water against fire (2,1) and electric against water (4,2).

For the measured AP range the result is
`10 * ((AP // 10 * scale + 9) // 10)`. Quantize before multiplication,
then round up once. At AP 90 the results for zero through three bonuses
are 90, 150, 200 and 260. AP 89 with one bonus gave 130, AP 91 gave
150. In a live-zero chip 31 trace with stage 2 and neutral Navis,
the rounded division received 153 and 10 at 0x0802D2A8, then both
the Navi and the second selected record lost 150 HP. A target below
150 HP would hide this distinction. Use a high-HP control.

## Field transitions

On all four stage-1 routes opening with chip 30 the stage became 0
on the first attempt and stayed there. This was discovered in the
stage trace after freezing the action forecasts. Both stages have
identical damage and accuracy modifiers for the measured programs.
At 0x0802FA12 the water-on-1 path writes zero even on a miss. Restore
2806 and repeat the single-action setup on both sides with normal
defenses and words 0000, 0505, 14AF, 85B3, 003C, E7D2, 31AD, 7150.
All 16 ended on stage 0, including the four misses (0505 and 003C).
Synthetic fire on 3 also cleared to 0 while wood on 4 changed to 3.

## Limits

The formula is scoped to these four catalog attacks. A synthetic wood
override on 31 changed the AP input to this helper. On stage 5 the
chip 30/31 probes spent one draw without entering the normal accuracy
path. Keep both outside this model. No extrapolation to other effects,
status modifiers, KO, root attacks, Slot-In or the next turn.

[Acceptance, test protocol and sample layout](../ROUND10-ACCEPTANCE.md)
