# EXE3 NaviCust Support Programs (Rush, Beat, Tango)

Verified against `A6BE` (Mega Man Battle Network 3 White US).

## Triggers & Interception Flags

Support slot `[ai+0x1E]` holds `1` (Rush), `2` (Beat), or `3` (Tango) after NaviCust compilation (rightmost program on the Command Line wins; conflicting supports trigger the support bug clearing `[ai+0x1E] = 0`).

- **Rush (`0x080B48AE`, caller `0x080B4794`)**: Triggers when opponent uses a chip from hand whose `ChipDataTable[chip] + 0x13` has bit `0x40` set (flag table `0x080B48FC[0] = 0x40`):
  - `Invis` (`0x0A0`), `Mole1..3` (`0x0A2..0x0A4`), `Shadow` (`0x0A5`), and all 12 Zeta PAs (`0x140..0x14B`: `Z-Canon1..3`, `Z-Punch`, `Z-Strght`, `Z-Impact`, `Z-Varibl`, `Z-YoYo1..3`, `Z-Step1..2`).
  - Does not trigger on Shadow Style's charge shot or Bug Style's opening 10s invincibility.
- **Beat (`0x080B48AE`)**: Triggers when opponent uses a chip from hand whose `ChipDataTable[chip] + 0x13` has bit `0x80` set (`0x080B48FC[1] = 0x80`):
  - All Mega, Giga, and all 32 Program Advance chips (`0x140..0x15F`). Does not spare dark chips.
- **Tango (`0x080B5920`, caller `0x080B0C4C`)**: Checks in Battle MegaMan controllable idle when `[ai+0x1E] == 3` and `hp <= (max_hp >> 2)`.

All three clear `[ai+0x1E]` upon activation and start `Dim_Supports` (`Dimming[0x18]` at `0x080FA1C8`) with the corresponding variant (`0` Rush, `1` Beat, `2` Tango). Note that `0x080B4786..0x080B4790` has already incremented the hand cursor before calling `CheckRushBeatSupport`.

## Dimming Controller (`Dimming[0x18]`, `0x080FA1C8`)

- Uncuttable dimming, displaying telop chip `0x177 + variant` (`Rush`, `Beat`, `Tango`).
- Unlike EXE4–6, EXE3 **never warps MegaMan out or back in** for any of the three supports.
- After dimming & telop: waits `0x1E` (30t) -> spawns actor from `0x080FA284[0..2]` (`0x080BF12D` Rush, `0x080BF371` Beat, `0x080BF57F` Tango) and waits for `[controller+0x03] != 0` -> waits `0x1E` (30t) + `0x0A` (10t) -> undims.

## Support Actors & Heal Projectile

### Rush (`Pool 1 0x1F`, `0x080BEEE0`)

- Sprite `0c-25`, `Shadow::WithSprite`, flipped by `alliance`. Animations: `anim 0` = 34t appear, `anim 1` = bark, `anim 2` = 22t bite, `anim 3` = 8t loop dig/chew.
- Appear SFX: `0x93`; bite/dig SFX: `0x111` played every 8 steps of `anim 3`.
- Spawns on own navi's panel if `0x080BF11C` passes, else `(alliance * 5 + 1, 2)` at `z = 0`.
- Phase progression: `anim 0` (34t) -> `anim 1` (60t) -> hide + `SimpleFx[0x04]` (`14-09` anim 2, 4t) + 3t -> warp to opponent panel (`z = 0`, no pixel nudge) + 3t -> visible + `anim 2` (22t) -> advance opponent hand -> enable 1-tick single-panel bite hitbox using `CollisionMaskTable[0x16]` (`0x8000009D` / `0x4000009D`) targeting `0x17` (`0x1A000000` / `0x2C000000`) with `status_base = 0x12` (**190-frame paralysis**, piercing Invis/Mole/Shadow/Guard) + `anim 3` for 60t -> exit dust `SimpleFx[0x04]` at `(x - facing*8px, y, z=32px)` and destroy.

### Beat (`Pool 1 0x20`, `0x080BF14C`)

- Sprite `0c-28`, `Shadow::Ground`, flipped by `alliance`.
- Starts `240px` (`0xF0`) behind opponent's navi and `112px` (`0x70`) above (`SPEED_X = 12px/t`, `SPEED_Z = 4px/t`, `BOUNCE_BRAKE = 4px/t`).
- Swoop SFX: `0xBD` for 20t -> bounce (`anim 1`) for 6t -> snatch (`anim 2`, **8t** in EXE3 `0c-28`), advance opponent hand, play SFX `0x10B` -> hover (`anim 3`) for 75t (`0x4B`) -> fly off (`anim 4`) for 40t (`0x28`).

### Tango (`Pool 1 0x21`, `0x080BF390`) & Heal (`AttackObj[0x41]`, `0x080DDE50`)

- Sprite `0c-26`, `Shadow::WithSprite`, flipped by `alliance`.
- Spawns above own navi at `(own.x - facing*17px, own.y, z=260px)`, drops `4px/t` for 40t to `z=100px` -> `anim 1` (10t) -> wait 30t -> `anim 2` (10t) -> spawns `AttackObj[0x41]` at `(me.x + facing*16px, me.y, me.z - 40px)` targeting `(own.panel_x, own.panel_y)` and plays SFX `0x77` -> waits for heal to land + 40t -> `anim 3` (4t) -> `anim 4` (57t) -> rises `16px/t` for 10t -> destroy.
- `AtkObj_TangoHeal` (`0x080DDE50`, sprite `10-27`, `anim 0` = 5t, `anim 1` = 18t loop) arcs onto own navi's panel over 20t (`GRAVITY = -0x8888`), clears Tango's healing flag, spawns `SimpleFx[0x0D]` heal sparkle, restores **+300 HP** directly (bypasses AntiRecv), plays SFX `0x72`, and raises **Barrier 100 only if `[ai+0x40] == 0`** (does not overwrite an existing barrier or aura).
