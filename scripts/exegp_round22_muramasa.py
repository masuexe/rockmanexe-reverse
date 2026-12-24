#!/usr/bin/env python3
"""A89J round 22: chip 37 (Muramasa) missing-HP damage probes.

All probes are single-action interventions from a saved pre-action frame.
The ROM and save come from the command line and are copied into a
TemporaryDirectory."""
import argparse
import json
import shutil
import tempfile
from pathlib import Path

import exegp_round21_swords as R21

HPADDR = lambda rec: R21.BASE + 12 * rec + 2
DEFR = 0x0200B819
SPARSE = R21.SPARSE
A0, PERIOD = 2420, 31


def add_probe(c, snap, sf, name, group, edits, seed='E2EA'):
    c.load_state(snap)
    assert c.frames() == sf, (name, c.frames(), sf)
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
    ev['kind'] = ('settle' if ev['stage'].startswith('04')
                  else 'action' if ev['stage'] == '03000301' else 'stage')
    return {'id': name, 'group': group, 'seed': seed, 'state_frame': sf,
            'action_frame': f, 'state_before': R21.snapshot_from(snap) if False else None,
            'writes': wr, 'state_after_write': aw, 'event': ev}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rom', required=True)
    p.add_argument('--save', required=True)
    p.add_argument('--out', required=True)
    a = p.parse_args()
    rom = Path(a.rom).read_bytes()

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'; sav = Path(td) / 't.sav'
        shutil.copyfile(a.rom, img); shutil.copyfile(a.save, sav)
        import exegp_dyn as dyn
        dyn._quiet_stdout()
        c = dyn.Core(str(img), str(sav))

        # --- empty 200 vs 200, left slot 1 = 37: state after 2806 / action 2807
        R21.opening(c, 0xE2EA)
        R21.install(c, rom, (200, [37] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
        R21.advance(c, 2806)
        s2806 = R21.snapshot(c); snap_empty = c.save_state()
        # boundary probes: hit word (no word write) and forced-miss word (def 99, word 1)
        HP_LIST = [500, 499, 498, 491, 490, 489, 481, 480, 479, 11, 10, 9, 1]
        probes = []
        for hp in HP_LIST:
            ed = [] if hp == 500 else [(HPADDR(-1), 2, 'hp', hp)]
            pr = add_probe(c, snap_empty, 2806, 'b37-hit-%d' % hp, 'boundary-hit', ed)
            pr['state_before'] = s2806
            probes.append(pr)
            ed2 = ([] if hp == 500 else [(HPADDR(-1), 2, 'hp', hp)]) + [
                (DEFR, 1, 'defense_right', 99), (R21.WORD, 2, 'word', 1)]
            pr = add_probe(c, snap_empty, 2806, 'b37-miss-%d' % hp, 'boundary-miss', ed2)
            pr['state_before'] = s2806
            probes.append(pr)

        # --- sparse E2EA: state after 3137, action 3138
        c2 = dyn.Core(str(img), str(sav))
        R21.opening(c2, 0xE2EA)
        R21.install(c2, rom, (200, [37] + [0] * 8, [0, 0]), (200, SPARSE, [0, 0]))
        R21.advance(c2, 3137)
        s3137 = R21.snapshot(c2); snap_sp = c2.save_state()
        for nm, w in (('x37-base', None), ('x37-idx0-w1', 1), ('x37-idx1-w3', 3),
                      ('x37-idx2-w10', 10)):
            ed = [] if w is None else [(R21.WORD, 2, 'word', w)]
            pr = add_probe(c2, snap_sp, 3137, nm, 'extra-target', ed)
            pr['state_before'] = s3137
            probes.append(pr)

        # --- high-HP Navi 203 attacker with slot 1 = 37 (max HP 550)
        c3 = dyn.Core(str(img), str(sav))
        R21.opening(c3, 0xE2EA)
        R21.install(c3, rom, (203, [37] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
        R21.advance(c3, 2806)
        s203 = R21.snapshot(c3); snap_203 = c3.save_state()
        for hp in (550, 549, 540, 500, 11, 10, 1):
            ed = [] if hp == 550 else [(HPADDR(-1), 2, 'hp', hp)]
            pr = add_probe(c3, snap_203, 2806, 'h203-%d' % hp, 'high-hp-203', ed)
            pr['state_before'] = s203
            probes.append(pr)

        # --- target-HP-999 cap probes (do not read a cap from target truncation)
        for nm, cX, snapX, sbX, ed in (
            ('cap-200-hp1-t999', c, snap_empty, s2806,
             [(HPADDR(-1), 2, 'hp', 1), (HPADDR(11), 2, 'hp', 999)]),
            ('cap-203-hp1-t999', c3, snap_203, s203,
             [(HPADDR(-1), 2, 'hp', 1), (HPADDR(11), 2, 'hp', 999)]),
        ):
            pr = add_probe(cX, snapX, 2806, nm, 'cap', ed)
            pr['state_before'] = sbX
            probes.append(pr)

        # --- KO probe: attacker HP 1, target HP 490 -> damage 490 -> 0
        pr = add_probe(c, snap_empty, 2806, 'ko-200hp1-t490', 'ko',
                       [(HPADDR(-1), 2, 'hp', 1), (HPADDR(11), 2, 'hp', 490)])
        pr['state_before'] = s2806
        probes.append(pr)

        # opening 2419 snapshot for reference
        c4 = dyn.Core(str(img), str(sav))
        R21.opening(c4, 0xE2EA)
        s2419 = R21.snapshot(c4)

        doc = {'schema': 'exegp-r22-muramasa-1', 'rom': 'A89J', 'field': 0,
               'frame_convention':
                   'R20/R21: frame N = set the key mask for N, then one runFrame; '
                   'c.frames() reads N after the call and N-1 before it',
               'a_pulse': 'one frame at 2420 + 31k',
               'base': {'seed': 'E2EA',
                        'left': [200, [37] + [0] * 8, [0, 0]],
                        'right': [200, [0] * 9, [0, 0]]},
               'opening_2419': s2419,
               'probes': probes}
        Path(a.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
        print('wrote', a.out, len(probes))


if __name__ == '__main__':
    main()
