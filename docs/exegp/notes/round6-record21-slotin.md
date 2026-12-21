# EXEGP (A89J): round-6 record 21 is an opponent Slot-In MiniBomb

## 1. The screens around press 258

Captured from the natural battle-start snapshot (press count from that snapshot):

| Press | Screen |
|---:|---|
| 252 | ショットガンチップは プログラムデッキから デリート! |
| 256 | R スロットインエントリー!! (bottom right) |
| 258 | ノーマルナビのデッキに ミニボムチップが 組みこまれた！ |
| 260 | ノーマルナビのアクション! |
| 262 | ノーマルナビは ミニボムを なげた! |

So record 21 is a MiniBomb chip (chip id 16) inserted into the opponent's deck by
a right-side Slot-In, then used for the press 258 hit. The selected-record list
for turn 2 is [11,13,15,19]; record 21 is not in it. That is why record 21 can
act outside the list: it is a Slot-In insertion, a separate path from the
selected-record list.

## 2. The record

Record 21 = tag 0x5910 -> chip id 16, HP 120, SP 40, AP 10, w6 0x0020.
The screen names it ミニボム. Codex's AP sweep gives AP 10 -> 10 damage.

## 3. What this shows

- The selected-record list is not the whole action set: a Slot-In can add a
  record outside it.
- The bottom bar reads R スロットインエントリー!! (the right-side slot-in entry
  text, not a button press: the input was A only).
- The inserted chip is recorded at record 21 and used one action later.

## 4. What this does not give

- The trigger condition for the opponent Slot-In.
- Whether record 20 is the other (L side) slot-in record.
- Whether the same insertion changes the selected-record list or the queue.
