#!/usr/bin/env python3
"""Offline checker for the A89J round 20 swords sample.

It reads the JSON sample only.  It does not load the ROM, a save or libmgba.
"""
import argparse
import json
import sys
from pathlib import Path

SPARSE = [1, 0, 7, 0, 0, 19, 23, 0, 0]
CAT = {200: (500, 30), 201: (400, 20), 203: (550, 40),
       36: (150, 30), 37: (60, 10), 38: (160, 20),
       1: (60, 150), 7: (150, 80), 19: (300, 50), 23: (40, 110)}
DEF = {200: 89, 201: 95, 203: 93}
HP_PROBES = (490, 450, 400, 300, 250, 100, 50, 10, 1, 499, 498)
PRED_SEEDS = ('9E17', '1234')


class Fail(AssertionError):
    pass


def need(cond, msg):
    if not cond:
        raise Fail(msg)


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


def draw_count(a, b, limit=40):
    x = a
    for n in range(limit + 1):
        if x == b:
            return n
        x = draw(x)
    return None


def kind_of(stage):
    if stage.startswith('04'):
        return 'settle'
    if stage == '02000000':
        return 'restore'
    if stage.startswith('030002'):
        return 'selection'
    if stage == '03000301':
        return 'action'
    return 'stage'


def expected_runs():
    out = {}
    for me in (36, 37, 38):
        for seed in ('E2EA', '428D', 'A731'):
            out['sw%d-empty-%s' % (me, seed)] = (
                'baseline', seed, [200, [me] + [0] * 8, [0, 0]], [200, [0] * 9, [0, 0]])
            out['sw%d-sparse-%s' % (me, seed)] = (
                'sparse', seed, [200, [me] + [0] * 8, [0, 0]], [200, SPARSE, [0, 0]])
    for hp in HP_PROBES:
        out['sw37-hp%d-E2EA' % hp] = (
            'probe', 'E2EA', [200, [37] + [0] * 8, [0, 0]], [200, [0] * 9, [0, 0]])
    out['sw36-hp999-E2EA'] = (
        'probe', 'E2EA', [200, [36] + [0] * 8, [0, 0]], [200, [0] * 9, [0, 0]])
    for seed in PRED_SEEDS:
        out['sw36-empty-%s' % seed] = (
            'predict', seed, [200, [36] + [0] * 8, [0, 0]], [200, [0] * 9, [0, 0]])
    return out



def expected_edits():
    out = {}
    for hp in HP_PROBES:
        out['sw37-hp%d-E2EA' % hp] = {
            'frame': 2419, 'field': 'navi_hp', 'record': -1,
            'before': [500, 500], 'after': [hp, 500]}
    out['sw36-hp999-E2EA'] = {
        'frame': 2419, 'field': 'navi_hp', 'record': -1,
        'before': [500, 500], 'after': [999, 999]}
    return out

def chip_at(spec, record):
    side, slot = divmod(record + 1, 12)
    part = spec[side]
    if slot == 0:
        return part[0]
    if 1 <= slot <= 9:
        return part[1][slot - 1]
    return part[2][slot - 10]


def make_state(spec):
    state = {}
    for i in range(-1, 23):
        chip = chip_at(spec, i)
        hp, sp = CAT[chip] if chip else (0, 0)
        state[i] = [hp, sp]
    return state


