# Forced-Movement (Drag) Out-of-Bounds via Turn-Transition Form Changes (EXE4 / EXE5 / EXE5DS / EXE6)

Audit date: 2026-04 / 2027-01. Verified statically across all retail GBA ROMs (EXE4 `B4WJ`/`B4BJ`/`B4WE`/`B4BE`, EXE5 `BRBJ`/`BRKJ`/`BRBE`/`BRKE`/`BRBP`/`BRKP`, EXE6 `BR5J`/`BR6J`/`BR5E`/`BR6E`), NDS EXE5DS (`J`/`U`/`E`), and dynamically in dual-GBA lockstep 2P Link NetBattle (libmGBA 0.10.2) with unmodified in-battle hit/coordinate state.

## 1. Root Cause: Asymmetric Arrival Check + Uncleared `0x00100000` Drag Bit

All three GBA games share the exact same signed 32-bit 16.16 fixed-point arrival predicate `arrived(r0=new, r1=old, r2=target)`:

- When `new <= old` (`vx < 0` or `vy < 0`, moving internal **Left** `-x` or **Up** `-y`): returns `(new < target && target <= old)`.
- When `new > old` (`vx > 0` or `vy > 0`, moving internal **Right** `+x` or **Down** `+y`): returns `(old < target && target <= new)`.

Note the asymmetry when `old == target` (i.e. when a form-change routine copies `(P+0x14, P+0x15)` target panel into `(P+0x12, P+0x13)` and snaps pixel coordinates `(P+0x34, P+0x38)` to target center while `P+0x0D == 4` and status bit `0x00100000` (`IS_BEING_DRAGGED`) remains set):

- Moving **`-x` or `-y`**: `new < target == old` evaluates **TRUE** on the very first frame → stops cleanly at target panel.
- Moving **`+x` or `+y`**: `old < target` (`target < target`) is **FALSE** on the first frame, and `target < old < new` on every subsequent frame → misses arrival permanently and drifts off the field at constant velocity (`+10 px/frame` on X, `+6 px/frame` on Y).

Both X and Y updates call this exact function (`B4WJ 0x08010B00`, `BRBJ 0x080143A4`, `BR6J 0x08017F22`), so **downward (`+y`) drag (e.g. EXE6 `MagCoil` hit param `0xE1`) triggers the exact same OOB bug on BOTH sides**!

Ordinary panel slides (`slide`, e.g. Wind/Fan/ice-walking, EXE6 `0x08016CB6`) use a 4-frame countdown (`P+0x1E`) and status bit `0x00001000` (cleared by form changes) and never call the arrival predicate, so they cannot trigger this OOB.

### Signed 32-Bit Wraparound Auto-Snap

Because `arrived()` uses signed comparisons (`cmp` + `bgt`/`ble`) on `s32` 16.16 pixel coordinates, if an OOB character drifts uninterrupted until signed 32-bit overflow (`+32768.0 px → -32768.0 px`):
- On the overflow frame, `new < 0 < target <= old` triggers the `new <= old` branch and returns **TRUE** (`ARRIVED`), immediately snapping the character back to `(tx, ty)` and ending the drag.
- Duration of active battle time to wrap:
  - Horizontal (`+10 px/frame`): ~3267 frames (~54.5 seconds from col 6 `x = +100 px`).
  - Vertical (`+6 px/frame`): ~5457 frames (~91 seconds from row 2 `y = +28 px`).

## 2. Verified ROM Addresses

| Game | Version(s) | Arrival Check `arrived()` | Drag Move Update | Player Loop `0x00100000` Force `act=5` |
| --- | --- | --- | --- | --- |
| EXE4 | `B4WJ`, `B4BJ` | `0x0800ADDC` | `0x08010B00` | `0x08013B3C` |
| EXE4 | `B4WE`, `B4BE` | `0x0800AE10` | — | — |
| EXE5 | `BRBJ` | `0x0800CB1C` | `0x080143A4` | `0x08017D14` |
| EXE5 | `BRKJ` | `0x0800CB14` | — | — |
| EXE5 | `BRBE`, `BRBP` | `0x0800CB08` | — | — |
| EXE5 | `BRKE`, `BRKP` | `0x0800CB00` | — | — |
| EXE5DS | JP ARM9 | `0x020052E2` | (fixed in clear masks) | — |
| EXE6 | `BR5J`, `BR6J` | `0x0800ED04` | `0x08017F22` | `0x0801B61A` |
| EXE6 | `BR5E`, `BR6E` | `0x0800E6E8` | — | — |

(EXE2 `0x08010AF4`, EXE3 `0x08014508`, EXE4.5 `0x0800B6D8` contain the same arrival check helper, though EXE2/3 lack mid-battle custom-screen form changes.)

## 3. Form-Change Status Clear Masks by Game

In all three games, as long as bit `0x00100000` remains set in the player's status flags, the player update loop forces `P+0x09 = 5` (drag action) every frame, resuming `P+0x0D == 4` with preserved `(vx, vy)`.

### EXE4 (`B4WJ`/`B4BJ`/`B4WE`/`B4BE`)
- **Soul Unison start & Dark Soul start** (`action 0x0D`, `B4WJ 0x080EB91D`, dispatched at `0x08013AB4` *before* the `0x00100000` check): snaps `(P+0x14,P+0x15) → (P+0x12,P+0x13)` and pixel coords at `0x080EB970`, **does NOT clear `0x00100000`** → **OOB**.
- **Soul Unison expiry** (`action 0x11`, `B4WJ 0x080EBD69`): dispatched *after* the `0x00100000` drag completes → finishes sliding cleanly first, clears `0x00100000`, then reverts → **no OOB**.

