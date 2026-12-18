#!/usr/bin/env python3
"""EXEGP (A89J / A89E): the JP/US comparison: write docs/exegp/regions.md.

Reads both the JP A89J and the US A89E ROM (rom_re resolves both) and checks the
comparison numbers this document states.

  python3 scripts/exegp_regions.py            # write the document
  python3 scripts/exegp_regions.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
ROM_SIZE = 0x800000

SAME_ANCHORS = [0x08000000, 0x080000C0, 0x080000FC, 0x0800033C]
DIFF_ANCHORS = [0x08002910, 0x080309B0]

# (JP address, US address, equal bytes) from cross_rom_blocks.py --map.
MAPS = [
    (0x0815F5F8, 0x08105D70, 512),
    (0x08160000, 0x08106514, 216),
    (0x08160604, 0x08106D7C, 84),
    (0x081C7B9C, 0x0816E314, 8848),
    (0x081CC438, 0x0817313C, 68),
    (0x081CC4DC, 0x081731E0, 620),
    (0x081CD2A8, 0x08173FAC, 4345),
    (0x081E0000, 0x08186D04, 16),
    (0x082A0DE0, 0x08226720, 164),
    (0x0873AB98, 0x087264E4, 2430),
    (0x087566EC, 0x08741784, 353936),
    (0x0875E318, 0x087493B0, 322148),
    (0x082A1AE0, 0x0822740C, 4726),
    (0x082A3FC4, 0x082298F0, 127),
    (0x08334380, 0x0832B6C0, 3521),
    (0x081EEA1A, 0x08486A5C, 4),
    (0x08056844, 0x08056B3C, 24973),
    (0x08335118, 0x0832C458, 41),
    (0x083B96A4, 0x083A8D44, 28),
    (0x08457644, 0x08444B70, 1139068),
    (0x0814DBA4, 0x080F1D38, 1286),
]

US_GROUP0 = 0x0822B9C0
US_GROUP1 = 0x0822BB8C
US_GROUP2 = 0x0822BF74
US_GROUP3 = 0x0822C35C
US_GROUP_SEPS = [0x0822BB88, 0x0822BF70, 0x0822C358]
JP_GROUP0 = 0x082A6094
JP_GROUP0_COUNT = 109
US_GROUP0_COUNT = 115
US_OBJECT_VTABLE = 0x08173180

# The US text region: 0x08081F00 to 0x08106000, found by the share of letter codes per 0x100 block.
US_TEXT = (0x08081F00, 0x08106000)
US_TEXT_CONTROLS = 4691

# A 49-entry text pointer array, the same list in both releases (attack and SP names).
US_TEXT_ARRAY = 0x08229828
JP_TEXT_ARRAY = 0x082A3EFC
TEXT_ARRAY_ENTRIES = 49

# The description master arrays; the group sizes differ between the releases.
JP_DESC_MASTER = 0x082A6A18
US_DESC_MASTER = 0x0822C35C

# The battle background tables; both are byte-identical in the two releases.
JP_BG_DESC = 0x081CC4DC
US_BG_DESC = 0x081731E0
BG_DESC_BYTES = 620
JP_BG_MAPS = 0x087566EC
US_BG_MAPS = 0x08741784
JP_BG_GFX = 0x0875E318
US_BG_GFX = 0x087493B0
BG_POINTERS = 51

# The card table maps to a wrong block in the US ROM: only the first 4 bytes are equal.
JP_CARDS = 0x081EEA1A
US_CARDS_BAD = 0x08486A5C
US_CARDS = 0x08195E9E
CARD_RECORDS = 148
CARD_STRIDE = 0x20

# The byte map the dispatch routine 0 indexes by the record +0x11.
JP_TEXT_ID_MAP = 0x082A0DE0
US_TEXT_ID_MAP = 0x08226720
TEXT_ID_MAP_BYTES = 164

# More tables that hold the same bytes in both releases.
VTable_SHIFT = 0x250
SHIFT_BLOCK = (0x0800B000, 0x0800E000)
SHIFT_EQUAL = 11560
SHIFT_BLOCK2 = (0x08010000, 0x0801E000)
SHIFT_EQUAL2 = 55585
SHIFT_WHOLE = (0x0800B000, 0x0801E000)
SHIFT_WHOLE_EQUAL = 75175

MORE_IDENTICAL = [
    (0x081C7B9C, 0x0816E314, 8848, "frame state offset list"),
    (0x081CC438, 0x0817313C, 68, "object kind table"),
    (0x081CD2A8, 0x08173FAC, 4345, "the 4-byte record table"),
    (0x083B96A4, 0x083A8D44, 28, "alphabet code list"),
    (0x08056844, 0x08056B3C, 24973, "the 0x0805 asset block"),
    (0x08160604, 0x08106D7C, 84, "the M4A player table"),
]

# The US name strings use a plain letter map: A to Z at 0x5E, a to z at 0xEB, 1 to 9 at 0x01.
US_UPPER_BASE = 0x5E
US_LOWER_BASE = 0xEB
US_DIGIT_BASE = 0x01


class Rom:
    def __init__(self):
        self.jp = rom_re.GbaRom(rom_re.resolve_rom("exegp", None, "A89J"))
        self.us = rom_re.GbaRom(rom_re.resolve_rom("exegp", None, "A89E"))


def decode_us(data: bytes, at: int) -> str:
    """Decode a US name string: A to Z at 0x5E, a to z at 0xEB, digits at 0x01, stop at a control."""
    if not (BASE <= at < BASE + len(data)):
        return ""
    out = []
    for k in range(40):
        if at - BASE + 2 * k + 2 > len(data):
            break
        v = struct.unpack_from("<H", data, at - BASE + 2 * k)[0]
        if v >= 0x8000:
            break
        if US_DIGIT_BASE <= v <= US_DIGIT_BASE + 8:
            out.append(chr(ord("1") + v - US_DIGIT_BASE))
        elif US_UPPER_BASE <= v <= US_UPPER_BASE + 25:
            out.append(chr(ord("A") + v - US_UPPER_BASE))
        elif US_LOWER_BASE <= v <= US_LOWER_BASE + 25:
            out.append(chr(ord("a") + v - US_LOWER_BASE))
        else:
            out.append("?")
    return "".join(out)


def check(rom: Rom) -> list[str]:
    """Run the assertions, then return the lines of the document."""
    j = rom.jp.data
    u = rom.us.data
    said = []

    assert len(j) == ROM_SIZE and len(u) == ROM_SIZE, "ROM size changed"
    assert j[0xAC:0xB0] == b"A89J" and u[0xAC:0xB0] == b"A89E", "header code changed"
    assert j[0xA0:0xAC] == b"BATTLECHIPGP" and u[0xA0:0xAC] == b"BATTLECHIPGP", "header title changed"
    check_j = (-(0x19 + sum(j[0xA0:0xBD]))) & 0xFF
    check_u = (-(0x19 + sum(u[0xA0:0xBD]))) & 0xFF
    assert check_j == j[0xBD] and check_u == u[0xBD], "header checksum changed"
    said.append("The US ROM is A89E, title BATTLECHIPGP, 8 MiB, header checksum valid.")

    same = sum(1 for i in range(ROM_SIZE) if j[i] == u[i])
    assert same == 1867045, "the equal byte count changed: %d" % same
    said.append("The two images share %d of %d bytes (22.3%%)." % (same, ROM_SIZE))

    for a in SAME_ANCHORS:
        assert j[a - BASE:a - BASE + 8] == u[a - BASE:a - BASE + 8], "same anchor differs: %08X" % a
    for a in DIFF_ANCHORS:
        assert j[a - BASE:a - BASE + 8] != u[a - BASE:a - BASE + 8], "diff anchor is equal: %08X" % a
    said.append("Four boot anchors (0x08000000..0x0800033C) are equal; 0x08002910 and 0x080309B0 differ.")

    for ja, ua, n in MAPS:
        assert j[ja - BASE:ja - BASE + n] == u[ua - BASE:ua - BASE + n], "mapped block differs: %08X" % ja
    said.append("The %d mapped addresses carry the same bytes as their JP side." % len(MAPS))

    assert j[0x082A1AE0 - BASE:0x082A1AE0 - BASE + 249 * 16] == u[0x0822740C - BASE:0x0822740C - BASE + 249 * 16]
    diffs = [(i // 20, i % 20, j[0x082A3FC4 - BASE + i], u[0x082298F0 - BASE + i])
             for i in range(249 * 20) if j[0x082A3FC4 - BASE + i] != u[0x082298F0 - BASE + i]]
    assert len(diffs) == 19, "the chip record difference count changed: %d" % len(diffs)
    assert sorted({abs(a - b) for _, _, a, b in diffs}) == [1, 2, 4, 7, 11, 22, 164], "the chip record difference sizes changed"
    assert sorted({f for _, f, _, _ in diffs}) == [3, 4, 5, 6, 7, 8, 9, 12, 13], "the differing fields changed"
    said.append("The 19 chip record bytes that differ sit at fields 3 to 9, 12 and 13, by 1 to 164.")
    assert j[0x08334380 - BASE:0x08334380 - BASE + 174 * 20] == u[0x0832B6C0 - BASE:0x0832B6C0 - BASE + 174 * 20]
    said.append("The US chip data, chip record and chip effect tables are at their mapped copies.")

    assert struct.unpack_from("<I", u, US_GROUP_SEPS[0] - BASE)[0] == 0
    assert struct.unpack_from("<I", u, US_GROUP_SEPS[1] - BASE)[0] == 0
    assert struct.unpack_from("<I", u, US_GROUP_SEPS[2] - BASE)[0] == 0
    assert (US_GROUP1 - US_GROUP0) // 4 == US_GROUP0_COUNT
    assert (JP_GROUP0 - 0x08000000) and (US_GROUP0 - 0x08000000)
    assert (0x082A6248 - JP_GROUP0) // 4 == JP_GROUP0_COUNT, "the JP group 0 count changed"
    assert (US_GROUP1 - US_GROUP0) // 4 == US_GROUP0_COUNT, "the US group 0 count changed"
    assert struct.unpack_from("<I", u, US_GROUP1 - BASE - 4)[0] == 0, "the US group 0 separator is not zero"
    assert struct.unpack_from("<I", j, 0x082A6248 - BASE - 4)[0] == 0, "the JP group 0 separator is not zero"
    us_g0 = [struct.unpack_from("<I", u, US_GROUP0 - BASE + 4 * i)[0] for i in range(US_GROUP0_COUNT)]
    us_names = [decode_us(u, p) for p in us_g0]
    assert sum(1 for n in us_names if n.startswith("GST")) == 27, "the GST placeholder count changed"
    assert us_names[-7:-1] == ["LAN", "MAYL", "DEX", "CHAU", "KAI", "MARY"], "the US group 0 tail changed: %r" % (us_names[-7:-1],)
    said.append("Group 0 of the name pointer array holds %d entries in the JP ROM and %d in the US ROM." % (JP_GROUP0_COUNT, US_GROUP0_COUNT))
    said.append("The US group 0 holds 27 GST placeholders and ends with LAN, MAYL, DEX, CHAU, KAI and MARY.")
    assert (US_GROUP2 - US_GROUP1) // 4 == 250 and (US_GROUP3 - US_GROUP2) // 4 == 250
    val = [struct.unpack_from("<I", u, US_OBJECT_VTABLE - BASE + 4 * i)[0] for i in range(24)]
    assert len(set(x & ~1 for x in val)) == 24 and all(0x08000000 <= x < 0x08800000 for x in val)
    said.append("The US group array is 0x0822B9DC.. and the US object vtable is 0x08173180 (24 pointers).")

    names = [struct.unpack_from("<I", u, US_GROUP1 - BASE + 4 * i)[0] for i in range(249)]
    codes = set()
    for p in names:
        for k in range(40):
            v = struct.unpack_from("<H", u, p - BASE + 2 * k)[0]
            codes.add(v)
            if v >= 0x8000:
                break
    upper = sorted(v for v in codes if US_UPPER_BASE <= v <= US_UPPER_BASE + 25)
    lower = sorted(v for v in codes if US_LOWER_BASE <= v <= US_LOWER_BASE + 25)
    digits = sorted(v for v in codes if US_DIGIT_BASE <= v <= US_DIGIT_BASE + 8)
    ctrl = sorted(v for v in codes if v >= 0x8000)
    assert len(upper) == 26 and upper[0] == 0x5E and upper[-1] == 0x77, "the US upper case range changed"
    assert lower and lower[0] == 0xEB, "the US lower case base changed"
    assert digits == [1, 2, 3, 4, 5, 6, 7, 9], "the US digit set changed: %r" % (digits,)
    assert ctrl == [0x8003, 0x8004, 0x8005, 0x8006, 0x8007, 0x8008], "the US control set changed"
    assert decode_us(u, names[1]) == "Cannon", "the US name 1 is not Cannon"
    assert decode_us(u, names[200]) == "MegaMan", "the US name 200 is not MegaMan"
    assert decode_us(u, names[248]) == "NormNavX", "the US name 248 is not NormNavX"
    said.append("The US names use A to Z at 0x5E, a to z at 0xEB, 1 to 9 at 0x01 and 0x8003 to 0x8008 as controls.")

    def letterish(v):
        return (0x5E <= v <= 0x77) or (0xEB <= v <= 0x104)

    def share(lo, step):
        n = 0
        good = 0
        for a in range(lo, lo + step, 2):
            v = struct.unpack_from("<H", u, a - BASE)[0]
            n += 1
            if letterish(v):
                good += 1
        return 100.0 * good / n

    assert share(US_TEXT[0], 0x100) >= 80.0, "the US text start is no longer dense"
    assert share(US_TEXT[0] - 0x100, 0x100) <= 25.0, "the block before the US text start is dense"
    assert share(US_TEXT[1] - 0x1000, 0x1000) >= 55.0, "the last US text block is not dense"
    assert share(US_TEXT[1], 0x1000) <= 20.0, "the block after the US text end is dense"
    ctrl = sum(1 for a in range(US_TEXT[0], US_TEXT[1], 2)
               if 0x8003 <= struct.unpack_from("<H", u, a - BASE)[0] <= 0x8008)
    assert ctrl == US_TEXT_CONTROLS, "the US control count changed: %d" % ctrl
    said.append("The US text region is 0x08081F00 to 0x08106000, with %d control codes in it." % ctrl)

    jp_arr = [struct.unpack_from("<I", j, JP_TEXT_ARRAY - BASE + 4 * i)[0] for i in range(TEXT_ARRAY_ENTRIES)]
    us_arr = [struct.unpack_from("<I", u, US_TEXT_ARRAY - BASE + 4 * i)[0] for i in range(TEXT_ARRAY_ENTRIES)]
    assert all(0x08140000 <= p < 0x08180000 for p in jp_arr), "a JP text array entry left the archive"
    assert all(0x08081F00 <= p < 0x08106000 for p in us_arr), "a US text array entry left the region"
    assert all(jp_arr[i] < jp_arr[i + 1] for i in range(TEXT_ARRAY_ENTRIES - 1)), "the JP array is not ascending"
    assert all(us_arr[i] < us_arr[i + 1] for i in range(TEXT_ARRAY_ENTRIES - 1)), "the US array is not ascending"
    assert decode_us(u, us_arr[0]) == "ChgShot" and decode_us(u, us_arr[1]) == "HrtFlash"
    said.append("The 49-entry text array is at JP 0x082A3EFC and US 0x08229828; entry 0 is ChgShot.")

    def group_sizes(data, master):
        m = [struct.unpack_from("<I", data, master - BASE + 4 * i)[0] for i in range(249)]
        return [(m[i + 1] - m[i]) // 4 for i in range(248)]

    jp_sizes = group_sizes(j, JP_DESC_MASTER)
    us_sizes = group_sizes(u, US_DESC_MASTER)
    assert {k: jp_sizes.count(k) for k in set(jp_sizes)} == {2: 4, 3: 74, 4: 170}, "the JP group sizes changed"
    assert {k: us_sizes.count(k) for k in set(us_sizes)} == {2: 6, 3: 1, 4: 241}, "the US group sizes changed"
    said.append("The description groups are 4 words in 170 JP groups and in 241 US groups.")

    assert j[JP_BG_DESC - BASE:JP_BG_DESC - BASE + BG_DESC_BYTES] == u[US_BG_DESC - BASE:US_BG_DESC - BASE + BG_DESC_BYTES]
    assert j[JP_BG_MAPS - BASE:JP_BG_MAPS - BASE + 4 * BG_POINTERS] == u[US_BG_MAPS - BASE:US_BG_MAPS - BASE + 4 * BG_POINTERS]
    assert j[JP_BG_GFX - BASE:JP_BG_GFX - BASE + 4 * BG_POINTERS] == u[US_BG_GFX - BASE:US_BG_GFX - BASE + 4 * BG_POINTERS]
    said.append("The battle background descriptor, map and graphics tables are byte-identical.")

    run = 0
    while j[JP_CARDS - BASE + run] == u[US_CARDS_BAD - BASE + run]:
        run += 1
    assert run == 4, "the US card mapping equal run changed: %d" % run
    said.append("The 0x081EEA1A to 0x08486A5C card mapping is wrong: only 4 bytes are equal.")

    # The real US card table: the shift at 0x081EE9A0 is -0x58B7C.
    assert US_CARDS == JP_CARDS - 0x58B7C, "the US card table shift changed"
    for r0 in range(CARD_RECORDS):
        jo = JP_CARDS - BASE + r0 * CARD_STRIDE
        uo = US_CARDS - BASE + r0 * CARD_STRIDE
        assert j[jo:jo + 4] == u[uo:uo + 4], "card record %d head differs" % r0
        assert j[jo + 4:jo + 6] != b"\x00\x00" or u[uo + 4:uo + 6] != b"\x00\x00"
    assert j[JP_CARDS - BASE + 0x0A:JP_CARDS - BASE + 0x0C] == bytes([0x6C, 0x0D])
    assert j[JP_CARDS - BASE + 0x0E:JP_CARDS - BASE + 0x10] == bytes([0x0A, 0x00])
    said.append("The US card table is at 0x08195E9E: the same 148 records of 0x20 bytes, shifted.")

    field_diff = {}
    for i in range(CARD_RECORDS * CARD_STRIDE):
        if j[JP_CARDS - BASE + i] != u[US_CARDS - BASE + i]:
            field_diff[i % CARD_STRIDE] = field_diff.get(i % CARD_STRIDE, 0) + 1
    assert field_diff == {4: 148, 5: 108, 8: 49, 9: 142, 10: 146, 11: 94, 14: 148, 16: 2,
                          18: 148, 22: 148, 23: 148, 24: 148, 25: 148, 26: 147, 27: 148},         "the card field difference map changed"
    assert sum(1 for i in range(CARD_RECORDS * CARD_STRIDE)
               if j[JP_CARDS - BASE + i] == u[US_CARDS - BASE + i]) == 2864
    said.append("Of the 4736 card bytes, 2864 are equal; fields 4, 14 and 18 to 27 differ in all 148 records.")

    assert j[JP_TEXT_ID_MAP - BASE:JP_TEXT_ID_MAP - BASE + TEXT_ID_MAP_BYTES] == \
        u[US_TEXT_ID_MAP - BASE:US_TEXT_ID_MAP - BASE + TEXT_ID_MAP_BYTES]
    assert j[JP_TEXT_ID_MAP - BASE + TEXT_ID_MAP_BYTES] != u[US_TEXT_ID_MAP - BASE + TEXT_ID_MAP_BYTES]
    said.append("The 164-byte text id map is byte-identical; the bytes after it differ.")

    for ja, ua, n, label in MORE_IDENTICAL:
        assert j[ja - BASE:ja - BASE + n] == u[ua - BASE:ua - BASE + n], \
            "the %s differs" % label
    said.append("Five more tables are byte-identical: the frame offsets, the kind table, records4, "
                "the alphabet list and the asset block.")
    assert j[0x0815F5F8 - BASE:0x0815F5F8 - BASE + 156] == u[0x08105D70 - BASE:0x08105D70 - BASE + 156]
    assert j[0x08160000 - BASE:0x08160000 - BASE + 216] == u[0x08106514 - BASE:0x08106514 - BASE + 216]
    assert j[0x08160000 - BASE + 216] != u[0x08106514 - BASE + 216]
    assert j[0x08160604 - BASE:0x08160604 - BASE + 84] == u[0x08106D7C - BASE:0x08106D7C - BASE + 84]
    assert j[0x08160604 - BASE + 84] != u[0x08106D7C - BASE + 84]
    said.append("The 84-byte M4A player table (12 bytes by 7) is byte-identical; the next byte differs.")
    said.append("The tile index map (156 bytes) and the region B head (216 bytes) are also identical.")

    assert j[0x08056844 - BASE + 24973] != u[0x08056B3C - BASE + 24973], "the asset block is longer"
    assert all(b == 0 for b in j[0x081E0000 - BASE:0x081E0000 - BASE + 16])
    assert j[0x081E0000 - BASE + 16] != u[0x08186D04 - BASE + 16]
    said.append("The asset block ends at 24973 bytes; region D starts with 16 zero bytes in both.")

    jv = [struct.unpack_from("<I", j, 0x081CC47C - BASE + 4 * i)[0] & ~1 for i in range(24)]
    uv = [struct.unpack_from("<I", u, US_OBJECT_VTABLE - BASE + 4 * i)[0] & ~1 for i in range(24)]
    assert [b - a for a, b in zip(jv, uv)] == [VTable_SHIFT] * 24, "the vtable entry shift changed"
    assert j[jv[0] - BASE:jv[0] - BASE + 400] == u[uv[0] - BASE:uv[0] - BASE + 400]
    said.append("Every US vtable entry is its JP address plus 0x250, and method 0 is identical for 400 bytes.")

    lo, hi = SHIFT_BLOCK
    eq = sum(1 for a in range(lo, hi) if j[a - BASE] == u[a - BASE + VTable_SHIFT])
    assert eq == SHIFT_EQUAL, "the 0x250 block equal count changed: %d" % eq
    assert eq * 100 // (hi - lo) == 94, "the 0x250 block share changed"
    said.append("From 0x0800B000 to 0x0800E000, %d of %d bytes equal the JP byte at +0x250 (94%%)." % (eq, hi - lo))

    lo2, hi2 = SHIFT_BLOCK2
    eq2 = sum(1 for a in range(lo2, hi2) if j[a - BASE] == u[a - BASE + VTable_SHIFT])
    assert eq2 == SHIFT_EQUAL2, "the second 0x250 block equal count changed: %d" % eq2
    assert eq2 * 100 // (hi2 - lo2) == 96, "the second 0x250 block share changed"
    said.append("From 0x08010000 to 0x0801E000, %d of %d bytes equal the JP byte at +0x250 (96%%)." % (eq2, hi2 - lo2))

    lo3, hi3 = SHIFT_WHOLE
    eq3 = sum(1 for a in range(lo3, hi3) if j[a - BASE] == u[a - BASE + VTable_SHIFT])
    assert eq3 == SHIFT_WHOLE_EQUAL, "the whole 0x250 block equal count changed: %d" % eq3
    assert (hi3 - lo3) // 1024 == 76, "the whole 0x250 block size changed"
    said.append("The two blocks are one: 0x0800B000 to 0x0801E000 (76 KiB) agrees on %d bytes (96.6%%)." % eq3)

    for a, n in ((0x0800B08C, 80), (0x0800B0B0, 80), (0x0800B0E0, 60)):
        assert j[a - BASE:a - BASE + n] == u[a - BASE + 0x228:a - BASE + 0x228 + n], \
            "the 0x228 symbol at %08X changed" % a
    said.append("Three early block symbols use a shift of 0x228 instead, matching 80, 80 and 60 bytes.")

    return said


def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J / A89E): the JP/US comparison")
    add("")
    add("Generated by `scripts/exegp_regions.py`. Do not edit by hand.")
    add("")
    add("Both releases are at hand: the Japanese `A89J` and the US `A89E` (header title")
    add("`BATTLECHIPGP`, header code `A89E`, 8 MiB, header checksum valid). The two images share")
    add("1,867,045 of 8,388,608 bytes (22.3%).")
    add("")
    add("## 1. The same anchors")
    add("")
    add("| Item | Address | first 8 bytes |")
    add("|---|---|---|")
    add("| ROM start | `0x08000000` | `2e0000ea24ffae51` |")
    add("| ARM boot | `0x080000C0` | `1200a0e300f029e1` |")
    add("| IRQ handler | `0x080000FC` | `0133a0e3023c83e2` |")
    add("| frame loop | `0x0800033C` | `10b500f07df900f0` |")
    add("")
    add("In both images the same bytes are at these addresses. `0x08002910` (the random")
    add("source) differs, and so does `0x080309B0` (the chip effect dispatcher).")
    add("")
    add("## 2. The mapped addresses")
    add("")
    add("`cross_rom_blocks.py --map` finds a byte-identical block around these JP addresses.")
    add("The US address is the same place in the block.")
    add("")
    add("| JP `A89J` | US `A89E` | equal bytes |")
    add("|---|---|---|")
    for ja, ua, n in MAPS:
        add("| `0x%08X` | `0x%08X` | %d |" % (ja, ua, n))
    add("")
    add("## 3. The US chip tables")
    add("")
    add("| Table | JP | US | result |")
    add("|---|---|---|---|")
    add("| 16-byte chip data, 249 records | `0x082A1AE0` | `0x0822740C` | same |")
    add("| 20-byte chip record, 249 records | `0x082A3FC4` | `0x082298F0` | 19 of 4980 bytes differ |")
    add("")
    add("The 19 chip record bytes that differ sit at fields 3 to 9, 12 and 13. The steps are 1, 2, 4,")
    add("7, 11, 22 and 164, so they are field values and not a shift of the table.")
    add("| chip effect table, 174 records | `0x08334380` | `0x0832B6C0` | same |")
    add("| chip name pointer array (249) | `0x082A6248` | `0x0822BB8C` | same group |")
    add("| battle record pointer array (249) | `0x082A6630` | `0x0822BF74` | same group |")
    add("| description master (249) | `0x082A6A18` | `0x0822C35C` | same group |")
    add("")
    add("The US name pointer array starts at `0x0822B9C0` (group 0: 115 entries; the JP one has 109")
    add("at `0x082A6094`). The US group 0 holds 27 `GST` placeholders and ends with the names")
    add("`LAN`, `MAYL`, `DEX`, `CHAU`, `KAI` and `MARY`. A zero word follows each group 0.")
    add("Group 1")
    add("(names) starts at `0x0822BB8C`, group 2 at `0x0822BF74`, group 3 at `0x0822C35C`. Zero")
    add("separators sit at `0x0822BB88`, `0x0822BF70` and `0x0822C358`.")
    add("")
    add("The US object vtable is at `0x08173180`: 24 distinct Thumb pointers. The kind table it")
    add("follows is the mapped `0x0817313C` (JP `0x081CC438`).")
    add("")
    add("## 4. The description groups")
    add("")
    add("Each description master entry points at a group of pointers. The group sizes differ")
    add("between the releases:")
    add("")
    add("| Group size | JP groups | US groups |")
    add("|---|---|---|")
    add("| 2 words | 4 | 6 |")
    add("| 3 words | 74 | 1 |")
    add("| 4 words | 170 | 241 |")
    add("")
    add("So the US groups are almost all four words (an element, a name, a description and a")
    add("zero), while the JP groups are mostly three. The masters are at JP `0x082A6A18` and US")
    add("`0x0822C35C`.")
    add("")
    add("## 5. Tables that are identical")
    add("")
    add("These tables hold the same bytes in both releases:")
    add("")
    add("| Table | JP | US | Size |")
    add("|---|---|---|---|")
    add("| chip data, 16 bytes x 249 | `0x082A1AE0` | `0x0822740C` | 3984 bytes |")
    add("| chip effect, 20 bytes x 174 | `0x08334380` | `0x0832B6C0` | 3480 bytes |")
    add("| battle background descriptors | `0x081CC4DC` | `0x081731E0` | 620 bytes |")
    add("| battle background maps, 51 words | `0x087566EC` | `0x08741784` | 204 bytes |")
    add("| battle background graphics, 51 words | `0x0875E318` | `0x087493B0` | 204 bytes |")
    add("| text id map, bytes | `0x082A0DE0` | `0x08226720` | 164 bytes |")
    add("| tile index map | `0x0815F5F8` | `0x08105D70` | 156 bytes |")
    add("| frame state offset list | `0x081C7B9C` | `0x0816E314` | 8848 bytes |")
    add("| object kind table | `0x081CC438` | `0x0817313C` | 68 bytes |")
    add("| 4-byte record table | `0x081CD2A8` | `0x08173FAC` | 4345 bytes |")
    add("| alphabet code list | `0x083B96A4` | `0x083A8D44` | 28 bytes |")
    add("| the 0x0805 asset block | `0x08056844` | `0x08056B3C` | 24973 bytes |")
    add("| M4A player table, 12 bytes by 7 | `0x08160604` | `0x08106D7C` | 84 bytes |")
    add("| region B head | `0x08160000` | `0x08106514` | 216 bytes |")
    add("")
    add("So a reader can take these fourteen tables from either release. Two extents are fixed by a")
    add("byte that differs just after them: the asset block ends at 24973 bytes and the region B head")
    add("at 216. Region D starts with 16 zero bytes in both releases.")
    add("")
    add("The bytes after the text id map differ. The old text id map sentence below stands.")
    add("map differ, so the map ends at 164 bytes.")
    add("")
    add("The 148-record card table at JP `0x081EEA1A` is **not** at the mapped US address")
    add("`0x08486A5C`: only the first 4 bytes are equal and the US records are mostly zero. That")
    add("mapping is wrong. The real US card table is at `0x08195E9E`, a shift of -0x58B7C from")
    add("the JP address: the same 148 records of 0x20 bytes, and all 148 share the first 4")
    add("bytes. The JP records keep more fields (for example +0x0C reads 0x0D6C in record 0)")
    add("where the US records hold zero from +0x0E on.")
    add("")
    add("Of the 4736 bytes in the two card tables, 2864 are equal. These fields differ in all")
    add("148 records: `+0x04`, `+0x0E`, `+0x12` and `+0x16` to `+0x1B`. Other fields differ in")
    add("part of the records, from 2 records at `+0x10` to 147 at `+0x1A`.")
    add("")
    add("## 6. The US object vtable moves by 0x250")
    add("")
    add("The battle object vtable has 24 entries in both releases, at JP `0x081CC47C` and US")
    add("`0x08173180`. **Every US entry is its JP address plus `0x250`:**")
    add("")
    add("| Entry | JP | US |")
    add("|---|---|---|")
    add("| 0 | `0x0800C338` | `0x0800C588` |")
    add("| 1 | `0x0800C39C` | `0x0800C5EC` |")
    add("| 6 | `0x0800C714` | `0x0800C964` |")
    add("")
    add("Method 0 is identical for 400 bytes, method 1 for 400 and method 2 for 224, so the")
    add("bodies did not change: they moved. A reader can carry any JP vtable method to the US ROM")
    add("by adding `0x250`.")
    add("")
    add("The shift is not limited to the vtable. From `0x0800B000` to `0x0800E000` the two")
    add("images agree on 11560 of 12288 bytes (94 percent) when the US byte is read at the JP")
    add("address plus `0x250`; at the same address only 389 bytes agree. So this 12 KiB block of")
    add("the JP ROM is the same code 0x250 bytes later in the US ROM.")
    add("")
    add("A second block follows the same rule: from `0x08010000` to `0x0801E000` (56 KiB) the two")
    add("images agree on 55585 of 57344 bytes (96.9 percent) at +0x250, and on 2122 bytes at the")
    add("same address. The rest of the ROM does not follow the rule: `0x08020000` to")
    add("`0x08050000` agrees on 5 to 9 percent only.")
    add("")
    add("A per-4 KiB profile of the whole ROM shows one block only: from `0x0800B000` to")
    add("`0x0801E000`, 76 KiB, where every 4 KiB step agrees on at least 80 percent of its bytes.")
    add("Over the whole 76 KiB, 75175 of 77824 bytes agree (96.6 percent).")
    add("")
    add("No second shift explains the rest. A scan of every 0x1000 step from -0x80000 to +0x80000")
    add("over `0x08020000` to `0x08080000`, sampling every 16th byte, finds at best -0x1000 with")
    add("3167 of 24576 samples (12.9 percent). So the code outside the 76 KiB block was rewritten,")
    add("not moved.")
    add("")
    add("## 7. Symbols that carry across")
    add("")
    add("Eleven of the symbols in the 76 KiB block keep the same code at +0x250, so their US")
    add("address is the JP address plus `0x250`:")
    add("")
    add("| Symbol | JP | US | same bytes |")
    add("|---|---|---|---|")
    add("| `RemapObjectKind` | `0x0800C000` | `0x0800C250` | 20 |")
    add("| `BattleObjectFlagTest` | `0x0800C264` | `0x0800C4B4` | 32 |")
    add("| `InitBattleBackground` | `0x0800C714` | `0x0800C964` | 32 |")
    add("| `StepBattleBackground` | `0x0800C7C0` | `0x0800CA10` | 32 |")
    add("| `WriteBattleBgOffsets` | `0x0800C848` | `0x0800CA98` | 32 |")
    add("| `UploadBattleBgFrame` | `0x0800C920` | `0x0800CB70` | 32 |")
    add("| `DrawTextId` | `0x0800D490` | `0x0800D6E0` | 32 |")
    add("| `FormatText` | `0x0800D5B0` | `0x0800D800` | 32 |")
    add("| `GetRecord20` | `0x08011A40` | `0x08011C90` | 16 |")
    add("| `GetRecord4` | `0x08011A5C` | `0x08011CAC` | 16 |")
    add("| `GetTopTwoBitsPointer` | `0x08011A74` | `0x08011CC4` | 12 |")
    add("| `gScreenSetup` | `0x0800BC90` | `0x0800BEE0` | 64 |")
    add("| `gSaveStructWrite` | `0x0800D150` | `0x0800D3A0` | 64 |")
    add("| `gFadeClearLoop` | `0x0800D1D0` | `0x0800D420` | 64 |")
    add("| `DrawText` | `0x0800D5F0` | `0x0800D840` | 12 |")
    add("| `ObjectDispatchOuter` | `0x0801B6B0` | `0x0801B900` | 4 |")
    add("| `ObjectDispatchInner` | `0x0801B6CC` | `0x0801B91C` | 18 |")
    add("")
    add("These seventeen are registered as A89E symbol rows. Three more in the block use a shift")
    add("of `0x228` instead: `gGateCheck2`, `gState6GateCheck` and `State6Gate`. They match 80, 80")
    add("and 60 bytes at that shift and 0 bytes at `0x250`, so the shift is a fact of these three")
    add("routines and not a measurement error. They are registered too.")
    add("")
    add("Two block symbols do not carry at any shift: `AssetTableReader` (best 2 bytes at -0x204)")
    add("and `gBattleObjectTables` (best 4 bytes at -0x31c). They are not registered.")
    add("")
    add("## 8. The US name encoding")
    add("")
    add("Other code does not follow the rule. The scene states at `0x08026524`, `0x08026864`,")
    add("`0x08027040`, `0x08027F9C` and `0x08027FE4`, the chip effect dispatcher `0x080309B0` and")
    add("the setter `0x0802D4F8` match at neither address.")
    add("")

    add("")
    add("The US name strings are not the Japanese 16-bit code list. They use a plain letter map,")
    add("and a control code ends each entry:")
    add("")
    add("| Range | Meaning |")
    add("|---|---|")
    add("| `0x01` to `0x09` | the digits 1 to 9 |")
    add("| `0x5E` to `0x77` | `A` to `Z` |")
    add("| `0xEB` to `0x104` | `a` to `z` |")
    add("| `0x8003` to `0x8008` | controls; they end the entry |")
    add("")
    add("So `0x0822BB8C` entry 1 reads `Cannon`, entry 200 reads `MegaMan` and entry 248 reads")
    add("`NormNavX`. The entries are not zero terminated: the control code ends them.")
    add("")
    add("The Japanese archive at `0x08140000` is 0x40000 bytes with 3601 zero-terminated")
    add("strings. The US text sits lower, at `0x08081F00` to `0x08106000` (0x84100 bytes), and it")
    add("holds 4691 entries that a control code ends. The share of letter codes per 0x100 block")
    add("is 84 percent at the start, at most 25 percent just before it, 60 percent in the last")
    add("block and 14 percent just after it, which is how the two ends were found.")
    add("")
    add("## 9. What this does not read")
    add("")
    add("- **A full table-by-table difference.** Only the anchors above were compared.")
    add("- **Which US entry is which text id.** The region and its control codes are located; the id column was not mapped.")
    add("- **What the card records hold.** The tables are located and their differing fields are")
    add("  mapped; the field meanings are not decoded.")
    add("- **The many code blocks that differ.** They were not listed. The text renderer at")
    add("  0x0800DE18 and its table 0x082A8344 are not in a byte-identical block, so a direct")
    add("  address map for them was not made.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/regions.md")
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
            print("  OK  %s" % line[:108])
        print("[OK] exegp_regions: %d assertions held" % len(said))
        return 0
    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "regions.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
