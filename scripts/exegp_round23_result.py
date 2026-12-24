#!/usr/bin/env python3
"""Check A89J turn-ten decisions with natural battles and one-frame controls."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
from pathlib import Path
import shutil
import tempfile

import exegp_round20_navis as gp

ROM = "6c3ac853d06b0fa70d9ac5a0705841ddb4f0e06cd246894e60bcb1cf824ef025"
SAVE = "547c62986be41b522db80cf8fc5cdc747113bd719500c9d885a5a477c5ea8021"
RESULT = gp.BLOCK + 4
NAVI = (gp.BASE - 12, gp.BASE + 132)
EMPTY = gp.side(239)
SHIELDS = gp.side(200, [145, 145] + [0] * 7)
EXTRA = gp.side(200, [145, 145] + [0] * 6 + [4])
ROLL = gp.side(201)
GUARD = gp.side(200, [145] + [0] * 8)

# Seed, decks, result frame, final HP, word before, word after, result byte.
CASES = [
    (0xE2EA, EMPTY, EMPTY, 12283, (260, 230), 0xB51C, 0x704D, 0x12),
    (0x1B7C, EMPTY, EMPTY, 12159, (230, 230), 0x8792, 0xF17B, 0x23),
    (0xC4D9, EMPTY, EMPTY, 12066, (200, 230), 0x1E15, 0x4D5A, 0x22),
    (0xE2EA, SHIELDS, SHIELDS, 26388, (500, 500), 0xDE34, 0x664C, 0x13),
    (0xC4D9, SHIELDS, SHIELDS, 26388, (500, 500), 0x77A9, 0x66B9, 0x23),
    (0xE2EA, EXTRA, SHIELDS, 27690, (500, 300), 0xE81A, 0x664C, 0x11),
    (0x3F40, ROLL, GUARD, 20045, (400, 350), 0x5519, 0x5519, 0x12),
]


def check(actual, expected):
    if actual != expected:
        raise ValueError(f"got {actual!r}, expected {expected!r}")


def tick(c):
    c.set_keys(int((c.frames() + 1 - gp.A0) % gp.PERIOD == 0))
    c.run()


def result(c):
    check(c.ebytes(gp.BLOCK, 4).hex(), "04000301")
    check(c.r8(gp.TURN), 10)
    return c.r8(RESULT), c.r16(gp.WORD)


def controls(c, settled):
    # Restore the same frame before every intervention. All ordinary and
    # socket records in this 239 mirror are initially empty.
    state = c.save_state()
    count = 0

    def probe(code, ids=(239, 239), hp=(260, 230), chips=(), word=0xB51C):
        nonlocal count
        c.load_state(state)
        # Disable automatic Slot-In when injecting socket IDs.
        c.w8(gp.GAUGE + 1, 0)
        for addr, navi, health in zip(NAVI, ids, hp):
            c.w8(addr, navi)
            c.w16(addr + 2, health)
        for side, slot, health in chips:
            addr = NAVI[side] + slot * 12
            c.w8(addr, 1)
            c.w16(addr + 2, health)
        c.w16(gp.WORD, word)
        tick(c)
        after = word if settled else gp.draw(word)
        if code & 15 == 3:
            after = gp.draw(after)
        check(result(c), (code, after))
        count += 1

    if not settled:
        for slot in range(1, 12):
            probe(0x21, chips=[(0, slot, 0)])
            probe(0x11, hp=(230, 260), chips=[(1, slot, 0)])
        probe(0x12, chips=[(0, 1, 1)])
        probe(0x12, chips=[(0, 1, 0), (1, 11, 0)])
        for left, code in [(299, 0x22), (300, 0x23), (301, 0x12)]:
            probe(code, ids=(200, 201), hp=(left, 200))
    for word in range(16):
        last = gp.draw(word if settled else gp.draw(word))
        probe(0x23 if last & 1 else 0x13, hp=(230, 230), word=word)
    return count


def verify(task):
    rom, save, case = task
    seed, left, right, frame, hp, before, after, code = case
    gp.dyn._quiet_stdout()
    with tempfile.TemporaryDirectory() as folder:
        image = shutil.copyfile(rom, Path(folder) / "test.gba")
        fixture = shutil.copyfile(save, Path(folder) / "test.sav")
        c = gp.dyn.Core(str(image), str(fixture))
        gp.opening(c, seed)
        data = image.read_bytes()
        gp.install(c, data, left, right)
        for _ in range(gp.A0, frame):
            tick(c)
        check(c.frames(), frame - 1)
        check(c.r8(gp.BLOCK), 3)
        check(c.r16(gp.WORD), before)
        check(tuple(c.r16(addr + 2) for addr in NAVI), hp)
        saved = c.save_state()
        tick(c)
        check(result(c), (code, after))
        check(tuple(c.r16(addr + 2) for addr in NAVI), hp)
        check(tuple(c.r16(addr + 4) for addr in NAVI),
              tuple(gp.catalog(data, deck["navi"])[1] for deck in (left, right)))
        if frame in (12283, 20045):
            c.load_state(saved)
            return controls(c, frame == 20045)
        return 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rom", type=Path, required=True)
    p.add_argument("--save", type=Path, required=True)
    p.add_argument("--workers", type=int, default=2)
    args = p.parse_args()
    for path, digest in [(args.rom, ROM), (args.save, SAVE)]:
        check(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
    with ProcessPoolExecutor(args.workers) as pool:
        total = sum(pool.map(verify, [(args.rom, args.save, case) for case in CASES]))
    print(f"Matched {len(CASES)} natural decisions and {total} one-frame controls")


if __name__ == "__main__":
    main()
