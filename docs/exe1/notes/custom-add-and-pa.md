# Mega Man Battle Network (EXE1): Custom Screen, Folder Rules, ADD, Escape, Program Advances & NetBattle Round Flow

ROM targets: `bn1.gba` (`AREE` US) and `exe1.gba` (`AREJ` JP), directly verified from GBA Thumb-1 disassembly and ROM tables.

---

## Quick Reference: Disproven EXE1 vs EXE2 Assumptions

| Assumption (EXE2+ habit) | Actual EXE1 (`AREE` / `AREJ`) ROM Behavior | ROM Proof |
| :--- | :--- | :--- |
| Max `4` or `5` copies per chip ID | Max **`10`** copies per chip ID (`< 10` check; error `BattleMenuStrings[2]`: max 10 of same chip) | `0x0801AA8C` (`AREE`) / `0x0801A9A8` (`AREJ`) |
| `1` copy per Navi chip | **No per-Navi uniqueness check**. Cap is **`5` total chips with `chip_id >= 0x94 (148)`** (Navi chips `PharoMan`..`Bass`); up to `5` copies of one Navi chip are legal | `0x0801AA9A`..`0x0801AAAC` |
| Regular chip (`[R]`) / Folder MB | **Absent**. `ChipDataTable` (`0x1C` B) has no MB field; folder only enforces `== 30` chips on exit | `0x0801A758`, `ChipDataTable` (`0x08007D70`) |
| Wildcard `'*'` chip code | **Absent**. Codes are strictly `0..25` (`A..Z`), `0xFF` = unused slot | `ChipDataTable` bytes `0..4`, `0x080168C4` |
| Only `L` opens Custom Screen | **Both `L` and `R`** (`keys & 0x0300`) open Custom Screen when gauge >= `0x4000` | `0x08006300` (`AREE`) / `0x080062F0` (`AREJ`) |
| `L` flees on Custom Screen | **No button flees on Custom Screen** in either US or JP. Jump-table slot `0x18` (`0x08015D5E` / `0x08015CE2`) is unreachable (`0x18` is never written to `[CustomState+0x01]`). Fleeing uses the **`Escape` chip (`ID 82`)** | `0x080158EC`, `0x08098C00` (`dim_jt[8]`) |
| `ADD` sacrifices `K` selected chips for permanent `+K` hand up to `10` | `ADD` **sacrifices 1 full turn (`0` chips sent)**, **discards nothing from hand**, and grants **`+5` slots up to `15` (`5 -> 10 -> 15`)** — resetting back to **`5`** on the next turn you confirm `>= 1` chip | `0x08015C34`, `0x08015E2C` |
| Custom Screen max queue is `5` or `10` | Selection queue cap is **`5` chips per turn** (`[CustomState+0x0B] < 5`), chosen from up to **`15`** visible slots (`3 rows x 5 cols`) | `0x080168C4`, `0x080165C4` |
| PAs only come in `3`-chip recipes | EXE1 has `3`-chip (`41`), **`4`-chip (`7`, incl. `2xHero`)**, and **`5`-chip (`34`)** recipes (`82` total, `36` PA IDs `202..237`) | `ProgramAdvanceTable` (`0x0807CBB4`) |
| `Zeta` & `Omega` are all `5`-chip / same timer | `Z-*` (`202..211`, 3-chip) lasts **`300` frames (`5`s)**; `O-*` (`212..221`, 5-chip) lasts **`600` frames (`10`s)** (`0x012C` vs `0x0258`) | `0x0808263C`..`0x0808268A`, `0x080826C6` |
| Multi-PA or unordered PA selection | **Strict left-to-right ordered substring match**, scanning `len = 5 -> 4 -> 3`; stops on **1st match** (max 1 PA/turn) | `0x0807C7B0`, `0x0807CB58` |

---

## 1. Folder Legality & Deck Shuffle

### Active Folder & Validation (`0x0801AA8C` / `0x0801A9A8`)

The active folder is stored in EWRAM at `0x020001C0` as `30` packed 2-byte entries (`{ u8 chip_id, u8 code }`, total `60` B). Validation runs whenever adding a chip from the Pack (`0x0801A842`) or swapping slots (`0x0801AA0A`, `0x0801AA48`):

1. **Same-ID bypass (`0x0801AA40`)**: If replacing an existing folder slot whose `old_id == incoming_id` (e.g., swapping codes of the same chip), validation is skipped.
2. **Navi / Secret Chip Cap (`0..29` scan at `0x0801AA9A`)**:
   - Let `incoming = r7`, `old = r5` (`0` when inserting from Pack into an empty slot).
   - For each slot `i in 0..29`, let `cur = folder[i].chip_id`.
   - If `incoming >= 0x94 (148)` and `cur >= 0x94` and `old < 0x94`: increment `navi_cnt`. If `navi_cnt >= 5`, fail with `BattleMenuStrings[5]` (*"You can only insert max 5 NaviChips"*).
   - Replacing one `>= 148` chip with another `>= 148` chip (`old >= 148`) skips the increment so swapping one Navi chip for another at `5/5` remains legal.
   - Boundary `0x94` (`148`): ID `147` is `Barrier`, IDs `148..199` are Navi chips (`PharoMan`..`Bass`, with unused `XX` gaps at `154..156`, `200..201`).
   - There is **no** `1`-per-Navi check: up to `5` copies of a single Navi chip are legal.
3. **Per-Chip Copy Cap (`0x0801AAAE`)**:
   - If `incoming == cur`, increment `same_cnt`. If `same_cnt >= 10`, fail with `BattleMenuStrings[2]` (*"You can't put in more than 10 of the same chip"*).
4. **30-Chip Folder Size & Exit Check (`0x0801A758`)**:
   - Exiting the folder editor checks `folder_count >= 30` (`[r5+0x10] < 30`). If fewer than `30`, plays error SFX `0x6C` and displays `BattleMenuStrings[3]` (*"You don't have 30 chips in your chip folder"*).
