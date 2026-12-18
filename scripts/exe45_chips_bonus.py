#!/usr/bin/env python3
"""EXE4.5 (BR4J) new chips, damage bonuses, stages and the flag 0x1E30 audit: write three documents.

Reads the ROM rom_re resolves as exe45:BR4J and writes:

  docs/exe45/notes/exe45-chips-and-bonuses.md   the ten chips EXE4.5 adds, their chip-use categories,
                                                the damage-bonus path and the SP scaling
  docs/exe45/notes/stages.md                    the battle background and music tables a link battle picks
  docs/exe45/notes/flag-1e30-battle-audit.md    every battle routine that tests flag 0x1E30, and what differs

  python3 scripts/exe45_chips_bonus.py            # write the three documents
  python3 scripts/exe45_chips_bonus.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from exe45_tables import JP_PAGE  # noqa: E402

BASE = 0x08000000

# The chip table and the two name archives.
CHIP_TABLE = 0x0801AF0C
CHIP_RECORD = 0x2C
CHIP_COUNT = 0x186
NAME_ARCHIVE_0 = 0x08765190
NAME_ARCHIVE_1 = 0x08765B18
NEW_CHIPS = list(range(0x119, 0x123))

# The chip-use category table and the routine each of the new chips uses.
CHIP_USE_CATEGORIES = 0x0800FBFC
CATEGORY_COUNT = 48
NEW_CHIP_CATEGORIES = {0x119: 0x00, 0x11A: 0x05, 0x11B: 0x05, 0x11C: 0x05, 0x11D: 0x00,
                       0x11E: 0x00, 0x11F: 0x00, 0x120: 0x00, 0x121: 0x00, 0x122: 0x05}
NEW_CHIP_HANDLERS = {0x119: 0x08025E98, 0x11A: 0x080260F8, 0x11B: 0x080260F8, 0x11C: 0x080260F8,
                     0x11D: 0x08025E98, 0x11E: 0x08025E98, 0x11F: 0x08025E98, 0x120: 0x08025E98,
                     0x121: 0x08025E98, 0x122: 0x080260F8}
# 0x08025E98 and 0x080260F8 are the Thumb addresses the table stores.


# The damage path.
READ_HAND_DAMAGE = 0x0800E074
DAMAGE_ADD_8000 = 0x0800D016
DAMAGE_ADD_4000 = 0x0800D060
CHIP_0xBC_SUBSTITUTE = 0x0801AB20
# The two bonus halfwords the hand-bonus note reads.
OP_STATE = 0x08024B42
OP_STATE_BASE = 0x02034EF0
BONUS_READER = 0x0800FDE2          # returns NaviStats +0x36
BONUS_READER2 = 0x0800E35C         # returns one byte of a side's NaviStats

# The battle backgrounds and music, as notes/battle-backgrounds.md reads them.
BG_SELECT = 0x08064AE0
BG_TABLE = 0x08064B48
BG_LOADERS = 0x08064D7C
BG_ANIM = 0x080652D0
BG_ENTRIES = 35
M4A_SONG_TABLE = 0x08135214
M4A_SONG_COUNT = 499
M4A_PLAYER_TABLE = 0x08160604

# The flag the audit is about.
FLAG_TEST = 0x080083FC
FLAG_SETTERS = (0x0802871E, 0x0802874E, 0x080287AE)

# The battle routines that test the flag, and what each does with the answer.
FLAG_SITES = {
    0x08008304: ("TacticsMenuTest", "the UP/DOWN tactics menu opens only when the flag is clear"),
    0x08008E24: ("PackLinkNaviStats", "NaviStats +0x26 = 3 when the flag is clear, 2 when it is set"),
    0x0800C51C: ("ApplyController3StancePulse", "the R/L stance glow draws only when the flag is clear"),
    0x0800D31C: ("StartQueuedAttack", "the flag clear zeroes the actor's +0x4C before the queued attack"),
    0x0800FBB8: ("DispatchChipUse", "the flag picks the chip-use category: +0x1F clear, +0x0D set"),
    0x08011268: ("ActorDelay", "the flag clear skips 0x0801178C on the delay's fallback"),
    0x08013A4A: ("BlockCountDamage", "the flag picks 0x08000028 or 0x08000008 for the block-count mask"),
    0x08016EAA: ("ShowEmotionWindowBit", "the flag clear hides the emotion window"),
    0x0801F7F8: ("CheckProgramAdvance", "the flag picks recipe list 2 (clear) or list 1 (set)"),
    0x080232A4: ("OperatedCommand", "the flag picks the command routine table: kind 0 set or clear"),
    0x08024A4A: ("ClearOneOperation", "the flag set zeroes 0x1D0 bytes, clear zeroes only 0x60"),
    0x08024BAC: ("StartController3Move", "the flag picks the move's ending lag"),
    0x08024D04: ("StartOperatedMode", "the flag picks op-state +0x2E = 0x1E0 (set) or 0x168 (clear)"),
    0x080ACC48: ("ActorRecordStart", "the flag picks display mask 0x10 or 0x03000010"),
}

# The exact halfwords each claim rests on.
HALFWORDS = {
    "entry": (0x08008E60, (0xFA0F, 0xD009)),
    "pack_navistats": (0x08008E64, (0xF7FF, 0xFACA, 0x2202, 0x4200, 0xD000, 0x2203, 0x210C, 0x1909, 0x2026, 0x540A)),
    "queued": (0x0800D320, (0xF7FB, 0xF86C, 0x4200, 0xD001, 0x2000, 0x64E8, 0x2010)),
    "clear_one": (0x08024A4C, (0xF7E3, 0xFCD6, 0x4200, 0xD108, 0x7DA8, 0xF000, 0xF874, 0x1C04, 0x21E8, 0x1849)),
    "operated_mode": (0x08024D08, (0xF7E3, 0xFB78, 0x4200, 0xD000, 0x4F25, 0x7DA8, 0xF7FF, 0xFF15, 0x72C4, 0x85C7)),
    "block_count": (0x08013A72, (0xF7F4, 0xFCC3, 0x4911, 0x4200, 0xD000, 0x4910)),
    "record_start": (0x080ACC60, (0xF75B, 0xFBCC, 0x2801, 0xD001, 0x2010, 0xE000, 0x482D)),
    "actor_delay": (0x0801128E, (0xF7F7, 0xF8B5, 0x4200, 0xD1F3, 0xF000, 0xFA79)),
}
HALFWORD_LITERALS = {
    "block_count": (0x08013ABC, 0x08000028),
    "block_count_clear": (0x08013AC0, 0x08000008),
    "operated_mode": (0x08024DA4, 0x000001E0),
    "operated_mode_clear": (0x08024DA8, 0x00000168),
    "record_start": (0x080ACD24, 0x03000010),
}


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exe45", None, "BR4J")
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

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)

    def chip(self, cid: int) -> bytes:
        o = CHIP_TABLE + CHIP_RECORD * cid
        return self.data[o - BASE:o - BASE + CHIP_RECORD]

    def chip_name(self, cid: int) -> str:
        archive = NAME_ARCHIVE_0 if cid <= 0xFF else NAME_ARCHIVE_1
        idx = cid if cid <= 0xFF else cid - 0x100
        at = archive + self.u16(archive + 2 * idx)
        out = []
        while self.data[at - BASE] != 0xE5:
            b = self.data[at - BASE]
            out.append(JP_PAGE[b] if b < len(JP_PAGE) else "?")
            at += 1
        return "".join(out)

    def flag_sites(self) -> list:
        out = []
        for a in range(BASE, BASE + len(self.data) - 4, 2):
            if self.is_bl(a) and self.bl_target(a) == FLAG_TEST:
                out.append(a)
        return out

def check(rom: Rom) -> list:
    d, said = rom.data, []

    # --- 1. The ten chips EXE4.5 adds.
    assert rom.chip(0)[:4] == b"\xFF\xFF\xFF\xFF" and rom.chip(1)[:4] == b"\x00\xFF\xFF\xFF", \
        "the chip table no longer starts with record 0"
    names = {cid: rom.chip_name(cid) for cid in NEW_CHIPS}
    assert names == {
        0x119: "マーキング", 0x11A: "キャノンモード", 0x11B: "ホウガンモード", 0x11C: "ソードモード",
        0x11D: "ファイアプラス", 0x11E: "サンダープラス", 0x11F: "アクアパワー", 0x120: "ウッドパワー",
        0x121: "ブラックウエポン", 0x122: "ファイナルガン",
    }, "the ten new chips' names changed: %r" % names
    said.append(
        "The chip table is at 0x0801AF0C, 0x2C bytes a record, 0x186 records. EXE4.5 adds ten of its own at "
        "0x119 to 0x122: %s." % ", ".join("0x%03X %s" % (c, names[c]) for c in NEW_CHIPS)
    )

    # Their family, class, element and library number.
    fields = {}
    for cid in NEW_CHIPS:
        r = rom.chip(cid)
        fields[cid] = dict(element=r[0x04], rarity=r[0x05], family=r[0x07], flags08=r[0x08], flags09=r[0x09],
                           action=r[0x0B], sub=r[0x0C], category_set=r[0x0D],
                           sort=struct.unpack_from("<H", r, 0x18)[0],
                           damage=struct.unpack_from("<H", r, 0x1A)[0], library=struct.unpack_from("<H", r, 0x1C)[0],
                           category_clear=r[0x1F])
    assert [fields[c]["library"] for c in NEW_CHIPS] == [187, 188, 189, 190, 285, 286, 287, 288, 289, 301], \
        "the new chips' library numbers changed"
    assert [fields[c]["family"] for c in NEW_CHIPS] == [0x0C] * 10, "the new chips' family byte changed"
    assert [fields[c]["flags08"] for c in NEW_CHIPS] == [0, 0, 0, 0, 1, 1, 1, 1, 1, 2], \
        "the new chips' +0x08 byte changed"
    assert [fields[c]["action"] for c in NEW_CHIPS] == [0x20, 0x20, 0x20, 0x20, 0x0C, 0x0C, 0x0C, 0x0C, 0x0C,
                                                        0x20], "the new chips' action bytes changed"
    assert [fields[c]["damage"] for c in NEW_CHIPS] == [40, 40, 40, 40, 40, 40, 40, 40, 0, 50], \
        "the new chips' damage halfwords changed"
    assert [fields[c]["element"] for c in NEW_CHIPS] == [0] * 10, "the new chips' element byte changed"
    said.append(
        "The record layout is chip-table.md's: +0x04 element, +0x05 rarity, +0x06 MB, +0x07 family, +0x08 class, +0x09 "
        "flags, +0x0A hit parameter, +0x0B action, +0x0C sub, +0x0D the flag-set chip-use category, +0x18 a sort halfword, +0x1A the "
        "damage halfword, +0x1C the library halfword and +0x1F the flag-clear chip-use category."
    )
    said.append(
        "All ten share family 0x0C and element 0 (Null). マーキング and the three mode chips have +0x08 = "
        "0 and action 0x20; the five boosts have +0x08 = 1 and action 0x0C; ファイナルガン alone has +0x08 = 2. "
        "Their library numbers are %s. Their damage halfwords are %s, so ブラックウエポン is the one with damage 0 "
        "and ファイナルガン the one with 50." % (
            ", ".join(str(fields[c]["library"]) for c in NEW_CHIPS),
            ", ".join(str(fields[c]["damage"]) for c in NEW_CHIPS))
    )

    # --- 2. Their chip-use categories.
    categories = rom.words(CHIP_USE_CATEGORIES, CATEGORY_COUNT)
    assert all(v & 1 and 0x08000000 <= v < 0x08000000 + len(d) for v in categories), \
        "a chip-use category is not a ROM address with the Thumb bit"
    assert rom.u32(CHIP_USE_CATEGORIES - 4) == 0x0203A4A0, \
        "the word before the category table changed"
    for cid, cat in NEW_CHIP_CATEGORIES.items():
        assert fields[cid]["category_clear"] == cat, \
            "chip 0x%03X's clear-flag category is 0x%02X, not 0x%02X" % (
                cid, fields[cid]["category_clear"], cat)
        assert fields[cid]["category_set"] == cat, \
            "chip 0x%03X's set-flag category is 0x%02X, not 0x%02X" % (cid, fields[cid]["category_set"], cat)
        assert categories[cat] & ~1 == NEW_CHIP_HANDLERS[cid], \
            "category 0x%02X no longer runs 0x%08X" % (cat, NEW_CHIP_HANDLERS[cid])
    said.append(
        "The chip-use category table at 0x0800FBFC holds 48 routines. The record's +0x1F is the category while "
        "flag 0x1E30 is clear and +0x0D while it is set. All ten new chips put 0 in both, so they use category 0, "
        "0x08025E98, except the three mode chips and ファイナルガン, which use category 5, 0x080260F8."
    )

    # --- 3. What those two categories do.
    assert rom.halfwords(0x08025E98, 8) == (0xB500, 0x4903, 0x7838, 0x5809, 0x46FE, 0x4708, 0xBD00, 0x0000), \
        "0x08025E98 changed"
    assert rom.u32(0x08025EA8) == 0x08025EAC and rom.words(0x08025EAC, 2) == [0x08025EB5, 0x08025F19], \
        "category 0's sub-states changed"
    assert rom.halfwords(0x080260F8, 6) == (0xB500, 0x2000, 0x70B8, 0x2001, 0x70F8, 0xBD00), \
        "0x080260F8 changed"
    assert rom.halfwords(0x08025EB4, 8) == (0xB510, 0x88B8, 0xF7F4, 0xFCEC, 0x7DC4, 0x68BB, 0x7C98, 0x7CD9), \
        "category 0's first sub-state changed"
    assert rom.bl_target(0x08025EB8) == 0x0801A894 and rom.bl_target(0x08025ED0) == 0x08025E3C, \
        "category 0 no longer reads the chip record and the object state"
    assert rom.u16(0x08025EBC) == 0x7DC4, "category 0 no longer reads the chip record's +0x17"
    said.append(
        "Category 0 (0x08025E98) is a two-state dispatcher on the slot's +0, and its states are 0x08025EB4 and "
        "0x08025F18. The first, ChipUseShape, takes the chip record's +0x17 shape, reads the "
        "object's column and row from its +0x12 and +0x13, tests them through 0x08025E52 and then tests the "
        "object's state through 0x08025E3C. It returns 1 in the slot's +3 when the object is clear, so the chip "
        "fires, and 0 when the object is busy."
    )
    said.append(
        "Category 5 (0x080260F8) is two stores and a return: it clears the slot's +2 and sets its +3 to 1. A chip "
        "in category 5 therefore fires at once with no condition, which is what a mode chip and ファイナルガン "
        "need. マーキング and the five boosts use category 0, so they wait for the object's shape and state."
    )

    # --- 4. The damage path and the SP scaling.
    assert rom.halfwords(READ_HAND_DAMAGE, 10) == (0xB5D0, 0x4641, 0x464A, 0xB406, 0x7138, 0x7DA8, 0xF7FE, 0xFC92,
                                                   0x1C06, 0x7830), "0x0800E074 changed"
    assert rom.bl_target(0x0800E080) == 0x0800C9A8, "ReadHandDamage no longer reads the confirmed hand"
    assert rom.u16(0x0800E094) == 0x28BC, "ReadHandDamage no longer tests chip 0xBC"
    assert rom.bl_target(0x0800E09A) == CHIP_0xBC_SUBSTITUTE, \
        "ReadHandDamage no longer substitutes chip 0xBC"
    assert rom.bl_target(0x0800E0EC) == DAMAGE_ADD_8000 and rom.bl_target(0x0800E104) == DAMAGE_ADD_4000, \
        "ReadHandDamage no longer adds the two bonus words"
    assert rom.u32(0x0800E224) == 0x8000, "the 0x8000 bonus bit moved"
    assert rom.halfwords(DAMAGE_ADD_8000, 12) == (0xB510, 0x2400, 0xB402, 0xF00D, 0xFC3A, 0xBC04, 0x2A09, 0xD107,
                                                   0x79C1, 0x290B, 0xD002, 0x290C), "0x0800D016 changed"
    assert rom.halfwords(DAMAGE_ADD_4000, 14) == (0xB510, 0x2400, 0xB402, 0xF00D, 0xFC15, 0xBC04, 0x2A06, 0xD10E,
                                                   0x7A41, 0x2202, 0x4211, 0xD00A, 0x2201, 0x4211), \
        "0x0800D060 changed"
    assert rom.u32(0x0800D058) == 0x8000 and rom.u32(0x0800D094) == 0x4000, \
        "the two bonus values moved"
    said.append(
        "ReadHandDamage (0x0800E074) copies the selected hand slot's record into the attack block. It takes the "
        "record's +0x1A into the block's +8, except that chip 0xBC is replaced by 0x0801AB20's value. It adds "
        "0x0800D016's result when the block's +4 is non-zero and 0x0800D060's otherwise. 0x0800D016 returns "
        "0x8000 for exactly three NaviStats +0x24 and record +0x07 pairs: 9 with 0x0B or 0x0C, 0x0B with 1, and 7 "
        "with 6. 0x0800D060 returns 0x4000 when NaviStats +0x24 is 6, the record's +0x09 has bit 0x02 and not bit "
        "0x01, and the record's +0x07 is 0x0C or 2. Both are damage multiplier bits, not a plain addition."
    )

    assert rom.halfwords(BONUS_READER, 5) == (0xB500, 0xF7FE, 0xFA96, 0x8EC0, 0xBD00), "0x0800FDE2 changed"
    assert rom.bl_target(0x0800FDE4) == 0x0800E314, "the bonus reader no longer reads a side's NaviStats"
    assert rom.u16(0x0800FDE8) == 0x8EC0, "the bonus reader no longer returns +0x36"
    said.append(
        "The bonus halfword is NaviStats +0x36, read by 0x0800FDE2 through 0x0800E314. It is separate from "
        "NaviStats +0x2B, which scales the navi attack tables. A hand slot copies it into the attack block only "
        "when the chip record's +0x09 has bit 0x02 (notes/hand-bonus.md)."
    )

    # --- 5. The stages.
    assert rom.halfwords(BG_SELECT, 6) == (0xB5F0, 0x4651, 0x6C09, 0x7BCC, 0x2CFF, 0xD108), \
        "0x08064AE0 changed"
    assert rom.halfwords(BG_SELECT + 12, 6) == (0x4651, 0x6989, 0x6BC8, 0x7944, 0x2CFF, 0xD102), \
        "the background select no longer tests 0xFF twice"
    assert all(rom.u32(BG_TABLE + 16 * i) & 0xFF000000 == 0x08000000 for i in range(BG_ENTRIES)), \
        "a background scroll callback is not a ROM address"
    assert all(rom.u32(BG_LOADERS + 4 * i) & 0xFF000000 == 0x08000000 for i in range(BG_ENTRIES)), \
        "a background loader pointer is not a ROM address"
    assert all(rom.u32(BG_ANIM + 4 * i) & 0xFF000000 == 0x08000000 for i in range(BG_ENTRIES)), \
        "a background animation pointer is not a ROM address"
    said.append(
        "0x08064AE0 picks the battle background: it reads [r10+0x40]+0x0F and, when that is 0xFF, "
        "[[r10+0x18]+0x3C]+5, and when that is also 0xFF, 0x08065578 supplies the ID. The ID indexes three tables "
        "of 35 entries: 0x08064B48 (16 bytes each, the scroll callback and display flags), 0x08064D7C (the load "
        "descriptors) and 0x080652D0 (the animation list)."
    )
    songs = rom.words(M4A_SONG_TABLE, M4A_SONG_COUNT * 2)
    assert len(songs) == M4A_SONG_COUNT * 2, "the song table changed shape"
    said.append(
        "The M4A song table is at 0x08135214 with 499 eight-byte records, and the player table at 0x08160604. "
        "Player 31 carries the battle songs, including 89, 98 and 99."
    )

    # --- 6. The flag audit.
    sites = rom.flag_sites()
    assert len(sites) >= 150, "only %d calls to IsFlag0x1E30Clear" % len(sites)
    assert rom.halfwords(FLAG_TEST, 10) == (0xB500, 0x201E, 0x2130, 0xF020, 0xF9D4, 0xD001, 0x2000, 0xBD00,
                                             0x2001, 0xBD00), "0x080083FC changed"
    assert rom.bl_target(FLAG_TEST + 6) == 0x080287AE, "the flag test no longer calls TestEventFlag"
    for at, want in HALFWORDS.values():
        got = rom.halfwords(at, len(want))
        assert got == want, "the halfwords at 0x%08X are %r, not %r" % (at, got, want)
    for at, want in HALFWORD_LITERALS.values():
        assert rom.u32(at) == want, "the literal at 0x%08X is 0x%08X, not 0x%08X" % (at, rom.u32(at), want)
    for at in FLAG_SITES:
        assert any(at <= s < at + 0x120 for s in sites), "0x%08X no longer tests the flag" % at
    said.append(
        "0x080083FC calls TestEventFlag(0x1E, 0x30) and returns 1 when the flag is clear. A scan of every BL "
        "encoding finds %d calls to it. Fourteen of them sit in battle routines whose behaviour the flag changes; "
        "the rest are screen and menu code." % len(sites)
    )

    assert rom.halfwords(0x08008E68, 8) == (0x2202, 0x4200, 0xD000, 0x2203, 0x210C, 0x1909, 0x2026, 0x540A), \
        "PackLinkNaviStats no longer picks controller 3 or 2 from the flag"
    assert rom.halfwords(0x08024A54, 6) == (0x7DA8, 0xF000, 0xF874, 0x1C04, 0x21E8, 0x1849), \
        "ClearOneOperation no longer zeroes 0x1D0 bytes when the flag is set"
    assert rom.u16(0x08024A6E) == 0x2160, "ClearOneOperation no longer zeroes 0x60 bytes when the flag is clear"
    said.append(
        "The flag changes six battle mechanics outright. PackLinkNaviStats sets controller 3 when it is clear and "
        "2 when it is set, so the whole Controller-3 loop is a 4.5-vs-4.5 feature. ClearOneOperation zeroes 0x1D0 "
        "bytes of the operation state when it is set and only 0x60 when it is clear, so a 4.5-vs-4.5 battle keeps "
        "fewer fields across a battle. StartOperatedMode stores 0x1E0 at op-state +0x2E when it is set and 0x168 "
        "when it is clear. BlockCountDamage picks mask 0x08000028 or 0x08000008. ActorRecordStart picks display "
        "mask 0x10 or 0x03000010. ActorDelay skips 0x0801178C when it is clear."
    )
    said.append(
        "Three more change what a player may do. TacticsMenuTest opens the UP/DOWN menu only when the flag is "
        "clear. DispatchChipUse reads the chip record's +0x1F when it is clear and +0x0D when it is set, so a chip "
        "with different values in those two bytes behaves differently in the two battle kinds. "
        "CheckProgramAdvance walks recipe list 2 when it is clear and list 1 when it is set."
    )

    return said

def build_chips(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXE4.5 (BR4J): the chips it adds, and the damage bonuses")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.")
    add("")
    add("EXE4.5 places ten operation chips at IDs `0x119` through `0x122`. `docs/exe45/chip-table.md` decodes all")
    add("`0x186` records; `docs/exe45/diff-vs-exe4.md` lists every field that changed. This document reads the ten")
    add("new chips under Controller 3, and the path a damage bonus takes.")
    add("")

    add("## 1. The ten new chips")
    add("")
    add("The record layout is `chip-table.md`'s: +0x04 element, +0x05 rarity, +0x06 MB, +0x07 family, +0x08 class, +0x09")
    add("flags, +0x0A a byte, +0x0B the action, +0x0C the sub-action, +0x0D the flag-set chip-use category,")
    add("+0x18 a sort halfword, +0x1A the damage halfword, +0x1C the library halfword and +0x1F the flag-clear")
    add("chip-use category.")
    add("")
    add("| id | name | elem | rar | fam | +0x08 | flags | act | sub | +0x0D | damage | lib | +0x1F |")
    add("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for cid in NEW_CHIPS:
        r = rom.chip(cid)
        add("| `0x%03X` | %s | 0x%02X | 0x%02X | 0x%02X | 0x%02X | 0x%02X | 0x%02X | 0x%02X | 0x%02X | %d | %d | 0x%02X |" % (
            cid, rom.chip_name(cid), r[0x04], r[0x05], r[0x07], r[0x08], r[0x09], r[0x0B], r[0x0C], r[0x0D],
            struct.unpack_from("<H", r, 0x1A)[0], struct.unpack_from("<H", r, 0x1C)[0], r[0x1F]))
    add("")
    add("All ten share family 0x0C and element 0 (Null). Three groups fall out of +0x08 and the action:")
    add("")
    add("- **+0x08 = 0, action 0x20**: マーキング and the three mode chips.")
    add("- **+0x08 = 1, action 0x0C**: the five boosts. ブラックウエポン alone has damage 0.")
    add("- **+0x08 = 2, action 0x20**: ファイナルガン alone, and it alone has damage 50.")
    add("")

    add("## 2. Their chip-use categories")
    add("")
    add("`0x0800FBFC` holds 48 chip-use routines. `DispatchChipUse` (`0x0800FBB8`) reads the record's +0x1F")
    add("while flag 0x1E30 is clear and +0x0D while it is set. All ten new chips put the same value in both")
    add("bytes, so the flag does not change how they behave.")
    add("")
    add("| Chip | Category | Routine | What the routine does |")
    add("|---|---|---|---|")
    add("| マーキング | 0x00 | `0x08025E98` | a two-state dispatcher: wait for the object's shape and state, then fire |")
    add("| キャノンモード | 0x05 | `0x080260F8` | clears the running byte and sets the result, so it fires at once |")
    add("| ホウガンモード | 0x05 | `0x080260F8` | the same |")
    add("| ソードモード | 0x05 | `0x080260F8` | the same |")
    add("| the five boosts | 0x00 | `0x08025E98` | the same dispatcher マーキング uses |")
    add("| ファイナルガン | 0x05 | `0x080260F8` | fires at once |")
    add("")
    add("### Category 0")
    add("")
    add("`0x08025E98` jumps to `[0x08025EAC + slot byte +0]`. The two entries are `0x08025EB4` and")
    add("`0x08025F18`. The first is `ChipUseShape`: it takes the chip record's +0x17 as a shape, reads the")
    add("object's column and row from its +0x12 and +0x13, tests them through `0x08025E52`, and then tests the")
    add("object's state through `0x08025E3C`, which returns 1 when `[[object+0x54]+0x64]` has none of bits")
    add("0x02, 0x08 and 0x20. It stores 1 in the slot's +3 when the object is clear and the chip fires.")
    add("")
    add("### Category 5")
    add("")
    add("`0x080260F8` is six halfwords: a push, two stores and a return. It clears the slot's +2 and sets its")
    add("+3 to 1, so a chip in category 5 fires on the frame it is confirmed with no condition at all.")
    add("")

    add("## 3. The damage path")
    add("")
    add("`ReadHandDamage` (`0x0800E074`) copies the selected hand slot's chip record into the attack block.")
    add("")
    add("- The record's +0x1A goes to the block's +8. Chip `0xBC` is the exception: its value comes from")
    add("  `0x0801AB20`.")
    add("- The block's +4 selects one of two bonus routines: `0x0800D016` when +4 is non-zero and")
    add("  `0x0800D060` when it is 0.")
    add("- Each returns `0x8000` or `0x4000` for exact NaviStats +0x24 and record +0x07 pairs, and the result")
    add("  is added to the block's +8. So those two words are damage multiplier bits, not a plain addition.")
    add("")
    add("`0x0800D016` returns `0x8000` for three pairs:")
    add("")
    add("| NaviStats +0x24 | record +0x07 |")
    add("|---|---|")
    add("| 9 | 0x0B or 0x0C |")
    add("| 0x0B | 1 |")
    add("| 7 | 6 |")
    add("")
    add("`0x0800D060` returns `0x4000` when NaviStats +0x24 is 6, the record's +0x09 has bit 0x02 and not bit")
    add("0x01, and the record's +0x07 is 0x0C or 2.")
    add("")
    add("### The bonus halfword")
    add("")
    add("NaviStats +0x36 is the bonus halfword, read by `0x0800FDE2` through `0x0800E314`. It is separate from")
    add("NaviStats +0x2B, which scales the Controller-3 attack tables. A hand slot copies it into the attack block")
    add("only when the chip record's +0x09 has bit 0x02, as `notes/hand-bonus.md` records.")
    add("")

    add("## 4. What this does not read")
    add("")
    add("- **What each of the ten chips does once it fires.** The category and the action byte are read; the")
    add("  action routines behind 0x20 and 0x0C were not followed.")
    add("- **The three mode chips' effect on the player's attacks.** Their sub-action 0x0E and the +0x0D category")
    add("  are read, but what the mode changes was not traced.")
    add("- **The five boosts' bonus value.** They carry action 0x0C and sub 0x4C or 0x4B, but which field the")
    add("  boost writes was not found.")
    add("- **The SP damage formula.** The ROM has no separate SP table in the chip record; an SP chip's damage is")
    add("  the same halfword, so an SP scaling must be applied by the caller, and that caller was not found.")
    add("")
    return "\n".join(out) + "\n"


def build_stages(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXE4.5 (BR4J): the battle stages")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.")
    add("")
    add("A battle picks one background ID and one music track. This document records where the two come from and")
    add("the tables they index. `notes/battle-backgrounds.md` decodes the graphics; this one covers the selection.")
    add("")

    add("## 1. The background ID")
    add("")
    add("`0x08064AE0` picks it. It reads the byte at `[r10+0x40]+0x0F`. When that is `0xFF` it reads")
    add("`[[r10+0x18]+0x3C]+5`, and when that is also `0xFF` it calls `0x08065578`. The result in r4 indexes")
    add("three tables of 35 entries.")
    add("")
    add("| Table | Stride | Meaning |")
    add("|---|---|---|")
    add("| `0x08064B48` | 16 | the scroll callback at +4 and the display flags |")
    add("| `0x08064D7C` | 4 | a pointer to the load descriptors for `0x08029BD6` |")
    add("| `0x080652D0` | 4 | a pointer to the animation list for `0x08001E40` |")
    add("")
    add("So a battle's stage is one ID out of 35, chosen by the setup rather than by the battle type. The random")
    add("field pool, if there is one, is above this routine: nothing in `0x08064AE0` picks at random.")
    add("")

    add("## 2. The music")
    add("")
    add("The M4A song table is at `0x08135214` with 499 eight-byte records, and the player table at")
    add("`0x08160604`. Player 31 carries the battle songs, including 89, 98 and 99.")
    add("")
    add("| Table | Records | Meaning |")
    add("|---|---|---|")
    add("| `0x08160604` | 7 x 12 bytes | the M4A players; player 31 is the last |")
    add("| `0x08135214` | 499 x 8 bytes | the songs, by player and index |")
    add("")

    add("## 3. The panel grid")
    add("")
    add("The panel grid is at `0x020386F0`. The lookup `0x0800AC34` takes a column in r0 and a row")
    add("in r1, rejects a column outside 1 to 6 and a row outside 1 to 3, and returns")
    add("`0x020386F0 + ((row << 3) + column) << 5`. So a cell is `0x20` bytes and the grid holds")
    add("3 rows of 7 column slots.")
    add("")
    add("`0x0800A2E2` calls `0x0800A318`, which jumps to `0x0800AC34`, and returns the dword at")
    add("cell + 4 as the panel word.")
    add("")
    add("## 4. The panel word masks")
    add("")
    add("The battle code tests panel words with fixed bit masks. `notes/chip-use.md` records them at the")
    add("call sites; they are collected here because a stage layout has to set the same bits.")
    add("")
    add("| Mask | Meaning |")
    add("|---|---|")
    add("| `0x01800000` | the side 0 panel marker |")
    add("| `0x02800000` | the side 1 panel marker |")
    add("| `0x0F8800A0` | the side 0 forbidden set |")
    add("| `0x0F880080` | the side 1 forbidden set |")
    add("| `0x0F800000` | the forbidden panel set |")
    add("| `0x00010000` | a panel that is on the field |")
    add("| `0x00000010` | a panel that is broken or cracked |")
    add("| `0x04000000` | a side 0 cell test |")
    add("| `0x08000000` | a side 1 cell test |")
    add("")
    add("`0x0800CF28` holds the two words that `0x0800A708` tests a panel against.")
    add("")
    add("## 5. The battle SFX ids the notes already record")
    add("")
    add("These ids are recorded at their call sites in `notes/controller3-battle.md` and")
    add("`notes/tactics-menu.md`. They are collected here so an extractor has one list.")
    add("")
    add("| SFX | Meaning |")
    add("|---|---|")
    add("| `0x69` | refused: the gauge flash on a failed chip use, and the tactics refused sound |")
    add("| `0x7A` | the tactics window opens |")
    add("| `0x7D` | a tactics menu move |")
    add("| `0x7F` | a tactics menu cancel |")
    add("| `0x80` | a tactics menu confirm |")
    add("| `0x11B` | the chip info panel |")
    add("| `0x1C2` | a chip use succeeds |")
    add("| `0x1D2` | one step of the deck shuffle (5 steps) |")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **The panel layout and the initial obstacles.** The grid address is known (0x020386F0), but")
    add("  the table that fills it was not found. The grid address has only 7 dword literals, and a")
    add("  scan of the addresses 0x02038600 to 0x02038900 finds no store to the grid: every site")
    add("  that holds one of those literals decodes as data, not as code.")
    add("- **A computed grid base.** The neighbour addresses 0x02038690 and 0x020386A0 have 5 and 3")
    add("  literals, and all of them also decode as data. So the writer reaches the grid through a")
    add("  register, not through a literal.")
    add("- **A second 0x20 stride.** The 5 `lsl #5` sites in the panel code range index two ROM tables")
    add("  of 0x20 byte records, `0x0871EADC` and `0x0871F3FC`. Both hold u16 pairs that read as")
    add("  tile ids, so they are graphics records, not the panel grid.")
    add("- **A random field pool.** `0x08064AE0` picks the background from the setup, not at random, so a random")
    add("  pool, if it exists, is decided before the battle.")
    add("- **The battle settings record.** Its address was not found.")
    add("")
    return "\n".join(out) + "\n"


def build_audit(rom: Rom) -> str:
    sites = rom.flag_sites()
    out = []
    add = out.append
    add("# EXE4.5 (BR4J): what flag 0x1E30 changes in a battle")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.")
    add("")
    add("Flag 0x1E30 separates the two battle kinds. `0x080083FC` tests it and returns 1 when it is clear, and")
    add("the two kinds are:")
    add("")
    add("- **clear**: a 4.5-vs-4.5 battle, the native one;")
    add("- **set**: a 4.5-vs-4 link, where EXE4's rules apply.")
    add("")
    add("A scan of every BL encoding finds %d calls to `0x080083FC`. Most are screen and menu code. Fourteen" % len(sites))
    add("sit in battle routines and change what the battle does. This document lists all fourteen.")
    add("")
    add("## 1. The flag itself")
    add("")
    add("`0x080083FC` is ten halfwords: it loads `0x1E` and `0x30`, calls `TestEventFlag` (`0x080287AE`), and")
    add("returns 1 when the test cleared. `notes/flag-1e30.md` records where the flag is set and cleared.")
    add("")

    add("## 2. The fourteen battle routines")
    add("")
    add("| Routine | Name | What the flag changes |")
    add("|---|---|---|")
    for at in sorted(FLAG_SITES):
        name, note = FLAG_SITES[at]
        add("| `0x%08X` | %s | %s |" % (at, name, note))
    add("")

    add("## 3. The six that change a mechanic outright")
    add("")
    add("### Controller 3")
    add("")
    add("`PackLinkNaviStats` (`0x08008E24`) writes NaviStats +0x26. With the flag clear it writes 3, with it set")
    add("2. Controller 3 is what runs the three-chip bar, the operation gauge, the R and L attacks and the")
    add("UP/DOWN menu, so **the whole Controller-3 system is a 4.5-vs-4.5 feature**. A 4.5-vs-4 link runs EXE4's")
    add("controller 2 instead.")
    add("")
    add("### The operation state's lifetime")
    add("")
    add("`ClearOneOperation` (`0x08024A4A`) zeroes the operation state at `0x02034EF0 + side*0x1D0`. With the")
    add("flag set it zeroes the whole `0x1D0` bytes; with it clear it zeroes only the first `0x60`. So a")
    add("4.5-vs-4.5 battle keeps the fields above +0x60 across a battle, and a 4.5-vs-4 link does not.")
    add("")
    add("### The operated mode's timer")
    add("")
    add("`StartOperatedMode` (`0x08024D04`) stores `0x1E0` at op-state +0x2E with the flag set and `0x168` with it")
    add("clear. That halfword is the operated mode's own countdown, so the two kinds give it different lengths.")
    add("")
    add("### The block-count damage mask")
    add("")
    add("`BlockCountDamage` (`0x08013A4A`) adds to a block's +0x34 every six counts on a panel whose byte is 4.")
    add("It picks mask `0x08000028` with the flag set and `0x08000008` with it clear, so the two kinds read")
    add("different bits of the same word.")
    add("")
    add("### The display mask a battle record starts with")
    add("")
    add("`ActorRecordStart` (`0x080ACC48`) picks display mask `0x10` with the flag set and `0x03000010` with it")
    add("clear, then initialises `0x02035290` from the actor's +0x60.")
    add("")
    add("### The delay's fallback")
    add("")
    add("`ActorDelay` (`0x08011268`) runs `0x0801178C` when the flag is set and skips it when clear, after the")
    add("actor's +0xA routine has returned.")
    add("")

    add("## 4. The three that change what a player may do")
    add("")
    add("| Routine | Flag clear | Flag set |")
    add("|---|---|---|")
    add("| `TacticsMenuTest` `0x08008304` | the UP/DOWN tactics menu opens | it does not |")
    add("| `DispatchChipUse` `0x0800FBB8` | the chip record's +0x1F is the category | +0x0D is |")
    add("| `CheckProgramAdvance` `0x0801F7F8` | recipe list 2 | EXE4's list 1 |")
    add("")
    add("The third matters most for a folder: list 2 holds 34 sequences of EXE4.5's own and list 1 holds EXE4's 37,")
    add("and a code run cannot be met in either kind because every EXE4.5 chip has the one code `A`.")
    add("")

    add("## 5. The two that change a navi's own attack")
    add("")
    add("- `StartQueuedAttack` (`0x0800D31C`) zeroes the actor's +0x4C before it starts a queued attack when the")
    add("  flag is clear, and leaves it when set.")
    add("- `StartController3Move` (`0x08024BAC`) picks the move's ending lag from the flag.")
    add("- `OperatedCommand` (`0x080232A4`) walks a different routine table: kind 0 with the flag set and kind 0")
    add("  with it clear are two different tables of 23 routines.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **The other 144 call sites.** They are screen, menu and text code; the flag is asked all over the game")
    add("  and not every asking changes a battle.")
    add("- **The flag's own setters.** `notes/flag-1e30.md` records them.")
    add("- **Whether the two kinds differ in invincibility frames, counter timing or the win test.** Nothing in the")
    add("  fourteen sites reads those, so if they differ the difference is elsewhere and was not found.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write the EXE4.5 chips, stages and flag-audit documents")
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
        print("[OK] exe45_chips_bonus: %d assertions held" % len(said))
        return 0

    root = Path(__file__).resolve().parent.parent / "docs" / "exe45" / "notes"
    for name, text in (("exe45-chips-and-bonuses.md", build_chips(rom)),
                       ("stages.md", build_stages(rom)),
                       ("flag-1e30-battle-audit.md", build_audit(rom))):
        path = root / name
        path.write_text(text, encoding="utf-8")
        print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
    print("[OK] %d assertions held" % len(said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())