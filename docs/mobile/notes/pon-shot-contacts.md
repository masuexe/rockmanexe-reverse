# PoN straight shots and damage

Checked the JP and English versions of `app.Attack`, `app.Waza` and `app.Ene`. This covers the unmodified base normal and charged shots and the Cannon family, outside time stops. The player input and spawn timeline is in [player updates](pon-player-updates.md) and [Cannon timing](cannon-chip-data.md).

## Distinguish spawn from contact

Entry 23 gives base power at bytes 2–3 of each eight-byte Tip record and the Waza index at byte 7. Entry 24 has 265 eight-byte records. Waza byte 6 selects a 12-byte pattern in entry 25. Byte 7 bits 3–4 supply the flinch mode. Entry 25 contains 227 patterns. `Attack.KouSet` reads three big-endian words and unpacks each from its low byte. Parameter 5 is the first eligible move count. Parameter 6 is the window length, with zero meaning no upper bound before the effect ends.

`BattleMain` calls `HitGo(-1)`, `Move(1)`, then `HitGo(0)` before drawing. A new projectile starts at count zero, and `Move` increments the count before the second contact pass. In these cases the effect ends on the draw following its last eligible contact. The timing below counts the update accepting the action as zero.

| Attack | Tip | Waza | Pattern | Power | Spawn | Contact | Flinch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Normal | 0 | 67 | 41 | 1 × attack level | 0 | 1 | No |
| Charged | 1 | 72 | 41 | 10 × attack level | 0 | 1 | No |
| Cannon family | 2–4 | 0 | 0 | 40, 80, 120 | 4 | 7 | Yes |

`Attack.HitSet(1)` starts one cell ahead. `HitCheck(0)` scans the launch row in facing order to the edge and stops on the first accepted contact. Holes do not block these records. `Ene.Hit` rounds half damage up on terrain 7. On an ordinary susceptible target a surviving mode-1 hit sets pause to 15 and invulnerability to 30. A lethal hit calls `Syoumetu`, sets HP to zero and starts deletion. A nonlethal buster hit leaves both timers unchanged.

The English build adds `Attack.powBasMax`. With `bas_max_flg != 0` and `rank_flg == 0` it multiplies only the normal shot by 100 after level scaling. The table uses the default rules.

## Isolated JVM check

For each build a local harness passed entries 23–25 into the original Waza and Attack methods, ran both contact passes, movement and draw, and used the original Ene damage handler. The harness supplied a stationary unarmoured target at (4,1), a shooter at (1,1), and synthetic effect sequences with the verified lengths of one and four steps. No graphics or player save were required.

At level 1, 100 HP dropped to 99 or 90 on the update after buster creation. A level 5 charged shot against terrain 7 left 75 HP. A charged shot against 3 HP ended at zero. Cannon left 60 HP three updates after projectile creation, with pause 15 and invulnerability 30. Both builds agreed. Simultaneous PvP resolution is a Saito rule outside this check.
