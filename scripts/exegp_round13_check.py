#!/usr/bin/env python3
"""A89J round-13 offline checker: cross-turn transition and freeze checks.

This checker reads only the committed sample file.  It recomputes the primary
route from the pre-selection word and the frame-2419 opening records.  It does
not read a measured second or third selection word into the predictor.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from exegp_round8_check import adv, element_compare, nxt
from exegp_round9_check import selection

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'docs/exegp/samples/round13/samples.json'
FIELDMAP = {184: 1, 185: 2, 186: 3, 187: 4, 188: 6, 189: 5, 190: 0}


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(raw).hexdigest()


def element(rec):
    return (rec['w6'] >> 12) & 0xF


def navi(recs, side):
    return recs['-1'] if side == 0 else recs['11']


def defender_path(slots_p, slots_o, side):
    return [s + 11 for s in slots_o] if side == 0 else [s - 1 for s in slots_p]


def action_event(recs, slots_p, slots_o, field, word, actor, side, tied):
    """One observed action record.  The chip cases are the round-13 scope."""
    rec = recs[str(actor)]
    chip = rec['chip']
    before_word = word
    before_field = field
    before_navi = [recs['-1']['hp'], recs['11']['hp']]
    before_sp = {k: int(v['sp']) for k, v in recs.items()}
    before_chip = {int(k): int(v['hp']) for k, v in recs.items() if int(k) >= 0}
    rec['sp'] = 0

    if chip in FIELDMAP:
        draws = 1 + int(tied)
        word = adv(word, draws)
        field = FIELDMAP[chip]
        damage = 0
        target = None
    elif chip == 119:
        draws = 1 + int(tied)
        word = adv(word, draws)
        nr = navi(recs, side)
        nr['hp'] = min(500, nr['hp'] + 50)
        damage = None
        target = None
    elif chip == 239:
        draws = 4
        word = adv(word, draws)
        roll = word % 99 + 1
        damage = 30 if roll <= 81 else 0
        if damage:
            navi(recs, 1 - side)['hp'] = max(0, navi(recs, 1 - side)['hp'] - damage)
        target = None
    elif chip == 200:
        draws = 3
        word = adv(word, draws)
        damage = rec['ap']
        navi(recs, 1 - side)['hp'] = max(0, navi(recs, 1 - side)['hp'] - damage)
        path = defender_path(slots_p, slots_o, side)
        target = next((r for r in (path[2], path[1], path[0]) if recs[str(r)]['hp'] > 0), None)
        if target is not None:
            recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
    else:
        # R10 damage/accuracy formula, with the record tag high byte as accuracy.
        accuracy = (rec['tag'] >> 8) & 0xFF
        elem = element(rec)
        ap = rec['ap']
        stage = field if field < 5 else 0
        defense = [89, 75][1 - side]
        source = 0
        defender = 0
        draws = 1 + int(tied)
        word = adv(word, draws)
        limit = 100 + accuracy - defense - 15 * (stage == 2 and source != 2)
        hit = True
        if limit < 100:
            word = nxt(word)
            draws += 1
            hit = word % 99 + 1 <= limit
        if hit:
            same = elem != 0 and elem == source
            stage_bonus = elem == 4 and stage in (2, 4)
            weak = (elem, defender) in ((2, 1), (4, 2))
            scale = 10 + 6 * (same + stage_bonus + weak)
            damage = (ap // 10 * scale + 9) // 10 * 10
            navi(recs, 1 - side)['hp'] = max(0, navi(recs, 1 - side)['hp'] - damage)
            path = defender_path(slots_p, slots_o, side)
            if chip in (30, 31):
                word = nxt(word)
                draws += 1
                index = word % 3
            else:
                index = next((j for j in (2, 1, 0) if recs[str(path[j])]['hp'] > 0), None)
            if index is not None and recs[str(path[index])]['hp'] > 0:
                recs[str(path[index])]['hp'] = max(0, recs[str(path[index])]['hp'] - damage)
            target = path[index] if index is not None else None
        else:
            damage = 0
            target = None
    before_sp_after = [int(v['sp']) for v in recs.values()]
    after_sp_values = {k: int(v['sp']) for k, v in recs.items()}
    sp_changes = [[int(k), before_sp[k], after_sp_values[k]] for k in before_sp if after_sp_values[k] != before_sp[k]]
    after_chip = {int(k): int(v['hp']) for k, v in recs.items() if int(k) >= 0}
    chip_changes = [[k, before_chip[k], after_chip[k]] for k in before_chip
                    if after_chip[k] != before_chip[k] and k != 11]
    return {
        'kind': 'action', 'actor': actor, 'chip': chip, 'draws': draws,
        'wb': before_word, 'wa': word, 'fb': before_field, 'fa': field,
        'nb': before_navi, 'na': [recs['-1']['hp'], recs['11']['hp']],
        'sp': sp_changes, 'chp': chip_changes, 'damage': damage, 'target': target,
    }


def simulate(opening_records, pre_word, turns=1):
    """Simulate from the opening snapshots; returns public event rows + state."""
    recs = copy.deepcopy(opening_records)
    events = []
    paths, post = selection(pre_word)
    slots_p = [r + 1 for r in paths[0]]
    slots_o = [r - 11 for r in paths[1]]
    events.append({'kind': 'selection', 'turn': 1, 'draws': 8, 'wb': pre_word, 'wa': post,
                   'slots_before': None, 'slots_after': [slots_p[:], slots_o[:]]})
    word = post
    field = 0
    turn = 1
    while turn <= turns:
        for i in range(3):
            pr = slots_p[i] - 1
            orr = slots_o[i] + 11
            for _ in range(2):
                pok = recs[str(pr)]['hp'] > 0 and recs[str(pr)]['sp'] > 0
                ook = recs[str(orr)]['hp'] > 0 and recs[str(orr)]['sp'] > 0
                if not pok and not ook:
                    break
                if pok and not ook:
                    side, tied = 0, False
                elif ook and not pok:
                    side, tied = 1, False
                else:
                    res, tied = element_compare(element(recs[str(pr)]), element(recs[str(orr)]),
                                                recs[str(pr)]['sp'], recs[str(orr)]['sp'], word)
                    side = 0 if res == 'player' else 1
                actor = pr if side == 0 else orr
                ev = action_event(recs, slots_p, slots_o, field, word, actor, side, tied)
                events.append(ev)
                word, field = ev['wa'], ev['fa']
        for actor, side in ((11, 1), (-1, 0)):
            if recs[str(actor)]['hp'] > 0 and recs[str(actor)]['sp'] > 0:
                ev = action_event(recs, slots_p, slots_o, field, word, actor, side, False)
                events.append(ev)
                word, field = ev['wa'], ev['fa']
        if field == 6:
            before_navi = [recs['-1']['hp'], recs['11']['hp']]
            before_chip = {int(k): int(v['hp']) for k, v in recs.items() if int(k) >= 0}
            before_word = word
            word = nxt(word)
            for k in ('-1', '11'):
                recs[k]['hp'] = max(0, recs[k]['hp'] - 20)
            for i in range(3):
                for rid in (slots_p[i] - 1, slots_o[i] + 11):
                    recs[str(rid)]['hp'] = max(0, recs[str(rid)]['hp'] - 20)
            after_chip = {int(k): int(v['hp']) for k, v in recs.items() if int(k) >= 0}
            chip_changes = [[k, before_chip[k], after_chip[k]] for k in before_chip
                            if after_chip[k] != before_chip[k] and k != 11]
            events.append({'kind': 'field_phase', 'field': 6, 'draws': 1, 'wb': before_word,
                           'wa': word, 'nb': before_navi,
                           'na': [recs['-1']['hp'], recs['11']['hp']],
                           'sp': [], 'chp': chip_changes})
        elif field == 1:
            before_navi = [recs['-1']['hp'], recs['11']['hp']]
            before_word = word
            word = nxt(word)
            for k in ('-1', '11'):
                recs[k]['hp'] = max(0, recs[k]['hp'] - 50)
            events.append({'kind': 'field_phase', 'field': 1, 'draws': 1, 'wb': before_word,
                           'wa': word, 'nb': before_navi,
                           'na': [recs['-1']['hp'], recs['11']['hp']],
                           'sp': [], 'chp': []})
        # The 0-field settlement draw is outside this check.
        before_sp = {k: int(v['sp']) for k, v in recs.items()}
        for i in range(3):
            for rid in (slots_p[i] - 1, slots_o[i] + 11):
                recs[str(rid)]['sp'] = opening_records[str(rid)]['sp']
        for rid in (-1, 11):
            recs[str(rid)]['sp'] = opening_records[str(rid)]['sp']
        sp_changes = [[int(k), before_sp[k], int(recs[k]['sp'])] for k in before_sp
                      if int(recs[k]['sp']) != before_sp[k]]
        events.append({'kind': 'restore', 'draws': 0, 'wb': word, 'wa': word,
                       'nb': [recs['-1']['hp'], recs['11']['hp']],
                       'na': [recs['-1']['hp'], recs['11']['hp']], 'sp': sp_changes})
        if turn == turns:
            break
        paths, post = selection(word)
        nsp = [r + 1 for r in paths[0]]
        nso = [r - 11 for r in paths[1]]
        events.append({'kind': 'selection', 'turn': turn + 1, 'draws': 8, 'wb': word,
                       'wa': post, 'slots_before': [slots_p[:], slots_o[:]],
                       'slots_after': [nsp[:], nso[:]]})
        word = post
        slots_p, slots_o = nsp, nso
        turn += 1
    return events, recs, word, slots_p, slots_o, field


def _as_list(x):
    return [list(v) for v in x] if x is not None else x


def compare_rows(pred, obs):
    """Compare a simulator row against one stored observation row."""
    for k in ('kind', 'draws', 'wb', 'wa'):
        if pred.get(k) != obs.get(k):
            raise ValueError(f'event {k}: {pred.get(k)} != {obs.get(k)}')
    if obs['kind'] == 'action':
        for k in ('actor', 'chip', 'fb', 'fa', 'nb', 'na'):
            if pred.get(k) != obs.get(k):
                raise ValueError(f'action {k}: {pred.get(k)} != {obs.get(k)}')
        if sorted(_as_list(pred.get('sp', [])), key=lambda x: x[0]) != sorted(obs.get('sp', []), key=lambda x: x[0]):
            raise ValueError('action sp')
        if sorted(_as_list(pred.get('chp', [])), key=lambda x: x[0]) != sorted(obs.get('chp', []), key=lambda x: x[0]):
            raise ValueError('action chp')
    elif obs['kind'] == 'field_phase':
        if pred.get('field') not in (obs.get('fb'), obs.get('fa')):
            raise ValueError('field')
        for k in ('nb', 'na'):
            if pred.get(k) != obs.get(k):
                raise ValueError('field ' + k)
        if sorted(_as_list(pred.get('chp', [])), key=lambda x: x[0]) != sorted(obs.get('chp', []), key=lambda x: x[0]):
            raise ValueError('field chp')
    elif obs['kind'] == 'restore':
        for k in ('nb', 'na'):
            if pred.get(k) != obs.get(k):
                raise ValueError('restore ' + k)
        if sorted(_as_list(pred.get('sp', [])), key=lambda x: x[0]) != sorted(obs.get('sp', []), key=lambda x: x[0]):
            raise ValueError('restore sp')
    elif obs['kind'] == 'selection':
        if pred.get('slots_after') != obs.get('slots_after'):
            raise ValueError('selection slots')
    else:
        raise ValueError('unknown kind')


def add_selection2(events, word, slots_p, slots_o):
    paths, post = selection(word)
    nsp = [r + 1 for r in paths[0]]
    nso = [r - 11 for r in paths[1]]
    return events + [{'kind': 'selection', 'turn': 2, 'draws': 8, 'wb': word, 'wa': post,
                      'slots_before': [slots_p[:], slots_o[:]], 'slots_after': [nsp[:], nso[:]]}]


def check_primary(doc):
    p = doc['primary']
    recs = p['inputs']['opening_records']
    events, final, live, sp, so, field = simulate(recs, p['inputs']['pre_selection_word'], turns=2)
    rows = events[1:]
    # Add the third selection from the simulated post-turn-2 word only.
    paths, post = selection(live)
    rows = rows + [{'kind': 'selection', 'turn': 3, 'draws': 8, 'wb': live, 'wa': post,
                    'slots_after': [[r + 1 for r in paths[0]], [r - 11 for r in paths[1]]]}]
    obs = p['observations']['events']
    if len(rows) != len(obs):
        raise ValueError(f'primary count {len(rows)} != {len(obs)}')
    for i, (x, y) in enumerate(zip(rows, obs, strict=True)):
        try:
            compare_rows(x, y)
        except ValueError as e:
            raise ValueError(f'primary event {i} frame {y.get("frame")}: {e}')
    if digest(obs) != p['observed_digest']:
        raise ValueError('primary observed digest')
    if post != p['observations']['selection3']['word']:
        raise ValueError('primary selection3 word')
    if [r + 1 for r in paths[0]] != p['observations']['selection3']['slots_p']:
        raise ValueError('primary selection3 player slots')
    if [r - 11 for r in paths[1]] != p['observations']['selection3']['slots_o']:
        raise ValueError('primary selection3 opponent slots')
    if final['-1']['hp'] != p['observations']['final_before_selection3']['navi_hp'][0]:
        raise ValueError('primary final HP')
    return len(rows)


def check_control(doc):
    c = doc['control']
    events, final, live, sp, so, field = simulate(c['inputs']['opening_records'],
                                                   c['inputs']['pre_selection_word'], turns=1)
    rows = add_selection2(events[1:], live, sp, so)
    obs = c['observations']['events']
    if len(rows) != len(obs):
        raise ValueError(f'control count {len(rows)} != {len(obs)}')
    for i, (x, y) in enumerate(zip(rows, obs, strict=True)):
        try:
            compare_rows(x, y)
        except ValueError as e:
            raise ValueError(f'control event {i} frame {y.get("frame")}: {e}')
    if digest(obs) != c['observed_digest']:
        raise ValueError('control observed digest')
    return len(rows)


def check_rhythm(doc):
    # All four cadence variants have the same logical transition as the primary path.
    base, _, _, _, _, _ = simulate(doc['primary']['inputs']['opening_records'],
                                   doc['primary']['inputs']['pre_selection_word'], turns=1)
    # The first transition through selection 2: events[1:] plus selection2.
    p2, _, _, _, _, _ = simulate(doc['primary']['inputs']['opening_records'],
                                 doc['primary']['inputs']['pre_selection_word'], turns=1)
    # build a reference by replacing the trailing restoration without selection2
    ref = p2[1:] + []
    # selection 2 is built from the simulation word after the restore
    _, _, live, sp, so, _ = simulate(doc['primary']['inputs']['opening_records'],
                                      doc['primary']['inputs']['pre_selection_word'], turns=1)
    ref = add_selection2(ref, live, sp, so)
    for item in doc['rhythm_variants']:
        obs = item['events']
        if len(obs) != len(ref):
            raise ValueError(f"rhythm {item['period']} count")
        for i, (x, y) in enumerate(zip(ref, obs, strict=True)):
            compare_rows(x, y)
        if digest(obs) != item['observed_digest']:
            raise ValueError(f"rhythm {item['period']} digest")
    return len(doc['rhythm_variants'])


def _blind_light(pred):
    # Fields stored by the pre-run blind forecast: no post-run fields.
    return {'id': pred['id'], 'input': pred['input'],
            'events': pred['events'], 'selection2': pred['selection2'],
            'final_navi': pred['final_navi'], 'final_field': pred['final_field']}


def check_blind(doc):
    b = doc['blind']
    if digest(b['frozen_prediction']) != b['frozen_digest']:
        raise ValueError('blind frozen digest')
    # Recompute the light forecast from the opening state and preword.
    ev, final, live, sp, so, field = simulate(b['inputs']['opening_records'],
                                               b['inputs']['pre_selection_word'], turns=1)
    paths, post = selection(live)
    si = b['frozen_prediction']['input']
    if si['opening_state']['records'] != b['inputs']['opening_records']:
        raise ValueError('blind input records do not match frozen input')
    if si['pre_selection_word'].lower() != hex(b['inputs']['pre_selection_word']):
        raise ValueError('blind input word does not match frozen input')
    evlight = []
    for e in ev:
        evlight.append({'kind': e['kind'], 'actor': e.get('actor'), 'chip': e.get('chip'),
                        'draws': e['draws'], 'wb': e['wb'], 'wa': e['wa'],
                        'nb': None if e['kind'] == 'restore' else e.get('nb'),
                        'na': None if e['kind'] == 'restore' else e.get('na'),
                        'field': e.get('field')})
    rebuilt = {'id': b['id'], 'input': si, 'events': evlight,
               'selection2': {'preword': hex(live), 'postword': hex(post), 'paths': paths,
                              'slots': [[r + 1 for r in paths[0]], [r - 11 for r in paths[1]]]},
               'final_navi': [final['-1']['hp'], final['11']['hp']], 'final_field': field}
    if digest(rebuilt) != b['frozen_digest']:
        raise ValueError('blind rebuild digest')
    obs = b['observations']['events']
    if len(obs) != len(ev):
        raise ValueError('blind observed count')
    for i, (x, y) in enumerate(zip(ev[1:], obs[:-1], strict=True)):
        compare_rows(x, y)
    pred_s2 = b['frozen_prediction']['selection2']
    last = obs[-1]
    if last['wa'] != int(pred_s2['postword'], 16) or last['slots_after'] != pred_s2['slots']:
        raise ValueError('blind selection2')
    if digest(obs) != b['observed_digest']:
        raise ValueError('blind observed digest')
    return len(obs)


def check_evidence(doc):
    b = doc['baseline']
    obs = b['observations']['events']
    if digest(obs) != b['observed_digest']:
        raise ValueError('baseline digest')
    by = {o['frame']: o for o in obs}
    if [by[f]['actor'] for f in (5251, 5555, 9219, 9555)] != [11, -1, 11, -1]:
        raise ValueError('baseline Navi order')
    if [by[f]['chip'] for f in (5251, 5555, 9219, 9555)] != [239, 200, 239, 200]:
        raise ValueError('baseline Navi chips')
    if [by[f]['draws'] for f in (5251, 5555, 9219, 9555)] != [4, 3, 4, 3]:
        raise ValueError('baseline Navi draws')
    if by[5555]['chp'] != [[12, 40, 0]] or by[9555]['chp'] != [[13, 40, 0]]:
        raise ValueError('baseline charge-shot targets')
    if by[10242]['draws'] != 2 or by[10242]['sp'] != []:
        raise ValueError('slot-in entry')
    if by[10421]['actor'] != 21 or by[10421]['chip'] != 16 or by[10421]['draws'] != 1:
        raise ValueError('slot-in record 21 action')
    if by[10421]['chp'] != [[0, 40, 30], [2, 120, 110], [5, 10, 0]]:
        raise ValueError('slot-in chip damage')
    return len(obs)


def check(doc):
    n1 = check_primary(doc)
    n2 = check_control(doc)
    n3 = check_rhythm(doc)
    n4 = check_blind(doc)
    n5 = check_evidence(doc)
    for key in ('record11_threshold', 'charge_shot_ap', 'slot_in_baseline'):
        if key not in doc['supporting_probes']:
            raise ValueError('missing probe ' + key)
    return n1, n2, n3, n4, n5


def tamper_test(doc):
    paths = [
        ('primary', 'observations', 'events', 0, 'na'),
        ('primary', 'observations', 'events', 2, 'chp'),
        ('primary', 'observations', 'events', 8, 'sp'),
        ('control', 'observations', 'events', 7, 'na'),
        ('rhythm_variants', 0, 'events', 0, 'wa'),
        ('blind', 'frozen_digest'),
    ]
    for path in paths:
        bad = copy.deepcopy(doc)
        item = bad
        for key in path[:-1]:
            item = item[key]
        if path[-1] == 'frozen_digest':
            item['frozen_digest'] = '0' * 64
        else:
            node = item[path[-1]]
            if isinstance(node, list):
                if node and isinstance(node[0], list):
                    node[0][0] += 1
                else:
                    node[0] += 1
            else:
                item[path[-1]] = node ^ 1
        try:
            check(bad)
        except Exception:
            continue
        raise AssertionError(f'tamper accepted: {path}')
    print('Rejected six tampered expectations.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--tamper-test', action='store_true')
    args = ap.parse_args()
    doc = json.loads(SAMPLE.read_text(encoding='utf-8'))
    n1, n2, n3, n4, n5 = check(doc)
    print(f'Matched primary {n1} events; control {n2}; rhythm variants {n3}; blind {n4}; baseline evidence {n5}.')
    if args.tamper_test:
        tamper_test(doc)
