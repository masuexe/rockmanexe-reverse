# EXE2 Program Advance (PA) Engine & Complete 32-PA Recipe Table

Verified across both `AE2E` (US) and `AE2J` (JP) — all 61 recipe rows (covering all 32 Program Advances, chip IDs `272..=303`) are **100% identical** between US and JP.

## 1. PA Detection Engine & `*` Wildcard Rules

### Scan Order & Single-PA Limit (`ProgramAdvanceCheck` `0x0800BB78` US / `0x0800BA30` JP)

1. Triggered when confirming `OK` in the Custom Screen (`0x0800AE38`) if `selected_count >= 3` (`3..=5`).
2. Scans window length `L` from **`selected_count` down to `3`** (`5` → `4` → `3`), and within each length scans start index `start = 0 .. selected_count - L` (left-to-right).
3. Stops at the **first matching recipe** (`0x0800BBB6`), compacts the `L` consumed chips into the single PA chip (`0x0800C408`), and leaves any remaining non-PA chips (`selected_count - L`) intact before/after it (including `Atk+` / `Navi+` / `+40` support chips placed immediately **after** the PA, applied by `0x0800C1B0` / `0x0800C2D4` if the PA chip has `flags & 0x15` and is not `270`). **At most 1 PA can form per turn.**

### Wildcard (`*`, Code `26`) Resolution (`PrepareProgramAdvanceInput` `0x0800BC44` US / `0x0800BAFC` JP)

Before table lookup, `0x0800BC44` reads the **actual folder `(chip_id, code)`** of each selected chip into `[0x0200EF58 + 4*i]` and builds normalized `u32` match keys `(pa_code << 16) | chip_id` at `[0x0200EF6C + 4*i]`:

- **Case 1 — Consecutive-Code PAs (Zeta / Omega: all `selected_count` chips have the SAME `chip_id`)**:
  - Tracks a boolean `star_used` (`0` initially).
  - At **most ONE `*` (`26`) chip** in the selection can be resolved into a missing consecutive letter (`0..25` = `A..Z`):
    1. `i >= 2` (`X, X+1, *`): if `code[i-1] < 25` and `code[i-2] == code[i-1] - 1`, resolves `*` → `code[i-2] + 2` (`star_used = 1`).
    2. `0 < i < N-1` (`X, *, X+2`): else if `code[i-1] < 25` and `code[i+1] == code[i-1] + 2`, resolves `*` → `code[i+1] - 1` (`star_used = 1`).
    3. `i < N-2` (`*, X+1, X+2`): else if `code[i+2] >= 2` and `code[i+1] == code[i+2] - 1`, resolves `*` → `code[i+1] - 1` (`star_used = 1`).
  - Any **second `*` chip** sees `star_used == 1` (`0x0800BCBC`) and remains `26 ('*')`, **failing** all Zeta/Omega recipes (e.g., `A + * + C` and `A + B + * + D + E` **succeed**; `* + * + C` and `A + * + *` **fail**).
  - *(Edge case: if `4` or `5` selected chips are not all the same `chip_id`, e.g. `3× Cannon A/B/C + 1× Atk+10 *`, `has_different_chip_ids` becomes `1`, jumping to Case 2 and overwriting all codes with `*` — meaning **Zeta 3-chip PAs cannot form when a different-ID 4th/5th chip is selected in the same turn**.)*
- **Case 2 — Multi-Chip ID PAs (at least two selected chips have DIFFERENT `chip_id`s, `0x0800BD36`)**:
  - Overwrites **every** selected chip's `pa_code` to `26` (`0x001A`, `*`).
  - Because the Custom Screen already guaranteed all selected chips share a compatible letter code or `*`, **Multi-Chip PAs work with ANY shared letter code AND with ANY number of `*` wildcards (1, 2, or all 3 `*`)**.

---

## 2. Binary Table Layout (`AE2E` & `AE2J`)

Pointer array `u32[3]` indexed by `len - 3`:

| Table | `AE2E` (US) | `AE2J` (JP) | Entry Stride | Entry Count | Layout |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`ProgramAdvanceTablePtrs`** | `0x0800BC38` | `0x0800BAF0` | `4` B × 3 | `3` | `[Table3, Table4, Table5]` |
| **`ProgramAdvanceTable3` (`L=3`)** | `0x0800BD50` | `0x0800BC08` | `0x10` B | `53` (+ `0xFF`) | `{u8 stride=0x10, u8 len=3, u16 pa_chip_id, struct {u16 id, u16 code}[3]}` |
| **`ProgramAdvanceTable4` (`L=4`)** | `0x0800C0A4` | `0x0800BF5C` | — | `0` (`FF 00 00 00`) | Empty sentinel (no 4-chip PAs in EXE2) |
| **`ProgramAdvanceTable5` (`L=5`)** | `0x0800C0A8` | `0x0800BF60` | `0x18` B | `8` (+ `0xFF`) | `{u8 stride=0x18, u8 len=5, u16 pa_chip_id, struct {u16 id, u16 code}[5]}` |

