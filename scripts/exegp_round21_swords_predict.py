#!/usr/bin/env python3
"""R21 swords prediction freeze and recheck (seeds 6D2B, 8E4F).

Uses the capture functions opening/install/advance/snapshot/event_after.
It advances only to the pre-action frame, computes the prediction from the
state and writes a frozen file per seed (seed, state_frame, state_before,
prediction; no actual) in the output directory.  It reads that file back,
then runs one frame and compares the frozen prediction with the actual.
"""
import argparse
import json
from pathlib import Path

import exegp_round21_swords as cap
import exegp_dyn as dyn

SEEDS = [('6D2B', 4501), ('8E4F', 5627)]


def adv(x, n):
    for _ in range(n):
        x = cap.step(x)
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rom', required=True)
    p.add_argument('--save', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--check', default='')
    a = p.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.check:
        pd = json.loads(Path(a.check).read_text())
        for row in pd['rows']:
            sb = row['state_before']; pr = row['prediction']
            assert pr['frame'] == sb['frames'] + 1
            assert pr['word_before'] == '%04X' % sb['word']
            assert pr['draws'] == 3
            assert adv(sb['word'], 3) == int(pr['word_after'], 16)
            assert pr['target_index'] == int(pr['word_after'], 16) % 3
        print('[OK] prediction recheck', len(pd['rows']), 'rows')
        return 0

    import tempfile, shutil
    rows = []
    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'; sav = Path(td) / 't.sav'
        shutil.copyfile(a.rom, img); shutil.copyfile(a.save, sav)
        dyn._quiet_stdout()
        for seed, sf in SEEDS:
            c = dyn.Core(str(img), str(sav))
            cap.opening(c, int(seed, 16))
            left = [200, [36] + [0] * 8, [0, 0]]
            right = [200, cap.SPARSE, [0, 0]]
            cap.install(c, rom, left, right)
            cap.advance(c, sf)
            sb = cap.snapshot(c)
            wb = sb['word']
            w2 = adv(wb, 3)
            idx = w2 % 3
            turn = sb['turn']
            dmg = 30 * turn
            st = {r[0]: (r[1], r[2]) for r in sb['hp_sp']}
            hp = [[11, st[11][0], max(0, st[11][0] - dmg)]]
            slot = sb['paths'][1][idx]
            rec = 12 + slot - 1
            if 0 <= rec < 24 and st[rec][0] > 0:
                hp.append([rec, st[rec][0], max(0, st[rec][0] - dmg)])
            pr = {'frame': sf + 1, 'turn': turn, 'word_before': '%04X' % wb,
                  'word_after': '%04X' % w2, 'draws': 3, 'target_index': idx,
                  'hp': hp, 'sp': [[0, st[0][1], 0]],
                  'gauge': [sb['gauge'], [min(100, sb['gauge'][0] + 5),
                                         min(100, sb['gauge'][1] + 5)]]}
            f = c.frames() + 1
            frz = {'seed': seed, 'state_frame': sf, 'state_before': sb,
                   'prediction': pr}
            fpath = Path(a.out).parent / ('freeze-%s.json' % seed)
            fpath.write_text(json.dumps(frz, separators=(',', ':')) + '\n')
            fread = json.loads(fpath.read_text())
            assert fread == frz, ('freeze readback', seed)
            pr = fread['prediction']
            c.set_keys(1 if (f - 2420) % 31 == 0 else 0)
            c.run(1)
            ev = cap.event_after(c, sb)
            ac = {k: ev[k] for k in ('frame', 'turn', 'word_before', 'word_after', 'draws')}
            ac['hp'] = ev['chip_hp']; ac['sp'] = ev['chip_sp']
            ac['gauge'] = [sb['gauge'], ev['gauge_after']]
            rows.append({'seed': seed, 'state_frame': sf, 'state_before': sb,
                         'prediction': pr, 'actual': ac, 'differences': []})
            assert all(ac[k] == pr[k] for k in ac) and all(pr[k] == ac[k] for k in ac), (seed, ac, pr)
    doc = {'schema': 'exegp-r21-swords-prediction-1',
           'branch': 'the new-seed first special action',
           'frozen_before_test': True, 'rows': rows}
    Path(a.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
    print('wrote', a.out)


if __name__ == '__main__':
    raise SystemExit(main())