5. **Absent Features**: No Regular chip flag/memory budget (`MB` field is absent from `0x1C`-byte `ChipDataTable` records), and no `'*'` wildcard code.

### Deck Initialization & Shuffle (`BattleShuffleDeck`, `0x08007C44` / `0x08007C10`)

- Deck order table lives at `0x02004910` (`u8[30]`, holding folder indices `0..29`, with `0xFF` marking consumed/empty slots).
- `BattleShuffleDeck` fills `0x02004910[0..29] = 0, 1, ..., 29`.
- Reads `[gPlayerState+0x11]` (`shuffle_enabled` byte):
  - If `== 0` (tutorial fixed-order battles), returns without shuffling.
  - If `!= 0`, calls `0x08000B2C` (`AREE`) / `0x08000B1C` (`AREJ`) with `(0x02004910, 30, 60)`:
    - Loops **`60` (`0x3C`) times**, drawing two indices `a = GetPositiveSignedRNG() % 30` and `b = GetPositiveSignedRNG() % 30` via `0x080018D0` (`GetPositiveSignedRNG`) + `0x0809DF54` (`udivsi3`/`umodsi3`) and swapping `deck[a]` and `deck[b]`.

---

## 2. Custom Screen Entry, Hand Size & Custom Gauge

### Battle Initialization (`BattleStateReset`, `0x080051F4` / `0x080051E4`)

At battle start:
- `[gBattleState+0x0C] = 1` (turn number = `1`).
- `[gBattleState+0x10] = 5` (initial Custom hand size = `5`).
- `[gBattleState+0x12] = 0x20` (`32`/frame Custom gauge increment).
- `[gBattleState+0x78..+0x7D] = 0xFF` (`6`-byte queued chip IDs cleared).

### Custom Screen Setup & Exit (`CustomInit` `0x08015E58`, `CustomScreenUpdate` `0x080158EC`, `CustomExit` `0x08015E2C`)

- **Custom Screen State (`0x0200C270`)**:
  - `CustomInit` zeroes `0x2A8` bytes (`0xAA * 4`) at `0x0200C270`, loads Custom Screen tilemap (`0x08641D74` `AREE`, `600` B) into `+0x50`, and loads Custom UI graphics.
  - `0x0801592C` (state `0` entry of `CustomScreenUpdate`) calls **`0x0805758A` (`Act00_MegaMan` Custom reset)**, which:
    - Zeroes each MegaMan's `[BattleNaviStats+0x08]` (`0x080573C8`).
    - Resets Buster charge state `[BattleNaviStats+0x0C] = 0`, `[BattleNaviStats+0x2C] = 0`, and despawns active charge sprites (`0x08057262`).
    - Resets `[BattleNaviStats+0x0D] = 0` and `[+0x1C] = 0` unless `[+0x0D] == 1`.
    - Sets `CustomState+0x06..+0x0A = 0xFF` (`5` queued slot indices), `CustomState+0x40..+0x4E = 0` (`15` slot selection order markers), and slides the window in over `15` frames (`[+0x24] -= 8` per frame).
- **Hand Size & Empty Slot Handling**:
  - Visible hand spans `0x02004910[0 .. hand_size - 1]` where `hand_size = [gBattleState+0x10]` (`5`, `10`, or `15`), rendered across a `3 rows x 5 columns` grid (`CustomCursorMove` `0x080165C4`).
  - Slots with `idx >= [gBattleState+0x10]` or `deck[idx] == 0xFF` are skipped/unselectable.
  - On `CustomExit` (`0x08015E2C`):
    - **If `ADD` was NOT used (`[CustomState+0x0F] == 0`)**:
      - If `selected_count > 0` (`[CustomState+0x0B] != 0`), resets `[gBattleState+0x10] = 5`.
      - If `selected_count == 0` (confirming `OK` with 0 chips), `[gBattleState+0x10]` stays unchanged.
      - Calls `CustomCompactDeck` (`0x0801689A`): marks every selected hand slot `i` (`CustomState[0x40 + i] != 0`) as `0xFF` in `0x02004910` and compacts `0x02004910[0..29]` (`CustomCompactArray` `0x08016874`), moving `0xFF` to the end.
    - **If `ADD` WAS used (`[CustomState+0x0F] != 0`)**:
      - `[gBattleState+0x10] = min(15, [gBattleState+0x10] + 5)`.
      - **Skips `CustomCompactDeck`** (`0x0801689A`) completely — unchosen cards stay in hand!

### Custom Gauge Tick & Open Trigger (`0x08005F00`, `0x08006300`)

- Each active battle frame (`0x08005F00`), if `[gPlayerState+0x09] == 0` (not paused/locked):
  - `[gBattleState+0x3E] += [gBattleState+0x12]` (base rate `0x20 = 32` per frame).
  - Capped at `0x4000` (`16384`), setting `[gBattleState+0x0E] = 1` (`gauge_full`). Base fill time = `16384 / 32 = 512` frames (~`8.53`s at `60` fps).
- **Opening Custom Screen (`BattleCheckCustomOpenKeys`, `0x08006300`)**:
  - When `[gBattleState+0x0E] != 0`:
    - Local battle (`[gPlayerState+0x0F] < 8`): checks `keys_pressed & 0x0300` (**`L` or `R`**).
    - NetBattle (`[gPlayerState+0x0F] >= 8`): checks `(p0_keys_pressed | p1_keys_pressed) & 0x0300` (**either player pressing `L` or `R`**).
- **Gauge-Modifying Chips**:
  - `FstGauge` (`ID 119`) and `SloGauge` (`ID 118`) route through `dim_jt[26]` (`0x08099DA4`), reading rate table `0x08099E54` (`AREE`): **`SloGauge` sets `[gBattleState+0x12] = 0x10` (`16`/f → `1024`f)** and **`FstGauge` sets `[gBattleState+0x12] = 0x40` (`64`/f → `256`f)** vs base `0x20` (`32`/f → `512`f). `FullCust` does not exist in EXE1.

