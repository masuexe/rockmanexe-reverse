# Cannon chip records in Phantom of Network and Legend of Network

Verified 2026-12-28 with the Japanese DoJa builds PoN 1.00.00 and LoN 1.00.01.
The library and recipe data below are independent of drop availability.
The timing trace covers the three standard chips in normal standing use only.

## Standard chips

The first two internal entries are buster attacks. Library numbers 001–003
therefore correspond to internal IDs 2–4 in both builds. All three have
`zoku = 0` and `waza_id = 0`.

| Library | Power | PoN codes | PoN MB | LoN codes | LoN MB |
|---|---:|---|---:|---|---:|
| 001 Cannon | 40 | ABC* | 8 | ABC* | 8 |
| 002 HiCannon | 80 | CDE* | 26 | LMN* | 24 |
| 003 M-Cannon | 120 | EFG* | 42 | RST* | 40 |

## Standard shot timing

Count the update that accepts the chip as tick 0. For Cannon, HiCannon and
M-Cannon in **both** Japanese builds, the shot spawns on **tick 4**, the
character returns to idle on **tick 8** and another chip can start on **tick 9**.
The action occupies eight animation ticks (0 through 7). The idle transition
occurs after the input check on tick 8. Travel and impact timing are separate.

| JVM method or data | PoN | LoN |
|---|---|---|
| `CpCanvas.SetUp` opens entry 24 / calls `Waza` constructor | 593 / 624 | 467 / 496 |
| `Waza[0]` move ID | 5 (byte 3) | 7 (first word & 511) |
| `Waza[0]` wait | 4 (byte 0 & 63) | 4 (second word & 31) |
| `CpCanvas.BattleMain` calls `Rock.Action(0)`, `Rock.Move`, `CharaDraw(1)` | 3943, 4808, 5210 | 3884, 4816, 5239 |
| `Rock.Move` tests wait / calls `Attack.Set` / writes decremented wait | 523 / 550 / 638 | 532 / 559 / 647 |
| `Rock.Draw` calls `AniSet(0)` at animation end | 112 | 114 |

To reproduce, queue two identical chips, start from idle without movement or
hit pause, call `Rock.Action(0)` once and advance `Rock.Move()` then
`Rock.Draw(1)` each update. In both builds `Rock.Action` starts the animation
at offset 90 and writes `waza_wait` at 111. The test precedes the decrement.
Traces for each of IDs 2, 3 and 4 in both games gave the same sequence.

| Tick | Observation |
|---|---|
| 0–3 | Wait starts at 4, 3, 2, 1 respectively. The pending chip stays queued. |
| 4 | Wait starts at zero. The shot is created and `waza_flg` clears to −1. |
| 5–7 | The firing animation continues. |
| 8 | Animation index 8 reaches the end marker. `joutai` changes to zero in the draw step. |
| 9 | A second `Rock.Action(0)` succeeds at the start of this update. |

The [native loop](../formats-and-protocol.md) in `CpCanvas.exe` sets local 2
to 15 at offsets 2–4. The elapsed-time check at 232–251 (PoN) or 203–222
(LoN) uses integer division, `1000 / (15 + 1) = 62` ms. This is a minimum
update interval. At that interval four ticks take 248 ms and eight take
496 ms. Device load can extend either duration. Display interpolation does
not change the counts.

## GigaCannon

Each recipe uses three copies of the corresponding chip in the order shown.
The result ID indexes the same power table as the base chip.

| Level | Power | PoN recipe | PoN result ID | LoN recipe | LoN result ID |
|---|---:|---|---:|---|---:|
| 1 | 300 | ABC | 181 | ABC | 228 |
| 2 | 400 | CDE | 182 | LMN | 229 |
| 3 | 500 | EFG | 183 | RST | 230 |

The result records select `waza_id = 0` in PoN and `98` in LoN.

## Reading the tables

Use decompressed [ScratchPad entries](../formats-and-protocol.md). All multibyte
words below are big-endian. Offsets into methods are JVM bytecode offsets.

- `app.CpCanvas.SetUp` opens entry 23 for stats and 22 for 16-byte chip names.
  The calls to `app.Tip.init` at 752 (PoN) and 970 (LoN) pass the same index
  for both streams. The stat tables contain 213 and 271 rows respectively.
- **PoN** uses 8-byte rows. Power is the unsigned halfword at +2, element
  is the upper nibble at +4, regular memory is byte +6 and attack ID is byte +7.
- **LoN** uses 12-byte rows. Let `b` and `c` be 32-bit words at +4 and +8.
  Power is `(b >> 14) & 1023`, element is `(b >> 24) & 15`, regular memory is
  `(c >> 11) & 127` and attack ID is `(c >> 18) & 511`.
  In both games `Tip.DrawRegu` displays the decoded `regu_you` value directly.
- `CpCanvas.TipSet` reads entry 21 into `tip_list` as pairs of bytes
  (internal chip ID, code). Codes 1–26 represent A–Z and 100 is the wildcard.
  The first three standard chips occupy pair indices 2–13.
- `CpCanvas.PASet` reads entry 20. Both versions unpack the first word from
  the low byte up for the ingredient IDs. For the first three recipes in PoN
  (8-byte rows), extract code `j` as `(word1 >> (5*j)) & 31` for `j = 0..2`
  and the result as `word1 >> 20`. In LoN (12-byte rows), use
  `(word1 >> (8*j)) & 255` and read the result directly from word 2.
  Word numbering starts at zero.
