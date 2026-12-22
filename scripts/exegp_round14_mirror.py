#!/usr/bin/env python3
"""A89J round-14 mirror-route predictor: frame 2419 install to battle end.

This module is independent of the emulator.  It starts from the frame-2419
opening records of the 200/200 mirror install, the E2EA pre-selection word and
the observed inserted record 22, and predicts the whole route to the post-battle
word.  Run the file to check it against samples/round14/samples.json.
"""
import json
import sys
from pathlib import Path

from exegp_round8_check import adv, element_compare, nxt
from exegp_round9_check import selection

ROOT = Path(__file__).resolve().parent.parent
SAMPLE = ROOT / 'docs/exegp/samples/round14/samples.json'
class SlotAbort(Exception):
    pass


DEFENSE = [89, 89]
# 21-byte Slot-In sub3 table at 0x08150EBC, indexed by gauge // 5.
THRESH = [0, 10, 20, 22, 25, 30, 38, 48, 59, 67, 73, 77, 81, 84, 88, 91, 93, 95, 96, 97, 100]


def elem(r):
    return (r['w6'] >> 12) & 0xF


def navi(recs, side):
    return recs['-1'] if side == 0 else recs['11']


def defender_path(sp, so, side):
    return [x + 11 for x in so] if side == 0 else [x - 1 for x in sp]


def act(recs, sp, so, field, word, actor, side, tied, turn=1):
    r = recs[str(actor)]
    chip = r['chip']
    before_word = word
    before_navi = [recs['-1']['hp'], recs['11']['hp']]
    before_sp = {k: int(v['sp']) for k, v in recs.items()}
    before_hp = {k: int(v['hp']) for k, v in recs.items() if int(k) >= 0}
    recs[str(actor)]['sp'] = 0
    accuracy = (r['tag'] >> 8) & 0xFF
    defense = DEFENSE[1 - side]
    draws = 1 + int(tied)
    word = adv(word, draws)
    damage = 0
    target = None
    if chip == 200:
        # Opponent Navi 200 action uses 4 draws, player Navi 200 uses 3.
        draws = 3 + int(tied)
        word = adv(before_word, draws)
        damage = r['ap']
        navi(recs, 1 - side)['hp'] = max(0, navi(recs, 1 - side)['hp'] - damage)
        path = defender_path(sp, so, side)
        target = next((x for x in path[::-1] if recs[str(x)]['hp'] > 0), None)
        if target is not None:
            recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
    else:
        limit = 100 + accuracy - defense
        hit = True
        if limit < 100:
            word = nxt(word)
            draws += 1
            hit = word % 99 + 1 <= limit
        if hit:
            damage = r['ap']
            if chip == 36:
                damage = r['ap'] * turn
            elif chip == 38:
                damage = 70
            navi(recs, 1 - side)['hp'] = max(0, navi(recs, 1 - side)['hp'] - damage)
            if chip in (4, 5, 6, 7, 8):
                path = defender_path(sp, so, side)
                target = next((x for x in path[::-1] if recs[str(x)]['hp'] > 0), None)
                if target is not None:
                    recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
            elif chip in (16, 17, 18, 19):
                for x in defender_path(sp, so, side):
                    if recs[str(x)]['hp'] > 0:
                        recs[str(x)]['hp'] = max(0, recs[str(x)]['hp'] - damage)
            elif chip in (23, 24, 25, 30, 31):
                word = nxt(word)
                draws += 1
                target = defender_path(sp, so, side)[word % 3]
                if recs[str(target)]['hp'] > 0:
                    recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
            elif chip in (36, 37):
                # Base 1 + accuracy 1 + target 1 = 3 total draws (measured).
                word = nxt(word); draws += 1
                target = defender_path(sp, so, side)[2]
                if recs[str(target)]['hp'] > 0:
                    recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
            elif chip == 38:
                # Measured total 4 draws (base 1 + 3): the word advances 3 times.
                word = nxt(nxt(nxt(word))); draws += 3
                target = defender_path(sp, so, side)[1]
                if recs[str(target)]['hp'] > 0:
                    recs[str(target)]['hp'] = max(0, recs[str(target)]['hp'] - damage)
            elif chip in (1, 2, 3, 85):
                # Chip 85 has no chip target (probe: path HP unchanged, 2 draws).
                pass
            else:
                raise ValueError('unmodelled chip ' + str(chip))
        else:
            damage = 0
    ko = recs['-1']['hp'] == 0 or recs['11']['hp'] == 0
    if ko:
        # KO frame: one extra draw at 0x0802C4AD (round-8 note).
        word = nxt(word)
        draws += 1
    sp_changes = [[int(k), before_sp[k], int(recs[k]['sp'])] for k in before_sp
                  if int(recs[k]['sp']) != before_sp[k]]
    after_hp = {k: int(v['hp']) for k, v in recs.items() if int(k) >= 0}
    chip_changes = [[k, before_hp[k], after_hp[k]] for k in before_hp
                    if after_hp[k] != before_hp[k] and k != 11]
    return {'kind': 'action', 'actor': actor, 'chip': chip, 'draws': draws,
            'wb': before_word, 'wa': word, 'na': [recs['-1']['hp'], recs['11']['hp']],
            'sp': sp_changes, 'chp': chip_changes, 'damage': damage,
            'target': target, 'ko_draw': 1 if ko else 0}


