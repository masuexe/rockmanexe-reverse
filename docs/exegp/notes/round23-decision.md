# A89J round 23 — time-up decisions

Verified 2026-12-24 with the Japanese image, field 0 and the
[round 18](round18-navi-combat.md#turn-10) opening. Frame N is the
counter after the keys for that frame have been applied and runFrame returns.
This describes a timeout with both Navis alive. A KO on the last turn
still ends the battle at the attack.

## Result order

At 0x08028DC6 the battle dispatcher calls 0x0802D32C to restore selected
SP and clear pending socket HP. It then tests the byte at stage +0x1C
(0x0200B82C). Values through nine return to selection. At ten the call
at 0x08028DDC invokes 0x0802E7BC, stores its return byte at stage +4
(0x0200B814), and enters state 4. The high nibble gives the winner
(1 left, 2 right). The low nibble identifies the first deciding criterion.

1. **Destroyed chips** (0x0802E808–0x0802E894). Count the nonzero chip
   IDs with zero HP on each side in slots 1 through 11, including R and L.
   Fewer destroyed chips wins. The two slot-zero records start at
   0x0200B830 and 0x0200B8C0. Add 12 bytes per slot, with ID at +0 and HP
   at +2. The loop reads all eleven records irrespective of the selected path.
2. **Navi HP lost** (0x0802E896–0x0802E8F6). On equal counts subtract
   current HP from each Navi's own catalog HP. The smaller loss wins.
   Healing reduces the loss. With 200 and 201 at 300 and 200 HP, both
   have lost 200 and the game goes to a lottery. At 299 and 200 the
   right side wins despite having less HP, and at 301 and 200 the left wins.
3. **Lottery** (0x0802E918). On equal losses call the
   [battle generator](round6-selection-rule.md) once. An even returned word
   selects the left side, odd selects the right. The packing is at 0x0802E960.
   The result dialogue reports a tied comparison followed by a lottery.
   For the empty 239 mirror, the E2EA opening shows left victory and a
   reward. The 1B7C lottery and C4D9 opening show right victory.

The ordinary settlement draw precedes any lottery. When a shield expires
separately the field event already takes that draw. In the 3F40 Roll
case, frame 20033 changes 777D to 5519, then 20045 restores SP and
decides with no further draw.

## Reproduction

Use libmgba 0.10.2 and the same disposable inputs as
[round 22](round22-variable.md). The script checks their SHA-256 hashes
and works on temporary copies. The decks below are installed at frame 2419
and run to the result without further edits. S means 200 with 145 in
slots 1 and 2. S+ also has chip 4 in slot 9. G means 200 with 145 only
in slot 1. Other grids and all sockets are empty.

| Left/right | Seed | Frame | HP | Word before → after | Verdict (hex) |
| --- | --- | ---: | --- | --- | --- |
| 239/239 | E2EA | 12283 | 260/230 | B51C → 704D | 12 |
| 239/239 | 1B7C | 12159 | 230/230 | 8792 → F17B | 23 |
| 239/239 | C4D9 | 12066 | 200/230 | 1E15 → 4D5A | 22 |
| S/S | E2EA | 26388 | 500/500 | DE34 → 664C | 13 |
| S/S | C4D9 | 26388 | 500/500 | 77A9 → 66B9 | 23 |
| S+/S | E2EA | 27690 | 500/300 | E81A → 664C | 11 |
| 201/G | 3F40 | 20045 | 400/350 | 5519 → 5519 | 12 |

The [verifier](../../../scripts/exegp_round23_result.py) additionally restores
the frame before the E2EA empty mirror decision for 43 single-frame controls.
Each side in turn has one broken chip placed in each of slots 1–11 while
having more Navi HP. It loses in every case. Other controls cover a surviving
1 HP chip, equal broken counts, the three unequal-maximum probes above and
16 tie words. Another 16 tie probes restore frame 20044 of 3F40 and change
the Navis and their HP to equal values after shield expiry. The controls
zero the right gauge to prevent a newly installed socket from triggering
automatic entry.

```sh
python3 -B scripts/exegp_round23_result.py --rom "$ROM" --save "$SAVE" --workers 4
```
