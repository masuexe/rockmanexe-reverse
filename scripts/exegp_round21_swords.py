#!/usr/bin/env python3
"""A89J round 21: chip 36 third-draw target and turn-scale probes.

Single-action intervention probes from a saved frame state.  Paths are given
on the command line (--rom, --save); the script copies them into a
TemporaryDirectory that is removed when the script ends.
"""
import argparse
import json
import os
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exegp_dyn as dyn

BASE = 0x0200B83C
WORD = 0x020070F8
BLOCK = 0x0200B810
TURN = 0x0200B82C
A0 = 2420
PERIOD = 31
SPARSE = [1, 0, 7, 0, 0, 19, 23, 0, 0]
REC_FIELDS = ('id_acc', 'hp', 'sp', 'ap', 'effect', 'zero')


def step(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def draw_count(a, b):
    x = a
    for n in range(41):
        if x == b:
            return n
        x = step(x)
    return None


def cat(rom, i):
    return struct.unpack_from('<6HBB', rom, 0x2A1AE0 + 16 * i)


def opening(c, seed):
    c.run(200)
    for n, h, _ in dyn.REPLAY_STEPS:
        c.press(n, h, 30)
    c.run(dyn.REPLAY_WAIT[1])
    for k in ['A'] * 18 + ['B', 'A', 'A']:
        c.press(k, 1, 30)
    c.run(2265 - c.frames())
    c.w16(WORD, seed)
    c.run(2419 - c.frames())


def install(c, rom, left, right):
    for side, (navi, grid, sock) in enumerate((left, right)):
        ids = [navi] + list(grid) + list(sock)
        for slot, ch in enumerate(ids):
            if slot == 0:
                c.w8(0x0200B818 + side, cat(rom, ch)[7])
            v = ([ch | (cat(rom, ch)[6] << 8), cat(rom, ch)[0], cat(rom, ch)[1],
                  cat(rom, ch)[2], cat(rom, ch)[4], 0] if ch else [0] * 6)
            rec = 12 * side + slot - 1
            for j, x in enumerate(v):
                c.w16(BASE + 12 * rec + 2 * j, x)


def hsp(raw, i):
    return struct.unpack_from('<HH', raw, 12 * i + 2)


def snapshot(c):
    raw = c.ebytes(BASE - 12, 288)
    return {'frames': c.frames(),
            'word': c.r16(WORD), 'turn': c.r8(TURN),
            'stage': c.ebytes(BLOCK, 4).hex(),
            'gauge': [c.r8(0x0200B99A), c.r8(0x0200B99B)],
            'defense': [c.r8(0x0200B818), c.r8(0x0200B819)],
            'barrier': None,
            'paths': [list(c.ebytes(0x0200B953, 3)), list(c.ebytes(0x0200B95B, 3))],
            'hp_sp': [[i - 1, hsp(raw, i)[0], hsp(raw, i)[1]] for i in range(24)]}


def advance(c, upto):
    """Run until c.frames() == upto using the R20 frame convention.

    Frame f = c.frames() after the runFrame call; the key mask for f is set
    just before that call.
    """
    while c.frames() < upto:
        f = c.frames() + 1
        c.set_keys(1 if (f - A0) % PERIOD == 0 else 0)
        c.run(1)


def event_after(c, before):
    a = snapshot(c)
    hp = [[i - 1, before['hp_sp'][i][1], a['hp_sp'][i][1]] for i in range(24)
          if before['hp_sp'][i][1] != a['hp_sp'][i][1]]
    sp = [[i - 1, before['hp_sp'][i][2], a['hp_sp'][i][2]] for i in range(24)
          if before['hp_sp'][i][2] != a['hp_sp'][i][2]]
    actor = None
    for row in sp:
        if row[2] < row[1]:
            actor = row[0]
            break
    return {'frame': c.frames(), 'turn': a['turn'], 'stage': a['stage'],
            'word_before': '%04X' % before['word'],
            'word_after': '%04X' % a['word'],
            'draws': draw_count(before['word'], a['word']), 'actor': actor,
            'chip_hp': hp, 'chip_sp': sp,
            'targets': [list(divmod(h[0] + 1, 12)) for h in hp],
            'gauge_before': before['gauge'], 'gauge_after': a['gauge'],
            'navi_hp': [a['hp_sp'][0][1], a['hp_sp'][12][1]]}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--rom', required=True)
    p.add_argument('--save', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--seeds', default='E2EA')
    args = p.parse_args()
    seeds = [int(x, 16) for x in args.seeds.split(',') if x]
    if len(seeds) != 1:
        raise SystemExit('this capture builds one seed block; pass exactly one --seeds value')
    seed = seeds[0]
    rom = Path(args.rom).read_bytes()

    with tempfile.TemporaryDirectory() as td:
        img = Path(td) / 't.gba'
        sav = Path(td) / 't.sav'
        shutil.copyfile(args.rom, img)
        shutil.copyfile(args.save, sav)
        dyn._quiet_stdout()
        c = dyn.Core(str(img), str(sav))
        opening(c, seed)
        install(c, rom, (200, [36] + [0] * 8, [0, 0]), (200, SPARSE, [0, 0]))
        advance(c, 3137)
        state_before = snapshot(c)
        snap = c.save_state()
        probes = []

        def do(name, edits):
            c.load_state(snap)
            wr = []
            for addr, width, field, to in edits:
                b = c.r8(addr) if width == 1 else c.r16(addr)
                if width == 1:
                    c.w8(addr, to)
                else:
                    c.w16(addr, to)
                wr.append({'addr': addr, 'width': width, 'field': field,
                           'before': b, 'to': to})
            aw = snapshot(c)
            f = c.frames() + 1
            c.set_keys(1 if (f - A0) % PERIOD == 0 else 0)
            c.run(1)
            ev = event_after(c, aw)
            probes.append({'id': name, 'action_frame': f,
                           'writes': wr, 'state_after_write': aw,
                           'event': ev})

        # word rewrite probes; the third draw % 3 is the path index
        for w, nm in ((0xCEB8, 's36-base'), (0x0001, 's36-idx0-w0001'),
                      (0x0003, 's36-idx1-w0003'), (0x0005, 's36-idx2-w0005'),
                      (0x0002, 's36-miss-w0002')):
            if nm == 's36-base':
                do(nm, [])
            else:
                do(nm, [(WORD, 2, 'word', w)])
        # HP-only dead slot and full-zero empty slot for path index 0 (record 12)
        do('s36-dead-hp0-index0', [(BASE + 12 * 12 + 2, 2, 'hp', 0)])
        do('s36-empty-index0', [(BASE + 12 * 12 + 2 * j, 2, REC_FIELDS[j], 0)
                               for j in range(6)])
        do('s36-sp0-index0', [(BASE + 12 * 12 + 4, 2, 'sp', 0)])

        # turn byte at frame 2807, empty right grid
        c2 = dyn.Core(str(img), str(sav))
        opening(c2, seed)
        install(c2, rom, (200, [36] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
        advance(c2, 2806)
        turn_state_before = snapshot(c2)
        turn_snap = c2.save_state()
        for t in (1, 2, 4, 10, 20, 34, 100):
            c2.load_state(turn_snap)
            b = c2.r8(TURN)
            c2.w8(TURN, t)
            b2 = c2.r16(BASE + 12 * 11 + 2)
            c2.w16(BASE + 12 * 11 + 2, 2000)
            aw = snapshot(c2)
            f = c2.frames() + 1
            c2.set_keys(1 if (f - A0) % PERIOD == 0 else 0)
            c2.run(1)
            ev = event_after(c2, aw)
            probes.append({'id': 's36-turn-%d' % t, 'action_frame': f,
                           'writes': [{'addr': TURN, 'width': 1, 'field': 'turn',
                                       'before': b, 'to': t},
                                      {'addr': BASE + 12 * 11 + 2, 'width': 2,
                                       'field': 'hp11', 'before': b2, 'to': 2000}],
                           'state_after_write': aw, 'event': ev})

        # standalone empty-layout opening snapshot before frame 2807
        c3 = dyn.Core(str(img), str(sav))
        opening(c3, seed)
        install(c3, rom, (200, [36] + [0] * 8, [0, 0]), (200, [0] * 9, [0, 0]))
        advance(c3, 2806)
        opening2807 = snapshot(c3)

        doc = {'schema': 'exegp-r21-swords-1', 'rom': 'A89J', 'field': 0,
               'frame_convention':
                   'R17/R20: frame N = set key mask for frame N, then one runFrame; '
                   'c.frames() reads N after that call and N-1 before it',
               'a_pulse': 'one frame at 2420 + 31k',
               'base': {'seed': '%04X' % seed,
                        'left': [200, [36] + [0] * 8, [0, 0]],
                        'right': [200, SPARSE, [0, 0]]},
               'state_before': state_before, 'turn_state_before': turn_state_before,
               'opening2807': opening2807,
               'probes': probes}
        Path(args.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
