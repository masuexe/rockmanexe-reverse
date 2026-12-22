#!/usr/bin/env python3
"""A89J round-14 offline checker: turn-3 Slot-In facts, mirror route and blind data."""
import argparse, copy, hashlib, json
from pathlib import Path
from exegp_round8_check import adv, nxt

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'docs/exegp/samples/round14/samples.json'


def digest(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check_mirror(doc):
    import exegp_round14_mirror as M
    return M.check()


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
        v1 = nxt(row['word']); v2 = nxt(v1)
        if v1 != row['v1'] or v1 % 100 != row['r1'] or v2 != row['v2'] or v2 % 100 != row['r2']:
            raise ValueError('outcome rolls')
        if row['b2'] not in (3, 5):
            raise ValueError('outcome b2')
        if row['r1'] < 50:
            if row['b2'] != 5 or row['draws'] != 2 or row['after'] != v2:
                raise ValueError('entry')
            if row['b3'] != (4 if row['r2'] <= 80 else 1):
                raise ValueError('sub3 at gauge 60')
        else:
            if row['b2'] != 3 or row['b3'] != 1 or row['draws'] != 1 or row['after'] != v1:
                raise ValueError('no entry')
    for b in s['rule']['boundary_tests']:
        v1 = nxt(b['word']); v2 = nxt(v1)
        if (v1 % 100, v2 % 100) != (b['r1'], b['r2']):
            raise ValueError('boundary rolls')
        if (b['b2'], b['b3'], b['after']) != ((5, 4 if b['r2'] <= 80 else 1, v2) if b['r1'] < 50 else (3, 1, v1)):
            raise ValueError('boundary result')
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
    tr = doc['slot_in']['trigger_rule_candidate']
    for e in tr['observed_entries'] + tr['observed_non_entries']:
        if nxt(e['word']) % 100 != e['n1']:
            raise ValueError('trigger candidate roll')
    for e in tr['observed_entries']:
        if e['opp_gauge'] < 60 or e['n1'] >= 50:
            raise ValueError('trigger candidate entry')
    for e in tr['observed_non_entries']:
        if e['opp_gauge'] >= 60 and e['n1'] < 50:
            raise ValueError('trigger candidate nonentry')
    sb = doc['sub3_table_blind']
    if sb['cases'] != 228 or sb['matched'] != 228 or sb['table'] != [0,10,20,22,25,30,38,48,59,67,73,77,81,84,88,91,93,95,96,97,100]:
        raise ValueError('sub3 table blind')
    e = doc['end_probe']
    k = e['mirror_ko']
    if k['frame'] != 12660 or k['hp_after'] != [10, 0] or k['stage_after'] != '04000301' or k['next_frame_stage'] != '04010301' or k['zero_stage_frame'] != 13522:
        raise ValueError('end ko')
    if k['word_after'] != 0xE32D or k['draws'] != 2:
        raise ValueError('end draws')
    for c in e['field_lethal']['cases']:
        if c['hp_after'] != [max(0, c['hp'][0] - 20), max(0, c['hp'][1] - 20)] and [5,100] != c['hp']:
            raise ValueError('field hp')
        if c['stage_after'] != '03000301' or c['end_frame'] != 7085 or c['end_stage'] != '04000301':
            raise ValueError('field end')
    if e['program_wipe']['observed'] != 'no 04xx stage through frame 5000; stage 03000301':
        raise ValueError('program wipe')
    tl = e['turn_limit']
    if tl['turn_cap'] != 10 or tl['end_frame'] != 35068 or tl['win_tail_frame'] != 35407 or tl['zero_stage_frame'] != 35687:
        raise ValueError('turn limit frames')
    if len(tl['turn_boundary_frames']) != 10 or tl['turn_boundary_frames'][0] != 2420:
        raise ValueError('turn limit boundaries')
    if tl['tail'][0] != '04000301' or tl['tail'][-1] != '00000000' or '04010000' not in tl['tail']:
        raise ValueError('turn limit tail')
    for c in tl['hp_cases']:
        if c['tail'] != 'win':
            raise ValueError('turn limit hp case')
    for b in doc['blind']:
        if digest(b['prediction']) != b['digest']:
            raise ValueError('blind digest ' + b['id'])
    b1, b2 = doc['blind'][0], doc['blind'][1]
    if b1['observation'] != {'player_slots': b1['prediction']['player_slots'],
                             'opponent_slots': b1['prediction']['opponent_slots'],
                             'postword': b1['prediction']['postword']}:
        raise ValueError('blind1')
    obs2 = {c['opponent_gauge']: c for c in b2['observation']}
    for c in b2['prediction']['cases']:
        g = obs2[c['opponent_gauge']]
        if g['stage'] != c['expect_stage'] or g['word'] != c['expect_word']:
            raise ValueError('blind2')
    b3 = doc['blind'][2]
    o3 = {o['word']: o for o in b3['observation']}
    for c in b3['prediction']:
        g = o3[c['word']]
        if [g['b2'], g['b3'], int(g['after'], 16)] != [c['b2'], c['b3'], c['v2'] if c['entry'] else c['v1']]:
            raise ValueError('blind3')
    check_mirror(doc)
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
