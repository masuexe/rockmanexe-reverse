# Round 41 — Recovery and multi-hit programs across all eight verified Navis

Verified 2026-12-25 on A89J (and 16-byte catalog parity verified
against A89E for all 15 chips: `51`–`54`, `75`–`77` and `117`–`124`).
On field 0, Recovery chips (`117`–`124`) in ordinary slots and
multi-hit attacks (`51`–`54`, `75`–`77`) in both ordinary slots and
R/L sockets work across all 64 pairings of the eight verified Navis.

## Recovery (`117`–`124`, `effect_word = 0x00D0`, ordinary slots)

- Consumes 1 draw (plus 1 tie draw if initiative is tied); skips the
  accuracy roll completely (even against high-defense Navis).
- Heals the acting Navi by raw chip AP (`10`, `30`, `50`, `80`, `120`,
  `150`, `200` or `300`), clamped to the acting Navi's catalog max HP
  (e.g., 400 for Roll, 450 for ElecMan, 500 for MegaMan/IceMan/FireMan/
  Normal Navi, 550 for ProtoMan, 600 for WoodMan).
- Does **not** consume an active Barrier on the opposing Navi.
- Adds `+5` to both Slot-In gauges (capped at 100), just like attack
  programs.
- Updates current HP immediately, affecting subsequent Muramasa (`37`)
  damage and turn-ten `HpLost` decisions.
- **R/L socket exclusion**: AI opponent Slot-In (`0x0802EC7C` /
  `0x0803FB64` / `0x0803FC2C`) does **not** use the 60/70 attack gate
  for Recovery (`0x00D0`) or Barrier (`0x0283`); in controlled probes,
  opponent L = `120` waited until gauge 80 rather than triggering at
  gauge 60 (and L = `145` took 5 draws at gauge 80).

## Multi-hit attacks (`51`–`54`, `75`–`77`, ordinary slots and R/L sockets)

All seven verified multi-hit chips are neutral (`element = 0`):

| IDs | Effect word | Hits | AP per hit | Total damage |
|---|---|---:|---:|---:|
| `51` | `0x0009` | 2 | 20 | 40 |
| `52`, `54` | `0x000A` | 3 | 20, 30 | 60, 90 |
| `75`, `76`, `77` | `0x000A` | 3 | 30, 40, 50 | 90, 120, 150 |
| `53` | `0x000B` | 4 | 20 | 80 |

- Uses a single accuracy check (1 base draw + optional tie draw + 1
  accuracy draw when `limit < 100`).
- Deals `ap * hits` damage to the defending Navi only (never damages
  defending program slots).
- An active Barrier absorbs **all** hits of the single multi-hit action
  at once (0 damage, Barrier cleared).
- Adds `+5` to both Slot-In gauges **once** per action (not per hit).
- A lethal multi-hit on the opponent takes the standard `+1` victory
  draw.
- In R/L sockets, both manual player Slot-In and automatic opponent
  Slot-In follow the standard 60/70 attack rules (2 draws for opponent
  entry, 1 draw for player entry).

## Coverage

35 natural A89J captures (1,286 records: 29 KOs and 6 turn-ten
decisions) covering all 8 Recovery IDs (`117`–`124`) in ordinary slots
and all 7 Multi-hit IDs (`51`–`54`, `75`–`77`) in both ordinary slots
and manual/automatic R/L sockets across all eight verified Navis,
alongside Barrier (`145`), swords (`36`–`38`) and elemental attacks.
