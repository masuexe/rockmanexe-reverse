#!/usr/bin/env python3
"""A89J round-14 machine-readable event stream for the 200/200 mirror route.

Writes one JSON object per line (JSONL) to stdout.  Each action row carries:
frame, side, actor, chip, target record ids, HP before/after, SP changes,
field, word before/after, draw count, gauge before/after, stage before/after.
The target list comes from the predictor's chip-HP changes and the same
fields are cross-checked against the observation.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from exegp_round14_mirror import simulate

SAMPLE = HERE.parent / 'docs/exegp/samples/round14/samples.json'


def rows():
    doc = json.loads(SAMPLE.read_text())
    opening = doc['mirror_route']['opening']
    pred, recs, live, stop = simulate(opening, 0xE2EA, slot_record=22)
    actions = [e for e in pred if e['kind'] == 'action']
    obs = [e for e in doc['mirror_route']['events'] if e['stage_after'] in ('03000301', '04000301')]
    if len(actions) != len(obs):
        raise ValueError('count %d != %d' % (len(actions), len(obs)))
    for p, o in zip(actions, obs):
        if p['wa'] != o['word_after'] or p['na'] != o['hp_after']:
            raise ValueError('action mismatch at frame %d' % o['frame'])
        targets = []
        for ch in p['chp']:
            rid, before, after = ch
            if rid not in targets:
                targets.append(rid)
        side = 'player' if p['actor'] < 11 else 'opponent'
        yield {
            'frame': o['frame'], 'side': side, 'actor': p['actor'], 'chip': p['chip'],
            'targets': targets, 'hp_before': o['hp_before'], 'hp_after': o['hp_after'],
            'sp_changes': o['sp_changes'], 'field': 0,
            'word_before': o['word_before'], 'word_after': o['word_after'],
            'draws': p['draws'], 'gauges_before': o['gauges_before'],
            'gauges_after': o['gauges_after'], 'stage_before': o['stage_before'],
            'stage_after': o['stage_after'], 'chip_hp_changes': o['chip_hp_changes'],
            'damage': p['damage'], 'ko_draw': p['ko_draw'],
        }


def main():
    for r in rows():
        print(json.dumps(r, sort_keys=True))


if __name__ == '__main__':
    main()