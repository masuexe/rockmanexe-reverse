#!/usr/bin/env python3
"""Offline checker for the A89J round 21 swords probes."""
import argparse
import json
import sys
from pathlib import Path

EXPH = {'s36-base': [[11, 500, 470], [12, 60, 30]], 's36-idx0-w0001': [[11, 500, 470], [12, 60, 30]], 's36-idx1-w0003': [[11, 500, 470], [14, 150, 120]], 's36-idx2-w0005': [[11, 500, 470], [18, 40, 10]], 's36-miss-w0002': [], 's36-dead-hp0-index0': [[11, 500, 470]], 's36-empty-index0': [[11, 500, 470]], 's36-sp0-index0': [[11, 500, 470], [12, 60, 30]], 's36-turn-1': [[11, 2000, 1970]], 's36-turn-2': [[11, 2000, 1940]], 's36-turn-4': [[11, 2000, 1880]], 's36-turn-10': [[11, 2000, 1700]], 's36-turn-20': [[11, 2000, 1400]], 's36-turn-34': [[11, 2000, 980]], 's36-turn-100': [[11, 2000, 0]]}
IDS = ['s36-base', 's36-idx0-w0001', 's36-idx1-w0003', 's36-idx2-w0005', 's36-miss-w0002', 's36-dead-hp0-index0', 's36-empty-index0', 's36-sp0-index0', 's36-turn-1', 's36-turn-2', 's36-turn-4', 's36-turn-10', 's36-turn-20', 's36-turn-34', 's36-turn-100']
MAN = {'s36-base': {'actor': 0, 'draws': 3, 'word_before': 'CEB8', 'word_after': 'E33D', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0], [1, 1]], 'chip_hp': [[11, 500, 470], [12, 60, 30]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': []}, 's36-idx0-w0001': {'actor': 0, 'draws': 3, 'word_before': '0001', 'word_after': '8844', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0], [1, 1]], 'chip_hp': [[11, 500, 470], [12, 60, 30]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33583352, 'width': 2, 'field': 'word', 'before': 52920, 'to': 1}]}, 's36-idx1-w0003': {'actor': 0, 'draws': 3, 'word_before': '0003', 'word_after': '8245', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0], [1, 3]], 'chip_hp': [[11, 500, 470], [14, 150, 120]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33583352, 'width': 2, 'field': 'word', 'before': 52920, 'to': 3}]}, 's36-idx2-w0005': {'actor': 0, 'draws': 3, 'word_before': '0005', 'word_after': '7C46', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0], [1, 7]], 'chip_hp': [[11, 500, 470], [18, 40, 10]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33583352, 'width': 2, 'field': 'word', 'before': 52920, 'to': 5}]}, 's36-miss-w0002': {'actor': 0, 'draws': 2, 'word_before': '0002', 'word_after': 'B36D', 'navi_hp': [440, 500], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [], 'chip_hp': [], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33583352, 'width': 2, 'field': 'word', 'before': 52920, 'to': 2}]}, 's36-dead-hp0-index0': {'actor': 0, 'draws': 3, 'word_before': 'CEB8', 'word_after': 'E33D', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0]], 'chip_hp': [[11, 500, 470]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33601742, 'width': 2, 'field': 'hp', 'before': 60, 'to': 0}]}, 's36-empty-index0': {'actor': 0, 'draws': 3, 'word_before': 'CEB8', 'word_after': 'E33D', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0]], 'chip_hp': [[11, 500, 470]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33601740, 'width': 2, 'field': 'id_acc', 'before': 21761, 'to': 0}, {'addr': 33601742, 'width': 2, 'field': 'hp', 'before': 60, 'to': 0}, {'addr': 33601744, 'width': 2, 'field': 'sp', 'before': 0, 'to': 0}, {'addr': 33601746, 'width': 2, 'field': 'ap', 'before': 60, 'to': 0}, {'addr': 33601748, 'width': 2, 'field': 'effect', 'before': 0, 'to': 0}, {'addr': 33601750, 'width': 2, 'field': 'zero', 'before': 0, 'to': 0}]}, 's36-sp0-index0': {'actor': 0, 'draws': 3, 'word_before': 'CEB8', 'word_after': 'E33D', 'navi_hp': [440, 470], 'gauge_before': [5, 5], 'gauge_after': [10, 10], 'targets': [[1, 0], [1, 1]], 'chip_hp': [[11, 500, 470], [12, 60, 30]], 'chip_sp': [[0, 30, 0]], 'frame': 3138, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33601744, 'width': 2, 'field': 'sp', 'before': 0, 'to': 0}]}, 's36-turn-1': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 1970], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 1970]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 1, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 1}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-2': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 1940], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 1940]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 2, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 2}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-4': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 1880], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 1880]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 4, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 4}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-10': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 1700], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 1700]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 10, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 10}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-20': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 1400], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 1400]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 20, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 20}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-34': {'actor': 0, 'draws': 3, 'word_before': 'B957', 'word_after': '7CCD', 'navi_hp': [500, 980], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 980]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 34, 'stage': '03000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 34}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}, 's36-turn-100': {'actor': 0, 'draws': 4, 'word_before': 'B957', 'word_after': 'E533', 'navi_hp': [500, 0], 'gauge_before': [0, 0], 'gauge_after': [5, 5], 'targets': [[1, 0]], 'chip_hp': [[11, 2000, 0]], 'chip_sp': [[0, 30, 0]], 'frame': 2807, 'turn': 100, 'stage': '04000301', 'writes': [{'addr': 33601580, 'width': 1, 'field': 'turn', 'before': 1, 'to': 100}, {'addr': 33601730, 'width': 2, 'field': 'hp11', 'before': 500, 'to': 2000}]}}
REFSTATE = {'frames': 3137, 'word': 52920, 'turn': 1, 'stage': '03000000', 'gauge': [5, 5], 'defense': [89, 89], 'barrier': None, 'paths': [[1, 3, 6], [1, 3, 7]], 'hp_sp': [[-1, 440, 30], [0, 150, 30], [1, 0, 0], [2, 0, 0], [3, 0, 0], [4, 0, 0], [5, 0, 0], [6, 0, 0], [7, 0, 0], [8, 0, 0], [9, 0, 0], [10, 0, 0], [11, 500, 30], [12, 60, 0], [13, 0, 0], [14, 150, 80], [15, 0, 0], [16, 0, 0], [17, 300, 50], [18, 40, 110], [19, 0, 0], [20, 0, 0], [21, 0, 0], [22, 0, 0]]}

