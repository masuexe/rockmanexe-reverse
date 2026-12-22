#!/usr/bin/env python3
"""A89J round-14 offline checker: turn-3 Slot-In facts, mirror route and blind data."""
import argparse, copy, hashlib, json
from pathlib import Path
from exegp_round8_check import adv

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'docs/exegp/samples/round14/samples.json'


def digest(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check(doc):
    s = doc['slot_in']
    d = s['first_divergence']
    if d['frame'] != 10640 or d['word_before'] != 0x1D58 or d['word_after'] != 0x92D1 or d['draws'] != 2:
        raise ValueError('first divergence')
    if adv(0x1D58, 2) != 0x92D1 or adv(0x1D58, 1) != 0x9C56:
        raise ValueError('slot arithmetic')
    if d['gauge_before'] != [60, 60] or d['gauge_after'] != [60, 0]:
        raise ValueError('slot gauge')
    if d['hp_before'] != [320, 170] or d['hp_after'] != [320, 170]:
        raise ValueError('slot hp')
    if d['stage_after'] != '03000501':
        raise ValueError('slot stage')
    for row in s['outcome_by_word']:
        if adv(row['word'], row['draws']) != row['after']:
            raise ValueError('outcome word')
        if row['sub2'] not in (3, 5):
            raise ValueError('outcome sub2')
    for p, o, sub2, wa, ga, gb in s['gauge_probe']:
        if sub2 != (5 if o >= 60 else 3):
            raise ValueError('gauge threshold')
        if wa != (0x92D1 if sub2 == 5 else 0x9C56):
            raise ValueError('gauge word')
        if [ga, gb] != ([p, 0] if sub2 == 5 else [p + 5, o + 5]):
            raise ValueError('gauge after')
    m = doc['mirror_route']
    if digest(m['events']) != m['observed_digest']:
        raise ValueError('mirror digest')
    by = {e['frame']: e for e in m['events']}
    for f, w, hp in [(2807, 0x7CCD, [500, 440]), (4693, 0xFAA6, [370, 330]),
                     (5432, 0x8B44, [320, 330]), (5990, 0x3A58, [320, 280]),
                     (12660, 0xE32D, [10, 0])]:
        e = by[f]
        if e['word_after'] != w or e['hp_after'] != hp:
            raise ValueError('mirror milestone ' + str(f))
    if by[12660]['stage_after'] != '04000301':
        raise ValueError('mirror end')
    if len(m['events']) != 26:
        raise ValueError('mirror count')
    for b in doc['blind']:
        if digest(b['prediction']) != b['digest']:
            raise ValueError('blind digest ' + b['id'])
    b1, b2 = doc['blind']
    if b1['observation'] != {'player_slots': b1['prediction']['player_slots'],
                             'opponent_slots': b1['prediction']['opponent_slots'],
                             'postword': b1['prediction']['postword']}:
        raise ValueError('blind1')
    obs2 = {c['opponent_gauge']: c for c in b2['observation']}
    for c in b2['prediction']['cases']:
        g = obs2[c['opponent_gauge']]
        if g['stage'] != c['expect_stage'] or g['word'] != c['expect_word']:
            raise ValueError('blind2')
    return len(s['outcome_by_word']), len(m['events']), len(doc['blind'])


def tamper(doc):
    for path in [('slot_in', 'first_divergence', 'word_after'), ('slot_in', 'outcome_by_word', 0, 'after'),
                 ('slot_in', 'gauge_probe', 0, 2), ('mirror_route', 'events', 0, 'hp_after'),
                 ('blind', 0, 'digest')]:
        bad = copy.deepcopy(doc); item = bad
        for k in path[:-1]: item = item[k]
        if path[-1] == 'digest': item['digest'] = '0' * 64
        else:
            v = item[path[-1]]
            if isinstance(v, list): v[0] += 1
            else: item[path[-1]] = v ^ 1
        try: check(bad)
        except Exception: continue
        raise AssertionError('tamper accepted ' + str(path))
    print('Rejected five tampered expectations.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tamper-test', action='store_true')
    a = ap.parse_args()
    doc = json.loads(SAMPLE.read_text())
    n = check(doc)
    print('Matched round14 sample: outcome rows %d, mirror events %d, blind %d.' % n)
    if a.tamper_test: tamper(doc)
