# A89J round 24 — Barrier against swords and Navi 203

Verified on 2026-12-24 in mGBA with Japanese A89J, field 0. These are
natural turn-one actions after the [round 20 opening](round20-navis.md).
All R/L sockets are empty. The evidence for protection is the next
attack's damage and draw count. No shield flag was read or written.

## Distinguishing a miss from absorption

Put 145 in the defender's first slot and a sword in the attacker's first
slot. Leave all other slots empty. Barrier spends 200 SP at frame 2807
and takes one draw. At 3230 both a miss and a blocked hit spend the
sword's SP and leave every HP record unchanged. They also leave the
generator at the same **draw count** for a given sword.

- 36 and 37 use two draws, the second for accuracy.
- 38 uses three. Draw two selects the [variable branch](round22-variable.md)
  modulo four, draw three checks its accuracy.
- A roll of `word % 99 + 1` through `100 + accuracy - defense` consumes
  protection. The next attack by the same side damages the defender.
  One point over keeps protection for that attack. Neither sword outcome
  takes the additional random target draw seen on an unprotected hit.

The table gives initial selection seeds in hex. Each pair is the exact
cutoff followed by cutoff + 1. In the first series 200 attacks from the
left against 200 (defense 89). In the second, 200 attacks from the right
against 203 (defense 93). The next action starts at 3851 after absorption
and 3665 after a miss in all 24 runs. The attacking 200's subsequent shot
takes 50 HP in each cutoff case and zero in each cutoff + 1 case.

| Sword | Cutoff vs 200 | Seeds vs 200 | Cutoff vs 203 | Seeds vs 203 |
|---|---:|---|---:|---|
| 36 | 81 | 0145 / 0091 | 77 | 013B / 0163 |
| 37 | 72 | 0008 / 0352 | 68 | 01A7 / 03AA |
| 38 branch 0 | 76 | 095C / 04EF | 72 | 0006 / 09B6 |
| 38 branch 1 | 83 | 05A2 / 053E | 79 | 0EEE / 0169 |
| 38 branch 2 | 83 | 0151 / 0226 | 79 | 0022 / 02FA |
| 38 branch 3 | 85 | 07A8 / 0EEA | 81 | 0149 / 073A |

## Navi 203 as a second probe

Replace the left attacker with 203 (550 HP) against 200 with 145.
The same sword cutoffs now separate four and five draws by 203 itself.
A shielded 203 attack stops after draw four. An unshielded attack takes
the [fifth target draw](round21-navis.md) and deals 60 to the Navi.
Here are the word and opponent HP immediately after that attack.

| Sword | Seed | After sword | 203 draws | After 203 | Opponent HP | Slot 1 HP |
|---|---|---|---:|---|---:|---:|
| 36 | 0145 | 7FEE | 5 | 2679 | 440 | 60 |
| 36 | 0091 | 927F | 4 | 2B0E | 500 | 120 |
| 37 | 0008 | 2AD1 | 5 | 9384 | 440 | 60 |
| 37 | 0352 | A5CC | 4 | FCA3 | 500 | 120 |
| 38 | 07A8 | CB5B | 5 | ACAC | 440 | 120 |
| 38 | 0EEA | F7D5 | 4 | ABE8 | 500 | 120 |

With an empty 203 grid against 200 with 145, seed E2EA in either
orientation gives 9762 → E33D at 3230. SP falls from 40 to zero and no
HP changes. With 203 on the right and seed 0366, 1BB4 → 2141 takes
four draws even at roll 99. The same 203 without a shield facing it
in turn two of the left E2EA run deals 60 at 4667 (3A58 → 8F0F).

For a simultaneous control put 145 in slot 1 and 38 in slot 3 on two
200 grids, seed E2EA. Both shields arm (B957 → CEB8 → 7CCD).
The right sword acts first at 3665 (four draws including the tie, E82D),
then the left at 4285 (three draws, FAA6). Neither damages anything.
The next two charge shots each deal 50 to the opposing Navi and its
slot 3 at 4905 and 5462. Both shields have been spent independently.

## Reproduction

Use the disposable test save and image identified in
[round 22](round22-variable.md#1-reproduction). In
`scripts/exegp_round20_navis.py`, call `opening` with the table seed,
then `install` at frame 2419 with the two `side` records described above.
Use `capture` with limit 55001 and the standard one-frame A pulse at
2420 + 31k. Frames refer to the counter after each runFrame. Read the
word at 0x020070F8 and compare HP/SP changes in the records at
0x0200B83C + 12 × (12 × side + slot − 1). No post-install edits are
needed. These observations cover chip 145 only, with no elemental field,
other protection type or socket insertion.
