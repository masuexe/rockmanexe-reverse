# Engine lineage: how much code the GBA ROMs hold in common

Measured 2026-12-11, before any EXE4.5 function was read, to choose what a reverse-engineering session of the
battle should target next. Two measurements, both of bytes and neither of behavior.

## Method

- **Sampled runs** (`scripts/engine_lineage.py`): 3,000 runs of 24 bytes, at even offsets between `0x4000` and
  `0x300000` of each ROM, runs of mostly zeros left out; for each ROM the share of its runs found verbatim in each
  other ROM. A run breaks when a call or a literal moves, so this is a floor for code that is the same.
- **Whole-ROM blocks** (`scripts/cross_rom_blocks.py`): every maximal run of bytes two ROMs hold in common, with
  nothing sampled.

## Sampled runs

| sampled | in EXE1 `AREJ` | in EXE2 `AE2J` | in EXE3 `A6BJ` | in EXE4 `B4WJ` | in EXE4.5 `BR4J` | in EXE5 `BRKJ` | in EXE6 `BR5J` | in `A89J` |
|---|---|---|---|---|---|---|---|---|
| EXE1 `AREJ` | - | 27.3 | 19.4 | 2.9 | 3.8 | 3.9 | 3.1 | 6.6 |
| EXE2 `AE2J` | 25.8 | - | 29.1 | 3.4 | 5.1 | 4.7 | 3.7 | 4.7 |
| EXE3 `A6BJ` | 12.6 | 24.5 | - | 2.5 | 4.0 | 3.1 | 2.5 | 2.9 |
| EXE4 `B4WJ` | 1.1 | 1.7 | 2.0 | - | 39.7 | 7.1 | 3.2 | 1.4 |
| EXE4.5 `BR4J` | 5.5 | 6.8 | 6.9 | 52.0 | - | 14.3 | 7.1 | 4.6 |
| EXE5 `BRKJ` | 4.7 | 6.2 | 5.9 | 10.6 | 13.8 | - | 16.9 | 4.0 |
| EXE6 `BR5J` | 2.0 | 3.0 | 3.5 | 3.7 | 4.4 | 14.6 | - | 1.4 |
| `A89J` | 5.8 | 7.9 | 6.1 | 6.0 | 6.0 | 5.7 | 5.6 | - |

`A89J` is the ROM whose header title is `BATTLECHIPGP` (8,388,608 bytes); a US `A89E` of the same title was at
hand and was not measured.

## Whole-ROM blocks

| pair | blocks | bytes in common | of each ROM |
|---|---|---|---|
| EXE4 Red Sun `B4WJ` and EXE4.5 `BR4J` | 11,566 | 2,633,724 | 31.40% |
| EXE4 Red Sun `B4WE` and EXE4.5 `BR4J` | 11,351 | 2,582,007 | 30.78% |

## What the numbers say

- **EXE4.5 is built on EXE4's engine.** Half of EXE4.5's sampled runs are in EXE4, and a third of each ROM is
  byte for byte the same. The chip table, the name archives and the Program Advance lists were then found in it
  by EXE4's addresses (docs/exe45/rom-map.md), which is what this result promised.
- **EXE1 to EXE3 are one family and EXE4 to EXE6 another.** EXE5 and EXE6, known as one engine, read 17% and 15%
  of each other; EXE4 reads 7% to 11% in EXE5; and nothing crosses from EXE3 to EXE4 (2% to 3%).
- **`A89J` stands with none of them.** It shares no more with any of the seven (1% to 8%) than mainline games of
  different families share with each other (2% to 7%), which is what common libraries give. Nothing of EXE4's
  battle code carries to it: a battle reimplementation of it would start from nothing the others hold.

## Limits

- Bytes, not behavior: a run found verbatim says both ROMs hold it, not that both reach it alike.
- The sample is 72 KB of 3 MB a ROM; shares within a few points of each other are not told apart by it.
- `A89J` was not disassembled. What its battle is, and what code it does share, were not read.
