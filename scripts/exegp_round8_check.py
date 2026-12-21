#!/usr/bin/env python3
"""EXEGP (A89J) round-8 offline checker for samples/round8/samples.json.

Reads the committed JSON file from disk and verifies two layers separately:
  A. local_first_actor: comparison given a known live word and known record state;
  B. continuous_predict: prediction from opening input (pre-selection word + records).

  python3 scripts/exegp_round8_check.py
  python3 scripts/exegp_round8_check.py --tamper-test
"""
import argparse, copy, json, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / 'docs' / 'exegp' / 'samples' / 'round8' / 'samples.json'
BEATS = {(1,3), (3,4), (4,2), (2,1)}


def nxt(x):
    t = ((x + 0x8D94) & 0xFFFFFFFF) * 5 & 0xFFFFFFFF
    return ((t & 0xFF) << 8) | ((t >> 8) & 0xFF)


def adv(x, n):
    for _ in range(n):
        x = nxt(x)
    return x


def bits8(x):
    out = []
    for _ in range(8):
        x = nxt(x)
        out.append(x & 1)
    return out


def eligible(st):
    return st['hp'] > 0 and st['sp'] > 0


def element_compare(pe, oe, psp, osp, live):
    """Return (winner_side, tied). side is 'player' or 'opponent'."""
    if pe == oe:
        if psp != osp:
            return ('player' if psp > osp else 'opponent'), False
        return ('player' if (adv(live, 2) & 1) == 0 else 'opponent'), True
    if pe == 0:
        return 'opponent', False
    if oe == 0:
        return 'player', False
    if (pe, oe) in BEATS:
        return 'player', False
    if (oe, pe) in BEATS:
        return 'opponent', False
    if psp != osp:
        return ('player' if psp > osp else 'opponent'), False
    return ('player' if (adv(live, 2) & 1) == 0 else 'opponent'), True


def local_first_actor(live, p_state, o_state):
    """Known real-time state local comparison. Returns (actor_record, tie_bool)."""
    pe, oe = eligible(p_state), eligible(o_state)
    if not pe and not oe:
        return None, False
    if pe and not oe:
        return p_state['record'], False
    if oe and not pe:
        return o_state['record'], False
    side, tied = element_compare(p_state['elem'], o_state['elem'], p_state['sp'], o_state['sp'], live)
    return (p_state['record'] if side == 'player' else o_state['record']), tied


def continuous_predict(opening, rules):
    live = adv(int(opening['pre_selection_word'], 16), opening['selection_draws'])
    states = {int(k): dict(v) for k, v in opening['opening_records'].items()}
    pl = opening['player_records']; op = opening['opponent_records']
    extra_map = {int(k): v for k, v in rules['action_draws']['per_chip_extra'].items()}
    pairs = []; order = []; stopped = None
    for i in range(3):
        pid, oid = pl[i], op[i + 1]
        ps, os_ = states[pid], states[oid]
        ps['record'] = pid; os_['record'] = oid
        pe, oe = eligible(ps), eligible(os_)
        pair = {'pair_index': i, 'player': pid, 'opponent': oid, 'pre_action_live': '0x%04X' % live,
                'player_eligible': pe, 'opponent_eligible': oe}
        if not pe and not oe:
            pair['actions'] = []
            pairs.append(pair); continue
        if pe and not oe:
            first, tied, actions = pid, False, [pid]
        elif oe and not pe:
            first, tied, actions = oid, False, [oid]
        else:
            first, tied = local_first_actor(live, ps, os_)
            actions = [first, oid if first == pid else pid]
        pair['tie'] = tied
        if tied:
            pair['tie_two_updates'] = '0x%04X' % adv(live, 2)
            pair['tie_low_bit'] = adv(live, 2) & 1
        pair['first_actor'] = first
        pair['predicted_actions'] = []
        for j, rid in enumerate(actions):
            st = states[rid]
            extra = extra_map.get(st['chip'])
            if extra is None:
                pair['predicted_actions'].append({'record': rid, 'draws': None, 'unknown': 'chip %s extra not measured' % st['chip']})
                stopped = 'unknown_chip_extra_%s_pair_%d' % (st['chip'], i)
                break
            draws = 1 + extra + (1 if (tied and j == 0) else 0)
            pair['predicted_actions'].append({'record': rid, 'draws': draws, 'live_after': '0x%04X' % adv(live, draws)})
            live = adv(live, draws)
            st['sp'] = 0
            order.append(rid)
        pairs.append(pair)
        if stopped:
            break
    return {'turn': opening.get('turn'), 'pre_selection_word': opening['pre_selection_word'],
            'post_selection_word': '0x%04X' % adv(int(opening['pre_selection_word'], 16), opening['selection_draws']),
            'pairs': pairs, 'predicted_record_order_pairs_only': order,
            'after_pairs_live': '0x%04X' % live,
            'root': {'record': op[0], 'draws': None, 'status': 'unknown_root_draw_count_not_predicted'},
            'stopped': stopped}


