#!/usr/bin/env python3
"""Offline checker for the A89J round-22 roll sample.

The checker reads samples.json and prediction.json from one directory.
It recalculates the seed state, the word chain, the 24 record HP and SP
tracks, actor, targets, gauge, turn and frame order, the barrier
observations and the blind predictions.  Use --tamper to run the negative
tests on temporary copies.
"""
import argparse
import copy
import hashlib
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

NAVI = {200: {"hp": 500, "sp": 30, "ap": 50, "accuracy": 97, "defense": 89},
        201: {"hp": 400, "sp": 20, "ap": 50, "accuracy": 79, "defense": 95}}
CHIP = {145: {"hp": 120, "sp": 200, "ap": 0, "accuracy": 100},
        227: {"hp": 350, "sp": 10, "ap": 10, "accuracy": 100}}
GROUPS = {"natural": 5, "barrier": 2, "kill": 2, "heal": 5, "chain": 1, "blind": 3}
BLIND = ["blind-A", "blind-B", "blind-D"]
STAGE = {"03000301": "action", "02000000": "restore", "03000201": "selection", "04000301": "settle"}
EXPECT = [
    ("natural", "nat-200-201-1A2B"), ("natural", "nat-201-200-1A2B"),
    ("natural", "nat-200-201-2B3C"), ("natural", "nat-201-200-2B3C"),
    ("natural", "edge-7704"),
    ("barrier", "bar201-hit-1A2B"), ("barrier", "bar201-miss-3F40"),
    ("kill", "kill-bar-1A2B"), ("kill", "kill-ctl-1A2B"),
    ("heal", "heal-349"), ("heal", "heal-350"), ("heal", "heal-351"),
    ("heal", "heal-399"), ("heal", "heal-400"), ("chain", "chain-1A2B"),
    ("blind", "blind-A"), ("blind", "blind-B"), ("blind", "blind-D"),
]


def fail(msg):
    raise AssertionError(msg)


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


def rec_map(run):
    return {row[0]: [row[1], row[2]] for row in run["initial"]["records"]}


def chip_at(run, rec):
    if rec == -1:
        return run["left"]["navi"]
    if 0 <= rec <= 10:
        return (list(run["left"]["grid"]) + list(run["left"]["sockets"]))[rec]
    if rec == 11:
        return run["right"]["navi"]
    if 12 <= rec <= 22:
        return (list(run["right"]["grid"]) + list(run["right"]["sockets"]))[rec - 12]
    fail("record outside range %r" % (rec,))


def act_slot(rec):
    if rec in (-1, 11):
        return None
    if 0 <= rec <= 8:
        return (0, rec + 1)
    if 12 <= rec <= 20:
        return (1, rec - 11)
    fail("actor slot outside ordinary slots %r" % (rec,))


def observed(run):
    arms = [e["frame"] for e in run["events"]
            if e["actor"] is not None and -1 <= e["actor"] <= 22
            and chip_at(run, e["actor"]) == 145]
    blanks = [e["frame"] for e in run["events"]
              if e["kind"] == "action" and e["draws"] == 1
              and not e["chip_hp"] and not e["chip_sp"]]
    first = None
    if arms:
        for e in run["events"]:
            if e["frame"] > arms[0] and e["kind"] == "action" and e["actor"] in (-1, 11):
                first = {"frame": e["frame"], "actor": e["actor"], "chip_hp": e["chip_hp"]}
                break
    return {"arm_frames": arms, "blank_rows": blanks, "first_navi_after_arm": first}


