# EXE4.5 Controller-3 Battle Loop, Inputs & Idle (`BR4J`)

Read 2026-12-15 from `BR4J`. Covers the link/no-gate Controller-3 (`NaviStats +0x26 == 3`) battle idle, player button bindings, shuffle animation, PA input mode, L/R attack commands, and strategy menu dispatch.

## 1. Controller Selection at Link Battle Setup

- `PackLinkNaviStats` (`0x08008E24`): when `0x08045280` returns nonzero, sets `NaviStats +0x26` to **`3`** when `IsFlag0x1E30Clear()` is `1` (EXE4.5 vs EXE4.5), or **`2`** when `0` (EXE4.5 vs EXE4).
- `gControllerIdleTables` (`0x080B47F0`, 4 pointers indexed by `NaviStats +0x26`):
  - Controllers `0`, `1`, `2` point to `0x080B4800` (`23 × OperatedIdle` `0x080B7F91`).
  - Controller `3` points to `0x080B485C` (`23 × Controller3Idle` `0x080B87A5`).
- Link battle startup (`0x08006FAC`..`0x0800703C`):
  1. `0x12345678` packet: exchanges `0x40`-byte `NaviStats` (`0x08008E24` -> `0x08008EEC`).
  2. `0x23456789` packet: when flag `0x1E30` is clear, runs `CopyBattleFolder` (`0x080080F4`, copies 30 halfwords to `0x0203DB40` and shuffles with 30 random swaps) and sends it via `0x080090FC` (`0xF1F1F1F1`).
  3. `0xF1F1F1F1` packet: runs `InstallController3Lists` (`0x08009122`), filling `0x0203A0A0 + side * 0x42` (first 3 halfwords = visible 3 chip slots `+0/+2/+4`, remaining 27 halfwords = deck at `+6..`).

## 2. Player Button Bindings (Controller 3)

Buttons are read from `GetSideKeys(side)` (`0x020356C0 + side*8`, rising edges at `+4`, mirrored into `[AIData + 0x1E]`):

- **LEFT (`0x20`) / RIGHT (`0x10`)** — `Controller3PadUpdate` (`0x0800C7F2`):
  - Skipped while shuffling (`op-state +0x4C != 0`).
  - `RIGHT` calls `0x0800C8C8`, `LEFT` calls `0x0800C904`, cycling `op-state +0x3E` (`0..=2`) to the next non-empty (`!= 0xFFFF`) bottom chip slot.
  - If the current cursor slot becomes empty, automatically advances right; if all 3 slots are empty, hides the slot HUD.
- **A (`0x01`)** — `ReadController3ChipInput` (`0x080250CC`) -> `ConfirmOperatedChipController3` (`0x08024DC0`):
  - Returns `(slot_chip_id, selector = cursor + 1)` when `op-state +0x4C == 0`.
  - Because `selector != 0`, skips `CountChipUse` (`0x08024E54`).
  - **Normal mode (`op-state +0x50 == 0`)**: requires gauge `op-state +0x28 >= class_cost` (`0x1500` / `0x2A00` / `0x4000` for classes 0/1/2), queues chip into the 5-slot confirmed hand via `QueueController3Chip` (`0x0802515C`), refills the used slot from `+6` and compacts `+6..`, and deducts `class_cost` (unless record `+0x16 & 0x01`). Plays SFX `0x1C2` on success, `0x69` + gauge flash (`0x08017870`) on failure.
  - **PA input mode (`op-state +0x50 != 0`)**: requires gauge `>= 0x1500` (`0x08024ED2`), appends chip to `op-state +0x18` (up to 5 chips) and runs `TryProgramAdvance` (`0x0801F9C0`). On PA match, spawns PA sequence (`0x080ACCE4`), queues the resulting PA chip, calls `ClearOperationSlots` (`0x08024B4E`), and zeroes gauge `+0x28`. On no match, resets PA timeout `op-state +0x02 = 0xB4` (180 frames).
