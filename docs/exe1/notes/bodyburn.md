# EXE1 BodyBurn target panels

Verified 2026-12-12 on AREE and AREJ, chip 55, family 27.

| Routine or data | AREE | AREJ |
| --- | --- | --- |
| em00atk27_BodyBurn | `0x08058792` | `0x0805853A` |
| Literal for panel offset table | `0x0805881C` | `0x080585C4` |
| BodyBurn_PanelOffsets | `0x08058820` | `0x080585C8` |
| Atk3F spawn call | `0x08058806` | `0x080585AE` |
| Atk3F_Spawn | `0x080773A8` | `0x08077104` |

The caster stays on its panel. The action uses sprite 0 animation 35. At the animation cue (mask `0x81`), SFX `0x80` plays and the handler walks a signed byte pair table. In storage order it holds `(0,0), (0,-1), (0,1), (-1,0), (1,0)`. The byte index starts at 8 and decreases by 2 through 0. Each offset is relative to the casting panel. The action has no dash or forward trail.

The ground check rejects invalid or broken panels. Each accepted panel gets an Atk3F fire pillar with 100 Fire damage, sprite 118 animations 0, 1 and 2, and a 30-frame active period. The action waits 30 frames after spawning the pillars, then applies a 30-frame lockout. At a corner only three candidate panels are in bounds.
