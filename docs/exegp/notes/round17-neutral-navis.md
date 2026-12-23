# A89J neutral Navi actions against 200

Verified on Japanese A89J, 2026-12-22. The [40 traces](../samples/round17/samples.json)
cover both sides of five matchups on field 0. Both R/L pairs are empty.
This is an opening-record experiment. It does not exercise the menu code
that normally constructs a deck or any initialization before selection.

## Capture

Use the R4-S01 research save and the [dynamic harness](dynamic-validation.md).
The [capture script](../../../scripts/exegp_round17_capture.py) opens disposable
copies. Supply a fresh output path.

```sh
out=$(mktemp -d)
python3 scripts/exegp_round17_capture.py --rom "$ROM" --save "$SAVE" --out "$out/events.json"
cmp "$out/events.json" docs/exegp/samples/round17/samples.json
```

Write the pre-selection word to 0x020070F8 at frame 2265. At frame 2419
install both complete decks, using the 16-byte catalog rows at 0x082A1AE0.
Record i starts at 0x0200B83C + 12i. Write six halfwords in order (ID plus
accuracy in the high byte, HP, SP, AP, effect, zero). Empty records are all
zero. Set both defense bytes at 0x0200B818 from the Navi rows. After that,
only pulse A for one frame at 2420 + 31k. Stop on the first zero Navi HP.

| Seeds | Slots 1–9 on both sides | Routes | Events |
|---|---|---:|---:|
| E2EA | 1 0 7 0 0 19 23 0 0 | 10 | 242 |
| 428D, A731 | 1 0 7 0 0 19 23 0 0 | 20 | 415 |
| 1B7D | 4 55 40 2 16 85 17 1 5 | 10 | 244 |

Each route stores the pre-selection seed, post-selection word and initial
physical slot paths. Each event lists frame, turn, action, word after,
Navi HP pair, gauges, ordinary HP changes, then SP changes. Changes are
triples of record index, old value and new value. Attacks identify the
acting record (-1 and 11 are the Navis). The other actions are `restore`
and the new pair of slot paths. These are word-change events. Animation
frames between events are outside this comparison.

## Results

After the ordinary pairs each unspent Navi acts once. All five opponents
act before 200 in either orientation. This agrees with elemental priority
against neutral, then SP. In particular 211 has SP 10 and 200 has SP 30.
There is no unresolved tie in these five matchups.

| ID | SP | AP | Accuracy | Defense | Hit cutoff vs 200 | Additional targets |
|---:|---:|---:|---:|---:|---:|---|
| 239 | 50 | 30 | 70 | 75 | 81 | None |
| 208 | 30 | 60 | 85 | 96 | 96 | None |
| 209 | 40 | 60 | 84 | 77 | 95 | None |
| 210 | 160 | 20 | 82 | 88 | 93 | All living selected programs |
| 211 | 10 | 80 | 82 | 73 | 93 | None |
| 200 | 30 | 50 | 97 | 89 | Always against these five | Last living selected program |

Advance the word three times per Navi action. The cutoff is
100 + accuracy − opposing defense. Below 100, advance once more and hit
when (word mod 99) + 1 is at most the cutoff. A hit subtracts AP from the
opposing Navi and each additional target, clamping each HP at zero.
Selection order determines the rear target. Spent programs remain eligible.
A miss still consumes the actor's SP. Both gauges rise by five up to 100.
A right-side KO consumes one more draw. A left-side KO ends on the action
word. On a surviving turn, restoration advances once and selection eight
times. The draw used here is a 16-bit add of 0x8D94, multiply by five,
then byte swap.

For E2EA with 200 on the left and 239 on the right, frame 5432 consumes
four draws (C54C to 3171), misses and spends 50 SP. Frame 5866 spends 200's
30 SP and damages record 14 from 110 to 60. The fourth turn ends at frame
10360 with 310/0 HP and word E7FE. With 210 on the right, frame 5432 takes
the left programs from 60/150/230 to 40/130/210 and the Navi from 370 to 350.

A separate controlled probe started with the sparse 200/200 opening at
frame 4693 (FAA6). Replace only the right Navi's ID/accuracy, SP, AP, effect
and defense, preserving current HP. At frame 5431 vary the word so that
four advances give each integer 0 through 98. Step one frame. In all five
sweeps the exact hit intervals were 1 through the listed cutoff. Only 210
also damaged programs, on every hit and no miss.

Predictions for 428D and A731 were fixed before observing those fights.
The full grid with 1B7D was a separate holdout. All 659 held-out events
matched through KO, including actors, draws, HP, SP, gauges and selection.
This does not establish barrier piercing, favorite-chip bonuses, other
fields, other Navi pairings, or a general dispatch rule from effect bits.
