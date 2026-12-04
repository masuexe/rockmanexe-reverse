# EXE5 Auto-Battle Drive (ABD) & DarkInvs / Last Stand Duration

- **Verified ROMs**: GBA US Team ProtoMan (`BRBE`), GBA US Team Colonel (`BRKE`), GBA JP Team of Blues (`BRBJ`), GBA JP Team of Colonel (`BRKJ`), DS JP Double Team (`A5TJ`), DS US Double Team (`A5TE`)
- **Audit date**: 2026-12-04

## Summary Table (60 fps)

All six releases (GBA US/JP and DS US/JP) share the exact same timer values, warning flicker threshold, pause/dimming freeze rules, and end-of-drive action:

| Mode | Trigger | Timer Field | Initial Ticks | Warning Flicker Starts | Expiry Action | Repeatable / Diminishing? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DarkInvs (Chip `0x0BD`)** | Dimming Effect `0x18` | `AIData +0x36` (`u16`) | **600** (`0x258`, 10.0s) | `<= 180` (after 420f / 7.0s) | Request `0x80000` → Action `0x49` (23f) + 120f flash | **No diminishing** — unconditionally reloads `0x258` (600f) every use |
| **ShadowSoul Chaos Unison DarkInvs** | Weapon `0x31` → loads Chip `0x0BD` | `AIData +0x36` (`u16`) | **600** (`0x258`, 10.0s) | `<= 180` (after 420f / 7.0s) | Request `0x80000` → Action `0x49` (23f) + 120f flash | **No diminishing** — calls the exact same Effect `0x18` (`0x258`); however, reverting out of Chaos Unison calls `StopAutoBattleDrive` and immediately cancels any active drive |
| **Dark MegaMan Last Stand (Fatal-hit survival)** | Action `0x30` (once per battle at 0 HP → holds at 1 HP, Evil emotion `5`, AI index `0`) | `AIData +0x36` (`u16`) | **720** (`0x2D0`, 12.0s) | `<= 180` (after 540f / 9.0s) | Request `0x80000` → Action `0x49` (23f) + 120f flash | Once per battle (Side stat `1` set to `1`) |
| **Chaos Unison Fail Dark MegaMan** | Action `0x39` → spawns Navi actor AI index `0x16` | `AIData +0x88` (`u16`) | **720** (`0x2D0`, 12.0s) | `< 180` (blinks hidden every 2f, after 540f / 9.0s) | Action `7` (leave, 4f) on next idle | Fixed `0x2D0` per spawn; dismissed early if battle ends or opponent triggers another failed Chaos Unison |

**Delta between Last Stand and single DarkInvs**: Last Stand lasts **+120 ticks (+2.0 seconds)** longer than single DarkInvs (`720` vs `600` unfrozen battle frames), and begins its 3-second white/gray warning flicker **120 ticks (2.0 seconds) later** (`540f` vs `420f`).

---

## Verified ROM Addresses

### GBA Releases

| Routine / Call Site | `BRBE` (US ProtoMan) | `BRKE` (US Colonel) | `BRBJ` (JP Blues) | `BRKJ` (JP Colonel) |
| :--- | :--- | :--- | :--- | :--- |
| `TickAutoBattleDriveTimer` | `0x0800DBE0` | `0x0800DBD8` | `0x0800DBF4` | `0x0800DBEC` |
| `ChaosWeapon_DarkInvs` (`mov r0, #0xBD; bl load_chip_attack`) | `0x0800FA3E` | `0x0800FA36` | `0x0800FA36` | `0x0800FA2E` |
| `UpdateAutoBattleDriveFlicker` (`<= 0xB4`) | `0x080136E0` | `0x080136D8` | `0x080136AC` | `0x080136A4` |
| `ClearAutoBattleAIState` (`AIData +0xF0`, 64 bytes) | `0x0802C03A` | `0x0802C03E` | `0x0802BFF6` | `0x0802BFFA` |
| `StartAutoBattleDrive` (`AIData +0x36 = r0`, `+0xF0 = 1`, flag `0x200`) | `0x0802C110` | `0x0802C114` | `0x0802C0CC` | `0x0802C0D0` |
| `StopAutoBattleDrive` (`AIData +0x36 = 0`, `+0xF0 = 0`, clear `0x200`) | `0x0802C126` | `0x0802C12A` | `0x0802C0E2` | `0x0802C0E6` |
| Effect `0x18` DarkInvs call (`r0 = 0x258 = 600`) | `0x080E231A` | `0x080E2402` | `0x080E2046` | `0x080E212E` |
| Action `0x30` Last Stand call (`r0 = 0x2D0 = 720`) | `0x080EFF66` | `0x080F004E` | `0x080EFC62` | `0x080EFD4A` |
| Action `0x49` Drive End (`23` ticks + `120` ticks flash) | `0x080EF188` | `0x080EF270` | `0x080EEE90` | `0x080EEF78` |
| Dark MegaMan (`AI 0x16`) idle (`r0 = 0x2D0 = 720`) | `0x08104210` | `0x081042F8` | `0x08103E64` | `0x08103F4C` |

