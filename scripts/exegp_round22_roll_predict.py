#!/usr/bin/env python3
"""Frozen prediction for the A89J round-22 roll runs.

The prediction uses the seed, the catalog rows and the layout only.  Freeze
writes the file before any capture of the blind seeds.
"""
import argparse
import json
from pathlib import Path

NAVI = {200: {"hp": 500, "sp": 30, "ap": 50, "accuracy": 97, "defense": 89},
        201: {"hp": 400, "sp": 20, "ap": 50, "accuracy": 79, "defense": 95}}
BAR = [145] + [0] * 8
EMPTY = [0] * 9


def draw(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def adv(x, n):
    for _ in range(n):
        x = draw(x)
    return x


def paths_of(word):
    x = word
    out = []
    for _ in range(2):
        prev = 0
        row = []
        for r5 in (3, 4, 5):
            x = draw(x)
            prev = prev + (r5 - 2) + (x & 1)
            row.append(prev)
        out.append(row)
    for _ in range(2):
        x = draw(x)
    return out


def step(frame, actor, wb, n, cutoff, target, heal=False, absorbed=False, attack=True):
    wa = adv(wb, n)
    roll = None if cutoff >= 100 else wa % 99 + 1
    hit = True if cutoff >= 100 else roll <= cutoff
    out = {"frame": frame, "actor": actor, "word_before": wb, "word_after": wa,
           "draws": n, "cutoff": cutoff, "roll": roll, "hit": hit,
           "damage": (0 if (not hit or absorbed) else 50) if attack else 0, "target": target,
           "absorbed": bool(absorbed and hit)}
    if heal:
        out["self_heal"] = 50
        out["heal_cap"] = 400
    return out


def model(kind, seed):
    w0 = adv(seed, 8)
    steps = []
    if kind == "nat200":
        steps.append(step(2807, -1, w0, 3, 102, 11))
        steps.append(step(3355, 11, adv(w0, 3), 4, 90, -1, heal=True))
    elif kind == "nat201":
        steps.append(step(2807, 11, w0, 3, 102, -1))
        steps.append(step(3324, -1, adv(w0, 3), 4, 90, 11, heal=True))
    elif kind == "bar":
        if 1 not in paths_of(seed)[1]:
            return model("nat201", seed)
        steps.append(step(2807, 12, w0, 1, 100, None, attack=False))
        steps.append(step(3230, 11, adv(w0, 1), 3, 102, -1))
        steps.append(step(3758, -1, adv(w0, 4), 4, 90, 11, heal=True, absorbed=True))
    elif kind == "heal":
        steps.append(step(2807, 0, w0, 1, 100, None, attack=False))
        steps.append(step(3230, 11, adv(w0, 1), 3, 102, -1, absorbed=True))
        steps.append(step(3758, -1, adv(w0, 4), 4, 90, 11, heal=True))
    else:
        raise ValueError(kind)
    return {"initial_word": w0, "paths": paths_of(seed), "steps": steps}


BLIND = [("blind-A", "nat200", 0xA7C3),
         ("blind-B", "nat201", 0x5D18),
         ("blind-D", "bar", 0x6B12)]
DIVERGENCE = {"id": "blind-C", "seed_hex": "C4E7",
              "predicted": "frame 2807 actor 12 draws 1 (145 arm)",
              "actual": "frame 2807 actor 11 draws 3 (200 attack)",
              "cause": "turn-1 right path [2,5,9] excludes slot 1; 145 is not selected in turn 1",
              "fix": "add the path gate to the model and use blind-D"}


def build():
    rows = []
    for rid, kind, seed in BLIND:
        row = {"id": rid, "kind": kind, "seed_hex": "%04X" % seed}
        row.update(model(kind, seed))
        rows.append(row)
    return {"schema": "exegp-r22-roll-prediction-1", "rom": "A89J", "field": 0,
            "model": "initial word = adv(seed, 8); paths from the seed; hit = roll <= 100 + accuracy - defense; a 145 arms only when the turn-1 path includes slot 1",
            "runs": rows, "divergence": DIVERGENCE}


def main():
    p = argparse.ArgumentParser(description="Round 22 frozen prediction")
    p.add_argument("--mode", choices=["freeze", "show"], default="freeze")
    p.add_argument("--out", default="")
    a = p.parse_args()
    doc = build()
    for row in doc["runs"]:
        print(row["id"], row["seed_hex"], "init", row["initial_word"],
              "paths", row["paths"],
              [(s["frame"], s["actor"], s["draws"], s["roll"], s["hit"], s["damage"])
               for s in row["steps"]])
    if a.mode == "freeze":
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(json.dumps(doc, indent=1) + chr(10))
        print("wrote", a.out)


if __name__ == "__main__":
    main()
