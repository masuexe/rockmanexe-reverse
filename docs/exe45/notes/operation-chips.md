# BR4J operation chips in battle

Verified 2026-12-18 from the JP ROM. The record fields are in [the chip table](../chip-table.md).
[Operated modes](mode-behaviours.md) covers the attack blocks for the three repeating modes and the charge action.

## Confirming a chip

Controller 3 tests bit 7 of chip byte `+0x16` at `0x080B89D6`. When set, the branch at
`0x080B89DE` goes directly to `0x080B89F8`. A chip can have a positioning category
at `+0x1F` and still skip it. Bit 0 controls gauge deduction separately.

Both positioning tables at `0x08027A0C` and `0x08027B08` use `ChipUseAdvance` at offset 4.
For category 46, `0x08027A14` uses the tactics target and distance for the desired cell,
and the chip target at slot `+8` for the hittability test. If the cell fails the panel test,
`0x08027ABC` scans from the next column toward the enemy. With no success the actor tries
a random legal cell in that row, then `0x0800FF70`. Category 47 takes the row from
the chip target. The failure branch at `0x08027B50` clears the running and result bytes
and calls `0x0800FF70`. Neither branch advances the target.

## Marking

Entry 15 at `0x080B5D94` calls `0x08024D58`, which stores 600 at operation-state `+0x16`.
Each battle tick (`0x08024C70..0x08024C7E`), while `+0x16 > 0`, the timer decrements and
calls `0x0800B8E8(2)`, refreshing the 2-tick invulnerability timer (`[collision + 0x1C] = 2`)
and setting `f1::INVULNERABLE` (`0x8`) — granting complete damage immunity and the flashing
green invulnerability shader (`0x08010D7C`) for the full 10-second duration.
The idle dispatch (`0x08024FF4`) checks `+0x16 != 0` before PA mode (`+0x50`) and R/L stance
(`+0x40`/`+0x41`), returning behaviour index `0` (`0x080B8570`), so neither PA behaviour 9
nor R/L charge/stance pulse (`0x0800C51C`) runs while Marking is active.
`0x080B8570` gives a confirmed chip priority (setting `+0xA = 4`, `+0xC = 0`, and calling
`ResetChargeLevels`); otherwise it dispatches `+0xC` across a 3-state table at `0x080B859C`:
- **State 0 (`0x080B85A8`)**: tests `0x0800AB1C(col + dir, side) >= 3` and
  `PanelWordAccept(col + dir, row, gPanelTestWords())` (no threat filter); if both pass,
  starts `StartController3Move(col + dir, row, lag=0)` and transitions `+0xC = 8`. Otherwise
  loads the opposing navi via `RecordParent(side ^ 1)` (`0x0800CF82`):
  - When `enemy.row == actor.row` (`0x080B85E8`), calls `OperatedCommand([op-state + 0x7], actor)`
    (`0x080232A4`). With flag `0x1E30` clear (standard Real Operation), `op-state +0x7` is `0`
    (only written by `0x080090D0` in EXE4-link advice), and all 23 entries of
    `gCommandRoutinesKind0` (`0x080233B8`) point to `gCommandNothing` (`0x0802359D`, returning `0`)
    with all 23 `gCommandFlags[0]` bytes (`0x08023556`) equal to `0` — so the navi stands idle
    without firing buster or any R/L weapon and adds 0 gauge.
  - When `enemy.row != actor.row` (`0x080B85F0`), tests `(col, row + sign(enemy.row - row))`
    with `gPanelTestWords()`; if walkable, starts `StartController3Move(..., lag=0)` and sets
    `+0xC = 8`, else sets `+0xC = 4`.
- **State 4 (`0x080B8626`)**: picks a random walkable vertical neighbor from `0x080B8650`
  (`(0,-1), (0,+1)`) via `0x08010078` + `gPanelTestWords()` (falling back to `(col, row)`),
  starts `StartController3Move(..., lag=0)`, and sets `+0xC = 8`.
- **State 8 (`0x080B8658`)**: loads `GetCommandPause()` into `+0x32` on first entry (`+0xD == 0`
  -> `+0xD = 4`), then decrements `+0x32` through zero (`pause + 1` ticks) before resetting `+0xC = 0`.

## Giga chip fixed damage (`RedSun` / `BlueMoonRay`)

Formula entries 47 (`0x0801ADA7`, RedSun `0x130`) and 48 (`0x0801ADDF`, BlueMoonRay
`0x135`) in `0x0801AB58` call `IsRealOperation()` (`0x08045280`), which unconditionally
returns `1` (`Z=0`), skipping EXE4's rival-win scaling and always taking the `+200`
branch: `0x0801ADD8` returns `200 + 100 = 300` for RedSun, and `0x0801AE10` returns
`200 + 200 = 400` for BlueMoonRay.

## Time freeze

The dispatcher at `0x080B50DE` indexes `0x080230A8` by sub-action.

