#!/usr/bin/env python3
"""EXEGP (A89J) round 6: the exegp-round6-sample-v1 sample.

Derived from the round-5 sample R5-S01 by adding the round-6 selection fields.
"""
import argparse
import json
from pathlib import Path

CASES = [
    {"turn_index": 1, "chosen_path": "1-3-6", "state_before": "0xE2EA", "state_after": "0xB957",
     "bits": [0, 0, 0, 0, 0, 1, 1, 1], "player_bits": [0, 0, 0], "opponent_bits": [0, 0, 1],
     "opponent_path": "1-3-7", "executed_records": [0, 12, 2, 14, 5, 11]},
    {"turn_index": 2, "chosen_path": "1-3-6", "state_before": "0x19BB", "state_after": "0x8F0F",
     "bits": [0, 0, 0, 0, 1, 0, 1, 1, 1], "player_bits": [0, 0, 0], "opponent_bits": [1, 0, 1],
     "opponent_path": "2-4-8", "executed_records": [13, 0, 2, 15, 5, 11, 21]},
    {"turn_index": 3, "chosen_path": "2-4-8", "state_before": "0xCF97", "state_after": "0xF9A1",
     "bits": [1, 0, 1, 1, 0, 0, 1], "player_bits": [1, 0, 1], "opponent_bits": [1, 0, 0],
     "opponent_path": "2-4-7", "executed_records": [1, 3]},
]
CAND = ["1-3-6", "1-3-7", "1-4-7", "1-4-8", "2-4-7", "2-4-8", "2-5-8", "2-5-9"]


def build():
    root = Path(__file__).resolve().parent.parent / "docs" / "exegp"
    old = json.loads((root / "samples" / "round5" / "samples.json").read_text(encoding="utf-8"))
    s = dict(old)
    s["schema"] = "exegp-round6-sample-v1"
    s["sample_id"] = "R6-S01"
    s["rom_version"] = "A89J"
    s["player"] = {"navi": s.get("player_navi")}
    s["opponent"] = {"navi": s.get("opponent_navi")}
    s["final_state"] = {"hp": s.get("final_hp"), "turn": 3}
    for t, c in zip(s["turns"], CASES):
        t["player_selected_slots"] = t["selected_slots"]["player"]
        t["opponent_selected_slots"] = (None if c["opponent_path"] is None else
                                        [int(x) for x in c["opponent_path"].split("-")])
        t["player_selected_records"] = t["selected_records"]["player"]
        t["opponent_selected_records"] = t["selected_records"]["opponent"]
        t["candidate_paths"] = CAND
        t["chosen_path"] = c["chosen_path"]
        t["selection_state"] = {"generator_addr": "0x020070F8", "state_before": c["state_before"],
                                "state_after": c["state_after"], "bits": c["bits"],
                                "player_bits": c["player_bits"], "opponent_bits": c["opponent_bits"]}
        t["action_queue"] = None
        t["executed_records"] = c["executed_records"]
        t["remaining_records"] = None
        t["turn_end_reason"] = None
    for i, e in enumerate(s["events"]):
        e["selection_origin"] = ("charge_shot" if e["press"] in (101, 230) else
                                 "slot_in" if e["press"] == 258 else "selected")
        e["chip_hp_before"] = None
        e["chip_hp_after"] = None
        if e["action_type"] is None:
            e["action_type"] = "recovery" if e["press"] == 60 else (
                "charge_shot" if e["press"] in (101, 230) else "damage")
    s["unknown_fields"] = sorted(set(s.get("unknown_fields") or []) | {
        "opponent_deck", "candidate_slots", "hit_result", "turn_end_reason",
        "action_queue", "remaining_records", "chip_hp_before", "chip_hp_after"})
    s["evidence"] = s.get("evidence", []) + ["docs/exegp/notes/round6-selection-rule.md"]
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    s = build()
    assert s["schema"] == "exegp-round6-sample-v1" and len(s["turns"]) == 3
    assert s["turns"][0]["selection_state"]["bits"] == [0, 0, 0, 0, 0, 1, 1, 1]
    if a.check:
        print("OK exegp_round6_sample")
        return 0
    out = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "samples" / "round6" / "samples.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("[OK] wrote", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
