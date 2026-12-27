# EXE4.5 (BR4J): Netbattle Stages & Random Stage Pool

Verified on `BR4J` (`exe45.gba`) against `B4WJ` (`exe4.gba`) and `B4WE` (`bn4.gba`) on 2026-12-20.

## 1. Tables & Functions

| Address (`BR4J`) | EXE4 (`B4WE` / `B4WJ`) | Kind | Description |
| --- | --- | --- | --- |
| `0x0800AC80` | `0x0800A424` / `0x0800A3F0` | table | Panel layout table (148 entries × 12 bytes). The decoder reads the pointer at `0x08009A48`. |
| `0x080C7598` | `0x080FC138` / `0x080FC00C` | table | `gLaunchRecords`: 100 battle settings records × 12 bytes (records `0..95` are link battle stages; `96..99` are special/practice records). |
| `0x08008192` | — | fn | `GetLaunchRecord(r0=id) -> ptr`: returns `0x080C7598 + id * 12`. |
| `0x0803C8A8` | `0x0803AA6C` | fn | `PickLinkStageAndBg(r0=pool_idx) -> (r0=stage_id, r1=bg_id)`: rolls random stage record and background ID. |
| `0x0803C8E0` | `0x0803AA98` | table | Link stage pool counts: `[0x44, 0x60]` (68 for single battle, 96 for triple battle). Only 2 u32 entries (immediately followed by `0x0803C8E8`, unlike EXE4's 3-entry `[0x44, 0x60, 0x60]`). |
| `0x0803C8E8` | `0x0803AAA4` | table | Link battle random background IDs (24 bytes): `[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14, 15, 16, 18, 19, 20, 21, 22, 24, 25, 26]` (byte-identical to EXE4). |
| `0x0800837C` | `0x08007D68` | fn | `InitLinkBattleStages`: when round index `[[r10+0x18]+0x1A] == 0`, selects pool index from `GetBattleType()` (`0` if `<= 0x47`, `1` if `0x48..0x49`, `2` if `0x4A`) and calls `PickLinkStageAndBg` 4 times, storing `(stage_id, bg_id)` pairs to `0x02033540`. |
| `0x080083B2` | — | fn | `LoadLinkBattleStage`: reads `(stage_id, bg_id)` for the current round from `0x02033540`, writes `bg_id` to `[r10+0x40]+0x0F`, and fetches the launch record via `GetLaunchRecord`. |

## 2. Differences vs EXE4

### 2.1 Panel layout table (`0x0800AC80`)

Verified 2026-12-27 on BR4J, B4WJ and B4WE. All 148 entries (`0..147`, 12 bytes each) are byte-identical across the three builds. On BR4J the table spans `0x0800AC80..0x0800B36F`, followed by Thumb code at `0x0800B370`. Link battles use layout IDs up to `0x84`.

`InitPanelGrid` calls `LoadPanelLayout` at `0x080099B6`. The latter multiplies the layout ID by 12 at `0x08009A20..0x08009A22`. Each of three rows occupies a little-endian word. The loop at `0x08009A2A..0x08009A44` extracts six panel types per row, low nibble first, skipping the high byte. For zero-based column x and row y the panel is `(row_word[y] >> (4*x)) & 15`. The destination starts at `0x02038810` with a cell stride of `0x20` and row stride of `0x100`.

All 96 link battle records (`0..95`) reference the exact same panel layout ID (`+1`) as in EXE4.

### 2.2 Link battle music (`+3`)

All 100 records in `0x080C7598` set byte `+3` (music track ID) to `0x62` (98) instead of EXE4's `0x14` (20). All other header bytes (`+0..+2`, `+4..+7`) in records `0..95` are identical to EXE4.

### 2.3 Flag stages (`76..87`) excluded by `PickLinkStageAndBg` (`0x0803C8A8`)

Records `76..87` (`0x4C..0x57`, all 12 flag stages with actor kind `7`) still exist in `0x080C7598` with identical actor lists to EXE4, **but `PickLinkStageAndBg` explicitly remaps them out of the pool**:

```asm
0x0803C8B6: swi  #0x06       ; r1 = rand() % count (0x44 or 0x60)
0x0803C8B8: cmp  r1, #0x4C   ; 76
0x0803C8BA: blt  0x0803C8C2
0x0803C8BC: cmp  r1, #0x58   ; 88
0x0803C8BE: bge  0x0803C8C2
0x0803C8C0: sub  r1, #0x4C   ; remap 76..87 -> 0..11
```

- In single battles (`count = 0x44 = 68`), `r1` is always `< 76`, so the remap never triggers.
- In triple battles (`count = 0x60 = 96`), records `76..87` can **never** be picked; rolls `76..87` instead map to records `0..11`, doubling the selection weight of records `0..11` (each 2/96 instead of 1/96).

### 2.4 Actor list differences in `0x080C7598` (12 of 96 records)

1. **Wind stages (`88..95`, all 8 records) — wind effects removed**:
   - In EXE4, records `88..95` spawn two wind effects (actor kind `6`: `(0, 0, 0, 6)` and `(0, 1, 0, 6)`).
   - In EXE4.5, **both wind entries are removed** from all 8 records; only the two Navis remain. Zero link battle records spawn actor kind `6`.
2. **Boulder stages (`26..27`, 2 of 10 boulder records) — boulders removed**:
   - In EXE4, records `26` and `27` (panel layout `0x25`) spawn two boulders (`(0, 2, 3, 3)` and `(0, 5, 1, 3)`).
   - In EXE4.5, **both boulders are removed**; only the two Navis remain. The other 8 boulder records (`20, 21, 24, 25, 28, 29, 30, 31`) retain their boulders unchanged.
3. **Gear stages (`33` and `35`) — gear spawn order swapped**:
   - In EXE4, records `33` (layout `0x30`) and `35` (layout `0x31`) list gears as `(25, 4, 2, 5)` then `(25, 3, 2, 5)`.
   - In EXE4.5, they list `(25, 3, 2, 5)` then `(25, 4, 2, 5)`, matching the order in records `32` and `34`.

### 2.5 Background pool (`0x0803C8E8`)

The 24-entry random background table is byte-identical to EXE4 (`0..9, 11..16, 18..22, 24..26`), and as documented in `notes/battle-backgrounds.md`, IDs `0..26` have identical graphics to EXE4. The 8 new EXE4.5-only backgrounds (IDs `27..34`) are not in the link battle random background table.
