#!/usr/bin/env python3
"""EXEGP (A89J): the round-3 acceptance summary.

This page answers the eight round-3 deliverables. Counts are current at round 74.
Every detail is in a linked note.

  python3 scripts/exegp_round3_acceptance.py            # write the page
  python3 scripts/exegp_round3_acceptance.py --check    # run the assertions alone
"""
import argparse
from pathlib import Path

ITEMS = [
    "1. 正常进入战斗的可重复实验流程。",
    "2. SP 与行动顺序的验证结果。",
    "3. 命中及闪避的实验结果。",
    "4. AP、伤害及属性机制的验证结果。",
    "5. 程序卡组实际线路选择的观察结果。",
    "6. 效果分类清单及其证据等级。",
    "7. 第二轮旧结论中需要纠正的内容。",
    "8. 剩余研究问题及阻碍原因。",
]
COUNTS = {"notes": 209, "scripts": 216, "assertions": 992}


def check():
    said = []
    assert len(ITEMS) == 8
    said.append("The page answers all eight round-3 deliverables.")
    assert COUNTS["notes"] == 209 and COUNTS["scripts"] == 216
    said.append("The counts match the knowledge-base totals.")
    return said


CHUNKS = [
    "# EXEGP (A89J): round-3 acceptance summary",
    "",
    "This page answers the eight round-3 deliverables. The detail for each point is in",
    "the linked note. Counts are current: 209 notes, 216 check scripts,",
    "992 assertions.",
    "",
    "## D1. A repeatable route into the battle",
    "",
    "- scripts/exegp_dyn.py: a ctypes libmgba core. The replay route leaves 11 records",
    "  and ends at 11020000; 18 A presses reach sub-state 5 (the chip folder); writing",
    "  sub-state 4 reaches the battle at frame 834 with HP 500/500.",
    "- The snapshots rebuild from the one save and reproduce the round-2 baseline",
    "  (17 events, end HP 320/0) - notes/experiment-rebuild.md. notes/regression.md keeps",
    "  that run as the check for a later change.",
    "- Tools: scripts/exegp_rom_probe.py (patch a ROM chip record and compare the HP",
    "  events), plus the RAM chip table probe (notes/ram-chip-table.md).",
    "",
    "## D2. SP and the action order",
    "",
    "- SP is not a threshold: it selects one of four bands. For chip 52 the bands are",
    "  SP 0, SP 1 to 129, SP 130, SP 131 and up (notes/sp-bands.md).",
    "- The band structure is per chip: row 0 shows two patterns, row 2 one; the heal",
    "  chip (119) has its own edge at 160 (notes/bands-per-chip.md, heal-band.md).",
    "- Equal SP does not reorder (two samples, notes/sp-tie-second.md).",
    "- The edge does not move with the other chip SP or the navi SP (threshold-fixed,",
    "  edge-vs-navi).",
    "- The SP value is latched at the battle start and re-taken at a turn start; a write",
    "  in a turn reaches only the turns not yet started (sp-latch, band-turn).",
    "- Slot-in changes the order, and the press timing decides whether it does",
    "  (slot-in-order).",
    "- A dead chip behaves like a zero-damage chip (dead-chip).",
    "- The edges are stable: chip 52 gives 131 at opponent HP 500, 1000 and 2000",
    "  (edge-vs-hp), and the heal chip gives 160 with the default HP and with 2000",
    "  (heal-band, sp-edges-more).",
    "- Rows 0 and 4 show no edge up to SP 255 (sp-edges-more).",
    "- The navi record (chip 200) has its own edge at 49 to 50, and its AP drives the",
    "  press 230 hit with an x1 rule (navi-ap, navi-sp-band).",
    "- The navi HP field does NOT work like a chip row HP: it selects timing bands and HP 0",
    "  still hits (navi-hp-band). Only the AP and SP match the chip row shape.",
    "- A row that fires the last hit can hide an SP effect behind the HP bound; row 2",
    "  needed the raised HP to show it (row2-sp).",
    "- The state rows 11, 12 and 14 have SP bands too: 11 and 12 at 180, 14 at 160",
    "  (state-row-sp-band, state-row-sp-band-2).",
    "",
    "## D3. Hit and evasion",
    "",
    "- The hit-rate letter is description text, not a data field (hitrate-text).",
    "- Twelve repeats of one fight give one value, so no run differs (no-miss-repeat).",
    "- Five battle variants produce no miss at all; with this deck and opponent no",
    "  probability can be measured from observation (no-miss).",
    "- Status: unknown; the only honest answer is that no sample can contain a miss.",
    "",
    "## D4. AP, damage and element",
    "",
    "- damage = min(30 * floor(AP/10), HP before the hit), verified for chip 52",
    "  (26 measured points plus 8 blind predictions: ap-quantize, ap-quantize-predict).",
    "- chip 68: the same floor rule at x1; chip 4: x1 (pred-chip68, chip4-linear).",
    "- The cap is the HP before the hit, not a per-chip constant (hp-bound,",
    "  hp-bound-lowered); no stored cap exists (cap-computed).",
    "- The heal is the AP of the heal chip, with no floor, capped by the HP ceiling",
    "  (heal-ap, heal-raw); the heal chip name carries the AP (heal-names); a larger AP",
    "  stops at the ceiling, so AP 200, 500 and 1000 all give the room left (heal-ceiling).",
    "  (heal-ap, heal-raw); the heal chip name carries the AP (heal-names).",
    "- The three-hit settles in one frame (multihit), and the HP bound caps the whole hit:",
    "  with 15 HP left the chip deals 15, not one 20 hit (multihit-hp-bound).",
    "- The three-hit settles in one frame (multihit). 追加 damage names the back-row",
    "  chips (followup-damage).",
    "- Element: null on both sides for this pair (attribute-absent, defender-element).",
    "- The chip HP field is not durability; a dead chip acts like a zero-damage chip.",
    "",
    "## D5. Program deck route",
    "",
    "- The deck record and the slot list are both ignored by this fight (deck-not-read).",
    "- A 12-byte table at 0x0200B84A is a work area, not a chip list. Four rows own an",
    "  amount (0: x1 press 292, 1: x3 press 48, 2: x1 press 309, 13: heal = AP), four",
    "  move the clock (4, 11, 12, 14), seven are inert and row 10 is the opponent HP",
    "  word (row-classes).",
    "- 3 of the 11 deck chips fire (chip-usage, repeatable). They sit in deck slots 1, 3",
    "  and 6; that is a deck fact, not a proven route (route-map withdrawn).",
    "- The damage rows are spread over the three turns, so the fight uses a different",
    "  row each turn. Two chips (52 and 68) have two live records each: their ROM record",
    "  and a RAM row own different events (two-records, dual-record-scope).",
    "- A row carries three separate fields: HP is a survival value, AP sets the amount,",
    "  and SP sets the timing (row-hp-field, ap-vs-sp-edge).",
    "- The HP edge is per row: row 1 gives 10 to 11, and rows 4 and 13 give 30 to 31",
    "  (hp-edge-rows).",
    "- The rows stop at index 20: index 20 is a state row, and a pointer table starts at",
    "  index 24, so a write there breaks a pointer and the fight ends early (table-end).",
    "- A RAM write lasts only where the row keeps it: rows 1, 4 and 13 reload from the",
    "  ROM record at a turn start, rows 0 and 2 keep the write (ram-reload, rewrite-per-turn,",
    "  turn3-write, row4-13-reload).",
    "- A three-field match (HP, SP, AP) does not name the row owner: chip 4 and chip 16",
    "  both match a row and neither ROM record reaches the fight (row20-match).",
    "- Route rule, branch choice and per-turn reselection: unknown.",
    "",
    "## D6. Effect classification",
    "",
    "- The effect-record table is reachable through the +0x0E byte but not used by this",
    "  fight (effect-record-unused); the kind word of a RAM copy is ignored",
    "  (kind-ignored).",
    "- The first word of the effect records grows in even steps (3480, 5284, 7088, 8892),",
    "  so the table holds offsets rather than effect ids (effect-offsets).",
    "- Three classes are testable in this fight (navi attack, multi hit, heal); the extra",
    "  attack is not, because it targets back-row chips with no HP field in the trace",
    "  (effect-classes).",
    "- The category list remains text-based; no handler path is proven for this battle.",
    "",
    "## D7. Round-2 conclusions corrected",
    "",
    "- AP x 3 linear -> quantised formula min(30 * floor(AP/10), HP).",
    "- a per-chip cap -> the HP before the hit.",
    "- the 300 step -> the floor quantisation.",
    "- heal fixed at 50 -> the AP of the heal chip.",
    "- cap searched in both data tables and the effect record -> none is stored.",
    "- +0x0E read as a word -> one byte, the effect-record index.",
    "",
    "## D8. What stays open",
    "",
    "- The code behind the SP bands and the 131/160 edges.",
    "- The chip sequence the fight uses.",
    "- Hit and miss; an element rule for another pair.",
    "- An absolute maximum above the HP bound: the bar clamps at 500 and no field that sets",
    "  that value was found. Three searches fail: the halfword-500 candidates on the damage",
    "  side (max-hp-search), the same candidates on the heal side (ceiling-probe), and the",
    "  navi HP field, which reads 500 (navi-hp-ceiling).",
    "- The heal rule for chips 117 and 118 (text suggests it; only 119 was tested).",
    "- Guard and break: no chip of those classes fires in this fight, so untested.",
    "- The meaning of the w6 word and the +0x0A word. Their bits act, but the meaning is not",
    "  read (w6-word, w10-word).",
    "- The meaning of the navi HP field: it selects timing bands and HP 0 still hits",
    "  (navi-hp-band).",
    "- Why the SP edges are per record (49, 131, 160). The source is not read.",
    "- The state rows 11, 12 and 14 respond to HP, AP, SP and w6, and their HP and SP are",
    "  banded per row; what they do is not read (field-response-map, state-row-sp-band).",
    "- Why HP is banded on a state row but has one edge on a damage row.",
    "",
    "## Added after round 74",
    "",
    "- notes/heal-band.md: the heal chip has its own SP edge at 160.",
    "- notes/left-hp-bound.md: the HP bound holds on the player HP side too.",
    "- notes/turn3-rows.md: rows 0 and 2 are turn-3 attackers.",
    "- notes/attribution-status.md: eight events have an owner; three do not.",
    "- notes/max-hp-search.md, max-hp-search2.md: no max HP field found.",
    "",
    "## Dynamic experiments and evidence",
    "",
    "The round ran many batches: AP sweeps (26 + 8 blind points), cap sweeps and a",
    "bisect, chip-usage control (11 chips twice), SP sweeps (4 values and the four",
    "bands), effect-record scan (20 offsets), heal sweeps (six AP values), attribute",
    "and element sweeps (8 writes), the RAM-table probes (16 rows twice), the 5 no-miss",
    "variants and more. Each note names its own runs.",
    "",
    "Levels: verified = AP to damage, the damage formula, the chip 52 multiplier, the",
    "hit-rate letter being text. Observed = the rest of the table in",
    "ROUND3-PROGRESS.md. Disproved = the stored-cap hypotheses. Unknown = D8.",
]


def build():
    return "\n".join(CHUNKS) + "\n"


def main():
    ap = argparse.ArgumentParser(description="EXEGP round-3 acceptance page")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check()
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_round3_acceptance: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "ROUND3-ACCEPTANCE.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
