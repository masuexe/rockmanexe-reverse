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

### Attack sprite positions

Static check of White US (`A6BE`), 2026-12-17. For both beam tiers the summon passes its panel to `0x080E6C10`. Attack 0x7C keeps that panel for hit detection. Its initializer at `0x080E6AA4` obtains the direction at `0x080E6AB4` and the panel center at `0x080E6ABE`, then adds `direction × (96 << 16)` to the X coordinate. The Y coordinate stays at the panel center and Z is zero. Sprite `10-47` uses animation 0 and horizontal flip `side XOR 1`. After the 50-tick attack phase the beam switches to animation 2 at `0x080E6BE8`.

Fire pillars (`0x080E6850`), the sliding ice block (`0x080E96FA`) and lightning (`0x080E0484`) start at their attack panel centers at Z zero. Vines use SimpleFx 0x4A at each selected panel center at Z zero (`0x080D0374..0x080D0380`).

## Swordy blade and slash

Static check of White US (`A6BE`), 2026-12-17. Swordy calls `0x080EF2F2` during initialization at `0x080C022C`. Effect 0x13 (`0x080EF254`) loads sprite `10-02` with horizontal flip `side XOR 1`. Each update at `0x080EF2AA` reads the owner pointer at +0x4C, takes its animation (+0x10), position (+0x34 through +0x3C), tier (+4) as the blade palette and fade, and retires when the owner is gone. The separate slash at `0x080C04B0` uses the center of the next panel. Its four SimpleFx halfwords at `0x080C0508` are `0028`, `0227`, `0427` and `0034`, with the side added in bit 15.

## Entrance timing

Static trace of White US (`A6BE`), 2026-12-17. Tick 0 is the first call to the entrance handler after actor initialization. The times below assume a valid summon panel. Each wait sets its counter on entry, decrements on subsequent calls and dispatches the next state on the call after reaching zero. The marker spawns on the selection initialization tick. Input polling begins on the next call.

| Actor | Handler | Entrance | Marker tick | Marker Z (px) |
| --- | --- | --- | ---: | ---: |
| Mettaur | `0x080BCA08` | Helmet falls, shakes, stands up | 85 | 30 |
| Bunny | `0x080BF65C` | SimpleFx 7 at Z 16, visible in animation 1 at tick 3, animation 2 at 10, idle at 17 | 48 | 30 |
| Swordy | `0x080C0278` | Fade in, then set the 30-tick counter | 48 | 46 |
| Spikey | `0x080BF9C0` | SimpleFx 5 at Z 32, visible at tick 3 with a 30-tick counter | 34 | 30 |
| Mushy | `0x080C6DB0` | SimpleFx 7 at Z 10 and animation 1, animation 2 at tick 5, idle at 11 | 32 | 40 |
| Jelly | `0x080CBA1C` | Fade in, then set the 10-tick counter | 28 | 50 |
| KillrEye | `0x080CC494` | Same fade and wait as Jelly. Selection animations at `0x080CC544` are 0, 2, 5, 0 | 28 | 50 |
| Momogra | `0x080CB788` | Mound animation 2 with a 12-tick counter, emerges after selection | 13 | 30 |
| Scuttlst | `0x080D0038` | Same fade and wait as Jelly, with OBJ mosaic during the fade | 28 | 50 |

Mettaur starts with animation 3 and Z = 140 px at `0x080BC97A..0x080BC990`. Tick 4 plays sound 0xDA. The fall handler at `0x080BCA36` subtracts 0x4000 from vertical speed (+0x48) before adding it to Z (+0x3C) each tick. With zero initial speed, the first 32 steps leave 8 px and the next step lands at tick 37. The actor checks for solid ground, snaps Z to zero and saves its coordinates. During the 12-tick impact it calls `0x080010EA` with mask 1 on ticks 39, 41, 43, 45 and 47, each time from the saved center. Tick 49 restores that center. A 3-tick settle counter starts at 50. Animation 4 and a 30-tick wait start at 54.

The four fades call `0x08002AF0` with alpha 0 through 15 and `0x08002B30` on tick 16. Scuttlst also calls `0x08002D34` at `0x080D0058` and `0x080D0084`, then clears mosaic via `0x08002D6C`. At `0x080D0082` the subtraction is counter minus 15. The helper packs the low byte of r0 OR (r1 shifted left four) into the OBJ mosaic register.
