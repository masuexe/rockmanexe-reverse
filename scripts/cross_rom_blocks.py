#!/usr/bin/env python3
"""Map byte-identical blocks between two GBA ROMs, and translate addresses across them.

Whole-ROM scan: every maximal run of bytes that a source ROM and a target ROM hold in common is listed
as a block, so an address known in one ROM can be carried to the other. Companion to
match-thumb-range.py, which finds one instruction range whose BL and literal operands were relocated;
this one needs no prior range and matches only what stayed byte for byte (tables, literal pools, and
code that did not move relative to its callees). A match shows the bytes are the same, not that either
is reached the same way: confirm call targets and literal values before recording a symbol.

  cross_rom_blocks.py exe4:B4WJ exe45 --summary
  cross_rom_blocks.py exe4:B4WJ exe45 --map 0x0801972C 0x080E191C
  cross_rom_blocks.py exe4:B4WE exe45 --blocks --range 0x080E0000 0x080F0000
"""
import argparse
import bisect
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
CHUNK = 256


def load(spec: str) -> tuple[bytes, str]:
    """A ROM given as a path, or as `game` / `game:CODE` through rom_re's candidates."""
    if "/" in spec or spec.endswith(".gba"):
        p = Path(spec).expanduser()
        if not p.is_file():
            raise FileNotFoundError(p)
        return p.read_bytes(), p.name
    game, _, code = spec.partition(":")
    p = rom_re.resolve_rom(game.lower(), None, code or None)
    return p.read_bytes(), f"{p.name} ({code or 'any'})"


def common_len(a: bytes, i: int, b: bytes, j: int, cap: int) -> int:
    """Length of the run of equal bytes at a[i:] and b[j:], not past cap."""
    n = 0
    while n < cap:
        step = min(CHUNK, cap - n)
        if a[i + n:i + n + step] == b[j + n:j + n + step]:
            n += step
            continue
        while step > 0 and a[i + n] == b[j + n]:
            n += 1
            step -= 1
        break
    return n


def match_blocks(a: bytes, b: bytes, a_range: tuple[int, int], b_range: tuple[int, int],
                 min_len: int, window: int, max_hits: int) -> list[tuple[int, int, int, int]]:
    """(a_start, a_end, b_start, b_end) for every common run of at least min_len bytes, in a order."""
    a_lo, a_hi = a_range
    b_lo, b_hi = b_range
    index: dict[bytes, list[int]] = {}
    for j in range(b_lo, b_hi - window + 1, 2):
        key = b[j:j + window]
        at = index.get(key)
        if at is None:
            index[key] = [j]
        elif len(at) <= max_hits:
            at.append(j)

    blocks = []
    i = a_lo
    while i + min_len <= a_hi:
        hits = index.get(a[i:i + window])
        if not hits or len(hits) > max_hits:
            i += 2
            continue
        best_j, best_n = -1, 0
        for j in hits:
            n = window + common_len(a, i + window, b, j + window, min(a_hi, j - i + b_hi) - i - window)
            if n > best_n:
                best_j, best_n = j, n
        if best_n < min_len:
            i += 2
            continue
        if blocks and blocks[-1][1] == i and blocks[-1][3] == best_j:
            s, _, t, _ = blocks[-1]
            blocks[-1] = (s, i + best_n, t, best_j + best_n)
        else:
            blocks.append((i, i + best_n, best_j, best_j + best_n))
        i += best_n
    return blocks


def translate(blocks, starts, addr: int):
    """The target address of addr, or None with the blocks on either side of it."""
    off = addr - BASE
    k = bisect.bisect_right(starts, off) - 1
    if k >= 0 and blocks[k][1] > off:
        s, _, t, _ = blocks[k]
        return t + (off - s), None
    before = blocks[k] if k >= 0 else None
    after = blocks[k + 1] if k + 1 < len(blocks) else None
    return None, (before, after)