| Sub-action | Spawner | Effect type | Chip |
|---|---|---|---|
| 0x4B | `0x080B3DCA` | 0x7E | BlackWeapon |
| 0x4C | `0x080B3E82` | 0x7F | Four element powers |
| 0x4D | `0x080B3F26` | 0x80 | Final Gun's internal 0x182 |

BlackWeapon calls `0x08091094` at `0x080B3DB0`. Its actor init (`0x08090F48`) suppresses
ground shadow for JunkMan (`navi == 10`, `0x08090F72`) and sets `[layer + 0x6] = 1` on the
overlay returned by `EquipNaviCopyLayer` (`0x08090FCC`). The actor's two countdowns at
`0x08091004` and `0x08091040` start at 60 and 30 and include zero (61 + 31 = 92 ticks, no SFX).
During the 61-tick countdown (`0x08091014..0x0809102E`), whenever `(timer & 2) != 0` it switches
the copy's sprite palette (`0x0800272C`) to `GetNaviBlackPalette()` (`0x0800C39E` ->
`[0x0800C3BD + navi]`, palette 1 or 2 — every playable navi's all-black silhouette palette),
and restores the normal palette (`0x0800C9BC`) when `(timer & 2) == 0`. At `0x08091058`
it writes NaviStats `+0x0E = 6`, `+0x2B = 1`, `+7 = 4` and `+6 = 4`.
[The buster routines](buster-stats.md) use the second of these bytes: across all 29 callers
of `AttackDamage` (`0x08024270`), only standard buster (`0x08023956`) and MetalMan's breaking
buster (`0x08023D08`) pass `r0 = 0` (returning `8` when `+0x2B != 0`); all other 27 callers
pass `r0 = 1`, preserving their usual damage.

BugFix (chip 0x0CE, sub-action 0x1D) spawns controller 0x3B at `0x080AF5AC`.
Its effect calls `NaviStatsInit` from `0x080AF590`. The stores at `0x080AF5CE`
clear `+0x0D`, `+8`, `+0x0E` and `+0x0F`, set `+0x1B` to 0xFF and restore
`+0x0A` from the initial copy. After BlackWeapon this clears the HP drain
and retains the buster override and rapid and charge levels.

The effect at `0x080B3E30` writes 480 to AIData halfword `+0x3C + 2 * parameter`
and zero to the other three counters. The parameter is the record's word at `+0x10`.
Parameter 0 also calls `0x080AD644` with row 3 and waits for the panel changer.
The 20-byte row at `0x080AD354` selects grass (6), all panels except missing ones
(mask 0x8000 on both sides), 64 ticks. Other parameters skip this call.

`ReadController3Chip` reads the confirmed chip's element byte at `0x080248C8`
and indexes `0x08024970`. The handlers below test the matching halfword.

| Element | Parameter | Handler | Active result |
|---|---|---|---|
| Null | — | `0x08024984` | unchanged |
| Fire | 0 | `0x08024986` | add 40 to bonus r2 |
| Aqua | 1 | `0x08024990` | add 0x8000 to damage r1 |
| Elec | 2 | `0x0802499C` | add 40 to bonus r2 |
| Wood | 3 | `0x080249A8` | add 0x8000 to damage r1 |

Final Gun uses `0x080249B6(0x182, 50, 0)` (record `0x182` has family `0x09` summon,
`+0x0A = 0x84` = 132 stamina, damage `50`). Its controller calls `0x08091266`
at `0x080B3F0C`. The actor init (`0x080910E8`) suppresses ground shadow for JunkMan (`navi == 10`,
`0x08091112`), skips `EquipNaviCopyLayer` for KnightMan (`navi == 17`, `0x0809115A`), sets
initial animation `0x0A` (`0x08091122`), and initializes 12 shots at `0x080911A0`. Each shot uses
animation 0x12. At timer 1 it plays sound 0x6A, looks up the opposing navi again,
calls `0x08094BAE` (`SpawnDimmingHitbox`) on that panel with `r3 = 0x00100000`
(Z = 16 px), `r4 = 0x06050501` (region `0x01`, hit spark `0x05`, target `0x05`,
self type `0x06`), and `r7 = 3`, and attaches the muzzle flash (`SpawnWeaponAttachment`
with `r4 = 0x010010 | (navi_index << 8)`: row `0x10` of `0x0809486C` = sprite `0C-06`,
palette 0, lift 0, animation = `NaviStats +0x23`, while-dimmed bit = 1). In the hit
spark table `gHitSparkTable` (`0x080AB034`, 13 × 4-byte rows of category/index/anim/palette),
row `0x05` is `14-04` anim 0 palette 0 (10 steps, the charged-shot pink flash), whereas
row `0x07` is `14-01` anim 0 palette 0 (26 steps, cannon impact). After five ticks
`0x08091224` clears the attachment link (`[r5+0x64] = 0`) and counts down from 8
through zero before decrementing the shot count.
