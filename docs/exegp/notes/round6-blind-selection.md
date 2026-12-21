# EXEGP (A89J): round-6 blind check of the selection rule on the R4-S02 deck

The R4-S02 deck (slot 1 entry 0 -> entry 6, chip 4 -> chip 52) was made in round 4
for a HP-trace test and was never used to derive the selection rule.

Before the run: the generator state read at the battle-start snapshot is 0xE2EA;
three low bits 0,0,0 -> path 1-3-6. Prediction: the turn-1 selected slots are
1,3,6 and the records 0,2,5 (the same path, different chip in slot 1).

Run: natural route from the same chip folder snapshot after the deck edit; after
689 frames the slot array changes and reads 010306 (1-3-6). The generator state
0xE2EA -> 0xB957 is the same sequence as the baseline.

Result: prediction 1/1 (selected slots after the deck edit). It does not test the
SP scheduler (unknown).
