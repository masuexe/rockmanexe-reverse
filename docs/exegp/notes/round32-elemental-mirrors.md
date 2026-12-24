# A89J round 32 — Elemental Navi mirrors

Verified on 2026-12-24 with Japanese A89J in mGBA. Both sides use the
same Navi on field 0 with R/L empty. Seeds, RNG words and result bytes
are hexadecimal. Frames count completed runFrame calls.

## Empty grids

With both grids empty at E2EA, selection ends at frame 2496 with word
B957. The left Navi acts at 2807. Each hit deals base AP. Neither side
gets a damage bonus for sharing an element with its opponent.

| Navi | AP | Hit limit | Draws left / right | Word after left / right | Right frame |
|---|---|---|---|---|---|
| IceMan (208) | 60 | 89 | 5 / 4 | E33D / 609E | 3169 |
| FireMan (209) | 60 | 107 | 4 / 3 | E533 / E82D | 3169 |
| ElecMan (210) | 20 | 94 | 5 / 4 | E33D / 609E | 3355 |
| WoodMan (211) | 80 | 109 | 4 / 3 | E533 / E82D | 3169 |

As in [round 18](round18-navi-combat.md#order-and-damage), the second
draw from the start of the Navi phase decides the tie (even left,
odd right). The first actor spends one extra draw. IceMan and ElecMan
check accuracy on draw five, then draw four for the reply. FireMan
and WoodMan skip the accuracy draw. These counts exclude any victory
draw.

| Navi | Last turn | Frame | HP left / right | Last word change | Finish |
|---|---|---|---|---|---|
| 208 | 10 | 12810 | 20 / 20 | B51C → 65F5 | 23 right by lottery |
| 209 | 9 | 10743 | 20 / 0 | EE33 → 6A7B | Left KO victory |
| 210 | 10 | 15662 | 290 / 270 | B51C → 704D | 12 left by HP lost |
| 211 | 8 | 9751 | 0 / 40 | 63D6 → 5771 | Right KO victory |

The two turn-ten endings reach the same word B51C. ElecMan loses 160
on the left and 180 on the right. Settlement consumes one draw to
704D. Both IceMen lose 480, so the [lottery](round23-decision.md)
takes the next draw to 65F5.

## Three separate ties

Give both sides only Barrier (145) in slot 1 and Variable Sword (38)
in slot 3. At E2EA the left shield, right sword and right Navi act first
in their respective pairs. The first four actions match across all four
mirrors.

| Frame | Actor | Draws | Word in → out |
|---|---|---|---|
| 2807 | Left 145 | 2 | B957 → CEB8 |
| 3230 | Right 145 | 1 | CEB8 → 7CCD |
| 3665 | Right 38 | 4 | 7CCD → E82D |
| 4285 | Left 38 | 3 | E82D → FAA6 |

Both swords consume the opposing shield. The right Navi attacks at
4905. IceMan and ElecMan go from FAA6 to 387C and then to 67D4 after
the reply. FireMan and WoodMan instead go to 8B44 and then 3A58.
ElecMan hits all three occupied records on each side, leaving the Navi
at 430 HP, the spent Barrier at 100 and the spent sword at 140. The
left reply is at 5556 for ElecMan and 5246 for the other three Navis.

All eight orders occur for each Navi. The three letters below give
the first side to use Barrier, Variable Sword and the Navi attack,
in that order. Both swords consume the enemy shield in these samples.

| Navi | LLL | LLR | LRL | LRR | RLL | RLR | RRL | RRR |
|---|---|---|---|---|---|---|---|---|
| 208 | 013B | 0155 | 016B | 0360 | 0095 | 0099 | 008B | 01B5 |
| 209 | 013B | 007B | 006D | 0081 | 0077 | 0099 | 008B | 0093 |
| 210 | 013B | 007D | 015B | 0081 | 0095 | 0099 | 008B | 01B5 |
| 211 | 007B | 007D | 006D | 0081 | 0077 | 0095 | 014F | 0075 |

## Accuracy and the last shield

With empty grids, use AD4D for IceMan and 3C85 for ElecMan to give
the left side the first attack, rolling exactly 89 and 94 respectively.
The right replies with 90 and 95 and misses. At A542 and 03DA the
right acts first and misses, then the left hits at the limit.

For a turn-ten control give each side Barrier in both slots 1 and 2,
seed 0005. In the IceMan and ElecMan mirrors the right Navi acts first
at frame 24993 (DB9B → 7586, roll 90). IceMan misses and ElecMan hits.
The left rolls 41 (7586 → 54D9) in both. All Navis remain at full HP.

- IceMan's unused left shield expires at 26047 (54D9 → 216C). The
  lottery at 26059 takes one draw to 006B.
- ElecMan leaves no shield active. The decision at 26233 takes both
  draws, from 54D9 to 006B.

The result byte is 23 in both cases. The right side wins the lottery.

## A decision reversed by the final chip loss

In an ElecMan mirror at 0226, put Variable Sword in left slot 1 and
Barrier in right slot 1. Leave every other slot empty. Turn ten starts
at frame 21026 with 270 / 60 Navi HP. The shield activates at 21314
and the sword consumes it at 21737. At 22358 the left Navi hits the
right for 20, also reducing the spent shield from 40 to 20. The reply
at 22947 reduces the left Navi to 250 and the spent sword from 20 to
zero. The right Navi has only 40 HP but wins at 23510 (5405 → FD67,
result 21). The destroyed counts of 1 / 0 take precedence over HP loss.

## Reproduction

Use the [round 22 image and disposable save](round22-variable.md#1-reproduction)
and `scripts/exegp_round20_navis.py`. Call `opening` with each seed and
`install` both complete `side` records at 2419. Keep unspecified slots
empty. Run `capture` with limit 55001 and A pulses at 2420 + 31k, with
no further state edits. Track the word at 0x020070F8, result byte at
0x0200B814 and Navi HP at 0x0200B832 and 0x0200B8C2. For chip HP, add
12 times the slot number to the corresponding Navi address.
