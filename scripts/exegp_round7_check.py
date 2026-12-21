#!/usr/bin/env python3
"""EXEGP (A89J) round 7: offline checker for samples/round7/samples.json.

Reads the committed JSON file from disk and verifies:
  - the generator states, bits and paths agree with 0x0803FDC8 / 0x08028F44;
  - the round-7 pair rule predicts every observed actor order;
  - the same-speed reversal samples flip with the generator draw-7 bit;
  - the chip 52 / record 14 boundary samples move with the opponent SP;
  - the pair-model counterexample and the priority-bit samples hold;
  - the blind-test predictions and their first divergences/hit counts match.

  python3 scripts/exegp_round7_check.py
  python3 scripts/exegp_round7_check.py --tamper-test
"""
import argparse
import copy
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT = ROOT / 'docs' / 'exegp' / 'samples' / 'round7' / 'samples.json'


def nxt(x):
    t = ((x + 0x8D94) & 0xFFFFFFFF) * 5 & 0xFFFFFFFF
    return ((t & 0xFF) << 8) | ((t >> 8) & 0xFF)


def bits8(x):
    out = []
    for _ in range(8):
        x = nxt(x)
        out.append(x & 1)
    return out


def adv8(x):
    for _ in range(8):
        x = nxt(x)
    return x


def path_from_bits(bits3):
    prev = 0
    slots = []
    for i, b in enumerate(bits3):
        slot = prev + (i + 1) + b
        prev = slot
        slots.append(slot)
    return slots


def eligible(state):
    return state['hp'] > 0 and state['sp'] > 0


def has_priority(state):
    return bool(state['w6'] & 0x4000)


def predict_turn(turn, bits, player_records, opponent_records, record_state):
    """Return the record order for one turn from the round-7 rule."""
    tie_bit = bits[6]
    order = []
    for i in range(3):
        p = player_records[i]
        o = opponent_records[i + 1]
        sp = record_state[str(p)]
        so = record_state[str(o)]
        pe, oe = eligible(sp), eligible(so)
        if not pe and not oe:
            continue
        if pe and not oe:
            order.append(p)
            continue
        if oe and not pe:
            order.append(o)
            continue
        if has_priority(sp) != has_priority(so):
            first, second = (p, o) if has_priority(sp) else (o, p)
        elif sp['sp'] != so['sp']:
            first, second = (p, o) if sp['sp'] > so['sp'] else (o, p)
        else:
            first, second = (p, o) if tie_bit == ((turn + i) & 1) else (o, p)
        order.extend([first, second])
    root = 11
    if str(root) in record_state and eligible(record_state[str(root)]):
        order.append(root)
    return order


def observed_order(sample):
    return sample['observed_order']


