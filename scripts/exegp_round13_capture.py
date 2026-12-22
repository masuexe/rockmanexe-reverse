#!/usr/bin/env python3
"""A89J round-13 emulator capture (requires a temporary ROM and save copy).

Run:
  python3 scripts/exegp_round13_capture.py --rom ROM_PATH --save SAVE_PATH --out OUT_JSON
The script hashes both source files before and after and refuses a changed file.
No ROM, save, state or dump is written into the repository.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import exegp_dyn as D
from exegp_round8_check import adv

IDX = [-1] + list(range(0, 22))


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def rec_state(c):
    out = {}
    for i in IDX:
        b = 0x0200B83C + 12 * i
        out[str(i)] = {'tag': c.r16(b), 'chip': c.r16(b) & 255, 'hp': c.r16(b + 2),
                       'sp': c.r16(b + 4), 'ap': c.r16(b + 6),
                       'w6': c.r16(b + 8), 'w8': c.r16(b + 10)}
    return out


def state(c):
    return {'frame': c.frames(), 'word': c.r16(0x020070F8), 'field': c.r8(0x0200B82D),
            'stage': c.ebytes(0x0200B810, 4).hex(),
            'navi_hp': [c.r16(0x0200B832), c.r16(0x0200B8C2)],
            'slots_p': list(c.ebytes(0x0200B953, 3)),
            'slots_o': list(c.ebytes(0x0200B95B, 3)), 'records': rec_state(c)}


def sig(st):
    return (st['word'], st['field'], tuple(st['navi_hp']), tuple(st['slots_p']),
            tuple(st['slots_o']), tuple((k, v['hp'], v['sp']) for k, v in st['records'].items()))


def base_route(rom, save, setter, blade, period, max_frame):
    """Run the natural entry from the save copy to the battle snapshot."""
    c = D.Core(rom, save)
    c.run(200)
    assert c.record() == D.REPLAY_START, c.record()
    for name, hold, want in D.REPLAY_STEPS:
        c.press(name, hold, 30)
        assert c.record() == want, (name, c.record(), want)
    c.run(D.REPLAY_WAIT[1])
    assert c.record() == D.REPLAY_WAIT[0], c.record()
    for _ in range(18):
        c.press('A', 1, 30)
    assert c.frames() == 1484, c.frames()
    if setter is not None:
        c.w8(0x02007480, setter)
    if blade is not None:
        a = 0x0200746E + 3
        b = 0x0200746E + (2 if blade == 31 else 8)
        va, vb = c.r8(a), c.r8(b)
        c.w8(a, vb)
        c.w8(b, va)
    for k in ('B', 'A', 'A'):
        c.press(k, 1, 30)
    assert c.frames() == 1577, c.frames()
    c.run(2265 - 1577)
    c.w16(0x020070F8, 0xE2EA)
    c.run(1)
    sel = state(c)
    c.run(2419 - 2266)
    opening = state(c)
    events = []
    prev = state(c)
    for n in range(2420, max_frame + 1):
        key = 1 if (n - 2420) % period == 0 else 0
        c.set_keys(key)
        c.run(1)
        c.set_keys(0)
        cur = state(c)
        if sig(cur) != sig(prev):
            events.append({'frame': n, 'key': key, 'before': prev, 'after': cur})
        prev = cur
    return {'selection_turn1_state': sel, 'opening_2419': opening,
            'events': events, 'final': prev}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom', required=True)
    ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    say = D._quiet_stdout()
    before = {'rom': sha256(args.rom), 'save': sha256(args.save)}
    output = {'schema': 'exegp-round13-capture-v1', 'rom_version': 'A89J',
              'rom_sha256': before['rom'], 'save_sha256_before': before['save'],
              'cases': []}
    cases = [(188, 31, 31, 12000, 'primary-188-31'),
             (184, 31, 31, 12000, 'control-184-31'),
             (None, None, 31, 12000, 'baseline-default'),
             (188, 31, 29, 8000, 'rhythm-29'),
             (188, 31, 30, 8000, 'rhythm-30'),
             (188, 31, 32, 8000, 'rhythm-32'),
             (188, 31, 33, 8000, 'rhythm-33'),
             (188, 30, 31, 7000, 'blind-188-30')]
    for setter, blade, period, max_frame, name in cases:
        output['cases'].append({'name': name, 'setter': setter, 'blade': blade,
                                'period': period, 'max_frame': max_frame,
                                'capture': base_route(args.rom, args.save, setter, blade,
                                                      period, max_frame)})
        say('captured ' + name)
    after = {'rom': sha256(args.rom), 'save': sha256(args.save)}
    if after != before:
        raise SystemExit('source changed: %s -> %s' % (before, after))
    output['save_sha256_after'] = after['save']
    Path(args.out).write_text(json.dumps(output, separators=(',', ':')), encoding='utf-8')
    say('wrote ' + args.out)


if __name__ == '__main__':
    main()