### Nintendo DS Releases (Double Team DS)

| Routine / Call Site | `A5TJ` (JP DS) | `A5TE` (US DS) | Notes |
| :--- | :--- | :--- | :--- |
| `TickAutoBattleDriveTimer` (ARM9) | `0x02005F84` | `0x02005FD4` | Identical logic; decrements `AIData +0x36` when not dimmed and not paused |
| `ChaosWeapon_DarkInvs` (ARM9) | `0x0200694C` | — | `mov r0, #0xBD; bl 0x02006DFC` (loads Chip `0x0BD`, no counter) |
| `ClearAutoBattleAIState` (ARM9) | `0x0200DC28` | — | Zeroes 64 bytes at `AIData +0xF0` (including DS cooldown `+0xFD`) |
| `StartAutoBattleDrive` (ARM9) | `0x0200DD10` | `0x0200DE0C` | Identical to GBA |
| `StopAutoBattleDrive` (ARM9) | `0x0200DD26` | `0x0200DE22` | Identical to GBA |
| `UpdateAutoBattleDriveFlicker` (ARM9) | `0x020609B8` | — | Threshold literal `[0x020609F4] = 0xB4` (180 ticks) |
| Action `0x30` Last Stand call (ARM9) | `0x020492E6` | `0x02049526` | `r0 = 0x2D0` (720 ticks) |
| Effect `0x18` DarkInvs call (Overlay 423) | `0x02216ED6` | `0x0221E55A` | `r0 = 0x258` (600 ticks); only 5 total `[AIData +0x36]` accesses in ARM9, 0 in all 425 overlays |

---

## Detailed State-Machine & Timing Rules

### 1. Entry Overhead (Timer Frozen While Dimmed)
- **DarkInvs (Effect `0x18`, `0x080E22A8`)**: While battle is dimmed, spawns stand-in actor `#9` (`0x080BA5C0`) which flickers for **30 ticks** (`0x1E`), then calls `ClearAutoBattleAIState`, `StartAutoBattleDrive(600)`, sets `untouchable` (`0x08000000`), clears statuses/anger, and undims.
- **Last Stand (Action `0x30`, `0x080EFE22`)**: Dims battle and sets `untouchable` (`0x08000000`), fades out at speed `0x10` (16 frames), hides gauge/HP/emotion HUD, runs dark shade (actor `0x2E`) for **61 ticks** (`60` down to `-1`, second flash at `10`), calls `ClearAutoBattleAIState`, `StartAutoBattleDrive(720)`, clears statuses/anger, restores HUD, fades back in at speed `0x10` (16 frames), then undims and exits Action `0x30`.
- Because `TickAutoBattleDriveTimer` checks both dimmed and paused flags, **neither timer begins counting down until its entry dimming finishes**.