### Custom Gauge display

Verified 2026-12-13 on AREE (`0x0801567C`) and AREJ (`0x08015600`). The HUD draws 0 pixels for a zero counter and `(counter >> 7) + 1` otherwise. At 128 pixels (`counter >= 0x3F80`) it switches to the full row and requests SFX `0xC8` once if HUD byte +7 was armed by a partial or empty draw. At normal speed this threshold precedes the input flag at `0x4000` by four increments.

On each full draw, the HUD increments byte +6 before testing its low nibble. It writes all 16 cells together at (7, 1) on BG3. The six cells on each side and the four center cells of “L or R” always come from the same row.

| Low nibble | AREE row | AREJ row | Side entry | Center entries |
| --- | --- | --- | --- | --- |
| 0–6 | `0x08015704` | `0x08015688` | `0xA22B` | `0xA22C..0xA22F` |
| 7–15 | `0x08015724` | `0x080156A8` | `0xA223` | `0xA230..0xA233` |

---

## 3. Chip Selection Rules, Cursor & `ADD` State Machine

### Chip Selection Compatibility (`CustomCanSelectChip`, `0x080168C4` / `0x08016848`)

Given cursor slot `slot = row * 5 + col` (`0x08015AE2`), `CustomCanSelectChip` checks:
1. `[CustomState+0x40+slot] == 0` (not already selected), `deck[slot] != 0xFF`, and `[CustomState+0x0B] < 5` (**max `5` chips per turn**).
2. Let `sel_count = [CustomState+0x0B]`, `(cand_id, cand_code) = GetChipAtHandSlot(slot)`.
   - If `sel_count == 0`: returns `(ok = 1, compat_mask = 0x03)` (`bit0 = same-ID`, `bit1 = same-code`).
   - Otherwise, inspects the most recently selected chip `(prev_id, prev_code)` and `prev_mask = CustomState[0x15 + sel_count - 1]`:
     - Builds `cand_mask`: `bit0 = 1` if `cand_id == prev_id`; `bit1 = 1` if `cand_code == prev_code`.
     - Computes `new_mask = prev_mask & cand_mask`.
     - If `new_mask == 0`, plays error SFX `0x6C` and rejects selection; otherwise stores `new_mask` at `CustomState[0x15 + sel_count]`, queues `slot` into `CustomState[0x06 + sel_count]`, increments `sel_count`, marks `CustomState[0x40 + slot] = sel_count`, plays SFX `0x6A`, and sets `[CustomState+0x1B] = 1` (starts the `16`-frame selection cursor/header animation in `0x08016940`).
- **Note on the `sel_count` compatibility mask**: Because `cand_mask` compares against the *previous* chip and intersects with `prev_mask`, mixing same-ID (different code) and same-code (different ID) is rejected once either bit clears to `0` (`0x03 -> 0x01` or `0x02`).

### Cursor, Controls, Undo (`B`), `R` Description & `Start`

- **D-pad (`0x080165C4`)**: Moves across `col in 0..4`, `row in 0..2`. Pressing Right from `col == 4` or onto an empty/`>= hand_size` slot moves to the right-side column (`state 0x08`, `OK` button).
- **`B` Button (`0x08015A84`)**: If `selected_count > 0`, pops the last queued slot (`CustomState[0x06 + sel_count - 1]`), clears its `0x40 + slot` mark, writes `0xFF`, plays SFX `0x6B`.
- **`R` Button (`0x08016694`)**: Inside hand navigation, saves `CustomState+0x01` to `+0x13` and switches to chip description overlay (`state 0x14`, `0x08015D34`). Exits description on `0x01F3` (`A | B | D-pad | R`).
- **`Start` (`0x08015AAE`)**: Jumps directly to `OK` (`state 0x08`).
- **`OK` (`0x08015AF6`)**: Plays SFX `0x6D`, copies `selected_count` into `[gBattleState+0x11]` (when `> 0`), resolves slot indices to `(chip_id, code)` into `[gBattleState+0x78..+0x7D]` and `[gBattleState+0x7E..+0x83]` (trailing unused slots `0xFF`), clears each MegaMan's active chip queue (`0x0805738E`), and enters slide-out (`state 0x10` -> `CustomExit`). **Confirming `OK` with `0` chips is valid** and keeps `[gBattleState+0x10]` unchanged while still compacting/preserving unused hand slots.

### `ADD` Button State Machine (`0x08015C34`..`0x08015CDC`)

Pressing Right from `OK` (or Down when `selected_count == 0`, `0x08015BC0`) highlights **`ADD`** (`state 0x0C`):
1. Pressing `A` on `ADD` checks TWO conditions (`0x08015C58`..`0x08015C64`):
   - `CustomCountRemainingDeck()` (`0x080169D0`): counts non-`0xFF` entries in `0x02004910`.
   - Requires **`[gBattleState+0x10] < 15`** AND **`[gBattleState+0x10] < remaining_deck_count`**.
   - If either fails: shows `CustomDlgStrings[1]` (*"I can't send any more data..."*) and returns to `OK`.
2. If legal (`0x08015C78`):
   - Clears any already-queued chips! Sets `[gBattleState+0x19] = 0`, `[gBattleState+0x11] = 0`, `[gBattleState+0x78..+0x7D] = 0xFF`.
   - Sets `[CustomState+0x3C] = 0x1F`, `[CustomState+0x0D] = 1`, `[CustomState+0x20] = 60`, plays SFX `0x6A`, shows `CustomDlgStrings[0]` (*"MegaMan, I'm sending more chip data! Give me one turn!"*).
   - When dialogue finishes (`0x08015CBC`), sets **`[CustomState+0x0F] = 1` (`ADD_USED`)** and triggers Custom Screen slide-out (`state 0x10`).
