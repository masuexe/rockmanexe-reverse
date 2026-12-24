# A89J round 29 — Normal Navi swords and shields

Verified on 2026-12-24 with Japanese A89J in mGBA on field 0. R/L
are empty. Seeds, RNG words and result bytes are hexadecimal. Numbers
for frames, slots, rolls and HP are decimal.

## Swords against Barrier

Give the left Navi only the indicated sword in slot 1. Give the right
Navi only Barrier (145) in slot 1. These openings also ran with sides
swapped. Each column lists two seeds. The first rolls the exact hit
limit and the second rolls one higher, except where marked.

| Chip | 200 vs 239 | 239 vs 239 | Rolls vs 239 | 239 vs 200 | Rolls vs 200 |
|---|---|---|---|---|---|
| 36 | 0228 / 00E6 | 0228 / 00E6 | 95 / 96 | 01C1 / 0091 | 81 / 82 |
| 37 | 0218 / 016B | 0218 / 016B | 86 / 87 | 000C / 0352 | 72 / 73 |
| 38 branch 0 | 0829 / 01CF | 0829 / 122E | 90 / 91 | 095C / 04EF | 76 / 77 |
| 38 branch 1 | 23AB / 0BC6 | 23AB / 0BC6 | 97 / 98 | 05A2 / 053E | 83 / 84 |
| 38 branch 2 | 0698 / 0817 | 0B66 / 0817 | 97 / 98 | 0151 / 0226 | 83 / 84 |
| 38 branch 3 | 1905 / 0014 | 1CFF / 0014 | 98 / 99 (both hit) | 07A8 / 0EEA | 85 / 86 |

Barrier acts at 2807 and the sword at 3230. Both absorption and a miss
leave HP unchanged. As in [round 24](round24-sword-barrier.md), shield
use is inferred from the follow-up. In these samples the attacking Navi
takes 50 HP (200) or 30 HP (239) after absorption and zero after a miss.

Against defense 75, the last [Variable Sword branch](round22-variable.md)
has limit 100 + 74 − 75 = 99. Every possible roll hits, but the
accuracy draw still occurs. At 0014 with 200 attacking, the sword takes
three draws from 6E2B to 0F14 (roll 99). Normal Navi hits at 3851.
The charge shot at 4192 leaves 470 / 450 HP and word EC22. At 0817 the
sword selects branch 2, rolls 98 (9E8C) and misses. Normal Navi also
misses and the shield absorbs the shot at 4099 (D34D, 500 / 500 HP).

## Three separate ties in a 239 mirror

Give both sides 145 in slot 1 and 38 in slot 3. Seed E2EA selects
1/3/6 and 1/3/7. Each new equal-speed pair resolves its own initiative.
Only the first actor in each pair takes an extra draw.

| Frame | Actor | Draws | Word in → out | HP left / right |
|---|---|---|---|---|
| 2807 | Left 145 | 2 | B957 → CEB8 | 500 / 500 |
| 3230 | Right 145 | 1 | CEB8 → 7CCD | 500 / 500 |
| 3665 | Right 38 | 4 | 7CCD → E82D | 500 / 500 |
| 4285 | Left 38 | 3 | E82D → FAA6 | 500 / 500 |
| 4905 | Right 239 | 5 | FAA6 → 387C | 470 / 500 |
| 5246 | Left 239 | 4 | 387C → 67D4 | 470 / 470 |

## Original path and interruption

Put 36 in left slot 6 in a 239 mirror. Both sides select 1/3/6.
In the spent runs, fill right slots 1, 3 and 6 with chip 4. All three
spend SP before the sword acts at 4440. In the gap runs, leave the
indicated slot empty and put chip 7 in the other two. The sword acts
at 3913. Each sword hit takes three draws and takes 30 HP from the
right Navi. Its final word modulo three indexes the original path
from zero. The spent target drops from 40 to 10 HP. A gap leaves
the other two chips intact with no redraw.

| Slot | Spent seed | Word in → out | Gap seed | Word in → out |
|---|---|---|---|---|
| 1 | 006F | B97C → 8DE4 | 0077 | 0009 → 705C |
| 3 | 0077 | 11C4 → B0F5 | 014B | 476C → B83C |
| 6 | 006D | FC1E → B168 | 006D | 1238 → 5429 |

At 006D, filling all three right slots with chip 7 instead takes the
sword from 150 to 80 to 10 to zero at 2807, 3355 and 3913. The next
actor is the right Navi at 4476. The destroyed sword takes no action.

## Final shield expiry and lottery

Give both 239s only 145 in slots 1 and 2. Both finish with 500 HP.
The [time-up rule](round23-decision.md) spends one draw on settlement
and one on the lottery. If a shield survives turn ten, the expiry
event takes the settlement draw before the result frame.

| Seed | Expiry frame and word | Result frame | Word in → out at result | Draws | Result |
|---|---|---|---|---|---|
| 0001 | — | 26388 | FEB7 → 951A | 2 | 13 left |
| 0005 | — | 26233 | 54D9 → 006B | 2 | 23 right |
| 000C | 26202 DAE5 | 26214 | DAE5 → 5D0A | 1 | 13 left |
| 000F | 26047 658E | 26059 | 658E → AABF | 1 | 23 right |

## Reproduction

Use the image and disposable save from [round 22](round22-variable.md#1-reproduction).
Follow [round 20](round20-navis.md) with `scripts/exegp_round20_navis.py`.
Call `opening` with the listed seed, then `install` both complete `side`
records at 2419, leaving unspecified slots empty. Use `capture` with
limit 55001 and A pulses at 2420 + 31k. Frames count completed runFrame
calls. Track the word at 0x020070F8, result at 0x0200B814 and Navi HP at
0x0200B832 and 0x0200B8C2. Slot HP is at the corresponding Navi address
plus 12 times the slot number. No state edits follow installation.