def main():
    p = argparse.ArgumentParser(description="Map byte-identical blocks between two GBA ROMs")
    p.add_argument("source", help="Source ROM: a path, or game[:CODE] such as exe4:B4WJ")
    p.add_argument("target", help="Target ROM: a path, or game[:CODE] such as exe45")
    p.add_argument("--range", nargs=2, type=lambda v: int(v, 0), default=[BASE, None],
                   help="Source addresses to scan (default: the whole ROM)")
    p.add_argument("--target-range", nargs=2, type=lambda v: int(v, 0), default=[BASE, None],
                   help="Target addresses to scan (default: the whole ROM)")
    p.add_argument("--min-len", type=lambda v: int(v, 0), default=0x10, help="Shortest block to keep")
    p.add_argument("--window", type=lambda v: int(v, 0), default=8, help="Indexed probe size in bytes")
    p.add_argument("--max-hits", type=int, default=16, help="Probe occurrences above which a probe is too common")
    p.add_argument("--map", nargs="+", type=lambda v: int(v, 0), default=[],
                   help="Source addresses to carry into the target ROM")
    p.add_argument("--blocks", action="store_true", help="List every block")
    p.add_argument("--out", type=Path, help="Write the blocks as TSV: source_start, source_end, target_start, shift")
    p.add_argument("--summary", action="store_true", help="Print coverage totals")
    args = p.parse_args()

    a, a_name = load(args.source)
    b, b_name = load(args.target)
    a_range = (max(0, args.range[0] - BASE), min(len(a), (args.range[1] or BASE + len(a)) - BASE))
    b_range = (max(0, args.target_range[0] - BASE), min(len(b), (args.target_range[1] or BASE + len(b)) - BASE))
    if a_range[0] >= a_range[1] or b_range[0] >= b_range[1]:
        p.error("empty scan range")

    blocks = match_blocks(a, b, a_range, b_range, args.min_len, args.window, args.max_hits)

    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="") as f:
            f.write("source_start\tsource_end\ttarget_start\tshift\n")
            for s, e, t, _ in blocks:
                f.write(f"0x{BASE + s:08X}\t0x{BASE + e:08X}\t0x{BASE + t:08X}\t{t - s:+#x}\n")
    if args.summary:
        matched = sum(e - s for s, e, _, _ in blocks)
        print(f"{a_name} -> {b_name}: {len(blocks)} blocks, {matched} bytes")
        print(f"  source range 0x{BASE + a_range[0]:08X}..0x{BASE + a_range[1]:08X} ({a_range[1] - a_range[0]} bytes): "
              f"{100 * matched / (a_range[1] - a_range[0]):.2f}% matched")
        print(f"  target range 0x{BASE + b_range[0]:08X}..0x{BASE + b_range[1]:08X} ({b_range[1] - b_range[0]} bytes): "
              f"{100 * matched / (b_range[1] - b_range[0]):.2f}% matched")
    if args.blocks:
        for s, e, t, u in blocks:
            delta = t - s
            print(f"0x{BASE + s:08X}..0x{BASE + e:08X} -> 0x{BASE + t:08X}..0x{BASE + u:08X}  len 0x{e - s:X}  shift {delta:+#x}")
    if args.map:
        starts = [s for s, _, _, _ in blocks]
        for addr in args.map:
            to, around = translate(blocks, starts, addr)
            if to is not None:
                print(f"0x{addr:08X} -> 0x{BASE + to:08X}")
                continue
            msg = f"0x{addr:08X} -> (not in a block)"
            for label, blk in (("after", around[0]), ("before", around[1])):
                if blk is None:
                    continue
                s, e, t, _ = blk
                msg += f"; {label} 0x{BASE + s:08X}..0x{BASE + e:08X} -> 0x{BASE + t:08X} (shift {t - s:+#x})"
            print(msg)
    if not (args.summary or args.blocks or args.map or args.out):
        p.error("nothing to do: pass --summary, --blocks, --map or --out")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        # A reader such as head closed the pipe: exit quietly instead of tracing.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        raise SystemExit(0)
