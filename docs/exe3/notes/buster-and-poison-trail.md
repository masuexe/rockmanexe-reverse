# EXE3 MegaBuster Phases & Poison Panel Trail Mechanics

Verified against `A6BE` (Mega Man Battle Network 3 White US).

## Poison Panel Trail (`0x080B0CBC..0x080B0CEE`)

When `NaviStats[0x1F]` is non-zero (from `GigFldr1`'s inherent bug or NaviCust EX code poison-trail bug) and Battle MegaMan steps off a panel `(from_x, from_y)`:

1. Calls `Geddon3_SetPoisonPanel` (`0x0800B73C`), converting any solid panel (`flags & 0x10`) including Metal panels to Poison (panel type `4`).
2. Plays SFX **`0xB6`** (`arrive`) at `0x080B0CD4..0x080B0CD6` (not `0x10F` `panel-poison`).
3. Spawns `Effect_RisingPuff` (`kind = 5`, `r4 = 1`, purple palette `1`) at `(from_x, from_y, z = 0)` (`0x080B0CDA..0x080B0CEA`).

### Poison Damage Judge Accounting (`0x080B4CD4..0x080B4CEC`)

In `BattleMegaMan_AccumulateTotalDamageTaken` (`0x080B4CD4`), `mm_runtime[+0x50]` (`total_damage_taken`, clamped at `99999`) accumulates **both** `col[+0x18]` (`final_damage`) **and** `col[+0x24]` (`element_damage[5]`, covering both poison gas from `PoisMask`/`PoisFace`/`Anubis`/`PoisPhar` and poison panel drain via `Actor_ApplyPanelEffects` `0x080AF29E -> 0x080B02AC`). (Matches EXE2 `AE2E 0x08085BA4`; EXE4–EXE6 exclude `element_damage[5]` from `total_damage_taken`.)

## MegaBuster State Machine (`0x080B0E9E..0x080B1038`)

### Open-Panel Scan & Recovery Table (`0x080B4A7C` & `0x080B59D4`)

- `Buster_CountOpenPanels` (`0x080B4A7C`, scan masks at `0x080B4ABC`): scans panels ahead of MegaMan along his row until off-field or `panel_flags & mask != 0`, where `mask` is **`0x15800000`** for side 0 and **`0x2A800000`** for side 1 (stopping on opponent navis, opponent obstacles, and neutral obstacles). Returns `0..5`.
- `BusterRecoveryTable` (`0x080B59D4`, 5 Rapid rows × 8 bytes stride, columns `0..5`):
  - Rapid 1: `{ 4, 8, 12, 16, 20, 24 }`
  - Rapid 2: `{ 3, 7, 10, 14, 17, 20 }`
  - Rapid 3: `{ 3, 6, 9, 12, 15, 17 }`
  - Rapid 4: `{ 2, 5, 7, 10, 13, 15 }`
  - Rapid 5: `{ 2, 4, 6, 8, 10, 12 }`

### Sprite Animations & 3-Phase Flow

Battle MegaMan (`00-00`):
- `0x0C + style_index` (Buster Shoot): 5 frames `[(1, 0x00), (1, 0x00), (1, 0x01), (1, 0x00), (1, 0x80)]` (total 5t; keyframe `0x01` fires on frame 2; last frame holds `0x80` arm raised).
- `0x14 + style_index` (Buster Blank): 6 frames `[(1, 0x00), (1, 0x00), (1, 0x01), (2, 0x00), (1, 0x80)]` (total 6t; keyframe `0x01` fires on frame 2; last frame holds `0x80` arm raised).

Phases in `Action_MegaBuster` (`0x080B0E9E`):
1. **Shoot (`0x080B0ED8`)**: Sets `anim = 0x0C+style` (or `0x14+style` on blank), `anim_loaded = 0xFF`. When frame-2 keyframe `0x01` triggers (`GetSpriteAnimFlags & 0x81` at `0x080B0F32` / `0x080B1006`):
   - Non-blank: plays SFX `0x6E`, fires shot, stores recovery ticks from `BusterRecoveryTable` into `[obj+0x22]`, transitions to Recovery (`8`).
   - Blank: plays SFX `0xA5`, **still computes recovery ticks from `BusterRecoveryTable`** (`0x080B1022..0x080B1036`), transitions to Recovery (`8`).
2. **Recovery (`0x080B0FD0`)**: Every tick calls `0x080B5678(0x0F)` clearing pending request bits `0x0F` (no buffering of Buster/ChargeShot/Chip/ChargedChip during recovery). D-pad movement cancels recovery as usual. When `[obj+0x22]` decrements to `0`:
   - Sets `[obj+0x22] = 10` (`0x0A`).
   - Calls `0x080B57C4` (10-tick post-buster chip lockout) and `0x080B5658(2)` (`controllable = true` while keeping the buster arm raised).
   - Transitions to Hold (`0xC`).
3. **Hold (`0x080B0FF4`)**: Counts `[obj+0x22]` down over **10 ticks** while keeping MegaMan's arm raised (`0x0C+style` / `0x14+style` held at frame `0x80`), chip-locked, and controllable so B-charge begins accumulating immediately and rapid B presses re-enter Shoot directly without dropping to Style idle. When `[obj+0x22]` hits `0`, calls `0x080B4692` to return to Style idle (`0x00+style`).
