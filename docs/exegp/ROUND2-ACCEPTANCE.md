# EXEGP (A89J): round-2 acceptance summary

This page answers the 11 acceptance questions for the round-2 EXEGP study. The
detail for each point is in the linked notes. Counts are current at commit d6eeca8.

## 1. First-round leftovers that this round closed

- The round-1 claim that scene state 12 is the battle state is corrected: state 12
  is a menu state. The battle is a sub-sub state of scene state 17 (notes/battle-flow.md).
- The battle start is reached by the libmgba harness and a 308-press full fight is
  recorded (notes/battle-structures.md).
- The HP fields are 0x0200B832 (left) and 0x0200B8C2 (right), 500 at the start.
- The turn counter is 0x0200B82C (notes/turn-resolution.md).
- Chip data +0x00/+0x04/+0x06 are HP, AP, MB (notes/chip-field-semantics.md).
- Chip data +0x0E is still not tied to the effect dispatch id (open).

## 2. New dynamic validation capability

- scripts/exegp_dyn.py: a ctypes libmgba core (0.10.2): one frame per call, a per
  frame key mask, 397312-byte state save and restore, EWRAM and IWRAM reads, a
  screen capture, and a replayable save-to-battle route.

## 3. Battle mechanics with a verified answer

- The battle flow and the state word sequence (battle-flow, battle-structures).
- The 308-press canonical fight and its 17 HP changes (battle-structures).
- The turn counter and its boundaries (turn-resolution).
- The Slot-In entry: an L press sets the スロットインエントリー text and changes the
  HP trace in short windows (slot-in).
- The bottom gauge grows along the fight (battle-hud).
- The battle waits for input; the message text is typed (battle-animation).

## 4. Data fields that stay unknown

- The chip data fields other than HP, AP, MB; the navi ability field; a status
  table; an element multiplier table; a chip durability field; the meaning of the
  deck record +0x0E and +0x10; the world random source; the link packet format.

## 5. The 93 effect handlers

- verified 0, partial 0, unknown 93 (notes/effect-handler-catalog.md).

## 6. The 174 effect records

- The record table at 0x08334380 and the 255-entry dispatch table 0x080309C4 are
  recorded; the dispatch byte 0x0200B9C2 stays 0xFE/0xFF in a whole battle, so the
  dispatcher is not reached (notes/effect-dispatch.md). No record's behaviour is
  named.

## 7. Chip and navi data

- 249 records (199 chip ids, 49 navi ids, id 0), the 16-byte fields HP/AP/MB named,
  the description block and the navi scan screen recorded (chips.md, navis.md).

## 8. The full battle dynamic observation

- notes/battle-structures.md section 3: the canonical 29-row trace (press, state
  word, HP left, HP right) from the battle start snapshot to the end at press 308
  (state 04010301, right HP 0).

## 9. Check script count and result

- `python3 scripts/verify_kb.py`: 9 symbol tables (3626 rows), all INDEX and README
  links, 347 tracked files clean.
- 73 `scripts/exegp_*.py --check` scripts, 385 assertions, all pass at d6eeca8.

## 10. Round-2 commit hashes

- 42 commits from e362f85 (the libmgba harness) to d6eeca8; see `git log
  --oneline e362f85~1..HEAD`.

## 11. Open questions and next steps

- The damage formula code; the HP writer (candidate #0x22 offset stores in
  notes/damage-formula.md).
- The effect dispatch id source and the 93 handler bodies.
- The element table, the status list, the chip durability rule, the navi abilities.
- The Slot-In rule and the natural 469C=5 to 4 trigger (0x0803FDF0).
- The battle-logic random source; the link packet format (P7).
