"""A89J R10. Recompute stage and Navi effects without an emulator."""
import argparse
import copy
import itertools
import json
from pathlib import Path

from exegp_round8_check import adv, element_compare, nxt
from exegp_round9_check import CHIPS, SAMPLE as R9, digest, selection

SAMPLE = R9.parents[1] / 'round10' / 'samples.json'
# Navi -> HP, element and defending byte on the controlled turn-one builds.
NAVIS = {200: (500, 0, 89), 208: (500, 2, 96), 210: (450, 4, 88), 239: (500, 0, 75)}


def attack(chip, stage, source, defender, defense, live, tied=False):
    """Return draws, resulting word, damage and target rule for a program attack."""
    if chip not in (4, 30, 31, 68) or stage not in range(5):
        raise ValueError('unmeasured effect or stage')
    if source not in range(5) or defender not in range(5):
        raise ValueError('unmeasured Navi element')
    element, accuracy, ap = CHIPS[chip]
    draws = 1 + int(tied)
    live = adv(live, draws)
    limit = 100 + accuracy - defense - 15 * (stage == 2 and source != 2)
    if limit < 100:
        live = nxt(live)
        draws += 1
        if live % 99 + 1 > limit:
            return draws, live, 0, None
    same = element != 0 and element == source
    field = element == 4 and stage in (2, 4)
    weak = (element, defender) in ((2, 1), (4, 2))
    scale = 10 + 6 * (same + field + weak)
    damage = (ap // 10 * scale + 9) // 10 * 10
    if chip in (30, 31):
        live = nxt(live)
        return draws + 1, live, damage, live % 3
    return draws, live, damage, 'last'


def probe(chip, side, stage, source, defender, defense, live, target_element):
    draws, post, damage, index = attack(chip, stage, source, defender, defense, live)
    # All three selected positions have 400 HP in the single-action matrix.
    deltas = [0, 0, 0]
    if damage:
        deltas[2 if index == 'last' else index] = damage
    return [12 * side, draws, post, damage, *deltas]


def route(navi, chip, stage, seed):
    """R9 swap builds. No overrides after frame 2419."""
    ids, live = selection(seed)
    if ids != [[0, 2, 5], [12, 14, 18]] or chip not in (30, 31):
        raise ValueError('unknown opening')
    stats = [NAVIS[navi], NAVIS[239]]
    hp = [s[0] for s in stats]
    cards = [[[chip, 130, 90], [4, 40, 180], [68, 120, 100]],
             [[4, 40, 180], [119, 80, 130], [0, 0, 0]]]
    events = []
    for pos in range(3):
        for _ in range(2):
            active = [s for s in (0, 1) if min(cards[s][pos][1:]) > 0]
            if not active:
                break
            side, tied = active[0], False
            if len(active) == 2:
                left, right = (c[pos] for c in cards)
                first, tied = element_compare(CHIPS[left[0]][0], CHIPS[right[0]][0],
                                              left[2], right[2], live)
                side = int(first == 'opponent')
            foe = 1 - side
            card = cards[side][pos]
            card[2] = 0
            change = []
            if card[0] == 119:
                draws = 1 + int(tied)
                live = adv(live, draws)
                hp[side] = min(stats[side][0], hp[side] + 50)
            else:
                draws, live, damage, index = attack(
                    card[0], stage, stats[side][1], *stats[foe][1:], live, tied)
                if hp[foe] <= damage:
                    raise ValueError('KO')
                hp[foe] -= damage
                path = cards[foe]
                if index == 'last':
                    index = next(j for j in (2, 1, 0) if path[j][1])
                if index is not None and path[index][1]:
                    old = path[index][1]
                    path[index][1] = max(0, old - damage)
                    change = [ids[foe][index], old, path[index][1]]
            events.append([ids[side][pos], draws, live, *hp, change])
    return events


def freeze():
    probes = []
    for i, params in enumerate(itertools.product((4, 30, 31, 68), range(2),
                                                 range(5), range(5), range(5))):
        inputs = [*params, (68, 69, 75, 85, 86, 89, 96)[i % 7],
                  (0x4a79 + i * 2111) % 65536, (i // 7) % 5]
        probes.append([inputs, probe(*inputs)])
    routes = []
    for i, params in enumerate(itertools.product((200, 208, 210, 239), (31, 30), range(5))):
        inputs = [*params, (0xe2ea, 0x0293, 0x0a92, 0xe4db)[i % 4]]
        routes.append([inputs, route(*inputs)])
    return {'probes': probes, 'routes': routes}


def recheck_stage_two():
    data = json.loads(R9.read_text())
    checked = 0
    for row, obs in zip(data['freeze'], data['observed'], strict=True):
        state = row['inputs']
        if state.get('stage') != 2:
            continue
        cards = [r[0] for r in state['records']]
        live = state['live']
        if all(c[2] for c in cards):
            first, tied = element_compare(*(CHIPS[c[0]][0] for c in cards),
                                          *(c[2] for c in cards), live)
            side = int(first == 'opponent')
        else:
            side, tied = int(cards[0][2] == 0), False
        foe = 1 - side
        draws, post, damage, index = attack(cards[side][0], 2, 0, 0,
                                             state['defense'][foe], live, tied)
        nav = state['nav'][:]
        nav[foe] -= damage
        change = []
        if index is not None:
            before = state['records'][foe][index][1]
            if before:
                change = [state['ids'][foe][index], before, max(0, before - damage)]
        event = [state['ids'][side][0], draws, post, *nav, change]
        if obs['events'] != [event]:
            raise ValueError(row['name'])
        checked += 1
    if checked != 20:
        raise ValueError('incomplete R9 stage-2 subset')


def check(data):
    forecast = freeze()
    if digest(forecast) != '92866d18f03a6423c0fd167f4e48fea5b0b5d05d9a2f6ccf2758c77b238e12f6':
        raise ValueError('forecast differs from pre-run file')
    for key, cases in forecast.items():
        for (inputs, predicted), obs in zip(cases, data[key], strict=True):
            if key == 'routes':
                obs, frames = obs
                # Post-run trace check. Opening water clears stage 1 even on a miss.
                stage_after = 0 if inputs[1:3] == [30, 1] else inputs[2]
                if len(frames) != len(obs) or any(stage != stage_after for _, stage in frames):
                    raise ValueError(f'{inputs}: stage trace')
            if predicted != obs:
                raise ValueError(f'{inputs}: expected {predicted}, got {obs}')
    if digest(data) != '8236c60cb890690f9966b4d910ffb2d0d28965c2f5cbc95f46d87fd708ec2c60':
        raise ValueError('observations changed')


def tamper(data):
    for path in [('probes', 0, 2), ('probes', 0, 3), ('probes', 0, 6),
                 ('routes', 0, 0, 0, 0), ('routes', 0, 1, 0, 1)]:
        item = changed = copy.deepcopy(data)
        for key in path[:-1]:
            item = item[key]
        item[path[-1]] ^= 1
        try:
            check(changed)
        except ValueError:
            continue
        raise ValueError(f'undetected change at {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tamper-test', action='store_true')
    args = parser.parse_args()
    samples = json.loads(SAMPLE.read_text())
    recheck_stage_two()
    check(samples)
    print('Matched R9 stage 2 (20), R10 single actions (1000) and routes (40, 180 actions).')
    if args.tamper_test:
        tamper(samples)
        print('Rejected five mutations.')