- **B (`0x02`)** — `StartController3Shuffle` (`0x080253AE`, called from `0x0802514E` when unpaused):
  - Requires at least one non-empty slot (`0x08025446`), unpaused (`0x08007E20 == 0`), total remaining chips `> 2` (`0x080254DA`, else SFX `0x69`), and gauge `>= 0x1500`.
  - Deducts `0x1500` from gauge and sets `op-state +0x4C = 1`, `+0x4D = 0`, playing **no** confirmation SFX on start.
  - `UpdateController3Shuffle` (`0x08025314`, called at the end of `ConfirmOperatedChipController3` `0x08024F50` on the **same frame**) initializes `+0x4E = 50` (`0x32`) and immediately falls through to decrement it (`50 -> 49`), calling deck shuffle `0x08025270` + SFX `0x1D2` whenever `+0x4E % 10 == 9` (5 times: frames 0, 10, 20, 30, 40), then clears `+0x4C` on frame 50 (`0 -> -1`).
- **SELECT (`0x04`)** — `0x0800C806` -> `0x0802508E`:
  - Requires gauge `>= 0x1500` (else SFX `0x69` + gauge flash).
  - Sets `AIData +0x44 |= 0x0100`; `UpdateController3Requests` (`0x08025044`) consumes it, sets `op-state +0x50 = 1` (PA input mode, gauge tick rate becomes `1`), and clears L/R stance (`0x080284BC`).
  - While `+0x50 != 0`, `0x08028650` counts `op-state +0x02` down; at `0`, `0x08028664` zeroes gauge if any chip was appended (`+0x03 != 0`) and calls `ClearOperationSlots`.
- **R (`0x0100`) & L (`0x0200`)** — `0x0800C834`..`0x0800C86A` -> `0x08025044`:
  - `R` sets `AIData +0x44 |= 0x0000C000` (or `0x00020000` if already in state `2`), toggling `op-state +0x40 = 1, +0x41 = 0`.
  - `L` sets `AIData +0x44 |= 0x0000A000` (or `0x00010000` if already in state `0xA`), toggling `op-state +0x41 = 1, +0x40 = 0`.
  - Pressing the active shoulder button again cancels it via `0x080284BC` (clears `+0x40`, `+0x41`, and `AIData +0x44 & 0x0003E000`).
- **UP (`0x40`) / DOWN (`0x80`)** — `0x08007624`:
  - With flag `0x1E30` clear (4.5 vs 4.5), `0x08008304` checks `UP`/`DOWN` (ignored while `LEFT`/`RIGHT` held or either side has `+0x50 != 0`) and opens the 4.5 formation/tactics screen (`0x0801FC8C`, editing target/distance `op-state +0x0E` and `+0x44`).
  - With flag `0x1E30` set (4.5 vs EXE4), `0x080082AC` opens the EXE4-link advice dialogue (`0x0801FA0C`, editing `op-state +6` and `+7`, synced via `0x1A2B3C4D`).

## 3. `Controller3Idle` (`0x080B87A4`) & Attack Tables

`Controller3Idle` calls `UpdateController3Requests` (`0x08025044`), starts queued attacks if `AIData +0x44 & 0x600`, then dispatches on `op-state +0x0A` (`0x080B87F8`):
- `+0x0A == 0`: `0x080B8804` calls `GetController3BehaviourIndex` (`0x08024FF4`, returns `0..=10`) and jumps into `gController3Behaviours` (`0x080B8838`):
  - `0`: `0x080B8571` (`op-state +0x16 != 0`)
  - `1`: `0x08027F6D` (default positioning & hazard-avoidance AI; checks `CannonAim` `0x08025528` and panel threat helpers)
  - `2`: `0x080280A9` (R-button attack state, `op-state +0x40 != 0`, reads weapon slot `op-state +0x42`)
  - `3..=6`: `0x08027BBD`, `0x08027CAD`, `0x08027DA9`, `0x08027E99` (Cannon / CannonBall / Sword / FinalGun modes when `+0x0B != 0xFF`)
  - `7..=8`: `0x080B8865` (`Controller3ImpairedIdle`: Blind/Confused wandering + 25% buster when `0x080139EE & 0xA000`; diverts confirmed chips to `+0x0A = 8`)
  - `9`: `0x08028651` (PA input countdown when `+0x50 != 0`)
  - `10`: `0x080280A9` (L-button attack state, `op-state +0x41 != 0`, reads weapon slot `op-state +0x43`)
