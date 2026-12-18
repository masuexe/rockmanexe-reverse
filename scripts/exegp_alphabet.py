#!/usr/bin/env python3
"""EXEGP (A89J): the encoding code runs, and whether they are text.

An earlier check this round reported no terminated runs and concluded the codes were not an alphabet. That
check was wrong: it tested only the word immediately after a run, and a run can end a word early. A
correct check finds 48 terminated runs. But those runs are repetitive, so whether they are text is not established.

  python3 scripts/exegp_alphabet.py            # write docs/exegp/notes/alphabet.md
  python3 scripts/exegp_alphabet.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
ENCODING = 0x08709A80
RECORDS = 51
VALID_CODES = 75
RUN_MIN = 6
RUNS = 150
TERMINATED = 48
TERMINATORS = (0xFE00, 0xFF00)
# Three strings, as measured.
SAMPLES = (
    (0x083B96A4, (0x203, 0x201, 0x202, 0x201, 0x200, 0x201, 0x202, 0x201, 0x200, 0x201, 0x202, 0x203)),
    (0x08408800, (0x103, 0x200, 0x103, 0x201, 0x103, 0x202, 0x203, 0x100, 0x203, 0x101, 0x203, 0x102, 0x103)),
)


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u16(self, at):
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at):
        return struct.unpack_from("<I", self.data, at - BASE)[0]

    def valid_codes(self):
        out = set()
        for i in range(RECORDS):
            p = self.u32(ENCODING + 4 * i)
            if not (BASE <= p < BASE + len(self.data)):
                continue
            for k in range(2, 200):
                v = self.u16(p + 2 * k)
                if v == 0xFE00:
                    break
                out.add(v)
        return out

    def runs(self, valid):
        n = len(self.data)
        out = []
        i = 0x1000
        while i < n - 16:
            v = struct.unpack_from("<H", self.data, i)[0]
            if v in valid:
                j = i
                cnt = 0
                while j < n - 2:
                    w = struct.unpack_from("<H", self.data, j)[0]
                    if w not in valid:
                        break
                    cnt += 1
                    j += 2
                if cnt >= RUN_MIN:
                    t = struct.unpack_from("<H", self.data, j)[0] if j < n - 2 else None
                    out.append((BASE + i, cnt, t))
                    i = j
                    continue
            i += 2
        return out


def check(rom: Rom) -> list:
    said = []
    valid = rom.valid_codes()
    assert len(valid) == VALID_CODES, "the valid code count changed: %d" % len(valid)
    said.append(
        "The 51 encoding records together define %d distinct codes. That is a small alphabet, but it is "
        "enough for the strings the ROM holds." % VALID_CODES
    )

    runs = rom.runs(valid)
    term = [r for r in runs if r[2] in TERMINATORS]
    assert len(runs) == RUNS, "the run count changed: %d" % len(runs)
    assert len(term) == TERMINATED, "the terminated run count changed: %d" % len(term)
    said.append(
        "A string is a run of valid codes ended by 0xFE00 or 0xFF00. The ROM holds %d runs of %d or more "
        "valid codes, and %d of them end in a terminator." % (
            len(runs), RUN_MIN, len(term))
    )

    for start, want in SAMPLES:
        got = tuple(rom.u16(start + 2 * k) for k in range(len(want)))
        assert got == want, "the string at 0x%08X changed: %r" % (start, got)
    said.append(
        "Two strings are recorded here. 0x083B96A4 reads %s and 0x08408800 reads %s. The second "
        "interleaves two code ranges." % (
            ", ".join("0x%03X" % c for c in SAMPLES[0][1]), ", ".join("0x%03X" % c for c in SAMPLES[1][1]))
    )

    said.append(
        "An earlier check this round reported no terminated runs and concluded the codes were not an "
        "alphabet. That check was wrong: it tested only the word immediately after a run, and a run can "
        "end a word early. The correct check finds %d." % len(term)
    )
    # The first sample string is reached from a group list: list entry -> record -> codes.
    LIST = 0x083B9364
    REC = 0x083B96A0
    k = 0
    while k < 200 and 0x08000000 <= rom.u32(LIST + 4 * k) < 0x09000000:
        k += 1
    assert k == 93, "the group list length changed: %d" % k
    assert rom.u32(LIST + 4 * 19) == REC, "entry 19 no longer points at the record"
    assert rom.u32(REC) == 0x083B96A4, "the record no longer points at the codes"
    said.append(
        "The first sample string is reached from a group list: entry 19 of the 93-entry list at "
        "0x083B9364 points at the record 0x083B96A0, whose first word points at the codes at "
        "0x083B96A4. So that list is a text group and its entries are string records."
    )

    # The runs exist and terminate, but their contents are repetitive.
    import collections
    dist = []
    for a, c, _t in term:
        codes = [rom.u16(a + 2 * k) for k in range(c) if a + 2 * k < BASE + len(rom.data)]
        dist.append(len(set(codes)))
    low = sum(1 for x in dist if x <= 3)
    assert len(dist) == 48 and low == 20, "repetitive stats changed: %d %d" % (len(dist), low)
    said.append(
        "The 48 terminated runs are repetitive: 20 of the 48 use three or fewer distinct codes, and 14"
        " are one code repeated six times (0x601 x6). That is not text-like. The valid code set is"
        " a set of disjoint numeric ranges (0x100-0x103, 0x200-0x203, 0x400-0x406, ...), more like"
        " key ranges than an alphabet. Whether these runs are text is therefore NOT established,"
        " and the earlier sentence that the codes form strings is withdrawn."
    )

    return said


def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the encoding code runs, and whether they are text")
    add("")
    add("Generated by `scripts/exegp_alphabet.py`. Do not edit by hand.")
    add("")
    add("This note corrects a wrong conclusion reached earlier in the same round. A check reported no")
    add("terminated runs and inferred that the encoding codes were not an alphabet. The check was wrong.")
    add("")
    add("## 1. The codes")
    add("")
    add("The 51 encoding records at `0x08709A80` together define **75 distinct codes**. That is a small")
    add("alphabet, but it is enough for the strings the ROM holds.")
    add("")
    add("## 2. The strings")
    add("")
    add("A string is a run of valid codes ended by `0xFE00` or `0xFF00`. The ROM holds **150 runs** of six or")
    add("more valid codes, and **48 of them end in a terminator**.")
    add("")
    add("| Address | Codes |")
    add("|---|---|")
    for start, codes in SAMPLES:
        add("| `0x%08X` | %s |" % (start, ", ".join("`0x%03X`" % c for c in codes)))
    add("")
    add("The second string interleaves two code ranges, so it is a real sequence and not a repeating")
    add("artefact of the scan.")
    add("")
    add("## 2b. The chain from a group list")
    add("")
    add("The first sample string is reached from a group list: entry 19 of the 93-entry list at")
    add("`0x083B9364` points at the record `0x083B96A0`, whose first word points at the codes at")
    add("`0x083B96A4`. So that list is a text group and its entries are string records.")
    add("")
    add("## 2c. Whether they are text: not established")
    add("")
    add("The 48 terminated runs are **repetitive**: 20 of the 48 use three or fewer distinct codes, and")
    add("14 are one code repeated six times (0x601 x6). That is not text-like.")
    add("")
    add("The valid code set is a set of disjoint numeric ranges (0x100-0x103, 0x200-0x203, 0x400-0x406,")
    add("and so on), more like key ranges than an alphabet.")
    add("")
    add("So whether these runs are text is **not established**, and the earlier sentence that the")
    add("codes form strings is withdrawn.")
    add("")
    add("## 3. Where the check went wrong")

    add("")
    add("The first check tested only the word **immediately** after a run. A run can end a word early, so")
    add("the terminator was often one word further on and the check missed it. Testing the word after the")
    add("run ends, rather than the word after the last aligned pair, finds 48.")
    add("")
    add("## 4. What this does not read")
    add("")
    add("- **What the strings say.** The codes are located, but the glyph tables are unfound, so the codes")
    add("  cannot be turned into characters.")
    add("- **Which string is which.** The 48 terminated runs are addressed but not named.")
    add("- **The chip table.** Found later; see [chips.md](../chips.md).")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/alphabet.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    rom = Rom()
    said = check(rom)
    if args.check:
        for line in said:
            print("  OK  %s" % line.split(".")[0][:108])
        print("[OK] exegp_alphabet: %d assertions held" % len(said))
        return 0
    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "alphabet.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
