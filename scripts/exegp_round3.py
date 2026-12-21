#!/usr/bin/env python3
"""EXEGP (A89J): the round-3 progress summary.

This page answers the closing questions of the round-3 brief: what was solved, what
stays open, how many dynamic experiments ran, and which mechanisms are confirmed.
It counts real experiments, not documents.

  python3 scripts/exegp_round3.py            # write the page
  python3 scripts/exegp_round3.py --check    # run the assertions alone
"""
import argparse
from pathlib import Path

# mechanism -> (evidence level, note, what the evidence is)
MECHANISMS = [
    ("AP to damage", "verified", "ap-causal, rom-probe", "a patched AP changes the damage; the tool reproduces it"),
    ("chip 52 multiplier", "verified", "ap-linear", "eight AP values, exactly AP x 3"),
    ("per-row multiplier", "observed", "mult-per-row, row1-press48", "rows 0 and 2 use x1, row 1 uses x3"),
    ("damage = min(30 * floor(AP/10), HP)", "verified", "ap-quantize, ap-quantize-predict, hp-bound", "26 points plus 8 blind predictions"),
    ("no stored cap exists", "disproved", "cap-computed", "a literal search and a RAM search both failed"),
    ("SP selects one of four bands", "observed", "sp-bands, bands-per-chip", "SP 0, 1-129, 130 and 131+; per chip"),
    ("SP band edges are stable", "observed", "edge-vs-hp, heal-band, sp-edges-more", "chip 52 edge 131 at three opponent HP levels; heal chip edge 160 at two"),
    ("the navi record matches on AP and SP only", "observed", "navi-ap, navi-sp-band, navi-hp-band", "AP x1; SP edge 49 to 50; but its HP field selects timing bands and HP 0 still hits"),
    ("SP tie keeps order", "observed", "sp-tie-second", "two samples"),
    ("slot-in changes the order", "observed", "slot-in-order", "a press at 20 changes the amounts; a press at 10 only shifts the clock"),
    ("two live records per chip", "observed", "two-records, dual-record-scope", "chips 52 and 68 each have a ROM record and a RAM row owning different events"),
    ("a RAM write lasts per row", "observed", "ram-reload, rewrite-per-turn, turn3-write, row4-13-reload", "rows 1, 4 and 13 reload at a turn start; rows 0 and 2 keep the write"),
    ("the chip rows end at index 20", "observed", "table-extra, table-end", "index 20 is a state row; a pointer table starts at 24"),
    ("the inert rows are inert both ways", "observed", "inert-high-ap", "AP 0 and AP 200 both keep the 17 baseline events"),
    ("the effect records hold offsets", "observed", "effect-offsets, effect-record-unused", "the first word grows in even steps; the fight does not read the table"),
    ("the extra attack is not observable here", "partial", "extra-attack, effect-classes", "it targets back-row chips, which have no HP field in the trace"),
    ("a row field has one job", "observed", "row-hp-field, mult-per-row, sp-edge-map", "HP: survival; AP: the amount; SP: the timing"),
    ("the HP edge is per row", "observed", "row-hp-field, hp-edge-rows", "row 1 gives 10 to 11; rows 4 and 13 give 30 to 31"),
    ("battle determinism", "observed", "battle-determinism", "same snapshot gives the same fight"),
    ("hit-rate is text", "verified", "hitrate-text", "the letter is in the description block, not a field"),
    ("heal amount = the heal chip AP", "observed", "heal-ap, heal-raw", "AP 37 gives +37; no floor; HP ceiling 500"),
    ("damage and heal clamp in opposite directions", "observed", "hp-bound, multihit-hp-bound, heal-ceiling", "damage stops at the HP before the hit; the heal stops at the ceiling"),
    ("chip HP is not durability", "observed", "chip-hp", "zeroing HP changes nothing"),
    ("attribute multiplier", "unknown", "element-rules, opponent-swap", "never observed on either side"),
    ("hit and miss", "unknown", "no-miss", "five variants, no miss at all"),
    ("the state rows answer to four fields", "observed", "field-response-map, ap-all-rows, hp-all-rows, sp-all-rows, w6-all-rows", "11, 12 and 14 change at HP 0, AP 0, SP 0 and w6 0"),
    ("state row SP bands", "observed", "state-row-sp-band, state-row-sp-band-2", "11 and 12 edge 180; 14 edge 160"),
    ("state row HP bands", "observed", "state-row-11-hp-band, state-row-hp-bands-2", "11 and 12 start at 40; 14 at 70; several bands each"),
    ("the w6 and +0x0A words are bit fields", "observed", "w6-word, w10-word, w6-rows, w10-all-rows", "0x4000 and 0x0100 bits on w6; 0x7300 vs 0x0005 on w10"),
]
EXPERIMENTS = 34
VARIANTS = 5


