# EXEGP (A89J): round-5 leftover event probes (press 101 and 230)

## 1. press 230 is the chip-200 AP attack (confirmed)

Patch a ROM copy at the 16-byte chip 200 record (0x082A1AE0 + 16*200), field +4
(AP), then run the natural baseline:

| chip 200 AP | press 230 | press 101 |
|---:|---:|---:|
| 50 | -50 | -50 |
| 100 | -100 | -50 |
| 0 | the hit is gone | -50 |

So press 230 is the chip 200 AP with an x1 rule (agrees with notes/navi-ap.md).

## 2. press 101 is not the chip 200 AP

The same three runs leave press 101 at -50. A zero sweep over every 16-bit word
of the chip 200 record: no field changes the press 101 amount (the HP word only
moves its timing band, notes/navi-hp-band.md).

So press 101 (the screen reads ロックマンの チャージショット！) and press 230 are
not the same calculation rule. The source field of press 101 is unknown.

## 3. What this does not give

- The press 101 source; candidate is a fixed navi signature attack.
- The AP0 sweep left four candidate sources. [Follow-up single-record tests](round5-turn2-ap.md) confirmed records 13, 15, 11 and 21 for presses 133, 181, 219 and 258.
