#!/usr/bin/env python3
"""A89J round 20 swords: chips 36, 37 and 38 in a 200 vs 200 fight.

The script uses only disposable copies of the ROM and the save.  It writes one
JSON sample.  No ROM, save, state dump or screenshot is written.

Frame convention: frame N means that the key mask for frame N was set, then
one runFrame call.  The opening A pulse is one frame at 2420 + 31k.

Record i (i = -1..22) starts at 0x0200B83C + 12i.  The physical slot is
[side, slot] = divmod(i + 1, 12): slot 0 is the Navi, 1-9 the ordinary
slots, 10 the R socket and 11 the L socket.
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
import exegp_dyn as dyn  # noqa: E402

BASE = 0x0200B83C
WORD = 0x020070F8
BLOCK = 0x0200B810
TURN = 0x0200B82C
GAUGE = 0x0200B99A
PATHS = (0x0200B953, 0x0200B95B)
A0 = 2420
PERIOD = 31
LIMIT = 29001
SPARSE = [1, 0, 7, 0, 0, 19, 23, 0, 0]
EMPTY = [0] * 9
ROM_DEFAULT = os.environ.get('SAITO_EXEGP_ROM')


def draw(x):
    t = ((x + 0x8D94) * 5) & 0xFFFF
    return ((t >> 8) | ((t << 8) & 0xFF00)) & 0xFFFF


def paths_of(word):
    """Round-6 selection path from the word before the selection."""
    x = word
    out = []
    for _ in range(2):
        prev = 0
        row = []
        for r5 in (3, 4, 5):
            x = draw(x)
            prev = prev + (r5 - 2) + (x & 1)
            row.append(prev)
        out.append(row)
    for _ in range(2):
        x = draw(x)
    return out


def drawing(a, b, limit=40):
    x = a
    for n in range(limit + 1):
        if x == b:
            return n
        x = draw(x)
    return None


def catalog(rom, chip):
    return struct.unpack_from('<6HBB', rom, 0x2A1AE0 + 16 * chip)


def opening(c, seed):
    c.run(200)
    for name, hold, _ in dyn.REPLAY_STEPS:
        c.press(name, hold, 30)
    c.run(dyn.REPLAY_WAIT[1])
    for key in ['A'] * 18 + ['B', 'A', 'A']:
        c.press(key, 1, 30)
    assert c.frames() == 1577
    c.run(2265 - c.frames())
    c.w16(WORD, seed)
    c.run(2419 - c.frames())
    assert c.frames() == 2419


def install(c, rom, left, right):
    for side, spec in enumerate((left, right)):
        ids = [spec['navi']] + list(spec['grid']) + list(spec['sockets'])
        for slot, chip in enumerate(ids):
            if slot == 0:
                c.w8(0x0200B818 + side, catalog(rom, chip)[7])
            if chip:
                row = catalog(rom, chip)
                values = [chip | (row[6] << 8), row[0], row[1], row[2], row[4], 0]
            else:
                values = [0] * 6
            record = 12 * side + slot - 1
            for j, value in enumerate(values):
                c.w16(BASE + 12 * record + 2 * j, value)


def raw(c):
    return c.ebytes(BASE - 12, 288)


def state(c):
    return (c.r16(WORD), c.ebytes(BLOCK, 4).hex(), c.r8(TURN),
            c.r8(GAUGE), c.r8(GAUGE + 1), raw(c))


def hp_sp(rawb, i):
    return struct.unpack_from('<HH', rawb, 12 * i + 2)


def diff(a, b):
    hp, sp = [], []
    for i in range(24):
        ah, asp = hp_sp(a, i)
        bh, bsp = hp_sp(b, i)
        if ah != bh:
            hp.append([i - 1, ah, bh])
        if asp != bsp:
            sp.append([i - 1, asp, bsp])
    return hp, sp


def initial_snapshot(c, seed):
    rawb = c.ebytes(BASE - 12, 288)
    hs = [[i - 1, hp_sp(rawb, i)[0], hp_sp(rawb, i)[1]] for i in range(24)]
    return {
        'frame': c.frames(),
        'word': '%04X' % c.r16(WORD),
        'gauge': [c.r8(GAUGE), c.r8(GAUGE + 1)],
        'defense': [c.r8(0x0200B818), c.r8(0x0200B819)],
        'paths': [list(c.ebytes(a, 3)) for a in PATHS],
        'paths_pred': paths_of(seed),
        'paths_read_frame': c.frames(),
        'hp_sp': hs,
    }


def capture(c, seed, limit=LIMIT):
    """Return the event list for the current route.  Stops at settle or KO."""
    initial = initial_snapshot(c, seed)
    w0, st0, t0, g0, g1, rb0 = state(c)
    w = w0
    last = rb0
    events = []
    lastpaths = None
    for frame in range(A0, limit):
        c.set_keys(1 if (frame - A0) % PERIOD == 0 else 0)
        c.run(1)
        w2, st2, t2, q0, q1, rb2 = state(c)
        hp, sp = diff(last, rb2)
        draws = drawing(w, w2) if w != w2 else 0
        path = None
        if st2.startswith('030002'):
            cur = [list(c.ebytes(a, 3)) for a in PATHS]
            if cur != lastpaths:
                path = cur
                lastpaths = cur
        if w2 != w or hp or sp or path is not None or (q0, q1) != (g0, g1):
            actor = None
            for row in sp:
                if row[2] < row[1]:
                    actor = row[0]
                    break
            ev = {'frame': frame, 'turn': t2, 'stage': st2,
                  'kind': ('action' if st2 == '03000301' else
                           'restore' if st2 == '02000000' else
                           'selection' if st2.startswith('030002') else
                           'settle' if st2.startswith('04') else 'stage'),
                  'word_before': '%04X' % w, 'word_after': '%04X' % w2,
                  'draws': draws, 'gauge_before': [g0, g1],
                  'gauge_after': [q0, q1], 'actor': actor,
                  'navi_hp': [hp_sp(rb2, 0)[0], hp_sp(rb2, 12)[0]],
                  'chip_hp': hp, 'chip_sp': sp,
                  'targets': [list(divmod(i + 1, 12)) for i, _, _ in hp]}
            if path is not None:
                ev['paths'] = path
            events.append(ev)
        w, last, g0, g1 = w2, rb2, q0, q1
        if st2.startswith('04') or hp_sp(rb2, 0)[0] == 0 or hp_sp(rb2, 12)[0] == 0:
            break
    else:
        raise ValueError('no settle/KO before limit')
    return {'seed': '%04X' % seed, 'initial': initial, 'events': events}


def side(navi, grid=None, sockets=None):
    return {'navi': navi,
            'grid': list(EMPTY if grid is None else grid),
            'sockets': list([0, 0] if sockets is None else sockets)}


def route_specs():
    specs = []
    for me in (36, 37, 38):
        for seed in (0xE2EA, 0x428D, 0xA731):
            specs.append(dict(id='sw%d-empty-%04X' % (me, seed), group='baseline',
                              seed=seed, left=[200, [me] + [0] * 8, [0, 0]],
                              right=[200, [0] * 9, [0, 0]]))
            specs.append(dict(id='sw%d-sparse-%04X' % (me, seed), group='sparse',
                              seed=seed, left=[200, [me] + [0] * 8, [0, 0]],
                              right=[200, SPARSE, [0, 0]]))
    # HP intervention probe for 37: only the left (acting) Navi HP is set.
    for hp in (490, 450, 400, 300, 250, 100, 50, 10, 1, 499, 498):
        specs.append(dict(id='sw37-hp%d-E2EA' % hp, group='probe',
                          seed=0xE2EA, left=[200, [37] + [0] * 8, [0, 0]],
                          right=[200, [0] * 9, [0, 0]], hp=hp))
    # high HP to see the sword turn sequence up to turn 9 (both sides set)
    specs.append(dict(id='sw36-hp999-E2EA', group='probe', seed=0xE2EA,
                      left=[200, [36] + [0] * 8, [0, 0]],
                      right=[200, [0] * 9, [0, 0]], hp=999, hp_both=True))
    # two new seeds for the frozen 36 first-action prediction (path has slot 1)
    for seed in (0x9E17, 0x1234):
        specs.append(dict(id='sw36-empty-%04X' % seed, group='predict', seed=seed,
                          left=[200, [36] + [0] * 8, [0, 0]],
                          right=[200, [0] * 9, [0, 0]]))
    return specs


def run(task):
    rom, save, spec = task
    dyn._quiet_stdout()
    with tempfile.TemporaryDirectory() as folder:
        img = shutil.copyfile(rom, Path(folder) / 't.gba')
        sv = shutil.copyfile(save, Path(folder) / 't.sav')
        c = dyn.Core(str(img), str(sv))
        romb = Path(img).read_bytes()
        opening(c, spec['seed'])
        left = side(*spec['left'])
        right = side(*spec['right'])
        install(c, romb, left, right)
        edit = None
        if 'hp' in spec:
            before = [c.r16(BASE - 12 + 2), c.r16(BASE + 12 * 11 + 2)]
            if spec.get('hp_both'):
                c.w16(BASE - 12 + 2, spec['hp'])
                c.w16(BASE + 12 * 11 + 2, spec['hp'])
            else:
                c.w16(BASE - 12 + 2, spec['hp'])
            after = [c.r16(BASE - 12 + 2), c.r16(BASE + 12 * 11 + 2)]
            edit = {'frame': c.frames(), 'field': 'navi_hp', 'record': -1,
                    'before': before, 'after': after}
        out = capture(c, spec['seed'])
        out['id'] = spec['id']
        out['group'] = spec['group']
        out['left'] = left
        out['right'] = right
        if edit is not None:
            out['edit'] = edit
        return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rom', default=ROM_DEFAULT, required=not ROM_DEFAULT)
    p.add_argument('--save', required=True)
    p.add_argument('--out', required=True)
    p.add_argument('--workers', type=int, default=8)
    args = p.parse_args()
    from concurrent.futures import ProcessPoolExecutor
    specs = route_specs()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        runs = list(pool.map(run, [(args.rom, args.save, s) for s in specs]))
    doc = {'schema': 'exegp-r20-swords-1', 'rom': 'A89J', 'field': 0,
           'frame_convention': 'set key mask for frame N, then one runFrame',
           'a_pulse': 'one frame at 2420 + 31k',
           'note': 'chip 36/37/38 as the left slot 1; 200 vs 200; field 0',
           'runs': runs}
    Path(args.out).write_text(json.dumps(doc, separators=(',', ':')) + '\n')
    print('wrote', args.out, len(runs), 'runs')


if __name__ == '__main__':
    main()
