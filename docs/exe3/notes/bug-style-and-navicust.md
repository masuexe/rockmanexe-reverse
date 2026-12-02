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

## 3. Inherent NaviCust Program Bugs (`0x0803B740` / `0x0803C388` / `0x080B0C54`)

During NaviCust bug accumulation (`A6BE` `0x0803B480`), `0x0803B740` (`A3XE` `0x0803B728`) scans all 25 installed NaviCust slots and unconditionally increments `bug_counts[part_def.bug_type]` (`0x02001B60[bug_type]`) for **four** programs (`program_id = part_id >> 2`), regardless of whether they are placed legally on the command line:

| Program ID | Program | `NaviCustPartsTable` (`A6BE`) | `bug_type` (`+0x04`) | `NaviCustBugTable` (`0x0803C3E8`) | Effect (Lv1/Lv2/Lv3) |
| :---: | :--- | :---: | :---: | :---: | :--- |
| `0x2F` (47) | `BustrMAX` | `0x08039FE0..0x0803A01F` | `0x0B` (11) | `0x0803C674` / `0x0803C680` / `0x0803C68C` | Sets `NaviStats[0x1E] = 1` (Auto-chip use) |
| `0x30` (48) | `GigFldr1` | `0x0803A020..0x0803A05F` | `0x0C` (12) | `0x0803C69C` / `0x0803C6A8` / `0x0803C6B4` | Sets `NaviStats[0x1F] = 1` (Poison panel trail) |
| `0x31` (49) | `HubBatc` | `0x0803A060..0x0803A09F` | `0x0D` (13) | `0x0803C6C4` / `0x0803C6DE` / `0x0803C6F8` | Sets `NaviStats[0x2B] = 1`, halves base max HP (`0x2C`) |
| `0x32` (50) | `DarkLic` | `0x0803A0A0..0x0803A0DF` | `0x0E` (14) | `0x0803C716` / `0x0803C72A` / `0x0803C73E` | Decrements `NaviStats[0x13]` (Custom −1) |

- **`BugStop` interaction (`0x0803C392..0x0803C39A`)**: Because `0x0803B740` writes into the standard `0x02001B60` bug-count array, an active `BugStop` (`NaviStats[0x23] == 1`) skips the entire bug loop and cancels all four inherent bugs.
- **`BugStyleBattleInit` interaction (`0x08007578..0x08007586`)**: Bug Style only clears offsets `0x07`, `0x10`, `0x11`, and `0x16`; it does **not** clear `0x1E` (`BustrMAX`), `0x1F` (`GigFldr1`), `0x2B` (`HubBatc`), or `0x13` (`DarkLic`).
- **`BustrMAX` auto-chip runtime (`0x080B0C44..0x080B0C72`)**:
  - In MegaMan's normal non-dimmed battle idle/control state (`0x080B0C44`), after `!IsBattleOver()` (`0x0801493A`) and `!0x080B5920()` (low-HP Tango support intercept), the routine checks `GetBattleNaviStatsByte(0x1E, side)` (`0x080B0C54..0x080B0C5E`).
  - If non-zero, it ORs `0x10` (A button / Use Chip) into `[r5 + 0x64]` (current tick's battle button input bitmask) immediately before `0x080B46B4` (button/lockout parser) and `0x080B4720` (action executor).
  - `0x080B46DE` still respects chip lockout (`[r5 + 0x60]`), and `0x080B4750` / `0x080B4772` dispatches either active Zeta PA rapid-fire or the top chip in hand (`0xFFFF` = empty hand does nothing, allowing normal buster/movement).
  - `0x080B0C58` is the sole read of `NaviStats[0x1E]` in the ROM — it does **not** trigger during dimming cut-ins or after battle end.