### 2. Countdown, Pause/Freeze Gates, and Warning Flicker
- `TickAutoBattleDriveTimer` (`0x0800DBE0` in `BRBE`) is called at the end of the player status intake tick (`0x080178EC` → `0x0801797E`):
  1. Requires actor status flag `0x00000200` (`NO_CHARGE` / auto-battle drive active).
  2. Returns immediately (freezes timer) if battle is **dimmed** (`0x08008A78`, battle flag bit `0x04`) or **paused** (`0x08008A1C`, `[ctx+0x3C]+0x09 != 0`, including Custom Screen and round transitions).
  3. Ignores `0xFFFF` (infinite sentinel used by story navis) and `0`.
  4. Decrements `AIData +0x36` by 1 per unfrozen battle frame — **including while executing non-dimming chips, buster shots, or steps**.
  5. When `AIData +0x36` reaches `0`, raises request bit `0x00080000` (`AIData +0x44 |= 0x80000`).
- `UpdateAutoBattleDriveFlicker` (`0x080136E0` in `BRBE`): while status `0x200` is active and `1 <= AIData +0x36 <= 180` (`0xB4`), applies a 32-frame brightness triangle wave (`timer & 0x1F` lookup into `0x08013720`) tinting MegaMan gray/white.

### 3. Expiry Tail Extension & Action `0x49` (`0x080EF188`)
- Request `0x00080000` is **only** checked in:
  - Player Action `0` (Idle, `0x080EAFE0` → `0x080EB002`), and
  - Action `0x29` (Slasher holding stance, `0x080ED328` → `0x080ED34E`, so holding Slasher cannot lock out drive end).
- Therefore, if `AIData +0x36` reaches `0` while MegaMan is mid-way through a normal non-dimming chip or step, **the current action finishes first** (extending actual auto-battle control slightly past 600/720 frames), and Action `0x49` triggers on the first idle frame.
- Action `0x49` (`0x080EF188`) clears status `0x200`, holds MegaMan white in animation `1` for **23 ticks** (`0x17`, spawning dark image actor `#10` when `timer == 9`), then plays SFX `0x8E`, clears `untouchable` (`0x08000000`), clears request `0x80000`, grants **120 ticks** (`0x78`) of flashing invincibility (`0x08017432`), and exits to idle.

### 4. Early Cancellation (`StopAutoBattleDrive`, `0x0802C126`)
- `StopAutoBattleDrive` zeroes `AIData +0x36`, clears `AIData +0xF0`, and clears status `0x200` directly (skipping Action `0x49`).
- It is called on:
  - Soul Unison / Chaos Unison **transformation** (`0x08012152` in `BRBE`) and **reversion** (`0x0801227E` in `BRBE`),
  - Player deletion / battle end cleanup (`0x0802CCA0`, `0x0802CE36`, `0x0802D024` in `BRBE`).
- **Practical consequence for ShadowSoul Chaos Unison**: Because Chaos Unison lasts only 1 turn, opening the Custom Screen while a Chaos Unison DarkInvs drive is active causes Soul Unison reversion at the start of the next turn to call `StopAutoBattleDrive`, immediately cutting the 600-tick drive short.

### 5. Myth Disproven: "Repeated DarkInvs Gets Shorter Each Time"
- Neither GBA (`BRBE`/`BRKE`/`BRBJ`/`BRKJ`) nor DS (`A5TJ`/`A5TE`) has any use counter or diminishing-duration formula on DarkInvs (`0x0BD`) or ShadowSoul Chaos Unison DarkInvs. Every activation writes a constant `0x258` (600 ticks).
- Two real mechanics explain why players in 5DS remember ShadowSoul Chaos Unison DarkInvs feeling shorter or stopping chip usage:
  1. **5DS-only ABD chip cooldown (`AIData +0xFD`, JP DS `0x020710C2` / `0x020715EA`)**: After ABD uses any of 19 flagged chips (chip record `+0x1E = 8`: all 12 Dark Chips, SearchMan/SP/DS, ShakPar1–3, BigNoise), 5DS writes `8` into `AIData +0xFD`, forcing the next **7 AI decisions** straight to buster-only (`to_buster`) without playing chips.
  2. **Chaos Unison 1-turn reversion**: Triggering DarkInvs mid-turn under ShadowSoul Chaos Unison and then opening Custom Screen cancels the remaining drive ticks via `StopAutoBattleDrive` when Chaos Unison reverts.
