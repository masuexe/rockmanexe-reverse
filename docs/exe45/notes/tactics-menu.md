# EXE4.5 (BR4J): the UP/DOWN tactics menu

Generated from the EXE4.5 ROM by `scripts/exe45_realop.py`. Do not edit by hand.

Under Controller 3, UP and DOWN open a formation menu. The menu is a 4.5-vs-4.5 feature: it is gated on
flag 0x1E30 being clear, and a 4.5-vs-4 link gets a different, smaller screen instead.

## 1. The gate

The player update calls `0x08008304` for UP and DOWN. It opens the menu only when every one of these holds:

| Test | Routine | Required |
|---|---|---|
| flag 0x1E30 is clear | `0x080083FC` | returns 1 |
| the battle is not paused | `0x08007E7C` | returns 0 |
| no hand is active | `0x08007F46` | returns 0 |
| side 0 is not in PA input | op-state +0x50 | is 0 |
| side 1 is not in PA input | op-state +0x50 | is 0 |

It then ORs `0x0800834C` for both sides. That routine reads the side's 8-byte key record at
`0x020356C0 + side*8` (rising edges at `+4`) and returns 0 when bit `0x30` (LEFT `0x20` or RIGHT `0x10`)
is set. Otherwise it returns a 4-bit request mask:

| Button | Mask | Meaning |
|---|---|---|
| UP (`0x40`) | `2 << (side*2)` (`0x02` / `0x08`) | Open **Target Selection** (sub-state 1) for `side` |
| DOWN (`0x80`) | `1 << (side*2)` (`0x01` / `0x04`) | Open **Distance Selection** (sub-state 2) for `side` |
| Battle start (`0x08007A66`, `0x08007AE2`) | `0x0F` | Open **Target then Distance** for both sides (when `[[r10+0x18]+0x32] & 0x10`) |

## 2. The record

`0x0801FC8C` is the menu's entry. It zeroes 0xE8 bytes at `0x02035290` and stores the side at record +4.

| Offset | Size | Meaning |
|---|---|---|
| +0x00 | u8 | the top-level state |
| +0x01 | u8 | the sub-state |
| +0x02 | u16 | the nested state of the current sub-state |
| +0x04 | u8 | the side that opened the menu |
| +0x09 | u8 | option flags |
| +0x0A | u16 | a counter the sub-states use |

`0x0801FC9E` is the menu's frame. It jumps to `[0x0801FCB8 + record byte +0]`.

| State | Routine | Role |
|---|---|---|
| 0 | `0x0801FCC8` | the frame setup |
| 1 | `0x0801FE24` | the option sub-machine |
| 2 | `0x0801FD98` | the close and the redraw |

The state table holds exactly three words; the word after them is code, not a fourth state.

## 3. State 0, the frame setup

State 0 sets display mask `0x0E2204C8` through `0x08016A06`, clears `0x0C200000` through `0x080167D6`,
and stores 4 at record +0. It reads the per-side byte at `[[r10+0x18]+0x0D]`, shifts 3 left by twice that
byte, and stores 4 at record +1 when the result matches record +4, else 0. So the menu opens on the option
list that belongs to the local side.

## 4. State 1, the option sub-machine

State 1 jumps to `[0x0801FE3C + record byte +1]`. That table holds eight words. Seven of the eight run a
nested machine of their own on record byte +2, and the eighth, `0x0801FEA2`, is a plain handler.

