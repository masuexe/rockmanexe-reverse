# EXEGP (A89J / A89E): 64×56 Battle Chip & Navi Card Art Table (`0x08334380`)

Verified 2026-12-30 against `A89J` (JP) and `A89E` (US).

The 174-record table at `0x08334380` (`A89J`) / `0x0832B6C0` (`A89E`) — previously catalogued as `gChipEffectTable` in [chip-effect-table.md](chip-effect-table.md) — is the **64×56 4bpp chip and Navi card artwork descriptor table**.

## 1. Chip Record Links (`0x082A1AE0` / `0x0822740C`)

Each 16-byte entry in the 249-record chip data table selects its card artwork and color variant via its final two bytes:

| Field | Width | Range | Meaning |
| --- | --- | --- | --- |
| `+0x0E` | `u8` | `0..173` | Card art descriptor index into `0x08334380` (`A89J`) / `0x0832B6C0` (`A89E`) |
| `+0x0F` | `u8` | `0..9` | 16-color palette variant index (`pal_idx * 0x20` bytes into the descriptor's palette run) |

Multiple tiers/color variants of the same artwork share a single `0x700`-byte tile block and differ only by `+0x0F` (for example, `cid 239..248` NormalNavi variants all reference `art_id = 173` with `pal_idx = 0..9` across a `0x140`-byte / 10-palette run).

## 2. Descriptor Layout (20 bytes per record)

For descriptor `i` at `entry_addr = table_base + i * 20` (`i = 0..173`):

| Offset | Type | Value / Meaning |
| --- | --- | --- |
| `+0x00` | `u32` | **Self-relative** tile offset: `tiles_addr = entry_addr + u32[+0x00]` |
| `+0x04` | `u32` | Tile byte length: always `0x700` (`8 × 7` tiles × 32 B = `64 × 56` pixels, 4bpp GBA tiled) |
| `+0x08` | `u16` | Width in pixels (`0x0040` = 64) |
| `+0x0A` | `u16` | Palette stride in bytes (`0x0020` = 32 B = 16 BGR555 entries) |
| `+0x0C` | `u32` | **Self-relative** palette base offset: `pal_base = (entry_addr + 0x0C) + u32[+0x0C]` |
| `+0x10` | `u32` | Total palette block size in bytes (`N × 0x20`, where `N` is 1, 2, 3, 5, 6, or 10) |

> **Self-relative offset note**: Earlier notes treated `+0x00` as relative to the table base (`0x08334380`), which happens to coincide only for record 0 (`0x08334380 + 0xD98 = 0x08335118`). For every record `i`, both `+0x00` and `+0x0C` are relative to **their own field address** (`entry_addr` and `entry_addr + 0x0C`), which explains why `u32[+0x0C] - u32[+0x00] == 0x6F4` (`0x700 - 0x0C`) on every single entry.

### Example Verification (`cid = 1`, Cannon, `A89J`)

- Chip record at `0x082A1AF0`: `art_id = 1`, `pal_idx = 0`.
- Descriptor 1 at `entry_addr = 0x08334394`:
  - `u32[+0x00] = 0x000014A4` → `tiles_addr = 0x08334394 + 0x14A4 = 0x08335838` (`0x700` bytes; byte-identical to EXE2/EXE3 Cannon 4bpp tiles).
  - `u32[+0x0C] = 0x00001B98` → `pal_addr = (0x08334394 + 0x0C) + 0x1B98 + 0 * 0x20 = 0x08335F38` (32 bytes BGR555; identical RGB555 values to EXE2/EXE3 Cannon palette).

## 3. Coverage & Reuse vs EXE1–EXE3

Across all 243 active library entries (`cid 1..190` Battle Chips, `191..194` Lotto Data Chips, `200..248` Navi Chips):
- Every entry resolves cleanly within ROM bounds with `tiles_size == 0x700` and `pal_idx < pal_block_size // 0x20`.
- **220 / 243** decoded 64×56 indexed-16 images are byte-identical (pixel + BGR555 palette) to existing EXE1–EXE3 GBA chip card art.
- **23 / 243** are unique to EXEGP: `cid 114` (MetGuard palette variant), `191..194` (DataChip 1–4), `200` (MegaMan), `204` (TurboMan), `205` (Ring), `234..238` (HubStyle & 4 Styles), and `239..248` (NormalNavi / elemental Navi variants).