def check(path):
    doc = json.loads(Path(path).read_text(encoding='utf-8'))
    errors = []
    notes = []
    if doc.get('schema') != 'exegp-round7-sample-v1':
        errors.append('bad schema %r' % doc.get('schema'))
    samples = doc.get('samples') or []
    if not samples:
        errors.append('no samples')
    by_id = {}
    for s in samples:
        sid = s.get('id')
        if sid in by_id:
            errors.append('duplicate sample id %r' % sid)
        by_id[sid] = s
        sel = s['selection']
        before = int(sel['state_before'], 16)
        b = bits8(before)
        if sel.get('bits') != b:
            errors.append('%s: bits %r != generator bits %r' % (sid, sel.get('bits'), b))
        if sel.get('tie_bit') != b[6]:
            errors.append('%s: tie_bit mismatch' % sid)
        if sel.get('state_after') is not None:
            after = int(sel['state_after'], 16)
            if adv8(before) != after:
                errors.append('%s: state_after %04X != adv8 %04X' % (sid, after, adv8(before)))
        ps = path_from_bits(b[:3])
        os_ = path_from_bits(b[3:6])
        if sel.get('player_slots') != ps:
            errors.append('%s: player_slots %r != %r' % (sid, sel.get('player_slots'), ps))
        if sel.get('opponent_slots') != os_:
            errors.append('%s: opponent_slots %r != %r' % (sid, sel.get('opponent_slots'), os_))
        if sel.get('player_records') != [x - 1 for x in ps]:
            errors.append('%s: player_records mismatch' % sid)
        if sel.get('opponent_records') != [11] + [11 + x for x in os_]:
            errors.append('%s: opponent_records mismatch' % sid)
        pred = predict_turn(s['turn'], b, sel['player_records'], sel['opponent_records'],
                            s['record_state'])
        if s.get('predicted_order') != pred:
            errors.append('%s: stored predicted_order %r != rule %r' % (sid, s.get('predicted_order'), pred))
        obs = observed_order(s)
        if s.get('truncated_by_ko'):
            if obs != pred[:len(obs)]:
                errors.append('%s: KO-truncated observed %r is not a prefix of %r' % (sid, obs, pred))
        elif obs != pred:
            errors.append('%s: observed_order %r != rule %r' % (sid, obs, pred))
        if sid in ('R7-BL01', 'R7-BL02'):
            pr = s.get('pre_run_prediction')
            if not pr:
                errors.append('%s: missing pre_run_prediction' % sid)
                continue
            ao = pr['actor_order']
            ob = s.get('observed_actor_order')
            if len(ao) != len(ob):
                errors.append('%s: actor_order length mismatch' % sid)
            else:
                hits = sum(1 for x, y in zip(ao, ob) if x == y)
                first = next((i for i, (x, y) in enumerate(zip(ao, ob)) if x != y), None)
                if hits != pr['order_hits'] or len(ao) != pr['total']:
                    errors.append('%s: order hits %d/%d != stored %d/%d' % (sid, hits, len(ao), pr['order_hits'], pr['total']))
                if first != pr['first_actor_divergence']:
                    errors.append('%s: first actor divergence %r != stored %r' % (sid, first, pr['first_actor_divergence']))
            # delta comparison: last two entries of each pre-run delta
            pd = [[d[-2], d[-1]] for d in pr['deltas']]
            od = [[e['left_delta'], e['right_delta']] for e in s['observed_events']]
            if len(pd) != len(od):
                errors.append('%s: delta length mismatch' % sid)
            else:
                dh = sum(1 for x, y in zip(pd, od) if x == y)
                dfirst = next((i for i, (x, y) in enumerate(zip(pd, od)) if x != y), None)
                if dh != pr['delta_hits'] or len(pd) != pr['delta_total']:
                    errors.append('%s: delta hits %d/%d != stored %d/%d' % (sid, dh, len(pd), pr['delta_hits'], pr['delta_total']))
                if dfirst != pr['first_delta_divergence']:
                    errors.append('%s: first delta divergence %r != stored %r' % (sid, dfirst, pr['first_delta_divergence']))

    # coverage checks
    def need(sid):
        if sid not in by_id:
            errors.append('missing sample %s' % sid)
            return None
        return by_id[sid]

    # 1. same-speed reversal with fixed first six bits
    t1 = need('R7-T01'); t2 = need('R7-T02')
    if t1 and t2:
        if t1['selection']['bits'][:6] != t2['selection']['bits'][:6]:
            errors.append('R7-T01/T02 do not share the first six bits')
        if t1['selection']['bits'][6] == t2['selection']['bits'][6]:
            errors.append('R7-T01/T02 tie bits are not different')
        if t1['observed_order'][:2] != [0, 12] or t2['observed_order'][:2] != [12, 0]:
            errors.append('R7-T01/T02 tie reversal not observed')
        notes.append('same-speed turn-1 reversal: tie bit 1 -> 0,12; tie bit 0 -> 12,0')
    t5 = need('R7-T05'); t6 = need('R7-T06')
    if t5 and t6:
        if t5['observed_order'][:2] != [13, 0] or t6['observed_order'][:2] != [0, 13]:
            errors.append('R7-T05/T06 turn-2 tie reversal not observed')
        notes.append('same-speed turn-2 reversal: tie bit 1 -> 13,0; tie bit 0 -> 0,13')
    # 2. adjacent SP boundary moves with opponent record 14 SP
    groups = {}
    for s in samples:
        if s.get('kind') != 'adjacent_sp_boundary':
            continue
        r14 = s['record_state']['14']['sp']
        c52 = s['record_state']['2']['sp']
        groups.setdefault(r14, {})[c52] = s['observed_order']
    for r14 in (100, 120, 130, 160, 180):
        g = groups.get(r14)
        if not g:
            errors.append('missing boundary group for rec14 SP %d' % r14)
            continue
        if g.get(r14) != [0, 12, 14, 2, 5, 11]:
            errors.append('rec14=%d tie c52=%d order %r' % (r14, r14, g.get(r14)))
        if g.get(r14 + 1) != [0, 12, 2, 14, 5, 11]:
            errors.append('rec14=%d c52=%d order %r' % (r14, r14 + 1, g.get(r14 + 1)))
        notes.append('boundary moves with rec14 SP %d: c52=%d -> 14 before 2; c52=%d -> 2 before 14' % (r14, r14, r14 + 1))
    # 3. pair-model counterexample
    c01 = need('R7-C01')
    if c01:
        if c01['observed_order'] != [12, 0, 2, 14, 5, 11]:
            errors.append('R7-C01 order mismatch')
        if c01['observed_order'] == c01.get('global_sp_sort_would_be'):
            errors.append('R7-C01 does not contradict the global SP sort')
        notes.append('pair counterexample: rec0 SP 50 acts second, before rec2 SP 160')
    # 4. priority bit
    p1 = need('R7-P01'); p2 = need('R7-P02')
    if p1 and p2:
        if p1['observed_order'][:2] != [12, 0] or p2['observed_order'][:2] != [0, 12]:
            errors.append('priority bit samples do not flip pair 1')
        if not (p2['record_state']['0']['w6'] & 0x4000):
            errors.append('R7-P02 lacks the priority bit')
        notes.append('priority bit 0x4000 on rec0 flips 12,0 to 0,12 at SP 90 vs 180')
    # 5. blind tests
    for sid in ('R7-BL01', 'R7-BL02'):
        s = need(sid)
        if s:
            pr = s['pre_run_prediction']
            notes.append('%s: actor hits %d/%d, first actor divergence %r, delta hits %d/%d, first delta divergence %r' % (
                sid, pr['order_hits'], pr['total'], pr['first_actor_divergence'],
                pr['delta_hits'], pr['delta_total'], pr['first_delta_divergence']))
    return errors, notes