3. On exit (`CustomExit` `0x08015E48`), `[gBattleState+0x10]` increases by **`+5`** (clamped at **`15`**), and **no chips in hand are discarded** (`CustomCompactDeck` is skipped).
4. **Effect in NetBattle (`0x080079E8`..`0x080079FA`, `0x08007952`)**:
   - During Packet `0x02` (`SioBuildChipPkt` `0x080079C8`), byte `+0x09` sends `ADD`/chip-active flag (`[CustomState+0x0F]` if non-zero, else `[gBattleState+0x11]` — note `strb r1, [r7, #0x9]` stores `r1`, which is `1` when `ADD` was used, or `selected_chip_count` otherwise).
   - Receiver (`0x08007952`) checks `pkt[0x9] != 0` and clears the corresponding `BattleNaviStats` active chip queue via `0x0805738E`. That player fights the round with buster-only (`0` chips sent) and draws `10` (or `15`) chips on the next Custom Screen!

---

## 4. Escape / `L` Button & `Escape` Chip

- **On Custom Screen (`AREE` and `AREJ`)**:
  - `CustomScreenUpdate` (`0x080158EC` / `0x08015870`) has a jump-table entry `0x18` (`0x08015D5E` / `0x08015CE2`) that opens a `Yes/No` dialog (`0x020063E0`), checks `[[r10+0x18]+0x03] == 1` (Boss/unrunnable flag), and exits battle via `0x080029EC(0x0F)`.
  - However, **neither `AREE` nor `AREJ` contains any write of `0x18` to `[0x0200C270 + 1]`**, nor any `L`-only (`0x0200`) button test inside Custom Screen (`0x08015500..0x08017200`) or Battle (`0x08004C00..0x08018000`); the dialog slot `CustomDlgStrings[1]` pointed to by `0x08015D84` was even overwritten with `"I can't send any more data..."`. Pressing `L` on Custom Screen does nothing.
- **In Active Battle**:
  - Pressing `L` (or `R`) when gauge is full opens Custom Screen (`0x08006300`: `keys_pressed & 0x0300`). `L` has no flee action when gauge is unfilled.
- **How Fleeing Actually Works (`Escape` Chip ID `82`, `ChipEscapeDim` `0x08098C00`)**:
  - Fleeing is performed by using Battle Chip **`Escape` (`ID 82`, codes `F/H/J/L/N`, `atk=0x34, sub=0x01 -> dim_jt[8]`)**.
  - `ChipEscapeDim` checks `[[r10+0x18]+0x03] == 1` (at `0x08098D2A` and `0x08098D3E`):
    - If `!= 1` (standard virus battle): executes `0x08006BC0` and exits/ends the battle immediately (no random roll in `0x08098C00`..`0x08098D50`).
    - If `== 1` (bosses / forced fights / unrunnable encounters): skips the exit routine; chip has no flee effect.
  - Note: in NetBattle (`[gPlayerState+0x0F] >= 8`), active battle exit relies on `BattleCheckWinLoss` (`0x08005F4C`) (or link error `BattleCommError` `0x08005D62`).

---

## 5. Program Advance Matcher & All `82` Recipes

### Matcher Logic (`PA_ScanWindow` `0x0807C7B0` & `PA_MatchTable` `0x0807CB58`)

Called from `PA_ActivateEffect` (`0x0807C330`) at the start of the round using queued chips at `[gBattleState + 0x78 + chip_cursor]` and codes at `[gBattleState + 0x7E + chip_cursor]`:

1. **Buffer Copy (`0x0807C7B8..0x0807C7E8`)**: Counts selected chips `N` (until `0xFF`, max `5`) and copies `(chip_id, code)` `u16` pairs into `BattleNaviStats[0]+0x60..`. Requires `N >= 3`.
2. **Scan Order (`0x0807C7EC..0x0807C822`)**:
   - Outer loop: `len` from **`5` down to `3`**.
   - Inner loop: `start` from **`0` up to `N - len` (left to right)**.
   - Calls `PA_MatchTable(pairs + start, len)`.
   - **First match stops immediately**, writing `pa_len` (`[r5+0x1B]`), `pa_start` (`[r5+0x0F]`), and `pa_id` (`[r5+0x0E]`). **At most 1 PA can form per turn.**
3. **Order Sensitivity (`0x0807CB82..0x0807CBA8`)**:
   - `PA_MatchTable` loads `ProgramAdvanceTable[len - 3]` (`0x0807CBB4` US / `0x0807C910` JP) and scans entries sequentially until first byte `== 0xFF`.
   - For each entry, compares `for i in 0..len-1: queued[i] == entry[i]` (exact 16-bit `(chip_id, code)` match **in exact selected order**!).
   - Unordered/out-of-order selections do **not** match unless explicitly listed as multiple entries in the table (which is why e.g. `S-Bomb`/`S-Sword`/`S-Wave`/`S-Quake` only list ascending-ID combinations `(L,L,C,C,B)` etc., not descending ones!).
4. **In-Place Queue Replacement (`0x0807C340..0x0807C750`, `PA_ReplaceSelectedChips` `0x0807CC46`)**:
   - Activation cut-in: dims screen (`0x08004B00`, `90`f), displays PA window (`20`f), renders ingredient chip names/codes (`20`f), spawns ingredient sprites (`20`f), flashes the `pa_len` ingredient slots (`40`f, SFX `0xE3`), clears them, draws `ChipNames[pa_id]` (`20`f), spawns/flashes the resulting PA chip (`60`f, SFX `0xDF`), closes window (`40`f).
   - `PA_ReplaceSelectedChips` (`0x0807CC46`) fills `[gBattleState + 0x78 + cursor + pa_start .. + pa_len]` with `0xFF`, writes `pa_id` at `pa_start`, compacts `[gBattleState+0x78]` via `0x08016874` (`6` bytes), and fills `[gBattleState + 0x7E + cursor + pa_start .. + pa_len]` with `0xFF`. Thus any non-PA chips selected before or after the PA window remain in the queue!

