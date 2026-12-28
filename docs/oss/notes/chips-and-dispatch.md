# B6XJ battle card checks

Verified on the Japanese ARM9 image with OV0 and OV9 loaded. Addresses refer to those overlays' RAM views.

## Card codes

Read the first five bytes of each of 240 records at `0x02082E44 + 32 * id`. Among the 181 library records (`+9 != 0xFF`), 127 are Standard and 54 Navi. Dropping each `0xFF` code leaves **680** pairs. Exactly **39** records include `0x1B` (star), 38 Standard plus GutsMan at ID 163. ID 147 has only a star. The other ten changed codes of existing cards are 72–74, 80, 151–153 and 184–186. Five further Navi records acquired their first codes.

The tables reached from OV9 `0x021D0088` have 42, 93 and 34 entries of lengths 3, 4 and 5, respectively. The eight four-pick Omega forms per tier are `1234`, `2345`, `1123`, `1233`, `2234`, `2344`, `3345` and `3455` in the corresponding card's five-code list. There is no middle repeat. The two-star Power Cannon entries end in `KK` and `LL`.

## Custom keys and chip effects

Verified on B6XJ rev 0, 2026-12-16.

- Custom reads the description shortcut at OV0 `0x020672FE` before Select, L, movement and the A/B checks. `0x02067EEC` tests newly pressed buttons at CustomState + 0x38 against `0x0900` (R or Y), saves the previous state at +0x13 and enters state 0x14. The return check at `0x02067F04` accepts `0x09F3`.
- Interupt (83) displays banner 0x53 through OV9 `0x021B6158`. After the 30-tick counter, `0x021B61CA` calls `0x021B6218`, requests sound 207 and holds for 90 ticks. Side 0 targets the cursor at battle state +0x85. Side 1 increments the local cursor at +0x19 and its mirror at +1. Each increment is conditional on the byte being below 5. This skips just **one** pending chip. The cursor copies for the same hand do not represent separate chips.
- LifeSavr uses Act[77] (OV0 `0x020856E8` to OV9 `0x021CC610`). `0x021CC7CA` loads 500 from `0x021CC7FC` for the heal call to `0x0206D724`. After the animation, `0x021B76B8` reads 480 from `0x021B76D0` for `0x0206F160` and requests sound 145. The invisibility period is eight seconds at 60 ticks per second.
- Timed PAs use Dim[4]. After waits of 12 and 8 ticks, OV9 `0x021B4D1C` starts the 40-tick hold. The same update spawns Fx00[44] with side-dependent flip at `0x021B4D42`, writes the chip and 300/600 timer from `0x021D1F28`, grants invisibility and requests sound 145 once. Fx00[44] at `0x021CFED4` uses sprite 201, animation 0 (12 ticks). Recovery Fx00[14] at `0x021CFE5C` uses sprite 247, animation 0 (16 ticks).
- Bass uses Act[76] at OV9 `0x021CC2E0`. Sprite 106 animations 2, 3, 5 and 1 last 4, 9, 15 and 4 ticks respectively. The charge hold at `0x021CC3F8` is 60 ticks. The 15 delays at `0x021D4344` repeat 8, 12, 16 five times. The row selector at `0x021CC48A` chooses one of four 16-byte records at `0x021D4354`. The post-volley wait at `0x021CC4F2` lasts 60 ticks.

## Sprite shake during dimming

Verified on B6XJ rev 0, 2026-12-14. **A panel contact can start 40 ticks of sprite shake before any HP is lost.** Each new contact restarts the timer. Damage settlement and sprite shake have separate entry points.

