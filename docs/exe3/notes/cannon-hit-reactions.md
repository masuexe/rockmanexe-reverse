# Cannon hit reactions by target

Static ROM audit, 2026-12-28. The addresses below apply to the indicated builds.
The scope is a surviving target taking an ordinary, unmodified hit from Cannon,
HiCannon or M-Cannon. It excludes Program Advances, guards, counter hits, armor
effects and enemy Navi scripts.

Across the eight builds, the player (operated Navi in EXE4.5) normally flinches
and gains flashing invincibility. Ordinary viruses generally keep acting without
that invincibility. A brief palette change alone says nothing about whether the
target can be hit again. Individual actors can supply their own reactions.

## EXE1 and OSS

- **AREE** — [Cannon family](../../exe1/chips.md) at `0x08057804` selects
  `Atk[0x12]` subtypes 0–2 with ordinary hit attribute 1. MegaMan's
  [damage intake](../../exe1/notes/combat-and-armors.md) at `0x08056E90`
  leads to flinch and 78 frames of mercy invincibility (timer write at `0x080566E8`).
- **B6XJ** — OV0 `0x0206F734` reads the subtype from `obj+0x61` and damage
  from `navi+0x1E`. The call at `0x0206F756` creates the shot via OV9
  `0x021AA0A0`. The [normal hit handler](../../oss/notes/link-and-display.md)
  at OV0 `0x0206EB08` skips both effects for final damage below 10 at
  `0x0206EB74`. All three base powers clear that threshold. Charge level 5
  suppresses flinch but retains the 78-frame timer.

Read the actor kind at byte **+4** of each 32-byte entity row. The tables start at
`0x08009DD4` (AREE) and OV0 `0x02085D80` (B6XJ). Dispatch uses `0x08003200`
and OV0 `0x020855B4`, respectively.

| Entity IDs | Kind | AREE active routine / HP call | B6XJ OV9 active routine / HP call |
|---|---|---|---|
| 1–3 (Mettaur family) | `0x04` | `0x0805A604` / `0x0805A64C` | `0x021B9894` / `0x021B98DC` |
| 4–6 | `0x02` | `0x08059990` / `0x080599E6` | `0x021B8D04` / `0x021B8D5E` |

Both sampled families can continue the current action after HP loss. The sprite
helper (`0x080025C4` / ITCM `0x01FF9B64`) sets palette bits `sprite[0x15] |= 0xF0`.
For kind 4, execution proceeds to action dispatch at `0x0805A666` / OV9
`0x021B98FE` without assigning a flinch state or a mercy timer.

Entity `0x5E` (kind `0x52`, 10 HP) illustrates the limits of generalization.
Its own handler at `0x0806F432` / OV9 `0x021CD706` reduces ordinary accepted
nonzero damage to 1 at `0x0806F46E` / OV9 `0x021CD742`. On survival it selects
action `0x0C` at `0x0806F4A6` / OV9 `0x021CD77A`. That action sets animation 3
and a 60-frame timer. This timer alone does not establish 60 frames of invincibility.

## EXE2 and EXE3

All three subtypes select projectile variant 0. Byte +2 holds **index 2** into
the receiver's reaction table.

| Build | Variant selection | Row 0 | Lookup | Actor table | Player table |
|---|---|---|---|---|---|
| AE2E | `0x08086672–0x08086678` | `0x080A5B90` | `0x0808407C` | `0x08084388` | `0x0808438E` |
| A6BE | `0x080B1282–0x080B128C` | `0x080D5CE4` | `0x080AF088` | `0x080AF3B0` | `0x080AF3B6` |

Index 2 yields `0x00` for ordinary actors and `0x03` (flinch + flash) for
players. Index 3 yields `0x03` in **both** tables, so observing only player hits
cannot distinguish the two indices. In A6BE, the load at `0x080D5D88` reads
`0x080D5CE6` for this variant.

## EXE4, EXE4.5, EXE5 and EXE6

The first three entries in each subtype map select projectile row 1. Here byte
+2 is a **bit field** with value `0x03`. The player path uses bit `0x01` for
flinch and `0x02` for flash. The standard virus path masks out both bits.

| Build | Subtype map | Row 1 (stride) | Player intake | Virus intake | Virus mask site |
|---|---|---|---|---|---|
| B4WE | `0x080EB9BB` | `0x080CD2B1` (9) | `0x08013858` | `0x080137BC` | `0x080137FA` AND `0xFC` |
| BR4J | `0x080B50AF` | `0x080945E5` (9) | `0x080142EC` | `0x08014250` | `0x0801428E` AND `0xFC` |
| BRBE | `0x080EC2B3` | `0x080C4724` (12) | `0x080178EC` | `0x08017840` | `0x08017886` AND `0x3C` |
| BR6E | `0x080EBD34` | `0x080C4C84` (12) | `0x0801AC6C` | `0x0801ABB8` | `0x0801AC06` AND `0x3C` |

- B4WE and BR4J test collision byte +0x0D at `0x080138BC` / `0x080138C8`
  and `0x08014350` / `0x0801435C` respectively. BR4J's operated Navi calls
  the player path at `0x080B452A`. Virus examples include sprite 04-01
  (`0x080B3616` / `0x0807889A`) and 04-11 (`0x080B5D28` / `0x0807AFAC`).
- BRBE and BR6E use player helpers `0x08017B44` and
  [`0x0801AEB0`](../../exe6/engine/field-collision-damage.md). SuperArmor
  can suppress the flinch request independently of flash. Virus dispatch calls
  the intake routines at `0x0810446E` and `0x08108F7A`. The subsequent damage
  routines (`0x08017E18` / `0x0801B1C4`) can still show a white hit palette.
