# EXE4 Tournament Battle Intro (Effect #2 Variant 4)

- **Verified ROM**: `B4WE` (Mega Man Battle Network 4: Red Sun US)
- **Audit date**: 2026-12-02

## Trigger Condition

In the battle intro state (`0x08007464`):
- Reads `BattleSettings[+0x6] & 0x20` (`settings = *(BattleState + 0x3C)`).
- **Normal battle (`& 0x20 == 0`)**: spawns Effect `#2` with variant `r4 = 7` (`0x080E1EA0`) and immediately sets up the battle HUD (`0x08007518`) during sub-state `0`.
- **Tournament battle (`& 0x20 != 0`)**: spawns Effect `#2` with variant `r4 = 4` (`0x080E1AEA`) and **defers** HUD setup (`0x08007518`) until `intro_bits & 0x02` is set (`0x080074E0..0x080074F0`).

## Effect #2 Variant Dispatch (`0x080E1944`)

| Variant (`+0x04`) | Handler (Thumb) | Role |
|---:|---|---|
| `0` | `0x080E1964` | Final materialization flash: enables panel drawing, plays SFX `0x97`, whitens `BG2+OBJ` (`BLDY` `15 -> 0`), loads real BG on tick 8, fades BG0 in from black at speed 6 after tick 16 |
| `1` | `0x080E19D8` | Horizontal green grid line sweeper on `BG3` (`x += 2` until `>= 29`, sets tile bit `\| 1` relative to `0x9E`; unused by `0x080E1D98` table) |
| `2` | `0x080E1A2C` | Vertical green grid line sweeper on `BG3` (`y += 2` until `>= 19`, sets tile bit `\| 2` relative to `0x9E`) |
| `3` | `0x080E1A82` | Vertical green grid line eraser on `BG3` (`y += 2` until `>= 19`, clears tile bit `& ~2` for rows outside `9..=18`) |
| `4` | `0x080E1AEA` | Main tournament intro sequencer (4 phases: `0`, `4`, `8`, `0xC`) |
| `5` | `0x080E1DC0` | Left-to-right HBlank `WIN0H`/`WIN1H` scanline laser bar (`x += 32`, clamps to `240`) |
| `6` | `0x080E1E30` | Right-to-left HBlank `WIN0H`/`WIN1H` scanline laser bar (`x -= 32`, clamps to `0`) |
| `7` | `0x080E1EA0` | Standard (non-tournament) battle intro sequencer (`0x080E1EBC` + `0x080E1F1C`) |

## Assets & Hardware Setup

### DMA Load List (`0x080E1BD8`)
1. `0x087074E0` -> VRAM `0x060013C0` (`0xA0` bytes = 5 × 4bpp 8×8 tiles `0x9E..0xA2`):
   - `0x9E`: empty (all index `0`)
   - `0x9F`: 1px horizontal line on top row (`y = 0`, index `1`)
   - `0xA0`: 1px vertical line on left column (`x = 0`, index `1`)
   - `0xA1`: 1px top + left L-intersection (`0x9F | 0xA0`, index `1`)
   - `0xA2`: solid 8×8 fill (all index `1`)
2. `0x08707500` -> OBJ VRAM `0x06015000..0x06015060` (4 × `0x20` bytes)
3. `0x087074C0` -> `0x03002A50` (`0x20` bytes, BG palette 0: `[0] = 0x0000` black, `[1] = 0x03E0` bright green)
4. `0x080E1C30` -> `0x03002780` (`0x20` bytes: `[0] = 0x0000`, `[1..15] = 0x03E0` solid green)

### BG Layers (`0x08006AD4`) & Windows (`0x02010BC0` / HBlank DMA `0x02009440`)
- `BG0` (prio 0, `0x03000000`): Custom screen (empty)
- `BG1` (prio 3, `0x03000800`): Filled with solid green tile `0xA2` (`0x080E1B1A`)
- `BG2` (prio 2, `0x03001000`): Battle panels — **disabled** until `*(u8*)0x02037AB0 = 1` in Variant 0 (`0x080E196C`)
- `BG3` (prio 0, `0x03001800`): Cleared to `0x9E`, then 5 horizontal rows filled with `0x9F` from pointer table `0x080E1C74`:
  - Tile rows **`9, 12, 15, 18, 19`** (`y = 72, 96, 120, 144, 152` — exact 6×3 panel horizontal boundaries)
- Window masks (`0x080E1B78..0x080E1B82`):
  - `WIN0 = 0x05` (`BG0 | BG2`): hides `BG1`, `BG3`, `OBJ` -> pure black before scanline sweeps
  - `WIN1 = 0x07` (`BG0 | BG1 | BG2`): shows solid green `BG1` laser bar (1px tall on that scanline)
  - `WINOUT = 0x1D` (`BG0 | BG2 | BG3 | OBJ`): reveals `BG3` green wireframe lines on black backdrop
- All 160 scanlines initialize to `WIN0H = [0, 240)`, `WIN1H = [0, 240)` (WIN0 wins over WIN1).

## Exact Frame Timeline