- `+0x0A == 4`: `0x080B8991` (chip positioning & execution via `DispatchChipUse`).
- `+0x0A == 8`: `0x080B8909` (`Controller3ImpairedChipUse`: Blind/Confused chip use — random own-panel move via `0x0800FF70`, pause, blind fire, then return to `+0x0A = 0`).

### Controller-3 Navi Attack Tables (`0x080237E8` -> `0x08023814`)
`0x080237E8(slot)` indexes 3 per-navi tables (`0x08023820`, `0x0802387C`, `0x080238D8`, 23 pointers each). For MegaMan (navi `0`):
- Slot `0` (`0x08023936`): Buster — action `0x08`, damage `NaviStats[+5] + 1` (or `8` if `+0x2B != 0`), gauge `+0x0200`.
- Slot `1` (`0x08023994`): Guard — action `0x25` (`+0x03 = 3`, `+0x0C = 0x23C`), damage `0`, gauge `-0x0B00` (`0x8B`).
- Slot `2` (`0x080239C4`): Charged Shot — action `0x24`, damage `(NaviStats[+5] + 1) * 10`, gauge `+0x0A00`.

## 4. Controller-3 Movement, Threat Avoidance & Chip Retry Semantics

Verified 2026-12-15 from `BR4J`:

- **1-Panel Orthogonal Stepping (`Controller3DefaultAI` `0x08027F6C` & `Controller3AttackAI` `0x08028254`)**:
  - Unlike `DispatchChipUse` (`0x0800FBB8` -> `0x0800D57A`), neutral and R-attack AI movement **never** warps directly across multiple tiles. All movement helpers pick a single orthogonal adjacent panel (`|dx| + |dy| == 1`):
    - `StepTowardPanel` (`0x08025764`): tests `(x + sign(tx - x), y)` and `(x, y + sign(ty - y))` against `step_condition` + `ApplyLavaStepExclude` (`0x08025AAC`, adds `0x1000` unless FloatShoes or Fire element) + warning grid `0x02039FE0` (`0x08025D80`); chooses randomly if both pass.
    - `StepAdjacent4Dir` (`0x08025718`, offsets `0x08025758`), `StepAdjacentVertical` (`0x080256A0`, `0x080256D4`), `StepAdjacentUpDownBack` (`0x080256DC`, `0x08025710`): pick a random safe adjacent panel, forbidding enemy attack flags (`0x50000000` side 0 / `0xA0000000` side 1 from `0x08025750`) and lava (`0x08025AAC`).
    - Both paths reject **any** nonzero warning when choosing the next cell. The adjacent-cell picker calls `ReadWarningCell` at `0x08010610` after `PanelWordAccept`. The toward-target path does the same at `0x080257EE`, `0x08025816`, `0x0802583E` and `0x0802586C`. The side mask applies only to the separate threat test at `0x080255E8`. See [Aqua Shot](navi-weapon-actions.md) for a timed producer.
  - `StartController3Move` (`0x08024BAC`) starts action `7` (`0x080B48BC`) with `end_lag = 0`. Post-step idle pause is `GetController3MovePause` (`0x080241D8`): `table[navi_id] + (rng & 7)` (`0x080241F4` is `0` for all 23 navis -> `0..=7`, decremented with `sub #1; bge` at `0x08028082` for `1..=8` idle ticks).
  - Default formation distance `op-state +0x0E` is initialized to `3` (`0x08024A8A`), used by `CannonAim` (`0x08025528`).
  - Threat queries: `IsPanelThreatened` (`0x080255E8`) tests panel flags against `0x54000000`/`0xA8000000` (`0x08025620`) and warning grid `0x02039FE0` against `0x40000000`/`0x80000000` (`0x08025628`); `IsPanelAttackThreat` (`0x080255C0`) tests `0x50000000`/`0xA0000000` (`0x080255E0`); `HasEnemyAheadInRow` (`0x08027164`) scans forward for enemy body `0x04000000`/`0x08000000` (`0x080271A0`).
