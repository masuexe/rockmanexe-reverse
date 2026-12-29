# Chip Destruction Same-Frame `0xFFFF` Chip Execution (EXE5 GBA & DS)

Verified ROMs: `BRBJ`, `BRKJ`, `BRBE`, `BRKE`, `BRBP`, `BRKP` (GBA); `A5TJ`, `A5TE`, `A5TP` (DS) — audit date: 2026-12-29.

## Mechanism

When a player is hit by a chip-destroying attack (collision flag `FFC & 0x10`, e.g., Roll/RedUFO charged shot, Jealousy, SearchMan powered final shot) on the same frame a chip is requested and does not flinch (e.g., SuperArmor):

1. The chip-destruction handler zeroes the hand index and fills all 5 hand slots (`10` bytes) with `0xFFFF`, without clearing the pending chip-use request in `AIData+0x44`.
   - GBA: `0x0801709A` (`BRBE`/`BRBP`), `0x08017092` (`BRKE`/`BRKP`).
   - DS: `0x0208FE98` (`A5TJ`), `0x02090190` (`A5TE`), `0x0208C868` (`A5TP`) — instruction-for-instruction identical to GBA.
2. Player chip-use dispatch (`0x0800FF48` in `BRBE`; `0x02006EC0` `A5TJ`, `0x02006F10` `A5TE`, `0x02006F30` `A5TP`) passes `0xFFFF` directly to `getChip` without rejecting `0xFFFF`.

## Per-Version Out-of-Bounds Record (`chip 0xFFFF`)

### GBA (`getChip`: `base + id * 0x2C`, no mask)

| ROM Code | `getChip` | Chip Table Base | `0xFFFF` Addr | `+0x09` Flags | `+0x0B` Action | Verified Behavior |
|---|---|---|---|---|---|---|
| `BRBJ` (JP Blues) | `0x0801DECC` | `0x0801E1D0` | `0x082DE1A4` | `0x00` | `0x00` | No-op |
| `BRKJ` (JP Colonel) | `0x0801DEC8` | `0x0801E1CC` | `0x082DE1A0` | `0x00` | `0x00` | No-op |
| `BRBE` / `BRBP` (US/EU ProtoMan) | `0x0801DF10` | `0x0801E214` | `0x082DE1E8` | `0x00` | `0x30` | Runs action `0x30` (dark-survival shade / auto-battle) |
| `BRKE` / `BRKP` (US/EU Colonel) | `0x0801DF0C` | `0x0801E210` | `0x082DE1E4` | `0x00` | `0x33` | Runs action `0x33` (`0x080122C0`, soul-break routine; desyncs vs ProtoMan) |

Note: `BRBP` vs `BRBE` and `BRKP` vs `BRKE` have zero byte differences across the battle core (`0x08000100..0x0803081F`), battle action tables/handlers (`0x08040000..0x08134F4B`), and `0x082DE1E4..0x082DE214`.

### Nintendo DS (`getChip`: `base + (id & 0x1FF) * 0x28`)

In all three DS versions, `getChip` masks the chip ID with `& 0x1FF`, mapping `0xFFFF` to `0x01FF` (`511`), which is still past the 424-entry (`0x1A8`) chip table (`base + 0x4FD8`):

| ROM Code | `getChip` | Chip Table Base | `0x01FF` Addr | `+0x09` Flags | `+0x0B` Action | Verified Behavior |
|---|---|---|---|---|---|---|
| `A5TJ` (JP DS) | `0x0200A3C4` | `0x0203E7C0` | `0x02043798` | `0xF0` (Dark bit `0x20`) | `0xFC` | If Dark Chip use is disallowed (non-MegaMan team navi, or NetBattle Light MegaMan with karma >= 470), rejected as dud (`0x1A` sub `3`). Otherwise logs Dark Chip use (breaking Soul if active) and indexes action table `0x020E452C` at `0xFC` -> invalid pointer `0x00201810` (crash). |
| `A5TE` (US DS) | `0x0200A460` | `0x0203E9E8` | `0x020439C0` | `0xF0` (Dark bit `0x20`) | `0xFC` | Same as `A5TJ`; action table `0x020E5C08` at `0xFC` -> invalid pointer `0x00201810` (crash). |
| `A5TP` (EU DS) | `0x0200A48C` | `0x022236A0` (Overlays 435–439, 5 languages, end `0x02227900`) | `0x02228678` | dynamic RAM | dynamic RAM | Reads `0xD78` bytes past the highest overlay end (`0x02227900`), into the NDS Main RAM heap; outcome depends on live heap contents. Scanning the EU MegaMan action table (`0x020DFBA4`, `0x10..0xFF`) and instant-effect table (`0x0203EEEC`, `0x00..0xFF`) yields zero direct pointers into non-overlay writable RAM (BSS `0x02155E38..0x021C4200`, Heap >= `0x02227900`, DTCM `0x027C0000..0x027C4000`). |
