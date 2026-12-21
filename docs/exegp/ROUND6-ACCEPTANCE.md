# EXEGP (A89J): round-6 acceptance summary

## The answers

1. **Player selected-record list:** the state-2 handler 0x08028865 calls gBattleStageArrayInit 0x08028F44 (r3=0 branch, at 0x08028884) which draws bits from the generator 0x0803FDC8 (state 0x020070F8) and writes the 3 record pointers at 0x0200B96C. Formula: slot = prev + (r5-2) + (rng&1), r5=3,4,5.
2. **Opponent list:** same function, second call (0x080288B0), the next three generator bits. Records = 11 + path nodes, plus root 11.
3. **Eight candidate paths:** the formula gives exactly them. Observed: 1-3-6, 1-3-7, 2-4-8, 2-4-7. Four unseen; probability not measured.
4. **Predict the first turn from the deck and state:** yes given the state word 0x020070F8; read 3 bits and apply the formula (turn1 0xE2EA -> 1-3-6).
5. **Predict later turns:** yes, same rule; turn2 0x8B44 -> 1-3-6; turn3 0xCF97 -> 2-4-8. Read the state immediately before the selection frame for each turn. See [frame checks](notes/round6-selection-rule.md#7-frame-checks).
6. **SP scheduling:** unknown; all three turns non-increasing in SP (model A fit), band evidence and ties unresolved.
7. **Ties:** unknown (turn1 rec0 then rec12 at 180; turn2 rec13 then rec0 at 180).
8. **record 21:** an opponent Slot-In MiniBomb (chip 16) inserted at press 256 (R スロットインエントリー!!). Not in the selected list.
9. **Opponent record table:** partial; list = 11 + path nodes; 11..21 = 239,4,4,119,5,1,1,0,0,1,16.
10. **Determinism:** same state 0x020070F8 and same input give the same selection; the state is in the snapshot.
11. **Charge Shot (press 101):** unknown; not chip 200 AP; press 230 is chip 200 AP (separate).
12/13. **Second legal deck / second opponent:** not obtained.
14. **Independent HP count:** 16/17.
15. **Level 2:** not reached. 16. **Level 3:** partial, selection only.
17. **For Saito now:** selection rule, record table map, round-5 selection fields, record 21 slot-in.
18. **To verify:** SP scheduling and tie rule; Charge Shot; full opponent map.
19. **Next blocker:** the SP action scheduler.

## Key new notes this round

round6-selection-rule, round6-selection-vectors, round6-path-candidates, round6-record21-slotin, round6-samples, round6-sp-schedule.
