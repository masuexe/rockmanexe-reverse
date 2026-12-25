# Round 39 — Neutral R/L Slot-In across all eight verified Navis

Verified 2026-12-24 on A89J. On field 0, all 64 ordered pairings of
the eight verified Navis (200, 201, 203, 208, 209, 210, 211, 239)
share the same manual player Slot-In registration, automatic opponent
Slot-In check (`R >= 70`, `L >= 60`, 50% roll, cutoff table `08150EBC`)
and socket combat resolution, including alongside Barrier (145) and
swords (36–38) in ordinary slots.

## Socket HP cleanup timing with unused Barrier expiry

When an unused Barrier (145) expires at the end of turn `N + 1` after
a socket was registered on turn `N`, the two settlement steps stay
separate in A89J:

- First, the unused shield expires on a `03000301` event that consumes
  1 draw and leaves registered socket HP untouched.
- Next, `RestoreTurnRecords` (`0x0802D32C`, stage `02000000`, 0 draws)
  restores selected SP and clears the previous turn's registered socket
  HP to `0`.

Example (`000A`, field 0, NormalNavi 239 vs Roll 201, both with 145 in
slots 1–2 and `[16, 1]` in R/L):

| Frame | Turn | Stage | Event | Word | Chip HP changes |
|---|---:|---|---|---|---|
| 11570 | 4 | `03000504` | Opponent enters R | `A4E7 -> D0CB` | `[]` |
| 11723 | 4 | `03000301` | Opponent R attacks (absorbed) | `D0CB -> DBD7` | `[]` |
| 15104 | 5 | `03000301` | Unused Barrier expires (1 draw) | `7F9E -> FA41` | `[]` |
| 15116 | 5 | `02000000` | SP restore & socket cleanup (0 draws) | `FA41 -> FA41` | `[21: 120 -> 0]` |

On turn 10, `RestoreTurnRecords` (`0x08028DC6`) executes immediately
before `BattleTimeUpDecision` (`0x08028DDC`), so cleared R/L sockets
from both insertions and short entries count as destroyed chips in the
verdict.

## Barrier and socket interactions

- A Barrier absorbs any inserted attack that passes accuracy —
  including Navi-only (`1`, `85`), Rear (`7`), All (`19`) and Random
  (`23`) — consuming the shield and skipping the random target draw
  for Random-target chips (`23`–`25`, `32`).
- A missed inserted attack preserves the active Barrier for subsequent
  attacks in the same turn.
- Simultaneous player and opponent insertions across non-MegaMan Navis
  (including mirrors and mixed pairings with Barrier or swords) resolve
  in the same order: player entry (1 draw), opponent entry (2 draws),
  then both inserted attacks ordered by normal initiative.

## Coverage

65 natural A89J captures (2,580 records: 35 KOs and 30 turn-ten
verdicts) verified across:

- All 7 non-MegaMan mirrors (automatic opponent entry, simultaneous
  manual entry, turn-2 post-selection and turn-1 manual presses).
- 26 cross-Navi pairings in both orientations with neutral single-hit
  R/L sockets across Navi-only, Rear, All, Random and chip 85.
- 14 Barrier and sword (36–38) matchups with R/L sockets, including
  shield expiry separating from turn-N+1 socket HP cleanup.
- 4 dedicated turn-ten Barrier + socket verdicts verifying `Destroyed`
  counts (result bytes `0x11` and `0x21`) and `HpLost` verdicts
  (`0x12` and `0x22`).
