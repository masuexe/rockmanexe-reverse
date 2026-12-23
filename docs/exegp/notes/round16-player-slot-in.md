# A89J player Slot-In input and full gauges

Measured 2026-12-22 with the Japanese A89J image using the frame counter in
`scripts/exegp_dyn.py`. The [initial L probe](slot-in.md) observed a changed
battle trace. These tests separate the key press, entry and attack.

## Reproduction

Use disposable copies and the [round 14 capture](https://github.com/masuexe/rockmanexe-reverse/blob/211f5ac/scripts/exegp_round14_capture.py)
through `base(c)` and `to_sel(c)` at frame 2419. Install catalog records
in the following order with zero-filled records for empty positions.
Set both defense bytes at 0x0200B818 and 0x0200B819 to 89. Use field 0,
pre-selection word E2EA and a one-frame A pulse at 2420 + 31k.

| Side | Record indices | Navi, ordinary slots 1–9, R, L |
|---|---|---|
| Player | −1 through 10 | 200,1,0,7,0,0,19,23,0,0,4,9 |
| Opponent | 11 through 22 | 200,1,0,7,0,0,19,23,0,0,0,0 |

Record i begins at 0x0200B83C + 12i. Reported frames are **after** the
key mask ran for one frame. All stage strings are bytes at 0x0200B810 in
memory order. The live word is at 0x020070F8.

## Button and timing

Starting from the same no-input run, try one extra R or L pulse on each
frame 2805–3140 separately. Both keys register on 2807–3136 inclusive
and 3138–3140. Frame 2807 resolves the first attack and frame 3138 the
second. A pulse on 3137 leaves the first gauge intact. A pulse on 3138
registers after the second attack has advanced the word to E33D. This
scan only bounds the first action window.

At frame 3135, with the player gauge set to 65 and a single button pulse,
the following bytes change relative to the unpressed control.

| Address | R | L |
|---|---|---|
| 0x0200B99A | 65 → 0 | 65 → 0 |
| 0x0200B99C | 0 → 65 | 0 → 65 |
| 0x0200B9A4 | 0 → 0x10 | 0 → 0x01 |
| 0x0200B9AC | 0 → 0x10 | 0 → 0x01 |

R selects record 9 and L selects record 10. Emptying the requested record
blocks the press even when the other record is populated. L+R takes L
when both are populated and does nothing when L is empty and R is populated.
A zero-SP or zero-HP record can register and enter but cannot attack.
The first accepted gauge in the 4/5 probe is 5.

## Outcome at the next decision

On frame 3135, apply L with gauge g set to each multiple of 5 from 5 to
100. On frame 3137, immediately before the decision, replace the live word
so its next draw is v, testing every v from 0 through 99 independently.
All 2,000 entries advance exactly one draw to v. Stage 03000504 occurs
for v below the corresponding cutoff and 03000501 otherwise.

| g | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | 45 | 50 |
|---|---|---|---|---|---|---|---|---|---|---|
| cutoff | 10 | 20 | 22 | 25 | 30 | 38 | 48 | 59 | 67 | 73 |
| g | 55 | 60 | 65 | 70 | 75 | 80 | 85 | 90 | 95 | 100 |
| cutoff | 77 | 81 | 84 | 88 | 91 | 93 | 95 | 96 | 97 | 100 |

This agrees with table 0x08150EBC indexed by saved gauge divided by 5.
With the original word 7CCD the draw is E533 (residue 75). Either key
at gauge 5 yields 03000501 at 3138 followed by 03000502 at 3139,
03000000 at 3209 and the pending opposing cannon at 3210 (word 1534).
Gauge 65 instead yields 03000504 and the chosen player attack.
Changing only 0x0200B99C on frame 3137 from 5 to 65 or vice versa swaps
the two outcomes for either key without changing the E533 draw.

With opponent gauge 75, record 21 = 16, record 22 = 1 and pre-decision
word 175C, a pending player press takes priority on this decision. The
word advances to B038 (residue 12), opponent gauge stays 75. At player
gauge 65 the selected attack spends SP on frame 3384 (word FC34). At
gauge 5 the opponent's pending cannon acts on 3210 (word E8B0).
Both paths leave gauges 5/80 after the attack.

## Natural KO control

With no gauge or word edits, at 11363 the player has just fired the charge
shot, HP is 170/20 and gauges are 75/75. A single R or L on 11364 clears
only the player gauge. The word stays 175C until 11911, when entry consumes
one draw to B038. On 12157 the chosen record spends SP (R 180 → 0 or
L 90 → 0), HP becomes 170/0, gauges 5/80, stage 04000301 and word E8B0.
Without the press, the opposing charge shot instead leaves HP 120/20
and gauges 80/80 at 11911, also at E8B0.

## Full gauge

For a longer control replace all 18 ordinary records with chip 16. Keep
the same opening, sockets and pulse schedule. No player key is pressed.
The two gauge bytes are 0x0200B99A and 0x0200B99B.

| Action | Frame | Gauges | HP | Word |
|---|---|---|---|---|
| 19 | 15848 | 95/95 | 320/330 | 9EA3 |
| 20 | 16561 | 100/100 | 320/320 | 13DD |
| 21 | 17305 | 100/100 | 310/320 | A7CD |

The natural maximum is 100. Off-grid probes at frame 3138 add 5 below
100 (96 → 101, 99 → 104) and leave 100, 101 and 104 unchanged.

Restore the long control at 17304. Install opponent record 21 = chip 16
and set word 0C28. The two draws are AC00 and E41F (residues 32 and 99).
At frame 17305 opponent gauge 95 gives 03000501 while 100 gives 03000504.
Both reset only the opponent gauge. This distinguishes the final two rows
of the cutoff table.

## Registration and simultaneous entries

Repeat the 3135 R input with player gauge 5 (short) or 100 (success).
At frame 3531, a second R pulse leaves the gauge at 5 while L clears it.
R also fails on fresh branches at 3651, 4641 and 7001. A short entry
locks the socket even though record 9 retains SP 180.

For the opponent, install chips 16 in records 21 and 22 and force 175C
before the decision with gauge 60 or 75. This registers L or R respectively.
Restore the resulting state at frame 3400 and supply 175C again. The
following decisions distinguish prior registration from an unregistered
record with no SP.

| Registered | Second gauge | Next decision | Byte 0x0200B9A8 |
|---|---|---|---|
| L | 60 | ordinary action | 03 |
| L | 75 | R entry | 23 |
| R | 60 or 75 | L entry | 32 |

When R was registered and L is empty, restoring R's record SP alone
does not enable a second R entry. An initial short L entry at gauge 60
and word 1D58 also blocks a second L at 60 and permits R at 75.

To exercise both sides in one gap, give the player gauge 100, opponent
gauge 75, press R at 3135 and set word 0002 at 3137. Player entry at
3138 reaches EEC3. Opponent entry at 3384 reaches 0545 **before**
either socket attacks. Compare the two R records by observing SP changes.

| Player chip | Opponent chip | First spent | First word | Second word |
|---|---|---|---|---|
| 4 | 16 | player | 3DDE | 3AF9 |
| 16 | 4 | opponent | 3DDE | 3AF9 |
| 4 | 4 | opponent | 3AF9 | C1EA |
| 16 | 16 | opponent | 3AF9 | C1EA |

The faster chip acts first. Equal speeds on these neutral records add one
draw to the first attack. In a control with player gauge 5 and chips 4/16,
the short player entry still allows the opponent entry (3210, word 0545)
and attack (3353, word 3DDE).

## Fourth-turn control

Use the opening above but copy the player sockets 4/9 to the opponent.
The opponent L entry at 9999 reaches E32D. Its attack at 10142 reaches
C533. After the player charge shot at 11198, HP is 140/70, gauges 75/15
and word 5B07. A single R on 11199 resets only the player gauge. Entry at
11756 reaches 078B and the attack at 12002 reaches 9BE9 with HP 140/40
and gauges 5/20. Settlement at 12531 advances to 71CF.
