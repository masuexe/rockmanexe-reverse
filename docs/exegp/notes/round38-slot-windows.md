# Round 38 — Manual Slot-In registration windows

Verified 2026-12-24 on A89J and A89E. Player R/L registration in
`gBattleStageState3` is gated by stage bytes, gauge, socket occupancy,
registration nibble and the stage lock flag, not by Navi ID or grid
contents.

## Registration check in A89J and A89E

`gBattleStageState3` (`0x08028A3C` in A89J, `0x08028CE4` in A89E)
checks player L (`0x0200`) at `0x08028A80` (`0x08028D28` in A89E) and
player R (`0x0100`) at `0x08028B34` (`0x08028DDC` in A89E). Across the
330-byte block, the two regions differ only in the `bl` immediate to
`gPlaySound` (`0x0804A080` in A89J, `0x0804A378` in A89E).

Registration requires all of the following on the pressed frame:

- Human-controlled left side (`stage + 0x14 == 0x1000`).
- `stage[2]` not in `{1, 6, 7}`, and when `stage[2] == 2` (selection),
  `stage[3] > 5`.
- Requested socket nibble at `stage + 0x194` (low nibble L, high
  nibble R) equals `0`.
- Player gauge at `stage + 0x18A` is at least `5` (`> 4`).
- Requested socket chip ID (`stage + 0xA4` for L, `stage + 0x98` for R)
  is nonzero.
- Stage lock bit `stage[6] & 0x04 == 0`.

L is checked before R. When both L and R are pressed on the same frame
and the stage check passes, the L branch executes and jumps past the R
branch even if L is empty or already registered. On acceptance, the
current gauge is copied to `stage + 0x18C`, `stage + 0x18A` is cleared
to `0`, and the corresponding nibble in `stage + 0x194` and
`stage + 0x19C` is set to `1`.

Testing all 5,184 combinations of `stage[2]` (`0..7`), `stage[3]`
(`0, 5, 6`), gauge (`4, 5, 60`), button mask (`L, R, L+R`), prior
registration (`0x00, 0x01, 0x10`), socket occupancy (4 combinations)
and lock bit (`0, 4`) in Unicorn matched both regions identically
(312 accepted cases per region).

## Stage-0 dispatch and natural A89J windows

When battle control returns to `stage[2] == 0`, `0x08028D44` checks
whether any nibble in `stage + 0x194` or `stage + 0x198` equals `1`.
If so, it skips the AI trigger check (`0x08029008`) and enters
`BattleSlotInStep` (`stage[2] = 5, stage[3] = 0`) with player priority
(player L, player R, opponent L, opponent R), queuing the slot index
(`0x0A` for R, `0x0B` for L) into `stage + 0x141` / `+0x140` (player)
or `stage + 0x149` / `+0x148` (opponent).

Because `stage[2]` allows `2` (after `stage[3] > 5`), `3` and `5`,
natural A89J battles accept manual R/L input in each of these windows:

- **After reselection** (`stage = 03000207`, ~200 frames after the
  selection frame): e.g. empty MegaMan mirror with R = 16, L = 1 at
  `0002`, pressing L on frame 4083 (turn 2, gauge 10) inserts at 4171
  (`9E0C -> 20DA`) and deals 60 damage at 4407 (`450 / 390 HP`). When
  the opponent gauge is already 60 or 70 after reselection (`428D`,
  `0004`, `0007`, `0009`, `000C`), the player's entry resolves first
  and the opponent's automatic check follows before any attack.
- **After a completed inserted attack**: pressing the second socket
  right after the player's own inserted attack uses gauge 5 (cutoff
  10). At `0004`, pressing L at 3356 (`CD14`) and R at 4129 inserts
  both (`CF75`). At `E2EA` with simultaneous L/R entries at 10176
  (press R at 10176 -> opponent L and player R both attack), pressing
  L at 11447 (gauge 10) inserts at `8C46` and flips the outcome to a
  player win (`40 / 0 HP`, word `3EE4`). Pressing after an opponent's
  solo inserted attack (`0001`, `0003`, `0009`, `000F`, `6A51`, `E2EA`)
  also registers immediately.
- **After an opponent short entry** (`stage = 03000502`): at `0002`,
  the opponent falls short at frame 10702 (`gauge = [60, 0]`);
  pressing L at 10703 inserts at `8F2E` and wins at `100 / 0 HP`
  (`D83A`). At `428D`, pressing L at 10992 after the opponent's short
  entry at 10991 yields a player short entry (`49C7`).
- **Between simultaneous attacks / during opponent insert**: the ROM
  also accepts input on `03000301` between two queued socket attacks
  and on `03000505` during an opponent's insert animation, queuing the
  player's registration for the next `stage[2] == 0` boundary.

37 natural A89J MegaMan mirror captures (1,364 events; 36 insertions
and 9 short entries across empty grids, sparse program grids and the
turn-two shield layout) verified all post-selection, post-inserted-attack
and post-opponent-short windows through KO.