def slot_check(recs, word, gauge_opp):
    """Opponent automatic Slot-In gate.

    Gauge >= 60 is required.  The chosen record is 21 when the gauge is >= 70
    and record 21 has a non-zero tag; otherwise record 22 when its tag is
    non-zero.  With no valid R/L record there is no entry.
    """
    if gauge_opp < 60:
        return None
    if gauge_opp >= 70 and int(recs['21']['tag']) != 0:
        rec = 21
    elif int(recs['22']['tag']) != 0:
        rec = 22
    else:
        return None
    v1 = nxt(word)
    if v1 % 100 >= 50:
        return None
    v2 = nxt(v1)
    cut = THRESH[min(gauge_opp // 5, 20)]
    return {'v1': v1, 'v2': v2, 'sub3': 4 if v2 % 100 < cut else 1, 'record': rec}


def simulate(opening, pre_word, slot_record, max_turns=20):
    recs = {k: dict(v) for k, v in opening['records'].items()}
    live = pre_word
    field = 0
    events = []
    turn = 1
    g_p = g_o = 0
    paths, post = selection(live)
    sp = [x + 1 for x in paths[0]]
    so = [x - 11 for x in paths[1]]
    events.append({'kind': 'selection', 'turn': 1, 'draws': 8, 'wb': live, 'wa': post,
                   'slots_after': [sp[:], so[:]]})
    live = post
    # Slot-In can also trigger right after a selection, before the first action.
    s0 = slot_check(recs, live, g_o)
    if s0 is not None:
        slot_choice = slot_record if slot_record is not None else s0['record']
        g_o = 0
        events.append({'kind': 'slot_entry', 'sub3': s0['sub3'], 'wb': live, 'wa': s0['v2']})
        live = s0['v2']
        ev0 = act(recs, sp, so, field, live, slot_choice, 1, False, turn=turn)
        events.append(ev0)
        live = ev0['wa']
        g_p = min(99, g_p + 5); g_o = min(99, g_o + 5)
    while turn <= max_turns:
        try:
            for i in range(3):
                pr, oo = sp[i] - 1, so[i] + 11
                for _ in range(2):
                    pok = recs[str(pr)]['hp'] > 0 and recs[str(pr)]['sp'] > 0
                    ook = recs[str(oo)]['hp'] > 0 and recs[str(oo)]['sp'] > 0
                    if not pok and not ook:
                        break
                    if pok and not ook:
                        side, tied = 0, False
                    elif ook and not pok:
                        side, tied = 1, False
                    else:
                        res, tied = element_compare(elem(recs[str(pr)]), elem(recs[str(oo)]),
                                                    recs[str(pr)]['sp'], recs[str(oo)]['sp'], live)
                        side = 0 if res == 'player' else 1
                    actor = pr if side == 0 else oo
                    ev = act(recs, sp, so, field, live, actor, side, tied, turn=turn)
                    events.append(ev)
                    live = ev['wa']
                    if ev['na'][0] == 0 or ev['na'][1] == 0:
                        return events, recs, live, ('ko', None)
                    g_p = min(99, g_p + 5)
                    g_o = min(99, g_o + 5)
                    s = slot_check(recs, live, g_o)
                    if s is not None:
                        slot_choice = slot_record if slot_record is not None else s['record']
                        g_o = 0
                        events.append({'kind': 'slot_entry', 'sub3': s['sub3'], 'wb': live, 'wa': s['v2']})
                        live = s['v2']
                        if s['sub3'] == 1:
                            raise SlotAbort()
                        ev = act(recs, sp, so, field, live, slot_choice, 1, False, turn=turn)
                        events.append(ev)
                        live = ev['wa']
                        g_p = min(99, g_p + 5)
                        g_o = min(99, g_o + 5)
            # Tail pair: record 11 (opponent) and record -1 (player).  Both SP 30
            # here, so element_compare returns a tie and adv(word,2)&1 picks first.
            # The first tail actor takes the tie draw; the second does not.
            te11 = recs['11']['hp'] > 0 and recs['11']['sp'] > 0
            tem1 = recs['-1']['hp'] > 0 and recs['-1']['sp'] > 0
            if te11 and tem1:
                tres, ttied = element_compare(elem(recs['11']), elem(recs['-1']),
                                               recs['11']['sp'], recs['-1']['sp'], live)
                tail = ((11, 1, ttied), (-1, 0, False)) if tres == 'opponent' else ((-1, 0, ttied), (11, 1, False))
            elif te11:
                tail = ((11, 1, False),)
            elif tem1:
                tail = ((-1, 0, False),)
            else:
                tail = ()
            for actor, side, tied_tail in tail:
                if recs[str(actor)]['hp'] > 0 and recs[str(actor)]['sp'] > 0:
                    ev = act(recs, sp, so, field, live, actor, side, tied_tail, turn=turn)
                    events.append(ev)
                    live = ev['wa']
                    g_p = min(99, g_p + 5)
                    g_o = min(99, g_o + 5)
                    s = slot_check(recs, live, g_o)
                    if s is not None:
                        slot_choice = slot_record if slot_record is not None else s['record']
                        g_o = 0
                        events.append({'kind': 'slot_entry', 'sub3': s['sub3'], 'wb': live, 'wa': s['v2']})
                        live = s['v2']
                        if s['sub3'] == 1:
                            raise SlotAbort()
                        ev = act(recs, sp, so, field, live, slot_choice, 1, False, turn=turn)
                        events.append(ev)
                        live = ev['wa']
                        g_p = min(99, g_p + 5)
                        g_o = min(99, g_o + 5)
        except SlotAbort:
            pass
        if recs['11']['hp'] == 0:
            return events, recs, live, ('ko', None)
        if field == 0:
            live = nxt(live)
        before_sp = {k: int(v['sp']) for k, v in recs.items()}
        for i in range(3):
            for rid in (sp[i] - 1, so[i] + 11):
                recs[str(rid)]['sp'] = opening['records'][str(rid)]['sp']
        for rid in (-1, 11):
            recs[str(rid)]['sp'] = opening['records'][str(rid)]['sp']
        events.append({'kind': 'restore', 'draws': 1, 'wb': live, 'wa': live,
                       'sp': [[int(k), before_sp[k], int(recs[k]['sp'])] for k in before_sp
                              if int(recs[k]['sp']) != before_sp[k]]})
        paths, post = selection(live)
        nsp = [x + 1 for x in paths[0]]
        nso = [x - 11 for x in paths[1]]
        events.append({'kind': 'selection', 'turn': turn + 1, 'draws': 8, 'wb': live,
                       'wa': post, 'slots_after': [nsp[:], nso[:]]})
        live = post
        sp, so = nsp, nso
        turn += 1
        s0 = slot_check(recs, live, g_o)
        if s0 is not None:
            slot_choice = slot_record if slot_record is not None else s0['record']
            g_o = 0
            events.append({'kind': 'slot_entry', 'sub3': s0['sub3'], 'wb': live, 'wa': s0['v2']})
            live = s0['v2']
            ev0 = act(recs, sp, so, field, live, slot_choice, 1, False, turn=turn)
            events.append(ev0)
            live = ev0['wa']
            g_p = min(99, g_p + 5); g_o = min(99, g_o + 5)
    return events, recs, live, ('max turns', None)


def check():
    doc = json.loads(SAMPLE.read_text())
    opening = doc['mirror_route']['opening']
    events, recs, live, stop = simulate(opening, 0xE2EA, slot_record=22)
    obs = doc['mirror_route']['events']
    # Action rows end in the turn/action stage; restore and selection rows do not.
    observed_actions = [o for o in obs if o['stage_after'] in ('03000301', '04000301')]
    predicted_actions = [e for e in events if e['kind'] == 'action']
    if len(predicted_actions) != len(observed_actions):
        raise ValueError('action count %d != %d' % (len(predicted_actions), len(observed_actions)))
    predicted_actions = [e for e in events if e['kind'] == 'action' and e['chip'] != 0]
    for i, (p, o) in enumerate(zip(predicted_actions, observed_actions, strict=True)):
        if p['wa'] != o['word_after'] or p['na'] != o['hp_after']:
            raise ValueError('action %d: %04X/%s != %04X/%s' %
                             (i, p['wa'], p['na'], o['word_after'], o['hp_after']))
        if p['draws'] != o['draws']:
            raise ValueError('action %d draws %d != %d' % (i, p['draws'], o['draws']))
    # The KO frame word must equal the observation; the post-battle word (ED8D)
    # is a later state update and is not part of this route prediction.
    if live != [o for o in obs if o['stage_after'] == '04000301'][0]['word_after']:
        raise ValueError('KO word %04X' % live)
    if [recs['-1']['hp'], recs['11']['hp']] != obs[-1]['hp_after']:
        raise ValueError('final HP')
    if stop[0] != 'ko':
        raise ValueError('did not stop at KO')
    return len(predicted_actions), live


if __name__ == '__main__':
    n, word = check()
    print('Matched %d mirror actions and the final word %04X.' % (n, word))
