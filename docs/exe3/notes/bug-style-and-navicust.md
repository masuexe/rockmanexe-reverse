# EXE3: Bug Style & NaviCust Drain Bug Mechanics

- **Verified ROMs**: `A6BE` (White US), `A3XE` (Blue US), `A6BJ` (White JP), `A3XJ` (Black JP)
- **Audit date**: 2026-12-01
- **Key addresses (`A6BE`)**:
  - `0x08007558` — `BugStyleBattleInit`
  - `0x08007578..0x08007586` — Pre-roll clearing of existing NaviCust buster/move/HP/custom drain bugs
  - `0x080075B6` / `0x080075BC` — Bug Style battle & custom-screen HP drain tick mask (`0x1F` = 32 frames/HP)
  - `0x0803C504..0x0803C54E` — NaviCust Lv1/Lv2/Lv3 HP & Custom drain masks (`0x1F` / `0x0F` / `0x07`)

## 1. Bug Style Battle-Start Roll (`0x08007558`)

- Triggered **once at battle start (`round_start`)**, **NOT** re-rolled per turn.
- **Unaffected by `BugStop`**.
- **Does NOT cause a `0x200` Custom Gauge speed spike** (non-authentic myth).
- **Pre-roll clear (`0x08007578..0x08007586`)**: Before rolling Bug Style's negative bug, the routine explicitly clears any pre-existing `buster_blanks`, `move_bug`, `hp_drain`, and `custom_drain` flags from NaviCust, then writes Bug Style's single rolled negative effect (it **overwrites** rather than stacking with NaviCust bugs of those classes).

### Positive Perks (rolls 2 distinct weighted perks)
| Perk | Weight | Details |
| :--- | :---: | :--- |
| FirstBarrier 100 | `5/16` | 100 HP starting barrier |
| Invulnerability | `5/16` | 600-tick green-glow invulnerability |
| Buster MAX | `5/16` | Max buster stats |
| Custom 10 | `1/16` | 10-chip custom hand |

### Negative Bug (rolls 1 weighted bug)
| Negative Effect | Weight | Details |
| :--- | :---: | :--- |
| Forced Move Up / Down | `6/16` | Movement bug |
| Buster Blank | `4/16` | BNLC rate `3/8` |
| Custom HP Drain | `4/16` | Mask `0x1F` → **32 ticks/HP** (`0x080075BC`) |
| Battle HP Drain | `2/16` | Mask `0x1F` → **32 ticks/HP** (`0x080075B6`) |

## 2. NaviCust HP & Custom Drain Rates (`0x0803C504..0x0803C54E`)

Both battle HP drain and custom-screen HP drain use bitmask tests against the frame counter:

| Bug Level | Bitmask | Period (ticks per 1 HP) |
| :--- | :---: | :---: |
| Lv1 | `0x1F` | **32** |
| Lv2 | `0x0F` | **16** |
| Lv3 | `0x07` | **8** |
