"""Offline A89J round 9 checks. The predictor only takes pre-action data."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

from exegp_round8_check import adv, element_compare, nxt

SAMPLE = Path(__file__).resolve().parents[1] / 'docs/exegp/samples/round9/samples.json'
# id -> (element, tag high byte, catalog AP). No inferred effects for other IDs.
CHIPS = {4: (0, 112, 30), 30: (2, 69, 90), 31: (4, 68, 90),
         68: (4, 85, 60), 119: (0, 100, 50)}


def selection(seed):
    paths = []
    for base in (-1, 11):
        path = []
        for step in (1, 2, 3):
            seed = nxt(seed)
            base += step + (seed & 1)
            path.append(base)
        paths.append(path)
    return paths, adv(seed, 2)


def predict(inputs, *, explore_stage=False):
    """Run a local comparison or the three selected pairs, without observations."""
    if inputs.get("stage", 0) and not explore_stage:
        return [], "stage"
    records = copy.deepcopy(inputs['records'])  # [side][position] = [id, HP, SP]
    nav = inputs['nav'][:]
    if 'seed' in inputs:
        ids, live = selection(inputs['seed'])
    else:
        ids, live = inputs['ids'], inputs['live']
    events = []
    for pos in range(3):
        for _ in range(2):
            candidates = [s for s in (0, 1) if min(records[s][pos][1:]) > 0]
            if not candidates:
                break
            if any(records[s][pos][0] not in CHIPS for s in candidates):
                return events, 'unsupported'
            tie = False
            if len(candidates) == 2:
                left, right = (r[pos] for r in records)
                first, tie = element_compare(CHIPS[left[0]][0], CHIPS[right[0]][0],
                                             left[2], right[2], live)
                side = int(first == 'opponent')
            else:
                side = candidates[0]
            foe = 1 - side
            card = records[side][pos]
            card[2] = 0
            chip = card[0]
            _, accuracy, ap = CHIPS[chip]
            n = 1 + int(tie)
            live = adv(live, n)
            changed = []
            if chip == 119:
                nav[side] = min(500, nav[side] + ap)
            else:
                limit = 100 + accuracy - inputs['defense'][foe]
                if inputs.get('stage', 0) == 2 and inputs.get('source_field', 0) != 2:
                    limit -= 15
                hit = True
                if limit < 100:
                    live = nxt(live)
                    n += 1
                    hit = live % 99 + 1 <= limit
                if hit:
                    targets = records[foe]
                    if chip in (30, 31):
                        live = nxt(live)
                        n += 1
                        target = live % 3
                    else:
                        target = next((j for j in (2, 1, 0) if targets[j][1]), None)
                    damage = ap // 10 * 10
                    if nav[foe] <= damage:
                        return events, 'ko'
                    nav[foe] -= damage
                    if target is not None and targets[target][1]:
                        old = targets[target][1]
                        targets[target][1] = max(0, old - damage)
                        changed = [ids[foe][target], old, targets[target][1]]
            events.append([ids[side][pos], n, live, *nav, changed])
            if 'seed' not in inputs:
                return events, 'single'
    return events, 'pairs'


def digest(data):
    raw = json.dumps(data, sort_keys=True, separators=(',', ':')).encode()
    return hashlib.sha256(raw).hexdigest()


# Canonical hashes of both pre-run batches and the corresponding observations.
HASHES = {
    'freeze': '56fdb45e4c35f2d50a6fae2f12be1bc01ae4219221304a4c130b82ae96174cfc',
    'observed': '74f27e3a26a143bbb6b2741514e69e5f9cdd57cbfb634733bb8f0bc5a4796426',
    'extra': '9eb2a61b4cf16bf3fc479f7ddb5397288a52990c89c6b6bf6fc8cc0b6c767179',
    'extra-observed': '6dda0d17444782afe07e6e48c925a019993106f259ac96126d83094069e59c9c',
}


def check(data):
    counts = {'single': [0, 0], 'pairs': [0, 0]}
    stops = 0
    misses = []
    for batch, results in [('freeze', 'observed'), ('extra', 'extra-observed')]:
        if len(data[batch]) != len(data[results]):
            raise ValueError(f'{batch}: unpaired rows')
        for row, obs in zip(data[batch], data[results]):
            inputs = row['inputs']
            name = row['name']
            events, stop = predict(inputs)
            if inputs.get('stage', 0) == 2:
                if (events, stop) != ([], 'stage'):
                    raise ValueError(f'{name}: unsafe stage prediction')
                stops += 1
                # Replay the original exploratory forecast, including known errors.
                events, stop = predict(inputs, explore_stage=True)
                if events != obs['events']:
                    misses.append(name)
            else:
                if stop not in counts or events != obs['events']:
                    raise ValueError(f'{name}: {stop}, {events} vs {obs["events"]}')
                for event in events:
                    counts[stop][int(event[0] >= 12)] += 1
            if events != row['forecast'] or stop != row['stop']:
                raise ValueError(f'{name}: frozen prediction differs')
    for key, expected in HASHES.items():
        if digest(data[key]) != expected:
            raise ValueError(f'{key}: frozen data changed')
    if len(misses) != 10 or misses[0] != '31-left-10' or stops != 20:
        raise ValueError('unexpected stage-2 result')
    return counts, stops, misses


def tamper_test(data):
    for key, path in [
        ('freeze', (-1, 'inputs', 'seed')),
        ('freeze', (0, 'forecast', 0, 1)),
        ('observed', (0, 'events', 0, 0)),
        ('observed', (0, 'events', 0, 2)),
        ('observed', (0, 'events', 0, 4)),
        ('extra-observed', (0, 'events', 0, 5, 0)),
        ('extra-observed', (0, 'events', 0, 5, 2)),
        ('observed', (10, 'events', 0, 4)),  # excluded stage
    ]:
        altered = copy.deepcopy(data)
        item = altered[key]
        for index in path[:-1]:
            item = item[index]
        item[path[-1]] ^= 1
        try:
            check(altered)
        except ValueError:
            continue
        raise ValueError(f'tamper undetected: {key} {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tamper-test', action='store_true')
    args = parser.parse_args()
    samples = json.loads(SAMPLE.read_text(encoding='utf-8'))
    counts, stops, misses = check(samples)
    print(f'Matched actions [player, opponent] {counts}. Stopped {stops} stage-2 probes.')
    print(f'Original exploratory deviations {len(misses)}, first {misses[0]}.')
    if args.tamper_test:
        tamper_test(samples)
        print('All eight mutations rejected.')
