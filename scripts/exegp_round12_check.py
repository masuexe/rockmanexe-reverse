"""A89J field phase, after the two Navi attempts on the measured route."""
import argparse
import copy
import json
from itertools import product
from pathlib import Path

from exegp_round9_check import digest

SAMPLE = Path(__file__).resolve().parents[1] / 'docs/exegp/samples/round12/ticks.json'
# id -> (maximum HP, element)
NAVIS = {200: (500, 0), 239: (500, 0), 209: (500, 1), 225: (650, 1),
         211: (600, 3), 223: (450, 3), 208: (500, 2), 210: (450, 4)}
PAIRS = [(200, 239), (209, 225), (211, 223), (208, 210), (209, 211), (223, 225)]
HP = [1, 9, 10, 11, 19, 20, 21, 29, 30, 49, 50, 51, 59, 60, 110, 391]


def probes():
    for stage, pair, i in product(range(7), PAIRS, range(len(HP) + 3)):
        if i < len(HP):
            nav = [HP[i], HP[-1-i]]
        else:
            nav = [NAVIS[n][0] - (0, 25, 50)[i - len(HP)] for n in pair]
        chips = [0, 10, 20, 21, 40, 90]
        yield [stage, list(pair), nav + chips[i % 6:] + chips[:i % 6]]


def tick(stage, pair, hp):
    result = []
    for n, value in zip(pair, hp[:2], strict=True):
        maximum, element = NAVIS[n]
        if stage == 3 and element == 3:
            value = min(maximum, value + 50)
        elif stage == 6 or (stage == 1 and element != 1):
            damage = 20 if stage == 6 else 50
            if value <= damage:
                damage = (value - 10) & 255
            value = max(0, value - damage)
        result.append(value)
    return result + [max(0, v - (20 if stage == 6 else 0)) for v in hp[2:]]


def check(rows):
    inputs = list(probes())
    if digest(inputs) != '7ca5c9412f29685900747bf5fd23b79cc314cca947c21bf10f9dcb899fababad':
        raise ValueError('probe definitions changed')
    for i, (args, observed) in enumerate(zip(inputs, rows, strict=True)):
        if tick(*args) != observed:
            raise ValueError(f'field result at probe {i}')
    if digest(rows) != 'bd35d5ee24bc8262e3fcbc1016e3c92f9369a446fc370d1a9c932050f4e681b7':
        raise ValueError('sample digest changed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--tamper-test', action='store_true')
    args = parser.parse_args()
    rows = json.loads(SAMPLE.read_text(encoding='utf-8'))
    check(rows)
    print(f'Matched {len(rows)} field phases, two Navis and six selected positions each.')
    if args.tamper_test:
        for index, column in [(114, 0), (133, 1), (380, 0), (684, 2), (685, 7), (-1, None)]:
            bad = copy.deepcopy(rows)
            if column is None:
                bad.pop()
            else:
                bad[index][column] += 1
            try:
                check(bad)
            except ValueError:
                continue
            raise AssertionError('mutation accepted')
        print('Rejected six mutations.')