- **R-Attack Persistence & Burst Cadence (`0x080280A8` / `0x08028254` / `0x080284D6`)**:
  - Queuing/using a chip (`0x08028100`) switches `op-state +0x0A = 4` without clearing `+0x40` (R stance), so R-attack resumes after the chip finishes; `StartController3Shuffle` (`0x080253AE`) also preserves `+0x40/+0x41`. Only `SELECT` (`0x080250A4`), toggling R off (`0x080280C4`), or executing L Guard (`0x080284B6`) clears stance via `0x080284BC`.
  - `ScheduleController3Burst` (`0x080284D6`) indexes `0x0802851C` (`1,2,3,0,2,3,0,1,3,0,1,2`) by `op-state[+1] * 2 + (rng % 4)`: values `0..2` arm phase `8` (attack) after `1` tick; value `3` pauses `8` ticks in phase `4`.
  - If `StepTowardPanel` fails `> 5` consecutive times (`op-state +0x4F` at `0x08028334`), AttackAI resets `+0x4F` and triggers `ScheduleController3Burst`.
- **Chip Retry Fallback (`Controller3ChipUse` `0x080B8990` -> `0x080B8A20..0x080B8A5C`)**:
  - When `DispatchChipUse` returns `running == 0, result == 0` (which may have already started a fallback wander move via `0x0800FF70` -> `0x0800D57A`), `[op-state +0x13]` increments. Upon reaching `5` (`0x080B8A26`), it sets phase `4` (`0x080B8A3A`) and **returns** without firing on the same tick, letting the wander move finish cleanly before firing the chip on the next idle tick.

## 5. Emotion Window, Full Synchro, Anger & Dimmed Chip Input (`BR4J`)

Verified 2026-12-16 from `BR4J`:

- **Emotion Window, Full Synchro & Anger Disabled in Native EXE4.5**:
  - `IsRealOperation` (`0x08045280`) tests event flag `(0x1E, 0x28)` and then unconditionally executes `mov r0, #1; tst r0, r0; pop {pc}` (always returning `1`, `Z=0`).
  - All mood mutators — `SetMood` (`0x0800FD1A`), `AddMood` (`0x0800FD36`), `AddMoodBelowFull` (`0x0800FD5A`), `SubMood` (`0x0800FD82`), `ApplyHitMood` (`0x08013C4A`), and `AccumulateAngerStun` (`0x0800D0B4`) — call `0x08045280` and immediately return (`bne`) as no-ops.
  - Because `NaviStats +0x00` initializes to `0x99` (`0x0800E2F2`) and `AIData +0x54` stays `0`, `GetEmotion` (`0x0800FCD8`) stays `0` (`Normal`); Full Synchro (`0xFF`) and Anger (`AIData +0x2E`) are unreachable in native EXE4.5 battles, so `ReadHandDamage` (`0x0800E11E..0x0800E146`) never sets the `0x8000` 2x damage bit from emotion.
  - `ShowEmotionWindowBit` (`0x08016EAA`) calls `IsFlag0x1E30Clear` (`0x080083FC`) and skips setting HUD bit `0x10` (Emotion Window) whenever flag `0x1E30` is clear (all native EXE4.5 battles; only EXE4.5-vs-EXE4 link clears it).
  - Counter Hit paralysis (`0x08013658` ORing hit flag `0x40` -> 150-frame paralysis) remains active; only the mood/Full Synchro step (`0x08013C4A`) is bypassed.
- **Actor Pad & Dimmed Pad Always Updated (`UpdateActorPads` `0x0800C49C`)**:
  - Even under Controller 3 (`0x0800C730` -> `Controller3PadUpdate` `0x0800C7F2`), `0x0800C49C` unconditionally copies `GetSideKeys(side)` (`0x020356C0 + side*8 + 2`) into `AIData +0x1C/+0x1E/+0x20/+0x22` (`pad`) and, while dimmed (`0x08007E7C != 0`), into `AIData +0x24/+0x26/+0x28/+0x2A` (`dimmed_pad`, zeroed when undimmed). This allows interactive chips (SearchMan, MetalMan, FireMan, WoodMan, LaserMan, ShadeMan, Magnum, CircGun, DeltaRay, VarSwrd, GunSol, Slasher, ZSaver) to read player A/B/D-pad presses during Controller-3 battles.

## 6. R and L stance pulse (BR4J)

Verified 2026-12-16. The player update calls `ApplyController3StancePulse` at
`0x0801469C`, after the green glow and before the paralysis blink. The routine
at `0x0800C51C` requires `IsFlag0x1E30Clear()` and reads the actor's own
operation state via `0x08024B42`. It accepts only behaviour 2 or 10 from
`0x08024FF4`. Those correspond to R and L respectively. The earlier tests
for a mode, a nonzero halfword at `+0x16`, status mask `0xA000`, and PA
take precedence over either button. The routine does not inspect the chip ID,
weapon slot, local side or counter timer.

