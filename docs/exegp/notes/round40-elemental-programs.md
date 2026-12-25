# Round 40 — Elemental single-hit attacks across all eight verified Navis

Verified 2026-12-24 on A89J (and 16-byte catalog parity verified
against A89E for all 23 elemental single-hit IDs). On field 0, all 23
elemental single-hit attacks (`8`–`15`, `20`–`22`, `26`–`31`,
`66`–`68`, `98`–`100`) follow the same additive scaling formula in
continuous multi-turn battles, both from ordinary slots and from R/L
Slot-In sockets, across all 64 pairings of the eight verified Navis.

## Damage scaling on field 0

Start with scale `10` (representing `1.0x`):

- Add `+6` when the attack is a program or R/L socket chip with
  nonzero element matching the attacking Navi's element. (Navi attacks
  themselves never receive the same-element bonus.)
- Add `+6` when the attack element hits the defending Navi's weakness
  (`Fire -> Wood`, `Water -> Fire`, `Wood -> Elec`, `Elec -> Water`).

Quantize AP in tens (`ap / 10`), multiply by `scale`, divide by `10`
rounding **up**, and return to HP units: `ceil((ap / 10) * scale / 10) * 10`.
Apply the same scaled damage to the defending Navi and to every
targeted program (Rear, All, or Random).

Verified examples at `E2EA`, field 0:

| Matchup | Chip | Base AP | Bonus | Scaled damage |
|---|---|---:|---|---:|
| FireMan (209) vs WoodMan (211) | 15 (Fire, Rear) | 50 | Same + Weakness (`2.2x`) | 110 |
| FireMan (209) vs WoodMan (211) | 26 (Fire, Random) | 80 | Same + Weakness (`2.2x`) | 180 |
| FireMan (209) vs WoodMan (211) | 29 (Fire, Random) | 90 | Same + Weakness (`2.2x`) | 200 |
| IceMan (208) vs FireMan (209) | 100 (Water, All) | 30 | Same + Weakness (`2.2x`) | 70 |
| WoodMan (211) vs ElecMan (210) | 20 / 21 / 22 (Wood, All) | 20 / 30 / 40 | Same + Weakness (`2.2x`) | 50 / 70 / 90 |
| ElecMan (210) vs IceMan (208) | 68 (Elec, Rear) | 60 | Same + Weakness (`2.2x`) | 140 |
| ElecMan (210) vs WoodMan (211) | 68 (Elec, Rear) | 60 | Same only (`1.6x`) | 100 |
| Roll (201) vs FireMan (209) | 11 / 30 / 100 (Water) | 50 / 90 / 30 | Weakness only (`1.6x`) | 80 / 150 / 50 |

## Coverage

44 natural A89J captures (1,181 records: 42 KOs and 2 turn-ten
verdicts) covering all 23 elemental single-hit IDs across `1.0x`,
`1.6x` (same-element), `1.6x` (weakness) and `2.2x` tiers, in both
ordinary slots and manual/automatic R/L sockets, alongside Barrier
(145) and swords (36–38).
