# EXE3 chip hit rules and timers

Verified 2026-12-12 by static Thumb and data tracing in White US (`A6BE`). All addresses below use this build unless a different code is shown. The Needler selector and volley, and the basic punch table, were also checked in `A3XE`, `A6BJ` and `A3XJ`. Counts of attack objects describe submissions to the collision engine. Damage also depends on target position and state.

## Needler1–3

All three chip turrets fire darts with **hit modifier 3**. The player reaction table at `0x080AF3B6` gives this modifier flinch and post-hit invulnerability.

1. Turret initialization at `0x080E1700` sets `[turret+0x7C]` to a 16-byte configuration row at `0x080AE980 + 16 * variant`.
2. The volley at `0x080E193C` loops over `r4 = 2, 1, 0`. It reads velocity from row offset 8 or 4 into `r0`. The byte `0x80` at offset 13 of the middle row never enters the dart variant.
3. The spawn path through `0x080E1656` and `0x08003084` stores the direction from `r4` as `[dart+4]` at `0x08002FF2`.
4. Attack object 0x5B initialization at `0x080E155C` selects modifier 3 at `0x080E15CC..DA`. Only variant bit 7 selects modifier 0. None of the three loop values sets it.

| Build | Hit modifier selection | Volley loop setup |
| --- | --- | --- |
| A6BE | `0x080E15CC` | `0x080E194A` |
| A3XE | `0x080E16BC` | `0x080E1A3A` |
| A6BJ | `0x080E1ED0` | `0x080E224E` |
| A3XJ | `0x080E1FD0` | `0x080E234E` |

## Basic punches and RockCube

The basic close-range hit at `0x080B2844..56` reads three identical descriptors `0x07020901` at `0x080B2868` and modifier 4 at `0x080B2874`. GutPunch and GutImpct use the same non-breaking push. GutStrgt takes the separate flying fist path at `0x080B2892`. The GutImpct command combo has a separate breaking push finisher (`0x080B2AAA`, `0x08020901`). The distinction matters when pushing a 200-HP RockCube.

## ShotMetr and terrain

`0x080DBD22` mirrors the current user column across the meteor rock, advances the row cyclically (1, 2, 3) and tests panel flags via `0x0800BF06`. The required/forbidden pairs at `0x080DBD60` are `0x10020/0` and `0x10000/0x20`. They select an in-field enemy panel.

The IWRAM panel lookup at `0x03006E34` uses base flags at `0x03006E84` and adds the side bit. Missing, broken and normal panels have base flags `0x18000`, `0x14000` and `0x10010`. **All three pass the in-field test.** At impact, `0x080D6D6C` tests `0x3E000010` for solidity or occupancy. This allows an AirShoes user over a hole to be struck. The rock consumes one of nine attempts even if the target check fails (`0x080DBB5C..74`). The interval is 21 updates including the reload state.

## Zeta HUD and Cannon effects

The twelve Zeta PAs use a 300-tick window. At `0x080B5444`, the game decrements `[user.ext+0x2E]` and checks `[battle+0x15] == [user+0x16]` before publishing to the local HUD. `0x080104C0` stores the enable byte, remaining ticks and PA ID from `[user.ext+0x34]` at `0x0200F870 + {5, 0x1A, 0x1E}`. At zero the caller clears the enable byte.

The branch at `0x0800FF9C` draws the PA name and a 5×2-tile countdown at BG tile (9,4). The time conversion at `0x08000CEC` uses 60 ticks per second and `((ticks % 60) * 0x1AAAA) >> 16` for the fractional digits. The separator glyph is `0x0C`.

Z-Canon fires with SimpleFx 0x08 (`0c-01`, animation 1) at `0x080B1244` and SFX 0x74 at `0x080B129A`. The two subsequent hits use 8-tick counters and SimpleFx 0x16 (`14-01`, animation 0) at `0x080D80E4` and `0x080D8120`. Neither follow-up calls the firing sound. SimpleFx records start at `0x080EDB88`.

## Collision masks and multi-hit PAs

Read the attack half of the [collision table](giga-mega-audit-findings.md) at `0x080AF51C`. The collision checks use `0x04` during dimming (`0x0300703E`), `0x10` for breaking (`0x03007076`) and `0x01` for hitting invisible targets (`0x030070D8`). Row 0x12 has low bits 0x04 and row 0x2B has 0x0C. Neither bypasses Invis or Guard.