### Zeta / Omega / Beta / Sigma PA Behavior & Timers

- **Zeta PAs (`202..211`, `3`-chip recipes, `atk = 0x3C`, `sub = 0..9`)** & **Omega (`O-*`) PAs (`212..221`, `5`-chip recipes, `atk = 0x3C`, `sub = 10..19`)** (`0x0808268C`):
  - Table at `0x0808263C..0x0808268A` (`20 x 4 B`: `{ u8 spawned_chip_id, u8 unk, u16 duration_frames }`):
    - **Zeta (`202..211`, 3-chip)**: **`300` frames (`0x012C`, `5` seconds)** of infinite firing of base chip (`Cannon`, `HiCannon`, `M-Cannon`, `Spreader`, `Ratton1..3`, `TriArrow`, `TriSpear`, `TriLance`).
    - **`O-*` (`212..221`, 5-chip)**: **`600` frames (`0x0258`, `10` seconds)** of infinite firing of the same base chip (`0x0258`).
- **Beta (`B-*`, `222..225`, 3-chip) & Sigma (`S-*`, `226..229`, 5-chip)** (`atk = 0x50`, `0x08082760`):
  - Instead of an infinite timer, copies a fixed rapid-fire queue from `0x08082710` (`8 x 10 B`) into `BattleNaviStats+0x60..` (via `0x0808279A`):
    - **`B-Bomb..B-Quake` (`222..225`)**: **`6` chips** (`2 x Lv1, 2 x Lv2, 2 x Lv3`, `FF`-terminated).
    - **`S-Bomb..S-Quake` (`226..229`)**: **`9` chips** (`3 x Lv1, 3 x Lv2, 3 x Lv3`, `FF`-terminated).
- **Direct Single-Hit / Multi-Hit PAs (`230..237`)**:
  - `PwrCanon` (`230`): `atk = 0x38`, `200` dmg.
  - `HvyStamp` (`231`): `400` dmg; `BgStrait` (`232`): `250` dmg; `BloodSuk` (`233`): `200` dmg; `Storm` (`234`): `200` dmg; `GtsShoot` (`235`): `500` dmg; `LifeSavr` (`236`): `0` dmg (barrier/aura); `2xHero` (`237`): `400` dmg (`atk = 0x34`).

### Complete Program Advance Table (`82` Recipes, Identical in `AREE` & `AREJ`)

#### 3-Chip Table (`PA_3ChipTable`, `41` entries, `0x0807C828` US / `0x0807C584` JP)