def flatten_pred(po):
    out = []
    for p in po['pairs']:
        for a in p.get('predicted_actions', []):
            out.append({'pair_index': p['pair_index'], 'record': a['record'], 'draws': a.get('draws'), 'live_to': a.get('live_after')})
    return out


def check(path):
    doc = json.loads(Path(path).read_text(encoding='utf-8'))
    errs = []; lines = []
    if doc.get('schema') != 'exegp-round8-sample-v1':
        errs.append('bad schema %r' % doc.get('schema'))
    rules = doc['rules']
    extra_map = {int(k): v for k, v in rules['action_draws']['per_chip_extra'].items()}

    # 0. draw table and call-count checks
    for row in doc['draw_count_table']:
        cid = row['chip']
        ex = extra_map.get(cid)
        if ex is None or row['nontie_steps'] != 1 + ex or row['tie_steps'] != row['nontie_steps'] + 1:
            errs.append('draw_count_table chip %s inconsistent' % cid)
    lines.append('draw_count_table: %d chips consistent' % len(doc['draw_count_table']))
    for c in doc['call_count_checks']:
        lf = int(c['live_from'], 16); lt = int(c['live_to'], 16)
        if c['net_steps'] != c['pc_calls']:
            errs.append('%s frame %s net_steps != pc_calls' % (c['scenario'], c['frame']))
        if adv(lf, c['pc_calls']) != lt:
            errs.append('%s frame %s live_to != adv(live_from, pc_calls)' % (c['scenario'], c['frame']))
        if 'call_sites' in c and len(c['call_sites']) != c['pc_calls']:
            errs.append('%s frame %s call_sites count mismatch' % (c['scenario'], c['frame']))
        for s in c.get('call_sites', []):
            if s not in rules['call_sites']:
                errs.append('%s frame %s unknown call site %s' % (c['scenario'], c['frame'], s))
    lines.append('call_count_checks: %d frames verified (net steps = PC call count = adv count)' % len(doc['call_count_checks']))

    # 1. local element matrix
    em = doc['local_cases']['element_matrix']
    em_ok = 0; em_first = None
    for i, r in enumerate(em):
        lhs = {'record': 0, 'hp': 1, 'sp': r['psp'], 'elem': r['pelem']}
        rhs = {'record': 12, 'hp': 1, 'sp': r['osp'], 'elem': r['oelem']}
        first, tied = local_first_actor(int(r['live_before'], 16), lhs, rhs)
        if first != r['observed_first']:
            errs.append('element_matrix row %d observed %s != local %s' % (i, r['observed_first'], first))
        if first != r['predicted_first']:
            errs.append('element_matrix row %d stored predicted %s != local %s' % (i, r['predicted_first'], first))
        if first == r['observed_first'] and first == r['predicted_first']:
            em_ok += 1
        elif em_first is None:
            em_first = i
    lines.append('local element_matrix: %d/%d first actors matched, first deviation %r' % (em_ok, len(em), em_first))

    # 2. selection bit counterexample
    sel = doc['local_cases']['selection_bit_counterexample']
    sel_ok = 0
    for s in sel:
        st = int(s['state'], 16)
        b = ''.join(str(x) for x in bits8(st))
        if b != s['bits8']:
            errs.append('selection %s bits8 mismatch %s != %s' % (s['state'], b, s['bits8']))
        live = adv(st, 8); tie = adv(live, 2); first = 0 if (tie & 1) == 0 else 12
        if '0x%04X' % live != s['live_pre_action'] or '0x%04X' % tie != s['two_updates']:
            errs.append('selection %s live/tie mismatch' % s['state'])
        if first != s['predicted_first'] or first != s['observed_first']:
            errs.append('selection %s first actor mismatch' % s['state'])
        else:
            sel_ok += 1
    if len(sel) >= 3 and (sel[1]['bits8'] == sel[2]['bits8'] and sel[1]['observed_first'] != sel[2]['observed_first']):
        lines.append('selection_bit_counterexample: %d/%d matched; 0x%s and 0x%s share bits8=%s but first actors are %s and %s' % (
            sel_ok, len(sel), sel[1]['state'][2:], sel[2]['state'][2:], sel[1]['bits8'], sel[1]['observed_first'], sel[2]['observed_first']))
    else:
        errs.append('selection counterexample pair missing or not distinguishing')

    # 3. local trace pair action inputs
    lc = doc['local_cases']['trace_pair_action_inputs']
    lc_ok = 0; lc_first = None
    for i, c in enumerate(lc):
        ps = {'record': c['player']['record'], 'chip': c['player']['chip'], 'hp': c['player']['hp'],
              'sp': c['player']['sp'], 'elem': c['player']['elem']}
        os_ = {'record': c['opponent']['record'], 'chip': c['opponent']['chip'], 'hp': c['opponent']['hp'],
               'sp': c['opponent']['sp'], 'elem': c['opponent']['elem']}
        first, tied = local_first_actor(int(c['live_before'], 16), ps, os_)
        if first != c['actor']:
            errs.append('local trace case %d (%s frame %s) observed %s != local %s' % (i, c['trace'], c['frame'], c['actor'], first))
        else:
            lc_ok += 1
        if first != c['actor'] and lc_first is None:
            lc_first = {'trace': c['trace'], 'frame': c['frame'], 'pred': first, 'obs': c['actor']}
    lines.append('local trace_pair_action_inputs: %d/%d action frames matched, first deviation %r' % (lc_ok, len(lc), lc_first))

    # 4. continuous scenarios
    cont = doc['continuous_scenarios']
    cont_pairs_live_ok = cont_pairs_live_total = 0
    cont_pairs_actor_ok = cont_pairs_actor_total = 0
    cont_actions_ok = cont_actions_total = 0
    cont_first_dev = None
    for s in cont:
        opening = dict(s['opening']); opening['turn'] = s['turn']
        calc = continuous_predict(opening, rules)
        stored = s['frozen_predictions']
        # compare calc against stored frozen predictions
        if calc['post_selection_word'] != stored['post_selection_word'] or calc['after_pairs_live'] != stored['after_pairs_live']:
            errs.append('%s continuous post/after live mismatch' % s['id'])
        for cp, sp in zip(calc['pairs'], stored['pairs']):
            for key in ('pre_action_live', 'first_actor', 'tie', 'player_eligible', 'opponent_eligible'):
                if cp.get(key) != sp.get(key):
                    errs.append('%s pair %s field %s calc %r != stored %r' % (s['id'], cp['pair_index'], key, cp.get(key), sp.get(key)))
            ca = [{k: a.get(k) for k in ('record', 'draws', 'live_after')} for a in cp.get('predicted_actions', [])]
            sa = [{k: a.get(k) for k in ('record', 'draws', 'live_after')} for a in sp.get('predicted_actions', [])]
            if ca != sa:
                errs.append('%s pair %s actions calc %r != stored %r' % (s['id'], cp['pair_index'], ca, sa))
        # compare with observed pair actions
        obs_acts = s['observed_pair_actions']
        obs_by_pair = {0: [], 1: [], 2: []}
        pl = opening['player_records']; op = opening['opponent_records']
        for a in obs_acts:
            rec = a['record']
            for i in range(3):
                if rec == pl[i] or rec == op[i + 1]:
                    obs_by_pair[i].append(a); break
        flat = flatten_pred(calc)
        if s.get('ko_truncation'):
            # documented partial prediction: verify no errors on pairs 0 and 1 actors/live, and stop at KO draws
            p0 = stored['pairs'][0]; p1 = stored['pairs'][1]
            if not obs_by_pair[0] or obs_by_pair[0][0]['live_from'].lower() != p0['pre_action_live'].lower() or obs_by_pair[0][0]['record'] != p0.get('first_actor'):
                errs.append('%s T3 pair0 mismatch' % s['id'])
            if not obs_by_pair[1] or obs_by_pair[1][0]['live_from'].lower() != p1['pre_action_live'].lower() or obs_by_pair[1][0]['record'] != p1.get('first_actor'):
                errs.append('%s T3 pair1 actor/pre live mismatch' % s['id'])
            if obs_pair:=obs_by_pair[2]:
                errs.append('%s T3 pair2 observed despite KO truncation' % s['id'])
            lines.append('%s: KO stop verified (pair0 live/actor, pair1 live/actor; pair1 draw pred %s vs obs %s; pair2 not observed)' % (
                s['id'], p1['predicted_actions'][0].get('draws'), obs_by_pair[1][0]['draws'] if obs_by_pair[1] else None))
            continue
        # normal scenario: require all pairs/actions match
        dev = None
        for p in calc['pairs']:
            i = p['pair_index']; cont_pairs_live_total += 1; cont_pairs_actor_total += 1
            oa = obs_by_pair.get(i, [])
            if oa and 'pre_action_live' in p:
                if oa[0]['live_from'].lower() == p['pre_action_live'].lower(): cont_pairs_live_ok += 1
                elif dev is None: dev = {'pair': i, 'field': 'pre_action_live', 'pred': p['pre_action_live'], 'obs': oa[0]['live_from']}
                if oa[0]['record'] == p.get('first_actor'): cont_pairs_actor_ok += 1
                elif dev is None: dev = {'pair': i, 'field': 'first_actor', 'pred': p.get('first_actor'), 'obs': oa[0]['record']}
            elif dev is None:
                dev = {'pair': i, 'field': 'missing_observed_pair'}
        for pa, oa in zip(flat, obs_acts):
            cont_actions_total += 1
            if pa['record'] == oa['record'] and pa['draws'] == oa['draws'] and pa['live_to'].lower() == oa['live_to'].lower():
                cont_actions_ok += 1
            elif dev is None:
                dev = {'record': pa['record'], 'field': 'draws_or_live', 'pred': pa, 'obs': oa}
        if len(flat) != len(obs_acts) and dev is None:
            dev = {'field': 'action_count', 'pred': len(flat), 'obs': len(obs_acts)}
        if dev is not None:
            errs.append('%s continuous deviation %r' % (s['id'], dev))
        if cont_first_dev is None and dev is not None:
            cont_first_dev = {'scenario': s['id'], **dev}
        lines.append('%s: pairs live/actor %s/%s, actions %s/%s' % (s['id'],
            sum(1 for p in calc['pairs'] if obs_by_pair[p['pair_index']] and obs_by_pair[p['pair_index']][0]['live_from'].lower()==p['pre_action_live'].lower()), len(calc['pairs']),
            sum(1 for pa,oa in zip(flat,obs_acts) if pa['record']==oa['record'] and pa['draws']==oa['draws'] and pa['live_to'].lower()==oa['live_to'].lower()), len(flat)))
    lines.append('continuous scenarios total: pairs live %d/%d, pair actors %d/%d, actions %d/%d, first deviation %r' % (
        cont_pairs_live_ok, cont_pairs_live_total, cont_pairs_actor_ok, cont_pairs_actor_total, cont_actions_ok, cont_actions_total, cont_first_dev))
    # check stop/frozen notes
    for s in cont:
        if s['id'] == 'R8-C-BASELINE-T3': continue
        if s['frozen_predictions'].get('root', {}).get('draws') is not None:
            errs.append('%s predicted unknown root draws' % s['id'])
        if s['frozen_predictions'].get('stopped') is not None:
            errs.append('%s stopped unexpectedly: %s' % (s['id'], s['frozen_predictions'].get('stopped')))

    # 5. heldout same path states
    h = doc['heldout_same_path']['cases']
    h_ok = 0; h_first = None
    for i, c in enumerate(h):
        st = int(c['state'], 16)
        b = ''.join(str(x) for x in bits8(st))
        live = adv(st, 8); tie = adv(live, 2); first = 0 if (tie & 1) == 0 else 12
        if b != c['bits8'] or b[:6] != '000001':
            errs.append('heldout %s bits8 mismatch' % c['state'])
        if '0x%04X' % live != c['predicted_action_live'] or '0x%04X' % tie != c['predicted_tie_two_updates']:
            errs.append('heldout %s live/tie mismatch' % c['state'])
        if first != c['predicted_first_actor']:
            errs.append('heldout %s predicted actor mismatch' % c['state'])
        if first == c['observed_first_actor'] and c['observed_action_live'] == c['predicted_action_live']:
            h_ok += 1
        elif h_first is None:
            h_first = {'state': c['state'], 'pred': first, 'obs': c['observed_first_actor']}
    if h_ok != len(h):
        errs.append('heldout first deviation %r' % h_first)
    lines.append('heldout_same_path: %d/%d states matched (first deviation %r)' % (h_ok, len(h), h_first))

    # 6. rechecks
    rc = doc['rechecks']
    bl = rc['R8-BL02_record11_zero_hp']
    ev = bl['event']
    if ev.get('actor') != 11 or ev.get('draws') != 4 or ev.get('live_from') != '0xE33D' or ev.get('live_to') != '0x609E':
        errs.append('BL02 root event mismatch')
    if not ev.get('navi_hp') or (ev['navi_hp']['left_delta'] == 0 and ev['navi_hp']['right_delta'] == 0):
        pass
    else:
        errs.append('BL02 root event has an HP change')
    sw = bl['root_live_word_sweep']
    if not all(x['steps'] == 4 for x in sw):
        errs.append('BL02 sweep steps not all 4')
    outcomes = {x['left_delta'] for x in sw}
    if -30 not in outcomes or 0 not in outcomes:
        errs.append('BL02 sweep does not show both -30 and 0 outcomes')
    for want in sw:
        if want['live_before'] == '0x1534' and want['left_delta'] != -30:
            errs.append('BL02 sweep 0x1534 not -30')
        if want['live_before'] == '0xE33D' and want['left_delta'] != 0:
            errs.append('BL02 sweep 0xE33D not 0')
    lines.append('recheck BL02: record 11 zero delta reproduced; sweep %d entries, outcomes %s, all steps 4' % (len(sw), sorted(str(x) for x in outcomes)))
    u = rc['R8-U01_record15_destroyed']
    ev = u['event']
    if ev.get('actor') != 1 or ev.get('draws') != 3 or ev.get('record_hp_changes') != [[15, 70, 0]]:
        errs.append('U01 event mismatch %r' % ev)
    if not ev.get('navi_hp') or ev['navi_hp']['right_delta'] != -90:
        errs.append('U01 navi delta mismatch')
    us = u['chip31_live_word_sweep']
    see = {x['live_before']: x for x in us}
    if not any(ch == [15, 70, 0] for ch in see['0xF9A1']['opp_chip_hp_change']):
        errs.append('U01 sweep F9A1 does not destroy record 15')
    if not any(ch == [13, 40, 0] for ch in see['0xCF97']['opp_chip_hp_change']):
        errs.append('U01 sweep CF97 does not destroy record 13')
    if see['0x1534']['opp_chip_hp_change']:
        errs.append('U01 sweep 1534 destroys a chip')
    if not ({2, 3} <= {x['steps'] for x in us}):
        errs.append('U01 sweep did not show variable draw count 2 and 3')
    if u['observed_turn3_actions'] != [11487, 12133, 12686, 13342, 13863]:
        errs.append('U01 turn3 action frames mismatch')
    lines.append('recheck U01: record 15 destroyed at frame 11487; sweep %d entries shows targets 15/13/none and steps 2/3' % len(us))
    b3 = rc['R8-B03_ko_truncation']
    evs = b3['events']
    ev12004 = next((e for e in evs if e['frame'] == 12004), None)
    if not ev12004 or ev12004.get('actor') != 3 or not ev12004.get('word') or not ev12004['word'][1].startswith('04'):
        errs.append('B03 KO event mismatch')
    if not any(c['scenario']=='baseline_T3' and c['frame']==12004 and '0x0802C4AD' in c.get('call_sites',[]) for c in doc['call_count_checks']):
        errs.append('B03 KO call site missing')
    lines.append('recheck B03: record 3 KO at frame 12004, word 04..., extra call 0x0802C4AD, pair 2 truncated')
    nv = rc['navi_records']
    if nv['player_navi_record']['record'] != -1 or nv['player_navi_record']['chip'] != 200 or nv['player_navi_record']['hp_addr'] != '0x0200B832':
        errs.append('navi record -1 mismatch')
    if nv['opponent_navi_record']['record'] != 11 or nv['opponent_navi_record']['chip'] != 239 or nv['opponent_navi_record']['hp_addr'] != '0x0200B8C2':
        errs.append('navi record 11 mismatch')
    lines.append('navi_records: record -1 (chip 200, HP 0x0200B832) and record 11 (chip 239, HP 0x0200B8C2)')

    return errs, lines