| Attack | Verified path |
| --- | --- |
| H-Burst | Muzzle SimpleFx 0x18 at `0x080B24F0` (`0c-1c`, animation 1). Explosion handler `0x080D7F98` uses `0x01020209` and `0x0102020B` at `0x080D7FE0`. All five explosions use ordinary row 1 with modifier 0. |
| TimeBom+ | The detonation path `0x080DAFD2..0x080DB04C` selects `0x01020282` or `0x01020281` by side. Both bomb variants use ordinary row 1. |
| DeuxHero and 2xHero | `0x080CF79E` loads `0x2B2CFE82` or `0x2B2CFE81` from `0x080CF7C8`. The attack is a dimmed slash, with hit spark disabled (0xFE). Hit counts are 7 and 10 at `0x080CF774`. |
| EvilCut | `0x080B3838..80` reads `0x080B389B` backwards. Sword rows 0x11, 0x12 and 0x10 at `0x080D6654`, `0x080D665C` and `0x080D664C` select wide 0x04, line 0x06 and rising diagonal 0x12. Row 0x10 also emits a separate falling diagonal (`0x26270213`) as for StepCros. Three swings submit four attacks. |
| MstrStyl | `0x080D56F0` and `0x080D5700` spawn eight visible attack objects 0xB2 via `0x080EDB64`, 30 ticks apart. Each uses sprite `00-00` with entry/exit animations 0xA and 0xB. The 3-byte records at `0x080ED878` run from 7 down to 0. Byte 2 gives dispatch offsets 0, 4, 8, 0, 4, 8, 0, 4 at `0x080ED980`. Strikes 2, 5 and 8 are wide slashes (`0x2B2C0204`). The other five are single-panel attacks (`0x12130901`). See `0x080EDA0C`, `0x080EDAB8` and `0x080EDB3C`. Only the ninth, full-field hit uses `0x16170280`. |

## MomQuake

The controller starts with a 480-tick lifetime (`0x080FE048`). The first drop timer starts at 1 and reloads to 25 in `0x080ED200`. With valid targets this produces **20 drops** on updates 1, 26, …, 476. Each event includes a zero-damage tremor with status word `0x4400` at `0x080ED26A`.

`0x080ED2AC` uses the same enemy-panel flags as ShotMetr (`0x080ED2E8`). The search at `0x0800B814` enumerates columns 6 to 1 and rows 3 to 1, excluding the last coordinates. The previous panel is a fallback when no alternative exists.

The spawn at `0x080ED280` passes `r4=0x100` to `0x080E202C`. Attack 0x5F shares DrillMan's falling rock path. The low variant byte is 0, selecting ordinary collision rows 1/2 at `0x080E1EFC`. At `0x080E1EB4` the rock starts at height 160 with zero vertical speed. Downward speed grows by `0x1000` per update in 16.16 units. Collision activates below height 30 (`0x080E1F74`) before the solid-panel debris path (`0x080E1FC8`).

### MomQuake tremor duration

The event at `0x080ED25E` has descriptor `0x0E0FFE83`, element 5, zero damage and status `0x4400`. Region 0x83 covers solid panels. Status dispatch at `0x080B4F2C` indexes halfwords at `0x080B5A20` with the low nibble of the status byte. The first five durations are 30, 60, 120, 14 and **26 ticks**. The fifth entry therefore spans the 25-tick interval to the next tremor on an eligible target.

## Master Style actor timing

The split phase at `0x080D56C0` lasts 70 ticks. The next phase starts with a 30-tick delay at `0x080D56EC`. `0x080D5730` calls the attack-clone spawn path eight times, 30 ticks apart. The wait at `0x080D5744` and the charge at `0x080D579C` take 60 ticks each before the finisher. Target placement at `0x080D5858` alternates between adjacent columns, starting at target x + 1 and trying the opposite side if the preferred position is out of bounds.

The attack clones use the battle MegaMan archive `00-00` at `0x08237820`. The selector at `0x080ED8DE` multiplies the style byte by three for palette indices 6, 9, 3, 12, then repeats. Entry and departure animations 0x0A and 0x0B take four ticks each. Timing below is relative to the start of each attack animation.

