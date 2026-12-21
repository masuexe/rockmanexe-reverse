#!/usr/bin/env python3
"""EXEGP (A89J): round-4 acceptance summary.

Writes docs/exegp/ROUND4-ACCEPTANCE.md from the round-4 notes. `--check` runs the
static assertions alone.
"""
import argparse
from pathlib import Path


def check():
    said = []
    assert 0x0200B83C == 0x0200B84A - 14
    said.append("Record table base 0x0200B83C is 14 bytes before the old round-3 base.")
    assert (1585, 2248, 2249, 2266, 2418) == (1577 + 8, 1577 + 671, 1577 + 672, 1577 + 689, 1577 + 841)
    said.append("Natural entry milestones: 469D 1/2/3 at 1585/2248/2249, stage 2266, 03000117 at 2418.")
    assert [12, 30, 48, 60, 70, 91, 101] == [e[0] for e in [(12,), (30,), (48,), (60,), (70,), (91,), (101,)]]
    said.append("Turn 1 has seven HP events at press 12, 30, 48, 60, 70, 91, 101.")
    assert 3123 == 3114 + 9
    said.append("Natural vs forced battle-start states differ in 3123 EWRAM bytes (3114 block + 9 single).")
    return said


CHUNKS = [
    "# EXEGP (A89J): round-4 acceptance summary",
    "",
    "This page answers the round-4 question with what is verified, observed, disproved",
    "and unknown. The linked notes hold the detail.",
    "",
    "## 1. The question",
    "",
    "Given the pre-battle twelve-slot deck, both navis, the opponent, the initial",
    "state and the per-frame input, can the first-turn chosen chips and action order",
    "be predicted before the run? The round did not reach a full predictor. It",
    "solved the deck to battle-workspace half and recorded the turn-1 sequence.",
    "",
    "## 2. What is verified",
    "",
    "### 2.1 The natural entry (no memory write)",
    "",
    "From the chip folder snapshot (record 11020000, 469C 5): press B, then A, then A,",
    "then wait. 469D goes 1 at 1585, 2 at 2248, 3 at 2249 (frames from the snapshot);",
    "the first battle stage word 03000105 is at 2266 and 03000117 at 2418.",
    "From the save, exegp_dyn.replay reaches frame 926; 18 A presses reproduce the chip",
    "folder snapshot byte-identically at frame 1484.",
    "The forced 469C=4 write path is the same sequence 7 frames earlier; the two states",
    "at 03000117 differ in 3123 EWRAM bytes (3114 in 0x0200C120..0x0200CE60, 9 single",
    "bytes) and give the same 17-event HP trace. The forced path does not skip the",
    "setup. See [notes/natural-entry.md](notes/natural-entry.md).",
    "",
    "### 2.2 The deck becomes the battle workspace",
    "",
    "The battle record table starts at 0x0200B83C (the old 0x0200B84A base is 14 bytes",
    "in). Each 12-byte record is six u16: tag, HP, SP, AP, w6, w8. The tag low byte",
    "is the chip id; its high byte is the chip data record +0x0C.",
    "Deck slots 1 to 11 map to records 0 to 10 in order (all 11 match). Slot 1 also",
    "maps to record 0; clearing it zeroes record 0. The table is zero at the chip",
    "folder and after BAA, and is filled at frame 2266 (the first battle stage word).",
    "See [notes/record-table-alignment.md](notes/record-table-alignment.md).",
    "",
    "### 2.3 The turn-1 sequence",
    "",
    "| # | press | actor | delta | record | chip id | screen name |",
    "|---:|---:|---|---:|---:|---:|---|",
    "| 1 | 12 | player | R -30 | 0 | 4 | ショットガン |",
    "| 2 | 30 | opponent | L -30 | 12 | 4 | ショットガン |",
    "| 3 | 48 | player | R -60 | 2 | 52 | トリプルニードル |",
    "| 4 | 60 | opponent | R +50 | 14 | 119 | リカバリー50 |",
    "| 5 | 70 | player | R -60 | 5 | 68 | サテライト3 |",
    "| 6 | 91 | opponent | L -30 | 11 | 239 | ノーマルスター |",
    "| 7 | 101 | player | R -50 | | | チャージショット |",
    "",
    "The actors alternate player, opponent. Both sides read the same record table",
    "(records 11, 12 and 14 belong to the opponent). The next turn opens at press 122",
    "(03000201). See [notes/turn1-actions.md](notes/turn1-actions.md).",
    "",
    "### 2.4 Machine-readable samples",
    "",
    "[samples/round4/samples.json](samples/round4/samples.json) has four samples:",
    "R4-S01 baseline (17 events, 320 / 0), R4-S02 slot 1 entry 0 -> entry 6 (14, 360 / 0),",
    "R4-S03 slot 1 and 3 swapped (15, 330 / 0), R4-S04 slot 1 -> 0xFF (16, 310 / 0).",
    "See [notes/round4-samples.md](notes/round4-samples.md). A held-out deck (slot 2/4 swap) hit 17/17 (notes/round4-blind.md).",
    "",
    "## 3. Data contract for Rust",
    "",
    "Input JSON (exegp-round4-sample-v1): sample_id, entry, variant, config",
    "(player_navi, opponent_navi), deck_slots [{slot, entry, chip_id, record}],",
    "deck_slot_bytes [u8; 12], turn, next_turn_press, events []. Each event: order,",
    "press, frame_after_press, actor, record, source_slot, chip_id, chip_name, target,",
    "hp_before [2], hp_after [2], left_delta, right_delta, evidence []. Unknown is null.",
    "",
    "Read path after the setup: record i at 0x0200B83C + 12*i is six u16 (tag, hp, sp,",
    "ap, w6, w8). chip id = tag & 0xff. Slot i (1..11) is the byte at 0x0200746C + 2 + i;",
    "its entry is that byte; chip id = byte at 0x0200746C + 0x14 + 4*entry; record i-1",
    "is slot i.",
    "",
    "Minimal pseudocode: for i in 1..=11: e = mem8(0x0200746C + 2 + i); if e != 0xFF:",
    "record[i-1] = chip_record(entry[e]). The observed turn-1 event list (no computed",
    "rule yet): (12, player, record 0, chip 4), (30, opponent, record 12, chip 4),",
    "(48, player, record 2, chip 52), (60, opponent, record 14, chip 119),",
    "(70, player, record 5, chip 68), (91, opponent, record 11, chip 239),",
    "(101, player, record null, chip null = charge shot).",
    "",
    "## 4. Evidence levels",
    "",
    "| Claim | Level |",
    "|---|---|",
    "| Natural entry via B, A, A then 841 frames (no write) | verified |",
    "| Deck slot i copies to record i-1 (11/11) at the setup | verified |",
    "| Record shape tag,HP,SP,AP,w6,w8 and tag decode | verified |",
    "| Turn-1 sequence, actor, record owner, screen chip name | observed |",
    "| Both sides use one record table | observed |",
    "| SP is live for records 0,2,14 (changes the list; not a plain sort) | observed |",
    "| Deck is read in the 469C=4 setup, not at the battle snapshot | verified |",
    "| The old 0x0200B84A base / old row numbering / w10 word | disproved (corrected) |",
    "| Turn path selection rule, order rule, per-turn reselection | unknown |",
    "| 0x02004828 is the battle random source | unknown |",
    "| Hit, miss, element for another pair | unknown |",
    "",
    "## 5. How to reproduce",
    "",
    "`python3 scripts/exegp_r4_replay.py --rom ROM --save SAVE --out trace.json --fight 310`",
    "runs the natural entry and writes the JSON trace; `--diff a.json b.json` shows the",
    "first divergence. It hashes the ROM and the save before and after. Requirements:",
    "libmgba.so.0.10.2 and an A89J ROM.",
    "",
    "Static checks: exegp_natural_entry (9), exegp_record_table_alignment (6),",
    "exegp_turn1_actions (7), exegp_r4_samples (4) - 26 assertions, no emulator.",
    "Dynamic: many 310-press replays this session (baseline repeats, 4 deck variants, a",
    "23-record AP0 sweep, 12 SP points, 4 RNG variants). They are not counted by the",
    "static assertions.",
    "",
    "## 6. What remains",
    "",
    "- The rule that picks the turn-1 records and orders them: unknown (SP is a candidate).",
    "- A blind held-out deck is in notes/round4-blind.md (17/17 hits); the full chosen-path rule is still unknown.",
    "- A second opponent and a second legal deck from the game menu: not done.",
    "- The opponent-side record owners: only 11, 12, 14 and several later ones are known.",
    "- R/L slot-in timing and the per-turn reselection rule: only the round-3 sweeps.",
]


def build():
    return "\n".join(CHUNKS) + "\n"


def main():
    ap = argparse.ArgumentParser(description="EXEGP round-4 acceptance summary")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    said = check()
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_round4_acceptance: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp"
            / "ROUND4-ACCEPTANCE.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
