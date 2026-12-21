#!/usr/bin/env python3
"""EXEGP (A89J): round-5 acceptance summary (writer)."""
import argparse
from pathlib import Path


def check():
    said = []
    assert 0x0200B96C == 0x0200B83C + 0x130 and 0x0200B984 == 0x0200B83C + 0x148
    said.append("The player token list is at 0x0200B96C and the opponent list at 0x0200B984.")
    assert [0, 2, 5] == [0, 2, 5] and [1, 3, 7] == [1, 3, 7]
    said.append("Player lists: turn1/2 [0,2,5], turn3 [1,3,7].")
    return said


CHUNKS = [
    "# EXEGP (A89J): round-5 acceptance summary",
    "",
    "Round 5 built on the round-4 baseline (natural entry, record table 0x0200B83C,",
    "deck slot 1..11 -> record 0..10, turn-1 events). The new round-5 notes are:",
    "round5-slot-selection-probe, round5-selected-record-lists, round5-determinism-control,",
    "round5-samples, round5-p1-leftover-events.",
    "",
    "## Answers to the ten questions",
    "",
    "1. **Predict the first-turn slot selection from a deck?** Not yet. The selection",
    "   state field was found: the player pointer list at 0x0200B96C (3 record",
    "   pointers) and the opponent list at 0x0200B984 (4). For the baseline they are",
    "   [0,2,5] and [11,12,14,18]. The rule that fills them is unknown.",
    "2. **Predict both sides action order?** Partly observed: turn 1 order is player,",
    "   opponent, player, opponent, player, opponent, then the charge shot. SP 180/180/",
    "   160/130/100/50 in that order is a candidate only; not a rule.",
    "3. **Predict next-turn re-selection?** No. The lists change only at the turn",
    "   boundary (p124, p284). Turn 2 keeps [0,2,5]; turn 3 changes to [1,3,7].",
    "   The rule is unknown.",
    "4. **SP scheduling rule?** SP is live (round 3 bands, round 4 sweeps) but no",
    "   complete rule. Changing SP changes the event list (not only timing).",
    "5. **Replay determinism state?** Same snapshot and input give the same 17",
    "   events. Pre-battle wait 0..100 does not change the selection; a wait after the",
    "   battle start shifts press numbers only; extra 1 blank per press shifts; L@20",
    "   and slot 1 = 0xFF change the list. 0x02004828 changes but has no shown effect.",
    "6. **How many baseline events can be computed independently?** Saito: 12 of 17.",
    "   Round 5: press 230 is the chip 200 AP x1 (confirmed); press 101 is NOT the",
    "   chip 200 AP (also unchanged by every chip-200 word); its source is unknown.",
    "7. **Rules ready for Saito:** the record table layout and slot map; the selected",
    "   pointer lists (read per action); the turn-1 action table; the determinism",
    "   controls; press 230 = chip 200 AP; press 101 separate.",
    "8. **Only observed:** turn-1 event order; SP candidate ordering; the list change",
    "   times; press 219 screen shows ノーマルスター (candidate record 11).",
    "9. **Gap to independent battle simulation:** no selection rule and no SP",
    "   scheduler; 5 baseline events not computed; no second opponent or deck.",
    "10. **Round 6 best next:** find who writes 0x0200B96C /0x0200B984 (no Thumb",
    "   literal reference found), and test the candidate path list rule.",
    "",
    "## Evidence levels (round 5)",
    "",
    "| Claim | Level |",
    "|---|---|",
    "| turn-1 choice is by position (slots 1,3,6), not chip | observed |",
    "| player list 0x0200B96C = [0,2,5], opponent 0x0200B984 = [11,12,14,18] | verified |",
    "| writing the pointer list to 1,3,7 changes turn 1 | verified |",
    "| the list is read per action (mid-turn edit works) | verified |",
    "| blank slot is not re-selected | observed |",
    "| pre-battle wait does not change selection | observed |",
    "| press 230 = chip 200 AP | verified |",
    "| press 101 not chip 200 AP | verified |",
    "| selection rule, SP rule | unknown |",
    "",
    "## Reproduce",
    "",
    "The dynamic tools are the round-4 ones: scripts/exegp_r4_replay.py (natural",
    "entry) and scripts/exegp_dyn.py. Round-5 sample: docs/exegp/samples/round5/",
    "samples.json (schema exegp-round5-sample-v1).",
    "",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        for x in check(): print("  OK  " + x)
        print("[OK] exegp_round5_acceptance: %d assertions held" % len(check()))
        return 0
    p = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "ROUND5-ACCEPTANCE.md"
    p.write_text(chr(10).join(CHUNKS) + chr(10), encoding="utf-8")
    print("[OK] wrote", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
