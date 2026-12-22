# A89J round 14 — Slot-In and the frame-10640 divergence

The first round-13 divergence is a Slot-In entry.  At frame 10640 the stage
word becomes 03000501, the word 1D58 goes to 92D1 after two draws, and the
opponent gauge 0x0200B99B goes 60 -> 0.  HP and SP do not change.  This
is not a fourth selected action and it is not a new damage source.

## 1. The turn-3 state chain

Primary 188+31 route, turn 3 after selection 3 at 9809:

| frame | stage word | note |
|---:|---|---|
| 9809 | 03000201 | selection 3, word F585 -> 1DA5 |
| 10123 | 03000301 | record 13 chip 4, one draw, 1DA5 -> 1D58 |
| 10640 | 03000501 | Slot-In entry, two draws, 1D58 -> 92D1 |
| 10641 | 03000502 | next frame |
| 10711 | 03000000 | 70 frames of 03000502 end |
| 10712 | 03000301 | record 1 chip 52, one draw, 92D1 -> F9A1 |
| 11074 | 03000301 | record 16 chip 1, two draws, F9A1 -> 18F4 |
| 11414 | 03000301 | record 4 chip 36, two draws, 18F4 -> 2578 |
| 12071 | 04000301 | record 8 chip 85, opponent HP 20 -> 0 |

The two entry draws have LR 0x0802EDEB and 0x08033C2B (the second is new;
the first is the ordinary draw site).  They are two draws; the ordinary
action that follows at 10712 is one draw.

A no-slot control sets the opponent gauge byte at 0x0200B99B to 59 at frame
10639 (before the frame).  The 10640 event disappears: stage stays 03000301
and the word follows the R13 prediction 1D58 -> 9C56 (record 1, one draw).
At 60 or more the slot branch appears.  This is a hard boundary from the
intervention: 59/60 no, 60/60 yes, 59/59 no, 60/64 yes.

## 2. Gauge storage and growth

The two slot-in gauges are two adjacent bytes in the battle stage record:

- 0x0200B99A = stage + 0x18A = player gauge.
- 0x0200B99B = stage + 0x18B = opponent gauge.

Both start at 0.  Each resolved action of either side adds 5 to both bytes.
The field phase and selection do not change them.  The baseline sequence is
0,5,10,15,20,25,30,35,40,45,50,55,60,65,70 over its first 14 actions.
The 184 control is the same.  Values of 95 occur in the mirror route.

- L or R press (player) reads the player gauge and sets 0x0200B99A to 0.
  The press branch in gBattleStageState3 at 0x08028A3C checks the byte
  against >4 before it accepts a press.  The first accepted press in our
  scan was after the first action, when the gauge read 5; no press from
  index 0 to 12 was accepted.
- The automatic opponent entry sets 0x0200B99B to 0.  The boundary is at
  least 60: an intervention at 10639 with 59 stops the entry and 60 starts
  it.  This is not the same threshold as the player press branch.
- Both operations reset a gauge to zero.  No subtract remains.  No other
  state cost was seen at the entry frame itself.

## 3. The entry has three observed live-word outcomes

At frame 10639 the word is 1D58.  Changing only 0x020070F8 gives three
results after one frame:

| live word before | draws | word after | stage after | class |
|---:|---:|---:|---|---|
| 1D58 | 2 | 92D1 | 03000501 | entry, sub2 5, sub3 1 |
| BEEF | 2 | 5A91 | 03000501 | entry, sub2 5, sub3 1 |
| F585 | 2 | AF37 | 03000504 | entry, sub2 5, sub3 4 |
| 92D1 | 2 | 09A4 | 03000504 | entry, sub2 5, sub3 4 |
| 1234 | 2 | 7A4C | 03000504 | entry, sub2 5, sub3 4 |
| 7777 | 2 | 61D7 | 03000504 | entry, sub2 5, sub3 4 |
| 1111 | 2 | 61E1 | 03000504 | entry, sub2 5, sub3 4 |
| 0000 | 1 | E4C3 | 03000301 | no entry |
| FAA6 | 1 | 22A9 | 03000301 | no entry |
| AF37 | 1 | F72F | 03000301 | no entry |
| D7D1 | 1 | F9FA | 03000301 | no entry |
| FFFF | 1 | DFC3 | 03000301 | no entry |