The low four bits of the battle clock returned by `0x08008180` select a byte
at `0x0800C554`. Intensity rises from 4 through 28 in steps of 4, holds at 31
for two frames and falls symmetrically. The routine shifts that intensity
left by 10 and calls the sprite color shader at `0x08002862`. Entering a
stance does not restart the pulse.

## 7. SELECT (PA input) gold pulse & absence of L/R/SELECT HUD icons (BR4J)

Verified 2026-12-21. The player update calls `ApplyController3PaPulse`
(`0x0801113A`) at `0x080146AC`, after `ApplyController3StancePulse`
(`0x0801469C`), the paralysis blink (`0x080146A0`), and the counter flash
(`0x080146A8`). The routine requires `IsFlag0x1E30Clear()` (`0x080083FC`),
actor action `[r5 + 0x09] != 0` (not entry), and `op-state +0x50 != 0`
(PA input mode active via `GetOperationState`).

It takes the low five bits of the battle clock (`0x08008180 & 0x1F`) to
index the 32-byte table at `0x08011174` (`0, 2, 4, …, 28, 30, 30, 28, …,
4, 2, 0`), computes `v + (v << 5)` (equal 5-bit red and green channels,
blue 0 — gold/yellow `0x0000..0x03DE`), and passes it to
`SetSpriteColorShader` (`0x08002862`). Because it runs after the paralysis
blink and writes even when `v == 0`, it overrides earlier tail shaders
throughout PA input mode on both consoles.

None of the 27 HUD draw routines in `0x080158D0` read `op-state +0x40`,
`+0x41`, `+0x50`, or `+0x03`; the original game shows no HUD icon or pip
indicator for L, R, or SELECT beyond the Navi's body pulse.

## 8. L/R Request Buffering, Action-Exit Clearing & Interrupt Cancellation (`BR4J`)

Verified 2026-12-23 from `BR4J`:

