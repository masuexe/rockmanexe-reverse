# EXEGP (A89J): the Program Deck grid hypothesis (round 4)

A public game description (Wikipedia, Mega Man Battle Chip Challenge, Gameplay) says
the Program Deck has three columns of chips: the first 2, the second 3, the last 4,
and the game selects three chips at random on one of the grid's rows, uses them
consecutively and ends the turn with the navi's signature attack. It also says
the player can slot in two chips.

## 1. What already fits the round-4 data

- The round-4 record table has 11 deck slot records: slots 1 to 11.
- Turn-1 chosen deck slots: 1 (chip 4), 3 (chip 52), 6 (chip 68). With the column
  split 1-2 / 3-5 / 6-9 this is the first slot of each column (one per column).
- Press 101 is the charge shot; no record owns it. That matches the signature
  attack that ends the turn.
- Slots 10 and 11 hold chip 4 and chip 9; round-3 slot-in (L) named chip 4
  (notes/slot-in.md). So 10/11 fit the two slot-in places.

## 2. Status

- This is a hypothesis from an external description, not read from the ROM.
- Not tested: the column boundaries, the sampling rule, the probabilities.
- Candidate tests: swap a slot inside a column and see whether the chosen slot
  changes; scan the ROM for the 2/3/4 split.

Source: https://en.wikipedia.org/wiki/Mega_Man_Battle_Chip_Challenge (Gameplay)
