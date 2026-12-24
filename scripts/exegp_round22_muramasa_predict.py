#!/usr/bin/env python3
"""Round 22 Muramasa: freeze-first prediction for two unused seeds.

Phase 1 (--mode freeze) computes the prediction from the pre-action state
only and writes one frozen file per seed.  It does not execute the action.
Phase 2 (--mode verify) reads those frozen files, rebuilds the same state,
executes one frame and compares the frozen prediction with the actual.

New seeds: 1007 (HP written 500 -> 480) and 100B (HP 500).
The old 7B3D / 5E7B rows are historical controls only; they are not frozen.
"""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import exegp_round21_swords as R21

SEEDS = [('1007', 480), ('100B', None)]   # HP write target, None = no write
HISTORY = ['7B3D', '5E7B']
HPADDR = lambda rec: R21.BASE + 12 * rec + 2


def adv(x, n):
    for _ in range(n):
        x = R21.step(x)
    return x


def hpaddr(rec):
    return HPADDR(rec)


def state_of(c, seed, rom):
    """Build the pre-action state for this seed (before any HP write)."""
    R21.opening(c, int(seed, 16))
    R21.install(c, rom, (200, [37] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
    R21.advance(c, 2806)
    return R21.snapshot(c)


def edits_for(seed, hp):
    if hp is None:
        return []
    return [{'addr': hpaddr(-1), 'width': 2, 'field': 'hp', 'before': 500, 'to': hp}]


def predict_from_state(sb, hp):
    """Independent model from pre-action state.

    Chip 37 accuracy is 61 (catalog).  Cutoff = 100 + 61 - defense(89) = 72.
    Below 100 the accuracy draw is rolled: roll = word_after%99+1.
    A hit takes 3 draws and damage 10*floor((500-HP)/10) (10 at HP500);
    a miss takes 2 draws.  Full HP point is the measured special case.
    """
    wb = sb['word']; wa2 = adv(wb, 2)
    roll = wa2 % 99 + 1
    cutoff = 100 + 61 - sb['defense'][1]
    hit = roll <= cutoff
    if hit:
        draws = 3; wa = adv(wb, 3); dmg = 10 if (hp is None or hp == 500) else (10 * ((500 - hp) // 10))
        after_hp = 500 - dmg
        chip_hp = [[11, 500, after_hp]]
        targets = [[1, 0]]
    else:
        draws = 2; wa = wa2; dmg = 0; chip_hp = []; targets = []
    return {'frame': 2807, 'turn': sb['turn'], 'actor': 0,
            'stage': '03000301', 'hit': hit, 'cutoff': cutoff, 'roll': roll,
            'word_before': '%04X' % wb, 'word_after': '%04X' % wa,
            'draws': draws, 'damage': dmg, 'chip_hp': chip_hp,
            'chip_sp': [[0, 10, 0]],
            'gauge': [sb['gauge'], [min(100, sb['gauge'][0] + 5),
                                    min(100, sb['gauge'][1] + 5)]],
            'navi_hp': [hp if hp is not None else 500, 500 - dmg if hit else 500],
            'targets': targets}


def measured_action(c, before, prediction):
    """Compare the frame with the prediction, excluding model-only fields."""
    ev = R21.event_after(c, before)
    actual = {k: ev[k] for k in ('frame', 'turn', 'actor', 'stage', 'word_before',
                                  'word_after', 'draws', 'chip_hp', 'chip_sp',
                                  'navi_hp', 'targets')}
    actual['damage'] = before['hp_sp'][12][1] - ev['navi_hp'][1]
    actual['gauge'] = [ev['gauge_before'], ev['gauge_after']]
    # A zero-damage hit still takes a third draw. KO adds a fourth.
    actual['hit'] = ev['draws'] in (3, 4)
    expected = {k: v for k, v in prediction.items() if k not in ('cutoff', 'roll')}
    if actual != expected:
        raise ValueError(('event mismatch', actual, expected))
    return actual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['freeze', 'verify'], required=True)
    ap.add_argument('--rom', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--freeze-dir', required=True)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    fdir = Path(a.freeze_dir); fdir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'; sav = Path(td) / 't.sav'
        shutil.copyfile(a.rom, img); shutil.copyfile(a.save, sav)
        import exegp_dyn as dyn
        dyn._quiet_stdout()
        if a.mode == 'freeze':
            for seed, hp in SEEDS:
                c = dyn.Core(str(img), str(sav))
                sb = state_of(c, seed, rom)
                ed = edits_for(seed, hp)
                # apply the HP write to a copy to know the post-write state
                c2 = dyn.Core(str(img), str(sav)); sb2 = state_of(c2, seed, rom)
                if hp is not None:
                    c2.w16(hpaddr(-1), hp); sb2 = R21.snapshot(c2)
                pr = predict_from_state(sb2, hp)
                frz = {'schema': 'exegp-r22-muramasa-freeze-1', 'seed': seed,
                       'state_frame': 2806, 'action_frame': 2807,
                       'state_before': sb, 'writes': ed,
                       'state_after_write': sb2, 'prediction': pr}
                out = fdir / ('freeze-%s.json' % seed)
                out.write_text(json.dumps(frz, separators=(',', ':')) + '\n')
                print('froze', seed, hashlib.sha256(out.read_bytes()).hexdigest())
        else:
            rows = []
            for seed, hp in SEEDS:
                fp = fdir / ('freeze-%s.json' % seed)
                raw = fp.read_bytes()
                frz = json.loads(raw)
                edits = edits_for(seed, hp)
                identity = {'schema': 'exegp-r22-muramasa-freeze-1', 'seed': seed,
                            'state_frame': 2806, 'action_frame': 2807, 'writes': edits}
                if (set(frz) != set(identity) | {'state_before', 'state_after_write', 'prediction'}
                        or any(frz[k] != v for k, v in identity.items())):
                    raise ValueError((seed, 'freeze identity or writes'))
                c = dyn.Core(str(img), str(sav))
                sb = state_of(c, seed, rom)
                if sb != frz['state_before']:
                    raise ValueError((seed, 'state before'))
                wev = []
                for w in edits:
                    wb = bytes(c.ebytes(w['addr'] - 1, w['width'] + 2))
                    if w['width'] == 1:
                        c.w8(w['addr'], w['to'])
                    else:
                        c.w16(w['addr'], w['to'])
                    wa = bytes(c.ebytes(w['addr'] - 1, w['width'] + 2))
                    assert int.from_bytes(wb[1:1 + w['width']], 'little') == w['before']
                    assert int.from_bytes(wa[1:1 + w['width']], 'little') == w['to']
                    assert wb[0] == wa[0] and wb[-1] == wa[-1]
                    wev.append({'addr': w['addr'], 'width': w['width'], 'field': w['field'],
                                'before': w['before'], 'to': w['to'],
                                'window_frame': c.frames(), 'window_addr': w['addr'] - 1,
                                'window_width': w['width'] + 2,
                                'window_before': wb.hex(), 'window_after': wa.hex()})
                aw = R21.snapshot(c)
                if aw != frz['state_after_write']:
                    raise ValueError((seed, 'after write state'))
                pr = frz['prediction']
                if pr != predict_from_state(aw, hp):
                    raise ValueError((seed, 'frozen prediction'))
                f = c.frames() + 1
                assert f == 2807
                c.set_keys(1 if (f - 2420) % 31 == 0 else 0)
                c.run(1)
                ac = measured_action(c, aw, pr)
                rows.append({'seed': seed, 'state_frame': 2806,
                             'frozen_before_test': True,
                             'freeze_file': 'freeze-%s.json' % seed,
                             'freeze_sha256': hashlib.sha256(raw).hexdigest(),
                             'state_before': sb, 'writes': frz['writes'],
                             'state_after_write': aw, 'prediction': pr,
                             'actual': ac, 'differences': [],
                             'actual_evidence': {'window_checks': wev}})
            hrows = []
            for hs in HISTORY:
                c = dyn.Core(str(img), str(sav)); sbh = state_of(c, hs, rom)
                prh = predict_from_state(sbh, None)
                c.set_keys(1 if (2807 - 2420) % 31 == 0 else 0); c.run(1)
                ach = measured_action(c, sbh, prh)
                hrows.append({'seed': hs, 'state_frame': 2806, 'state_before': sbh,
                              'prediction': prh, 'actual': ach, 'differences': [],
                              'historical_control': True})
            out = {'schema': 'exegp-r22-muramasa-prediction-2',
                   'note': 'frozen before actual: 1007 and 100B. 7B3D and 5E7B in historical_controls are old ordinary controls, not frozen.',
                   'frozen_before_test': True,
                   'rows': rows,
                   'historical_controls': hrows}
            Path(a.out).write_text(json.dumps(out, separators=(',', ':')) + '\n')
            print('wrote', a.out)


if __name__ == '__main__':
    raise SystemExit(main())
