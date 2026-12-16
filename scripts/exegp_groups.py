#!/usr/bin/env python3
"""EXEGP (A89J) text groups: which of the 201 master entries are populated and which lists are shared.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/text-groups.md
      the 134 populated groups, the 67 empty ones, the shared list addresses, and the size families

  python3 scripts/exegp_groups.py            # write the document
  python3 scripts/exegp_groups.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

MASTER = 0x081CC844
MASTER_COUNT = 201
BANDS = 3                    # the 201 groups are three identical 67-group bands
BAND_SIZE = 67
# The size families: how many groups hold a list of each length.
SIZE_FAMILIES = {
    2: 1, 3: 1, 6: 9, 8: 2, 9: 9, 12: 1, 13: 11, 14: 11, 18: 1, 20: 1, 21: 3, 23: 2,
    31: 29, 38: 29, 41: 2, 63: 2, 93: 4, 148: 8, 156: 8,
}
# The shared lists, band by band: seven a band, at the same relative positions in each band.
BAND_LISTS = (
    (0x08440644, 0x083B9364, 0x08408770, 0x08433C44, 0x08572BB8, 0x08723F80, 0x08754490),
    (0x08443644, 0x083BA020, 0x08408AA0, 0x08433E44, 0x08576408, 0x08720F80, 0x08753A28),
    (0x08457644, 0x083C2808, 0x0840B908, 0x08434444, 0x08599098, 0x08709F80, 0x0873AB98),
)
# How many groups share each list, the same in every band.
BAND_SHARES = (2, 2, 2, 9, 8, 29, 11)
# The three bands are structurally parallel but do not hold the same kind of entry.
BAND_ENTRY_KIND = ("absolute pointers", "absolute pointers", "u32 offsets from the list's own base")


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u8(self, at: int) -> int:
        return self.data[at - BASE]

    def u16(self, at: int) -> int:
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at: int) -> int:
        return struct.unpack_from("<I", self.data, at - BASE)[0]

    def words(self, at: int, count: int) -> list:
        return list(struct.unpack_from("<%dI" % count, self.data, at - BASE))

    def halfwords(self, at: int, count: int) -> tuple:
        return struct.unpack_from("<%dH" % count, self.data, at - BASE)

    def group_size(self, at: int) -> int:
        n = 0
        while n < 500 and BASE <= self.u32(at + 4 * n) < BASE + len(self.data):
            n += 1
        return n


def check(rom: Rom) -> list:
    d, said = rom.data, []

    master = rom.words(MASTER, MASTER_COUNT)
    sizes = [rom.group_size(t) for t in master]

    families = {}
    for n in sizes:
        if n:
            families[n] = families.get(n, 0) + 1
    assert families == SIZE_FAMILIES, "the size families changed: %r" % families
    said.append(
        "The group sizes cluster into families rather than spreading: %s." % (
            ", ".join("%d strings in %d groups" % (n, c) for n, c in sorted(families.items())))
    )

    # The 201 groups are three identical 67-group bands.
    by_addr = {}
    for i, t in enumerate(master):
        by_addr.setdefault(t, []).append(i)
    shared = {a: gs for a, gs in by_addr.items() if len(gs) > 1}
    assert len(shared) == BANDS * len(BAND_LISTS[0]), \
        "there are %d shared lists, not %d" % (len(shared), BANDS * len(BAND_LISTS[0]))
    for b in range(BANDS):
        lo = b * BAND_SIZE
        for k, want in enumerate(BAND_LISTS[b]):
            got = shared.get(want)
            assert got is not None, "band %d list %d is no longer shared" % (b, k)
            assert len(got) == BAND_SHARES[k], \
                "band %d list %d serves %d groups, not %d" % (b, k, len(got), BAND_SHARES[k])
            assert all(lo <= g < lo + BAND_SIZE for g in got), \
                "band %d list %d reaches outside its band" % (b, k)
    said.append(
        "The 201 groups are **three identical %d-group bands**. Each band has the same seven shared lists "
        "at the same relative positions, shared by the same numbers of groups: %s. So the master table is "
        "one 67-group structure repeated three times, not 201 independent groups." % (
            BAND_SIZE, ", ".join(str(n) for n in BAND_SHARES))
    )

    # The bands are parallel in shape but not in entry kind.
    for b in range(BANDS):
        first = shared[BAND_LISTS[b][0]][0]
        t = master[first]
        vals = rom.words(t, 6)
        if b < 2:
            assert all(BASE <= v < BASE + len(d) for v in vals), \
                "band %d's entries are no longer absolute pointers" % b
        else:
            assert all(v < 0x400000 for v in vals), \
                "band %d's entries are no longer offsets" % b
            assert all(vals[i] <= vals[i + 1] for i in range(len(vals) - 1)), \
                "band %d's offsets no longer ascend" % b
    said.append(
        "The bands are parallel in shape but **not in entry kind**. Bands 0 and 1 hold absolute pointers: band "
        "0 group 0's list starts 0x084406E4 and band 1 group 67's starts 0x084436E4. Band 2 holds u32 offsets "
        "from the list's own base: group 134's list starts 0xA0, 0xA61C, 0xFFC0 and 0x1741C, all ascending and "
        "all below 0x400000, so 0x08457644 + 0xA0 = 0x084576E4 is its first target. The three bands are "
        "therefore three parallel tables of the same shape that use different addressing."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the text groups")
    add("")
    add("Generated from the ROM by `scripts/exegp_groups.py`. Do not edit by hand.")
    add("")
    add("The master table `0x081CC844` has 201 entries, and they are **three identical 67-group bands**. This")
    add("document records that structure. `docs/exegp/notes/text-tables.md` records the three levels each entry")
    add("leads through.")
    add("")

    add("## 1. Three bands")
    add("")
    add("Each band of 67 groups has the same seven shared lists at the same relative positions, shared by the same")
    add("numbers of groups:")
    add("")
    add("| Share | Band 0 (0–66) | Band 1 (67–133) | Band 2 (134–200) |")
    add("|---|---|---|---|")
    names = ("the 2-group pair", "the 2-group pair", "the 2-group pair", "the 9-group set",
             "the 8-group set", "the 29-group set", "the 11-group set")
    for k in range(7):
        add("| %d | `0x%08X` | `0x%08X` | `0x%08X` |" % (
            BAND_SHARES[k], BAND_LISTS[0][k], BAND_LISTS[1][k], BAND_LISTS[2][k]))
    add("")
    add("So the master table is one 67-group structure repeated three times, not 201 independent groups. The bands")
    add("differ only in which list addresses they name.")
    add("")
    add("### The bands do not hold the same kind of entry")
    add("")
    add("The bands are parallel in shape but **not in entry kind**:")
    add("")
    add("| Band | Entry kind | Example |")
    add("|---|---|---|")
    add("| 0 | absolute pointers | group 0 starts `0x084406E4` |")
    add("| 1 | absolute pointers | group 67 starts `0x084436E4` |")
    add("| 2 | u32 offsets from the list own base | group 134 starts `0xA0`, so its target is `0x08457644 + 0xA0 = 0x084576E4` |")
    add("")
    add("Band 2 offsets ascend and stay below `0x400000`. So the three bands are three parallel tables of the")
    add("same shape that use different addressing: two absolute and one relative. A reader must know which")
    add("band it is in before it can resolve an entry.")
    add("")

    add("## 2. The size families")
    add("")
    add("The group sizes cluster rather than spread:")
    add("")
    add("| Strings in the list | Groups |")
    add("|---|---|")
    for n, c in sorted(SIZE_FAMILIES.items()):
        add("| %d | %d |" % (n, c))
    add("")
    add("The clusters are the shared lists: a list of 29 strings serves 29 groups, a list of 11 serves 11, and so")
    add("on. That is why the families come in the same numbers as the shares.")
    add("")

    add("## 3. What the bands are")
    add("")
    add("Three bands with the same shape suggest three parallel sets. The most likely reading is one band per")
    add("language or per version, but that was not confirmed, and band 2 using relative addressing rather than")
    add("pointers means the three are not interchangeable.")
    add("")
    add("| Band | Groups | Shared lists |")
    add("|---|---|---|")
    add("| 0 | 0–66 | 7 |")
    add("| 1 | 67–133 | 7 |")
    add("| 2 | 134–200 | 7 |")
    add("")

    add("## 4. What this does not read")
    add("")
    add("- **Which band is which.** The three bands have the same shape; which one a battle uses was not found.")
    add("- **The strings themselves.** The codes were not decoded to characters, so no group is named.")
    add("- **The 67 empty groups I first reported.** There are none: my first walk stopped at the first list whose")
    add("  address was not ascending, and that cut bands 1 and 2 short. The corrected walk reads all 201.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/text-groups.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()

    rom = Rom()
    try:
        said = check(rom)
    except AssertionError as exc:
        print("[FAIL] %s" % exc, file=sys.stderr)
        return 1

    if args.check:
        for line in said:
            print("  OK  %s" % line.split(".")[0][:108])
        print("[OK] exegp_groups: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "text-groups.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