| Sub-state | Index | Routine | Nested table | Nested states | Role |
|---|---|---|---|---|---|
| 0 | `0x00` | `0x0801FEA2` | none | - | Opponent opened tactics: prompts local side (`0x08766134[navi*4+4]`) Yes -> sub-state 1 (`mask = 3<<(side*2)`), No -> sub-state 3 |
| 1 | `0x04` | `0x0801FFE4` | `0x0801FFF8` | 8 | Target selection (`どのてきを ねらう?`): lists enemies/objects (4/page), flashes selected actor + reticle, A confirms into `+0x74`, B cancels (refused if bit 0 set) |
| 2 | `0x08` | `0x0802028A` | `0x0802029C` | 7 | Distance selection (`てきとの まあいは?`): selects distance `1..=5` (`+0x11`, default 3; LEFT increments 1->5, RIGHT decrements 5->1), A confirms into `+0x78`, B cancels or returns to sub-state 1 on first open |
| 3 | `0x0C` | `0x0802046E` | `0x08020480` | 2 | Link sync & apply: sends `0xA9B8C7D6` via `0x0800915E`, waits via `0x08009226`, applies both sides' target (`op-state +0x44`) and distance (`op-state +0x0E`) via `0x080091B8`, then enters top-level state 2 |
| 4 | `0x10` | `0x0802050C` | `0x08020520` | 5 | Escape / Run (`L` button from sub-state 1 or 2): battle-flag `0x20` refuses (`0x0876C944[navi*6+5]`); otherwise Yes/No (`+2`) with escape formula and `0x080086A0` |
| 5 | `0x14` | `0x0802065C` | `0x08020670` | 2 | Tutorial intro (battle type `0x40`, first open only) |
| 6 | `0x18` | `0x0802069C` | `0x080206B0` | 13 | Tutorial walkthrough (battle type `0x40`, first open only) |
| 7 | `0x1C` | `0x080208A4` | `0x080208B8` | 2 | Chip info viewer (`R` button from sub-state 1 or 2 when any of the 3 visible slots is non-empty): shows full chip art/element/damage/description; LEFT/RIGHT cycles occupied slots, B/R returns |

Before opening sub-state 1 or 2, `0x08021356` snapshots the local side's current `op-state +0x44` into
`record +0x74` and `op-state +0x0E` into `record +0x78` and `+0x11`, so cancelling preserves existing settings.
The window expands over 8 frames (`0x0801FF44`, height 2..16 in steps of 2, SFX `0x7A`) and collapses over
8 frames (`0x0801FFC2`). Cursor moves play SFX `0x7D`, confirm `0x80`, cancel `0x7F`, refused `0x69`, chip info `0x11B`.

## 5. Battle pause and unpause

The tactics menu **pauses the battle** while open:

- When `0x0800762C` (`TacticsMenuTest`) returns nonzero during active combat, `0x08007632` calls `OpenTacticsMenu`,
  then `0x0800764A` calls `SetBattlePaused(1)` (`0x08007E0C`, setting `[r10+0x40]+0x9 = 1`, which freezes actor/timer/gauge
  ticks in `0x080070C4`) and stores `6` at `[r5+4]`. `0x08007B56` transitions the battle state to `0x24` (`0x08007D52`),
  which ticks `0x0801FC9E` every frame until State 2 (`0x0801FD98`) returns `1`.
- On close, `0x08007D52` transitions back to battle state `0x0C` (`0x08007598`), where `0x080075A6` calls
  `SetBattlePaused(0)` (`0x08007E16`) to resume combat.
- Note: `0x0801FE5C` / `0x0801FE76` (`SubGauge(side, 0x0A)`) exists in ROM right after the sub-state table, but has
  **no callers or pointer references** anywhere in `BR4J`; opening or using the tactics menu costs 0 gauge.

## 6. Link synchronization (`0xA9B8C7D6`) and AI semantics

- **Packet (`0x0800915E`)**: 3 words at `0x0203A1B0`: magic `0xA9B8C7D6`, encoded target slot offset (`0x0800917A`:
  `0` for opponent navi in link battles `battle_type >= 0x46`, or `[r10+0x18]` offset `0x48..0x54` / `0x68..0x84`),
  and chosen distance `1..=5`.
- **Apply (`0x080091B8`)**: decodes target pointer (`0x080091F0`) into `op-state +0x44` and stores distance byte
  into `op-state +0x0E` for side 0 (and side 1 when `battle_type >= 0x46`).
- **AI consumption**:
  - `CannonAim` (`0x08025528`): reads `target = GetOpTarget(side)` (`0x080259AA`, `op-state +0x44`) and
    `distance = op-state +0x0E`. Desired cell is `(target.col - dir * distance, target.row)`, clamped onto the
    actor's own back column (`1` or `6`) when off-board behind or front-most owned column (`0x0800AA0A`) when
    too close. Used by `Controller3DefaultAI` (`0x08027F6C`) and `Controller3AttackAI` (`0x08028254`).
  - `Controller3ChipUse` (`0x080B89C8`) and `0x0802843E` pass `GetOpTarget(side)` to `BeginChipUse` (`0x0800FCBC`).
  - `ValidateOpTargets` (`0x080259C2` / `0x080259DA`) reassigns `op-state +0x44` when the targeted entity is deleted.