def check_initial(run, spec, where):
    ini = run['initial']
    need(ini.get('frame') == 2419, '%s: initial frame %r' % (where, ini.get('frame')))
    need(ini['word'] == '%04X' % adv(int(run['seed'], 16), 8),
         '%s: initial word' % where)
    need(ini['gauge'] == [0, 0], '%s: initial gauge %r' % (where, ini['gauge']))
    need(ini['defense'] == [DEF[spec[0][0]], DEF[spec[1][0]]],
         '%s: initial defense %r' % (where, ini['defense']))
    need(ini['paths'] == paths_of(int(run['seed'], 16)),
         '%s: initial paths %r' % (where, ini['paths']))
    need(ini['paths_pred'] == paths_of(int(run['seed'], 16)),
         '%s: paths_pred %r' % (where, ini['paths_pred']))
    need(ini.get('paths_read_frame') == 2419,
         '%s: paths_read_frame %r' % (where, ini.get('paths_read_frame')))
    want = make_state(spec)
    exp_ed = expected_edits().get(run['id'])
    have_ed = run.get('edit')
    if exp_ed is None:
        need(have_ed is None, '%s: unexpected edit' % where)
    else:
        need(have_ed == exp_ed, '%s: edit %r != %r' % (where, have_ed, exp_ed))
        want[-1][0] = exp_ed['after'][0]
        want[11][0] = exp_ed['after'][1]
    hs = ini.get('hp_sp')
    need(isinstance(hs, list) and len(hs) == 24, '%s: hp_sp length' % where)
    ids = [row[0] for row in hs]
    need(sorted(ids) == list(range(-1, 23)), '%s: hp_sp record set %r' % (where, sorted(ids)))
    need(len(set(ids)) == 24, '%s: hp_sp duplicate record' % where)
    for row in hs:
        i = row[0]
        need(i in want and row[1] == want[i][0] and row[2] == want[i][1],
             '%s: initial hp_sp %r, want %r' % (where, row, want.get(i)))
    return want


