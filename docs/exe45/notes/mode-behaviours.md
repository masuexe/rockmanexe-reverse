# EXE4.5 operated mode behaviours (`BR4J`)

Read 2026-12-14 from `BR4J`. The idle's first state adds 3 to operation-state `+0xB` and shifts that left by 2 before indexing `0x080B8044`. Values 0, 1, 2 and 3 of `+0xB` are therefore the four routines at `0x08027BBC`, `0x08027CAC`, `0x08027DA8` and `0x08027E98`. A value of `0xFF` does not add 3: the idle uses `+6` instead, unless the halfword at `+0x16` is not 0, in which case the index is 0.

`0x08024806` reads the halfword at the confirmed hand's `+2`. It returns `0xFFFF` when the halfword at AIData `+0x3A` is not 0, and when `0x080139EE` has bit `0x1000` set. Each of the four routines leaves the mode when that result is neither `0xFFFF` nor its own chip: it stores 4 at `+0xA`, 0 at `+0xC` and `0xFF` at `+0xB`, then calls `0x0800C71E`.

`0x08024D04` is what starts one. It stores `r4` at `+0xB` and a halfword at `+0x2E`: `0x1E0` when flag `0x1E30` is set, `0x168` when the flag is clear. The caller is index 14 of the table at `0x080B5D94`, used when the byte at AIData `+0x70` is 0. `r4` there is the word at that object's `+0xC`. CannonMode (`0x08027BE2`), CannonBallMode (`0x08027CD2`) and SwordMode (`0x08027DCE`) return as soon as `+0x2E` is 0, writing `0xFF` at `+0xB` and `0` at `+0x2E`; FinalGun (`0x08027E98`) does **not** check `+0x2E`.

`CancelOperationOnInterrupt` (`0x08024D1E`) is called on entry to Action 3 Flinch (`0x080113A0`), Action 4 Paralysis (`0x0801142A`), and Action 5 Drag (`0x080114FE`). It clears `+0xB = 0xFF` and `+0x2E = 0` (cancelling all four operated modes), clears `+0xF = 0` and PA mode (`+0x50 = 0` + `0x08028664`), and clears R/L stance (`0x080284BC`), while leaving Marking (`+0x16`), element power timers (`AIData +0x3C..+0x42`), and BlackWeapon (`NaviStats +0x2B`) untouched. `0x08024D3E` has zero callers in `BR4J`.

While charging FinalGun, `FinalGunChargeMove` (`0x08027EF8`) draws `lag = GetCommandPause()` first, tries stepping 1 panel backward (`col - dir, row`) with `gPanelTestWords()` (no threat filter), and otherwise picks a random walkable vertical neighbor `(0, -1)/(0, +1)` excluding `ENEMY_ATTACK[side]` (`0x50000000`/`0xA0000000` at `0x08027F5C`), moving with `lag`.

While the flag is set the target comes from `0x0800CF82` on the other side. While it is clear the target comes from `0x080259AA` on this side. No target, and the routine returns. All three repeating modes run a 2-state sub-machine at `op-state +0xC` (`0` = position/fire, `4` = fire after move) and request direct moves through `0x08024BAC` (action 7, or `0x6A` for WoodMan and `0x7D` for KnightMan) with `GetCommandPause` (`0x08024B78`, table `0x08024B94` + `rng & 7`):

- **CannonMode (`0x08027BBC`)**: state 0 fires `Cannon` if `target.row == actor.row`, else picks a random walkable panel in `target.row` (`0x08027C86`, drawing RNG even when `n == 1`) or fallback (`0x0800FF70`), sets `+0xC = 4`, and moves there (firing immediately only if no walkable panel exists). State 4 (`0x08027C74`) fires `Cannon` and resets `+0xC = 0`.
- **CannonBallMode (`0x08027CAC`)**: state 0 fires `CannonBall` (`damage = 100`, `hit_param = 30`) if `actor.col + 3 * dir == target.col` and `actor.row == target.row`. Else if `(target.col - 3 * dir, target.row)` passes `step_condition`, moves directly there (keeping `+0xC = 0`); otherwise sets `+0xC = 4` and moves to a fallback panel (`0x0800FF70`). State 4 (`0x08027D88`) fires `CannonBall` (`100`, `30`) and resets `+0xC = 0`.
- **SwordMode (`0x08027DA8`)**: state 0 fires `LongSwrd` (`hit_param = 20`) if `actor.row == target.row` and the panel ahead `(actor.col + dir, actor.row)` is not owned by `actor.alliance`. Else searches the front-most walkable panel in `target.row` (`0x0800AA0A`) or fallback (`0x0800FF70`), sets `+0xC = 4`, and moves there (firing `hit_param = 20` only if no panel exists). State 4 (`0x08027E7C`) fires `LongSwrd` with `hit_param = 30` (`0x1E`, `0x08027E8C`) and resets `+0xC = 0`.

| `+0xB` | Continues for chip | The shot |
|---|---|---|
| 0 | `0x11A` キャノンモード | chip 1, キャノン, through `0x0800DFBE` and `0x0800D56C` |
| 1 | `0x11B` ホウガンモード | chip `0x2C`, ホウガン, then damage 100 and the high half of that word 30 |
| 2 | `0x11C` ソードモード | chip `0x32`, ロングソード, then the high half of that word 20 |
| 3 | `0x122` ファイナルガン | `0x080249B6(0x182, 50, 0)` when AIData `+0xB` is 3. The routine also sets AIData `+9` to 2 and AIData `+0x36` to `0x78`, and ORs `0x80` into AIData `+0x44`. `0x08024D3E` clears this mode when `+0xB` is already 3. |

Chip `0x182` is the other ファイナルガン. `0x0800DFBE` fills the attack block at AIData `+0x70` from the chip record and returns the action byte. The word it writes at the block's `+8` is the counter shifted left 16, plus the damage. The two overrides above replace the low half, the high half, or only the high half of that word.
