# EXEGP (A89J): round-8 action initiative and continuous pair prediction

> **Follow-up.** [Two-sided draw tests](round8-chip68-side.md) found an extra draw for opponent chip 68. Chips 30 and 31 have variable counts. Keep the fixed table below scoped to its recorded scenarios.

This note corrects the round-7 scheduler model and records the verified round-8
rules. The round-7 fixture files and checker stay unchanged for regression.

## 1. Pair comparison rule

Use the three path positions in order. Pair i is the i-th player selected record
against the i-th opponent path-node record (opponent list index 0 is the opponent
navi record 11). Read current HP, SP and the high nibble of the word at +8 for
each 12-byte record at 0x0200B83C. Exclude HP 0 and SP 0. A single eligible record
acts by itself.

- Element code: 0 neutral, 1 fire, 2 water, 3 wood, 4 electric.
- Every element beats neutral.
- Fire beats wood, wood beats electric, electric beats water, water beats fire.
- Equal elements and the two diagonal pairs (fire, electric) and (wood, water)
  compare SP. Higher SP goes first.
- If still tied, take the live u16 at 0x020070F8 immediately before the action
  frame. Apply the R6 update twice. The second result low bit selects the side:
  0 = player, 1 = opponent.

The local check on 150 controlled pair-0 cases (5 catalog chips x 5 chips x 3 SP
pairs x 2 live words) matched 150 of 150 first actors.

## 2. Counterexamples that reject the round-7 rules

- **Eight selection bits do not determine the actor.** Pre-selection words 0x0093
  and 0x01CB both have the eight low generator bits 00000100. Their pre-action
  live words are 0x18AC and 0xD634. Two updates give 0x1F05 (low bit 1) and
  0x9E50 (low bit 0), so record 12 and record 0 act first respectively.
  The old draw-7 plus turn-parity rule is rejected.
- **Element priority is not bit 0x4000.** In the legal swap of deck slots 1 and 7,
  record 0 is chip 8 (water, SP 160, +8 = 0x2010) and record 12 is chip 4
  (neutral, SP 180, +8 = 0x0010). Both clear 0x4000, yet record 0 acts first.
  A second water chip check swaps slots 1 and 8: record 0 is chip 30 (water,
  SP 90) against chip 4 (neutral, SP 180); record 0 still acts first.
  The opposite direction is covered by the 150-case matrix.
- **The baseline tie is a live-word decision.** At the pre-action word 0xB957,
  two updates give 0xCEB8 (low bit 0), so record 0 acts first.

## 3. Action draw counts and call sites

Every action frame consumes generator draws. The measured model for the tested
cards is:

- ordinary action resolution: 1 draw at call site 0x0802EDEB;
- a pair SP tie adds 1 draw for the first actor at 0x08029639, so the tie frame
  uses 2 draws (plus any effect draws);
- chip 30 and chip 31 add 2 effect draws at 0x0802F2E1 and 0x0802C8F9;
- chip 239 adds 1 effect draw at 0x0802F2E1 in a pair;
- the other tested chips (4, 5, 6, 8, 12, 16, 20, 52, 68, 119) add 0 draws.

Chip 68 is electric like chip 31 but uses only the ordinary draw. Chip 30 is
water and uses the same two extra call sites as chip 31. So the extra two draws
belong to the chip effect path, not to the element alone.

The extra draws are conditional. In the chip 31 turn-3 sweep the action consumed
2 or 3 draws depending on the live word. The exact condition is unknown.

## 4. Records -1 and 11 are the navi records

The 12-byte record array continues before 0x0200B83C:

| Record | Address | Chip | HP address | SP | AP |
|---:|---|---:|---|---:|---:|
| -1 | 0x0200B830 | 200 | 0x0200B832 (player HP) | 30 | 50 |
| 11 | 0x0200B8C0 | 239 | 0x0200B8C2 (opponent HP) | 50 | 30 |

At the baseline turn-1 frames 5251 and 5555 the SP fields of record 11 and
record -1 both go to zero. The press-101 and press-230 charge shot is the record
-1 action (chip 200, AP 50). Observed draws are 4 for record 11 and 3 for record
-1 in both turn 1 and turn 2. Their draw rule is not decoded. Whether the two
navi records are compared as a fourth pair (SP 50 > 30 gives record 11 then -1)
or act in a separate phase is unknown.

## 5. Continuous pair prediction

Freeze order. The predictor wrote every scenario prediction to a JSON file
before any blind run. The blind runs then executed the two legal builds, the
legal 1/7 swap, C1, C2 and the held-out state batch. The committed sample stores
the frozen predictions and the later observations in separate fields.

From the pre-selection word, the 8 selection draws, opening records and the draw
model above, the predictor computes for each pair: pre-action live word, eligible
records, first actor and the action draw counts. On the baseline and seven frozen
scenarios:

| Scenario | Pairs live | Pair first actors | Actions (record/draws/live) |
|---|---:|---:|---:|
| Baseline T1 | 3/3 | 3/3 | 5/5 |
| Baseline T2 | 3/3 | 3/3 | 5/5 |
| Build A (slots 1 and 8 swap) | 3/3 | 3/3 | 5/5 |
| Build B (slots 3 and 4 swap) | 3/3 | 3/3 | 5/5 |
| Legal swap slots 1 and 7 | 3/3 | 3/3 | 5/5 |
| C1 pair-1 tie, 3 draws in pair 0 | 3/3 | 3/3 | 5/5 |
| C2 pair-1 tie, 4 draws in pair 0 | 3/3 | 3/3 | 5/5 |

C1 and C2 use the same pair-1 tie (record 2 and record 14 both chip 119 SP 130).
C1 starts with the baseline tied pair 0 (2 + 1 = 3 draws) and gives pair-1 first
actor record 14. C2 replaces record 0 with chip 239, which adds one effect draw
in pair 0 (3 + 1 = 4 draws); pair-1 first actor flips to record 2. The pair-1
pre-action live word changes from 0x7CCD to 0xE533.

The held-out batch is the next 20 stride-17 words whose first six generator low
bits are 000001 (indices 20 to 39; the first 20 were used by the round-7 note).
All 20 predicted action live words and first actors matched.

## 6. Stop conditions and open items

- Record -1 and record 11 draw counts are observed but not predicted. The root
  record stops the predictor after the three pairs.
- Chip-HP deletion can zero a selected record mid-turn. The target and count are
  RNG-dependent (see round7-U01 recheck); the rule is unknown.
- KO adds one draw at 0x0802C4AD and truncates the remaining list.
- Slot-In record 21 is entered at press 252 and acts at press 258; it is outside
  the selected pairs.
- Chip 30/31 extra draws vary with the live word (2 or 3); the condition is open.
- The exact purpose of call sites 0x0802F1DB, 0x0802F239, 0x0802F2E1, 0x0802C8F9
  and 0x0802C4AD is not fully decoded. They are effect/status/KO paths, not the
  pair tie.

## 7. Reproduction

Offline checks read the committed sample file from disk:

```
python3 scripts/exegp_round8_check.py
python3 scripts/exegp_round8_check.py --tamper-test
```

The local emulator recipe and the per-frame tables are in
[round8-traces](round8-traces.md). The sample format is in
[round8-samples](round8-samples.md).