BASE = {'seed': 'E2EA', 'left': [200, [36, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0]], 'right': [200, [1, 0, 7, 0, 0, 19, 23, 0, 0], [0, 0]]}
OPENING = {'frames': 2806, 'word': 47447, 'turn': 1, 'stage': '03000000', 'gauge': [0, 0], 'defense': [89, 89], 'barrier': None, 'paths': [[1, 3, 6], [1, 3, 7]], 'hp_sp': [[-1, 500, 30], [0, 150, 30], [1, 0, 0], [2, 0, 0], [3, 0, 0], [4, 0, 0], [5, 0, 0], [6, 0, 0], [7, 0, 0], [8, 0, 0], [9, 0, 0], [10, 0, 0], [11, 500, 30], [12, 0, 0], [13, 0, 0], [14, 0, 0], [15, 0, 0], [16, 0, 0], [17, 0, 0], [18, 0, 0], [19, 0, 0], [20, 0, 0], [21, 0, 0], [22, 0, 0]]}
PRED_SEEDS = ['6D2B', '8E4F']
PRED_FRAMES = {'6D2B': 4501, '8E4F': 5627}
WEAPON = True
DRAW_HIT = 3
PRED_DMG = 30

TURNSTATE = {'frames': 2806, 'word': 47447, 'turn': 1, 'stage': '03000000', 'gauge': [0, 0], 'defense': [89, 89], 'barrier': None, 'paths': [[1, 3, 6], [1, 3, 7]], 'hp_sp': [[-1, 500, 30], [0, 150, 30], [1, 0, 0], [2, 0, 0], [3, 0, 0], [4, 0, 0], [5, 0, 0], [6, 0, 0], [7, 0, 0], [8, 0, 0], [9, 0, 0], [10, 0, 0], [11, 500, 30], [12, 0, 0], [13, 0, 0], [14, 0, 0], [15, 0, 0], [16, 0, 0], [17, 0, 0], [18, 0, 0], [19, 0, 0], [20, 0, 0], [21, 0, 0], [22, 0, 0]]}