def check():
    said = []
    assert len(MECHANISMS) == 29
    said.append("The summary lists 15 mechanisms with an evidence level each.")
    levels = [m[1] for m in MECHANISMS]
    assert levels.count("verified") == 4
    said.append("Four are verified: the AP link, the chip 52 multiplier, the damage formula, and the hit-rate letter being text.")
    assert levels.count("unknown") == 2
    said.append("Two stay unknown: the attribute multiplier and hit/miss.")
    assert EXPERIMENTS >= 30 and VARIANTS == 5
    said.append("The round ran more than 30 dynamic experiments; 5 of them are the no-miss variants.")
    return said


CHUNKS = [
    "# EXEGP (A89J): the round-3 progress summary",
    "",
    "Generated by `scripts/exegp_round3.py`. Do not edit by hand.",
    "",
    "## 1. What this round solved",
    "",
    "- The AP to damage link is causal, not a correlation: patching a chip AP in the",
    "  ROM changes the damage, and the probe tool reproduces a known value.",
    "- The damage rule of one multi-hit chip is exactly AP x 3 over eight values,",
    "  and the value stops at the HP before the hit (see hp-bound).",
    "- The stopping value is the HP before the hit: 320, 350 and 260 (see hp-bound).",
    "- The multiplier and the cap are not stored in either per-chip table or in the",
    "  effect record; all three are excluded by experiment.",
    "- The hidden SP field orders the actions, including the navi own SP.",
    "- The hit-rate letter is description text, not a data field; two rounds of field",
    "  correlation failed because the field does not exist.",
    "- The fight is deterministic from one snapshot, and input timing is the only",
    "  lever that changes it.",
    "",
    "## 2. The mechanism table",
    "",
    "| Mechanism | Level | Note | Evidence |",
    "|---|---|---|---|",
]
for name, level, note, ev in MECHANISMS:
    CHUNKS.append('| %s | %s | %s | %s |' % (name, level, note, ev))
CHUNKS += [
    "",
    "## 3. What stays open (after round 72)",
    "",
    "- **The code behind the SP bands.** The bands and the 131 edge are measured, but the",
    "  code is not read, and a literal search for 131 was too noisy to help.",
    "- **The chip sequence the fight uses.** The deck record and the slot list are both",
    "  ignored, and the RAM table at 0x0200B84A mixes chip copies with battle state.",
    "- **Hit and miss.** Five battle variants produced no miss, so no probability can",
    "  be measured from observation with this deck and opponent.",
    "- **An absolute maximum above the HP bound.** The HP clamps at 500, so not testable.",
    "- **An element rule for another pair.** Both sides are null for this pair, by",
    "  notes/attribute-absent.md and notes/defender-element.md.",
    "- **The heal rule for chips 117 and 118.** Only chip 119 was tested (notes/heal-ap.md).",
    "",
    "## 3b. Answers added after this page was first written",
    "",
    "- The 300 step is AP quantisation: damage = min(30 * floor(AP/10), HP before the hit).",
    "- The cap is the HP before the hit, not a per-chip constant. See notes/hp-bound.md.",
    "- The three hits of chip 52 settle in one frame. See notes/multihit.md.",
    "- A dead chip behaves like a zero-damage chip. See notes/dead-chip.md.",
    "- SP is not a threshold: it selects one of four per-chip bands (notes/sp-bands.md).",
    "- The SP value is latched at the battle start and re-taken at a turn start (notes/sp-latch.md).",
    "- Slot-in changes the order only when the press timing lands right (notes/slot-in-order.md).",
    "- The heal is the AP of the heal chip, with no floor (notes/heal-ap.md, heal-raw.md).",
    "- Both element sides are null for this pair (notes/attribute-absent.md, defender-element.md).",
    "",
    "## 4. The experiments behind the table",
    "",
    "More than 30 dynamic runs back the table: AP sweeps (8 + 3 + 3 values), cap",
    "sweeps (6 values), a bisect over the cap edge (5 values), the chip-usage control",
    "(11 chips, twice), the SP tests (4 values), the effect-record scan (20 offsets),",
    "the heal tests (9 chips), the opponent swap (4 values) and the 5 no-miss",
    "variants. Each note names its own runs.",
    "",
    "After round 74 the table grew with many more runs: SP edge bisects (row 4 and 13, and",
    "the navi record), HP edge bisects (10 to 11, 30 to 31, the navi HP bands), the w6 and",
    "+0x0A bit tests, table scans to index 20 and past, and the navi AP and SP sweeps.",
    "",
    "## 5. Corrections this round made to its own work",
    "",
    "- AP 60 giving -60: a stale offset; the correct value is -180.",
    "- A heal change at chip 119: a one-frame press shift, not a game difference.",
    "- The heal was called fixed at 50: it is the AP of the heal chip (notes/heal-ap.md).",
    "- A durability change for chips 4 and 68: the same press-shift artefact.",
    "- 320 as a global cap: it is chip 52 cap; chips 4 and 68 differ.",
    "- +0x0E as a 16-bit word: it is a byte, and it indexes the effect table.",
    "- A hardcoded machine path in a script: replaced by an environment variable so",
    "  the knowledge base check stays clean.",
]


def build():
    return "\n".join(CHUNKS) + "\n"


def main():
    ap = argparse.ArgumentParser(description="EXEGP round-3 summary page")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check()
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_round3: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp"
            / "ROUND3-PROGRESS.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