The three classes are: no entry (one draw at 0x0802EDEB; the normal next
action), an entry with sub3=1 (two draws), and an entry with sub3=4 (two
draws; the baseline/184 success chain).

### 3a. Decoded live-word rule at gauge 60

Let v1 = nxt(word) and v2 = nxt(v1).

- No entry iff v1 % 100 >= 50.  One draw only; word becomes v1; stage 03000301.
- Entry iff v1 % 100 < 50.  Two draws; word becomes v2; opponent gauge 0 -> 0.
  - sub3 = 4 (stage 03000504) iff v2 % 100 <= 80.
  - sub3 = 1 (stage 03000501) iff v2 % 100 >= 81.

All 26 measured words match this rule.  Four new boundary words confirm the
two cut points: A5D4 (v1%100 49, v2%100 83) -> 03000501; 72D4 (50, 63) ->
03000301; 0C59 (17, 80) -> 03000504; 21AF (32, 81) -> 03000501.  The same
formula is in the sample with v1, v2, r1, r2 and b2/b3 for every word.

The sub3 cut point depends on the opponent gauge.  A 21-byte table at
0x08150EBC is loaded at stack+0xC (0x08033B50, length 0x15); the compare at
0x08033C38 uses table[gauge/5]:

[0,10,20,22,25,30,38,48,59,67,73,77,81,84,88,91,93,95,96,97,100]

For gauge 60..109 sub3=4 iff v2%100 < table[gauge//5] (so at gauge 60 the
cut is 81: r2<=80 is 4 and r2>=81 is 1).  This was frozen before a blind
228-case grid (gauges 60..105, twelve r2 values): all 228 matched.  The
gauge 0..59 range does not enter because the >=60 gate fails.  At gauge
>=110 the decision turns erratic (110: almost all 1; 140: all 4; 200:
large r2 1; 255: all 1); that range is not modelled.  The second draw
(0x08033C2B) leads to a 0-99 roll at 0x0804DBF0 and the compare at
0x08033C38; the first is 0x0802EDEB.

### 3b. Trigger read correction and key duration

The gauge pair is [player, opponent].  After frame 12004 on the mirror
route the pair is [90, 25]: the opponent gauge (0x0200B99B) is 25 < 60, so
the automatic gate is closed.  This is not a counterexample.  An earlier
round-14 note read the player gauge 90 by mistake; the 12004 observation
is consistent with the opponent-gauge >= 60 gate.  Automatic entry therefore
reads 0x0200B99B only (a probe with player gauge 4 and opponent 60 still
enters; player 60 and opponent 4 does not).

Candidate trigger: after any action, if the opponent gauge is >= 60, run the
v1 test on the current word.  This fits all four observed entries: 10640
(opp 60, word 1D58, n1=22), baseline 10242 (opp 70, word F585, n1=43), 184
9090 (opp 60, same word), mirror 9741 (opp 65, word F72F, n1=43).  It also
fits the non-entries: mirror 8754 (opp 60, word F39D, n1=53) and 12004
(opp 25).  After an entry the opponent gauge resets to 0 and grows again
by 5 per action.

Key hold: at frame 3040 holding L for 1, 2, 3, 5 or 10 frames all give the
same 3355 03000501 and player gauge -> 0.  Duration did not change
this result in that range.  One frame is enough.

### 3c. Suppression trial at 9740

Load the mirror snapshot at 9740 (just before the 9741 success entry), set the
opponent gauge 0x0200B99B to 0, and resume to 12650.  No 05xx or 04xx stage
appears.  The 9741 entry is removed and the rest of the schedule changes.  This
confirms the opponent-gauge gate at this point.

## 4. Slot-In success state chain

Baseline turn 2, after the normal 9555 action: 10242 03000504, 10243
03000505, 10341 03000506, 10342 03000507, 10420 03000000, 10421 03000301
(the record 21 action).  The 184 control: 9090 03000504, 9091 03000505,
9163 03000506, 9164 03000507, 9242 03000000, 9243 03000301 (record 22).
The primary turn-3 entry 10640 only reaches 03000501 -> 03000502 -> 03000000
and returns to the ordinary action 10712.  So 03000501/03000502 is not the
same sub-chain as the baseline 03000504...03000507.