def check_run(run, where):
    spec = expected_runs()[run['id']]
    layout = [spec[2], spec[3]]
    for i, part in enumerate((run['left'], run['right'])):
        need(part == {'navi': layout[i][0], 'grid': layout[i][1],
                      'sockets': layout[i][2]},
             '%s: left/right layout %r' % (where, part))
    state = check_initial(run, layout, where)
    seed = int(run['seed'], 16)
    need(run['seed'] == spec[1], '%s: seed spelling' % where)
    prev = int(run['initial']['word'], 16)
    prev_frame = 0
    turn = 1
    lastpath = paths_of(seed)
    cur_gauge = run['initial']['gauge']
    for e in run['events']:
        f = e['frame']
        need(f > prev_frame, '%s frame %d: frame order' % (where, f))
        prev_frame = f
        wb = int(e['word_before'], 16)
        wa = int(e['word_after'], 16)
        need(wb == prev, '%s frame %d: chain %04X != %04X'
             % (where, f, wb, prev))
        cnt = draw_count(wb, wa)
        need(cnt is not None and cnt == e['draws'],
             '%s frame %d: draws %r, recurrence %r'
             % (where, f, e['draws'], cnt))
        need(e['kind'] == kind_of(e['stage']),
             '%s frame %d: kind %r stage %r' % (where, f, e['kind'], e['stage']))
        if e['kind'] == 'selection' and e['draws'] > 0:
            turn += 1
            want = paths_of(wb)
            if want != lastpath:
                need('paths' in e, '%s frame %d: changed selection path missing'
                     % (where, f))
            if 'paths' in e:
                need(e['paths'] == want, '%s frame %d: paths %r != %r'
                     % (where, f, e['paths'], want))
            lastpath = want
        elif 'paths' in e:
            need(e['paths'] == lastpath, '%s frame %d: paths %r != %r'
                 % (where, f, e['paths'], lastpath))
        need(e['turn'] == turn, '%s frame %d: turn %r, expected %d'
             % (where, f, e['turn'], turn))
        need(e['gauge_before'] == cur_gauge, '%s frame %d: gauge chain' % (where, f))
        if e['actor'] is not None:
            want_g = [min(100, cur_gauge[0] + 5), min(100, cur_gauge[1] + 5)]
        else:
            want_g = list(cur_gauge)
        need(e['gauge_after'] == want_g, '%s frame %d: gauge_after %r want %r'
             % (where, f, e['gauge_after'], want_g))
        cur_gauge = e['gauge_after']

        # Rebuild the HP/SP state from the initial records.
        for row in e['chip_hp']:
            i, a, b = row
            need(state[i][0] == a, '%s frame %d: hp before %r want %r'
                 % (where, f, row, state[i][0]))
            need(b <= a or i == e['actor'],
                 '%s frame %d: hp rise without actor %r' % (where, f, row))
            state[i][0] = b
        for row in e['chip_sp']:
            i, a, b = row
            need(state[i][1] == a, '%s frame %d: sp before %r want %r'
                 % (where, f, row, state[i][1]))
            state[i][1] = b
        dec = [r for r in e['chip_sp'] if r[2] < r[1]]
        inc = [r for r in e['chip_sp'] if r[2] > r[1]]
        if e['actor'] is not None:
            need(len(dec) == 1 and dec[0][0] == e['actor'],
                 '%s frame %d: sp consumer not the actor %r' % (where, f, e['chip_sp']))
            need(dec[0][2] == 0, '%s frame %d: actor sp after %r' % (where, f, dec[0]))
        else:
            need(not dec, '%s frame %d: sp decrease without actor' % (where, f))
        for row in inc:
            need(e['kind'] in ('restore', 'settle'), '%s frame %d: sp increase in %s'
                 % (where, f, e['kind']))
            need(row[1] == 0 and row[2] == CAT[chip_at(layout, row[0])][1],
                 '%s frame %d: sp restore %r' % (where, f, row))
        need(e['navi_hp'] == [state[-1][0], state[11][0]],
             '%s frame %d: navi_hp snapshot %r want %r'
             % (where, f, e['navi_hp'], [state[-1][0], state[11][0]]))
        if e['actor'] is not None:
            need(any(r[0] == e['actor'] and r[2] < r[1] for r in e['chip_sp']),
                 '%s frame %d: actor %r has no sp consumption'
                 % (where, f, e['actor']))
        else:
            need(not any(r[2] < r[1] for r in e['chip_sp']),
                 '%s frame %d: sp decrease without actor' % (where, f))
        need(len(e['targets']) == len(e['chip_hp']),
             '%s frame %d: targets count' % (where, f))
        for hp, tgt in zip(e['chip_hp'], e['targets']):
            need(tgt == list(divmod(hp[0] + 1, 12)),
                 '%s frame %d: target %r for %d' % (where, f, tgt, hp[0]))
        prev = wa

    need(run['events'], '%s: no events' % where)
    settle_pos = [i for i, e in enumerate(run['events'])
                  if e['kind'] == 'settle' or e['stage'].startswith('04')]
    need(len(settle_pos) == 1 and settle_pos[0] == len(run['events']) - 1,
         '%s: only the last event may be a settle' % where)
    last = run['events'][-1]
    need(last['kind'] == 'settle' and last['stage'].startswith('04'),
         '%s: last event %s' % (where, last['kind']))
    if 0 in last['navi_hp']:
        need(last['actor'] is not None, '%s: KO settle has no actor' % where)
    else:
        need(last['turn'] == 10 and last['navi_hp'][0] > 0 and last['navi_hp'][1] > 0
             and last['actor'] is None,
             '%s: non-KO settle must be turn 10, both alive, no actor' % where)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dir', required=True)
    a = p.parse_args()
    doc = json.loads((Path(a.dir) / 'samples.json').read_text(encoding='utf-8'))
    try:
        need(doc.get('schema') == 'exegp-r20-swords-1', 'schema')
        need(doc.get('rom') == 'A89J' and doc.get('field') == 0, 'rom/field')
        exp = expected_runs()
        runs = doc.get('runs', [])
        need(len(runs) == len(exp), 'run count %d != %d' % (len(runs), len(exp)))
        ids = [r['id'] for r in runs]
        need(len(set(ids)) == len(ids), 'duplicate run id')
        need(set(ids) == set(exp), 'run id set')
        for run in runs:
            need(run.get('group') == exp[run['id']][0],
                 '%s: group %r' % (run['id'], run.get('group')))
            check_run(run, run['id'])
    except Fail as exc:
        print('[FAIL] ' + str(exc))
        return 1
    print('[OK] round20 swords: %d runs' % len(doc['runs']))
    return 0


if __name__ == '__main__':
    sys.exit(main())
