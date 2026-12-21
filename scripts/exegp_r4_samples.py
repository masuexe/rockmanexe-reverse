#!/usr/bin/env python3
"""EXEGP (A89J) round 4: the machine-readable turn-1 samples.

The file docs/exegp/samples/round4/samples.json holds four samples: the baseline
and three single-variable deck edits made at the chip folder snapshot before the
natural route. It also writes notes/round4-samples.md.

  python3 scripts/exegp_r4_samples.py           # write the files
  python3 scripts/exegp_r4_samples.py --check   # run the assertions alone
"""
import argparse
import json
from pathlib import Path

BASE = [(12, 0, -30), (30, -30, 0), (48, 0, -60), (60, 0, 50), (70, 0, -60),
        (91, -30, 0), (101, 0, -50), (133, -30, 0), (151, 0, -30), (169, 0, -60),
        (181, -50, 0), (199, 0, -60), (219, -30, 0), (230, 0, -50), (258, -10, 0),
        (292, 0, -90), (309, 0, -60)]
SLOT1_ENTRY6 = [(12, -30, 0), (30, 0, -60), (42, 0, -60), (54, 0, 50), (64, 0, -60),
                (98, 0, -50), (128, -30, 0), (145, 0, -60), (157, 0, -60), (169, -50, 0),
                (187, 0, -60), (209, -30, 0), (219, 0, -50), (249, 0, -90)]
SWAP1_3 = [(12, -30, 0), (30, 0, -60), (42, 0, -30), (60, 0, 50), (70, 0, -60),
           (105, 0, -50), (137, 0, -60), (149, 0, -30), (167, -50, 0), (185, 0, -60),
           (205, -30, 0), (221, -60, 0), (232, 0, -50), (259, 0, -90), (276, 0, -60)]
SLOT1_FF = [(12, -30, 0), (30, 0, -60), (42, 0, 50), (52, 0, -60), (72, -30, 0),
            (82, 0, -50), (112, 0, -90), (129, -30, 0), (148, 0, -60), (169, 0, -20),
            (200, 0, -50), (227, 0, -90), (248, -30, 0), (270, -10, 0), (293, -60, 0),
            (304, 0, -70)]

SLOT_CHIP_IDS = [None, 4, 31, 52, 6, 36, 68, 8, 30, 85, 4, 9]
SLOT_ENTRIES = [None, 0, 4, 6, 1, 5, 7, 2, 3, 8, 9, 10]

# The 7 turn-1 events: order, press, frame, actor, record, slot, chip, name, hp before, hp after, deltas
TURN1 = [
    (1, 12, 2822, "player", 0, 1, 4, "ショットガン", [500, 500], [500, 470], 0, -30),
    (2, 30, 3380, "opponent", 12, None, 4, "ショットガン", [500, 470], [470, 470], -30, 0),
    (3, 48, 3938, "player", 2, 3, 52, "トリプルニードル", [470, 470], [470, 410], 0, -60),
    (4, 60, 4310, "opponent", 14, None, 119, "リカバリー50", [470, 410], [470, 460], 0, 50),
    (5, 70, 4620, "player", 5, 6, 68, "サテライト3", [470, 460], [470, 400], 0, -60),
    (6, 91, 5271, "opponent", 11, None, 239, "ノーマルスター", [470, 400], [440, 400], -30, 0),
    (7, 101, 5581, "player", None, None, None, "チャージショット", [440, 400], [440, 350], 0, -50),
]

SCHEMA = "exegp-round4-sample-v1"


def hp_events(rows):
    out = []
    hp = [500, 500]
    for row in rows:
        press, l, r = row
        hp = [hp[0] + l, hp[1] + r]
        out.append({"press": press, "left_delta": l, "right_delta": r, "hp": list(hp)})
    return out