| # | Output ID | US / JP Name | Ordered Ingredients (`Chip [ID] Code`) | Timer / Dmg |
| :---: | :---: | :--- | :--- | :--- |
| 0 | 202 | `Z-Canon1` / `ゼータキャノン1` | `Cannon[1] A` + `Cannon[1] B` + `Cannon[1] C` | `300`f inf |
| 1 | 202 | `Z-Canon1` / `ゼータキャノン1` | `Cannon[1] B` + `Cannon[1] C` + `Cannon[1] D` | `300`f inf |
| 2 | 202 | `Z-Canon1` / `ゼータキャノン1` | `Cannon[1] C` + `Cannon[1] D` + `Cannon[1] E` | `300`f inf |
| 3 | 203 | `Z-Canon2` / `ゼータキャノン2` | `HiCannon[2] F` + `HiCannon[2] G` + `HiCannon[2] H` | `300`f inf |
| 4 | 203 | `Z-Canon2` / `ゼータキャノン2` | `HiCannon[2] G` + `HiCannon[2] H` + `HiCannon[2] I` | `300`f inf |
| 5 | 203 | `Z-Canon2` / `ゼータキャノン2` | `HiCannon[2] H` + `HiCannon[2] I` + `HiCannon[2] J` | `300`f inf |
| 6 | 204 | `Z-Canon3` / `ゼータキャノン3` | `M-Cannon[3] K` + `M-Cannon[3] L` + `M-Cannon[3] M` | `300`f inf |
| 7 | 204 | `Z-Canon3` / `ゼータキャノン3` | `M-Cannon[3] L` + `M-Cannon[3] M` + `M-Cannon[3] N` | `300`f inf |
| 8 | 204 | `Z-Canon3` / `ゼータキャノン3` | `M-Cannon[3] M` + `M-Cannon[3] N` + `M-Cannon[3] O` | `300`f inf |
| 9 | 205 | `Z-Spread` / `ゼータスプレッド` | `Spreader[10] H` + `Spreader[10] I` + `Spreader[10] J` | `300`f inf |
| 10 | 205 | `Z-Spread` / `ゼータスプレッド` | `Spreader[10] I` + `Spreader[10] J` + `Spreader[10] K` | `300`f inf |
| 11 | 205 | `Z-Spread` / `ゼータスプレッド` | `Spreader[10] J` + `Spreader[10] K` + `Spreader[10] L` | `300`f inf |
| 12 | 206 | `Z-Raton1` / `ゼータラットン1` | `Ratton1[58] A` + `Ratton1[58] B` + `Ratton1[58] C` | `300`f inf |
| 13 | 206 | `Z-Raton1` / `ゼータラットン1` | `Ratton1[58] B` + `Ratton1[58] C` + `Ratton1[58] D` | `300`f inf |
| 14 | 206 | `Z-Raton1` / `ゼータラットン1` | `Ratton1[58] C` + `Ratton1[58] D` + `Ratton1[58] E` | `300`f inf |
| 15 | 207 | `Z-Raton2` / `ゼータラットン2` | `Ratton2[59] F` + `Ratton2[59] G` + `Ratton2[59] H` | `300`f inf |
| 16 | 207 | `Z-Raton2` / `ゼータラットン2` | `Ratton2[59] G` + `Ratton2[59] H` + `Ratton2[59] I` | `300`f inf |
| 17 | 207 | `Z-Raton2` / `ゼータラットン2` | `Ratton2[59] H` + `Ratton2[59] I` + `Ratton2[59] J` | `300`f inf |
| 18 | 208 | `Z-Raton3` / `ゼータラットン3` | `Ratton3[60] K` + `Ratton3[60] L` + `Ratton3[60] M` | `300`f inf |
| 19 | 208 | `Z-Raton3` / `ゼータラットン3` | `Ratton3[60] L` + `Ratton3[60] M` + `Ratton3[60] N` | `300`f inf |
| 20 | 208 | `Z-Raton3` / `ゼータラットン3` | `Ratton3[60] M` + `Ratton3[60] N` + `Ratton3[60] O` | `300`f inf |
| 21 | 209 | `Z-Arrow` / `ゼータアロー` | `TriArrow[37] A` + `TriArrow[37] B` + `TriArrow[37] C` | `300`f inf |
| 22 | 209 | `Z-Arrow` / `ゼータアロー` | `TriArrow[37] B` + `TriArrow[37] C` + `TriArrow[37] D` | `300`f inf |
| 23 | 209 | `Z-Arrow` / `ゼータアロー` | `TriArrow[37] C` + `TriArrow[37] D` + `TriArrow[37] E` | `300`f inf |
| 24 | 210 | `Z-Spear` / `ゼータスピア` | `TriSpear[38] F` + `TriSpear[38] G` + `TriSpear[38] H` | `300`f inf |
| 25 | 210 | `Z-Spear` / `ゼータスピア` | `TriSpear[38] G` + `TriSpear[38] H` + `TriSpear[38] I` | `300`f inf |
| 26 | 210 | `Z-Spear` / `ゼータスピア` | `TriSpear[38] H` + `TriSpear[38] I` + `TriSpear[38] J` | `300`f inf |
| 27 | 211 | `Z-Lance` / `ゼータランス` | `TriLance[39] K` + `TriLance[39] L` + `TriLance[39] M` | `300`f inf |
| 28 | 211 | `Z-Lance` / `ゼータランス` | `TriLance[39] L` + `TriLance[39] M` + `TriLance[39] N` | `300`f inf |
| 29 | 211 | `Z-Lance` / `ゼータランス` | `TriLance[39] M` + `TriLance[39] N` + `TriLance[39] O` | `300`f inf |
| 30 | 232 | `BgStrait` / `ビッグストレート` | `GutsPnch[28] B` + `IcePunch[29] B` + `Dash[31] B` | `250` dmg |
| 31 | 222 | `B-Bomb` / `ベータボム` | `LilBomb[7] B` + `CrosBomb[8] B` + `BigBomb[9] B` | 6-chip burst |
| 32 | 223 | `B-Sword` / `ベータソード` | `Sword[4] S` + `WideSwrd[5] S` + `LongSwrd[6] S` | 6-chip burst |
| 33 | 224 | `B-Wave` / `ベータウェーブ` | `ShokWave[16] C` + `SoniWave[17] C` + `DynaWave[18] C` | 6-chip burst |
| 34 | 225 | `B-Quake` / `ベータクェイク` | `Quake1[22] Q` + `Quake2[23] Q` + `Quake3[24] Q` | 6-chip burst |
| 35 | 235 | `GtsShoot` / `ガッツシュート` | `MetGuard[34] G` + `Dash[31] G` + `GutsMan[163] G` | `500` dmg |
| 36 | 235 | `GtsShoot` / `ガッツシュート` | `MetGuard[34] G` + `Dash[31] G` + `GutsMan2[164] G` | `500` dmg |
| 37 | 235 | `GtsShoot` / `ガッツシュート` | `MetGuard[34] G` + `Dash[31] G` + `GutsMan3[165] G` | `500` dmg |
| 38 | 236 | `LifeSavr` / `ライフセーバー` | `Barrier[147] R` + `AquaAura[85] R` + `Roll[160] R` | Barrier/Heal |
| 39 | 236 | `LifeSavr` / `ライフセーバー` | `Barrier[147] R` + `AquaAura[85] R` + `Roll2[161] R` | Barrier/Heal |
| 40 | 236 | `LifeSavr` / `ライフセーバー` | `Barrier[147] R` + `AquaAura[85] R` + `Roll3[162] R` | Barrier/Heal |

#### 4-Chip Table (`PA_4ChipTable`, `7` entries, `0x0807C974` US / `0x0807C6D0` JP)

| # | Output ID | US / JP Name | Ordered Ingredients (`Chip [ID] Code`) | Dmg |
| :---: | :---: | :--- | :--- | :---: |
| 0 | 230 | `PwrCanon` / `パワードキャノン` | `Shotgun[14] K` + `CrossGun[15] K` + `Spreader[10] K` + `M-Cannon[3] K` | `200` |
| 1 | 231 | `HvyStamp` / `ヘビースタンプ` | `Gaia1[127] C` + `Gaia2[128] C` + `Gaia3[129] C` + `Quake3[24] C` | `400` |
| 2 | 233 | `BloodSuk` / `ブラッドレイン` | `Drain1[121] A` + `Drain2[122] A` + `Drain3[123] A` + `Wave[133] A` | `200` |
| 3 | 234 | `Storm` / `デスストーム` | `Typhoon[40] G` + `Huricane[41] G` + `Cyclone[42] G` + `Repair[88] G` | `200` |
| 4 | 237 | `2xHero` / `ダブルヒーロー` | `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMan[166] B` | `400` |
| 5 | 237 | `2xHero` / `ダブルヒーロー` | `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMn2[167] B` | `400` |
| 6 | 237 | `2xHero` / `ダブルヒーロー` | `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMn3[168] B` | `400` |

#### 5-Chip Table (`PA_5ChipTable`, `34` entries, `0x0807C9BC` US / `0x0807C718` JP)