class Fail(AssertionError):
    pass


def need(c, m):
    if not c:
        raise Fail(m)


def step(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def draw_count(a, b):
    x = a
    for n in range(41):
        if x == b:
            return n
        x = step(x)
    return None



def apply_writes(st, writes):
    import copy
    out = copy.deepcopy(st)
    hps = {row[0]: row for row in out['hp_sp']}
    for w in writes:
        f, to, a = w['field'], w['to'], w['addr']
        if f == 'word':
            out['word'] = to
        elif f == 'turn':
            out['turn'] = to
        elif f == 'defense_left':
            out['defense'][0] = to
        elif f == 'defense_right':
            out['defense'][1] = to
        elif f in ('hp', 'sp'):
            rec = (a - 0x0200B83C) // 12
            hps[rec][1 if f == 'hp' else 2] = to
        elif f == 'hp11':
            hps[11][1] = to
    return out

def check(doc):
    need(doc['schema'] == 'exegp-r21-swords-1', 'schema')
    need(doc['rom'] == 'A89J' and doc['field'] == 0, 'rom')
    need('base' in doc and doc['base'] == BASE, 'base')
    need('opening2807' in doc and doc['opening2807'] == OPENING, 'opening2807')
    need(doc['turn_state_before'] == TURNSTATE, 'turn_state_before')
    need(doc['base']['seed'] == 'E2EA', 'base seed')
    sb = doc['state_before']
    need(sb['frames'] in (3137, 5431), 'state frames')
    need(sb['word'] == 0xCEB8, 'state word')
    need(len(sb['hp_sp']) == 24 and sorted(r[0] for r in sb['hp_sp']) == list(range(-1, 23)),
         'state hp_sp records')
    need(sb['paths'] == [[1, 3, 6], [1, 3, 7]], 'state paths')
    ids = [p['id'] for p in doc['probes']]
    need(ids == IDS, 'probe ids')
    need(doc['state_before'] == REFSTATE, 'state_before')
    for p in doc['probes']:
        e = p['event']
        m = MAN[p['id']]
        need(p['writes'] == m['writes'], '%s: writes' % p['id'])
        st = doc['turn_state_before'] if p['id'].startswith('s36-turn-') else doc['state_before']
        need(p['state_after_write'] == apply_writes(st, p['writes']), '%s: state_after_write' % p['id'])
        need(e['frame'] == p['action_frame'] == m['frame'], '%s: frame' % p['id'])
        need(e['turn'] == m['turn'] and e['stage'] == m['stage'], '%s: turn/stage' % p['id'])
        need(e['chip_sp'] == m['chip_sp'], '%s: chip_sp' % p['id'])
        need(e['actor'] == m['actor'], '%s: actor' % p['id'])
        need(e['navi_hp'] == m['navi_hp'], '%s: navi_hp' % p['id'])
        need(e['gauge_before'] == m['gauge_before'] and e['gauge_after'] == m['gauge_after'], '%s: gauge' % p['id'])
        need(e['targets'] == m['targets'], '%s: targets' % p['id'])
        need(e['draws'] == m['draws'] and e['word_before'] == m['word_before'] and e['word_after'] == m['word_after'], '%s: words' % p['id'])
        need(e['chip_hp'] == EXPH[p['id']], '%s: chip_hp exact' % p['id'])
        need(e['draws'] == draw_count(int(e['word_before'],16), int(e['word_after'],16)),
             '%s: draws' % p['id'])
        if e['actor'] is not None:
            need(any(r[0] == e['actor'] and r[2] < r[1] for r in e['chip_sp']),
                 '%s: actor sp' % p['id'])
        for h in e['chip_hp']:
            need(h[2] <= h[1], '%s: chip hp rose' % p['id'])
        for w in p['writes']:
            if w.get('field') == 'word':
                need(e['word_before'] == '%04X' % w['to'], '%s: word write' % p['id'])
    # target index = last draw % 3 for the hit-branch word probes
    for pid, want in (('s36-base', 0), ('s36-idx0-w0001', 0),
                      ('s36-idx1-w0003', 1), ('s36-idx2-w0005', 2)):
        p = next(x for x in doc['probes'] if x['id'] == pid)
        e = p['event']
        path = sb['paths'][1]
        extra = [h[0] for h in e['chip_hp'] if h[0] != 11]
        need(extra and path.index((extra[0] + 1) % 12) == want, '%s: target slot' % pid)
        need(int(e['word_after'],16) % 3 == want, '%s: last draw mod 3' % pid)

def _adv(x, n):
    for _ in range(n):
        x = step(x)
    return x


def check_prediction(path):
    need(path.is_file(), 'prediction.json missing')
    pd = json.loads(path.read_text())
    rows = pd.get('rows')
    need(isinstance(rows, list) and len(rows) == 2, 'prediction rows')
    need([r.get('seed') for r in rows] == PRED_SEEDS, 'prediction seeds')
    need(len({r['seed'] for r in rows}) == 2, 'prediction distinct seeds')
    for row in rows:
        need(row.get('state_frame') == PRED_FRAMES[row['seed']], 'prediction state_frame')
        sb = row.get('state_before'); pr = row.get('prediction'); ac = row.get('actual')
        need(isinstance(sb, dict) and isinstance(pr, dict) and isinstance(ac, dict), 'prediction blocks')
        need(row.get('differences') == [], 'prediction differences')
        need(sb['frames'] == row['state_frame'], 'prediction state frames')
        need(pr['frame'] == sb['frames'] + 1, 'prediction frame')
        need(pr['turn'] == sb['turn'], 'prediction turn')
        need(pr['word_before'] == ('%04X' % sb['word']), 'prediction word before')
        need(pr['draws'] == DRAW_HIT, 'prediction draws')
        need(_adv(sb['word'], DRAW_HIT) == int(pr['word_after'], 16), 'prediction word chain')
        need(pr['target_index'] == int(pr['word_after'], 16) % 3, 'prediction target index')
        st = {r[0]: (r[1], r[2]) for r in sb['hp_sp']}
        dmg = PRED_DMG * pr['turn']
        opp = 11 if WEAPON else -1
        exp = []
        if st[opp][0] > 0:
            exp.append([opp, st[opp][0], max(0, st[opp][0] - dmg)])
        path = sb['paths'][1 if WEAPON else 0]
        rec = (12 + path[pr['target_index']] - 1) if WEAPON else (path[pr['target_index']] - 1)
        if 0 <= rec < 24 and st[rec][0] > 0:
            exp.append([rec, st[rec][0], max(0, st[rec][0] - dmg)])
        need(sorted(pr['hp']) == sorted(exp), 'prediction hp')
        need(pr['gauge'] == [sb['gauge'], [min(100, sb['gauge'][0] + 5), min(100, sb['gauge'][1] + 5)]], 'prediction gauge')
        act = 0 if WEAPON else 11
        need(pr['sp'] == [[act, st[act][1], 0]], 'prediction sp')
        for k in ('frame', 'turn', 'word_before', 'word_after', 'draws', 'hp', 'sp', 'gauge'):
            need(k in ac and ac[k] == pr[k], 'prediction actual %s' % k)


def main():
    a = argparse.ArgumentParser(); a.add_argument('--dir', required=True); n = a.parse_args()
    d = json.loads((Path(n.dir) / 'samples.json').read_text())
    try:
        check(d)
        check_prediction(Path(n.dir) / 'prediction.json')
    except Fail as e:
        print('[FAIL]', e); return 1
    print('[OK] round21 swords: %d probes' % len(d['probes'])); return 0


if __name__ == '__main__':
    sys.exit(main())
