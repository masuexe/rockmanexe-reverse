"""Offline A89J R11 field changes and hole checks."""
import argparse
import copy
import json
from itertools import product

from exegp_round8_check import adv
from exegp_round9_check import digest, selection
from exegp_round10_check import SAMPLE as R10, attack

SAMPLE = R10.parents[1] / 'round11' / 'samples.json'
FIELDS = {184: 1, 185: 2, 186: 3, 187: 4, 188: 6, 189: 5, 190: 0}
BLOCKED = (23, 24, 25, 26, 27, 28, 29, 30, 31, 36, 37, 38, 40, 41, 42, 46, 47,
           55, 56, 57, 62, 81, 82, 84, 85, 86, 172, 175, 177, 178, 179)
IDS = [[0, 2, 5], [12, 14, 18]]


def step(chip, side, tied, field, word, nav, hp):
    """Apply a single measured attempt to the local model."""
    if field not in range(7):
        raise ValueError('unverified field')
    count = 1 + int(tied)
    change = []
    foe = 1 - side
    if chip in FIELDS:
        field = FIELDS[chip]
    elif field == 5 and chip in BLOCKED:
        pass  # Hole check precedes accuracy and effect draws.
    elif chip == 119:
        nav[side] = min(500, nav[side] + 50)
    else:
        count, post, damage, index = attack(chip, field if field < 5 else 0, 0, 0,
                                             [89, 75][foe], word, tied)
        if field == 1 and chip == 30:
            field = 0
        if damage >= nav[foe]:
            raise ValueError('KO')
        nav[foe] -= damage
        if index == 'last':
            index = next(j for j in (2, 1, 0) if hp[foe][j])
        if index is not None and hp[foe][index]:
            old = hp[foe][index]
            hp[foe][index] = max(0, old - damage)
            change = [IDS[foe][index], old, hp[foe][index]]
        return [count, post, *nav, field, change]
    return [count, adv(word, count), *nav, field, change]


def single(left, right, field, word):
    # Both records active only for equal-SP ties of the same element.
    tied = bool(left and right)
    side = adv(word, 2) & 1 if tied else int(not left)
    event = step((left, right)[side], side, tied, field, word,
                 [370, 370], [[400] * 3, [400] * 3])
    return [IDS[side][0], *event]


def route(setter, blade, seed):
    ids, word = selection(seed)
    if ids != IDS or setter not in FIELDS or blade not in (30, 31):
        raise ValueError('unsupported opening')
    paths = [[setter, blade, 68], [4, 119, 0]]
    hp = [[10, 130, 120], [40, 80, 0]]
    nav = [500, 500]
    events = []
    field = 0
    # Pair 1 is neutral SP 60 vs 180. Pair 2 has element advantage
    # over neutral. Only the left record is live in pair 3.
    for pos, order in enumerate(((1, 0), (0, 1), (0,))):
        for side in order:
            if not hp[side][pos]:
                continue
            event = step(paths[side][pos], side, False, field, word, nav, hp)
            word, field = event[1], event[4]
            events.append([ids[side][pos], *event])
    return events


def freeze():
    probes = []
    for chip, side, j in product(BLOCKED, (0, 1, 2), range(4)):
        probes.append([chip if side != 1 else 0, chip if side != 0 else 0, 5,
                       (0x142b + chip * 79 + j * 16417) & 65535])
    for chip, stage, side in product(FIELDS, range(7), (0, 1, 2)):
        other = 184 + (chip - 184 + 3) % 7
        probes.append([chip if side != 1 else 0, (0, chip, other)[side], stage,
                       (chip * 281 + stage * 757 + side) & 65535])
    for chip, stage, side, live in product((4, 68, 119), (5, 6), (0, 1),
                                           (0x0055, 0xfa47, 0x0505)):
        probes.append([0 if side else chip, chip if side else 0, stage, live])
    builds = list(product(FIELDS, (30, 31), (0x42d6, 0x0293)))
    return {'single': [[x, single(*x)] for x in probes],
            'routes': [[list(x), route(*x)] for x in builds]}


def overwrite(left, right, live):
    """Two equal-speed setters, then an electric blade against recovery."""
    first = adv(live, 2) & 1
    nav, hp = [500, 500], [[10, 130, 120], [10, 80, 0]]
    field, events = 0, []
    for side, pos, chip, tied in [(first, 0, (left, right)[first], True),
                                  (1 - first, 0, (left, right)[1 - first], False),
                                  (0, 1, 31, False), (1, 1, 119, False), (0, 2, 68, False)]:
        if not hp[side][pos]:
            continue
        event = step(chip, side, tied, field, live, nav, hp)
        live, field = event[1], event[4]
        events.append([IDS[side][pos], *event])
    return events


def followup():
    return [[list(row), overwrite(*row)] for row in
            product((189,), (190, 185, 188), (0xb957, 0x0000))]


def check(samples):
    forecasts = freeze()
    if digest(forecasts) != 'de6d295ca2ef604f4aaa2ea0dbae60eca26dc2e9221124b895953b309a9cd9c4':
        raise ValueError('opening forecasts changed')
    forecasts['overwrite'] = followup()
    if digest(forecasts['overwrite']) != 'f26a2d07057e3d7fe1e038727bd41cf58129be0a7cd98df5a7a78b45c21c7e11':
        raise ValueError('overwrite forecasts changed')
    for key, rows in forecasts.items():
        for (inputs, expected), obs in zip(rows, samples[key], strict=True):
            if key != 'single':
                obs, frames = obs
                if len(frames) != len(obs) or frames != sorted(set(frames)):
                    raise ValueError(f'{key} {inputs}: frame order')
            if expected != obs:
                raise ValueError(f'{key} {inputs}: {expected} vs {obs}')
    if digest(samples) != '94938ebda7dcc068d2e559f62ba29c3a7356251121ef75678a8a82c2f85254ee':
        raise ValueError('observations changed')


def tamper(samples):
    for path in [('single', 0, 1), ('single', 0, 3), ('single', 372, 5),
                 ('routes', 0, 0, 0, 6, 2), ('overwrite', 0, 0, 1, 5),
                 ('overwrite', 0, 1, 0)]:
        node = changed = copy.deepcopy(samples)
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] ^= 1
        try:
            check(changed)
        except ValueError:
            continue
        raise ValueError(f'undetected mutation {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tamper-test', action='store_true')
    args = parser.parse_args()
    data = json.loads(SAMPLE.read_text())
    check(data)
    print('Matched 555 probes, 28 deck routes (116 actions), 6 overwrites (27 actions).')
    if args.tamper_test:
        tamper(data)
        print('Rejected six mutations.')