## 7. Graphics, palettes, and text archives

| Asset | ROM address | Format / notes |
|---|---|---|
| State 0 DMA list | `0x0801FD64` | 3 entries: BG window tiles `0x08724F30` (`0x9C0` B -> `0x06008020`, tile base 1), chip-info card tiles `0x08724AFC` (`0x280` B -> `0x06009800`), arrow/UI sprites `0x08723B7C` (`0x100` B -> `0x06015E80`) |
| Window tilemaps (`0x08020A1C`) | `0x087258F0` / `0x08725914` / `0x08725B78` | 18-tile-wide maps: top cap (`0x087258F0`, 1 row), Target window (`0x08725914`, 15 rows + bottom `0x08725B30`), Distance window (`0x08725B78`, 15 rows with `5 4 3 2 1` panel ruler + bottom `0x08725D94`) |
| Chip-info card tilemap | `0x08724DDC` | 10x17 tilemap (`0x080216B6`), palette table by chip element at `0x08724D7C` (`0x080214EC`) |
| Chip description font | `0x08619EF8` | BR4J, verified 2026-12-17. The words at `0x08021654` and `0x08020B78` point here. Each glyph uses two stacked 4bpp tiles (8×16, 0x40 bytes). The three rows start at (4, 80), (4, 96) and (4, 112) for the first card. Palette index 3 matches every ink pixel of the 27 cells in the original Vulcan1 description. The chip name is on the hand below the card. |
| Per-navi palettes & emblems | `0x08021998` / `0x080219F4` / `0x08021A50` / `0x08021AAC` | 23-entry tables: window BG palette, OBJ cursor palette, 16x16 emblem tiles (`0x80` B -> `0x06015D00`, drawn at `(48, 16)`), and mugshot sprite ID (drawn at `(28, 46)`) |
| Cursors & reticle sprites | `0x087236FC` / `0x0872387C` / `0x08723AFC` / `0x08723C7C` | Distance down-arrow (3x 16x16 frames, `x = 0x58 - dist*0x10, y = 0x62`), target right-arrow (3x 16x16 frames, `x = 8, y = 0x49 + row*0x10`), battlefield reticle (16x16), target list scroll arrow (2x 8x8 frames) |
| Navi tactics text | `0x0876C944` | 6 strings per navi: `+0` target prompt (`どのてきを ねらう?`), `+1` distance prompt (`てきとの まあいは?`), `+2` escape confirm, `+3` escaped, `+4` failed, `+5` cannot escape |
| Link tactics text | `0x08766134` | Per-navi link prompts: `+4` opponent changing tactics Yes/No, `+5` 4.5-vs-4 advice menu |

## 8. The 4.5-vs-4 advice menu

`0x0801FA0C` is the screen a 4.5-vs-4 link gets instead. It uses the same record, `0x02035290`, but zeroes
only its first 0x10 bytes and stores the side at +4.

| Menu | Entry | Zeroed bytes | Fields |
|---|---|---|---|
| 4.5 vs 4.5 | `0x0801FC8C` | 0xE8 | the whole record |
| 4.5 vs 4 | `0x0801FA0C` | 0x10 | the first 0x10 bytes only |

The advice menu runs at `0x0801FA1C` and presents the two advice choices from `0x08766134[navi*4+5]`
(`てきを おいかけろ!` / `てきと れつをあわせるな!`), synced via `0x1A2B3C4D`.


### Target list and question selection (BR4J)

- 0802004A supplies 0 and 080202EA supplies 1 to 08020B48. 080212C8
  computes the message number as six times NaviStats +23 plus that
  argument, in the archive at 0876C944. These prompts vary by operator.
  There is no random selection in either lookup.
- BR4J, verified 2026-12-21. For both questions, 08020B48 passes a
  width of five glyphs and a height of two lines to 080554A4. The
  pointer at 08020B78 selects the same 8×16 font at 08619EF8 as the
  chip card. The glyph tiles start at 06008A20. The call at 08020B6A
  places the 5×4 tilemap at 08021840 on BG3 at column 7, row 4.
  The two lines start at (56, 32) and (56, 48). Each cell uses a pair
  of consecutive tiles in palette A, with indices 1 for the ground,
  3 for the face and 4 for the shadow.