| # | Output ID | US / JP Name | Ordered Ingredients (`Chip [ID] Code`) | Timer / Burst |
| :---: | :---: | :--- | :--- | :--- |
| 0 | 212 | `O-Canon1` / `オメガキャノン1` | `Cannon[1] A` + `B` + `C` + `D` + `E` | `600`f inf |
| 1 | 213 | `O-Canon2` / `オメガキャノン2` | `HiCannon[2] F` + `G` + `H` + `I` + `J` | `600`f inf |
| 2 | 214 | `O-Canon3` / `オメガキャノン3` | `M-Cannon[3] K` + `L` + `M` + `N` + `O` | `600`f inf |
| 3 | 215 | `O-Spread` / `オメガスプレッド` | `Spreader[10] H` + `I` + `J` + `K` + `L` | `600`f inf |
| 4 | 216 | `O-Raton1` / `オメガラットン1` | `Ratton1[58] A` + `B` + `C` + `D` + `E` | `600`f inf |
| 5 | 217 | `O-Raton2` / `オメガラットン2` | `Ratton2[59] F` + `G` + `H` + `I` + `J` | `600`f inf |
| 6 | 218 | `O-Raton3` / `オメガラットン3` | `Ratton3[60] K` + `L` + `M` + `N` + `O` | `600`f inf |
| 7 | 219 | `O-Arrow` / `オメガアロー` | `TriArrow[37] A` + `B` + `C` + `D` + `E` | `600`f inf |
| 8 | 220 | `O-Spear` / `オメガスピア` | `TriSpear[38] F` + `G` + `H` + `I` + `J` | `600`f inf |
| 9 | 221 | `O-Lance` / `オメガランス` | `TriLance[39] K` + `L` + `M` + `N` + `O` | `600`f inf |
| 10 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `LilBomb[7] B` + `CrosBomb[8] B` + `CrosBomb[8] B` + `BigBomb[9] B` | 9-chip burst |
| 11 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `LilBomb[7] B` + `CrosBomb[8] B` + `BigBomb[9] B` + `BigBomb[9] B` | 9-chip burst |
| 12 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `CrosBomb[8] B` + `CrosBomb[8] B` + `BigBomb[9] B` + `BigBomb[9] B` | 9-chip burst |
| 13 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `LilBomb[7] B` + `LilBomb[7] B` + `CrosBomb[8] B` + `BigBomb[9] B` | 9-chip burst |
| 14 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `CrosBomb[8] B` + `CrosBomb[8] B` + `CrosBomb[8] B` + `BigBomb[9] B` | 9-chip burst |
| 15 | 226 | `S-Bomb` / `シグマボム` | `LilBomb[7] B` + `CrosBomb[8] B` + `BigBomb[9] B` + `BigBomb[9] B` + `BigBomb[9] B` | 9-chip burst |
| 16 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `Sword[4] S` + `WideSwrd[5] S` + `WideSwrd[5] S` + `LongSwrd[6] S` | 9-chip burst |
| 17 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `Sword[4] S` + `WideSwrd[5] S` + `LongSwrd[6] S` + `LongSwrd[6] S` | 9-chip burst |
| 18 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `WideSwrd[5] S` + `WideSwrd[5] S` + `LongSwrd[6] S` + `LongSwrd[6] S` | 9-chip burst |
| 19 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `Sword[4] S` + `Sword[4] S` + `WideSwrd[5] S` + `LongSwrd[6] S` | 9-chip burst |
| 20 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `WideSwrd[5] S` + `WideSwrd[5] S` + `WideSwrd[5] S` + `LongSwrd[6] S` | 9-chip burst |
| 21 | 227 | `S-Sword` / `シグマソード` | `Sword[4] S` + `WideSwrd[5] S` + `LongSwrd[6] S` + `LongSwrd[6] S` + `LongSwrd[6] S` | 9-chip burst |
| 22 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `ShokWave[16] C` + `SoniWave[17] C` + `SoniWave[17] C` + `DynaWave[18] C` | 9-chip burst |
| 23 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `ShokWave[16] C` + `SoniWave[17] C` + `DynaWave[18] C` + `DynaWave[18] C` | 9-chip burst |
| 24 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `SoniWave[17] C` + `SoniWave[17] C` + `DynaWave[18] C` + `DynaWave[18] C` | 9-chip burst |
| 25 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `ShokWave[16] C` + `ShokWave[16] C` + `SoniWave[17] C` + `DynaWave[18] C` | 9-chip burst |
| 26 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `SoniWave[17] C` + `SoniWave[17] C` + `SoniWave[17] C` + `DynaWave[18] C` | 9-chip burst |
| 27 | 228 | `S-Wave` / `シグマウェーブ` | `ShokWave[16] C` + `SoniWave[17] C` + `DynaWave[18] C` + `DynaWave[18] C` + `DynaWave[18] C` | 9-chip burst |
| 28 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake1[22] Q` + `Quake2[23] Q` + `Quake2[23] Q` + `Quake3[24] Q` | 9-chip burst |
| 29 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake1[22] Q` + `Quake2[23] Q` + `Quake3[24] Q` + `Quake3[24] Q` | 9-chip burst |
| 30 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake2[23] Q` + `Quake2[23] Q` + `Quake3[24] Q` + `Quake3[24] Q` | 9-chip burst |
| 31 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake1[22] Q` + `Quake1[22] Q` + `Quake2[23] Q` + `Quake3[24] Q` | 9-chip burst |
| 32 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake2[23] Q` + `Quake2[23] Q` + `Quake2[23] Q` + `Quake3[24] Q` | 9-chip burst |
| 33 | 229 | `S-Quake` / `シグマクェイク` | `Quake1[22] Q` + `Quake2[23] Q` + `Quake3[24] Q` + `Quake3[24] Q` + `Quake3[24] Q` | 9-chip burst |

---

## 6. NetBattle Round Flow, SIO Handshakes & Turn-16 MAX MODE

### SIO Multi Packet Formats (`SIOSyncStep` `0x08007828` / `0x08007814`)

Triggered when `[gPlayerState+0x0F] >= 8` (`BattleCheckRemoteBattle`, `0x08007C2C`):

- **Packet `0x01` (`SioBuildInitPkt`, `0x08007994` / `0x08007964`, `0x10` B)**:
  - `[0]=0x01`, `[1]=0xFD`, `[2]=Attack`, `[3]=Rapid`, `[4]=Charge` (`gPlayerState+0x14..+0x16`), **`[6..7] = max_hp` (`gPlayerState+0x1E`) and `[8..9] = max_hp`** (both start at full HP!), `[0xA] = arena_id`, `[0xB] = armor` (`gPlayerState+0x17`).
  - Receiver (`0x080078EC`): installs player `0` (`master`) & player `1` (`slave`) stats into `BattleNaviStats[0]` / `BattleNaviStats[1]`; client (`0x08002C4C != 0`) overwrites `[gBattleState+0x0D]` with host's `arena_id`. Timeout limit: `120` frames (`0x080078A8`).
- **Packet `0x02` (`SioBuildChipPkt`, `0x080079C8` / `0x08007998`, `0x10` B)**:
  - `[0]=0x02`, `[1]=0xFD`, `[2]=[gBattleState+0x19]` (`chip_cursor`), `[3..8]=[gBattleState+0x78..+0x7D]` (`6` chip IDs; codes are omitted), `[9]` (`ADD`/active flag).
  - Receiver (`0x0800793C`): populates both players' `BattleNaviStats+0x01` and `+0x6A..+0x6F` and clears queues via `0x0805738E` when `[9] != 0`. PA formation runs locally on Custom exit (`PA_ActivateEffect`), transforming `[gBattleState+0x78..+0x7D]` in place **before** `SioBuildChipPkt` transmits Packet `0x02`, which is why Packet `0x02` transmits chip IDs without chip codes.
- **Packet `0x04` (`0x08007A98`, per-frame active battle sync, `0x08007ACC..0x08007B7E`)**:
  - Header `[0]=0x04, [1]=0xFD, [2]=r0, [3]=r1, [4]=r2, [5]=r3` built by `0x08007A98` and exchanged across `0x0200C1F0 <-> 0x020037D0` (`0x08007ACC`, carrying mirrored pad state and frame sequence). Timeout limit: `60` frames (`0x08007B68`).
  - Remote player `1`'s button bits are horizontally mirrored via `0x08007A3C` (swaps D-pad Left `0x20` <-> Right `0x10` so left/right stay player-relative) and stored into `BattleNaviStats[0/1]+0x1E..+0x24`.

### Win/Loss, Double-Delete & Turn-16 MAX MODE (`0x08005F4C`, `0x080061AC`)

- **Double-Delete = Loss (`BattleCheckWinLoss`, `0x08005F4C` / `0x08005F3C`)**:
  - Checks `[gBattleState+0x04]` (`player_alive`) **before** `[gBattleState+0x05]` (`enemy_alive`).
  - If `player_alive == 0`: in NetBattle (`>= 8`), writes `[gPlayerState+0x10] = 2` (**Loss**) and `[gBattleState+0x03] = 4`, even if `enemy_alive` is also `0` on the same frame.
  - Otherwise, if `enemy_alive == 0`: writes `[gPlayerState+0x10] = 1` (**Win**), `[gBattleState+0x03] = 4`, plays BGM `17`.
- **Turn-16 `MAX MODE` (No Turn-16 Draw & No Damage Judge)**:
  1. `BattleStateReset` (`0x08005218` / `0x0800525E`) sets `[gBattleState+0x0C] = 1` and clears event flag `0x32` (`0x08010350` US).
  2. Custom Screen #1 runs (`+0x0C == 1`). On exit, `0x08006150` checks `[gBattleState+0x0C] == 16` (false), starting **Active Round 1**.
  3. At the end of Active Rounds `1..15`, opening Custom Screen via `L|R` (`0x08005FBC`) increments `[gBattleState+0x0C]++`.
  4. When gauge fills at the end of **Active Round 15**, `[gBattleState+0x0C]` becomes **`16`** and **Custom Screen #16** opens and syncs Packet `0x02`.
  5. Immediately after Custom Screen #16 closes and exchanges Packet `0x02` (`0x08006150` US / `0x08006140` JP, **before** Round 16's active battle begins), `cmp [gBattleState+0x0C], #16` (`0x08006162` US / `0x08006152` JP) succeeds and jumps to **`BattleTurn16MaxMode` (`0x080061AC` US / `0x0800619C` JP)**:
     - Darkens screen (`ScreenFadeCmd(0x0C, 4)`), spawns `Fx00(0x2C)` on player `0` and `Fx00(0xAC)` on player `1`, sets event flag **`0x32`** (`0x08010324` US), waits `30` frames, displays Banner **`0x0C`** (`HudBanner[4] = "MAX MODE"`, `0x08635FB4` US / `0x08633FFC` JP), hides it on completion, restores screen (`ScreenFadeCmd(0x0B, 4)`), and **returns `gBattleState[+0x02]` to `0x08` (active battle)** (`0x0800628C` US / `0x0800627C` JP).
     - There is **no** Turn-16 Draw and **no** HP Damage Judge in EXE1; Turn 17+ continues in `MAX MODE` until a MegaMan is deleted (`[gPlayerState+0x10] = 3` at `0x08005D94` is `BattleCommError`, not a turn-limit draw).
     - While flag `0x32` is active, `Act00_MegaMan` (`0x08057164` US) forces both players' `Attack / Rapid / Charge` to index **`5`** every tick: `Atk = 6` (`6 / 48 / 96` Buster damage), `Rapid = 2` frames at all distances (`BusterRapidTable[5]`), `Charge = 655/f`, and `Charge == 5` suppresses flinch animation (`0x080566EC` US / `0x080564AC` JP, setting `anim 1` idle immediately while still granting `78`f mercy invincibility).

---