def tamper_test(path):
    doc = json.loads(Path(path).read_text(encoding='utf-8'))
    bad = copy.deepcopy(doc)
    target = next(s for s in bad['samples'] if s['id'] == 'R7-B01')
    target['observed_order'][0], target['observed_order'][1] = target['observed_order'][1], target['observed_order'][0]
    with tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8') as f:
        json.dump(bad, f)
        tmp = Path(f.name)
    try:
        errors, _ = check(tmp)
    finally:
        tmp.unlink()
    if not errors:
        print('[FAIL] tampered sample passed the checker')
        return 1
    print('[OK] tamper detected: %s' % errors[0])
    return 0


def main():
    ap = argparse.ArgumentParser(description='EXEGP round-7 offline checker')
    ap.add_argument('--samples', default=str(DEFAULT))
    ap.add_argument('--tamper-test', action='store_true')
    a = ap.parse_args()
    if a.tamper_test:
        return tamper_test(a.samples)
    errors, notes = check(a.samples)
    for n in notes:
        print('  OK  ' + n[:118])
    if errors:
        for e in errors:
            print('  ERR ' + e)
        print('[FAIL] exegp_round7_check: %d errors' % len(errors))
        return 1
    print('[OK] exegp_round7_check: %d samples, %d checks held' % (
        len(json.loads(Path(a.samples).read_text(encoding='utf-8'))['samples']), len(notes)))
    return 0


if __name__ == '__main__':
    sys.exit(main())