### GBA EXE5 (`BRBJ`/`BRKJ`/`BRBE`/`BRKE`/`BRBP`/`BRKP`)
- **Soul Unison / Chaos Unison start** (`BRBJ 0x08011F4C`) and **Soul Unison / Chaos Unison expiry** (`BRBJ 0x08012194`): both run during turn transition (`0x080145E8`), snap to target center, and clear only `0x00001C40` (**omits `0x00100000`**) → **both OOB**.
- **Soul Break** (`BRBJ 0x08012298`, checked at `0x08017C36` before `0x00100000`) and **Chip Gate Navi Switch** (`BRBJ 0x0802CA94` / `0x0802CCAA`) also snap while clearing only `0x00001C40` / `0x00001C41` (**omits `0x00100000`**).

### NDS EXE5DS (`J`/`U`/`E`) — Fixed
- Retains the identical arrival check (`0x020052E2` JP ARM9), but Capcom explicitly added bit `0x00100000` to every form-change / soul-break / party-switch clear mask (`0x00101C40` / `0x00101C41`):
  - JP ARM9: `0x02060080` (Unison start), `0x0206036C` (Unison expiry), `0x02060480` (Soul Break), `0x0202BD9C` / `0x0202C050` (Party Switch).
  - Verified identical `0x00101C40` / `0x00101C41` fix in `BN5DS-U` and `BN5DS-E`.

### EXE6 (`BR5J`/`BR6J`/`BR5E`/`BR6E`)
- **All active transforms** (`BR6J 0x08015038`: Cross `0x08015118`, Beast Out `0x08015308`, Normal→Cross Beast `0x08015540`, Beast Over `0x0801576C`, Cross→Cross Beast `0x080159EC`) call helper `0x08015EFA` which clears **`0x80111C40`** (includes `0x00100000`!) → **no OOB**.
  - **Recovery**: Because `0x08015EFA` clears `0x00100000` and snaps coordinates to `(tx, ty)`, activating any Cross or Beast Out on a subsequent Custom Screen **immediately rescues an already-OOB player back onto the field with full control**.
- **Weakness Cross cancel** (`BR6J 0x08015D66`) also clears `0x80111C40` → **no OOB**.
- **Beast Out / Cross Beast expiry** (`BR6J 0x08015C2C`, triggered on opening Custom Screen when Beast turn counter hits 0): snaps at `0x08015C68`, clears only **`0x80001440`** (**accidentally omits `0x00100000`!**) → **OOB** (unless the player selects a Cross in that same Custom Screen, which runs `0x08015EFA` and clears `0x00100000`).
- **Beast Link Gate Navi Switch** (`BR6J 0x0802E6C4` / `0x0802E8D6`) clears only `0x00001C41` (omits `0x00100000`).

### Legacy Collection Vol. 2 Packaged ROMs
- All 12 packaged EXE4/5/6 `.srl` images match retail GBA fingerprints byte-for-byte. (Runtime behavior of LC's statically recompiled host binary is not covered by static ROM inspection.)

## 4. Coordinate Symmetry & Real-Chip Trigger Windows (2P Link NetBattle)

- Internal coordinates are fixed: **1P (Link Master) = Side 0 (cols 1–3, facing `+1`)**, **2P (Link Slave) = Side 1 (cols 4–6, facing `-1`)**; Y is unmirrored (row 1 = top, row 3 = bottom).
- `push_reading` (`BR6J 0x0800EB64`, table `0x0800EBA8`) multiplies relative X direction by target facing, while Y is unmirrored:
  - **Knockback (`dx_rel = -1`)**: pushes **2P (Side 1) in `+x` (OOB)**, 1P (Side 0) in `-x` (safe). Examples: `AirShot` (`0x21` EXE4, `0x61` EXE5/6), `WindRack` (`0x09` EXE4, `0x4B` EXE5/6), `DrillArm`, `GrabBnsh`/`GrabRvng`, `TankCan`.
  - **Pull (`dx_rel = +1`)**: pulls **1P (Side 0) in `+x` (OOB — flies forward through 2P's area)**, 2P (Side 1) in `-x` (safe). Examples: EXE6 `ElcPuls2` (`0x51`), EXE6 `Lance` (`0x51`; EXE4/5 `Lance` uses `0x10` slide, not drag).
  - **Downward pull (`dy = +1`)**: pulls **BOTH 1P and 2P in `+y` (OOB off bottom edge)**! Example: EXE6 `MagCoil` (`0x0B7`, `BR6E 0x080D7EB4`: `0xE1` for row above `y-1`, `0xD1` for row below `y+1`).
- **Frame timing**: Each panel takes **4 frames** (`±10 px/frame` across 40 px horizontally, `±6 px/frame` across 24 px vertically). A 1-panel drag gives a **3-frame** `sub == 4` window before arrival. Multi-panel knockback (`WindRack`) or **Ice panels** (`BR6J 0x08017F64`, non-Aqua target increments `steps` `[P+0x22]`) extend the drag by 4 frames per extra panel (e.g. 2 panels = 8 frames, 7-frame window). In GBA Link Cable NetBattle, input synchronization adds ~2–5 frames of latency (measured 5 frames in EXE6, ~1–2 frames in EXE4/5), so 1-panel drags require pressing `L`/`R` during attack travel/impact, while multi-panel/ice drags can be caught even after hit onset.
