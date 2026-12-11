#!/usr/bin/env python3
"""Carry a Thumb function's address from one GBA ROM to another.

A function's first instructions are its signature once what moves between builds is left out: a `bl`'s target
and a literal load's or an `adr`'s distance are not compared. The target ROM is indexed by every window of
instructions it holds, so a function is found wherever the other build put it. What comes back is where the same
instructions are, each `bl` and literal that differs listed with both ROMs' values: a place to start reading, as
a byte-identical block is (cross_rom_blocks.py), not a proof that both reach it alike.

  cross_rom_funcs.py exe4:B4WE exe45 --addr 0x080222B4 0x08022324
  cross_rom_funcs.py exe4:B4WE exe45 --addr 0x080EEB38 --instructions 64 --all
"""
import argparse
import bisect
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from cross_rom_blocks import load  # noqa: E402

BASE = 0x08000000
BL, BLX, LDR, ADR = 0x10000, 0x10001, 0x20000, 0x30000


class Code:
    """A ROM's halfwords as instruction tokens from every even offset: a token a `bl` or `blx` pair, a literal
    load's or an `adr`'s opcode and register alone, else the halfword."""

    def __init__(self, data: bytes, lo: int, hi: int):
        self.data, self.lo, self.hi = data, lo, hi
        count = (hi - lo) // 2
        self.token = [0] * count
        self.size = [2] * count
        for k in range(count):
            h = struct.unpack_from("<H", data, lo + 2 * k)[0]
            if 0xF000 <= h < 0xF800 and k + 1 < count:
                h2 = struct.unpack_from("<H", data, lo + 2 * k + 2)[0]
                if h2 >= 0xE800:
                    self.token[k], self.size[k] = (BLX if h2 < 0xF800 else BL), 4
                    continue
            if 0x4800 <= h < 0x5000:
                self.token[k] = LDR | (h >> 8 & 7)
            elif 0xA000 <= h < 0xA800:
                self.token[k] = ADR | (h >> 8 & 7)
            else:
                self.token[k] = h

    def _k(self, off: int) -> int:
        return (off - self.lo) // 2

    def walk(self, off: int, count: int) -> list[int]:
        """The offsets of up to `count` instructions from `off`, stopping after a return."""
        out = []
        for _ in range(count):
            if not self.lo <= off < self.hi:
                break
            k = self._k(off)
            out.append(off)
            h = self.token[k]
            if h >= 0x10000:
                is_return = False
            else:
                # bx lr, mov pc, lr, pop {..., pc}: where a signature may stop.
                is_return = h in (0x4770, 0x4670) or (h & 0xFF00) == 0xBD00
            off += self.size[k]
            if is_return:
                break
        return out

    def detail(self, off: int) -> str:
        """What a signature leaves out at `off`: a call's target, a literal's address and value, an `adr`'s."""
        k = self._k(off)
        h = struct.unpack_from("<H", self.data, off)[0]
        if self.token[k] in (BL, BLX):
            h2 = struct.unpack_from("<H", self.data, off + 2)[0]
            hi, lo = h & 0x7FF, h2 & 0x7FF
            if hi & 0x400:
                hi -= 0x800
            if self.token[k] == BLX:
                return "blx"
            return "bl 0x%08X" % (BASE + off + 4 + (hi << 12) + (lo << 1) & 0xFFFFFFFF)
        if self.token[k] & 0xFFF00 == LDR & 0xFFF00:
            at = ((off + 4) & ~3) + (h & 0xFF) * 4
            return "=[0x%08X] 0x%08X" % (BASE + at, struct.unpack_from("<I", self.data, at)[0])
        if self.token[k] & 0xFFF00 == ADR & 0xFFF00:
            return "=0x%08X" % (BASE + ((off + 4) & ~3) + (h & 0xFF) * 4)
        return ""


def main():
    p = argparse.ArgumentParser(description="Find a Thumb function's place in another GBA ROM")
    p.add_argument("source", help="Source ROM: a path, or game[:CODE]")
    p.add_argument("target", help="Target ROM: a path, or game[:CODE]")
    p.add_argument("--addr", nargs="+", type=lambda v: int(v, 0), default=[], help="Function addresses in the source")
    p.add_argument("--instructions", type=int, default=48, help="Instructions compared at most")
    p.add_argument("--window", type=int, default=6, help="Indexed instructions")
    p.add_argument("--range", nargs=2, type=lambda v: int(v, 0), default=[BASE, None],
                   help="Target file offsets (as addresses) that are searched")
    p.add_argument("--all", action="store_true", help="List every place whose window matches, not only the best")
    args = p.parse_args()
    if not args.addr:
        p.error("no --addr")

    sdata, sname = load(args.source)
    tdata, tname = load(args.target)
    src = Code(sdata, 0, len(sdata))
    lo = max(0, args.range[0] - BASE)
    hi = min(len(tdata), (args.range[1] or BASE + len(tdata)) - BASE)
    tgt = Code(tdata, lo, hi)

    index: dict[tuple, list[int]] = {}
    for k in range((hi - lo) // 2):
        off, key = lo + 2 * k, []
        for _ in range(args.window):
            if not lo <= off < hi:
                break
            j = tgt._k(off)
            key.append(tgt.token[j])
            off += tgt.size[j]
        if len(key) == args.window:
            index.setdefault(tuple(key), []).append(lo + 2 * k)
    big = sum(1 for at in index.values() if len(at) > 64)
    print(f"; {sname} -> {tname}: {len(index)} windows indexed in 0x{BASE + lo:08X}..0x{BASE + hi:08X} "
          f"({big} too common to be a signature)")

    for addr in args.addr:
        soff = addr - BASE
        path = src.walk(soff, args.instructions)
        key = tuple(src.token[src._k(o)] for o in path[:args.window])
        places = index.get(key, [])[:64]
        best, results = 0, []
        for place in places:
            tpath = tgt.walk(place, len(path))
            same = sum(1 for a, b in zip(path, tpath) if src.token[src._k(a)] == tgt.token[tgt._k(b)])
            best = max(best, same)
            results.append((same, place, tpath))
        results.sort(key=lambda r: (-r[0], r[1]))
        shown = results if args.all else [r for r in results if r[0] == best][:4]
        if not shown:
            print(f"0x{addr:08X}: no place in the target holds its first {args.window} instructions")
            continue
        print(f"0x{addr:08X}: {len(path)} instructions, at most {best} of them the same anywhere, "
              f"{len(results)} place(s) hold the window")
        for same, place, tpath in shown:
            print(f"  -> 0x{BASE + place:08X}  {same} of {len(path)} instructions the same")
            for a, b in zip(path, tpath):
                if src.token[src._k(a)] == tgt.token[tgt._k(b)]:
                    continue
                left, right = src.detail(a), tgt.detail(b)
                if left or right:
                    print(f"       0x{BASE + a:08X} {left or 'same shape, other operand'}  |  "
                          f"0x{BASE + b:08X} {right or 'same shape, other operand'}")
                else:
                    print(f"       0x{BASE + a:08X} halfword 0x{src.token[src._k(a)]:04X}  |  "
                          f"0x{BASE + b:08X} halfword 0x{tgt.token[tgt._k(b)]:04X}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except BrokenPipeError:
        import os
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        raise SystemExit(0)