1. **Phase `0` (`0x080E1B0C`, ~18 ticks)**:
   - Loads assets, initializes `BG1`/`BG3`/windows, fills `0x02010C40[0..112]` with scanlines `40..152` (`0x28..0x98`) and shuffles via `0x08000AAA` using **visual `RNG1`** (`0x08001B16`, `0x02001790` — **never touches battle `RNG2`**).
   - Starts HBlank DMA (`0x02009440 -> 0x04000040`, `REG_WIN0H`/`REG_WIN1H`).
   - Runs screen fade-in (`0x08005AFC`, mode `0x00` if `battle_number < 2` else `0x08`, speed `0x10`, 18 ticks).
   - On completion, advances immediately via `0x080E1C90` (phase `4` -> `8`).
2. **Phase `8` (`0x080E1C98`, 59 ticks)**:
   - Loops `idx = 0, 2, ..., 116` (`idx < 0x76`): each tick spawns 2 scanline bars (`0x080E1F46`, direction chosen from `RNG1` `0x08001B00` bit 15, speed `32 px/tick`):
     - `order[idx]`, width `120` px
     - `order[idx + 1]`, width `40` px
   - Advances to Phase `0xC` when `idx >= 0x76`.
3. **Phase `0xC` (`0x080E1CF4`, 30 ticks)**:
   - Collapses `WIN0H`/`WIN1H` to `[240, 240)` (full screen `WINOUT`).
   - Spawns 10 vertical line sweepers from `0x080E1D98` (each entry `{col, row, variant, delay}`):
     - Drawers (`variant 2`): cols `5, 20, 10, 25, 15` (`x = 40, 160, 80, 200, 120`) at delays `0, 2, 4, 6, 8` ticks
     - Trimmers (`variant 3`, keeps rows `9..=18` only): cols `5, 20, 10, 25, 15` at delays `8, 10, 12, 14, 16` ticks
   - Counts down `timer = 30` (`0x1E`) ticks (`sub #1; bgt` -> 30 ticks).
   - On tick 30: stops HBlank DMA (`0x080060BC`), sets `DISPCNT = 0x1F60` (windows off), clears `BG1` (`0x03000800`), sets `intro_bits |= 0x01` (`0x080019A8`), spawns **Variant `0`** (`0x080E1F32` with `r4 = 0`), and frees Variant `4`.
4. **Variant `0` (`0x080E1964`, 17 ticks + 43-tick BG fade)**:
   - Tick 0: enables panel rendering (`*(u8*)0x02037AB0 = 1`), sets `BLDCNT = 0x0094` (brightness increase / whiten on `BG2 | OBJ`), `timer = 16`, plays **SFX `0x97`** (`0x08000560`, Program Advance flash sound).
   - Each tick: decrements `timer` (`15..=0`) and writes `BLDY = timer` (`0x0200A224`), fading panels + Navis from full white down to normal colors over 16 ticks.
   - When `timer == 8` (before decrement): loads real battle background (`0x08085430`), starts fade mode `0x4C` (`speed = 0x100`, immediately blackens BG palette 0 only), and clears `BG3` (`0x03001800`, removing the green wireframe grid).
   - On tick 17 (`timer` wraps `< 0`): sets `intro_bits |= 0x02` (unlocks `BATTLE START!` banner and deferred HUD setup `0x08007518`), starts fade mode `0x48` (`speed = 6`, fades BG palette 0 from black to full brightness over ~43 ticks), and frees Variant `0`.

## Notes
- Battle RNG (`RNG2`) is never called by any tournament intro variant; only visual `RNG1` (`0x02001790`) is used.
- `BLDCNT = 0x0094` targets only `BG2` (panels) and `OBJ` (Navis/objects), leaving the backdrop black while the stage materializes in white, then fading the real battle background in smoothly from black behind the arena.

## Navi Entry Silhouette Routine (`0x0800FCAC..0x0800FDFE`)
In player Action `0` (`0x0800FCAC`), when `BattleSettings[+0x6] & 0x20 != 0`, execution branches to `0x0800FCDE` (3-phase jump table at `0x0800FCF0`):
1. **Phase `0` (`0x0800FCFC`, `TournamentNaviSilhouetteInit`)**:
   - Clears `obj.flags &= ~0x02` (hiding the normal live Navi sprite).
   - Calls `0x080019D0` once at battle start to snapshot the Navi's static frame-0 OAM parts into the buffer stored at `[obj + 0x4C]` (`count` in `[obj + 0x0C]`), and DMA-copies its tiles into the silhouette OBJ buffer (`0x02037810`).
   - Immediately submits the static OAM parts via `0x080078A8` (`r2 = 2`, solid green palette `0x080E1C30`) and sets `phase = 4`.
2. **Phase `4` (`0x0800FD80`, `TournamentNaviSilhouetteUpdate`)**:
   - While `intro_bits & 0x01 == 0`: keeps `obj.flags &= ~0x02` and re-submits the exact frozen frame-0 OAM snapshot from `[obj + 0x4C]` with solid green palette `0x080E1C30` — Navis do **not** animate, blink, or display barriers/overlays during the scanline and grid phases.
   - Once `intro_bits & 0x01 != 0` (start of Variant `0` flash): advances to `phase = 8` (allowing the normal live sprite to materialize).
3. **Phase `8` (`0x0800FDB0`, `TournamentNaviEntryWait`)**:
   - Waits for `intro_bits & 0x02 != 0`, initializes the opponent HP display if applicable, and transitions to Action `1` (`phase = 0`).
