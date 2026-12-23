"""A89J neutral-field captures. Only disposable copies are passed to libmgba."""
import argparse
import json
import shutil
import struct
import tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor

import exegp_dyn as dyn

BASE = 0x0200B83C
WORD = 0x020070F8
SPARSE = [1, 0, 7, 0, 0, 19, 23, 0, 0, 0, 0]
DENSE = [4, 55, 40, 2, 16, 85, 17, 1, 5, 0, 0]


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


def install(c, rom, left, right, grid):
    for side, navi in enumerate([left, right]):
        for slot, chip in enumerate([navi] + grid):
            off = 0x2A1AE0 + 16 * chip
            hp, sp, ap, _, effect, _, acc, defense = struct.unpack_from('<6HBB', rom, off)
            values = [chip | (acc << 8), hp, sp, ap, effect, 0] if chip else [0] * 6
            if slot == 0:
                c.w8(0x0200B818 + side, defense)
            record = 12 * side + slot - 1
            for j, value in enumerate(values):
                c.w16(BASE + 12 * record + 2 * j, value)


def state(c):
    raw = c.ebytes(BASE - 12, 24 * 12)
    return [struct.unpack_from('<HH', raw, 12 * i + 2) for i in range(24)]


def capture(c, left, right, seed):
    last = state(c)
    initial = word = c.r16(WORD)
    paths = [list(c.ebytes(addr, 3)) for addr in (0x0200B953, 0x0200B95B)]
    events = []
    for frame in range(2420, 29001):
        c.set_keys(int((frame - 2420) % 31 == 0))
        c.run(1)
        live = c.r16(WORD)
        if live == word:
            continue
        assert c.r8(0x0200B82D) == 0
        now = state(c)
        sp = [[i - 1, a[1], b[1]] for i, (a, b) in enumerate(zip(last, now)) if a[1] != b[1]]
        hp = [[i - 1, a[0], b[0]] for i, (a, b) in enumerate(zip(last, now)) if i % 12 and a[0] != b[0]]
        stage = c.ebytes(0x0200B810, 4).hex()
        if stage.startswith('030002'):
            action = [list(c.ebytes(a, 3)) for a in (0x0200B953, 0x0200B95B)]
        elif stage == '02000000':
            action = 'restore'
        else:
            assert len(sp) == 1 and sp[0][2] == 0, (frame, stage, sp)
            action = sp[0][0]
        navis = [now[0][0], now[12][0]]
        events.append([frame, c.r8(0x0200B82C), action, live, navis, list(c.ebytes(0x0200B99A, 2)), hp, sp])
        if 0 in navis:
            assert stage.startswith('04')
            return dict(left=left, right=right, seed=seed, initial=initial, paths=paths, events=events)
        word, last = live, now
    raise ValueError('No KO within frame limit')


def run(task):
    rom, save, left, right, seed, grid = task
    dyn._quiet_stdout()
    with tempfile.TemporaryDirectory() as folder:
        img = shutil.copyfile(rom, Path(folder) / 'temp.gba')
        tmp = shutil.copyfile(save, Path(folder) / 'temp.sav')
        c = dyn.Core(str(img), str(tmp))
        opening(c, seed)
        install(c, img.read_bytes(), left, right, grid)
        return capture(c, left, right, seed)


def encode(rows):
    def route(row):
        header = {k: v for k, v in row.items() if k != 'events'}
        events = [json.dumps(e, separators=(',', ':')) for e in row['events']]
        return (json.dumps(header, separators=(',', ':'))[:-1] + ',"events":[\n  '
                + ',\n  '.join(events) + '\n]}')
    return '[\n' + ',\n'.join(map(route, rows)) + '\n]\n'


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rom', required=True)
    p.add_argument('--save', required=True)
    p.add_argument('--out', required=True, help='New output file')
    args = p.parse_args()
    settings = [(0xE2EA, SPARSE), (0x428D, SPARSE), (0xA731, SPARSE), (0x1B7D, DENSE)]
    tasks = [(args.rom, args.save, a, b, seed, grid)
             for seed, grid in settings for i in (239, 208, 209, 210, 211)
             for a, b in [(200, i), (i, 200)]]
    with ProcessPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run, tasks))
    with open(args.out, 'x', encoding='utf-8') as out:
        out.write(encode(results))