- OV0 `0x0206D9B0` checks the dimming byte at `[r10+0x4C]+7` and the allocation mask at `0x020B4B40`. Of the eight actors at `0x020B44E0` (stride `0xCC`), each allocated opponent matching panel bytes `+0x18/+0x19` gets 40 at `actor+0x90+0x34`. The test uses the side at `+0x16` and does not consult damage or HP.
- OV0 `0x0205F208` combines a dimmed panel hit with that call. `0x0205F21E` submits the hit alone. Bass (OV9 Atk58) checks a per-shot latch at `+0x0C` and calls `0x021CC5A2` at `0x021B359C` to trigger shake and record the panel. The later submission at `0x021CC5F2` uses the damage-only entry. Roll also separates the calls at `0x021C63C2` and `0x021C63EE`.
- WoodMan Act01 spawns Atk02 with subtype 1 at OV9 `0x021B8BCA`. The spike shakes the target at `0x021A88D4` on emergence, then dispatches damage alone at `0x021A89BE` after its 30-tick timer. In a link battle MagicMan Atk56 takes the ordinary branch via `0x021B325C`, shakes on finding its target at `0x021B30DA`, then waits for the circle animation to finish before calling the damage helper at `0x021B31BE` (submission at `0x021B328E`).
- OV0 `0x0205F914` clears the signed pixel offsets at `sprite+0x30/+0x32`. If `sprite+0x38` points to another sprite, it copies that sprite's offsets. Otherwise a positive timer decrements once and `0x0205F94C` draws X then Y from `0x0205FB20` as `(next & 7) - 4` each. This continues after dimming ends. ITCM `0x01FF972C` applies X after horizontal mirroring and applies Y to the ground and sprite positions while retaining the unshifted depth.
- Executing the two OV0 routines with one allocated opponent confirmed the side, panel and dimming checks, restart from 39 to 40, and all 40 draws per axis after clearing dimming. Seed `0xA338244F` gives `(1, -3)`, `(2, -1)` on ticks 1 and 2 and `(3, 1)` on tick 40. Tick 41 clears both offsets and leaves the RNG at `0xC5844EE5`.

## Damage timing during dimming

Verified on B6XJ rev 0, 2026-12-16. OV9 submits a hit to OV0 `0x0205F208` (shake and damage) or `0x0205F21E` (damage only). The times below describe the attacker's submission. The target processes that hit on its next update.

| Attack | Submission in OV9 |
| --- | --- |
| Bass | At `0x021CC4CE` the actor spawns a wave and increments the count. When it reaches 15, `0x021CC4F2` initializes the 60-tick recovery and `0x021CC4FE` calls `0x021CC5C8` in that same update. This scans the three row masks at +0x6D..+0x6F and sends one hit per marked panel at `0x021CC5F2`. Further projectile contacts can still shake the target. There is no second submission on exit. |
| StoneMan | With initialization at tick 0, the three 161-tick cycles select panels at ticks 161, 322 and 483. Each selection increments a per-panel count at `0x021C05D6`. Tick 484 exits the loop at `0x021C04EE`. Tick 485 initializes a 29-tick delay at `0x021C0610`. At tick 514, `0x021C0626` calls `0x021C0668` to multiply power by the count for each eligible target and submit at `0x021C06AA`. The final 30-tick hold follows. |
| Steal | A blocked pod takes the branch at `0x021AA358` and calls `0x0205F208` at `0x021AA36E` on impact during dimming. |
| HvyStamp | The landing handler at `0x021CCF9C` clamps height to zero, starts a 45-tick camera shake, plays sound 126, selects animation 29 and submits at `0x021CD00E` in one update. |
| Storm | When animation 31 ends, `0x021C7110` selects animation 33. The 120-tick spin begins and `0x021C713E` calls `0x021C724C` immediately. |
| Double Hero and Double Hero 2 | Both use actor 78. At charge expiry `0x021CC9DA` loads the 35-shot counter and selects animation 4, then `0x021CC9E6` calls `0x021CCB1C` once. All subsequent shot and slash effects are visual. |

## Steal and panel ownership

Verified on B6XJ rev 0, 2026-12-14. **Steal lasts until the third turn change after the most recent cast, subject to occupancy.** A cast on turn 1 normally returns the territory before turn 4. Waiting within a turn or regenerating a broken panel leaves ownership unchanged. The two back columns (x = 1 and 6) cannot change sides through Steal.

