#!/usr/bin/env python3
"""Offline checker for the A89J round 22 variable-sword probes.

It validates the sample document from the input definitions and one generic
rule model (draw chain -> branch -> accuracy -> target), not from a copy of
the captured answer table.  It also validates the frozen prediction files
and supports a --tamper self-test.
"""
import argparse
import copy
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

SCHEMA_S = 'exegp-r22-variable-1'
SCHEMA_P = 'exegp-r22-variable-prediction-1'
SCHEMA_F = 'exegp-r22-variable-freeze-1'
WORD = 0x020070F8
BASE = 0x0200B83C
TURN = 0x0200B82C
DEF_R = 0x0200B819
BRANCH = ((70, 65), (80, 72), (90, 72), (180, 74))  # (damage, accuracy)
CUT = tuple(100 + a - 89 for _d, a in BRANCH)
REC_FIELDS = ('id_acc', 'hp', 'sp', 'ap', 'effect', 'zero')
PRED_SEEDS = ['947F', 'A5C6', 'E6FE', 'B020', 'E8E5', 'C3BB']
EXPECT_BASE = {'seed': 'E2EA', 'left': [200, [38, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0]],
               'right_empty': [200, [0] * 9, [0, 0]],
               'right_sparse': [200, [1, 0, 7, 0, 0, 19, 23, 0, 0], [0, 0]]}
STATE_SHA = {
    'empty2806': '7af2a213195b6078a6b68bb587447c9a098e927c8051bfe98d000c4dd12deaa7',
    'sparse3137': '8237385aa9f247e4ac707da80a5bdac5d8d3c4db3d3c44890ba8ec0b8cde4599',
}
OPENING_SHA = '1155d4b80d3259b6dc916e494ef160af819e60b8f1d0dbe9a368311c2dae3ded'

REQUIRED_IDS = ['v38-scan-%02X' % i for i in range(0x20)] + [
    'v38-edge-%d-%s' % (b, s) for b in range(4) for s in ('in', 'out')] + [
    'v38-turn-4', 'v38-def90-75', 'v38-def90-76', 'v38-hp999',
    'v38-ko-180', 'v38-ko-181', 'v38-ko-100'] + [
    'v38-xscan-%02X' % i for i in range(0x10)] + [
    'v38-xbase', 'v38-xidx-0', 'v38-xidx-1', 'v38-xidx-2',
    'v38-xdead-0', 'v38-xempty-0', 'v38-xdead-1', 'v38-xempty-1', 'v38-xsp0-1']

MEASURED = ('frame', 'turn', 'actor', 'stage', 'hit', 'word_before', 'word_after',
            'draws', 'damage', 'chip_hp', 'chip_sp', 'gauge', 'navi_hp', 'targets')
INFERRED = ('target_index', 'target_slot')
EVENT_KEYS = {'frame', 'turn', 'stage', 'word_before', 'word_after', 'draws',
              'actor', 'chip_hp', 'chip_sp', 'targets', 'gauge_before',
              'gauge_after', 'navi_hp'}


class Fail(AssertionError):
    pass