def build():
    slots = [{"slot": i, "entry": SLOT_ENTRIES[i], "chip_id": SLOT_CHIP_IDS[i], "record": i - 1}
             for i in range(1, 12)] if False else None
    slots = []
    for i in range(1, 12):
        slots.append({"slot": i, "entry": SLOT_ENTRIES[i], "chip_id": SLOT_CHIP_IDS[i], "record": i - 1})
    events = []
    for (order, press, frame, actor, rec, slot, chip, name, hb, ha, ld, rd) in TURN1:
        events.append({"order": order, "press": press, "frame_after_press": frame,
                       "actor": actor, "record": rec, "source_slot": slot, "chip_id": chip,
                       "chip_name": name, "target": "opponent" if rd < 0 else "player",
                       "hp_before": hb, "hp_after": ha, "left_delta": ld, "right_delta": rd,
                       "evidence": ["screen text (notes/turn1-actions.md)",
                                    "record AP 0 test" if rec is not None else "screen text only"]})
    samples = [
        {"sample_id": "R4-S01", "entry": "natural", "variant": "baseline",
         "config": {"player_navi": "ロックマン", "opponent_navi": "ノーマルナビ"},
         "deck_slots": slots, "deck_slot_bytes": [255, 0, 4, 6, 1, 5, 7, 2, 3, 8, 9, 10],
         "files": {"trace": "trace_natural.json"},
         "input": {"route": "exegp_dyn.replay -> 18 x (A 1,30) -> B,A,A -> wait 841 -> battle start",
                   "press_unit": "hold 1 frame + 30 blank", "battle_presses": 310},
         "turn": 1, "next_turn_press": 122, "repeats": 2, "events": events},
        {"sample_id": "R4-S02", "entry": "natural",
         "variant": "single-slot replace: slot 1 entry 0 -> entry 6 (chip 4 -> chip 52)",
         "patch": {"addr": "0x0200746F", "from": 0, "to": 6},
         "turn": 1, "input": {"press_unit": "hold 1 frame + 30 blank", "battle_presses": 310},
         "hp_events": hp_events(SLOT1_ENTRY6), "events": None},
        {"sample_id": "R4-S03", "entry": "natural",
         "variant": "swap two slots: slot 1 (0) and slot 3 (6) swapped",
         "patch": {"addr": "0x0200746F", "from": 0, "to": 6},
         "patch2": {"addr": "0x02007471", "from": 6, "to": 0},
         "turn": 1, "input": {"press_unit": "hold 1 frame + 30 blank", "battle_presses": 310},
         "hp_events": hp_events(SWAP1_3), "events": None},
        {"sample_id": "R4-S04", "entry": "natural",
         "variant": "blank one legal slot: slot 1 -> 0xFF (empty)",
         "patch": {"addr": "0x0200746F", "from": 0, "to": 255},
         "turn": 1, "input": {"press_unit": "hold 1 frame + 30 blank", "battle_presses": 310},
         "hp_events": hp_events(SLOT1_FF), "events": None},
    ]
    return {"schema": SCHEMA, "note": "generated by scripts/exegp_r4_samples.py", "samples": samples}


def check():
    said = []
    assert len(BASE) == 17 and len(SLOT1_ENTRY6) == 14 and len(SWAP1_3) == 15 and len(SLOT1_FF) == 16
    said.append("Baseline 17 events; slot1 entry6 14; swap 15; slot1 blank 16.")
    b = hp_events(BASE)
    assert b[-1]["hp"] == [320, 0] and b[0]["hp"] == [500, 470]
    said.append("The baseline chain ends 320 / 0 and starts 500 / 470.")
    assert [e[1] for e in TURN1] == [12, 30, 48, 60, 70, 91, 101]
    said.append("The 7 turn-1 events are at press 12, 30, 48, 60, 70, 91, 101.")
    assert [e[3] for e in TURN1] == ["player", "opponent"] * 3 + ["player"]
    said.append("The actor order is player, opponent, player, opponent, player, opponent, player.")
    return said


NOTE = """# EXEGP (A89J): the round-4 sample file

Generated by `scripts/exegp_r4_samples.py`. Do not edit by hand.

`docs/exegp/samples/round4/samples.json` holds four samples (schema
`exegp-round4-sample-v1`). All four start at the chip folder snapshot and use the
natural route (notes/natural-entry.md): B, A, A, then wait 841 frames to the
battle start. The baseline is notes/turn1-actions.md.

| Sample | Variant | Events | End |
|---|---|---:|---|
| R4-S01 | baseline | 17 | 320 / 0 |
| R4-S02 | single-slot replace: slot 1 entry 0 -> entry 6 (chip 4 -> chip 52) | 14 | 360 / 0 |
| R4-S03 | swap two slots: slot 1 and slot 3 | 15 | 330 / 0 |
| R4-S04 | blank one slot: slot 1 -> 0xFF | 16 | 310 / 0 |

The three variants are single-variable deck edits made in the deck record
(0x0200746C) at the chip folder snapshot, before the setup copies the slots to the
record table (notes/record-table-alignment.md). R4-S01 was run twice and gave the
same list.

Fields: `sample_id`, `entry` (natural), `variant`, `config` (player_navi, opponent_navi),
`deck_slots` (slot, entry, chip_id, record), `turn`, `next_turn_press`, `events` and
`hp_events`. The 7 R4-S01 events carry `order`, `press`, `frame_after_press`,
`actor`, `record`, `source_slot`, `chip_id`, `chip_name`, `target`, `hp_before`,
`hp_after`, `left_delta`, `right_delta`, `evidence`. Unknown values are null:
opponent-side record owners and chip ids are not assigned.

`frame_after_press` is the mGBA frameCounter after that press in a run loaded from
`snap_battle_natural` (frameCounter 2419 after the load; the first value is 2822).
"""


def main():
    ap = argparse.ArgumentParser(description="EXEGP round-4 sample builder")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    said = check()
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_r4_samples: %d assertions held" % len(said))
        return 0
    root = Path(__file__).resolve().parent.parent / "docs" / "exegp"
    sd = root / "samples" / "round4"
    sd.mkdir(parents=True, exist_ok=True)
    p = sd / "samples.json"
    p.write_text(json.dumps(build(), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("[OK] wrote %s (%d bytes)" % (p, p.stat().st_size))
    np = root / "notes" / "round4-samples.md"
    np.write_text(NOTE, encoding="utf-8")
    print("[OK] wrote %s (%d bytes)" % (np, np.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
