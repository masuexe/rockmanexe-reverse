# Shot chip action timings in Phantom of Network and Legend of Network

Verified 2026-12-28 with the Japanese DoJa builds PoN 1.00.00 and LoN 1.00.01.
Uses the same tick convention as [cannon-chip-data.md](cannon-chip-data.md):

- **Tick 0**: update accepting `Rock.Action(0)` (`AniSet(move_id)` and `waza_wait = Waza.wait_cnt`).
- **Spawn tick** (`fire_tick`): update where `Rock.Move()` observes `waza_wait == 0` (tested before decrement) and calls `Attack.Set(...)`.
- **Idle tick** (`idle_tick`): update where `Rock.Draw(1)` reaches the `-2` animation terminator and calls `Rock.AniSet(0)` (so another `Rock.Action(0)` can begin on `idle_tick + 1`).
- Minimum loop interval is `1000 / 16 = 62` ms per tick in `CpCanvas.exe`.

## Verified timings

| Chip | Build | Internal ID | `waza_id` | `move_id` | `wait_cnt` | `noke_pt` | `waza_kou` | `param[5..8]` | Spawn tick | Idle tick |
|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| Cannon / HiCannon / M-Cannon (calibration) | PoN | 2–4 | 0 | 5 | 4 | 1 | 0 | `4, 1, 0, 0` | 4 | 8 |
| Cannon / HiCannon / M-Cannon (calibration) | LoN | 2–4 | 0 | 7 | 4 | 1 | 0 | `4, 1, 0, 0` | 4 | 8 |
| Spreader | PoN | 11 | 4 | 12 | 0 | 0 | 4 | `3, 1, 5, 0` | 0 | 3 |
| Spreader | LoN | 11 | 8 | 8 | 2 | 0 | 8 | `2, 1, 5, 0` | 2 | 3 |
| Vulcan1 | PoN | 5 | 73 | 16 | 0 | 2 | 75 | `3, 0, 1, 10` | 0 | 4 |
| Vulcan2 | PoN | 6 | 74 | 17 | 0 | 2 | 75 | `3, 0, 1, 10` | 0 | 6 |
| Vulcan3 | PoN | 7 | 75 | 18 | 0 | 2 | 75 | `3, 0, 1, 10` | 0 | 8 |
| SuperVulcan | PoN | 125 | 54 | 19 | 1 | 2 | 75 | `3, 0, 1, 10` | 1 | 14 |
| Vulcan1 | LoN | 5 | 2 | 10 | 1 | 2 | 2 | `2, 3, 1, 10` | 1 | 5 |
| Vulcan2 | LoN | 6 | 3 | 11 | 1 | 2 | 3 | `2, 4, 1, 10` | 1 | 6 |
| Vulcan3 | LoN | 7 | 4 | 12 | 1 | 2 | 4 | `2, 5, 1, 10` | 1 | 7 |
| SuperVulcan | LoN | 166 | 115 | 13 | 1 | 2 | 102 | `2, 12, 1, 10` | 1 | 14 |
| TankCannon1–3 | LoN | 21–23 | 16 | 20 | 4 | 1 | 11 | `4, 1, 32, 0` | 4 | 9 |
| AirHoc1–3 | PoN | 64–66 | 69, 78, 79 | 6 | 4 | 2 | 72, 82, 83 | `1, 0, 0, 5` (`p[11]=7,11,15`) | 4 | 7 |
| PitHoky1–3 | PoN | 202–204 | 113 | 6 | 4 | 2 | 52 | `1, 0, 0, 5` (`p[11]=19`) | 4 | 7 |
| AirHocky | LoN | 99 | 61 | 4 | 4 | 2 | 52 | `1, 0, 0, 5` (`p[11]=10`) | 4 | 6 |
| PitHocky | LoN | 257 | 155 | 4 | 4 | 2 | 139 | `1, 0, 0, 5` (`p[11]=19`) | 4 | 6 |
| DrilArm1–3 | LoN | 81–83 | 55 | 19 | 1 | 2 | 48 | `1, 3, 0, 123` (`kp1=7`) | 1 | 12 |
| SuprDril | LoN | 169 | 55 | 19 | 1 | 2 | 48 | `1, 3, 0, 123` (`kp1=7`) | 1 | 12 |

