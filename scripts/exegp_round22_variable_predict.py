#!/usr/bin/env python3
"""Round 22 variable sword: frozen prediction for six unused opening seeds.

The freeze step computes the prediction from the pre-action state only and
writes one frozen file per seed.  It does not execute the action.  The
verify step first checks the frozen schema, seed, frames, state and the
independent model, then rebuilds the same pre-action state, executes one
frame and compares.  Actual damage and hit come from the before/after HP
difference (snapshot), not from the prediction.  target_index and
target_slot stay prediction-only: the empty grid has no program HP loss to
witness a target.
"""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

import exegp_round21_swords as R21
import exegp_dyn as dyn

SEEDS = ['947F', 'A5C6', 'E6FE', 'B020', 'E8E5', 'C3BB']
BR = {0: (70, 65), 1: (80, 72), 2: (90, 72), 3: (180, 74)}
# Fields the frame can measure: HP/SP/word/gauge/actor/stage from the snapshots.
MEASURED = ('frame', 'turn', 'actor', 'stage', 'hit', 'word_before', 'word_after',
            'draws', 'damage', 'chip_hp', 'chip_sp', 'gauge', 'navi_hp', 'targets')
# The empty grid cannot show a program HP loss.  These stay in the prediction
# and are an inference from the word chain, not an observed value.
INFERRED = ('target_index', 'target_slot')
PREDICTED = ('frame', 'turn', 'actor', 'stage', 'hit', 'branch', 'branch_damage',
             'cutoff', 'roll', 'word_before', 'word_after', 'draws', 'damage',
             'chip_hp', 'chip_sp', 'gauge', 'navi_hp', 'targets') + INFERRED


def adv(x, n):
    for _ in range(n):
        x = R21.step(x)
    return x


def model(sb):
    """The chip-38 first-action prediction from a pre-action state only."""
    w = sb['word']
    b = adv(w, 2) % 4
    dmg, acc = BR[b]
    cut = 100 + acc - sb['defense'][1]
    roll = adv(w, 3) % 99 + 1
    hit = roll <= cut
    hp = {r[0]: r[1] for r in sb['hp_sp']}
    sp = {r[0]: r[2] for r in sb['hp_sp']}
    if hit:
        wa = adv(w, 4)
        idx = wa % 3
        slot = sb['paths'][1][idx]
        rec = 12 + slot - 1
        chip = [[11, hp[11], max(0, hp[11] - dmg)]]
        if 0 <= rec < 24 and hp.get(rec, 0) > 0:
            chip.append([rec, hp[rec], max(0, hp[rec] - dmg)])
        chip = sorted(chip)
        ko = max(0, hp[11] - dmg) == 0 and hp[11] > 0
        draws = 5 if ko else 4
        word_after = adv(w, draws)
        stage = '04000301' if ko else '03000301'
        targets = [list(divmod(h[0] + 1, 12)) for h in chip]
        navi = [hp[-1], max(0, hp[11] - dmg)]
        damage = dmg
    else:
        idx = None
        slot = None
        draws = 3
        word_after = adv(w, 3)
        stage = '03000301'
        chip = []
        targets = []
        navi = [hp[-1], hp[11]]
        damage = 0
    return {'frame': sb['frames'] + 1, 'turn': sb['turn'], 'actor': 0,
            'stage': stage, 'hit': hit, 'branch': b, 'branch_damage': dmg,
            'cutoff': cut, 'roll': roll, 'word_before': '%04X' % w,
            'word_after': '%04X' % word_after, 'draws': draws, 'damage': damage,
            'chip_hp': chip, 'chip_sp': [[0, sp[0], 0]],
            'gauge': [sb['gauge'], [min(100, sb['gauge'][0] + 5),
                                    min(100, sb['gauge'][1] + 5)]],
            'navi_hp': navi, 'targets': targets,
            'target_index': idx, 'target_slot': slot}