def check_identity(samples, pred):
    if samples.get("schema") != "exegp-r22-roll-1":
        fail("schema")
    if samples.get("rom") != "A89J" or samples.get("field") != 0:
        fail("rom or field")
    runs = samples["runs"]
    ids = [r["id"] for r in runs]
    if len(ids) != len(set(ids)):
        fail("duplicate id")
    if [(r["group"], r["id"]) for r in runs] != EXPECT:
        fail("probe identity list")
    counts = {}
    for r in runs:
        counts[r["group"]] = counts.get(r["group"], 0) + 1
    if counts != GROUPS or samples.get("groups") != GROUPS:
        fail("group counts %r" % counts)
    stats = set()
    for r in runs:
        if len(r["seed"]) != 4 or r["seed"] != r["seed"].upper():
            fail("seed format " + r["id"])
        key = (r["seed"], r["group"], r["left"]["navi"], tuple(r["left"]["grid"]),
               tuple(r["left"]["sockets"]), r["right"]["navi"], tuple(r["right"]["grid"]),
               tuple(r["right"]["sockets"]),
               tuple(w["value"] for w in r["writes"]))
        if key in stats:
            fail("duplicate probe %r" % (key,))
        stats.add(key)
    if len(set(r["seed"] for r in runs if r["group"] == "blind")) != 3:
        fail("duplicate blind seed")
    if sorted(x["id"] for x in pred["runs"]) != sorted(BLIND):
        fail("prediction ids")
    for r in runs:
        if r["group"] in ("heal", "kill") and len(r["writes"]) != 1:
            fail("write count " + r["id"])
        if r["group"] not in ("heal", "kill") and r["writes"]:
            fail("unexpected write " + r["id"])


def check_initial(run):
    ini = run["initial"]
    seed = int(run["seed"], 16)
    if ini["frame"] != 2419:
        fail("initial frame " + run["id"])
    if int(ini["word"], 16) != adv(seed, 8):
        fail("initial word " + run["id"])
    if ini["paths"] != paths_of(seed):
        fail("paths " + run["id"])
    if ini["paths_pred"] != ini["paths"]:
        fail("paths_pred " + run["id"])
    if ini["gauge"] != [0, 0]:
        fail("gauge " + run["id"])
    if ini["defense"] != [NAVI[run["left"]["navi"]]["defense"], NAVI[run["right"]["navi"]]["defense"]]:
        fail("defense " + run["id"])
    rows = ini["records"]
    if len(rows) != 24 or [x[0] for x in rows] != list(range(-1, 23)):
        fail("record ids " + run["id"])
    for x in rows:
        if len(x) != 3:
            fail("record row " + run["id"])
    got = rec_map(run)
    want = {}
    for side, spec in ((0, run["left"]), (1, run["right"])):
        ids = [spec["navi"]] + list(spec["grid"]) + list(spec["sockets"])
        for slot, chip in enumerate(ids):
            rec = 12 * side + slot - 1
            if slot == 0:
                want[rec] = [NAVI[chip]["hp"], NAVI[chip]["sp"]]
            elif chip:
                if chip not in CHIP:
                    fail("unknown chip %r" % (chip,))
                want[rec] = [CHIP[chip]["hp"], CHIP[chip]["sp"]]
            else:
                want[rec] = [0, 0]
    for w in run["writes"]:
        if w["field"] == "left_navi_hp":
            want[-1][0] = w["value"]
        elif w["field"] == "right_navi_hp":
            want[11][0] = w["value"]
        else:
            fail("write field " + run["id"])
    if got != want:
        fail("initial records " + run["id"])


def check_writes(run):
    for w in run["writes"]:
        if w["frame"] != 2419:
            fail("write frame " + run["id"])
        if w["width"] != 2:
            fail("width " + run["id"])
        if len(w["before"]) != 4 or len(w["after"]) != 4:
            fail("byte window " + run["id"])
        if w["before"][0] != w["after"][0] or w["before"][3] != w["after"][3]:
            fail("adjacent byte " + run["id"])
        if int.from_bytes(bytes(w["after"][1:3]), "little") != w["value"]:
            fail("write value " + run["id"])
        if w["field"] == "left_navi_hp":
            if w["address"] != 0x0200B832:
                fail("address " + run["id"])
            base = NAVI[run["left"]["navi"]]["hp"]
        elif w["field"] == "right_navi_hp":
            if w["address"] != 0x0200B8C2:
                fail("address " + run["id"])
            base = NAVI[run["right"]["navi"]]["hp"]
        else:
            fail("write field " + run["id"])
        if int.from_bytes(bytes(w["before"][1:3]), "little") != base:
            fail("write before " + run["id"])
        same = int.from_bytes(bytes(w["before"][1:3]), "little") == w["value"]
        ch = [i for i in (1, 2) if w["before"][i] != w["after"][i]]
        if ch != w["changed"] or w["effective"] != bool(ch):
            fail("changed list " + run["id"])
        if same != (not ch):
            fail("write change flag " + run["id"])