| Strikes | Animation | Duration | Contact tick | Frame flag |
| --- | --- | ---: | ---: | --- |
| 1, 4, 7 | 0x2B | 30 | 5 | 0x02 |
| 2, 5, 8 | 0x1D | 22 | 8 | 0x01 |
| 3, 6 | 0x39 | 7 | 7 | 0x80 |

## Roll and BigHeart

The shared whip state at `0x080B6D3C` sets a 10-tick interval and three hits per group, with one group for Roll and three for BigHeart. The first attack is immediate. The ribbon effect lasts 30 or 90 ticks. Each hit uses `0x12130801` at `0x080B7020`. The falling heart heals 30, 50, 80 or 300 HP as described in [verified chip mechanics](verified-chip-mechanics.md).

## Double Hero and Master Style presentation

Verified 2026-12-18 in White US (`A6BE`) by tracing the actor dispatch, effect parameters and sprite data.

### DeuxHero and 2xHero

- At `0x080FD3AE` and `0x080FD3BA` the course spawns separate actors. MegaMan (`0x080CF558`) hides the player and uses the player's style palette and idle pose at panel center plus (10 × facing, 8) pixels. ProtoMan (`0x080CF860`) starts animation 0 of `08-09` at the opposite offset, with a warp at z = 16 and sound 0x92.
- MegaMan waits 30 ticks. ProtoMan waits for the end of his 30-tick animation and a further 10 ticks. Both increment the counter at `0x0200A828` and wait for 2. Both play SimpleEffect rows 0x46, 0x47 and 0x48 at their feet (`14-08` animations 0, 1 and 2). Each lasts 20 ticks. The separate state countdowns load 20, 20 and 25 on setup and decrement on subsequent ticks. MegaMan plays 0xB5 once.
- The damage timer starts at 1 and reloads with 25. MegaMan submits the hit at `0x080CF75A` and ProtoMan restarts animation 5 at `0x080CFA90`. The independent visual timer starts and reloads at 20 for DeuxHero or 10 for 2xHero. Each actor picks its own random enemy panel. MegaMan uses the style's buster pose, sound 0x6E and spark 1 or 10 (`0x080CF7D0`). ProtoMan uses SimpleEffect 0x49 and sound 0x75 (`0x080CFB3C`). 2xHero adds palette 1 through 8 from the top three RNG bits. This produces 7 or 22 volleys during 7 or 10 damage pulses.
- Both actors wait 30 ticks after the last pulse. MegaMan restores the player at `0x080CF794`. ProtoMan hides, plays the outgoing warp at z = 16 and waits 15 ticks after the animation end check.

### Master Style

- Effect 0x2D (`0x080F0DCA`) reads (element, idle animation) pairs (2,1), (3,2), (1,3) from `0x080F0DC4`. Multiply the element by three for the palette. The three effects spawn in reverse order. For index i = 0..2 the initial phase is i × 0x555555 + 0x155555. After the initial 30-tick hold, step n = 1..31 adds n × 0x2C0B0 to the initial phase. Bits 16..23 give the angle for `0x08000EC0` at radius n/2 pixels. The white shader drops from 31 to 0. A final 30-tick hold follows.
- Clone weapons use SimpleEffect rows 0x50 and 0x51. The fist lasts 23 ticks within its 30-tick pose. The blade lasts 22 ticks. Row 0x52 draws the slash at ground level. Flash parameters are 0x00010400 per clone and 0x00012000 for the finale (variant 0, duration 4 or 32, mode 1).
- At `0x080D5792` the high halfword of 0x003C0048 gives a 60-tick lifetime to the third glow at the actor's position. The actor starts in the user's palette. While bit 1 of the countdown is set before decrement, subtract three from an accumulator initialized at 12, wrapping negative values to 12, and apply the result. Restore the original palette on impact.
- The finale uses packed hit 0x16170280 and effect 0x0E row 1 across region 0x80 (all panels). The shuffle at `0x080EED34` precedes an immediate burst. The timer at `0x080EED4C` reloads with four and triggers on underflow, spacing subsequent bursts five ticks apart. The effect is SimpleEffect 0x2B (`14-00` animation 1, eight ticks). Sound 0xE6 and shake (3,90) accompany the start of the sequence.
