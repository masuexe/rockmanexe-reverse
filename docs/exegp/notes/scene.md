# EXEGP (A89J): the scene states

Generated from the ROM by `scripts/exegp_scene.py`. Do not edit by hand.

The scene entry `0x080264A4` is a 20-state machine on the record at `0x020070F0`. Seven of the twenty
states dispatch a second time, and those second tables are mixed dispatch-and-data tables. This document
records the whole hierarchy. `docs/exegp/notes/tasks.md` covers the task system the scene runs under.

## 1. The twenty states

| State | Routine | Sub-table | Routines / records | What it does |
|---|---|---|---|---|
| 0 | `0x0802655C` | - | - | calls 0x080267AC, clears the record's four counters at +0x10..+0x13, then calls 0x08026518 with 1 |
| 1 | `0x08026524` | - | - | switches on +0x01: 0 sets it to 1 then calls 0x080265E4; 1 calls 0x080265E4; 2 calls 0x08026518(0x020070F0, 3) |
| 2 | `0x080267E8` | - | - | branches on +0x01 and calls 0x08004E38 |
| 3 | `0x08026864` | - | - | switches on +0x01: 0 sets +1, clears +2/+3/+7 and calls 0x08004E38, 0x08005200, 0x08004DF0 and 0x08026B1C, then clears 0xEDFF of 0x020031E0; 1 calls 0x08004F0C then a 6 entry table 0x080268C4 on +0x02 |
| 4 | `0x08026DFC` | - | - | reads 0x02002F50 and branches on +0x01 up to 0x0C |
| 5 | `0x08027040` | - | - | switches on +0x01: 0 sets +1, clears +2/+3, calls 0x08004E38, 0x08005200, 0x08004DF0(2) and 0x0802730C, clears 0xEDFF of 0x020031E0; 1 calls 0x08004F0C then dispatches on +0x02 through 0x082A7F10 and subtracts 4 from 0x020031F4; 2 calls 0x08026518(0x020070F0, 4) |
| 6 | `0x080465C8` | `0x082ADDA4` | 3 / 3 | dispatches on +0x01 through 0x082ADDA4 |
| 7 | `0x08027350` | - | - | reads 0x02002F50 and branches on +0x01 |
| 8 | `0x08027470` | `0x082A8218` | 5 / 35 | dispatches on +0x01 through 0x082A8218 |
| 9 | `0x08027F48` | - | - | branches on +0x01 and advances it |
| 10 | `0x08027F9C` | - | - | switches on +0x01: 0 clears +6 and sets +1 to 1; 1 increments +6 up to 0xB4, reads bit 0 of the halfword at 0x02002F50 and, when set or after 0xB4, calls 0x08026518(0x020070F0, 9) |
| 11 | `0x08027FE4` | - | - | a 13 entry switch on +0x01 through 0x08028000 (bound 0xC); sub-state 10 is 0x080281C4 |
| 12 | `0x08035B44` | `0x082A9080` | 14 / 3 | dispatches on +0x01 through 0x082A9080 |
| 13 | `0x08036344` | `0x082AA4F0` | 13 / 1 | dispatches on +0x01 through 0x082AA4F0 |
| 14 | `0x08036368` | `0x082AA4F0` | 13 / 1 | dispatches on +0x01 through 0x082AA4F0 |
| 15 | `0x0803638C` | `0x082AA4F0` | 13 / 1 | dispatches on +0x01 through 0x082AA4F0 |
| 16 | `0x08038BC8` | `0x082AB474` | 5 / 0 | dispatches on +0x01 through 0x082AB474 |
| 17 | `0x080376AC` | `0x082AB174` | 13 / 2 | dispatches on +0x01 through 0x082AB174 |
| 18 | `0x0803AB84` | `0x082AC6D0` | 13 / 0 | dispatches on +0x01 through 0x082AC6D0 |
| 19 | `0x08028494` | `0x082A8370` | not a routine table | reads +0x02 and branches, then indexes 0x082A8370 by +0x01 |

## 2. How a sub-table separates routines from records

An entry is a routine when it is **odd** and a data record when it is **even**. The routines come first.
That is why a sub-table cannot be walked as a plain pointer table: the walk stops at the first even word,
and the records after it are not routines.

| State | Sub-table | Routines | Records |
|---|---|---|---|
| 6 | `0x082ADDA4` | 3 | 3 |
| 8 | `0x082A8218` | 5 | 35 |
| 12 | `0x082A9080` | 14 | 3 |
| 13 | `0x082AA4F0` | 13 | 1 |
| 14 | `0x082AA4F0` | 13 | 1 |
| 15 | `0x082AA4F0` | 13 | 1 |
| 16 | `0x082AB474` | 5 | 0 |
| 17 | `0x082AB174` | 13 | 2 |
| 18 | `0x082AC6D0` | 13 | 0 |

The records are pointer lists of their own: state 8's record `0x082A7F40` holds `0x0814E57E`,
`0x0814E59A` and `0x0814E5AE` and then a zero, so each record is a short list of asset pointers.

## 3. The record fields

The states read three fields of `0x020070F0`:

| Offset | Meaning |
|---|---|
| +0x00 | the state, 0 to 19 |
| +0x01 | the sub-state, which the sub-tables index |
| +0x02 | a second sub-state, read by state 19 only |
| +0x10 to +0x13 | four counters that state 0 clears and `0x080264A4` steps toward 0x3B, 0x3A, 0x3A and 0x63 |

## 4. The one dispatch routine

Every sub-dispatch in the scene calls `0x0804D9D8`. The scene entry calls it, and so does every state
that has a sub-table. So that one routine is the whole scene machine's tail call.

## 5. State 4's own jump table

State 4 reads the halfword at `0x02002F50` into r5 and swaps on its own byte `+0x01` through a
13-entry table at `0x08026E20`. It does not read a sub-table. Entry 8 is `0x08026F48`, which tests
bit 3 of that halfword. The halfword is the pressed-button mask, so entry 8 waits for Start;
notes/state4.md records the measurement.

## 6. What this does not read

- **What each state means.** The states are named by their address and by the fields they read. Their
  behaviour is not recorded beyond that.
- **Which state is the battle.** The battle is one of these twenty, but no state was followed far enough
  to say which. That is the next step, and it is bounded: the table is known.
- **The record lists.** Each sub-table's records hold short pointer lists; what they point at was not
  followed.

