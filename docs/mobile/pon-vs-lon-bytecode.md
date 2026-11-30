# PoN vs LoN Bytecode Differences & Battle Mechanics

Verified by static bytecode analysis of preserved `PoN.jar` (JP/EN) and `LoN.jar` (JP/EN) class files.

---

## 1. High-Level Class & Scale Differences

| Area | Phantom of Network (`PoN`) | Legend of Network (`LoN`) |
| :--- | :--- | :--- |
| **Total `.class` files** | `14` (includes `app/Mail`) | `13` (`app/Mail` removed) |
| **Save/Load signatures** | `CpCanvas.Load(I)V` / `Save(I)V` | `CpCanvas.Load(I)I` / `Save(I)I` |
| **Cloud save size** | `1,748` bytes | `2,192` bytes |
| **Chip count (`TIP_SUU`)** | `213` | `271` (Standard 164 / Mega 56 / Giga 6 / PA 35) |
| **Attack/Action count (`WAZA_MAX`)** | `265` | `367` |
| **NaviCust skills (`SKILL_SUU`)** | `29` | `31` |
| **Character sprite draw** | `Rock.Draw(I)V` → `Ani(IIIIIIII)I` (flip arg = `a7`) | `Rock.Draw(I)V` → `CpCanvas.DrawAni(IIIIII)I` (flip arg = `a4`, default `1`) |
| **Panel change signature** | `BtPanel.Henka(II)V` | `BtPanel.Henka(II)I` (returns `int`) |
| **Obstacle (`app/Okimono`)** | Basic obstacle fields | Adds `Draw` / `Hit` / `Check`; new `Okimono.syu` types `{2, 3, 4, 6, 7, 8, 12, 13}` |
| **Style / Form system** | `Edit.r_zoku` | **Trance (`Arm`)** (`Rock.Action2`, `ArmDraw`, `SetArm`) |
| **New combat fields (LoN)** | — | `wana_flg2`, `Attack.mahi_flg`, `tuika_waza1/2`, `Ene.copy` / `Ene.copy_id`, SP chip `dell_time` scaling in `Tip.PowSet` |
| **JP vs EN delta** | JP and EN closely aligned | `LoN EN` adds `CpCanvas.bas_max_flg`, `Attack.powBasMax`, and dynamic `imgMap2`/`bg_*` backgrounds (`RGB(186, 0, 255)` chroma key) |

---

## 2. Field Layout Incompatibility Warning (`PoN` → `LoN`)

Never reuse hardcoded field indices from PoN when inspecting or patching LoN:
- **`app/Attack`**: 26 of 51 fields shift offsets between PoN and LoN (e.g., PoN `att_ata[47]` goes out of bounds on LoN).
- **`app/Ene`**: Field table reordered.
- **`app/Tip`**: `Tip.name` moves from field index `9` → `14`.
- **`app/Folder`**: `regu_flg` / `regu_id` move from `7, 8` → `5, 6`.
- Roughly 15–16 static fields and 3 methods present in PoN do not exist in LoN.

---

## 3. LoN Trance (`Arm`) System — Exact Frame Timeline

Verified directly from `LoN.jar` `CpCanvas.BattleMain` & Custom OK bytecode:

### 3.1 Custom Screen OK Check
- If `Rock.zoku != 0`, decrement `Rock.arm_cnt`; when it reaches `0`, set `CpCanvas.arm_cnt = 100` (triggers revert-to-normal cutscene).
- If `CpCanvas.arm_chip != 0` (player sacrificed a chip while `arm_mode != 0`), compute `CpCanvas.set_arm = Tip[arm_chip].field[4] - 1` (`0..5`) and set `CpCanvas.arm_cnt = 1`.

### 3.2 Trance Activation Cutscene (`CpCanvas.arm_cnt = 1..55`)
- **Letterbox bars**: Top `y = 0..40` and bottom `y = 200..240` black bars; calls `Ann` during frames `10..15` and `51..55`.
- **Frames `21..39`**: Selects form animation ID from `{217, 196, 191, 202, 212, 207}[set_arm]` and converges left/right sprites via `DrawAni` at `(pos_x * 40 ± (40 - arm_cnt) * 3, pos_y * 24 + 105)`.
- **Frames `40..47`**: Full-screen `240x240` white flash.
- **Frame `44` (commit frame)**:
  - Plays SFX `Audio(1, 21)`.
  - Calls `Rock.SetArm(set_arm)`: sets `PalSet(0, set_arm + 1)`, `Rock.zoku = set_arm + 1`, `Rock.arm_cnt = min(5, 3 + skill_kouka[24])`; if `zoku == 1`, sets `max_sel = min(8, tmp_max_sel + 1)`.
  - Calls `Rock.TipNext()` to consume the sacrificed chip and clears `arm_chip = 0`.
- **Frame `55`**: Sets `arm_cnt = 0` (cutscene ends).

### 3.3 Trance Revert Cutscene (`CpCanvas.arm_cnt = 100..120`)
- **Frames `106..114`**: White flash.
- **Frame `114`**: Calls `Rock.SetArm(-1)`, `Rock.TipNext()`, clears `arm_chip = 0`.
- **Frame `120`**: Cutscene ends.

---

## 4. LoN SP Navi Chip Scaling
- `Tip.PowSet` scales SP Navi chip attack power using each Navi's recorded deletion time (`dell_time`) stored in the save file.