---

## 3. Complete Table of All 32 Program Advances (`IDs 272..=303`)

*(Listed by PA Library # `1..=32` / Chip ID `272..=303`, with exact ROM row addresses in `AE2E` / `AE2J`. In Multi-Chip PAs, `*` in the ROM table means any matching letter code or `*` wildcard.)*

| PA # | Chip ID | US Name | JP Name | Power | Type | Input Recipe(s) (`chip_id` Name + Codes) | `AE2E` Row Addr(s) | `AE2J` Row Addr(s) |
| :---: | :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| **1** | `272` | `Z-Canon1` | `ゼータキャノン1` | `40` (5s ∞) | 3-Consec (≤1 `*`) | `3× Cannon (1)`: `A-B-C` / `B-C-D` / `C-D-E` | `0x0800BD50..BD70` | `0x0800BC08..BC28` |
| **2** | `273` | `Z-Canon2` | `ゼータキャノン2` | `60` (5s ∞) | 3-Consec (≤1 `*`) | `3× HiCannon (2)`: `C-D-E` / `D-E-F` / `E-F-G` | `0x0800BD80..BDA0` | `0x0800BC38..BC58` |
| **3** | `274` | `Z-Canon3` | `ゼータキャノン3` | `80` (5s ∞) | 3-Consec (≤1 `*`) | `3× M-Cannon (3)`: `E-F-G` / `F-G-H` / `G-H-I` | `0x0800BDB0..BDD0` | `0x0800BC68..BC88` |
| **4** | `275` | `H-Burst` | `ハイパーバースト` | `100` | 3-Consec (≤1 `*`) | `3× Spreader (7)`: `M-N-O` / `N-O-P` / `O-P-Q` | `0x0800BDE0..BE00` | `0x0800BC98..BCB8` |
| **5** | `276` | `Z-Ball` | `ゼータホウガン` | `300` (5s ∞) | 3-Consec (≤1 `*`) | `3× CannBall (52)`: `O-P-Q` / `P-Q-R` / `Q-R-S` | `0x0800BE10..BE30` | `0x0800BCC8..BCE8` |
| **6** | `277` | `Z-Raton1` | `ゼータラットン1` | `70` (5s ∞) | 3-Consec (≤1 `*`) | `3× Ratton1 (57)`: `H-I-J` / `I-J-K` / `J-K-L` | `0x0800BE40..BE60` | `0x0800BCF8..BD18` |
| **7** | `278` | `Z-Raton2` | `ゼータラットン2` | `80` (5s ∞) | 3-Consec (≤1 `*`) | `3× Ratton2 (58)`: `J-K-L` / `K-L-M` / `L-M-N` | `0x0800BE70..BE90` | `0x0800BD28..BD48` |
| **8** | `279` | `Z-Raton3` | `ゼータラットン3` | `90` (5s ∞) | 3-Consec (≤1 `*`) | `3× Ratton3 (59)`: `L-M-N` / `M-N-O` / `N-O-P` | `0x0800BEA0..BEC0` | `0x0800BD58..BD78` |
| **9** | `280` | `O-Canon1` | `オメガキャノン1` | `40` (10s ∞) | 5-Consec (≤1 `*`) | `5× Cannon (1)`: `A-B-C-D-E` | `0x0800C0A8` | `0x0800BF60` |
| **10** | `281` | `O-Canon2` | `オメガキャノン2` | `60` (10s ∞) | 5-Consec (≤1 `*`) | `5× HiCannon (2)`: `C-D-E-F-G` | `0x0800C0C0` | `0x0800BF78` |
| **11** | `282` | `O-Canon3` | `オメガキャノン3` | `80` (10s ∞) | 5-Consec (≤1 `*`) | `5× M-Cannon (3)`: `E-F-G-H-I` | `0x0800C0D8` | `0x0800BF90` |
| **12** | `283` | `M-Burst` | `メガデスバースト` | `100` | 5-Consec (≤1 `*`) | `5× Spreader (7)`: `M-N-O-P-Q` | `0x0800C0F0` | `0x0800BFA8` |
| **13** | `284` | `O-Ball` | `オメガホウガン` | `300` (10s ∞) | 5-Consec (≤1 `*`) | `5× CannBall (52)`: `O-P-Q-R-S` | `0x0800C108` | `0x0800BFC0` |
| **14** | `285` | `O-Raton1` | `オメガラットン1` | `70` (10s ∞) | 5-Consec (≤1 `*`) | `5× Ratton1 (57)`: `H-I-J-K-L` | `0x0800C120` | `0x0800BFD8` |
| **15** | `286` | `O-Raton2` | `オメガラットン2` | `80` (10s ∞) | 5-Consec (≤1 `*`) | `5× Ratton2 (58)`: `J-K-L-M-N` | `0x0800C138` | `0x0800BFF0` |
| **16** | `287` | `O-Raton3` | `オメガラットン3` | `90` (10s ∞) | 5-Consec (≤1 `*`) | `5× Ratton3 (59)`: `L-M-N-O-P` | `0x0800C150` | `0x0800C008` |
| **17** | `288` | `Arrows` | `ストリームアロー` | `100` (×10) | 3-Multi (any `*`) | `DoubNdl (53)` + `TripNdl (54)` + `QuadNdl (55)` | `0x0800BED0` | `0x0800BD88` |
| **18** | `289` | `UltraBmb` | `グレイテストボム` | `400` | 3-Multi (any `*`) | `LilBomb (17)` + `CrosBomb (18)` + `BigBomb (19)` | `0x0800BEE0` | `0x0800BD98` |
| **19** | `290` | `LifeSrd1` | `ドリームソード1` | `400` | 3-Multi (any `*`) | `Sword (23)` + `WideSwrd (24)` + `LongSwrd (25)` | `0x0800BEF0` | `0x0800BDA8` |
| **20** | `291` | `LifeSrd2` | `ドリームソード2` | `500` | 3-Multi (any `*`) | `FireSwrd (26)` + `AquaSwrd (27)` + `ElecSwrd (28)` | `0x0800BF00` | `0x0800BDB8` |
| **21** | `292` | `LifeSrd3` | `ドリームソード3` | `600` | 3-Multi (any `*`) | `FireBlde (29)` + `AquaBlde (30)` + `ElecBlde (31)` | `0x0800BF10` | `0x0800BDC8` |
| **22** | `293` | `Punch` | `マシンガンパンチ` | `80` (×8) | 3-Multi (any `*`) | `GutPunch (45)` + `ColdPnch (46)` + `DashAtk (50)` | `0x0800BF20` | `0x0800BDD8` |
| **23** | `294` | `Curse` | `カースアンガー` | `500` | 3-Multi (any `*`) | `CrsShld1 (85)` + `CrsShld2 (86)` + `CrsShld3 (87)` | `0x0800C090` | `0x0800BF48` |
| **24** | `295` | `TimeBom+` | `ギガカウントボム` | `500` | 3-Multi (any `*`) | `TimeBom1 (88)` + `TimeBom2 (89)` + `TimeBom3 (90)` | `0x0800BF30` | `0x0800BDE8` |
| **25** | `296` | `HvyStamp` | `ヘビースタンプ` | `800` | 3-Multi (any `*`) | `Quake1 (42)` + `Quake2 (43)` + `Quake3 (44)` | `0x0800BF40` | `0x0800BDF8` |
| **26** | `297` | `PoisPhar` | `ポイズンファラオ` | `0` (HP drain) | 3-Multi (any `*`) | `PoisMask (107)` + `PoisFace (108)` + `Anubis (149)` | `0x0800BF50` | `0x0800BE08` |
| **27** | `298` | `Gater` | `ゲートマジック` | `100` (×9) | 3-Multi (any `*`) | `Wind (147)` + `Fan (148)` + `GateMan / V2 / V3 (236..238)` | `0x0800C060..C080` | `0x0800BF18..BF38` |
| **28** | `299` | `GtsShoot` | `ガッツシュート` | `400` | 3-Multi (any `*`) | `Guard (111)` + `DashAtk (50)` + `GutsMan / V2 / V3 (197..199)` | `0x0800BF60..BF80` | `0x0800BE18..BE38` |
| **29** | `300` | `BigHeart` | `ビッグハート` | `300` (+FullHP) | 3-Multi (any `*`) | `HolyPanl (179)` + `Recov300 (129)` + `Roll / V2 / V3 (194..196)` | `0x0800BF90..BFB0` | `0x0800BE48..BE68` |
| **30** | `301` | `BodyGrd` | `ボディガード` | `100` (×18) | 3-Multi (any `*`) | `DropDown (156)` + `AntiDmg (184)` + `ShadoMan / V2 / V3 (212..214)` | `0x0800BFC0..BFE0` | `0x0800BE78..BE98` |
| **31** | `302` | `2xHero` | `ダブルヒーロー` | `70` (×8) | 3-Multi (any `*`) | `CustSwrd (34)` + `VarSwrd (121)` + `ProtoMan / V2 / V3 (200..202)` | `0x0800BFF0..C010` | `0x0800BEA8..BEC8` |
| **32** | `303` | `Darkness` | `ダークメシア` | `3000` | 3-Multi (any `*`) | `Bass V3 (250)` + `AntiNavi (186)` + `FireGspl / AquaGspl / ElecGspl / WoodGspl (261..264)` | `0x0800C020..C050` | `0x0800BED8..BF08` |