- Chip 76 uses OV0 `DimSetupJumpTable[2]` at `0x02084D90`. Its OV9 handler `0x021B4B14` sets a 30-tick counter, scans for the first opposing column via `0x0205F128`, calls `0x021AA41C` once per row with damage 10, and waits 60 ticks.
- Attack `0x17` at `0x021AA2B0` uses sprite 139 and sounds 120/121. Its height drops from `0x01000000` by `0x80000` per step. On impact, `0x021AA3CA` checks collision attribute 52 and mask `0x02000400`. A blocked pod takes the damage branch at `0x021AA358` before the column check. The capture branch at `0x021AA374` skips both x values in `0x021D119C` (6, 1). Otherwise it indexes `0x021D1198` by side and passes 1 or 3 to `0x0206D7E4`. This also repairs empty holes already owned by the caster in a partially captured column. The write has no previous-owner check.
- OV0 `0x0206D7E4` writes the state byte at `0x020BB61C + i`, where `i = 8*y + x`. Bit 0 denotes solid ground and bit 1 selects the owner. For solid panels it sets the halfword at `0x020BB39C + 16*i + 8` to 900. The hole update at `0x0206C39C` reloads 900 on solid ground and decrements only on a hole. At zero, `0x0206C3C4` sets bit 0 and preserves bit 1.
### Turn change and blocked returns

1. At the end of the chip, OV9 `0x021B4BF6..0x021B4C0A` binds the battle state through `0x0205E72E` and writes 3 at `gBattleState + 0x87`. Both players reset this same byte. There is no check for how many pods changed ownership.
2. OV0 `0x0206CCD6..0x0206CCEE` increments the turn, decrements that byte if positive and enters state `0x18`. The entry at `0x02085434` dispatches `0x0206CE96`. Its first phase calls `0x0206D290`, which skips the return if the counter is still positive or if side 0 already owns nine panels.
3. The scan order at `0x020854BC` is 2, 3, 5, 4 or its mirror. The masks at `0x020854C4` exclude `0x02000C20` for side 1 on side 0's home half and `0x02000C12` for the reverse direction. A column qualifies only if every cell is already home or can return. One blocked stolen cell holds the column and any column closer to center on that half. With the counter at zero, the next turn change tries again.
4. Up to six packed cells (`8*y+x`) go into `gBattleState + 0x88`. A nonempty list triggers a 64-tick flash. `0x0206CECC` calls `0x0206D34C` with the remaining count. At zero the routine writes solid home tiles from `0x020854E4` through `0x0206D7E4`. The following wait is 30 ticks, or 10 if the list was empty.

In isolated ARM9 execution, a center column captured from either side persisted through 3,600 hole updates. Executing the chip's final counter write and the turn transitions produced counts 2, 1, 0 and restored the column on the third transition. A second cast on turn 3 postponed both columns until turn 6. With columns 4 and 5 stolen, a side 0 body on column 5 held both. A body on column 4 allowed only column 5 to return. Removing the body allowed the remainder to return at the next transition.

## Rogue

The OV0 pointer at `0x020694C4` is `0x0207D1FC`. Attack `0x61` therefore reads `0x0207D380` (word `0x021B46C5`), **not** the zero at `0x0207D384`. The entry runs in OV9.

- `0x021CFDA8` scans columns ahead and rows 1 to 3, then saves the panel immediately before the first target. `0x021CFCEC` advances one column from there for the attack spawn at `0x021CFCFC`.
- `0x021B4878` creates Attack `0x61`. The handler loads sprite 323 (`0x143`). The first two cut cues are 15 ticks apart (`0x021B475A`, `0x021B4776`).
- `0x021B4796` computes three times the base damage for `0x021B4808`, which iterates the center row and the rows directly above and below. It restores base power at `0x021B47A6`. `0x021B47A8` sets the horizontal step to 8 pixels multiplied by facing. The next panel changes at `0x021B47DC` call the same three-row routine at single power. The center hit is 180 for an unmodified 60-power card.

## ClockMan

`0x0205FCD4` points at `0x02075090`, the base of the effects dispatch table. Effect `0x57` runs at `0x021A810C`. The clock and its two hands use sprite 314, animations 0, 1, 2. At `0x021A8182` the countdown begins at 120. When it expires, a further 30 ticks precede the spawn at `0x021A821C`. `0x021A7D10` creates effect `0x53` with a hold of 90. The parent waits 119 and 60 more ticks, then signals completion through byte `+0x7C` at `0x021A8250`.