def tamper_test(path):
    base = json.loads(Path(path).read_text(encoding='utf-8'))
    tests = []
    bad = copy.deepcopy(base)
    bad['local_cases']['element_matrix'][0]['observed_first'] = 12 if bad['local_cases']['element_matrix'][0]['observed_first'] != 12 else 0
    tests.append(('local element matrix observed_first', bad))
    bad = copy.deepcopy(base)
    bad['heldout_same_path']['cases'][0]['observed_first_actor'] = 12 if bad['heldout_same_path']['cases'][0]['observed_first_actor'] != 12 else 0
    tests.append(('heldout continuous observed_first_actor', bad))
    bad = copy.deepcopy(base)
    bad['continuous_scenarios'][0]['observed_pair_actions'][0]['record'] = 12 if bad['continuous_scenarios'][0]['observed_pair_actions'][0]['record'] != 12 else 0
    tests.append(('continuous scenario observed record', bad))
    ok = True
    for name, bad in tests:
        with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
            json.dump(bad, f); tmp = Path(f.name)
        try:
            errs, _ = check(tmp)
        finally:
            tmp.unlink()
        if not errs:
            print('[FAIL] tamper not detected: %s' % name); ok = False
        else:
            print('[OK] tamper detected (%s): %s' % (name, errs[0]))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description='EXEGP round-8 offline checker')
    ap.add_argument('--samples', default=str(DEFAULT))
    ap.add_argument('--tamper-test', action='store_true')
    a = ap.parse_args()
    if a.tamper_test:
        return tamper_test(a.samples)
    errs, lines = check(a.samples)
    for l in lines:
        print('  OK  ' + l[:180])
    if errs:
        for e in errs[:40]:
            print('  ERR ' + e[:240])
        print('[FAIL] exegp_round8_check: %d errors' % len(errs))
        return 1
    print('[OK] exegp_round8_check: all checks held')
    return 0


if __name__ == '__main__':
    sys.exit(main())