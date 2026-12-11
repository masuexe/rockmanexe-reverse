#!/usr/bin/env python3
"""How much code GBA ROMs hold in common: a sampled fingerprint of one ROM's runs of bytes in the others.

For each ROM in turn it samples runs of bytes (24 by default, at even offsets) out of the code area and counts
how many are found verbatim in each other ROM. Two builds of one engine keep many a run byte for byte; a run
also breaks when a call or a literal moves, so the share is a floor: EXE4.5 reads 50% against EXE4 here and
31% when every byte of the two ROMs is mapped (cross_rom_blocks.py). Which ROMs share an engine, and which do
not, is what the matrix is for; it says nothing of what the code does.

  engine_lineage.py exe4:B4WJ exe45 exe5:BRKJ exe6:BR5J ../roms/another.gba
"""
import argparse
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from cross_rom_blocks import load  # noqa: E402


def sample(data: bytes, count: int, chunk: int, lo: int, hi: int) -> list[bytes]:
    """`count` runs out of data[lo:hi], skipping the ones that are mostly zeros (literal pools, padding)."""
    rng = random.Random(1234)
    out = []
    while len(out) < count:
        off = (rng.randrange(lo, hi - chunk) & ~1) - lo
        run = data[off:off + chunk]
        if run.count(0) > chunk // 3:
            continue
        out.append(run)
    return out


def main():
    p = argparse.ArgumentParser(description="Sampled byte-run fingerprint across GBA ROMs")
    p.add_argument("roms", nargs="+", help="ROMs: a path, or game[:CODE] as rom_re resolves them")
    p.add_argument("--count", type=int, default=3000, help="Runs sampled from each ROM")
    p.add_argument("--chunk", type=int, default=24, help="Bytes a run")
    p.add_argument("--lo", type=lambda v: int(v, 0), default=0x4000, help="First file offset sampled")
    p.add_argument("--hi", type=lambda v: int(v, 0), default=0x300000, help="Offset past the last sampled")
    args = p.parse_args()

    loaded = [load(spec) for spec in args.roms]
    shortest = min(len(data) for data, _ in loaded)
    hi = min(args.hi, shortest)
    if hi - args.lo < args.chunk * 4:
        p.error("the sample range is shorter than the ROMs allow")

    names = [name.split(" ")[0] for _, name in loaded]
    print("row: the ROM sampled; column: % of its runs found verbatim in that ROM")
    print("%-12s" % "" + "".join("%12s" % n for n in names))
    for idx, (data, _) in enumerate(loaded):
        runs = sample(data, args.count, args.chunk, args.lo, hi)
        cells = ["-" if k == idx else "%.1f" % (100.0 * sum(1 for run in runs if run in other) / len(runs))
                 for k, (other, _) in enumerate(loaded)]
        print("%-12s" % names[idx] + "".join("%12s" % c for c in cells))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