The effect uses sprite 315, waits six ticks and invokes `0x021A7C60`. The x positions are the selected column (`0x021D0690`) and 40 pixels to its right. Each gets the three y positions −4, 20 and 44. The dimming path passes all six positions to `0x0205F21E`. `0x021A8280` uses `0x0205F128` and the edge adjustments at `0x021D0708` to keep the pair inside the grid. This hits the first two enemy columns on a fresh field.

## SS MegaMan and the two new PAs

- `0x021CF730` starts from the opposing edge in row 2, scanning back for the front friendly panel. The six offsets read through `0x021D4AE4` are one and two spaces forward on each row. `0x021CF818` searches columns ahead with row priority 2, 1, 3. `0x021CF8E0` returns one panel before the target. The last sweep starts one panel ahead, up to three panels, at `0x021CF666`. `0x021CF85C` merges equal coordinates and `0x021CF898` submits each panel once at its accumulated multiplier.
- The OV0 pointer at `0x0206DA1C` is `0x020855B4`. Double Hero 2 spawns actors 78 (`0x021CCB60`) and 79 (`0x021CCE04`). The first carries the damage. At `0x021CC9E6`, after the 96-tick charge, it calls `0x021CCB1C`. The other actor uses sprite 317 from `0x021D4418` and scatters the slash effects at `0x021CCD88`.
- Double MegaMan spawns attacks `0x5E`, `0x5F`, `0x60` from `0x021CFAD4`. Attack `0x5E` loads sprite 0, `0x5F` loads sprite 116, and `0x60` loads sprite 222. The 500-power hit at `0x021B41A0` and the 450-power Double Hero 2 hit at `0x021CCB1C` use `0x0205F894`. It scans columns strictly ahead in the actor's facing direction. The masks at `0x02075088` are `0x8A0` and `0x850`. The scan includes all three battle rows.

## Crossover targeting and sword timing (B6XJ)

Both Rogue (`0x021CFDC0`) and SS MegaMan (`0x021CF830`) call OV0 `0x0206DA6C`. It enumerates actor slots via `0x0206DA38`, checking opposite side, nonzero HP and exact panel coordinates. Attack-pool earth and steel blocks cannot attract the lock. The area damage routines still process their panels.

None of the three OSS-exclusive Navi chips require solid ground for actor placement or attack traversal (verified on B6XJ rev 0, 2026-12-28):

- `ClockMan` (`Act84` `0x021CE356`, `Eff57` `0x021A8284`): both `0x021D4760` and `0x021D06F8` use `[req=2, excl=0]` / `[req=0, excl=2]` (panel ownership only, no `solid` bit 0), so ClockMan can appear on a hole in row 2 and its two-column beam strikes across holes.
- `SS MegaMan` (`Act86` `0x021CF730`): `0x021D4AD0` uses `[req=0, excl=2]` / `[req=2, excl=0]` (ownership only, no `solid` bit 0) for its initial row-2 spawn, and `0x021CF8E0` warps directly to `(target_x - facing, target_y)` without testing solidity.
- `Rogue` (`Act115` `0x021CFDA8`): `RogueSelectTarget` stores `(target_x - facing, target_y)` without testing solidity, and `Atk61` (`0x021B47C6`) tests only `IsObjInFieldBounds` (`0x0205EF78`), crossing holes.
- `ColorMan` (`Dim23` `0x021B6892`, `Atk10` `0x021A9CAE..0x021A9D14`): retains EXE1's unconditional hole-agnostic spawn at `([1, 6], 1..3)` and bit-7 (`0x84`/`0x85`) `Atk10` bypass of the `GetPanelFlags & 1` check (`0x021A9CF0`), calling `0x0205EF78` (`1 <= x <= 6 && 1 <= y <= 3`) so both Fire and Aqua towers cross holes.

