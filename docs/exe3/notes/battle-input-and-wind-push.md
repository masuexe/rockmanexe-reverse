# EXE3 (`A6BE`) Battle Input Polling During Turn-Start Banner & Wind vs. Physical Obstacle Push

Verified against Rockman EXE 3 / Mega Man Battle Network 3 Blue US (`A6BE`).

## 1. Turn-Start Banner Input Polling (Cross-Turn B Charge Release)

- **`0x080069DC` (`BattleFightStateMachine`)**:
  - State `0` (`0x08006A00`, Turn Start banner) runs sub-states `0`, `4`, `8`, and `0xC` while battle actors are paused.
  - Sub-states `0`, `4`, and `8` do **not** call `0x0800703C` (`UpdateBattleActorPads`), so the actor pad buffer (`held` at `[pad+0x20]`, `pressed` at `[pad+0x22]`, `released` at `[pad+0x24]`) retains its pre-Custom-Screen state while the banner animates.
  - Only when sub-state `0xC` (`0x08006A6C`) finishes and unpauses battle via `0x08014972` does it invoke `0x0800703C` (and every subsequent Fighting tick at `0x08006A8E`).
- **`0x0800703C` (`UpdateBattleActorPads`)**:
  - Refreshes each player's pad state (`[r4+0x20] = held`, `[r4+0x22] = pressed`, `[r4+0x24] = released`) by diffing against the previous held mask.
  - Consequently, if the player held `B` to charge before opening the Custom Screen and released `B` while in Custom or during the Turn Start banner, the `B` release edge (`[r7+0x24] & 0x02`) is computed on the **first active Fighting tick** rather than being swallowed during the banner.
- **`0x080B4B66` -> `0x080B46B4` (`NaviReadBattleButtons`)**:
  - Tests `[r7+0x24] & 0x02` (B released) and sets `[r5+0x64] |= 0x80`, triggering Buster (`0x1`) or Charged Shot (`0x5` when `[r7+0x26] == 0xFFFF`) on the first frame of the new turn.
- **Dimming / TimeFreeze (`0x08006BBE`, Fight State `0xC`)**:
  - Entering TimeFreeze (`0x08006B44..0x08006B5E`) clears the dimmed pad buffer via `0x08007094` and switches `BattleFightStateMachine` to State `0xC` (`0x08006BBE`).
  - Every dimmed tick in State `0xC` calls **only** `0x080070A4` (`UpdateBattleActorDimmedPads`, writing `[+0x3C/+0x3E]`) and does **not** call `0x0800703C` (`UpdateBattleActorPads`), leaving the main actor pad (`[+0x20/+0x22/+0x24]`) frozen at its pre-dimming held state.
  - Thus, releasing `B` during an opponent's dimming chip produces a `B` release edge on the first tick after undimming (firing Charged Shot or Buster), identical to EXE2 (`AE2E 0x0800634A`) and unlike EXE4–6 (`BR6E 0x08012DFC`, which updates both main and dimmed pads every tick while dimmed so releasing `B` cancels charge silently).

## 2. Wind / Fan Push Bits vs. Physical Obstacle Push Bits

In the EXE3 collision row table at `0x080AF51C`:

| ColRow | Examples | Push/Pull Bits (low 16-bit flags) | Affects Navis | Pushes Obstacles |
| :--- | :--- | :--- | :---: | :---: |
| `0x07`, `0x08`, `0x49` | `AirShot`, `GutPunch`, `GutImpct` | `0x0100` (right) / `0x0200` (left) | Yes | Yes |
| `0x4A`, `0x4B` | `Wind` / `Fan` (`AirGust` `0x080D9104`), `Lance` (`0x080DE5DC`) | `0x0800` (push) / `0x1000` (pull) | Yes | **No** |

- **Obstacle hit intake routines**:
  - `0x080AF9BE` (`ObstacleTakeHits_Break`), `0x080AFB4E` (`ObstacleTakeHits_Rook`), `0x080AFDE4` / `0x080AFE12` (`ObstaclePushOnePanel`), and `0x080AFED2` / `0x080AFF00` (`ObstacleSlideFullRow`) test **only** `0x0300` (`0x0100 | 0x0200`). They never test `0x1800` (`0x0800 | 0x1000`).
  - `0x080AFB4E` (`ObstacleTakeHits_Rook`) spares Breaking hits (`0x02`) from instant-crush while still accepting physical push (`0x0300`), including breaking physical pushes like `GutImpct`.
  - `0x080AF9F4` (`ObstacleTakeHits_Boulder`) performs no push check at all.
- **`AirGust` (`0x080D9104` / `0x080D918C`)**:
  - Uses `ColRow 0x4A` (`0x0800` / `0x1000` wind push/pull bits) and explicitly tests `[coll+0x2C] & 0x08000000` (neutral obstacle); on contact with a cube/obstacle, the gust destroys itself without pushing or damaging the obstacle.
- **Barrier interaction (`0x080AD8F8`)**:
  - `BarrierHandler` masks out `0x00101BF8`, stripping both physical push (`0x0300`) and wind push (`0x1800`).

## 3. Poltrgst (`0x080FB0C0`) Obstacle Dispatch

- `0x080FB10A`–`0x080FB136`: after a 10-tick initial wait, sets battle flag bit `0x1B` (side 0) or `0x1A` (side 1) at `[battle+0x64]` via `0x080012B4`, signaling active field obstacles to remove their own panel collision registration and transition into thrown projectiles, then waits until bit `0x19` clears (`0x080012E4`) plus a 30-tick (`0x1E`) linger before undimming.
