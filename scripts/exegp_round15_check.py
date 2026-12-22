#!/usr/bin/env python3
"""A89J round-15 offline checker: opponent automatic Slot-In and R/L gates."""
import argparse, copy, hashlib, json
from pathlib import Path
from exegp_round8_check import adv, nxt

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'docs/exegp/samples/round15/samples.json'


def digest(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def check(doc):
    ev = doc['events']
    if digest(ev) != doc['observed_digest']:
        raise ValueError('event digest')
    if len(ev) != 30:
        raise ValueError('event count')
    by = {e['frame']: e for e in ev}
    # Blind checkpoints.
    b = doc['blind_observed']
    if by[4693]['word_after'] != 0xFAA6 or by[4693]['hp_after'] != [370, 330]:
        raise ValueError('step5')
    if by[6580]['word_after'] != 0xDE81:
        raise ValueError('step9')
    e23 = by[11363]
    if e23['word_after'] != 0x175C or e23['hp_after'] != [170, 20] or e23['gauges_after'][:2] != [75, 75]:
        raise ValueError('step23')
    if doc['blind_prediction']['step5']['word'] != 0xFAA6:
        raise ValueError('blind pred')
    if (b['step5']['word'], b['step5']['hp']) != (by[4693]['word_after'], by[4693]['hp_after']):
        raise ValueError('blind obs step5')
    if b['step9']['word'] != by[6580]['word_after']:
        raise ValueError('blind obs step9')
    if (b['step23']['word'], b['step23']['hp'], b['step23']['gauges']) != (by[11363]['word_after'], by[11363]['hp_after'], by[11363]['gauges_after'][:2]):
        raise ValueError('blind obs step23')
    # Empty opponent R/L: no Slot-In state at or after step 23.
    if any('05' in e['stage_after'] for e in ev):
        raise ValueError('unexpected slot stage')
    # Next action after step 23 is record 11 (chip 200), not a Slot-In action.
    nxt_e = by[11911]
    if nxt_e['sp_changes'] != [[11, 30, 0]]:
        raise ValueError('post-23 actor')
    if nxt_e['gauges_after'][:2] != [80, 80] or nxt_e['word_after'] != 0xE8B0:
        raise ValueError('post-23 state')
    # Trigger arithmetic at step 23 says entry would be allowed; the gate blocks it.
    s = doc['slot_in_at_step23']
    if nxt(0x175C) % 100 != s['nxt_mod100'] or s['nxt_mod100'] >= 50:
        raise ValueError('step23 roll')
    # Chip 38 draw assertion.
    c38 = doc['chip38_draw_assertion']
    if adv(c38['word_before'], c38['draws']) != c38['word_after']:
        raise ValueError('chip38 draws')
    if [n for n in range(1, 8) if adv(c38['word_before'], n) == c38['word_after']] != [c38['draws']]:
        raise ValueError('chip38 unique draws')
    # Tag gate probe.
    tg = doc['tag_gate_probe']
    if doc['tag_gate_rule'] != 'entry needs tag != 0 in at least one opponent R/L record; HP and SP gate the inserted action only':
        raise ValueError('tag gate rule')
    rows = {r['change']: r for r in tg}
    if rows['both tags := 0']['slot_seen']:
        raise ValueError('zero tags must not enter')
    if rows['both tags 0, record 21 HP 100']['slot_seen']:
        raise ValueError('zero tags with HP must not enter')
    if not rows['record 21 tag := 0']['slot_seen'] or rows['record 21 tag := 0']['used'] != [22]:
        raise ValueError('tag fallback to L')
    if rows['record 21 HP := 0']['used'] != [] or rows['record 21 SP := 0']['used'] != []:
        raise ValueError('hp/sp gate the action only')
    if not rows['record 21 tag := 1']['slot_seen']:
        raise ValueError('tag 1 must enter')
    # Gauge-based R/L choice.
    rc = doc['rl_choice_rule']
    if rc['boundary'] != {'69': 22, '70': 21}:
        raise ValueError('rl choice boundary')
    for k, v in rc['matches'].items():
        if v not in (21, 22):
            raise ValueError('rl choice match')
    if rc['matches']['baseline_10242_gauge70'] != 21 or rc['matches']['184_9090_gauge60'] != 22:
        raise ValueError('rl choice recorded')
    fb = rc['fallback']
    if fb['only_R_valid']['gauge_60'] != 'no entry' or fb['only_R_valid']['gauge_70'] != 21:
        raise ValueError('rl fallback R')
    if fb['only_L_valid']['gauge_60'] != 22 or fb['only_L_valid']['gauge_75'] != 22:
        raise ValueError('rl fallback L')
    # Chip 85 has no chip target.
    c85 = doc['chip85_probe']
    if c85['draws'] != 2:
        raise ValueError('chip85 draws')
    for row in c85['path_cases']:
        if row['after'] != row['path']:
            raise ValueError('chip85 path')
    if 'no chip target' not in c85['rule']:
        raise ValueError('chip85 rule')
    # Phone recovery, draw accounting, post-selection slot and blind tests.
    pr = doc['phone_recovery']
    if pr['188_10640']['entry_frame'] != 10640 or pr['188_10640']['word_after'] != 0x92D1:
        raise ValueError('phone 188')
    if pr['6a51']['entry_frame'] != 9462 or pr['6a51']['word_after'] != 0x00B8:
        raise ValueError('phone 6a51')
    ne = doc['no_entry_draw_accounting']['example']
    if ne['r1'] < 50 or ne['draws'] != 1 or ne['after'] != ne['v1']:
        raise ValueError('no-entry draw accounting')
    ps = doc['post_selection_slot']
    if ps['evidence'][1][1] != '03000000->03000504':
        raise ValueError('post-selection slot')
    bt = {b['seed']: b for b in doc['blind_tests']}
    if not bt['0x9B21']['match'] or bt['0x9B21']['actions'] != 11:
        raise ValueError('blind 0x9B21')
    if bt['0xC0DE']['match'] or bt['0xC0DE']['actions'] != 15:
        raise ValueError('blind 0xC0DE')
    if not bt['0x2F1B']['match'] or bt['0x2F1B']['actions'] != 11:
        raise ValueError('blind 0x2F1B')
    if not bt['0x8D43']['match'] or bt['0x8D43']['actions'] != 11:
        raise ValueError('blind 0x8D43')
    if not bt['0x1000']['match'] or bt['0x1000']['actions'] != 15:
        raise ValueError('blind 0x1000')
    if not bt['0x1014']['match'] or bt['0x1014']['actions'] != 18:
        raise ValueError('blind 0x1014')
    # R/L enable probe rows.
    for r in doc['rl_enable_probe']:
        if r['change'].startswith('player') and r['slot_seen']:
            raise ValueError('player slot must not enable')
        if r['change'] == 'none' and r['slot_seen']:
            raise ValueError('empty must not enable')
    return len(ev), len(doc['rl_enable_probe']), len(tg)


def tamper(doc):
    paths = [('events', 0, 'word_after'), ('observed_digest',),
             ('blind_observed', 'step23', 'word'), ('chip38_draw_assertion', 'draws'), ('tag_gate_rule',), ('blind_tests', 0, 'match'), ('no_entry_draw_accounting', 'example', 'draws'), ('chip85_probe', 'draws'), ('rl_choice_rule', 'boundary', '69')]
    for path in paths:
        bad = copy.deepcopy(doc); item = bad
        for k in path[:-1]: item = item[k]
        if path[-1] == 'observed_digest': item['observed_digest'] = '0' * 64
        elif path[-1] == 'tag_gate_rule': item['tag_gate_rule'] = 'wrong'
        elif isinstance(item[path[-1]], bool): item[path[-1]] = not item[path[-1]]
        else:
            v = item[path[-1]]
            if isinstance(v, list): v[0] += 1
            else: item[path[-1]] = v ^ 1
        try: check(bad)
        except Exception: continue
        raise AssertionError('tamper accepted ' + str(path))
    print('Rejected nine tampered expectations.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tamper-test', action='store_true')
    a = ap.parse_args()
    doc = json.loads(SAMPLE.read_text())
    n, p, g = check(doc)
    print('Matched round15 sample: %d events, %d R/L probe rows, %d tag-gate rows.' % (n, p, g))
    if a.tamper_test: tamper(doc)
