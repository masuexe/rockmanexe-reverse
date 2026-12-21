#!/usr/bin/env python3
"""EXEGP (A89J) round 4: natural battle entry replay and trace diff.

This tool drives the round-4 natural entry from a save copy:
  exegp_dyn.replay -> 18 A -> chip folder -> B, A, A -> wait 841 -> battle start.
It writes a JSON trace and a per-frame input log. It does not write memory.

  python3 scripts/exegp_r4_replay.py --rom ROM --save SAVE --out trace.json
  python3 scripts/exegp_r4_replay.py --diff a.json b.json

Need: libmgba.so.0.10.2 (the exegp_dyn dependency) and an A89J ROM.
Both files are hashed before and after; a changed file is an error.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exegp_dyn  # noqa: E402


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def state(c):
    return {
        "frame": c.frames(),
        "record": c.ebytes(0x020070F0, 4).hex(),
        "q469c": c.r8(0x020070F0 + 0x469C),
        "q469d": c.r8(0x020070F0 + 0x469D),
        "word": c.ebytes(0x0200B810, 4).hex(),
        "hp": [c.r16(0x0200B832), c.r16(0x0200B8C2)],
        "turn": c.r16(0x0200B82C),
    }


def natural_route(rom, save, fight=0):
    """Run the natural route from a save copy. Return the JSON trace dict."""
    before = {"rom": sha256(rom), "save": sha256(save)}
    c = exegp_dyn.Core(rom, save)
    trace = {"schema": "exegp-r4-replay-v1", "entry": "natural",
             "rom_sha256": before["rom"], "save_sha256_before": before["save"],
             "inputs": [], "transitions": []}

    def add_input(n, keys):
        trace["inputs"].append({"frames": n, "keys": keys})

    def add_state(tag):
        s = state(c)
        s["tag"] = tag
        trace["transitions"].append(s)

    c.run(200)
    add_input(200, "")
    assert c.record() == exegp_dyn.REPLAY_START, "start record " + c.record()
    add_state("after_load")
    for i, (name, hold, want) in enumerate(exegp_dyn.REPLAY_STEPS):
        c.press(name, hold, 30)
        add_input(hold, name)
        add_input(30, "")
        assert c.record() == want, "replay step %d: %s != %s" % (i, c.record(), want)
        add_state("replay_%d_%s" % (i, name))
    c.run(exegp_dyn.REPLAY_WAIT[1])
    add_input(exegp_dyn.REPLAY_WAIT[1], "")
    assert c.record() == exegp_dyn.REPLAY_WAIT[0]
    add_state("replay_wait")
    for i in range(18):
        c.press("A", 1, 30)
        add_input(1, "A")
        add_input(30, "")
    add_state("after_18A")
    assert c.ebytes(0x020070F0, 4).hex() == "11020000" and c.r8(0x020070F0 + 0x469C) == 5
    for k in ["B", "A", "A"]:
        c.press(k, 1, 30)
        add_input(1, k)
        add_input(30, "")
    add_state("after_BAA")
    prev = None
    for i in range(841):
        c.run(1)
        add_input(1, "")
        cur = (c.ebytes(0x020070F0, 4).hex(), c.r8(0x020070F0 + 0x469C),
               c.r8(0x020070F0 + 0x469D), c.ebytes(0x0200B810, 4).hex())
        if cur != prev:
            add_state("tick_%d" % (i + 1))
            prev = cur
    assert c.ebytes(0x0200B810, 4).hex() == "03000117"
    if fight:
        hp0 = (c.r16(0x0200B832), c.r16(0x0200B8C2))
        ev = []
        for i in range(fight):
            c.press("A", 1, 30)
            add_input(1, "A")
            add_input(30, "")
            cur = (c.r16(0x0200B832), c.r16(0x0200B8C2))
            if cur != hp0:
                ev.append({"press": i, "left_delta": cur[0] - hp0[0],
                           "right_delta": cur[1] - hp0[1], "hp": list(cur)})
                hp0 = cur
        trace["hp_events"] = ev
    after = {"rom": sha256(rom), "save": sha256(save)}
    trace["save_sha256_after"] = after["save"]
    if after != before:
        raise SystemExit("source file changed: %s -> %s" % (before, after))
    return trace


def diff_traces(a, b):
    """Compare two trace dicts; print the first divergence. Return 0 if equal."""
    ta, tb = a.get("transitions", []), b.get("transitions", [])
    for i in range(max(len(ta), len(tb))):
        x = ta[i] if i < len(ta) else None
        y = tb[i] if i < len(tb) else None
        if x != y:
            print("first divergence at transition %d" % i)
            print("  a:", json.dumps(x, sort_keys=True))
            print("  b:", json.dumps(y, sort_keys=True))
            if x and y:
                for k in sorted(set(x) | set(y)):
                    if x.get(k) != y.get(k):
                        print("  field %s: %r != %r" % (k, x.get(k), y.get(k)))
            return 1
    ea, eb = a.get("hp_events"), b.get("hp_events")
    if ea != eb:
        print("hp_events differ")
        return 1
    print("equal: %d transitions" % len(ta))
    return 0


def main():
    ap = argparse.ArgumentParser(description="EXEGP round-4 natural battle entry replay")
    ap.add_argument("--rom", help="A89J ROM path")
    ap.add_argument("--save", help="a disposable save copy")
    ap.add_argument("--out", help="write the JSON trace here")
    ap.add_argument("--fight", type=int, default=0, help="A presses after the battle start")
    ap.add_argument("--diff", nargs=2, metavar=("A", "B"), help="compare two trace JSON files")
    args = ap.parse_args()
    if args.diff:
        a = json.loads(Path(args.diff[0]).read_text())
        b = json.loads(Path(args.diff[1]).read_text())
        return diff_traces(a, b)
    if not (args.rom and args.save):
        ap.error("--rom and --save are required")
    trace = natural_route(args.rom, args.save, args.fight)
    text = json.dumps(trace, indent=1, sort_keys=True)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
        print("wrote %s (%d bytes)" % (args.out, len(text)))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
