# EXE3 Virus Breeder battle selection

Verified 2026-12-12 by static tracing of White US (`A6BE`). All family and tier indices are zero-based. For the baseline attacks see the [standard-chip notes](standard-chips-audit-findings.md).

## Saved data and damage

`0x08007738` reads the saved family at `0x02000000 + family * 4`. The battle lookup `0x08007718` uses `0x02038070 + side * 0x28 + family * 4`. Families 0 through 7 have four tiers each. Family 8 has six. A tier byte equal to 0xFF means uncaptured. A zero byte is a captured virus with zero feed.

`0x080077D4` finds the first captured tier. `0x080077F2` and `0x0800781C` use the chosen tier's feed. Damage equals `base[family * 4 + tier] + floor(feed / 5) * increment[family]`, with byte tables at `0x0800D764` and `0x0800D78A`. The increment is 5 for each family. A full family budget alone does not determine damage, since feed is allocated among individual tiers.

## Choosing a tier

Mettaur enters selection at `0x080BCB30` with a 300-tick timeout at actor +0x22 and a 4-tick interval at +0x20. SimpleFx 0x31 (`14-14`) appears 30 pixels above the actor. Each update at `0x080BCB5C` decrements the timeout first. At zero it restores the first captured tier. Otherwise bit 0 of the caster's input halfword at `[user+0x68]+0x3E` accepts the displayed tier before the interval can expire. The actor removes the effect when selection ends.

Five actors select from the weights at `0x0800D793`. `0x08007750` excludes uncaptured tiers and the current tier. `0x08007794` reduces the positive RNG2 draw modulo the remaining total weight. The four other actors cycle an ascending list of captured tiers built by `0x080CBC80`. Their entries in the weight table do not control the rotation.

| Index | Actor | Selection interval | Selection rule | Key attack data |
| ---: | --- | ---: | --- | --- |
| 0 | Mettaur | 4 | weights 8, 4, 2, 1 | `0x080BCCB8` wave intervals 23, 15, 10, 8 |
| 1 | Bunny | 3 | equal weights | `0x080D71A0` speed 8 px/t and status codes 0x10, 0x11, 0x12, 0x12 |
| 2 | Swordy | 9 | ascending | `0x080C04E4` long, wide fire, wide aqua, wide-long. Effect halfwords at `0x080C0508` |
| 3 | Spikey | 2 | weights 7, 4, 3, 2 | `0x080D840C` secondary regions 0x03, 0x0E, 0x05, 0x10, excluding the primary hit |
| 4 | Mushy | 18 | equal weights | `0x080C6FD8` confusion durations 480, 720, 960, 960 |
| 5 | Jelly | 4 | ascending | `0x080CBB3C` waves use aqua, fire, wood, aqua |
| 6 | KillrEye | 10 | ascending | `0x080CC678` firing animations 7, 8, 9, 7. `0x080CC6C4` beam variants and `0x080CC6D4` vertical steps 0, −1, +1, 0 |
| 7 | Momogra | 8 | equal weights | `0x080CB8B4` uses the same single-panel claw descriptor across tiers |
| 8 | Scuttlst | 4 | ascending | `0x080D04E0` palettes 4, 0, 1, 2, 3, 5 |

## Scuttlst dispatch

`0x080D01B4` dispatches six selected tiers. Tiers 0 and 5 share the beam at `0x080D01CC`. Tier 1 spawns attack 0x7B via `0x080E69EE`, with a 120-tick hold. Each pillar checks the next column for a target at `0x080E6A1A` and steps at most one row toward it. Tier 2 spawns attack 0x91 via `0x080E9860`. The aqua block (`10-08`) waits 12 ticks, switches to animation 4 and advances at 10 px/t. Tier 3 uses attack 0x53 row 5 at `0x080E0426` for lightning (`14-0E`, SFX 0xBB). Tier 4 shows vines on occupied solid enemy panels and applies the solid enemy-area hit at 33 ticks remaining, with descriptors `0x1A190688` or `0x1A190687` and status `0x3200` at `0x080D03B6`.
