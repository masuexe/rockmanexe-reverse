#!/usr/bin/env python3
"""A89J round 22: Navi 201 hit, miss, heal and the 145 Barrier.

Only disposable copies of the ROM and the test save are used.  The script
writes one JSON sample.  Frame N means the key mask for N was set, then one
runFrame call returned, so c.frames() reads N afterwards.
"""
import argparse
import json
import os
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exegp_dyn as dyn
import exegp_round17_capture as r17

BASE = 0x0200B83C
WORD = 0x020070F8
BLOCK = 0x0200B810
TURN = 0x0200B82C
GAUGE = 0x0200B99A
DEFL = 0x0200B818
DEFR = 0x0200B819
HPL = 0x0200B832
HPR = 0x0200B8C2
PATHS = (0x0200B953, 0x0200B95B)
A0 = 2420
PERIOD = 31
LIMIT = 30000
EMPTY = [0] * 9
BAR = [145] + [0] * 8


def draw(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def adv(x, n):
    for _ in range(n):
        x = draw(x)
    return x


def drawing(a, b, limit=40):
    x = a
    for n in range(limit + 1):
        if x == b:
            return n
        x = draw(x)
    return None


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


def catalog(rom, chip):
    return struct.unpack_from("<6HBB", rom, 0x2A1AE0 + 16 * chip)


def install(c, rom, left, right):
    for side, spec in enumerate((left, right)):
        ids = [spec["navi"]] + list(spec["grid"]) + list(spec["sockets"])
        for slot, chip in enumerate(ids):
            if slot == 0:
                c.w8(DEFL + side, catalog(rom, chip)[7])
            if chip:
                row = catalog(rom, chip)
                values = [chip | (row[6] << 8), row[0], row[1], row[2], row[4], 0]
            else:
                values = [0] * 6
            rec = 12 * side + slot - 1
            for j, value in enumerate(values):
                c.w16(BASE + 12 * rec + 2 * j, value)


def rows(c):
    rawb = c.ebytes(BASE - 12, 288)
    return [list(struct.unpack_from("<HH", rawb, 12 * i + 2)) for i in range(24)]


def snap(c):
    return {"frame": c.frames(),
            "word": c.r16(WORD),
            "stage": c.ebytes(BLOCK, 4).hex(),
            "turn": c.r8(TURN),
            "gauge": [c.r8(GAUGE), c.r8(GAUGE + 1)],
            "defense": [c.r8(DEFL), c.r8(DEFR)],
            "rec": rows(c)}


def write_field(c, spec):
    addr = spec["address"]
    width = spec["width"]
    before = list(c.ebytes(addr - 1, width + 2))
    if width == 1:
        c.w8(addr, spec["value"])
    elif width == 2:
        c.w16(addr, spec["value"])
    else:
        c.w32(addr, spec["value"])
    after = list(c.ebytes(addr - 1, width + 2))
    changed = [i for i in range(len(before)) if before[i] != after[i]]
    if changed:
        assert all(1 <= i <= width for i in changed), ("adjacent byte", spec["field"], changed)
    return {"frame": c.frames(), "address": addr, "width": width,
            "field": spec["field"], "before": before, "value": spec["value"],
            "after": after, "changed": changed, "effective": bool(changed)}


def capture(c, seed, writes):
    ini = snap(c)
    initial = {"frame": ini["frame"], "word": "%04X" % ini["word"],
               "gauge": ini["gauge"], "defense": ini["defense"],
               "paths": [list(c.ebytes(a, 3)) for a in PATHS],
               "paths_pred": paths_of(seed),
               "records": [[i - 1, ini["rec"][i][0], ini["rec"][i][1]] for i in range(24)]}
    prev = ini
    events = []
    for frame in range(A0, LIMIT):
        c.set_keys(1 if (frame - A0) % PERIOD == 0 else 0)
        c.run(1)
        cur = snap(c)
        hp = []
        sp = []
        for i in range(24):
            if prev["rec"][i][0] != cur["rec"][i][0]:
                hp.append([i - 1, prev["rec"][i][0], cur["rec"][i][0]])
            if prev["rec"][i][1] != cur["rec"][i][1]:
                sp.append([i - 1, prev["rec"][i][1], cur["rec"][i][1]])
        if cur["word"] != prev["word"] or hp or sp or cur["gauge"] != prev["gauge"]:
            actor = None
            for row in sp:
                if row[2] < row[1]:
                    actor = row[0]
                    break
            stage = cur["stage"]
            if stage == "03000301":
                kind = "action"
            elif stage == "02000000":
                kind = "restore"
            elif stage.startswith("030002"):
                kind = "selection"
            elif stage.startswith("04"):
                kind = "settle"
            else:
                kind = "stage"
            events.append({"frame": frame, "turn": cur["turn"], "stage": stage,
                           "kind": kind,
                           "word_before": "%04X" % prev["word"],
                           "word_after": "%04X" % cur["word"],
                           "draws": drawing(prev["word"], cur["word"]),
                           "gauge_before": prev["gauge"],
                           "gauge_after": cur["gauge"],
                           "actor": actor,
                           "navi_hp": [cur["rec"][0][0], cur["rec"][12][0]],
                           "chip_hp": hp, "chip_sp": sp,
                           "targets": [list(divmod(i + 1, 12)) for i, _, _ in hp]})
        prev = cur
        settle = cur["stage"].startswith("04")
        ko = cur["rec"][0][0] == 0 or cur["rec"][12][0] == 0
        if settle or ko:
            return {"initial": initial, "events": events, "truncated": False, "writes": writes}
    return {"initial": initial, "events": events, "truncated": True, "writes": writes}


def one(task):
    rom, save, spec = task
    dyn._quiet_stdout()
    with tempfile.TemporaryDirectory() as folder:
        img = shutil.copyfile(rom, Path(folder) / "t.gba")
        sav = shutil.copyfile(save, Path(folder) / "t.sav")
        c = dyn.Core(str(img), str(sav))
        romb = Path(img).read_bytes()
        r17.opening(c, spec["seed"])
        install(c, romb, spec["left"], spec["right"])
        writes = [write_field(c, w) for w in spec.get("writes", [])]
        out = capture(c, spec["seed"], writes)
    out.update({"id": spec["id"], "group": spec["group"],
                "seed": "%04X" % spec["seed"],
                "left": spec["left"], "right": spec["right"]})
    return out


def side(navi, grid=None, sockets=None):
    return {"navi": navi,
            "grid": list(EMPTY if grid is None else grid),
            "sockets": list([0, 0] if sockets is None else sockets)}


def specs():
    out = []
    for seed in (0x1A2B, 0x2B3C):
        out.append({"id": "nat-200-201-%04X" % seed, "group": "natural", "seed": seed,
                    "left": side(200), "right": side(201)})
        out.append({"id": "nat-201-200-%04X" % seed, "group": "natural", "seed": seed,
                    "left": side(201), "right": side(200)})
    out.append({"id": "edge-7704", "group": "natural", "seed": 0x7704,
                "left": side(200), "right": side(201)})
    out.append({"id": "bar201-hit-1A2B", "group": "barrier", "seed": 0x1A2B,
                "left": side(201), "right": side(200, BAR)})
    out.append({"id": "bar201-miss-3F40", "group": "barrier", "seed": 0x3F40,
                "left": side(201), "right": side(200, BAR)})
    out.append({"id": "kill-bar-1A2B", "group": "kill", "seed": 0x1A2B,
                "left": side(201), "right": side(200, BAR),
                "writes": [{"address": HPR, "width": 2,
                            "field": "right_navi_hp", "value": 50}]})
    out.append({"id": "kill-ctl-1A2B", "group": "kill", "seed": 0x1A2B,
                "left": side(201), "right": side(200),
                "writes": [{"address": HPR, "width": 2,
                            "field": "right_navi_hp", "value": 50}]})
    for hp in (349, 350, 351, 399, 400):
        out.append({"id": "heal-%d" % hp, "group": "heal", "seed": 0x1A2B,
                    "left": side(201, BAR), "right": side(200),
                    "writes": [{"address": HPL, "width": 2,
                                "field": "left_navi_hp", "value": hp}]})
    out.append({"id": "chain-1A2B", "group": "chain", "seed": 0x1A2B,
                "left": side(201, [227, 0, 227, 0, 0, 0, 0, 0, 0]), "right": side(200, BAR)})
    out.append({"id": "blind-A", "group": "blind", "seed": 0xA7C3,
                "left": side(200), "right": side(201)})
    out.append({"id": "blind-B", "group": "blind", "seed": 0x5D18,
                "left": side(201), "right": side(200)})
    out.append({"id": "blind-D", "group": "blind", "seed": 0x6B12,
                "left": side(201), "right": side(200, BAR)})
    return out


def main():
    p = argparse.ArgumentParser(description="A89J round 22 capture")
    p.add_argument("--rom", required=True)
    p.add_argument("--save", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    say = dyn._quiet_stdout()
    from concurrent.futures import ProcessPoolExecutor
    todo = specs()
    with ProcessPoolExecutor(max_workers=min(args.workers, 2)) as pool:
        runs = list(pool.map(one, [(args.rom, args.save, s) for s in todo]))
    doc = {"schema": "exegp-r22-roll-1", "rom": "A89J", "field": 0,
           "frame_convention": "set the key mask for frame N, then one runFrame; frame N is the counter after the call",
           "a_pulse": "one frame at 2420 + 31k",
           "event_fields": ["frame", "turn", "stage", "kind", "word_before", "word_after",
                            "draws", "gauge_before", "gauge_after", "actor", "navi_hp",
                            "chip_hp", "chip_sp", "targets"],
           "navi_catalog": {"200": {"hp": 500, "sp": 30, "ap": 50, "accuracy": 97, "defense": 89},
                            "201": {"hp": 400, "sp": 20, "ap": 50, "accuracy": 79, "defense": 95}},
           "chip_catalog": {"145": {"hp": 120, "sp": 200, "ap": 0, "accuracy": 100}},
           "note": "Navi 201 against 200 on both sides, 145 Barrier on one side, HP writes on one Navi",
           "runs": runs}
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(doc, separators=(",", ":")) + chr(10))
    say("wrote %s %d runs" % (args.out, len(runs)))
    for r in runs:
        say("%s %s init %s def %s paths %s writes %d events %d trunc %s" % (
            r["id"], r["seed"], r["initial"]["word"], r["initial"]["defense"],
            r["initial"]["paths"], len(r["writes"]), len(r["events"]), r["truncated"]))


if __name__ == "__main__":
    main()