def need(c, m):
    if not c:
        raise Fail(m)


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def step(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def adv(x, n):
    for _ in range(n):
        x = step(x)
    return x


def paths_of(seed):
    """Round-6 path rule: six low bits then two unused draws."""
    x = seed
    out = []
    for _ in range(2):
        prev = 0
        row = []
        for r5 in (3, 4, 5):
            x = step(x)
            prev = prev + (r5 - 2) + (x & 1)
            row.append(prev)
        out.append(row)
    for _ in range(2):
        x = step(x)
    return out


def state_ok(st):
    need(isinstance(st, dict) and set(st) ==
         {'frames', 'word', 'turn', 'stage', 'gauge', 'defense', 'barrier',
          'paths', 'hp_sp'}, 'state keys')
    need(isinstance(st['frames'], int) and st['frames'] >= 0, 'state frames')
    need(isinstance(st['word'], int) and 0 <= st['word'] <= 0xFFFF, 'state word')
    need(isinstance(st['turn'], int) and 1 <= st['turn'] <= 255, 'state turn')
    need(isinstance(st['stage'], str) and len(st['stage']) == 8, 'state stage')
    need(len(st['gauge']) == 2 and all(0 <= x <= 100 for x in st['gauge']), 'state gauge')
    need(len(st['defense']) == 2 and all(0 <= x <= 255 for x in st['defense']), 'state defense')
    need(st['barrier'] is None, 'state barrier')
    need(isinstance(st['paths'], list) and len(st['paths']) == 2 and
         all(len(p) == 3 and all(1 <= x <= 9 for x in p) for p in st['paths']), 'state paths')
    hs = st['hp_sp']
    need(isinstance(hs, list) and len(hs) == 24, 'state hp_sp length')
    need([r[0] for r in hs] == list(range(-1, 23)), 'state hp_sp records')
    need(all(len(r) == 3 and 0 <= r[1] <= 999 and 0 <= r[2] <= 255 for r in hs), 'state hp_sp range')


def hp_map(st):
    return {r[0]: r[1] for r in st['hp_sp']}


def sp_map(st):
    return {r[0]: r[2] for r in st['hp_sp']}


def apply_writes(st, writes):
    """Apply the probe writes to a deep copy of state and check the field shape."""
    out = copy.deepcopy(st)
    hp = hp_map(out)
    sp = sp_map(out)
    for w in writes:
        need(set(w) == {'addr', 'width', 'field', 'before', 'to', 'window'}, 'write keys')
        f = w['field']
        a = w['addr']
        width = w['width']
        to = w['to']
        if f == 'word':
            need(a == WORD and width == 2, 'word write address')
            need(out['word'] == w['before'], 'word before')
            out['word'] = to
        elif f == 'turn':
            need(a == TURN and width == 1, 'turn write address')
            need(out['turn'] == w['before'], 'turn before')
            out['turn'] = to
        elif f == 'defense_right':
            need(a == DEF_R and width == 1, 'defense write address')
            need(out['defense'][1] == w['before'], 'defense before')
            out['defense'][1] = to
        elif f in ('hp', 'sp', 'id_acc', 'ap', 'effect', 'zero'):
            off = {'id_acc': 0, 'hp': 2, 'sp': 4, 'ap': 6, 'effect': 8, 'zero': 10}[f]
            need(width == 2 and a >= BASE and (a - BASE - off) % 12 == 0, 'record write address %s' % f)
            rec = (a - BASE - off) // 12
            need(-1 <= rec <= 22, 'record write rec')
            if f == 'hp':
                need(hp[rec] == w['before'], 'hp before')
                hp[rec] = to
            elif f == 'sp':
                need(sp[rec] == w['before'], 'sp before')
                sp[rec] = to
            else:
                need(0 <= to <= 0xFFFF, 'field write value')
        else:
            raise Fail('unknown write field %r' % f)
    out['hp_sp'] = [[r[0], hp[r[0]], sp[r[0]]] for r in out['hp_sp']]
    return out


def model_event(st):
    """Generic chip-38 model for one action from the state after the write."""
    w = st['word']
    b = adv(w, 2) % 4
    dmg, acc = BRANCH[b]
    cut = 100 + acc - st['defense'][1]
    roll = adv(w, 3) % 99 + 1
    hit = roll <= cut
    hp = hp_map(st)
    sp = sp_map(st)
    if hit:
        wa = adv(w, 4)
        idx = wa % 3
        slot = st['paths'][1][idx]
        rec = 12 + slot - 1
        chip = [[11, hp[11], max(0, hp[11] - dmg)]]
        if 0 <= rec < 24 and hp.get(rec, 0) > 0:
            chip.append([rec, hp[rec], max(0, hp[rec] - dmg)])
        chip = sorted(chip)
        ko = max(0, hp[11] - dmg) == 0 and hp[11] > 0
        draws = 5 if ko else 4
        word_after = adv(w, draws)
        stage = '04000301' if ko else '03000301'
        targets = [list(divmod(h[0] + 1, 12)) for h in chip]
        navi = [hp[-1], max(0, hp[11] - dmg)]
    else:
        idx = None
        slot = None
        draws = 3
        word_after = adv(w, 3)
        stage = '03000301'
        chip = []
        targets = []
        navi = [hp[-1], hp[11]]
    return {'frame': st['frames'] + 1, 'turn': st['turn'], 'stage': stage,
            'word_before': '%04X' % w, 'word_after': '%04X' % word_after,
            'draws': draws, 'actor': 0, 'chip_hp': chip, 'chip_sp': [[0, sp[0], 0]],
            'targets': targets, 'gauge_before': st['gauge'],
            'gauge_after': [min(100, st['gauge'][0] + 5), min(100, st['gauge'][1] + 5)],
            'navi_hp': navi}


def model_prediction(st):
    """The prediction block derived from a pre-action state."""
    ev = model_event(st)
    w = st['word']
    b = adv(w, 2) % 4
    dmg = BRANCH[b][0]
    cut = 100 + BRANCH[b][1] - st['defense'][1]
    roll = adv(w, 3) % 99 + 1
    hit = roll <= cut
    return {'frame': ev['frame'], 'turn': ev['turn'], 'actor': ev['actor'],
            'stage': ev['stage'], 'hit': hit, 'branch': b, 'branch_damage': dmg,
            'cutoff': cut, 'roll': roll, 'word_before': ev['word_before'],
            'word_after': ev['word_after'], 'draws': ev['draws'],
            'damage': dmg if hit else 0, 'chip_hp': ev['chip_hp'],
            'chip_sp': ev['chip_sp'],
            'gauge': [st['gauge'], ev['gauge_after']], 'navi_hp': ev['navi_hp'],
            'targets': ev['targets'],
            'target_index': (adv(w, 4) % 3 if hit else None),
            'target_slot': (st['paths'][1][adv(w, 4) % 3] if hit else None)}


def expected_group(pid):
    if pid.startswith('v38-scan-'):
        return 'word-scan'
    if pid.startswith('v38-edge-'):
        return 'boundary'
    if pid == 'v38-turn-4':
        return 'turn-control'
    if pid.startswith('v38-def90-'):
        return 'defense-control'
    if pid == 'v38-hp999':
        return 'hp-control'
    if pid.startswith('v38-ko-'):
        return 'ko'
    if pid.startswith('v38-xscan-'):
        return 'target-scan'
    if pid in ('v38-xbase', 'v38-xidx-0', 'v38-xidx-1', 'v38-xidx-2'):
        return 'target'
    return 'target-slot'


_WORD_FOR = {}


def _word_for(branch, roll):
    """The first word whose branch is branch and whose after-3-draw roll is roll."""
    key = (branch, roll)
    if key not in _WORD_FOR:
        for w in range(65536):
            if adv(w, 2) % 4 == branch and adv(w, 3) % 99 + 1 == roll:
                _WORD_FOR[key] = w
                break
        else:
            raise Fail('no word for branch %d roll %d' % (branch, roll))
    return _WORD_FOR[key]


def expected_edits(pid):
    """The concise input rule of the probe ID: ordered (field, addr, width, to)."""
    if pid.startswith('v38-scan-'):
        return [('word', WORD, 2, int(pid[-2:], 16))]
    if pid.startswith('v38-edge-'):
        x = pid.split('-')
        b = int(x[2])
        roll = CUT[b] if x[3] == 'in' else CUT[b] + 1
        return [('word', WORD, 2, _word_for(b, roll))]
    if pid == 'v38-turn-4':
        return [('turn', TURN, 1, 4)]
    if pid.startswith('v38-def90-'):
        k = int(pid.rsplit('-', 1)[1])
        return [('defense_right', DEF_R, 1, 90), ('word', WORD, 2, _word_for(0, k))]
    if pid == 'v38-hp999':
        return [('hp', BASE + 12 * 11 + 2, 2, 999)]
    if pid.startswith('v38-ko-'):
        return [('hp', BASE + 12 * 11 + 2, 2, int(pid.rsplit('-', 1)[1])),
                ('word', WORD, 2, 0)]
    if pid.startswith('v38-xscan-'):
        return [('word', WORD, 2, int(pid[-2:], 16))]
    if pid == 'v38-xbase':
        return []
    if pid.startswith('v38-xidx-'):
        return [('word', WORD, 2, {0: 1, 1: 15, 2: 0}[int(pid[-1])])]
    if pid.startswith('v38-xdead-'):
        i = int(pid[-1])
        rec, wd = (12, 1) if i == 0 else (14, 15)
        return [('hp', BASE + 12 * rec + 2, 2, 0), ('word', WORD, 2, wd)]
    if pid.startswith('v38-xempty-'):
        i = int(pid[-1])
        rec, wd = (12, 1) if i == 0 else (14, 15)
        return [(REC_FIELDS[j], BASE + 12 * rec + 2 * j, 2, 0) for j in range(6)] + [
            ('word', WORD, 2, wd)]
    if pid == 'v38-xsp0-1':
        return [('sp', BASE + 12 * 14 + 4, 2, 0), ('word', WORD, 2, 15)]
    raise Fail('no input rule for ' + pid)


def check_window(w, sf):
    win = w['window']
    need(set(win) == {'frame', 'addr', 'width', 'before', 'after'}, '%s window keys' % w['field'])
    need(win['frame'] == sf, 'window frame')
    need(win['addr'] == w['addr'] - 1 and win['width'] == w['width'] + 2, 'window range')
    wb = bytes.fromhex(win['before'])
    wa = bytes.fromhex(win['after'])
    need(len(wb) == w['width'] + 2 and len(wa) == w['width'] + 2, 'window len')
    need(int.from_bytes(wb[1:1 + w['width']], 'little') == w['before'], 'window centre before')
    need(int.from_bytes(wa[1:1 + w['width']], 'little') == w['to'], 'window centre after')
    need(wb[0] == wa[0] and wb[-1] == wa[-1], 'window neighbours')


def check_samples(doc):
    need(set(doc) == {'schema', 'rom', 'field', 'chip', 'frame_convention', 'a_pulse',
                      'base', 'opening_2419', 'state_refs', 'probes'}, 'sample top keys')
    need(doc['schema'] == SCHEMA_S and doc['rom'] == 'A89J' and doc['field'] == 0
         and doc['chip'] == 38, 'identity')
    need(doc['base'] == EXPECT_BASE, 'base')
    need(doc['a_pulse'] == 'one frame at 2420 + 31k', 'a_pulse')
    state_ok(doc['opening_2419'])
    need(digest(doc['opening_2419']) == OPENING_SHA, 'opening_2419 digest')
    need(set(doc['state_refs']) == {'empty2806', 'sparse3137'}, 'state_refs keys')
    for k in ('empty2806', 'sparse3137'):
        state_ok(doc['state_refs'][k])
        need(digest(doc['state_refs'][k]) == STATE_SHA[k], 'state_refs digest ' + k)
    need(doc['state_refs']['empty2806']['frames'] == 2806, 'empty state frame')
    need(doc['state_refs']['sparse3137']['frames'] == 3137, 'sparse state frame')

    probes = doc['probes']
    ids = [p['id'] for p in probes]
    need(ids == REQUIRED_IDS, 'probe id list')
    need(len(set(ids)) == len(ids), 'duplicate probe id')
    need(len(probes) == 72, 'probe count')
    for p in probes:
        pid = p['id']
        need(set(p) == {'id', 'group', 'seed', 'state_frame', 'action_frame',
                        'state_before', 'writes', 'state_after_write', 'event'},
             '%s probe keys' % pid)
        need(p['seed'] == 'E2EA', '%s seed' % pid)
        need(p['group'] == expected_group(pid), '%s group' % pid)
        sf = p['state_frame']
        need(sf == (3137 if pid.startswith('v38-x') else 2806), '%s state frame' % pid)
        need(p['action_frame'] == sf + 1, '%s action frame' % pid)
        state_ok(p['state_before'])
        need(p['state_before'] == doc['state_refs']['sparse3137' if sf == 3137 else 'empty2806'],
             '%s state_before equals ref' % pid)
        need([(w['field'], w['addr'], w['width'], w['to']) for w in p['writes']] ==
             expected_edits(pid), '%s expected intervention' % pid)
        for w in p['writes']:
            check_window(w, sf)
        aw = apply_writes(p['state_before'], p['writes'])
        need(aw == p['state_after_write'], '%s state_after_write' % pid)
        state_ok(aw)
        need(p['event'] == model_event(aw), '%s event model' % pid)
        need(p['event']['frame'] == p['action_frame'], '%s event frame' % pid)
        # cross-field invariants (independent of model_event implementation)
        e = p['event']
        need(e['word_before'] == '%04X' % p['state_after_write']['word'], '%s word before' % pid)
        need(e['targets'] == [list(divmod(h[0] + 1, 12)) for h in e['chip_hp']],
             '%s targets shape' % pid)
        if e['actor'] is not None:
            need(any(r[0] == e['actor'] and r[2] < r[1] for r in e['chip_sp']),
                 '%s actor sp' % pid)
        for h in e['chip_hp']:
            need(h[2] <= h[1], '%s chip hp rose' % pid)


# ------------------------- prediction / freeze checks -------------------------

def model_observed(pred):
    return {k: pred[k] for k in MEASURED}


def check_prediction(pdoc, fdir):
    need(set(pdoc) == {'schema', 'note', 'frozen_before_test', 'observed_fields',
                       'inference_only_fields', 'rows'}, 'prediction top keys')
    need(pdoc['schema'] == SCHEMA_P and pdoc['frozen_before_test'] is True, 'prediction schema')
    need(pdoc['observed_fields'] == list(MEASURED), 'prediction observed_fields')
    need(pdoc['inference_only_fields'] == list(INFERRED), 'prediction inference_only_fields')
    rows = pdoc['rows']
    need(isinstance(rows, list) and len(rows) == len(PRED_SEEDS), 'prediction row count')
    need([r['seed'] for r in rows] == PRED_SEEDS, 'prediction seeds')
    need(len({r['seed'] for r in rows}) == len(rows), 'prediction duplicate seeds')
    for row in rows:
        seed = row['seed']
        need(set(row) == {'seed', 'state_frame', 'frozen_before_test', 'freeze_file',
                          'freeze_sha256', 'state_before', 'prediction', 'actual',
                          'differences', 'actual_evidence'}, '%s prediction row keys' % seed)
        need(row['state_frame'] == 2806 and row['frozen_before_test'] is True,
             '%s prediction row frame' % seed)
        need(row['freeze_file'] == 'freeze-%s.json' % seed, '%s freeze file name' % seed)
        sb = row['state_before']
        state_ok(sb)
        need(sb['frames'] == 2806, '%s state frame' % seed)
        exp = copy.deepcopy(STATE_REF_FOR_CHECK['empty2806'])
        exp['word'] = adv(int(seed, 16), 8)
        exp['paths'] = paths_of(int(seed, 16))
        need(sb == exp, '%s prediction state_before' % seed)
        pr = row['prediction']
        need(set(pr) == set(MEASURED) | {'branch', 'branch_damage', 'cutoff', 'roll'}
             | set(INFERRED), '%s prediction fields' % seed)
        need(pr == model_prediction(sb), '%s prediction model' % seed)
        need(set(row['actual']) == set(MEASURED), '%s actual measured only' % seed)
        need('target_index' not in row['actual'] and 'target_slot' not in row['actual'],
             '%s actual has no inferred field' % seed)
        need(row['actual'] == model_observed(pr), '%s actual equals measured prediction' % seed)
        need(row['differences'] == [], '%s differences' % seed)
        ev = row['actual_evidence']
        need(isinstance(ev, dict) and set(ev) ==
             {'window_checks', 'hp_before', 'hp_after', 'hp_delta', 'hit_from_hp'},
             '%s actual_evidence keys' % seed)
        need(ev['window_checks'] == [], '%s window_checks' % seed)
        hp0 = {r[0]: r[1] for r in sb['hp_sp']}
        need(ev['hp_before'] == [hp0[-1], hp0[11]], '%s hp_before' % seed)
        need(ev['hp_after'] == row['actual']['navi_hp'], '%s hp_after' % seed)
        need(ev['hp_delta'] == [ev['hp_after'][0] - ev['hp_before'][0],
                                ev['hp_after'][1] - ev['hp_before'][1]], '%s hp_delta' % seed)
        need(ev['hit_from_hp'] == (ev['hp_delta'][1] < 0), '%s hit_from_hp' % seed)
        need(row['actual']['hit'] == ev['hit_from_hp'], '%s actual hit' % seed)
        need(row['actual']['damage'] == -ev['hp_delta'][1], '%s damage hp delta' % seed)
        need(ev['hp_delta'][0] == 0, '%s left HP unchanged' % seed)

        fp = fdir / row['freeze_file']
        need(fp.is_file(), '%s freeze file missing' % seed)
        raw = fp.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == row['freeze_sha256'], '%s freeze sha' % seed)
        fr = json.loads(raw)
        need(set(fr) == {'schema', 'seed', 'state_frame', 'action_frame', 'state_before',
                         'prediction'}, '%s freeze keys' % seed)
        need(fr['schema'] == SCHEMA_F, '%s freeze schema' % seed)
        need(fr['seed'] == seed and fr['state_frame'] == 2806 and fr['action_frame'] == 2807,
             '%s freeze identity' % seed)
        need(fr['state_before'] == sb and fr['prediction'] == pr,
             '%s freeze matches row' % seed)


