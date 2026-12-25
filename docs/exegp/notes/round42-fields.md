# Round 42 — All seven fields, field setters and Hole Slot-In suppression

Verified 2026-12-25 on A89J (and 16-byte catalog parity verified
against A89E for all 7 field setter chips `184`–`190`). Continuous
battles across all 64 pairings of the eight verified Navis support all
seven fields (`0x0200B82D` = `0`–`6`) and all seven field setter chips
(`184`–`190`, ordinary slots).

## Field setter chips (`184`–`190`, ordinary slots)

All seven setters share `HP = 10`, `SP = 60`, `AP = 0`, `MB = 20`,
`accuracy = 100` (0 diffs between A89J and A89E):

| Chip ID | Effect word | Destination field (`0x0200B82D`) |
|---:|---|---:|
| 184 | `0x00E1` | `1` (Lava) |
| 185 | `0x00E2` | `2` (Ice) |
| 186 | `0x00E3` | `3` (Grass) |
| 187 | `0x00E4` | `4` (Aluminum) |
| 188 | `0x00E6` | `6` (Poison) |
| 189 | `0x00E5` | `5` (Hole) |
| 190 | `0x00E0` | `0` (Normal) |

- Each setter consumes 1 draw (plus 1 tie draw if initiative is tied),
  skips accuracy, preserves any active opposing Barrier, adds `+5` to
  both gauges, and switches `0x0200B82D` immediately for subsequent
  actions in the same turn.
- In AI Slot-In (`0x0802EC7C` -> `0x0803FB50` at `0x0802EEA6`), field
  setters check `dest != current_field` before the 50% gate, so they
  are kept in ordinary slots for standard attack-socket previews.

## Field bonuses, accuracy and elemental field clearing

- **Additive field damage bonus (`+6`)**: Fire attacks on Grass (`3`)
  and Elec attacks on Ice (`2`) or Aluminum (`4`) add `+6` to base
  scale `10`. This stacks additively with same-element (`+6`, program
  and socket chips only) and weakness (`+6`):
  - Elemental Navi attacks reach `2.2x` (`scale = 22`): FireMan (AP 60)
    vs WoodMan on Grass deals `140`; ElecMan (AP 20) vs IceMan on Ice
    or Aluminum deals `50`.
  - Elemental program/socket chips reach `2.8x` (`scale = 28`): FireMan
    chip `15` (AP 50) vs WoodMan on Grass deals `140`; ElecMan chip `68`
    (AP 60) vs IceMan on Ice deals `170`.
- **Ice (`2`) accuracy penalty**: Non-Water Navis take `-15` to hit
  limit on programs, R/L sockets and Navi attacks. Water Navis (IceMan)
  are exempt.
- **Elemental field clearing**: Applies to ordinary programs, R/L
  socket attacks, **and** elemental Navi attacks — even on a miss or
  Barrier absorption — after damage is evaluated on the original field:
  - Fire (`element = 1`) on Grass (`3`) -> Normal (`0`)
  - Water (`element = 2`) on Lava (`1`) -> Normal (`0`)
  - Wood (`element = 3`) on Aluminum (`4`) -> Grass (`3`)

## Hole (`5`) blocking and AI Slot-In suppression

- None of the eight verified Navi attacks (`200`, `201`, `203`,
  `208`–`211`, `239`) are blocked on Hole (`5`).
- Programs and manual R/L socket attacks whose effect word matches
  `gProgramBlockedOnHoles` (`0x0803F6B8`) — including swords `36`–`38`
  and Silver Fist `85` (`0x0805`) — resolve as blocked in 1 draw (+1
  if tied), deal 0 damage, preserve opposing Barrier, and add `+5`
  gauge. Variable Sword (`38`) skips its `% 4` branch roll when blocked
  on Hole.
- **AI opponent Slot-In suppression (`0x0802EC7C` + `0x0803FC2C`)**:
  `0x0803FC2C(effect, field, float_flag)` calls `gProgramBlockedOnHoles`
  at `0x0803FC6E`. When `field == 5` and the socket chip is blocked on
  holes (and `float_flag == 0`, i.e., no `0x00D4` record on the path),
  `0x0803FC2C` returns `1`, causing `0x0802EC7C` (`0x0802EEEA`) to skip
  that socket without triggering Slot-In. If R is blocked on Hole and
  L is not blocked, AI falls through from R to L at gauge >= 70. Once a
  field setter (e.g. `190`) clears Hole, AI Slot-In for that socket is
  re-enabled.

## End-of-turn field settlement (`Action::Field` vs `Action::Restore`)

A separate end-of-turn field event (`03000301`, 1 draw) precedes
`RestoreTurnRecords` (`02000000`, 0 draws) or `BattleTimeUpDecision`
(`04xxxxxx`, 0 draws or 1 on lottery) if and only if ANY of the
following hold:

1. Either side has an active Barrier, OR
2. Field is Poison (`6`), OR
3. Field is Lava (`1`) and at least one Navi is not Fire (`element != 1`), OR
4. Field is Grass (`3`) and at least one Navi is Wood (`element == 3`),
   even when already at full HP.

Otherwise (Normal `0`, Ice `2`, Aluminum `4`, Hole `5`, Lava with two
Fire Navis, or Grass with no Wood Navi, and no active Barriers), the
settlement draw is combined into `RestoreTurnRecords` (1 draw) or
`BattleTimeUpDecision` (1 draw, or 2 on lottery).

- On Poison (`6`), only the 3 selected ordinary slots on each side's
  current path lose 20 HP; R/L socket records are untouched.
- On turn 10, Poison/Lava/Grass settles before `BattleTimeUpDecision`;
  a chip destroyed by turn-ten Poison counts immediately toward the
  destroyed-chip verdict.

## Coverage

48 natural A89J captures (1,687 records: 42 KOs and 6 turn-ten
decisions) verifying all 7 starting fields (`0`–`6`), all 7 field
setters (`184`–`190`), `2.8x` chip and `2.2x` Navi stacking, elemental
clearing from ordinary slots, manual R/L sockets and Navi attacks,
Hole blocking (including Variable Sword `38`, Silver Fist `85`, manual
R/L sockets, AI suppression, R->L fallback and dynamic re-enabling via
`190`), full R13 poison deck through KO, Poison leaving R/L sockets
intact, and turn-ten field settlement before `Decision`, matching
`end_field` (`0x0200B82D`) on every battle.
