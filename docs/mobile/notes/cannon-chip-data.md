# Cannon chip records in Phantom of Network and Legend of Network

Verified 2026-12-28 with the Japanese DoJa builds PoN 1.00.00 and LoN 1.00.01.
These are static library, regular memory and PA recipe values. They do not
establish drop availability, action timing, blast area or hit reactions.

## Standard chips

The first two internal entries are buster attacks. Library numbers 001–003
therefore correspond to internal IDs 2–4 in both builds. All three have
`zoku = 0` and `waza_id = 0`.

| Library | Power | PoN codes | PoN MB | LoN codes | LoN MB |
|---|---:|---|---:|---|---:|
| 001 Cannon | 40 | ABC* | 8 | ABC* | 8 |
| 002 HiCannon | 80 | CDE* | 26 | LMN* | 24 |
| 003 M-Cannon | 120 | EFG* | 42 | RST* | 40 |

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