All listed entries have `stop_time = 0` and no `Rock.ani_wait_cnt` overrides in `app.Rock` or `app.Attack`.

## Animation table decoding

### PoN (`entry 0`, `entry 26`, `entry 36`)
- `CpCanvas.SetUp` loads `rock_mo` from **entry 26** (22 rows × 8 bytes → 6 ints per row: `[b3, b2, b1, b0, b7, b6]` = `[ani_max, ani_id0, ani_pt0, ani_id1_flag, ani_pt1, wait_idx]`, where `ani_id[1] = ani_id1_flag * 35`).
- `CpCanvas.SetUp` loads `wait_data` from **entry 36** (45 rows × 8 bytes → first 5 bytes: `[s_wait, e_wait, r_suu, r_s, r_e]`; if `e_wait > 99`, `Rock.AniSet` sets `e_wait = -1`).
- `entry 0` stores `56` sprite tables (`42` with animation sequences). When `CpCanvas` loads `ani[i][j]` of length `nf`, it appends `-2` at index `nf`.
- `Rock.Draw(1)` calls `Rock.Loop()` before drawing:
  - `Spreader` (`move=12`, `wait_idx=13`): `wd=[0, 2, 0, 0, 0]`, `len=1` → holds frame 0 for 2 extra ticks (`e_wait=2`), hits `-2` at tick **3**.
  - `Vulcan1/2/3/SuprVulc` (`move=16..19`, `wait_idx=18, 19, 20, 28`): `len=2`, `r_s=0, r_e=1`, `r_suu=1, 2, 3, 6` → loops frames 0–1 `r_suu` times, hitting `-2` at ticks **4, 6, 8, 14**.
- `Attack.Move` with `param[8] == 10` (Vulcan) terminates the attack when `Rock.joutai` returns to `0` (or `1` in PoN / `2` in LoN), and `Attack.HitTime()` activates when `move_cnt >= param[5]` (`param[6] == 0` in PoN stays active until `Rock.joutai` resets; in LoN `param[6]` explicitly encodes `3, 4, 5, 12` hits).

### LoN (`entry 0`, `entry 41`, `entry 25`)
- `CpCanvas.SetUp` loads `g_data` from **entry 41** (`4 + 12 * N` bytes, 3 big-endian words `[w0, w1, w2]` per row).
- `CpCanvas.DrawAni` unpacks:
  - `layer_count = w0 & 7`, `sfx = (w0 >> 3) & 63`, `sfx_tick = (w0 >> 9) & 31`, `loop_flg = (w0 >> 14) & 1`.
  - Four 15-bit layers LSB-first across `w1` (layers 0–1) and `w2` (layers 2–3): `aid = v & 63`, `apt = (v >> 6) & 127`, `flg = (v >> 13) & 3`.
- `entry 0` stores `70` sprite tables (`56` with animation sequences), each terminated by `-2` at index `nf`.
  - `TankCannon1–3` (`move=20`): 3 layers `[(0, 19), (45, 17), (38, 12)]`, each length **9**, `loop_flg = 0` → `AniSet(0)` at tick **9**.
  - `Spreader` (`move=8`): 2 layers `[(0, 9), (45, 7)]`, length **3**, `loop_flg = 0` → `AniSet(0)` at tick **3**.
  - `Vulcan1/2/3/SuprVulc` (`move=10..13`): 3 layers each, lengths **5, 6, 7, 14**, `loop_flg = 0` → `AniSet(0)` at ticks **5, 6, 7, 14**.
- **LoN TankCannon back-column explosion (`param[7] == 32`)**: in `Attack.HitCheck(0)`, if the horizontal scan hits a target it skips `HitExp` (direct hit only); if the scan reaches the edge with no hit (`hit_ok == 0`), it calls `HitExp` for `param[7] == 32`, hitting column `flp * 5` (`5` for player, `0` for enemy) at `y - 1, y, y + 1` and cracking each in-bounds panel via `BtPanel.Henka(2, flp)`.
