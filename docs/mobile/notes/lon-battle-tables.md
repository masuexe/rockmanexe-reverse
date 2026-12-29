# LoN JP chip, attack and trajectory tables

Verified 2026-12-29 against the [Japanese 1.00.01 JAR](../symbols/lon_jp_symbols.toml)
and its ScratchPad. The [resource directory](../formats-and-protocol.md)
starts after the optional SDK header. Indices below are zero-based. Multibyte
words are big-endian. Method offsets refer to JVM bytecode.

| Entry | Encoding | Rows × bytes | Reader |
| --- | --- | --- | --- |
| 20 | Raw | 41 × 12 | `CpCanvas.PASet` |
| 21 | Raw | 586 × 2 | `CpCanvas.TipSet` reads 293 four-byte groups |
| 22 | ZIP | 270 × 16 | `CpCanvas.SetUp` +928, `Tip.init` +322 |
| 23 | ZIP | 271 × 12 | `CpCanvas.SetUp` +922, `Tip.init` |
| 24 | ZIP | 367 × 8 | `CpCanvas.SetUp` +467, `Waza.<init>` |
| 25 | ZIP | 325 × 12 | `CpCanvas.SetUp` +531, `Attack.KouSet` +0…286 |
| 39 | ZIP | 185 × 8 | `CpCanvas.SetUp` +762, `Attack.KouSet` +336 onward |

## Folder chips and advances

Entry 21 opens with the two busters (IDs 0 and 1, code 100) and ends with
one zero pair. The intervening 583 distinct ID/code pairs cover 226 chips.
Codes 1–26 spell A–Z and 100 means star. Internal IDs 2–165 are Standard,
166–221 Mega and 222–227 Giga. **Counting class 3 alone overcounts Giga**.
IDs 228–230 also have class 3 but are [GigaCannon advances](cannon-chip-data.md)
with no folder codes.

Entry 20 stores ingredient IDs in word 0 and codes in word 1. Unpack the
low byte first in each word. There are 39 three-chip recipes with a zero
fourth pair and two four-chip recipes, both yielding ID 262. Word 2 is a
full result ID. The 41 recipes produce 35 distinct results (228–262).
Each ingredient pair occurs in entry 21. The final eight stat records
(263–270) are outside both sets. ID 270 has no corresponding name record.

## Bit fields

Each row restarts at word 0. Ranges are inclusive, with bit 0 least significant.
Field names follow the JP classes. The power in entry 23 is the base value
before [SP scaling](../pon-vs-lon-bytecode.md).

| Table | Word | Bits and field |
| --- | --- | --- |
| Tip | 0 | 0–7 icon, 8–15 sp_id, 16–23 sp_up |
| Tip | 1 | 0–2 tip_class, 3–5 syu, 6–13 aiu, 14–23 pow, 24–27 zoku |
| Tip | 2 | 0–2 rea, 3–10 setu_id, 11–17 regu_you, 18–26 waza_id |
| Waza | 0 | 0–8 move_id, 9–17 eff_id, 18–26 hit_id |
| Waza | 1 | 0–4 wait_cnt, 5–6 yokoku, 7–8 noke_pt, 9 kan, 10 ana, 11 bure, 12–20 waza_kou |
| waza_kouka | 0 | 0–4, 5–9, 10–14, 15–18, 19–20 → param[0…4] |
| waza_kouka | 1 | 0–7, 8–15, 16–21 → param[5…7] |
| waza_kouka | 2 | 0–8, 9–14, 15–21, 22–30 → param[8…11] |
| waza_kidou | 0 | 0–5 kidou_x_sp, 6–11 kidou_y_sp, 12–20 tuika_waza1, 21–29 tuika_waza2 |
| waza_kidou | 1 | 0–1 ata_hit, 3–11 kidou_param1, 12–20 kidou_param2 |

`Waza.<init>` +221…231 sets `stop_time = (word1 >> 21) & 0x2ff`.
The mask skips bit 29. Entry 39 word 1 skips bit 2. Use
`Tip.waza_id` to index entry 24, `Waza.waza_kou` to index entry 25,
and the resulting `param[8]` to index entry 39.
The busters select attacks 212 and 213. Both use pattern 185.

## Reproducing the numeric check

Call the original `Tip.init` with a sequential stats stream and an empty
name stream, then construct each `Waza` with the sequential attack stream.
For `Attack.KouSet`, supply the two flattened word arrays on a minimal
`CpCanvas`. Override `PosSet` and `HitSet` with empty methods to isolate
unpacking. Sweep `hit_kou` from 0 through 324. To include unused trajectory
rows, use pattern 0 and select each trajectory ID in its third word.
All 12,755 numeric values matched the fields above (271 × 13 including the
Tip index, 367 × 11, 325 × 12, 185 × 7). This check excludes collision,
movement, damage, and PA selection rules. See [action timing](shot-chip-timings.md)
for separate checks of selected shots.
