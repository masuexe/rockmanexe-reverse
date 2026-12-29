# PoN player updates

Checked PoN JP 1.00.00 and the English build. The movement trace covers the grounded base form without skills, time stops, barriers or lethal damage. Offsets below refer to JP bytecode. For the animation directory see [sprite tables](sprite-tables.md).

## Input and movement

`Rock.init` places the player at (1,1). `CpCanvas.BattleMain` accepts a direction only when both `joutai` and `move_flg` are zero. Direction flags 1 through 4 select left, up, right and down. The two movement phases retain the idle animation.

- On the input update, `Rock.Move` at 408–508 calls `Check` in departure mode and adds five to the flag. A failed check suppresses the effect but still leaves the flag pending.
- On the next update, offsets 181–285 check the destination again in landing mode. This check determines the position. The normal player requires a cell inside the field with `jin == 0`, `jou > 0` and no blocking occupant. `StBom` handles a special object exception. `BtPanel.NoChara` converts a vacated cracked panel (2) to a hole (0) for a grounded player. Plain ground is 1.
- Landing on ice (5) can rearm the direction during the landing update if the next cell passes the check. The water form skips this continuation.
- `Rock.Action` at 28–44 queues an action while a direction is pending. The retry at the beginning of `Rock.Move` precedes the landing check. An action requested during landing therefore starts on the following update if no new movement takes priority.

## Base buster

`BattleMain` at 4311–4577 uses a threshold of `42 - 5 * cha_lv`. At the starting level of 1, 37 held updates followed by release give a normal shot. At 38 the counter has exceeded the threshold and release selects a charged shot. Release sets the counter to −4, so the next four updates only increment it toward zero. The charging effect begins on the fifth held update.

In both samples entry 23 has 213 eight-byte records. Byte 7 of rows 0 and 1 selects attack records 67 and 72 respectively in entry 24 (265 eight-byte records). In each attack record byte 3 selects motion 2, and the low six bits of byte 0 give a wait of zero. Thus the ordinary and charged shots both spawn on the update accepting the action. The next draw reaches idle one update later, after input processing. See [Cannon timing](cannon-chip-data.md) for the separate delayed shot case.

## Normal flinch

`Rock.Hit(1, damage, element)` gives 30 invulnerability counts and a 15-count animation pause. It clears pending movement and the current attack windup, then selects motion 1. `Rock.Move` at 769–797 decrements both counters before normal attack contacts. `Rock.Draw` at 166–199 tests the previous pause count before storing the current one. With the one-step hurt pose, an impact after movement on update 0 yields the hurt pose through update 16. Update 17 draws idle, 18 accepts a new direction and 30 accepts another normal hit.

## Isolated JVM check

Ran the original `Rock` methods in each JAR with synthetic one-step sequences and test doubles for panel data, attack creation and drawing. Each 37-update run compared position, motion, shot creation, accepted hits and remaining invulnerability to the Rust trace. This checks the player methods in isolation. The button threshold comes from reading `BattleMain`.

| Update | Input or observation |
| ---: | --- |
| 0 | Request right from (1,1). |
| 1 | Request a normal shot before moving. Land at (2,1) with the request still pending. |
| 2 | Create one shot from (2,1). |
| 3 | Return to idle. |
| 4 | Accept a normal hit after movement. |
| 21 | Return to idle with 13 invulnerability counts left. |
| 33 | Ignore a second hit with one count left. |
| 34 | Accept a fresh hit and reset to 30. |

## Additional JP player damage checks

These JP 1.00.00 observations concern `Rock.Hit(III)Z` after contact. The comparison ran the original class on a JVM with a minimal canvas fixture and no active buster object (`bas_no = -1`). A separate Rust test decoded the four player methods from the same class and initialized motion and wait data from the ScratchPad. Both agreed on the return value and nine state fields for 12 cases. All observations below are before the next movement update.

| Condition | Observed result |
| --- | --- |
| 5 damage on panel 7 | HP 100 → 97. Fractional damage rounds up. |
| Mode 1, power 40, one invulnerability count | Refused. With time stopped the same contact succeeds, HP becomes 60 and the 30 counts go into `tmp_muteki_cnt`, leaving `muteki_cnt` zero. |
| Mode 1, power 40, barrier 80 | Accepted. Barrier falls to 40, HP stays 100 and there is no pause. Barrier destruction was outside the comparison. |
| Mode 1, power 40, `skill_kouka[5] = 1` | HP becomes 60. Pause stays zero and the motion remains idle. Invulnerability still becomes 30. |
| Mode 1, power 120, `skill_kouka[8] = 1` | From 100 HP the player survives at 1 HP. A separate hit of power 40 starting at 1 HP still deletes the player. |
| Lethal hit without survival | `Rock.Syoumetu` sets `CpCanvas.over_cnt = -1`. Deletion, pause and invulnerability each read 16, and HP ends at zero. |

For the hurt pose, `Rock.MoveSet` populates the motion rows and `Rock.AniSet(1)` selects motion 1 with `ani_pt[0] = 2`. The fixture does not advance the full battle loop or test attacks that create extra effect objects.
