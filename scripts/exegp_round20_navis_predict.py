#!/usr/bin/env python3
"""Frozen prediction for the A89J round 20 navis branch: the 200 vs 201 empty first action.

freeze: write the prediction from the seed only.  compare: add the actual
result from the sample and the difference list.
"""
import argparse
import json
from pathlib import Path

SPARSE = None  # the branch uses empty grids only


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


def predict(seed):
    w = adv(seed, 8)
    return {
        'seed': '%04X' % seed,
        'initial_word': '%04X' % w,
        'initial_path': paths_of(seed),
        'first_action': {
            'frame': 2807, 'turn': 1, 'actor': -1, 'draws': 3,
            'word_before': '%04X' % w,
            'word_after': '%04X' % adv(w, 3),
            'chip_hp': [[11, 400, 350]],
            'chip_sp': [[-1, 30, 0]],
            'navi_hp': [500, 350],
            'gauge_after': [5, 5],
        },
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--mode', choices=['freeze', 'compare'], required=True)
    p.add_argument('--seeds', default='5C3A,7D21')
    p.add_argument('--out', required=True)
    p.add_argument('--samples', default='')
    a = p.parse_args()
    seeds = [int(s, 16) for s in a.seeds.split(',')]
    doc = {'schema': 'exegp-r20-navis-prediction-1',
           'branch': '200 vs 201 empty grid: the 200 first action',
           'frozen_from': 'seed only: adv(seed,8), paths_of(seed), round-6 path rule',
           'predictions': [predict(s) for s in seeds]}
    if a.mode == 'compare':
        smp = json.loads(Path(a.samples).read_text())
        by = {r['id']: r for r in smp['runs']}
        rows = []
        for pr in doc['predictions']:
            r = by['nv-200-201-empty-%s' % pr['seed']]
            ev = next(e for e in r['events'] if e['kind'] == 'action')
            act = {'initial_word': r['initial']['word'],
                   'initial_path': r['initial']['paths'],
                   'first_action': {k: ev[k] for k in
                                    ('frame', 'turn', 'actor', 'draws', 'word_before',
                                     'word_after', 'chip_hp', 'chip_sp', 'navi_hp',
                                     'gauge_after')}}
            diff = []
            for f in ('initial_word', 'initial_path'):
                if pr[f] != act[f]:
                    diff.append(f)
            for k, v in pr['first_action'].items():
                if act['first_action'][k] != v:
                    diff.append('first_action.%s' % k)
            rows.append({'seed': pr['seed'], 'actual': act,
                         'differences': diff,
                         'fields_compared': 2 + len(pr['first_action']),
                         'fields_matched': 2 + len(pr['first_action']) - len(diff)})
        doc['comparison'] = {'seeds': len(rows), 'matched': sum(1 for x in rows if not x['differences']),
                             'coverage': 'branch only: the 200 vs 201 empty first action', 'rows': rows}
    Path(a.out).write_text(json.dumps(doc, indent=1) + '\n')
    print('wrote', a.out)


if __name__ == '__main__':
    main()
