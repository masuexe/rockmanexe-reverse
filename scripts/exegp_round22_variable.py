#!/usr/bin/env python3
"""A89J round 22: chip 38 (変化剣) branch, hit, target and draw-order probes.

Field 0, 200 vs 200, left slot 1 holds chip 38.  Every probe is a single
frame from a saved state: the state at frame 2806 (empty right grid) or at
3137 (the sparse right grid).  The command line names the ROM and the save
copy; this script copies both into a TemporaryDirectory that it removes.
"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exegp_dyn as dyn  # noqa: E402
import exegp_round21_swords as R21  # noqa: E402

WORD = R21.WORD
BASE = R21.BASE
TURN = 0x0200B82C
DEF_R = 0x0200B819
A0, PERIOD = 2420, 31
SPARSE = R21.SPARSE
CUT = (76, 83, 83, 85)
DAMAGE = (70, 80, 90, 180)
REC_FIELDS = ('id_acc', 'hp', 'sp', 'ap', 'effect', 'zero')


def adv(x, n):
    for _ in range(n):
        x = R21.step(x)
    return x


def rbase(rec):
    return BASE + 12 * rec


def hpa(rec):
    return BASE + 12 * rec + 2


def spa(rec):
    return BASE + 12 * rec + 4


def edge_words():
    """Return {('in'|'out', branch): word} for the exact hit boundary.

    in  = after-3-draw roll equals the branch cutoff (hit).
    out = after-3-draw roll equals the cutoff + 1 (miss).
    """
    got = {}
    for w in range(65536):
        b = adv(w, 2) % 4
        r = adv(w, 3) % 99 + 1
        if r == CUT[b] and ('in', b) not in got:
            got[('in', b)] = w
        if r == CUT[b] + 1 and ('out', b) not in got:
            got[('out', b)] = w
        if len(got) == 8:
            break
    return got


def word_for(branch, roll):
    """The first word whose branch index is branch and after-3-draw roll is roll."""
    for w in range(65536):
        if adv(w, 2) % 4 == branch and adv(w, 3) % 99 + 1 == roll:
            return w
    raise LookupError((branch, roll))


def add_probe(c, snap, sf, name, group, edits):
    """Run one modified frame from the saved state (the R20 frame convention)."""
    c.load_state(snap)
    assert c.frames() == sf, (name, c.frames(), sf)
    sb = R21.snapshot(c)
    wr = []
    for addr, width, field, to in edits:
        before = c.r8(addr) if width == 1 else c.r16(addr)
        wb = bytes(c.ebytes(addr - 1, width + 2))
        if width == 1:
            c.w8(addr, to)
        else:
            c.w16(addr, to)
        wa = bytes(c.ebytes(addr - 1, width + 2))
        assert int.from_bytes(wb[1:1 + width], 'little') == before, (name, 'window before')
        assert int.from_bytes(wa[1:1 + width], 'little') == to, (name, 'window after')
        assert wb[0] == wa[0] and wb[-1] == wa[-1], (name, 'window neighbours')
        wr.append({'addr': addr, 'width': width, 'field': field,
                   'before': before, 'to': to,
                   'window': {'frame': c.frames(), 'addr': addr - 1,
                              'width': width + 2,
                              'before': wb.hex(), 'after': wa.hex()}})
    aw = R21.snapshot(c)
    f = c.frames() + 1
    c.set_keys(1 if (f - A0) % PERIOD == 0 else 0)
    c.run(1)
    ev = R21.event_after(c, aw)
    return {'id': name, 'group': group, 'seed': 'E2EA', 'state_frame': sf,
            'action_frame': f, 'state_before': sb, 'writes': wr,
            'state_after_write': aw, 'event': ev}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'
        sav = Path(td) / 't.sav'
        shutil.copyfile(a.rom, img)
        shutil.copyfile(a.save, sav)
        rom = Path(a.rom).read_bytes()
        dyn._quiet_stdout()
        probes = []
        ew = edge_words()

        # ---- empty right grid, state 2806 (action 2807): word scan and controls
        c = dyn.Core(str(img), str(sav))
        R21.opening(c, 0xE2EA)
        st2419 = c.save_state()
        R21.install(c, rom, (200, [38] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
        s2419 = R21.snapshot(c)
        R21.advance(c, 2806)
        sb2806 = R21.snapshot(c)
        snap2806 = c.save_state()

        for w in range(0x20):
            probes.append(add_probe(c, snap2806, 2806, 'v38-scan-%02X' % w,
                                    'word-scan', [(WORD, 2, 'word', w)]))

        for b in range(4):
            probes.append(add_probe(c, snap2806, 2806, 'v38-edge-%d-in' % b,
                                    'boundary', [(WORD, 2, 'word', ew[('in', b)])]))
            probes.append(add_probe(c, snap2806, 2806, 'v38-edge-%d-out' % b,
                                    'boundary', [(WORD, 2, 'word', ew[('out', b)])]))

        probes.append(add_probe(c, snap2806, 2806, 'v38-turn-4', 'turn-control',
                                [(TURN, 1, 'turn', 4)]))
        probes.append(add_probe(c, snap2806, 2806, 'v38-def90-75', 'defense-control',
                                [(DEF_R, 1, 'defense_right', 90), (WORD, 2, 'word', word_for(0, 75))]))
        probes.append(add_probe(c, snap2806, 2806, 'v38-def90-76', 'defense-control',
                                [(DEF_R, 1, 'defense_right', 90), (WORD, 2, 'word', word_for(0, 76))]))
        probes.append(add_probe(c, snap2806, 2806, 'v38-hp999', 'hp-control',
                                [(hpa(11), 2, 'hp', 999)]))
        for nm, hp in (('v38-ko-180', 180), ('v38-ko-181', 181), ('v38-ko-100', 100)):
            probes.append(add_probe(c, snap2806, 2806, nm, 'ko',
                                    [(hpa(11), 2, 'hp', hp), (WORD, 2, 'word', 0)]))

        # ---- sparse right grid, state 3137 (action 3138): target index probes
        c.load_state(st2419)
        R21.install(c, rom, (200, [38] + [0] * 8, [0, 0]), (200, SPARSE, [0, 0]))
        R21.advance(c, 3137)
        sb3137 = R21.snapshot(c)
        snap3137 = c.save_state()
        c2 = c

        for w in range(0x10):
            probes.append(add_probe(c2, snap3137, 3137, 'v38-xscan-%02X' % w,
                                    'target-scan', [(WORD, 2, 'word', w)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xbase', 'target', []))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xidx-0', 'target', [(WORD, 2, 'word', 1)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xidx-1', 'target', [(WORD, 2, 'word', 15)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xidx-2', 'target', [(WORD, 2, 'word', 0)]))

        probes.append(add_probe(c2, snap3137, 3137, 'v38-xdead-0', 'target-slot',
                                [(hpa(12), 2, 'hp', 0), (WORD, 2, 'word', 1)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xempty-0', 'target-slot',
                                [(rbase(12) + 2 * j, 2, REC_FIELDS[j], 0) for j in range(6)] + [(WORD, 2, 'word', 1)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xdead-1', 'target-slot',
                                [(hpa(14), 2, 'hp', 0), (WORD, 2, 'word', 15)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xempty-1', 'target-slot',
                                [(rbase(14) + 2 * j, 2, REC_FIELDS[j], 0) for j in range(6)] + [(WORD, 2, 'word', 15)]))
        probes.append(add_probe(c2, snap3137, 3137, 'v38-xsp0-1', 'target-slot',
                                [(spa(14), 2, 'sp', 0), (WORD, 2, 'word', 15)]))

        doc = {'schema': 'exegp-r22-variable-1', 'rom': 'A89J', 'field': 0, 'chip': 38,
               'frame_convention':
                   'R20/R21: frame N = set the key mask for N, then one runFrame; '
                   'c.frames() reads N after the call and N-1 before it',
               'a_pulse': 'one frame at 2420 + 31k',
               'base': {'seed': 'E2EA',
                        'left': [200, [38] + [0] * 8, [0, 0]],
                        'right_empty': [200, [0] * 9, [0, 0]],
                        'right_sparse': [200, SPARSE, [0, 0]]},
               'opening_2419': s2419,
               'state_refs': {'empty2806': sb2806, 'sparse3137': sb3137},
               'probes': probes}
        Path(a.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
        print('wrote', a.out, len(probes))


if __name__ == '__main__':
    main()
