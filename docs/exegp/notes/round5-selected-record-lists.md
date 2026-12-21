# EXEGP (A89J): the round-5 selected-record pointer lists

## 1. The lists

At the battle-start state there are two dword pointer arrays in EWRAM:

- player: 0x0200B96C, three dword pointers -> records 0, 2, 5
  (0x0200B83C, 0x0200B854, 0x0200B878)
- opponent: 0x0200B984, four dword pointers -> records 11, 12, 14, 18
  (0x0200B8C0, 0x0200B8CC, 0x0200B8E4, 0x0200B914)

A second pair of 3-byte arrays sits at 0x0200B953 and 0x0200B95B. They carry the
same values as slot numbers: [1,3,6] then [1,3,7] at the battle start.

## 2. How the lists change by turn

| Turn | player records | opponent records | slot array A | slot array B |
|---:|---|---|---|---|
| 1 (p0) | 0, 2, 5 | 11, 12, 14, 18 | 1,3,6 | 1,3,7 |
| 2 (p124) | 0, 2, 5 | 11, 13, 15, 19 | 1,3,6 | 2,4,8 |
| 3 (p284) | 1, 3, 7 | 11, 13, 15, 18 | 2,4,8 | 2,4,7 |

The list changes only at the turn boundary (press 124 and 284, word 03000201):
turn 2 repeats the turn-1 list; turn 3 becomes [1,3,7] = slots [2,4,8].
The pointer list equals the slot array after mapping record -> slot (record i =
slot i+1 for i 0..10).

## 3. A forced edit proves the pointer list is used

At the battle-start state, write the three dwords at 0x0200B96C to the pointers of
records 1, 3, 7 (0x0200B848, 0x0200B860, 0x0200B890). The turn-1 HP event list
changes from the baseline to: (12, 0, -90), (29, -30, 0), (47, 0, 50), ...
(it now uses chip 31 at slot 2).

Writing the byte array at 0x0200B953 to [2,4,8] changes nothing; writing the
0x0200B95B array to [2,4,8] changes nothing. So the dword pointer list is the
used field, and the byte arrays are not the driver.

## 4. What this shows and what it does not

- The selected record list is a state field: turn-1 player = records 0,2,5.
- Turn 2 keeps records 0,2,5; turn 3 changes to 1,3,7. The list is rewritten at
  the turn boundary, not at the battle start.
- The rule that decides the next list is still unknown. Not read: who fills it,
  what the slot arrays mean, the meaning of the 4th opponent entry (18/19), the
  difference between player and opponent list lengths.
## 5. A blank slot is not re-selected

Clear deck slot 1 at the chip folder snapshot (0x0200746F = 0xFF). At the battle
start the player pointer list is still records 0, 2, 5, and record 0 is now all
zero. So a blank slot is not replaced; the same record pointer list holds the
zero record. Slot 3 -> 0xFF is the same. The list and the slot arrays do not
change after the blank.
## 6. The list is read per action, not cached at the turn start

After press 13 (word 03000301) write the player pointer list to records 1,3,7.
The remaining turn-1 events change: (30, 0, -90), (51, 0, 50), (61, 0, -60), ...
The same edit after press 20, 30 or 48 also changes the next events. So the list is
read for each action, not taken once at the turn start. (A change at press 70
still changes the later actions.)
