# EXE1 NetBattle starting positions and rock lists

Verified 2026-12-12 in AREE and AREJ, revision 0. The coordinates, rock order, variant IDs, HP parameters and lifetimes agree in the two releases.

The host sends the arena index from `gBattleState+0x0D` in the initial link packet. See [battle flow](../rom-map.md#battle-flow-state-machine--netbattle-sio-rules) for selection. The same index selects both tables.

| Entry | AREE | AREJ |
| --- | --- | --- |
| SpawnBattleSide | `0800504C` | `0800503C` |
| 12 rows of four bytes, left x/y then right x/y | `080050F4` | `080050E4` |
| 12 pointers to lists of Atk25 spawns | `08005128` | `08005118` |
| Atk25 variant table, 8 bytes per row | `080735BC` | `08073318` |
| Atk25 variant 4 and 5 records | `080735DC`, `080735E4` | `08073338`, `08073340` |
| Atk25 update | `080735F4` | `08073350` |
| Arena spawn helper | `080738B8` | `08073614` |

Read each list in order. Each record is four bytes `x, y, variant, HP`. An x of `0xFF` ends the list. In the US loop at `080050A6..080050E2`, the final byte is a literal HP count unless zero, which expands to **500 HP**. The spawn uses Null and 200 damage. The table below uses one-based (column, row) coordinates. **B** means variant 4 (1 HP) and **H** means variant 5 (500 HP).

| Index | Left | Right | Rocks in spawn order |
| ---: | --- | --- | --- |
| 0 | (1,2) | (6,2) | B(3,2) B(4,2) H(4,1) H(3,3) |
| 1 | (1,2) | (6,2) | B(4,2) B(3,2) H(3,1) H(4,3) |
| 2 | (2,2) | (5,2) | H(3,2) H(4,2) |
| 3 | (2,2) | (5,2) | H(4,2) H(3,2) |
| 4 | (2,3) | (5,1) | B(3,2) B(4,2) H(2,2) H(5,2) |
| 5 | (2,3) | (5,1) | B(4,2) B(3,2) H(5,2) H(2,2) |
| 6 | (1,2) | (6,2) | H(2,2) H(5,2) |
| 7 | (1,2) | (6,2) | H(5,2) H(2,2) |
| 8 | (2,3) | (5,1) | H(2,1) H(5,3) |
| 9 | (2,1) | (5,3) | H(5,1) H(2,3) |
| 10 | (2,2) | (5,2) | B(3,1) B(4,2) H(4,1) H(3,2) |
| 11 | (2,2) | (5,2) | B(4,1) B(3,2) H(3,1) H(4,2) |

Both variants use sprite `0x8B`. Animation 0 plays for 13 frames before the idle animation (4 for B, 6 for H). Both rows specify a lifetime of `0x1770` (6000 active updates). The entry sound is 147. Breakage plays sound 149 and emits two Eff17 pieces. Atk25 also handles chip cubes, which have their own variant records and shorter lifetimes.

## Eff17 Shatter Debris Sprite & Palette Table

`Eff17_CubeShatter` (`AREE 0x0807E41A`) reads a 2-byte `{sprite_id, palette}` pair indexed by `Atk25` variant `obj[+0x04]` from `AREE 0x0807E40C` (and `B6XJ OV9 0x021D0400`):

| Variant | Object | `AREE` `(sprite, pal)` | `B6XJ` `(sprite, pal)` |
| ---: | :--- | :---: | :---: |
| `1` | `RockCube` | `(0x8B, 0)` | `(0x98, 0)` |
| `2` | `IceCube` | `(0x89, 0)` | `(0x96, 0)` |
| `3` | Variant 3 | `(0x8B, 2)` | `(0x98, 2)` |
| `4` | Arena Earth Block (`1` HP) | `(0x8B, 3)` | `(0x98, 3)` |
| `5` | Arena Steel Block (`500` HP) | `(0x8B, 4)` | `(0x98, 4)` |
| `6` | Variant 6 | `(0x89, 0)` | `(0x96, 0)` |

## Battle Banner OAM Coordinates

`AREE 0x08017B80..0x08017BFC` emits double-size `32x16` affine OAM blocks (`attr0` wide + affine double-size, so unscaled top-left is `(OAM_X + 16, OAM_Y + 8)`):
- Normal banners (`BATTLE START!`, `ENEMY DELETED!`, `MEGAMAN DELETED!`): `0x80284338`, `0x80484338`, `0x80684338`, `0x80884338` (`OAM_X = 0x28`, `OAM_Y = 0x38` -> unscaled `(56, 64)` = `(0x38, 0x40)`).
- `ADVANCE!` (slot 3, `0x08017BDA..0x08017BFC`): `0x80044310`, `0x80244310`, `0x80444310` (`OAM_X = 0x04`, `OAM_Y = 0x10` -> unscaled `(20, 24)`).

### NetBattle waiting label

Verified on AREE and AREJ on 2026-12-17. The banner update table at `0x08017918` / `0x0801788C` dispatches IDs `0x0D` (BUSY) and `0x0E` (OK) to `0x08017D18` / `0x08017C8C`. The graphics descriptors at `0x08017A6C` and `0x08017A7C` (AREJ `0x080179E0` and `0x080179F0`) both target OBJ VRAM `0x06016800`.

`Banner_DrawLinkStatus` at `0x08017D58` / `0x08017CCC` queues two ordinary 32×16 objects. The literal pool at `0x08017DFC` / `0x08017D70` holds the OAM words `0x80944040`, `0xA340` and `0x80B44040`, `0xA348`. Their top-left corners are **(148, 64)** and **(180, 64)**. Both regions center the 64×16 strip at **(180, 72)**. There is no affine padding. For ID `0x0D` the routine increments the byte at slot offset 6, masks it with `0x1F`, and skips drawing for values 20 through 31. ID `0x0E` bypasses this blink test.