STATE_REF_FOR_CHECK = {}


def check_dir(d):
    d = Path(d)
    need((d / 'samples.json').is_file(), 'samples.json missing')
    doc = json.loads((d / 'samples.json').read_text())
    check_samples(doc)
    STATE_REF_FOR_CHECK['empty2806'] = doc['state_refs']['empty2806']
    need((d / 'prediction.json').is_file(), 'prediction.json missing')
    pdoc = json.loads((d / 'prediction.json').read_text())
    check_prediction(pdoc, d)
    return doc, pdoc


# ------------------------------- tamper tests -------------------------------

def _run_tamper(d):
    d = Path(d)
    doc = json.loads((d / 'samples.json').read_text())
    pdoc = json.loads((d / 'prediction.json').read_text())
    STATE_REF_FOR_CHECK['empty2806'] = doc['state_refs']['empty2806']
    rejected = {}
    accepted = []

    def by(dd, pid):
        return next(p for p in dd['probes'] if p['id'] == pid)

    def sample_case(name, fn):
        dd = copy.deepcopy(doc)
        fn(dd)
        try:
            check_samples(dd)
        except Fail as e:
            rejected[name] = str(e)
            return
        accepted.append(name)

    def dir_case(name, fn):
        with tempfile.TemporaryDirectory() as td:
            w = Path(td) / 'd'
            shutil.copytree(d, w)
            fn(w)
            try:
                check_dir(w)
            except Fail as e:
                rejected[name] = str(e)
                return
        accepted.append(name)

    sample_case('event-target', lambda dd: by(dd, 'v38-xidx-1')['event'].__setitem__(
        'targets', [[1, 0], [1, 0]]))
    sample_case('event-hp', lambda dd: by(dd, 'v38-xidx-1')['event']['chip_hp'][1].__setitem__(2, 1))
    sample_case('event-sp', lambda dd: by(dd, 'v38-xidx-1')['event'].__setitem__('chip_sp', [[0, 19, 0]]))
    sample_case('event-word-chain', lambda dd: by(dd, 'v38-scan-00')['event'].__setitem__('word_after', '0000'))
    sample_case('event-draws', lambda dd: by(dd, 'v38-scan-00')['event'].__setitem__('draws', 3))
    sample_case('event-actor', lambda dd: by(dd, 'v38-scan-00')['event'].__setitem__('actor', 1))
    sample_case('state-hp', lambda dd: by(dd, 'v38-scan-01')['state_before']['hp_sp'][1].__setitem__(1, 42))
    sample_case('state-word', lambda dd: by(dd, 'v38-scan-01')['state_before'].__setitem__('word', 1))
    sample_case('state-frames', lambda dd: by(dd, 'v38-scan-01')['state_before'].__setitem__('frames', 2805))
    sample_case('state-paths', lambda dd: by(dd, 'v38-scan-01')['state_before']['paths'][1].__setitem__(0, 2))
    sample_case('state-defense', lambda dd: by(dd, 'v38-scan-01')['state_before']['defense'].__setitem__(1, 90))
    sample_case('state-gauge', lambda dd: by(dd, 'v38-scan-01')['state_before']['gauge'].__setitem__(0, 1))
    sample_case('delete-probe', lambda dd: dd['probes'].pop())
    sample_case('duplicate-probe', lambda dd: dd['probes'].__setitem__(1, copy.deepcopy(dd['probes'][0])))
    sample_case('delete-event-field', lambda dd: by(dd, 'v38-scan-00')['event'].pop('actor'))
    sample_case('write-addr', lambda dd: by(dd, 'v38-edge-0-in')['writes'][0].__setitem__(
        'addr', by(dd, 'v38-edge-0-in')['writes'][0]['addr'] + 2))
    sample_case('window-neighbour', lambda dd: by(dd, 'v38-edge-0-in')['writes'][0]['window'].__setitem__(
        'before', '01' + by(dd, 'v38-edge-0-in')['writes'][0]['window']['before'][2:]))
    sample_case('delete-write', lambda dd: by(dd, 'v38-edge-0-in').__setitem__('writes', []))
    sample_case('state-after-write', lambda dd: by(dd, 'v38-edge-0-in')['state_after_write']['hp_sp'][12].__setitem__(1, 1))

    def swap_case(name, target, source):
        def f(dd):
            a = by(dd, target)
            b = by(dd, source)
            for k in ('writes', 'state_after_write', 'event'):
                a[k] = copy.deepcopy(b[k])
        sample_case(name, f)

    swap_case('mismatch-scan-00-from-01', 'v38-scan-00', 'v38-scan-01')
    swap_case('mismatch-edge-0-out-from-in', 'v38-edge-0-out', 'v38-edge-0-in')
    swap_case('mismatch-xempty-1-from-xdead-1', 'v38-xempty-1', 'v38-xdead-1')
    swap_case('mismatch-ko-180-from-181', 'v38-ko-180', 'v38-ko-181')

    dir_case('missing-samples', lambda w: (w / 'samples.json').unlink())
    dir_case('missing-prediction', lambda w: (w / 'prediction.json').unlink())
    dir_case('missing-freeze', lambda w: (w / 'freeze-947F.json').unlink())

    def pred_case(name, fn):
        with tempfile.TemporaryDirectory() as td:
            w = Path(td) / 'd'
            shutil.copytree(d, w)
            pp = w / 'prediction.json'
            p = json.loads(pp.read_text())
            fn(w, p)
            pp.write_text(json.dumps(p, separators=(',', ':')) + '\n')
            try:
                check_dir(w)
            except Fail as e:
                rejected[name] = str(e)
                return
        accepted.append(name)

    pred_case('pred-field', lambda w, p: p['rows'][0]['prediction'].__setitem__('damage', 999))
    pred_case('pred-actual', lambda w, p: p['rows'][0]['actual'].__setitem__('damage', 999))
    pred_case('pred-target-index-wrong', lambda w, p: p['rows'][0]['prediction'].__setitem__(
        'target_index', 0))
    pred_case('pred-target-slot-wrong', lambda w, p: p['rows'][0]['prediction'].__setitem__(
        'target_slot', 1))
    pred_case('actual-damage-mismatch', lambda w, p: p['rows'][0]['actual'].__setitem__(
        'damage', 71))
    pred_case('actual-hit-mismatch', lambda w, p: p['rows'][0]['actual'].__setitem__(
        'hit', False))
    pred_case('pred-differences', lambda w, p: p['rows'][0].__setitem__('differences', ['x']))
    pred_case('pred-frozen-false', lambda w, p: p.__setitem__('frozen_before_test', False))
    pred_case('pred-duplicate-seed', lambda w, p: p['rows'][1].__setitem__('seed', '947F'))
    pred_case('pred-delete-row', lambda w, p: p['rows'].pop())

    def pred_both_damage(w, p):
        """Prediction and actual and freeze changed together: still must fail."""
        r = p['rows'][0]
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        for t in (r['prediction'], r['actual'], fr['prediction']):
            t['branch'] = 1
            t['branch_damage'] = 80
            t['damage'] = 80
            t['chip_hp'] = [[11, 500, 420]]
            t['navi_hp'] = [500, 420]
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        r['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('pred-and-actual-both-wrong-damage', pred_both_damage)

    def pred_both_word(w, p):
        r = p['rows'][0]
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        for t in (r['prediction'], r['actual'], fr['prediction']):
            t['word_after'] = '0000'
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        r['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('pred-and-actual-both-wrong-word', pred_both_word)

    def pred_state_word(w, p):
        r = p['rows'][0]
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        r['state_before']['word'] = 0x1234
        fr['state_before']['word'] = 0x1234
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        r['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('pred-state-word-both', pred_state_word)

    def pred_state_hp(w, p):
        r = p['rows'][0]
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        r['state_before']['hp_sp'][1][1] = 1
        fr['state_before']['hp_sp'][0][1] = 1
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        r['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('pred-state-hp-both', pred_state_hp)

    def freeze_schema(w, p):
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        fr['schema'] = 0
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        p['rows'][0]['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('freeze-schema', freeze_schema)

    def freeze_actual_added(w, p):
        f = w / 'freeze-947F.json'
        fr = json.loads(f.read_text())
        fr['actual'] = p['rows'][0]['actual']
        f.write_text(json.dumps(fr, separators=(',', ':')) + '\n')
        p['rows'][0]['freeze_sha256'] = hashlib.sha256(f.read_bytes()).hexdigest()
    pred_case('freeze-has-actual', freeze_actual_added)

    if accepted:
        print('[FAIL] tamper accepted:', accepted)
        return 1
    for k, v in rejected.items():
        print('  reject %-28s %s' % (k, v))
    print('[OK] tamper rejected:', len(rejected))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True)
    ap.add_argument('--tamper', action='store_true')
    a = ap.parse_args()
    d = Path(a.dir)
    try:
        check_dir(d)
    except Fail as e:
        print('[FAIL]', e)
        return 1
    n = len(json.loads((d / 'samples.json').read_text())['probes'])
    print('[OK] round22 variable:', n, 'probes; prediction', len(PRED_SEEDS), 'seeds')
    if a.tamper:
        return _run_tamper(d)
    return 0


if __name__ == '__main__':
    sys.exit(main())
