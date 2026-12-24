#!/usr/bin/env python3
"""Add the round-22 derived blocks to a raw capture sample.

Input: the capture sample and the frozen prediction file.
Output: the shipped sample with barrier_observed, blind_test and groups.
"""
import argparse
import hashlib
import json
from pathlib import Path


def chip_of(run, rec):
    if rec == -1:
        return run["left"]["navi"]
    if 0 <= rec <= 10:
        return (list(run["left"]["grid"]) + list(run["left"]["sockets"]))[rec]
    if rec == 11:
        return run["right"]["navi"]
    return (list(run["right"]["grid"]) + list(run["right"]["sockets"]))[rec - 12]


def observe(run):
    arms = [e["frame"] for e in run["events"]
            if e["actor"] is not None and -1 <= e["actor"] <= 22
            and chip_of(run, e["actor"]) == 145]
    blank = [e["frame"] for e in run["events"]
             if e["kind"] == "action" and e["draws"] == 1
             and not e["chip_hp"] and not e["chip_sp"]]
    first = None
    if arms:
        for e in run["events"]:
            if e["frame"] > arms[0] and e["kind"] == "action" and e["actor"] in (-1, 11):
                first = {"frame": e["frame"], "actor": e["actor"], "chip_hp": e["chip_hp"]}
                break
    return {"arm_frames": arms, "blank_rows": blank, "first_navi_after_arm": first}


def main():
    ap = argparse.ArgumentParser(description="round 22 sample builder")
    ap.add_argument("--samples", required=True)
    ap.add_argument("--prediction", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    doc = json.loads(Path(a.samples).read_text())
    for run in doc["runs"]:
        run["barrier_observed"] = observe(run)
    doc["barrier_note"] = ("A blank row is an action-stage event with one draw and no HP or SP change. "
                           "The barrier_observed block lists the arm frames, the blank rows and the first Navi action after the arm.")
    doc["blind_test"] = {"prediction": "prediction.json",
                         "sha256": hashlib.sha256(Path(a.prediction).read_bytes()).hexdigest(),
                         "seeds": ["A7C3", "5D18", "6B12"],
                         "frozen": "prediction.json was written before the capture that produced this sample"}
    doc["groups"] = {}
    for run in doc["runs"]:
        doc["groups"][run["group"]] = doc["groups"].get(run["group"], 0) + 1
    Path(a.out).write_text(json.dumps(doc, separators=(",", ":")) + chr(10))
    print("wrote", a.out, len(doc["runs"]), "runs")


if __name__ == "__main__":
    main()