## 5. Player input L and R

Tested on the baseline route at frame 3040 (A press index 20): press L for
one frame in place of A.  The state becomes 03000501 at 3355, 03000502 at
3356, 03000000 at 3426, 03000301 at 3427.  Player gauge 0x0200B99A falls
5 -> 0; opponent gauge 0x0200B99B stays 5.  No new record HP or SP change
appears.  The next ordinary action (record 12) is at 3427 instead of 3355.
R at the same frame and L+R together give the same sequence and the same
gauge change.  No priority between L and R was observed on this pair.

A scan of A-press indices 0..70: 0..12 do not enter; 13..70 all enter the
03000501 branch after the appropriate action.  This is a broad range in
this schedule because the player gauge is already 5 after the first action.
The old "short window" note used a different press convention.  Key hold
duration was not fully swept; one-frame holds were used.  L/R entry in
this test does not produce a subsequent extra record action.

## 6. Records 20, 21 and 22 at frame 2419

| record | tag | chip | HP | SP | AP | w6 |
|---:|---:|---:|---:|---:|---:|---:|
| 20 | 0x5501 | 1 | 60 | 150 | 60 | 0x0000 |
| 21 | 0x5910 | 16 | 120 | 40 | 10 | 0x0020 |
| 22 | 0x5501 | 1 | 60 | 150 | 60 | 0x0000 |

Baseline turn 2 uses record 21 (chip 16 MiniBomb).  Its action at 10421
spends SP 40 -> 0 and does 10 to the player Navi and 10 to each selected
player program (0: 40->30, 2: 120->110, 5: 10->0).  The 184 control uses
record 22 (chip 1); its action at 9243 takes two draws, SP 150 -> 0 and
does 60 to the player Navi with no chip HP change.  Record 20 was not the
target of an observed insertion.  A successful insertion is an extra
action after the normal tail (record 11 then -1); it does not replace a
selected action and spends its own SP.  The primary turn-3 entry has no
following record action; that class is recorded but not explained.

### 6a. Which record the insertion uses

Probe from the frame-10241 pre-entry snapshot (baseline, opponent gauge 70):

| change | entry | inserted action |
|---|---|---|
| none | 10242 | 10421, record 21 (chip 16), SP 40 -> 0, 10 to player Navi and to records 0, 2, 5 |
| record 21 := chip 23 | 10242 | 10421, record 21 SP -> 0, word CF97, no Navi damage |
| record 22 := chip 16 | 10242 | 10421, record 21 (chip 16) still used |
| record 19 := chip 16 | 10242 | 10421, record 21 still used |
| records 19..24 := chips 23..28 | 10242 | 10421, no record SP change and no damage |

Follow-up probes on the same snapshot:

| change | result |
|---|---|
| record 21 SP = 0 | entry still happens (03000504 chain); no inserted action |
| record 21 SP = 1 | inserted action at 10421, SP 1 -> 0 |
| record 21 SP = 40 (control) | inserted action at 10421, SP 40 -> 0 |
| record 21 SP = 150 | inserted action at 10421, SP 150 -> 0 |
| only record 20 or 22 or 23 has SP | no inserted action |

So the inserted action always uses **record 21** in this route, and it needs
record 21 SP > 0.  It is not a highest-SP or next-record choice.  The 184
control uses record 22 (SP 150, chip 1); record 21 there has SP 40 but is not
used.  The code that picks 21 in one route and 22 in the other is not decoded.
The disassembly at 0x08033C58 reads the effect-word nibble of `[stage+0x194]`
and `[stage+0x196]` and then calls 0x0800EAA8 with a table from
0x082A8BF4[0..5]; those six tables hold text or record pointers and did not
change the choice in the probes.


## 7. Open

The sub3 cut point depends on gauge and its full table is not mapped.
The record that the insertion uses is not decoded.  It is not a fixed index:
changing record 21 changes the inserted action, and a full set of distinct
chips suppresses it (section 6a).
Key duration and frame-level windows for both buttons are only sampled.
The 03000501 branch's 0x0200B959 = 0x0b and +0x1a4 values differ from the
success baseline; their meaning is unknown.