- **Deferred consumption (Idle-only)**: `Controller3PadUpdate` (`0x0800C7F2`) runs every non-dimmed, non-paused battle frame and never writes `op-state +0x40` (R), `+0x41` (L), or `+0x50` (PA) directly. It only ORs request bits into `AIData +0x44` via `0x0800C974` (`SELECT`: `0x0100`; `L`: `0x00010000` if behaviour `10` else `0x0000A000`; `R`: `0x00020000` if behaviour `2` else `0x0000C000`). Those bits are consumed exclusively when the actor runs `Controller3Idle` (`0x080B87A4`, Action `0x06`): `UpdateController3Requests` (`0x08025044`) consumes `0x4000`, `0x2000`, and `0x0100` (with R/L calling `0x08028664` to cancel PA mode), and `Controller3AttackAI` (`0x080280BA`) consumes cancel bits `0x00030000` via `ClearLRStance` (`0x080284BC`). Because `ApplyController3StancePulse` (`0x0801469C`) and `ApplyController3PaPulse` (`0x080146AC`) run before the action dispatch (`0x080146CA`), stance and PA body pulses begin on the frame after `Controller3Idle` consumes the request.
- **Charge-arm bit (`AIData +0x44 & 0x80`)**: `Controller3Idle` clears `0x80` (`0x080B87BC`) every idle frame, and `Controller3AttackAI` re-sets `0x80` and flag `0x10` (`0x080280DC`) when the active slot has nonzero charge ticks. `TickController3Charge` (`0x0800C638`) only increments the charge counter while `0x80` and `0x10` are set, so charge advances during movement (`0x0800D60E` keeps `0x80`) when already armed before stepping, never advances during attack actions (`ResetController3Charge` `0x08024FE0` clears `0x80` on fire/chip), and starts on the frame after `Controller3Idle` arms `0x80`.
- **Three action-exit routines (`0x0800D5BC` vs `0x0800D5EC` vs `0x0800D60E`)**:
  - `EndAction_Clear603F` (`0x0800D5BC`): clears `AIData +0x44 & 0x0000603F` (unlike EXE4's `0x0800C9FC`, which only cleared `0x3F`), copying chip end-lag `+0x5` into `AIData +0x3A`, resetting charge, and returning to Action `0x06`. Clearing `0x6000` **wipes pending R (`0x4000`) and L (`0x2000`) activation requests** pressed during the action, while preserving cancel bits (`0x00030000`) and `SELECT` (`0x0100`). Used by all battle chip actions, `Guard` (`0x25`), `Barrier`/`Poltergeist` (`0x0C`), `Shadow` (`0x20`), ProtoMan's LongSwrd command (`0x0A`), IceMan's Ice Bomb (`0x88`), and `AntiDmg`/`AntiSwrd` counters (`0x38`/`0x39`).
  - `EndAction_Clear3F` (`0x0800D5EC`): clears `AIData +0x44 & 0x0000003F` only, resetting charge and returning to Action `0x06`. Pending R/L activation bits (`0x4000`/`0x2000`) pressed during the action survive exit and activate on the first `Controller3Idle` frame. Used by `Buster` (`0x08`), normal completion of RockMan's `ChargedShot` (`0x24`, `0x080B6090`), and all other 19 Navis' weapon actions (`0x2D`, `0x3C`, `0x44`, `0x46`, `0x4B`, `0x50`, `0x52`, `0x56`, `0x66`, `0x68`, `0x6B`, `0x6C`, `0x6F`, `0x76`, `0x7F`, `0x80`, `0x83`, `0x89`, `0x8B`, `0x8C`, `0x8D`, `0x8E`, `0x8F`).
  - `EndAction_NoClear` (`0x0800D60E`): clears no `AIData +0x44` bits and preserves charge counters; used by `Move` (`0x07`), WoodMan jump (`0x6A`), and KnightMan jump (`0x7D`).
- **Interrupts (Flinch `0x03`, Paralysis `0x04`, Drag `0x05`)**: entry calls `CancelOperationOnInterrupt` (`0x08024D1E`) -> `ClearLRStance` (`0x080284BC`) and `0x08028664`, immediately clearing active L/R stances (`+0x40`/`+0x41`), PA mode, operated modes, and all pending L/R/PA bits (`0x0003E100`). Non-flinching hits (e.g. SuperArmor) do not enter these actions and preserve L/R stance. Action exit (`0x0801140C`, `0x0801149A`, `0x0801165A`) clears only `0x0000043F`, so L/R pressed during recovery frames stays deferred until Idle and activates on return to Action `0x06`.

## 9. `Controller3AttackAI` 5-State Dispatcher, Initial `0x8000` Snap & ProtoMan State `0x10` (`BR4J`)

Verified 2026-12-24 from `BR4J`:

- **Target-change guard (`0x080280AA`) & behaviour-change reset (`0x080B880C`)**:
  - `Controller3Idle` snapshots `op-state +0x44` (current target) into `+0x48` at exit (`0x080B87EA`). At `0x080280AA`, if `+0x44 != +0x48`, `Controller3AttackAI` clears `AIData +0x44` bit `0x8000` and returns for one tick.
  - Whenever `GetController3BehaviourIndex` (`0x08024FF4`) differs from `op-state +0x08`, `0x080B880C` updates `+0x08`, zeroes `+0x0C` (sub-state halfword) and `+0x30..+0x33` (timers), and calls `ResetController3Charge` (`0x08024FE0`).
- **Uniform `CannonAim` distance**: `gController3AttackActions` (`0x08028140`, 23 × 3 pointers) dispatches Guard and WindMan's two wind commands to `0x080284A8` (immediate execution + `ClearLRStance`), and **all other playable Navi slots** to `0x08028254`. Inside `0x08028254`, `CannonAim` (`0x08025528`) always uses the player's tactics distance `op-state +0x0E` with no per-Navi or per-move distance override.
- **Five states of `0x08028254` (`0x0802826C`)**:
  - **`0x00` (`0x08028280`)**: If `AIData +0x44 & 0x8000` (set on R/L activation by `0x0800C840`/`0x0800C85C`, not cleared by `UpdateController3Requests` or `0x0800D5BC`) is set, clears `0x8000` and checks `CannonAim`; if the actor is not on that panel, transitions to state `0x0C` and returns. Otherwise waits on `Controller3SlotReady` (`0x08028528`, dodging `IsPanelAttackThreat(x+dir, y)` via `StepAdjacent4Dir` while charging), then tracks `CannonAim` 1 orthogonal panel at a time (`StepTowardPanel` `0x08025764`, which tests `gPanelTestWords` + `ApplyLavaStepExclude` + `ReadWarningCell == 0` without adding `ENEMY_ATTACK[side]`, unlike `StepAdjacent*` which adds `0x50000000`/`0xA0000000`). A successful `StepTowardPanel` does **not** reset `op-state +0x4F` (stuck counter); only exceeding `5` (`0x08028334`), firing in state `0x08` (`0x080283C6`), or finishing state `0x10` (`0x0802849E`) resets `+0x4F`.
  - **`0x04` (`0x080283AE`)**: Post-step / pause countdown (`ldrh [+0x32]; sub #1; bge`), returning to state `0x00` after `wait + 1` idle ticks (`1..=8` after a step, `9` for burst mode `3`).
  - **`0x08` (`0x080283BC`)**: Checks `Controller3SlotReady`; if unready returns to `0x00`. Otherwise zeroes `+0x4F` and calls `RunController3Attack` (`0x080237E8`). If `r1 != 0` (uniquely ProtoMan's charged Sword `0x08023C3E`, which stores chip `0x32` LongSwrd at `attack_block +0x14` and returns `r0 = 1, r1 = 1`), transitions to state `0x10` (`+0x0C = 0x0010`) without clearing stance or charge. Otherwise clears stance when `r0 != 0`, resets charge, and decrements `+0x32` (`1` shot from `ScheduleController3Burst` `0x080284D6`, returning to `0x00`).
  - **`0x0C` (`0x080283FA`, `Controller3AttackSnapToAim`)**: Sets `+0x0C = 8`, `+0x32 = 1`, calls `CannonAim`, and if `PanelWordAccept` succeeds under `gPanelTestWords`, calls `StartController3Move(col, row, 0)` directly to the formation cell.
  - **`0x10` (`0x0802842C`, `Controller3AttackChipUse`)**: Driven by sub-state `op-state +0x0D` (`0`, `4`, `8`). Sub `0` calls `BeginChipUse(chip=0x32 LongSwrd, GetOpTarget(side))`, sets `+0x0D = 4`, and falls through into Sub `4`. Sub `4` calls `DispatchChipUse` (category `0` `ChipUseShape`, reach list `9` = `{ {1, 0}, {2, 0} }`): if already in reach of a hittable target it advances to Sub `8` without moving; if reachable from a walkable own panel it warps directly via `0x0800D57A` (`Action 7`, `move_lag = 4`); otherwise it wanders randomly via `ChipUseFallbackCell` (`0x0800FF70` -> `0x0800D57A`) and increments `+0x4F`, advancing to Sub `8` once `+0x4F >= 5`. Sub `8` calls `ClearLRStance`, `ResetController3Charge`, and `StartOperatorChipAction` (`0x08024A0E`) with chip `0x32` and the computed damage `(Attack + 1) * 20 + 20`, then zeroes `+0x4F` and `+0x0C`.

## 10. Status-Impaired Behaviour 7 (`0x080B8864`), Blind/Confused Chip Use (`+0xA == 8`, `0x080B8908`) & Buster Rapid (`BR4J`)

Verified 2026-12-24 from `BR4J`:

- **Priority (`GetController3BehaviourIndex` `0x08024FF4`)**: Checked strictly in order:
  1. Operated modes (`op-state +0xB != 0xFF`) -> `3..=6`
  2. Marking (`op-state +0x16 != 0`) -> `0`
  3. **Blind or Confused (`0x080139EE & 0x0000A000 != 0`) -> `7`** (`0x080B8864`)
  4. PA input mode (`op-state +0x50 != 0`) -> `9` (`0x08028650`)
  5. R stance (`op-state +0x40 != 0`) -> `2` (`0x080280A8`)
  6. L stance (`op-state +0x41 != 0`) -> `10` (`0x080280A8`)
  7. Default AI -> `1` (`0x08027F6C`)
  - Consequently, Blind (`0x2000`) and Confused (`0x8000`) preempt PA input mode (`pa_ticks` freezes while gold pulse `0x0801113A` continues because it checks `+0x50` directly), R/L stances (preserving `+0x40`/`+0x41` while suppressing stance pulse/charge/firing), and Default AI, while Operated Modes and Marking preempt Blind/Confused.
  - `Controller3PadUpdate` (`0x0800C7F2`) does **not** invert LEFT/RIGHT chip cursor under Confusion (unlike Controller 0/1/2 at `0x0800C76C`).
- **Behaviour 7/8 (`Controller3ImpairedIdle` `0x080B8864`)**:
  - First calls `0x08024806` (peek confirmed hand; returns `0xFFFF` if `AIData +0x3A != 0` or `flag1 & 0x1000` sliding). If a chip is waiting, sets `op-state +0xA = 8`, `+0xC = 0`, calls `ResetController3Charge` (`0x08024FE0`), and returns.
  - Otherwise dispatches `op-state +0xC` through `0x080B8894`:
    - **`0` (`0x080B88A4`)**: Calls `PickController3ImpairedStep` (`0x08025908`), which checks `CanActorMove` (`0x0800B5C6`, rejecting `flag1 & 0x5040` or panel type `0xA` without FloatShoes `0x20`) and collects weighted walkable orthogonal neighbors using `gPanelTestWords` (`0x0800CF28`) alone (no lava, enemy-attack, or warning filters) from `gController3ImpairedStepWeights` (`0x08025988`, 4 × 3 bytes: Up `(0,-1)` weight 6, Down `(0,+1)` weight 6, Forward `(+dir,0)` weight 2, Backward `(-dir,0)` weight 2). If none (`r0 == 0`), returns without drawing RNG or firing buster. Otherwise rolls `((gRandomPick() >> 7) & 0xF) < 4` (25% -> `+0xC = 12` to fire buster after waiting; 75% -> `+0xC = 8` to step again), calls `StartController3Move(col, row, 0)`, and stores `GetController3MovePause()` (`0..=7`) at `+0x32`.
    - **`4` (`0x080B88E0`)**: Calls `FireController3ImpairedBuster` (`0x080237BC`), which restores live `NaviStats +6` (Rapid) from `NaviStatsSource +6` (`0x0800E430` -> `0x0800E3BC`), then fires `0x08023CE8` for MetalMan (`NaviStats +0x23 == 9`, breaking shot row 16, gauge `+0x100`) or `0x08023936` for all other navis (plain buster row 0, gauge `+0x200` for MegaMan / `+0x100` for others), and resets `+0xC = 0`. By contrast, `RunController3Attack` (`0x080237E8` at `0x080237F4`) sets live `NaviStats +6 = 4` before executing L/R commands.
    - **`8` (`0x080B88EC`) / `12` (`0x080B88FA`)**: Decrements `+0x32` with `sub #1; bge` (`pause + 1` = `1..=8` idle ticks), transitioning to `+0xC = 0` or `+0xC = 4` respectively.
- **Blind/Confused Chip Use (`Controller3ImpairedChipUse` `+0xA == 8`, `0x080B8908`)**:
  - Dispatches `op-state +0xC` through `0x080B891C` (`0`, `4`, `8`), never calling `DispatchChipUse` (`0x0800FBB8`) or testing chip record `+0x16` bit 7:
    - **`0` (`0x080B8928`)**: Peeks confirmed hand via `0x08024806`; if `0xFFFF`, resets `+0xA = 0, +0xC = 0`. Else calls `ChipUseFallbackCell` (`0x0800FF70`), starts `StartController3Move(col, row, 0)`, stores `GetController3MovePause()` at `+0x32`, and enters `+0xC = 4` (or `+0xC = 8` if `r0 == 0`).
    - **`4` (`0x080B895E`)**: Decrements `+0x32` with `sub #1; bgt` (`max(1, pause)` = `1..=7` idle ticks), then enters `+0xC = 8`.
    - **`8` (`0x080B896C`)**: Calls `ReadController3Chip` (`0x08024870`, which does not gate on `SLIDING`), executes `StartController3Chip` (`0x080249B6`), pops the confirmed hand (`0x08024506`), zeroes `+0x36`/`+0x38`, and resets `+0xA = 0, +0xC = 0`.
  - `CancelOperationOnInterrupt` (`0x08024D1E`) does not clear `+0xA` or `+0xC`.
