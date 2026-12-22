#!/usr/bin/env python3
"""A89J round-14 capture: Slot-In turn 3 and the 200/200 mirror route.

Requires temporary copies: --rom ROM --save SAVE.  Writes JSON only; never a
ROM, save, state or dump into the repository.
"""
import argparse, hashlib, json, sys
from pathlib import Path
import exegp_dyn as D

IDX = [-1] + list(range(0, 25))
ROM = None
U16 = None


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def rec(c, i):
    b = 0x0200B83C + 12 * i
    return {'tag': c.r16(b), 'chip': c.r16(b) & 255, 'hp': c.r16(b + 2),
            'sp': c.r16(b + 4), 'ap': c.r16(b + 6), 'w6': c.r16(b + 8),
            'w8': c.r16(b + 10)}


def st(c):
    return {'frame': c.frames(), 'word': c.r16(0x020070F8), 'field': c.r8(0x0200B82D),
            'stage': c.ebytes(0x0200B810, 4).hex(), 'navi': [c.r16(0x0200B832), c.r16(0x0200B8C2)],
            'gauges': [c.r8(0x0200B99A), c.r8(0x0200B99B)],
            'slots_p': list(c.ebytes(0x0200B953, 3)), 'slots_o': list(c.ebytes(0x0200B95B, 3)),
            'records': {str(i): rec(c, i) for i in IDX}}


def sig(s):
    return (s['stage'], s['word'], s['field'], tuple(s['navi']), tuple(s['slots_p']),
            tuple(s['slots_o']), tuple(s['gauges']), tuple((k, v['hp'], v['sp']) for k, v in s['records'].items()))


def base(c):
    c.run(200)
    for name, hold, want in D.REPLAY_STEPS:
        c.press(name, hold, 30)
    c.run(D.REPLAY_WAIT[1])
    for _ in range(18):
        c.press('A', 1, 30)
    assert c.frames() == 1484
    return c


def to_sel(c):
    for k in ('B', 'A', 'A'):
        c.press(k, 1, 30)
    c.run(2265 - c.frames())
    c.w16(0x020070F8, 0xE2EA)
    c.run(1)
    c.run(2419 - c.frames())


def pulse(c, start, end):
    prev = st(c); out = []
    for n in range(start, end + 1):
        k = 1 if (n - 2420) % 31 == 0 else 0
        c.set_keys(k); c.run(1); c.set_keys(0)
        cur = st(c)
        if sig(cur) != sig(prev): out.append((prev, cur))
        prev = cur
    return out, prev


def catalog(i):
    b = ROM[0x2A1AE0 + 16 * i:0x2A1AE0 + 16 * i + 16]
    return (i | (b[12] << 8), int.from_bytes(b[0:2], 'little'), int.from_bytes(b[2:4], 'little'),
            int.from_bytes(b[4:6], 'little'), int.from_bytes(b[8:10], 'little'), 0)


def setrec(c, i, v):
    b = 0x0200B83C + 12 * i
    for j, x in enumerate(v): c.w16(b + 2 * j, x)


def main():
    global ROM
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--rom', required=True); ap.add_argument('--save', required=True)
    ap.add_argument('--out', required=True); a = ap.parse_args()
    ROM = Path(a.rom).read_bytes(); h0 = (sha(a.rom), sha(a.save)); say = D._quiet_stdout()
    out = {'schema': 'exegp-round14-capture-v1', 'rom_sha256': h0[0], 'save_sha256_before': h0[1],
           'cases': {}}
    # Primary 188+31 route: only the tail is summarised here.
    c = D.Core(a.rom, a.save); base(c); c.w8(0x02007480, 188)
    x, y = 0x02007470, 0x02007471; c.w8(x, c.r8(y)); c.w8(y, c.r8(x)); to_sel(c)
    ev, last = pulse(c, 2420, 12071)
    out['cases']['primary_tail'] = [{'before': b, 'after': e} for b, e in ev
                                     if e['frame'] >= 9800]
    # Mirror route: install records at the 2419 snapshot.
    c = D.Core(a.rom, a.save); base(c); to_sel(c)
    for i, ch in zip([0, 2, 5], [1, 7, 19]): setrec(c, i, catalog(ch))
    for i, ch in zip([12, 14, 18], [1, 7, 23]): setrec(c, i, catalog(ch))
    for i in [-1, 11]: setrec(c, i, catalog(200))
    c.w8(0x0200B818, 89); c.w8(0x0200B819, 89)
    ev, last = pulse(c, 2420, 15000)
    out['cases']['mirror_events'] = [{'before': b, 'after': e} for b, e in ev
                                     if e['word'] != b['word'] or e['navi'] != b['navi'] or
                                     e['gauges'] != b['gauges'] or
                                     any(b['records'][k] != e['records'][k] for k in map(str, IDX))]
    h1 = (sha(a.rom), sha(a.save))
    if h1 != h0: raise SystemExit('source changed')
    out['save_sha256_after'] = h1[1]
    Path(a.out).write_text(json.dumps(out, separators=(',', ':')))
    say('wrote ' + a.out)


if __name__ == '__main__':
    main()