def check_events(run):
    ini = run["initial"]
    rows = ini["records"]
    hp = {x[0]: x[1] for x in rows}
    sp = {x[0]: x[2] for x in rows}
    base_sp = dict(sp)
    cap_hp = {}
    cap_sp = {}
    for rec in range(-1, 23):
        if rec == -1:
            n = NAVI[run["left"]["navi"]]
        elif rec == 11:
            n = NAVI[run["right"]["navi"]]
        else:
            n = CHIP.get(chip_at(run, rec), {"hp": 0, "sp": 0})
        cap_hp[rec] = n["hp"]
        cap_sp[rec] = n["sp"]
    cur = [list(ini["paths"][0]), list(ini["paths"][1])]
    w = int(ini["word"], 16)
    g = list(ini["gauge"])
    turn = 1
    prev_frame = None
    for i, e in enumerate(run["events"]):
        f = e["frame"]
        if i == 0:
            if f != 2807:
                fail("first frame %s %d" % (run["id"], f))
        elif f <= prev_frame:
            fail("frame order %s %d" % (run["id"], i))
        prev_frame = f
        if e["kind"] == "selection":
            turn += 1
        if e["turn"] != turn:
            fail("turn order %s %d %d %d" % (run["id"], i, e["turn"], turn))
        if STAGE.get(e["stage"]) != e["kind"]:
            fail("stage kind %s %d" % (run["id"], i))
        wb = int(e["word_before"], 16)
        wa = int(e["word_after"], 16)
        if e["kind"] == "selection":
            cur = paths_of(wb)
        if e["actor"] is not None:
            hit_slot = act_slot(e["actor"])
            if hit_slot is not None and hit_slot[1] not in cur[hit_slot[0]]:
                fail("actor not in path %s %d actor %d slot %d" % (
                    run["id"], i, e["actor"], hit_slot[1]))
        if wb != w:
            fail("word chain %s %d" % (run["id"], i))
        if adv(wb, e["draws"]) != wa:
            fail("draw count %s %d" % (run["id"], i))
        if e["gauge_before"] != g:
            fail("gauge chain %s %d" % (run["id"], i))
        if e["kind"] in ("action", "settle") and e["actor"] is not None:
            want = [min(100, g[0] + 5), min(100, g[1] + 5)]
        else:
            want = g
        if e["gauge_after"] != want:
            fail("gauge step %s %d" % (run["id"], i))
        for rec, before, after in e["chip_hp"]:
            if hp.get(rec) != before:
                fail("chip hp before %s %d %r" % (run["id"], i, rec))
            if after < 0 or after > cap_hp[rec] or before < 0 or before > cap_hp[rec]:
                fail("chip hp range %s %d %r %r" % (run["id"], i, rec, after))
            if after == before:
                fail("chip hp no change %s %d %r" % (run["id"], i, rec))
            hp[rec] = after
        for rec, before, after in e["chip_sp"]:
            if sp.get(rec) != before:
                fail("chip sp before %s %d %r" % (run["id"], i, rec))
            if after < 0 or after > cap_sp[rec]:
                fail("chip sp range %s %d %r %r" % (run["id"], i, rec, after))
            if after == before:
                fail("chip sp no change %s %d %r" % (run["id"], i, rec))
            if after < before and after != 0:
                fail("chip sp drop not zero %s %d %r %r" % (run["id"], i, rec, after))
            sp[rec] = after
        if len([x[0] for x in e["chip_hp"]]) != len(set(x[0] for x in e["chip_hp"])):
            fail("duplicate chip hp %s %d" % (run["id"], i))
        if len([x[0] for x in e["chip_sp"]]) != len(set(x[0] for x in e["chip_sp"])):
            fail("duplicate chip sp %s %d" % (run["id"], i))
        want_targets = [[(rec + 1) // 12, (rec + 1) % 12] for rec, _, _ in e["chip_hp"]]
        if e["targets"] != want_targets:
            fail("targets %s %d" % (run["id"], i))
        drops = [rec for rec, b, a in e["chip_sp"] if a < b]
        if e["actor"] is None:
            if drops:
                fail("actor none %s %d" % (run["id"], i))
        elif drops != [e["actor"]]:
            fail("actor %s %d" % (run["id"], i))
        if e["kind"] not in ("restore", "settle"):
            for rec, b, a in e["chip_sp"]:
                if a > b:
                    fail("sp increase %s %d %r" % (run["id"], i, rec))
        if e["navi_hp"] != [hp[-1], hp[11]]:
            fail("navi hp %s %d" % (run["id"], i))
        if e["kind"] == "restore" and sp != base_sp:
            fail("restore sp %s %d" % (run["id"], i))
        if e["kind"] == "settle" and e["actor"] is None and sp != base_sp:
            fail("settle sp %s %d" % (run["id"], i))
        w = wa
        g = list(e["gauge_after"])
    last = run["events"][-1] if run["events"] else None
    if last and last["kind"] == "settle" and last["actor"] in (-1, 11):
        killed = 1 if last["actor"] == -1 else 0
        if last["navi_hp"][killed] != 0:
            fail("last ko " + run["id"])
    if not run["events"] or run["events"][-1]["kind"] != "settle":
        fail("settle end " + run["id"])
    if run["truncated"]:
        fail("truncated " + run["id"])


def check_barrier(run):
    got = run.get("barrier_observed")
    want = observed(run)
    if got != want:
        fail("barrier observed " + run["id"])


def check_meta(samples, raw):
    bt = samples.get("blind_test")
    if not isinstance(bt, dict):
        fail("blind_test missing")
    if bt.get("prediction") != "prediction.json":
        fail("blind_test prediction")
    if bt.get("sha256") != hashlib.sha256(raw).hexdigest():
        fail("prediction sha")
    seeds = [r["seed"] for r in samples["runs"] if r["group"] == "blind"]
    if bt.get("seeds") != seeds:
        fail("blind_test seeds")
    if not isinstance(bt.get("frozen"), str) or not bt["frozen"]:
        fail("blind_test frozen")
    if samples.get("event_fields") != ["frame", "turn", "stage", "kind", "word_before",
                                       "word_after", "draws", "gauge_before",
                                       "gauge_after", "actor", "navi_hp", "chip_hp",
                                       "chip_sp", "targets"]:
        fail("event fields")
    if samples.get("navi_catalog") != {"200": NAVI[200], "201": NAVI[201]}:
        fail("navi catalog")


def check_predmeta(pred):
    if pred.get("schema") != "exegp-r22-roll-prediction-1":
        fail("prediction schema")
    if pred.get("rom") != "A89J":
        fail("prediction rom")
    if pred.get("field") != 0:
        fail("prediction field")
    if not isinstance(pred.get("model"), str) or not pred["model"]:
        fail("prediction model")
    if [r["id"] for r in pred["runs"]] != BLIND:
        fail("prediction ids order")


def layout_kind(run):
    ln = run["left"]["navi"]
    rn = run["right"]["navi"]
    if ln == 200 and rn == 201:
        return "nat200"
    if ln == 201 and rn == 200:
        if 145 in run["right"]["grid"]:
            return "bar"
        return "nat201"
    return None


def check_blind(samples, pred):
    import exegp_round22_roll_predict as P
    rows = {r["id"]: r for r in pred["runs"]}
    for b in BLIND:
        run = [r for r in samples["runs"] if r["id"] == b][0]
        row = rows[b]
        if row["seed_hex"] != run["seed"]:
            fail("blind seed " + b)
        if row.get("kind") != layout_kind(run):
            fail("blind layout kind " + b)
        m = P.model(row["kind"], int(row["seed_hex"], 16))
        if row["initial_word"] != m["initial_word"] or row["paths"] != m["paths"]:
            fail("blind recompute " + b)
        if len(row["steps"]) != len(m["steps"]):
            fail("blind step count " + b)
        for s, t in zip(row["steps"], m["steps"]):
            for k in t:
                if s.get(k) != t[k]:
                    fail("blind model %s %s" % (b, k))
        ev = run["events"]
        if len(ev) < len(row["steps"]):
            fail("blind short " + b)
        for i, (s, e) in enumerate(zip(row["steps"], ev)):
            if s["frame"] != e["frame"] or s["actor"] != e["actor"]:
                fail("blind frame %s %d" % (b, i))
            if "%04X" % s["word_before"] != e["word_before"] or "%04X" % s["word_after"] != e["word_after"]:
                fail("blind word %s %d" % (b, i))
            if s["draws"] != e["draws"]:
                fail("blind draws %s %d" % (b, i))
            drop = sum(x[1] - x[2] for x in e["chip_hp"] if x[0] == s.get("target"))
            if drop != s.get("damage", 0):
                fail("blind damage %s %d" % (b, i))
            if s.get("self_heal"):
                rise = sum(x[2] - x[1] for x in e["chip_hp"] if x[0] == e["actor"])
                if rise != s["self_heal"]:
                    fail("blind heal %s %d" % (b, i))


def check_specs(samples):
    import exegp_round22_roll_capture as CAP
    sp = CAP.specs()
    runs = samples["runs"]
    if len(sp) != len(runs):
        fail("spec count")
    for spec, run in zip(sp, runs):
        if spec["id"] != run["id"] or spec["group"] != run["group"]:
            fail("spec id " + run["id"])
        if "%04X" % spec["seed"] != run["seed"]:
            fail("spec seed " + run["id"])
        for side in ("left", "right"):
            a = spec[side]
            b = run[side]
            if (a["navi"] != b["navi"] or list(a["grid"]) != list(b["grid"])
                    or list(a["sockets"]) != list(b["sockets"])):
                fail("spec layout " + run["id"])
        sw = spec.get("writes", [])
        if len(sw) != len(run["writes"]):
            fail("spec writes " + run["id"])
        for x, y in zip(sw, run["writes"]):
            for kk in ("address", "width", "field", "value"):
                if x[kk] != y[kk]:
                    fail("spec write " + run["id"])


def check_all(samples, pred, raw):
    check_identity(samples, pred)
    check_meta(samples, raw)
    check_predmeta(pred)
    check_blind(samples, pred)
    for r in samples["runs"]:
        check_initial(r)
        check_writes(r)
        check_events(r)
        check_barrier(r)
    check_specs(samples)


def load(d):
    d = Path(d)
    sp = d / "samples.json"
    pp = d / "prediction.json"
    if not sp.is_file():
        fail("missing samples.json")
    if not pp.is_file():
        fail("missing prediction.json")
    return json.loads(sp.read_text()), json.loads(pp.read_text()), pp.read_bytes()


def tamper_tests(d):
    samples, pred, raw = load(d)
    bad = []

    def attempt(name, fn):
        s = copy.deepcopy(samples)
        p = copy.deepcopy(pred)
        r = fn(s, p, raw)
        try:
            check_all(s, p, raw if r is None else r)
        except AssertionError:
            bad.append(name)
            return
        raise AssertionError("tamper accepted: " + name)

    def run_of(s, rid):
        return [r for r in s["runs"] if r["id"] == rid][0]

    def t_hp(s, p, raw):
        e = [x for x in s["runs"][0]["events"] if x["frame"] == 3355][0]
        e["chip_hp"][0][2] += 10

    def t_sp(s, p, raw):
        s["runs"][0]["initial"]["records"][0][2] = 1

    def t_chain(s, p, raw):
        s["runs"][0]["events"][0]["word_after"] = "0000"

    def t_initial(s, p, raw):
        s["runs"][0]["initial"]["word"] = "0000"

    def t_del_probe(s, p, raw):
        s["runs"].pop(0)

    def t_targets(s, p, raw):
        s["runs"][0]["events"][1]["targets"] = [[1, 0]]

    def t_chipsp(s, p, raw):
        s["runs"][0]["events"][1]["chip_sp"] = [[11, 888, 777]]

    def t_turn(s, p, raw):
        s["runs"][0]["events"][1]["turn"] = 99

    def t_frame(s, p, raw):
        s["runs"][0]["events"][1]["frame"] = 0

    def t_actor(s, p, raw):
        s["runs"][0]["events"][1]["actor"] = 99

    def t_before(s, p, raw):
        s["runs"][0]["events"][1]["chip_hp"][0][1] = 999

    def t_writeframe(s, p, raw):
        run_of(s, "heal-349")["writes"][0]["frame"] = 0

    def t_writebefore(s, p, raw):
        run_of(s, "heal-349")["writes"][0]["before"][1] = 0

    def t_barrier(s, p, raw):
        run_of(s, "bar201-hit-1A2B")["barrier_observed"]["blank_rows"] = []

    def t_blindmeta(s, p, raw):
        s["blind_test"]["seeds"] = ["A7C3", "5D18", "6B13"]

    def t_pathslot(s, p, raw):
        r = run_of(s, "bar201-hit-1A2B")
        r["right"]["grid"] = [0, 0, 0, 0, 0, 0, 0, 0, 145]
        a = r["initial"]["records"][13]
        b = r["initial"]["records"][21]
        a[1], b[1] = b[1], a[1]
        a[2], b[2] = b[2], a[2]
        for e in r["events"]:
            if e["actor"] == 12:
                e["actor"] = 20
            for row in e["chip_sp"]:
                if row[0] == 12:
                    row[0] = 20

    def t_kosp(s, p, raw):
        s["runs"][0]["events"][-1]["chip_sp"][0][2] = -1

    def t_predschema(s, p, raw):
        p["schema"] = "x"
        new = json.dumps(p, separators=(",", ":")).encode() + bytes([10])
        s["blind_test"]["sha256"] = hashlib.sha256(new).hexdigest()
        return new

    def t_predrom(s, p, raw):
        p["rom"] = "X"
        new = json.dumps(p, separators=(",", ":")).encode() + bytes([10])
        s["blind_test"]["sha256"] = hashlib.sha256(new).hexdigest()
        return new

    def t_predfield(s, p, raw):
        p["field"] = 1
        new = json.dumps(p, separators=(",", ":")).encode() + bytes([10])
        s["blind_test"]["sha256"] = hashlib.sha256(new).hexdigest()
        return new

    def t_both(s, p, raw):
        row = [x for x in p["runs"] if x["id"] == "blind-A"][0]
        st = row["steps"][1]
        st["hit"] = False
        st["damage"] = 0
        st["roll"] = 99
        e = [x for x in run_of(s, "blind-A")["events"] if x["frame"] == 3355][0]
        e["chip_hp"] = [x for x in e["chip_hp"] if x[0] != -1]
        e["navi_hp"] = [500, 400]
        e["targets"] = [[1, 0]]
        new = json.dumps(p, separators=(",", ":")).encode() + bytes([10])
        s["blind_test"]["sha256"] = hashlib.sha256(new).hexdigest()
        return new

    attempt("hp", t_hp)
    attempt("sp", t_sp)
    attempt("chain", t_chain)
    attempt("initial", t_initial)
    attempt("delete probe", t_del_probe)
    attempt("targets", t_targets)
    attempt("chip_sp", t_chipsp)
    attempt("turn", t_turn)
    attempt("frame", t_frame)
    attempt("actor", t_actor)
    attempt("chip_hp before", t_before)
    attempt("write frame", t_writeframe)
    attempt("write before", t_writebefore)
    attempt("barrier observed", t_barrier)
    attempt("blind meta", t_blindmeta)
    attempt("path slot", t_pathslot)
    attempt("ko sp", t_kosp)
    attempt("pred schema", t_predschema)
    attempt("pred rom", t_predrom)
    attempt("pred field", t_predfield)
    attempt("both wrong", t_both)
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "samples.json").write_text(json.dumps(samples))
        try:
            load(tmp)
        except AssertionError:
            bad.append("missing prediction file")
        else:
            raise AssertionError("missing prediction accepted")
    return bad


def main():
    ap = argparse.ArgumentParser(description="round 22 roll checker")
    ap.add_argument("--dir", default=str(HERE.parent / "docs" / "exegp" / "samples" / "round22-roll"))
    ap.add_argument("--tamper", action="store_true")
    a = ap.parse_args()
    samples, pred, raw = load(a.dir)
    check_all(samples, pred, raw)
    print("checked %d runs, %d blind predictions" % (len(samples["runs"]), len(pred["runs"])))
    if a.tamper:
        bad = tamper_tests(a.dir)
        print("tamper rejected: %d %s" % (len(bad), sorted(bad)))


if __name__ == "__main__":
    main()