War-Rock is an attack object (Atk5D) at height 20 with a ground shadow. Act86 at `0x021CF59C` skips the two four-tick warp animations if there is no target or the destination equals the current panel. Animation 39 holds for 15 ticks. Body animation 6 and sword sprite 121 start together at `0x021CF612`. The hit flag follows six ticks of startup. After the 22-tick swing, `0x021CF6B4` releases the sword and leaves the body on its final frame for 30 ticks before switching to animation 3.

## Field chip timing (B6XJ)

- TimeBom calls `0x0205F4A2` at `0x021B547E`. It selects the first solid enemy column and tries free panels first, then all solid enemy panels in that column. The row index is the upper 31 bits of the updated RNG state modulo the number of candidates.
- Mine at `0x021AE30C` builds one bottom-to-top, left-to-right list. The call at `0x021AE336` swaps 20 pairs. At `0x021AE3AE` each of 15 stops flashes for two ticks and hides for two. The index wraps modulo the list length.
- Anubis calls `0x021B8090` from `0x021AF428`. The incremented counter signals poison when its low three bits equal seven (7 and 15). At 16 the counter resets and the mist draws from a list shuffled once per candidate. The receiver at `0x021B80AE` decrements HP by one.
- Remobit uses the same steps as EXE1 at `0x021D18E8`. The drone sets height 40 at `0x021AEC06`, then descends one pixel per tick. The separate windup setup at `0x021AEF48` loads 30. The tower retains the looping signal sprite (Eff00[40], animation 5) at `0x021AFB64` and frees it at `0x021AFBF6`.

## Quake impact

Verified B6XJ rev 0 on 2026-12-15. OV0 attack entry 0x23 at `0x0207D288` points to OV9 `0x021ABB74`. The landing state starts at `0x021ABD1C`.

- Center. After sound 126, `0x021ABD4C` calls Atk19 with configuration `0x02030019` and duration 1. On contact the default spark is Fx00[0x19] (sprite 265, animation 0, six frames). Fx00 steps the sprite at `0x021A432C` during initialization before calling the update routine at `0x021A4340`. A hole skips the shake, crack and splash.
- Neighbors. The loop at `0x021ABD84` walks signed pairs at `0x021D137C` backwards using byte counts 0, 4 and 8 at `0x021D1384`. Quake1 has no extra tiles. Quake2 visits down then up. Quake3 visits right, left, down and up. Only solid neighbors receive Eff04 via `0x021ABDBA`.
- Despawn. All three tiers set +0x1C to 90 and enter state 0x14. On the next update the subtraction yields 89, so `bls` at `0x021ABDDC` falls through. The call at `0x021ABDE8` creates Fx00[0x0F] at the center even on a miss or a hole (sprite 248, animation 0, four frames). The boulder then enters destruction state 8.

## Y shield against Drain and Remobit

Verified on B6XJ rev 0, 2026-12-17. The mosquito cards (Drain 1–3) and the movement penalty called Drain use separate paths.

- In OV9 Act38 (`0x021C77B4`), the mosquito tests the leading panel, then calls `0x0205F208` at `0x021C7908` with the card's damage. At `0x021C790E..0x021C7926` it independently credits that amount to the attacker via `0x0206D724`. Recovery does not depend on the defender losing HP.
- All three Remobit routes use the strike at `0x021AEF6E`. It creates effect 0x2A via `0x021A6510`. At `0x021A6494..0x021A64A4`, the effect passes the side's word from `0x021D0444` (`0x00800048` or `0x00800088`) to `0x021AA4BE`. Both carry the movement penalty flag `0x00800000`.
- On either hit, OV0 `0x0206EA3A..0x0206EA40` tests the active guard at object +0x68. The guard branch at `0x0206EA96` signals the shield and writes zero to navi +0x30. Absent separate queued damage at +0x0E, `0x0206E9AC` skips the hit handler. The defender takes no damage and a guarded Remobit cannot start or refresh the movement penalty. An unguarded normal hit reaches `0x0206EB48`. The [movement counter](../diff-vs-exe1.md#d-combat-diffs-ironbody-aura-timer-armors-wind) restarts at zero for 600 ticks and charges 10 HP every third completed step.
