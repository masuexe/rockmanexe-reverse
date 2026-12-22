# A89J round 14 — KO and battle-end boundary

This note records the end probes made after the 200/200 mirror route and the
field-phase lethal tests.  It is supplementary to
[round14-mirror-navi.md](round14-mirror-navi.md).

## 1. The normal KO (mirror route)

The mirror route reaches opponent HP 20 and word 163D at the turn-3 action
record 3 (chip 5).  At frame 12660 the action takes two draws 163D -> E32D
and sets opponent HP 20 -> 0.  The same frame stage word changes from
03000301 to 04000301.  HP is 10/0.  At 12661 stage 04010301.  So in this
normal case the result stage 04010301 is one frame after the HP reaches 0.

The following end state words include 04010300, 04010000, 04020603,
04020605, 04020606, 04020607, 04020608, 04020609, 04020000, 04030000,
04040000 and 00000000 at 13522.  The word changes after the KO are at
13396 (3 draws, F535) and 13775 (1 draw, ED8D).  So the post-KO state
machine still consumes random numbers.  The word at 12660 is the last
turn action (2 draws).

## 2. Field-phase lethal is not an immediate end

At frame 6149 of the primary 188+31 route the field is 6.  Set Navi HP and
advance one frame.  The field phase changes:
5/5 -> 0/0; 5/100 -> 0/80; 100/5 -> 80/0; 20/20 -> 10/10; 21/21 -> 1/1.
All have stage 03000301 after 6150.  The battle does not end there.  In the
5/5, 5/100 and 100/5 cases the stage first becomes 04000301 at 7085, which
is the next turn's first action time.  Then 7086 is 04010301.  So the end
condition is checked at the action loop, not inside gApplyFieldPhase.
The both-zero case takes the defeat-like tail (0402060b ...), not the
winner route (04020603 ...).

## 3. All selected program HP at zero does not end the battle

At the frame-2419 baseline snapshot set HP to 0 in records 0, 2, 5, 12,
14 and 18.  Run 5000 frames.  No 04xx stage appears; the stage returns to
03000301 and HP after 5000 frames is 380/430 (the Navi actions continue to
change HP).  So chip/program HP zero alone is not a win condition.

## 3b. The turn limit is 10

With both Navi records set to 30000 HP at the frame-2419 mirror snapshot, the
battle cannot end by damage.  The turn counter (0x0200B82C) advances 1, 2, ...,
10 and the battle ends at frame 35068 (the 04010000 stage appears at 35407).
The end path is the win tail: 04000301, 04010301, 04010300, 04010000,
04020603, 04020605, 04020606, 04020607, 04020608, 04020609, 0402060a,
04020000, 04030000, 04040000, 00000000 at 35687.

The same tail appears for three HP pairs: 30000/30000, 30000/20000 and
20000/30000.  The result record at 0x0200517C differs between them (the first
four bytes are 94 6b, 84 44 and 94 6b), so the record carries state, but this
run did not find a defeat tail at the limit.  Both-Navi-zero is the only
observed defeat path (section 2).  The exact winner rule at the limit is not
decoded.

Do not use a 1 HP pair as a cap probe: HP 1 dies to the first hit (3138 when
the player is 1 HP, 2807 when the opponent is 1 HP) and the tail is then the
ordinary KO win path.

The turn boundaries in this run are 2420 (1), 6549 (2), 10765 (3), 14366 (4),
18670 (5), 21553 (6), 24379 (7), 27598 (8), 29830 (9), 32620 (10).


## 4. Probes not yet made

The turn-limit branch, a simultaneous lethal action hit, the reward and
settlement text boundary, and the exact result-record fields at
0x0200517C are not decoded.  The result record 0x0200517C changes at
12660 -> 12661 (byte +0x0A 0x19 -> 0x1A) but its meaning is open.