- 08020B94 iterates three actor pointers and 08020C24 scans eight
  obstacle pointers at battle state +68. For each non-null entry,
  08020C5A checks pool byte 93 and looks up kind and parameter in
  080218F8 (four-byte rows, terminated by FF). This includes 6E
  variants 0 and 1 (stage boulders), as well as 59 (RockCube).
  The last slot adds one to the message index. This path does not
  test the object's active header bit.
- For the two boulder slots, archive 08765B18 entries 85 and 86 hex
  decode to イワ1 and イワ2. The number is tied to the slot even when
  only one is left.

### Collection script counterparts

The EXE5 Collection message pair at 08751108 (exe5) or 08752578 (exe5k)
(zero-based map entry 314) has the target and distance prompts,
indices 6 × EXE5 operator + 0 and + 1. Compare the Japanese text
before choosing a translation. Operator order and some questions
differ from BR4J. Both EXE5 versions have this message group.
For the opponent changing tactics, EXE4 Blue Moon map entry 22,
indices 4 + 4 × operator, matches the first 13 BR4J operators.
This includes AquaMan at 48, with his weapon choice at 50.
EXE5 also has opponent prompts in group 21, indices 4 through 16.
The Collection's simplified Chinese lines can be paired by message
index, preserving line breaks even when Japanese wraps elsewhere.

## Target brightness in the tactics menu

BR4J saves the targets' sprite color shaders at menu offset +80h via
08020E7C. The entry path and the cursor handlers at 0802113A, 08021174,
080211B6 and 080211E8 call 08020EE4 to seed +7Ch with 7FFFh.
During selection 080200AA restores the saved values via 08020EA2.
When the target list is active, 0802015A calls 08020EC4. It subtracts
0421h from +7Ch, replaces a nonpositive result with 7FFFh and writes
the result via 08002862 to the sprite selected by the index at +0Ch.

This adds equal amounts to the three 5-bit channels with saturation.
The first application after a reset adds 30, then 29 through 1. The
next application adds 31, repeating every 31 ticks. There is no hold
at zero. The cursor animation and the target brightness use separate
clocks. The selected operator's worn layers copy its shader (080909EC,
08090A34).

A chip card exit at 08020916 calls 08021464. That routine restores the
parent byte at +01h from +05h with bit 7 cleared, and zeros the halfword
at +02h. Returning to target selection therefore runs setup again,
including the shader seed. The target list only applies the highlight
when the substate check at 08020148 reads 10h.

## Tactics portrait animation (BR4J)

Verified on BR4J on 2026-12-19.

- `0x08020AB2` (`InitTacticsPortrait`, called from `0x0801FF78` at the end of window opening and from tutorial return paths `0x0802027A` / `0x08020464`) loads portrait sprite `0x08021AAC[navi]` into the embedded sprite struct at `gTacticsRecord + 0xB0` via `0x08002232`, sets `gTacticsRecord + 0x09 |= 1`, writes `[sprite + 0x00] = 1` (mini-animation `1`, the looping idle blink/ambient animation rather than static `0`), writes `[sprite + 0x03] = 6` (bit 7 clear -> portrait mini-animation mode), initializes timing via `0x0800218E` (`0x030063D8`), and sets screen position `(28, 46)`.
- `0x08020B08` (`UpdateTacticsPortrait`, called every frame at the end of State 1 at `0x0801FE30`) checks `gTacticsRecord + 0x09 & 1`; when set, it steps the embedded sprite at `gTacticsRecord + 0xB0` via `0x080021AE` (`0x03006422`) and queues its OAM/tiles (`0x0800229C`, `0x080022F8`, `0x0800216C`). Because `0x0801FE30` runs on the same frame as `0x08020AB2`, the first rendered frame of the open window has 1 sprite step applied.
- Entering window collapse (`0x0801FFA0`) clears `gTacticsRecord + 0x09` bit 0 (`0x0801FFB0`), hiding and stopping the portrait until the next window open re-runs `0x08020AB2`.
- All 23 portraits in `0x08021AAC` use mini-animation `0` as a single static frame (`0x80`) and mini-animation `1` as a looping (`0xC0`) idle animation (e.g., RockMan `20-17` blinks across an 8-entry / 156-tick loop: open 40, half 1, closed 5, half 2, open 100, half 1, closed 5, half 2).
