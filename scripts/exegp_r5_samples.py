#!/usr/bin/env python3
"""EXEGP (A89J) round 5: the machine-readable turn / selection sample (schema exegp-round5-sample-v1).

  python3 scripts/exegp_r5_samples.py
  python3 scripts/exegp_r5_samples.py --check
"""
import argparse
import json
from pathlib import Path

# (press, frame, left_delta, right_delta, hp_after_left, hp_after_right) - from the baseline trace
EV = [(12, 2822, 0, -30, 500, 470), (30, 3380, -30, 0, 470, 470),
      (48, 3938, 0, -60, 470, 410), (60, 4310, 0, 50, 470, 460),
      (70, 4620, 0, -60, 470, 400), (91, 5271, -30, 0, 440, 400),
      (101, 5581, 0, -50, 440, 350), (133, 6573, -30, 0, 410, 350),
      (151, 7131, 0, -30, 410, 320), (169, 7689, 0, -60, 410, 260),
      (181, 8061, -50, 0, 360, 260), (199, 8619, 0, -60, 360, 200),
      (219, 9239, -30, 0, 330, 200), (230, 9580, 0, -50, 330, 150),
      (258, 10448, -10, 0, 320, 150), (292, 11502, 0, -90, 320, 60),
      (309, 12029, 0, -60, 320, 0)]

# actors from the screen reads: 0..6 = turn 1 (turn1-actions.md), rest by HP side.
ACTOR = ["player", "opponent", "player", "opponent", "player", "opponent", "player",
         "opponent", "player", "player", "opponent", "player", "opponent", "player",
         "opponent", "player", "player"]
# record owner (null = not a record-table owner): turn 1 from turn1-actions; 2/3 from sweeps.
RECORD = [0, 12, 2, 14, 5, 11, None, 13, None, None, 15, None, None, None, 21, 1, 3]
CHIP = [4, 4, 52, 119, 68, 239, None, None, 4, 52, None, 68, None, 200, None, None, None]
# SP,AP by record: (SP,AP) from the record table
SPAP = {0: (180, 30), 12: (180, 30), 2: (160, 20), 14: (130, 50), 5: (100, 60),
        11: (50, 30), 13: (180, 30), 15: (100, 50), 21: (40, 10), 1: (90, 90), 3: (90, 60)}

TURNS = [
    {"turn_index": 1, "start_frame": 2512, "end_frame": 6262,
     "selected_slots": {"player": [1, 3, 6], "opponent": None},
     "selected_records": {"player": [0, 2, 5], "opponent": [11, 12, 14, 18]},
     "candidate_slots": None, "action_order": [0, 1, 2, 3, 4, 5, 6]},
    {"turn_index": 2, "start_frame": 6263, "end_frame": 11222,
     "selected_slots": {"player": [1, 3, 6], "opponent": None},
     "selected_records": {"player": [0, 2, 5], "opponent": [11, 13, 15, 19]},
     "candidate_slots": None, "action_order": [7, 8, 9, 10, 11, 12, 13, 14]},
    {"turn_index": 3, "start_frame": 11223, "end_frame": 12029,
     "selected_slots": {"player": [2, 4, 8], "opponent": None},
     "selected_records": {"player": [1, 3, 7], "opponent": [11, 13, 15, 18]},
     "candidate_slots": None, "action_order": [15, 16]},
]

DECK = [None, 4, 31, 52, 6, 36, 68, 8, 30, 85, 4, 9]


def sample():
    events = []
    for i, (press, frame, ld, rd, hl, hr) in enumerate(EV):
        r = RECORD[i]
        sp, ap = SPAP.get(r, (None, None))
        events.append({
            "event_index": i, "frame": frame, "press": press,
            "turn": 1 if i < 7 else (2 if i < 15 else 3),
            "actor": ACTOR[i], "target": "opponent" if rd < 0 or rd > 0 else "player",
            "record": r, "source_slot": (r + 1) if r is not None and r <= 10 else None,
            "chip_id": CHIP[i], "action_type": None,
            "hp_before": [EV[i - 1][4], EV[i - 1][5]] if i else [500, 500],
            "hp_after": [hl, hr], "sp": sp, "ap": ap,
            "hit_result": None,
            "damage": -rd if rd < 0 else (-ld if ld < 0 else None),
            "recovery": rd if rd > 0 else None,
            "evidence": ["notes/turn1-actions.md" if i < 7 else "notes/round5-selected-record-lists.md"],
        })
    return {
        "schema": "exegp-round5-sample-v1", "sample_id": "R5-S01", "entry": "natural",
        "experiment_type": "normal_game_input",
        "player_navi": "ロックマン", "opponent_navi": "ノーマルナビ",
        "player_deck": DECK, "opponent_deck": None,
        "initial_hp": [500, 500],
        "initial_state": {"frame": 2419, "word": "03000117", "turn": 1},
        "input_log": {"route": "exegp_dyn.replay -> 18 x (A 1,30) -> B,A,A -> wait 841 -> 310 x (A 1,30)",
                      "press_unit": "hold 1 frame + 30 blank"},
        "turns": TURNS, "events": events, "final_hp": [320, 0],
        "result": "baseline 17 events",
        "evidence": ["docs/exegp/notes/turn1-actions.md",
                     "docs/exegp/notes/round5-selected-record-lists.md",
                     "docs/exegp/notes/round5-determinism-control.md"],
        "unknown_fields": ["opponent_deck", "candidate_slots", "action_type", "hit_result",
                           "turns[].random_state_before", "turns[].random_state_after",
                           "turns[].selected_slots.opponent"],
    }


def check():
    s = sample()
    assert len(s["events"]) == 17 and len(s["turns"]) == 3
    assert sum(len(t["action_order"]) for t in s["turns"]) == 17
    assert s["turns"][0]["selected_records"]["player"] == [0, 2, 5]
    assert s["turns"][2]["selected_records"]["player"] == [1, 3, 7]
    assert s["events"][0]["frame"] == 2822 and s["events"][-1]["press"] == 309
    return ["17 events, 3 turns; turn 1 records 0,2,5; turn 3 records 1,3,7; frame anchors in place."]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        for x in check():
            print("  OK  " + x)
        return 0
    p = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "samples" / "round5" / "samples.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(sample(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("[OK] wrote", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