def state_at(c, seed, rom):
    """Build the empty-grid 2806 state for this opening seed."""
    R21.opening(c, int(seed, 16))
    R21.install(c, rom, (200, [38] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
    R21.advance(c, 2806)
    return R21.snapshot(c)


def freeze_files(fdir, seeds):
    return {s: fdir / ('freeze-%s.json' % s) for s in seeds}


def do_freeze(a, rom, img, sav, fdir):
    for seed in SEEDS:
        c = dyn.Core(str(img), str(sav))
        sb = state_at(c, seed, rom)
        pr = model(sb)
        frz = {'schema': 'exegp-r22-variable-freeze-1', 'seed': seed,
               'state_frame': 2806, 'action_frame': 2807,
               'state_before': sb, 'prediction': pr}
        out = fdir / ('freeze-%s.json' % seed)
        out.write_text(json.dumps(frz, separators=(',', ':')) + '\n')
        print('froze', seed, hashlib.sha256(out.read_bytes()).hexdigest())


def do_verify(a, rom, img, sav, fdir):
    rows = []
    for seed in SEEDS:
        fp = fdir / ('freeze-%s.json' % seed)
        raw = fp.read_bytes()
        frz = json.loads(raw)
        # Check the frozen file before using any of its content.
        assert set(frz) == {'schema', 'seed', 'state_frame', 'action_frame',
                            'state_before', 'prediction'}, (seed, 'freeze keys')
        assert frz['schema'] == 'exegp-r22-variable-freeze-1', (seed, 'freeze schema')
        assert frz['seed'] == seed and frz['state_frame'] == 2806
        assert frz['action_frame'] == 2807
        sb = frz['state_before']
        pr = frz['prediction']
        c = dyn.Core(str(img), str(sav))
        s0 = state_at(c, seed, rom)
        assert s0 == sb, (seed, 'state before mismatch')
        # Independent model prediction from the pre-action state.  A changed
        # frozen prediction is rejected here, before any frame runs.
        assert pr == model(sb), (seed, 'frozen prediction != independent model')
        f = c.frames() + 1
        assert f == 2807
        c.set_keys(1 if (f - 2420) % 31 == 0 else 0)
        c.run(1)
        sa = R21.snapshot(c)
        ev = R21.event_after(c, sb)
        hp0 = {r[0]: r[1] for r in sb['hp_sp']}
        hp1 = {r[0]: r[1] for r in sa['hp_sp']}
        # Actual loss and hit are from the before/after HP difference, not
        # from anything in the prediction.
        dmg_obs = hp0[11] - hp1[11]
        hit_obs = dmg_obs > 0
        ac = {'frame': c.frames(), 'turn': sa['turn'], 'actor': ev['actor'],
              'stage': sa['stage'], 'hit': hit_obs,
              'word_before': '%04X' % sb['word'], 'word_after': '%04X' % sa['word'],
              'draws': ev['draws'], 'damage': dmg_obs,
              'chip_hp': ev['chip_hp'], 'chip_sp': ev['chip_sp'],
              'gauge': [sb['gauge'], sa['gauge']],
              'navi_hp': [hp1[-1], hp1[11]], 'targets': ev['targets']}
        assert hp1[-1] == hp0[-1], (seed, 'left Navi HP changed')
        assert ac['chip_hp'] == [[r, hp0[r], hp1[r]] for r in sorted(hp0)
                                 if hp0[r] != hp1[r]], (seed, 'chip_hp vs hp diff')
        assert ac['damage'] == hp0[11] - hp1[11], (seed, 'damage vs HP diff')
        for k in MEASURED:
            assert ac[k] == pr[k], (seed, k, ac[k], pr[k])
        # These two are NOT in measured, actual or the match set.
        assert 'target_index' not in ac and 'target_slot' not in ac
        evd = {'window_checks': [],
               'hp_before': [hp0[-1], hp0[11]],
               'hp_after': [hp1[-1], hp1[11]],
               'hp_delta': [hp1[-1] - hp0[-1], hp1[11] - hp0[11]],
               'hit_from_hp': hit_obs}
        rows.append({'seed': seed, 'state_frame': 2806, 'frozen_before_test': True,
                     'freeze_file': 'freeze-%s.json' % seed,
                     'freeze_sha256': hashlib.sha256(raw).hexdigest(),
                     'state_before': sb, 'prediction': pr, 'actual': ac,
                     'differences': [],
                     'actual_evidence': evd})
    doc = {'schema': 'exegp-r22-variable-prediction-1',
           'note': 'six unused seeds; frozen from the pre-action state before the action ran',
           'frozen_before_test': True,
           'observed_fields': list(MEASURED),
           'inference_only_fields': list(INFERRED),
           'rows': rows}
    Path(a.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
    print('wrote', a.out, len(rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=['freeze', 'verify'], required=True)
    ap.add_argument('--rom', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--freeze-dir', required=True)
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    fdir = Path(a.freeze_dir)
    fdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'
        sav = Path(td) / 't.sav'
        shutil.copyfile(a.rom, img)
        shutil.copyfile(a.save, sav)
        dyn._quiet_stdout()
        if a.mode == 'freeze':
            do_freeze(a, rom, img, sav, fdir)
        else:
            do_verify(a, rom, img, sav, fdir)


if __name__ == '__main__':
    main()
