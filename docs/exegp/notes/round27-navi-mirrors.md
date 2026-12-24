# A89J round 27 — Roll and ProtoMan mirror matches

Verified on 2026-12-24 with Japanese A89J in mGBA on field 0, R/L empty.
Both Navis are Roll (201, 400 HP, 20 SP) or both are ProtoMan (203,
550 HP, 40 SP). Seeds and RNG words below are hexadecimal.

## Initiative and accuracy

The [equal-SP rule](round18-navi-combat.md) also holds in these two
mirrors. Starting at the word immediately before the first Navi action,
bit 0 of draw two picks the first actor (0 left, 1 right). That actor
checks accuracy on draw five. The other checks on draw four of its own
action. Each roll is the corresponding word modulo 99 plus one.

Roll hits through 84 (100 + 79 − 95). ProtoMan hits through 95
(100 + 88 − 93). An unblocked ProtoMan hit takes one more draw for
the target, even if both grids are empty. These counts exclude any
victory draw.

Both grids are empty in the table. Selection ends at 2496 and the
first Navi acts at 2807. Rolls and words follow action order. HP
always lists left then right after both actions.

| Navi | Seed | First | Rolls | Word in → first → second | Second frame | HP |
|---|---|---|---|---|---|---|
| 201 | 1EE8 | L | 84 / 84 | 46F6 → 5690 → A574 | 3262 | 350 / 400 |
| 201 | 3AAE | L | 84 / 85 | 1983 → FF2C → 496B | 3262 | 400 / 400 |
| 201 | 11D2 | L | 85 / 84 | F4D2 → D758 → 28EE | 3355 | 350 / 400 |
| 201 | 5CB7 | L | 85 / 85 | 4E61 → F018 → AA7C | 3355 | 400 / 400 |
| 201 | 6CB2 | R | 84 / 84 | BE69 → 102E → CFFE | 3230 | 400 / 350 |
| 201 | 1DBA | R | 84 / 85 | 9C82 → C4C7 → BABA | 3230 | 400 / 400 |
| 201 | 5D7B | R | 85 / 84 | A783 → 7392 → 770C | 3324 | 400 / 350 |
| 201 | 244D | R | 85 / 85 | BF39 → 2A7B → 392D | 3324 | 400 / 400 |
| 203 | 690F | L | 95 / 95 | 4C17 → A2DA → 7EB5 | 3355 | 490 / 490 |
| 203 | D470 | L | 95 / 96 | 085C → 7482 → F212 | 3355 | 550 / 490 |
| 203 | 1C5E | L | 96 / 95 | DB3C → C5FC → 0B26 | 3262 | 490 / 550 |
| 203 | 0A32 | L | 96 / 96 | 2A00 → 5D92 → C158 | 3262 | 550 / 550 |
| 203 | 14CB | R | 95 / 95 | 0787 → 1D52 → D5C3 | 3324 | 490 / 490 |
| 203 | 2744 | R | 95 / 96 | B019 → 9E66 → EB1C | 3324 | 490 / 550 |
| 203 | 1700 | R | 96 / 95 | EB76 → 440C → DA65 | 3230 | 550 / 490 |
| 203 | 9F96 | R | 96 / 96 | D473 → 1730 → EBE2 | 3230 | 550 / 550 |

At 1DBA the right Roll takes the left from 400 to 350. The left
misses and restores 50 HP. At 6CB2 she hits instead and still heals
to 400. For two injured Navis, give both sides chip 1 in slot 1 and
Muramasa (37) in slot 3. At E2EA the opening attacks leave 280 / 220.
The left Roll misses at 4693 (3171 → 3A58, roll 87) and heals to 330.
The right hits at 5277 (3A58 → DBEF, roll 72), leaving 280 / 270.

## Barrier

For each mirror the same eight combinations of order and boundary
rolls were also sampled with chip 145 in slots 1 and 2 on just the
left, just the right and both sides. A blocked hit skips targeting.
A miss leaves the shield available until it blocks a hit or expires.

With two ProtoMan grids carrying these shields, seed 19F7 gives
right first at 3665 (DC99 → 15A3, roll 95). The left shield absorbs
the hit. The left misses at 4285 (15A3 → 6CA7, roll 96). Expiry at
4749 advances to 27E3 and SP restoration at 4761 takes no draw.
At 1D56 both miss and the shields expire together at 4564
(1352 → 7E24). At 43DB both hits are absorbed and the next event
is restoration at 4905 (550F → 2F6D). Shield use is inferred from
draws, damage and expiry as in [round 26](round26-roll-blues.md).

## ProtoMan target after a tie

Leave the first Navi's grid empty. On the other side place chip 7 in
slots 1, 3 and 6. For the gap run remove only the indicated slot.
The defending path is 1/3/6. The first Navi attacks at 4378 after
three chips spend their SP, or at 3851 after two in the gap runs.

| First | Slot | Full seed | Word in → out | Gap seed | Word in → out |
|---|---|---|---|---|---|
| L | 1 | 002E | D4FC → 2922 | 002E | D830 → 7941 |
| L | 3 | 0006 | C414 → DB01 | 0038 | BA03 → 37F6 |
| L | 6 | 0039 | E503 → BAF5 | 0006 | 4360 → 72CB |
| R | 1 | 0007 | BCDD → D941 | 0011 | 30CC → 37E9 |
| R | 3 | 0079 | E882 → 6ED1 | 0009 | 0052 → 9AD2 |
| R | 6 | 0011 | E0B7 → 71DB | 000D | 988C → ADF6 |

All twelve hits take six draws and lower the opposing Navi from 550
to 490. The last word modulo three indexes the original path from
zero. A spent chip goes from 150 to 90. A gap leaves both remaining
chips untouched, with no redraw. The gap index is inferred from the
word sequence.

## Reproduction

Use the image and disposable save from [round 22](round22-variable.md#1-reproduction)
and the [round 20 procedure](round20-navis.md) in
`scripts/exegp_round20_navis.py`. Pass the seed to `opening`, then
`install` both full `side` records at 2419. Leave unspecified slots
empty. Run `capture` through a limit of 55001 with A pulses at
2420 + 31k. Frames count completed runFrame calls. Observe the RNG
word at 0x020070F8, Navi HP at 0x0200B832 and 0x0200B8C2 and slot HP
at the corresponding Navi address plus 12 times the slot number.
No state edits follow installation.
