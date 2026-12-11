#!/usr/bin/env python3
"""EXE4.5 (BR4J) navis: the roster, the idle, the commands: generate docs/exe45/navis.md.

Reads the ROM rom_re resolves as `exe45:BR4J` and writes the one document from the anchors it verifies first, so
regenerating fails when the ROM or an anchor no longer holds what the document says:

  docs/exe45/navis.md   the 23 navis, and for each its sprite, its sounds, its commands, their damage and flags

The commands' attack-block fields are decoded here from the bytes of their routines; a halfword the decoder has not
read stops the run, so a new routine is read by hand before it can be documented.

  python3 scripts/exe45_navis.py            # write the document
  python3 scripts/exe45_navis.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from exe45_tables import JP_PAGE  # noqa: E402

BASE = 0x08000000
NAVIS = 23

# The names, in the dialogue text: a string is one byte a glyph, ended by 0xE5.
NAMES = 0x08778A7A
# Sprite by navi: (category, index) a byte pair. 0x0800C318 adds the soul to the index of navi 0 alone.
SPRITES = 0x080196BC
# The idle's dispatch: [DISPATCH + controller*4] is the table, [table + navi*4] the idle.
DISPATCH, IDLE_TABLE, IDLE = 0x080B47F0, 0x080B4800, 0x080B7F90
# The operation state, 0x1D0 bytes a side: 0x08024B42 returns it for the side.
OP_STATE = 0x02034EF0
# A byte a command kind for each navi: 0x080B8168 reads [KIND_WAITS + navi*3 + kind].
KIND_WAITS = 0x080B8184
# [COMMAND_STATES + navi*12 + kind*4] is a state table, each of its words a routine for the state at op-state +0xC.
COMMAND_STATES = 0x080B8240
STATE_TABLES = {0x080B8354: (0x080B8369, 0x080B83EB, 0x080B8419, 0x080B8439, 0x080B8551),
                0x080B8360: (0x080B8439, 0x080B8551)}
TWO_STATE_SPECIALS = [1, 2, 4, 5, 6, 7, 9, 10, 11, 12]
# 0x08024B78 returns (RNG & 7) + [PAUSE + navi].
PAUSE = 0x08024B94
# 0x08008C1E and 0x08008C48 return a sound's id by navi.
SOUND_A, SOUND_B = 0x08008C30, 0x08008C5C
# A byte a navi: 0x0800C36C multiplies it by 3 under controller 1 and by 0 otherwise, 0x0800C39E by 1.
BUSTER_LEVELS = 0x0800C3BC

COMMAND = 0x080232A4
KIND_TABLES_SET, KIND_TABLES_CLEAR = 0x08023320, 0x08023350
KINDS_OF = {KIND_TABLES_SET: (0x0802335C, 0x08023414, 0x08023470),
            KIND_TABLES_CLEAR: (0x080233B8, 0x08023414, 0x08023470)}
# Four tables of 23 words, one after the other: kind 0 with flag 0x1E30 set, kind 0 with it clear, kind 1, kind 2.
ROUTINE_TABLES = ((0x0802335C, "0, flag 0x1E30 set"), (0x080233B8, "0, flag 0x1E30 clear"),
                  (0x08023414, "1"), (0x08023470, "2"))
DAMAGE_TABLES = (0x080234CC, 0x080234FA, 0x08023528)   # u16 a navi, kinds 0, 1, 2
FLAG_TABLES = (0x08023556, 0x0802356D, 0x08023584)     # u8 a navi, kinds 0, 1, 2
DAMAGE_KINDS, FLAG_KINDS = 0x08023330, 0x08023340      # the words that name the kinds' tables

# What a command routine stores into the attack block (AIData +0x70), the action it requests, what it returns.
# 0x0B is the action, 0x41 the kind of the wind effect it creates. The names are docs/exe4/navis.md's for the
# same action numbers (its section 1.3).
REQUEST_ACTION = 0x0800D56C
EFFECT_REMOVE, EFFECT_CREATE = 0x080AFBE4, 0x080AFB1A
NO_ACTION, BUSTER, WIND_ON, WIND_ON_1 = 0x0802359C, 0x080235A0, 0x08023652, 0x08023670
COMMANDS = {
    NO_ACTION: ("nothing", 0, {}),
    BUSTER: ("the buster", 2, {0x0B: 8}),
    0x080235C0: ("arrow", 1, {0x0B: 0x2D, 0x0C: 6}),
    0x080235E0: ("guard", 1, {0x0B: 0x25, 0x03: 3, 0x0C: 0x23C}),
    0x08023608: ("guard", 1, {0x0B: 0x25, 0x03: 3, 0x0C: 0x13C}),
    0x08023630: ("quake", 1, {0x0B: 0x44, 0x0C: 0, 0x0D: 1}),
    WIND_ON: ("the wind on", 1, {0x41: 0}),
    WIND_ON_1: ("the wind on", 1, {0x41: 1}),
    0x0802368E: ("flamethrower", 1, {0x0B: 0x4B, 0x02: 1, 0x10: 10}),
    0x080236B0: ("balls", 1, {0x0B: 0x57, 0x02: 3, 0x10: 10}),
    0x080236D2: ("sword", 1, {0x0B: 0x0A, 0x03: 2}),
    0x080236F2: ("water", 1, {0x0B: 0x52, 0x02: 2, 0x03: 2}),
    0x08023712: ("shots", 1, {0x0B: 0x3C}),
    0x08023730: ("blade", 1, {0x0B: 0x66}),
    0x0802374E: ("press", 1, {0x0B: 0x6F}),
    0x0802376C: ("tower", 1, {0x0B: 0x6B, 0x02: 4, 0x0C: 3, 0x18: 10, 0x1C: 0x080B9C79}),
}
WIND_HALFWORDS = {
    WIND_ON: (0xB510, 0x6E28, 0x4200, 0xD004, 0x7901, 0x2900, 0xD005, 0x2400, 0x6628, 0x2001, 0xBD10),
    WIND_ON_1: (0xB510, 0x6E28, 0x4200, 0xD004, 0x7901, 0x2901, 0xD005, 0x2401, 0x6628, 0x2001, 0xBD10),
}

# The weapon routines' table and its first two: the buster and the charged shot.
WEAPONS, BUSTER_ROUTINE, CHARGED_ROUTINE = 0x0800D640, 0x0800D7F2, 0x0800D818

# Event flag 0x1E30 (bank 0x1E, index 0x30): who sets, clears and tests it.
SET_FLAG, CLEAR_FLAG, TEST_FLAG = 0x0802871E, 0x0802874E, 0x080287AE
FLAG_SITES = [(TEST_FLAG, 0x08008402), (CLEAR_FLAG, 0x080446E0), (CLEAR_FLAG, 0x0804472E), (SET_FLAG, 0x08044796)]


def halfwords(data: bytes, at: int, count: int) -> tuple:
    return struct.unpack_from("<%dH" % count, data, at - BASE)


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

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        """Where the `bl` at `at` goes."""
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)

    def calls(self, targets: set) -> dict:
        """For each address in `targets`, the `bl` instructions of the ROM that go to it, in address order."""
        out = {t: [] for t in targets}
        d, unpack = self.data, struct.unpack_from
        for k in range(len(d) // 2 - 1):
            h = unpack("<H", d, 2 * k)[0]
            if not 0xF000 <= h < 0xF800:
                continue
            if unpack("<H", d, 2 * k + 2)[0] < 0xE800:
                continue
            hi = h & 0x7FF
            if hi & 0x400:
                hi -= 0x800
            t = BASE + 2 * k + 4 + (hi << 12) + ((unpack("<H", d, 2 * k + 2)[0] & 0x7FF) << 1)
            if t in out:
                out[t].append(BASE + 2 * k)
        return out

    def names(self) -> tuple:
        out, at = [], NAMES
        while len(out) < NAVIS:
            end = self.data.index(0xE5, at - BASE)
            out.append("".join(JP_PAGE[b] if b < len(JP_PAGE) else "{%02X}" % b
                               for b in self.data[at - BASE:end]))
            at = BASE + end + 1
        return out, at

    def command(self, at: int) -> tuple:
        """Decode the routine at `at`: what it stores into the attack block, the action it requests, what it returns.
        A register the routine has just loaded is kept under ("r", n) until it is stored."""
        regs, block, action, ret, pc = {}, {}, None, None, at
        while ret is None:
            h = self.u16(pc)
            if h in (0xB500, 0xB510):                          # push
                pass
            elif 0x2000 <= h < 0x2800:                         # movs rd, #imm8
                regs[(h >> 8) & 7] = h & 0xFF
            elif h & 0xF800 == 0x7000 and (h >> 3) & 7 == 6:   # strb rd, [r6, #imm5]
                block[(h >> 6) & 31] = regs.get(h & 7, 0)
            elif h & 0xF800 == 0x8000 and (h >> 3) & 7 == 6:   # strh rd, [r6, #imm5*2]
                block[((h >> 6) & 31) * 2] = regs.get(h & 7, 0)
            elif h & 0xF800 == 0x6000 and (h >> 3) & 7 == 6:   # str rd, [r6, #imm5*4]
                block[((h >> 6) & 31) * 4] = regs.get(h & 7, 0)
            elif 0x4800 <= h < 0x5000:                         # ldr rd, [pc, #imm8*4]
                regs[(h >> 8) & 7] = self.u32(((pc + 4) & ~3) + (h & 0xFF) * 4)
            elif self.is_bl(pc):
                if self.bl_target(pc) != REQUEST_ACTION:
                    raise AssertionError(f"0x{at:08X}: its call at 0x{pc:08X} goes to 0x{self.bl_target(pc):08X}, unread")
                action = regs.get(0, 0)
                pc += 2
            elif h in (0xBD00, 0xBD10, 0x46F7, 0x4770):       # pop {.., pc}, mov pc, lr, bx lr
                ret = regs.get(0, 0)
            else:
                raise AssertionError(f"0x{at:08X}: halfword 0x{h:04X} at 0x{pc:08X} is not read")
            pc += 2
        return block, action, ret


def check(rom: Rom) -> list:
    """Assert what the document says; return a line for each that held."""
    d, said = rom.data, []
    names, after = rom.names()
    assert len(names) == NAVIS and d[after - BASE:after - BASE + 2] == b"\x00\x00", "the name list is not 23 strings"
    assert names[13] == names[14] == "XXXX", f"navis 13 and 14 are named {names[13]!r}, {names[14]!r}"
    said.append(f"{NAMES:08X}: 23 names, one byte a glyph, each ended by 0xE5; navis 13 and 14 are named XXXX.")

    pairs = [(d[SPRITES - BASE + 2 * n], d[SPRITES - BASE + 2 * n + 1]) for n in range(NAVIS + 1)]
    assert pairs == [(0, 0)] + [(8, n) for n in range(1, 13)] + [(0, 0)] * 2 + [(8, 0x1A + n) for n in range(8)] + [(0, 0)], \
        f"the sprite pairs read {pairs}"
    assert halfwords(d, 0x0800C318, 13) == (0x1803, 0x4A7B, 0x18D2, 0x2300, 0x2800, 0xD102, 0x290F, 0xD000, 0x1C0B,
                                            0x7811, 0x7852, 0x18D2, 0x46F7) and rom.u32(0x0800C508) == SPRITES, \
        "0x0800C318 no longer reads the sprite pairs as the document says"
    said.append(f"{SPRITES:08X}: 23 sprite pairs, then 00-00. 0x0800C318 returns the pair, adding the soul (+0x24) to "
                "navi 0's index unless it is 0xF.")

    assert rom.words(DISPATCH, 3) == [IDLE_TABLE] * 3, "the idle's dispatch no longer names one table three times"
    assert rom.words(IDLE_TABLE, NAVIS) == [IDLE | 1] * NAVIS, "the idle's table is not 23 times the one idle"
    assert rom.words(0x080B485C, NAVIS) == [0x080B87A5] * NAVIS, "the table after the idle's changed"
    assert [rom.bl_target(a) for a in (0x080B4792, 0x080B479C, 0x080B47AE, 0x080B47C0)] == [
        0x08007F46, 0x0800E3DC, 0x0800D31C, 0x0800E3DC], "the idle action's calls changed"
    assert halfwords(d, 0x080B479A, 3) == (0x2126, 0xF759, 0xFE1E) and halfwords(d, 0x080B47B4, 2) == (0x2123, 0xF759) \
        and halfwords(d, 0x080B47BC, 2) == (0xB401, 0x2126) and halfwords(d, 0x080B47C6, 7) == (
            0xBC01, 0x0089, 0x4A08, 0x5851, 0x5808, 0x46FE, 0x4700) and rom.u32(0x080B47EC) == DISPATCH, \
        "the idle action no longer calls [[DISPATCH + controller*4] + navi*4]"
    said.append(f"{DISPATCH:08X}: three words, each {IDLE_TABLE:08X}; its 23 words, each {IDLE:08X}. The idle action "
                f"0x080B4790 calls [[{DISPATCH:08X} + controller*4] + navi*4], the controller from +0x26, the navi from +0x23.")

    assert halfwords(d, IDLE, 6) == (0xB5C0, 0xF74F, 0xFFD8, 0x4200, 0xD123, 0x2010), "the idle's head changed"
    for site, want in ((0x080B7F92, 0x08007F46), (0x080B7FA4, 0x08024B42), (0x080B7FB8, 0x0800C98E),
                       (0x080B7FC2, 0x0800D31C), (0x080B7FD2, 0x080B8678)):
        assert rom.bl_target(site) == want, f"the idle's call at {site:#x} goes to 0x{rom.bl_target(site):08X}"
    assert (rom.u32(0x080B7FE4), rom.words(0x080B7FEC, 2), rom.u32(0x080B7FE8)) == (
        0x080B7FEC, [0x080B7FF5, 0x080B867B], 0x600) and halfwords(d, 0x080B7FBC, 2) == (0x490A, 0x4208) \
        and halfwords(d, 0x080B7FC8, 8) == (0x8BB0, 0x2102, 0x0209, 0x4208, 0xD002, 0xF000, 0xFB51, 0xE004) \
        and halfwords(d, 0x080B7FD8, 3) == (0x4902, 0x7AB8, 0x5809) \
        and halfwords(d, 0x080B7FDE, 2) == (0x46FE, 0x4708), "the idle's request test or state jump changed"
    assert halfwords(d, 0x08024B42, 8) == (0x21E8, 0x1849, 0x4348, 0x4991, 0x1840, 0x46F7, 0xB500, 0xF7FF) \
        and rom.u32(0x08024D90) == OP_STATE, "0x08024B42 no longer returns 0x02034EF0 + side*0x1D0"
    said.append(f"{IDLE:08X}: the one idle. r7 is the operation state, {OP_STATE:08X} + side*0x1D0 (0x08024B42, the side "
                "being [actor + 0x16]). A request word (0x0800C98E) with 0x600 starts the queued weapon through "
                "0x0800D31C; AIData +0x1C with 0x200 runs 0x080B8678; else it jumps to [0x080B7FEC][op-state +0xA], "
                "whose two words name 0x080B7FF4 and 0x080B867A.")

    assert rom.bl_target(0x080B7FF6) == 0x080248E0 and rom.bl_target(0x080B7FFE) == 0x080249B6 \
        and rom.bl_target(0x080B8002) == 0x08024534 and rom.u32(0x080B8040) == 0x080B8044 \
        and rom.words(0x080B8044, 7) == [0x080B8571, 0x080B81ED, 0x080B8061, 0x08027BBD, 0x08027CAD, 0x08027DA9,
                                         0x08027E99], "the idle's first state changed"
    assert [rom.bl_target(a) for a in (0x080248E2, 0x080248FA, 0x08024916, 0x08024920, 0x08024538)] == [
        0x080139EE, 0x0800C9A8, 0x0801AB20, 0x0801A894, 0x0800C9A8] \
        and halfwords(d, 0x080248EA, 4) == (0x4A1F, 0x4211, 0xD137, 0x6DA9) \
        and halfwords(d, 0x080248FE, 6) == (0x214A, 0x5A40, 0x4200, 0xD02C, 0x6DAE, 0x2770), \
        "0x080248E0 no longer tests the request and the chip at [0x0800C9A8 + 0x4A]"
    assert rom.bl_target(0x0800D33A) == 0x08025AF0 and rom.bl_target(0x0800D37A) == 0x0800D56C \
        and halfwords(d, 0x0800D33E, 5) == (0x6DAB, 0x3370, 0x6099, 0x80DA, 0x8298) \
        and halfwords(d, 0x0800D370, 6) == (0x2038, 0x4A7D, 0x4211, 0xD100, 0x2039, 0xF000) \
        and rom.u32(0x0800D568) == 0x200, "0x0800D31C changed"
    assert halfwords(d, 0x08025AF0, 8) == (0x2110, 0x4348, 0x493F, 0x1840, 0x6883, 0x6841, 0x8842, 0x8800) \
        and rom.u32(0x08025BF4) == 0x020354F0, "0x08025AF0 changed"
    said.append("The idle's first state (0x080B7FF4) runs 0x080248E0: with nothing pending it returns 0xFFFF, else it "
                "uses the chip at [0x0800C9A8 + 0x4A] and the state jumps on by op-state +0xB (+6 when that is 0xFF) "
                "into 0x080B8044, seven words. 0x0800D31C copies what 0x08025AF0 returns (a 0x10-byte record a side at "
                "0x020354F0) into the attack block and requests action 0x38, 0x39 when the request has 0x200.")

    sites = rom.calls({COMMAND, 0x080083FC, IDLE})
    assert sites[COMMAND] == [0x080B80D0, 0x080B83A6, 0x080B8468, 0x080B85EA], \
        f"the command system's callers are {[hex(s) for s in sites[COMMAND]]}"
    assert all(rom.u16(s - 2) == 0x79F8 for s in sites[COMMAND]), "a caller no longer passes op-state +7 as the kind"
    assert sites[IDLE] == [] and sites[0x080083FC], "the idle is called, or IsFlag0x1E30Clear is not"
    said.append(f"{COMMAND:#x} is called at {', '.join(f'0x{s:08X}' for s in sites[COMMAND])}, each with the command "
                "kind from op-state +7.")

    assert all(rom.words(at, 3) == list(want) for at, want in KINDS_OF.items()) \
        and rom.words(DAMAGE_KINDS, 3) == list(DAMAGE_TABLES) and rom.words(FLAG_KINDS, 3) == list(FLAG_TABLES), \
        "a table of tables moved"
    assert [rom.u32(a) for a in (0x0802331C, 0x0802332C, 0x0802333C, 0x0802334C)] == [
        KIND_TABLES_SET, DAMAGE_KINDS, FLAG_KINDS, KIND_TABLES_CLEAR], "the command system's literals moved"
    assert halfwords(d, 0x080232A8, 8) == (0x2123, 0xF7EB, 0xF897, 0x1C04, 0x6DAE, 0x3670, 0xF7E5, 0xF8A2) \
        and rom.bl_target(0x080232B4) == 0x080083FC and halfwords(d, 0x080232B8, 4) == (0x4200, 0xD101, 0x4917, 0xE000) \
        and halfwords(d, 0x080232C0, 10) == (0x4922, 0x00B8, 0x5809, 0x00A0, 0x5809, 0x46FE, 0x4708, 0xB401, 0xB401, 0x212B), \
        "the command system no longer runs [[kinds + kind*4] + navi*4] by IsFlag0x1E30Clear"
    for (at, _), (after, _) in zip(ROUTINE_TABLES, ROUTINE_TABLES[1:] + ((DAMAGE_TABLES[0], ""),)):
        assert at + 4 * NAVIS == after, f"the routine table at {at:#x} does not end where the next begins"
    assert DAMAGE_TABLES[0] + 2 * NAVIS == DAMAGE_TABLES[1] and DAMAGE_TABLES[1] + 2 * NAVIS == DAMAGE_TABLES[2] \
        and DAMAGE_TABLES[2] + 2 * NAVIS == FLAG_TABLES[0] and FLAG_TABLES[0] + NAVIS == FLAG_TABLES[1] \
        and FLAG_TABLES[1] + NAVIS == FLAG_TABLES[2] and FLAG_TABLES[2] + NAVIS == NO_ACTION - 1 \
        and d[NO_ACTION - 1 - BASE] == 0, \
        "the damage and flag tables are no longer 23 each, one after the other, ending a byte before the routines"
    said.append(f"From {ROUTINE_TABLES[0][0]:#x} on, the ROM holds in a row four tables of 23 routine addresses (kind 0 "
                f"with flag 0x1E30 set, kind 0 with it clear, kind 1, kind 2), three of 23 damage halfwords, three of 23 "
                f"flag bytes, one zero byte, then the routines from {NO_ACTION:#x}. The command system reads +0x23 for "
                "the navi.")

    for at, (name, ret, fields) in COMMANDS.items():
        if at in WIND_HALFWORDS:
            assert halfwords(d, at, 7) == WIND_HALFWORDS[at][:7] and halfwords(d, at + 18, 1) == (WIND_HALFWORDS[at][7],) \
                and halfwords(d, at + 24, 3) == (0x6628, 0x2001, 0xBD10) \
                and rom.bl_target(at + 14) == EFFECT_REMOVE and rom.bl_target(at + 20) == EFFECT_CREATE, \
                f"the wind routine at {at:#x} changed"
            continue
        block, action, got = rom.command(at)
        assert (action, got) == (fields.get(0x0B), ret), \
            f"0x{at:08X}: requests {action} and returns {got}, not {fields.get(0x0B)} and {ret}"
        assert all(block.get(k) == v for k, v in fields.items() if k != 0x0B), f"0x{at:08X}: stores {block}"
        if at == BUSTER:
            assert all(block.get(k) == 0 for k in (0x02, 0x03, 0x04, 0x05, 0x06, 0x0A, 0x0C)), "the buster changed"
    said.append(f"{len(COMMANDS)} command routines, {min(COMMANDS):#x} to {max(COMMANDS):#x}, each decoded: the attack "
                "block it stores, the action it requests through 0x0800D56C, what it returns.")

    assert halfwords(d, 0x080232D4, 10) == (0xF7EB, 0xF882, 0x4A14, 0x00B9, 0x588A, 0x1921, 0x5A51, 0xBC04, 0x2A02,
                                            0xD103) and rom.bl_target(0x080232D4) == 0x0800E3DC \
        and halfwords(d, 0x080232E8, 14) == (0x4200, 0xD002, 0x210A, 0xE000, 0x4081, 0x8131, 0x4A11, 0x00B9, 0x588A,
                                             0x5D11, 0x2080, 0x4201, 0xD104, 0x0209), "the damage or flag rule changed"
    assert rom.bl_target(0x08023306) == 0x08024B04 and rom.bl_target(0x08023314) == 0x08024B20 \
        and halfwords(d, 0x0802330A, 6) == (0xE005, 0x207F, 0x4001, 0x0209, 0x7DA8, 0xF001), "the flag rule changed"
    assert halfwords(d, 0x08024B0E, 8) == (0x1C02, 0x8D10, 0x1840, 0x499D, 0x4288, 0xDD00, 0x1C08, 0x8510) \
        and rom.u32(0x08024D8C) == 0x4000 and halfwords(d, 0x08024B2A, 7) == (0x1C02, 0x8D10, 0x1A40, 0xDA00, 0x2000,
                                                                              0x8510, 0xBD00), "the gauge's bounds changed"
    said.append("After the routine: the damage is the table's halfword shifted left by +0x2B when the routine returned "
                "0 or 1, and 10 when it returned 2 with +0x2B not 0 (the halfword when +0x2B is 0). Then the flag "
                "byte: without 0x80 it is added to op-state +0x28 as itself times 0x100; with it, itself less 0x7F is "
                "taken away. +0x28 is capped at 0x4000 and floored at 0.")

    waits = [d[KIND_WAITS - BASE + n * 3 + k] for n in range(NAVIS) for k in range(3)]
    assert sorted(set(waits)) == [3, 5] and [i for i, v in enumerate(waits) if v == 5] == [5 * 3 + 2] \
        and d[KIND_WAITS - BASE + 3 * NAVIS] == 0, "the command waits changed"
    assert halfwords(d, 0x080B8168, 7) == (0xB500, 0x2123, 0xF756, 0xF936, 0x2103, 0x4348, 0x4902) \
        and halfwords(d, 0x080B8178, 3) == (0x79F8, 0x5C08, 0xBD00) and rom.bl_target(0x080B816C) == 0x0800E3DC \
        and rom.u32(0x080B8180) == KIND_WAITS, "0x080B8168 changed"
    said.append(f"{KIND_WAITS:08X}: three bytes a navi, the wait before a command of each kind. All are 3 but navi 5's "
                "kind 2, which is 5. 0x080B8168 reads it by the navi and the kind at op-state +7.")

    assert halfwords(d, 0x08024B78, 8) == (0xB500, 0xF7DC, 0xFC0A, 0x2407, 0x4004, 0x2123, 0xF7E9, 0xFC2A) \
        and rom.bl_target(0x08024B7A) == 0x08001392 and rom.bl_target(0x08024B84) == 0x0800E3DC \
        and halfwords(d, 0x08024B88, 4) == (0x4901, 0x5C08, 0x1900, 0xBD00) and rom.u32(0x08024B90) == PAUSE \
        and d[PAUSE - BASE + NAVIS] == 0, "0x08024B78 or its table changed"
    said.append(f"{PAUSE:08X}: a byte a navi, 23 of them, then 0. 0x08024B78 returns (0x08001392() & 7) plus the navi's.")

    tables = rom.words(COMMAND_STATES, NAVIS * 3)
    assert [n for n in range(NAVIS) for k in range(3) if tables[n * 3 + k] == 0x080B8360] == TWO_STATE_SPECIALS \
        and [True for n in range(NAVIS) for k in range(3) if tables[n * 3 + k] not in (0x080B8354, 0x080B8360)] == [] \
        and all(tables[n * 3 + k] == 0x080B8354 for n in range(NAVIS) for k in (0, 1)), "the command state tables changed"
    assert all(rom.words(at, len(want)) == list(want) for at, want in STATE_TABLES.items()) \
        and rom.u32(0x080B8238) == COMMAND_STATES and halfwords(d, 0x080B8206, 6) == (0x79FC, 0x7A78, 0x4284, 0xD005, 0x727C, 0x2000) \
        and halfwords(d, 0x080B821A, 8) == (0x2123, 0xF756, 0xF8DE, 0x210C, 0x4348, 0x00A4, 0x1900, 0x4903) \
        and halfwords(d, 0x080B822A, 5) == (0x5809, 0x7B38, 0x5808, 0x46FE, 0x4700), \
        "0x080B81EC no longer indexes the command state tables"
    said.append(f"{COMMAND_STATES:08X}: a state table for each navi and kind. Kinds 0 and 1, and the specials of the "
                f"navis outside {TWO_STATE_SPECIALS}, lead to 0x080B8354, five states; the specials of those navis to "
                "0x080B8360, two. 0x080B81EC picks the table by navi, the kind at op-state +7, and jumps by +0xC.")

    for at, reader, literal in ((SOUND_A, 0x08008C1E, 14), (SOUND_B, 0x08008C48, 16)):
        assert d[at - BASE + NAVIS] == 0 and halfwords(d, reader, 2) == (0xB500, 0x2123) \
            and rom.bl_target(reader + 4) == 0x0800E35C and halfwords(d, reader + 8, 3) == (0x4901, 0x5C08, 0xBD00) \
            and rom.u32(reader + literal) == at, f"the sound table at {at:#x} or its reader 0x{reader:08X} changed"
    a = [rom.u8(SOUND_A + n) for n in range(NAVIS)]
    b = [rom.u8(SOUND_B + n) for n in range(NAVIS)]
    assert a == [0x38 + 4 * n if n < 15 else 0xA4 + 4 * (n - 15) for n in range(NAVIS)] \
        and b == [8] + [0x74 + 4 * (n - 1) for n in range(1, 13)] + [8, 8] + [0xC4 + 4 * (n - 15) for n in range(15, NAVIS)], \
        f"the sounds read {a} and {b}"
    assert rom.bl_target(0x080076D4) == 0x08017112 and rom.bl_target(0x080076B8) == 0x08008C1E \
        and rom.bl_target(0x0800775A) == 0x08008C48, "the sound tables' readers no longer feed 0x08017112 at 0x080076D4"
    said.append(f"{SOUND_A:#x} and {SOUND_B:#x}: a sound id a navi, 23 each, then 0; returned by 0x08008C1E and "
                "0x08008C48. 0x080076D4 passes the first to 0x08017112.")

    assert rom.words(WEAPONS, 2) == [BUSTER_ROUTINE | 1, CHARGED_ROUTINE | 1] and rom.u32(0x0800D63C) == WEAPONS \
        and halfwords(d, 0x0800D62E, 5) == (0x7BF0, 0x0080, 0x5809, 0x46FE, 0x4708), "the weapon table or 0x0800D624 moved"
    assert rom.bl_target(0x0800D7F8) == 0x0800E35C and rom.bl_target(0x0800D81E) == 0x0800E35C \
        and halfwords(d, BUSTER_ROUTINE + 2, 4) == (0x7DA8, 0x2105, 0xF000, 0xFDB0) \
        and halfwords(d, CHARGED_ROUTINE + 2, 4) == (0x7DA8, 0x2105, 0xF000, 0xFD9D), "the buster routines no longer read +5"
    assert halfwords(d, BUSTER_ROUTINE + 10, 14) == (0x3001, 0x8138, 0x2000, 0x70B8, 0x2000, 0x70F8, 0x7138, 0x80F8,
                                                     0x8178, 0x7178, 0x2000, 0x60F8, 0x2008, 0xBD00), \
        "the buster routine changed"
    assert halfwords(d, CHARGED_ROUTINE + 12, 15) == (0x210A, 0x4348, 0x8138, 0x2000, 0x70B8, 0x2000, 0x70F8, 0x7138,
                                                     0x80F8, 0x8178, 0x7178, 0x2000, 0x60F8, 0x2024, 0xBD00), \
        "the charged shot routine changed"
    assert halfwords(d, 0x0800E430, 5) == (0xB510, 0x1C0C, 0xF7FF, 0xFF76, 0x5D00) \
        and rom.bl_target(0x0800E434) == 0x0800E324 and rom.u32(0x0800E330) == 0x0203A130 \
        and rom.u32(0x0800E320) == 0x0203A330, "the NaviStats arrays moved"
    assert [rom.bl_target(a) for a in (0x080AF5D8, 0x080AF608, 0x080AF612, 0x080AF616)] == [
        0x0800E340, 0x0800E430, 0x0800E340, 0x0800C6BC] and halfwords(d, 0x080AF604, 6) == (0x7DA8, 0x210A, 0xF75E, 0xFF12,
                                                                                          0x1C02, 0x7DA8) \
        and halfwords(d, 0x080AF610, 2) == (0x210A, 0xF75E), "the navi init no longer copies +0x0A between the arrays"
    assert halfwords(d, 0x0800E340, 6) == (0xB5C0, 0x1C0E, 0x1C17, 0xF7FF, 0xFFE5, 0x5587) \
        and rom.bl_target(0x0800E346) == 0x0800E314, "0x0800E340 no longer writes 0x0203A330 + side*0x40"
    assert [rom.bl_target(a) for a in (0x0800C6C2, 0x0800C6D8, 0x0800C6E0, 0x0800C6EE)] == [
        0x0800E3DC, 0x0800E3DC, 0x0800E3DC, 0x0800E3DC] and halfwords(d, 0x0800C6DC, 2) == (0x7360, 0x210A) \
        and halfwords(d, 0x0800C6E4, 4) == (0x73E0, 0x20FF, 0x7320, 0x73A0) and halfwords(d, 0x0800C6F2, 2) == (0x7020, 0xBD10), \
        "0x0800C6BC changed"
    said.append(f"{WEAPONS:08X}: the weapon routines' table. 0 is {BUSTER_ROUTINE:#x}, the buster: damage NaviStats +5 "
                "plus 1, the block's +2 to +5, +6, +0xA and +0xC zeroed, action 8. 1 is "
                f"{CHARGED_ROUTINE:#x}, the charged shot: damage (+5 plus 1) times 10, the same zeroed, action 0x24. "
                "0x0800C6BC copies +0x09 to AIData +0xD, +0x0A to +0xF and +0x0C to +0, and 0x0800D624 runs AIData "
                "+0xF's routine. The navi init 0x080AF5CE copies +0x0A from the NaviStats array at 0x0203A130 to the "
                "one at 0x0203A330.")

    sites = []
    for k in range(len(d) // 2 - 1):
        h = struct.unpack_from("<H", d, 2 * k)[0]
        if not 0xF000 <= h < 0xF800 or struct.unpack_from("<H", d, 2 * k + 2)[0] < 0xE800:
            continue
        at = BASE + 2 * k
        if rom.bl_target(at) not in (SET_FLAG, CLEAR_FLAG, TEST_FLAG):
            continue
        # The six halfwords before, farthest first, so that the nearest `movs` to a register is the one kept.
        back = [struct.unpack_from("<H", d, 2 * (k - j))[0] for j in range(6, 0, -1)]
        pairs = {(x >> 8) & 7: x & 0xFF for x in back if x & 0xF800 == 0x2000}
        if pairs.get(0) == 0x1E and pairs.get(1) == 0x30:
            sites.append((rom.bl_target(at), at))
    assert sites == FLAG_SITES, f"flag 0x1E30 is touched at {[(hex(t), hex(a)) for t, a in sites]}"
    assert halfwords(d, 0x080287AE, 4) == (0x0200, 0x4308, 0xB500, 0x4653), "0x080287AE no longer falls into TestEventFlag"
    said.append(f"Flag 0x1E30 is set at 0x{FLAG_SITES[3][1]:08X}, cleared at 0x{FLAG_SITES[1][1]:08X} and "
                f"0x{FLAG_SITES[2][1]:08X}, and tested at 0x{FLAG_SITES[0][1]:08X}, inside IsFlag0x1E30Clear. "
                "0x0802871E, 0x0802874E and 0x080287AE take a bank and an index, and the last falls into TestEventFlag.")

    levels = [rom.u8(BUSTER_LEVELS + n) for n in range(NAVIS + 2)]
    assert levels[:NAVIS] == [3, 1, 2, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 2, 1, 1, 2, 1, 1, 2, 1, 1, 2] \
        and levels[NAVIS] == 1 and rom.u8(BUSTER_LEVELS + NAVIS + 1) == 0 and rom.u8(0x0800C3B8) == 0, \
        "the buster levels changed"
    assert halfwords(d, 0x0800C36C, 4) == (0xB500, 0xF03D, 0xFD7B, 0x4200) \
        and [rom.bl_target(a) for a in (0x0800C37C, 0x0800C388)] == [0x0800E3DC, 0x0800E3DC] \
        and halfwords(d, 0x0800C38C, 12) == (0x2204, 0x2801, 0xBC01, 0xD000, 0x2200, 0x4906, 0x5C89, 0x4348, 0xBD00, 0xB500,
                                            0x2123, 0xF002) and rom.u32(0x0800C3B4) == BUSTER_LEVELS | 1 \
        and halfwords(d, 0x0800C3AA, 3) == (0x2101, 0x4348, 0xBD00) and rom.bl_target(0x0800CA06) == 0x0800C36C, \
        "the buster level routines changed"
    said.append(f"{BUSTER_LEVELS:08X}: 23 bytes for the navis (3 for navi 0, 1 or 2 for the others), a 24th of 1, then 0. "
                "0x0800C36C returns the navi's times 3 when the controller (+0x26) is 1 and times 0 otherwise; 0x0800C39E "
                "times 1. 0x0800C9BC returns 0x0800C36C's for a navi other than 0.")

    assert halfwords(d, 0x08024B4E, 12) == (0xB500, 0xF7FF, 0xFFF7, 0x2100, 0x70C1, 0x8541, 0x2250, 0x5481, 0x43C9, 0x6181,
                                            0x61C1, 0x6201), "the operation state's reset changed"
    said.append("0x08024B4E resets an operation state: +3 and +0x2A to 0, +0x50 to 0, +0x18, +0x1C and +0x20 to -1, "
                "+2 to 0xB4.")
    return said


def write(rom: Rom, out: Path) -> None:
    d, names = rom.data, rom.names()[0]
    with out.open("w", encoding="utf-8") as w:
        w.write("# EXE4.5 (BR4J): the navis and their commands\n\n")
        w.write("Generated from the EXE4.5 ROM by `scripts/exe45_navis.py`. Do not edit by hand. The command names are\n"
                "docs/exe4/navis.md's for the same action numbers; the navis' are the ROM's own strings.\n\n")
        w.write("## 1. The 23 navis\n\nA navi is a number, NaviStats +0x23, 0 to 22. Each table below has one entry a navi, in that order.\n"
                "The names are a list inside the dialogue text; no word in the ROM points at it, and its reader was not found.\n"
                "That the list is the roster is by what it agrees with: navis 1 to 12 are docs/exe4/navis.md's twelve, in its\n"
                "order; navis 13 and 14 are named XXXX and have no sprite, as the two that ROM left out; and every table of\n"
                "navis here ends at 22. Navis 15 to 22 are known by their place in the list alone.\n\n")
        w.write("| Navi | Name | Sprite (category-index) | Command wait, kinds 0 / 1 / 2 | Pause after a command | Sounds |\n")
        w.write("|---|---|---|---|---|---|\n")
        for n in range(NAVIS):
            sprite = f"{d[SPRITES - BASE + 2 * n]:02X}-{d[SPRITES - BASE + 2 * n + 1]:02X}"
            waits = " / ".join(str(d[KIND_WAITS - BASE + 3 * n + k]) for k in range(3))
            w.write(f"| {n} | {names[n]} | {sprite} | {waits} | {d[PAUSE - BASE + n]} | "
                    f"0x{rom.u8(SOUND_A + n):02X}, 0x{rom.u8(SOUND_B + n):02X} |\n")
        w.write("\n- **Sprite.** The pair is read by 0x0800C318; for navi 0 the soul (+0x24) is added to the index unless\n"
                " it is 0xF, so 00-00 stands for MegaMan's own sprites. Navis 13 and 14 have none.\n"
                "- **Command wait.** 0x080B8168 returns the byte for the navi and the kind. In the idle's command routines the\n"
                " counter at op-state +0x30 is compared with it (0x080B80C8, 0x080B8460): the command runs once the counter has\n"
                " reached it, and is added 1 to while it has not.\n"
                "- **Pause.** After a command the navi waits (0x08001392() & 7) plus its byte (0x08024B78); 0x08001392 is a\n"
                " random number getter, its state at 0x02003F6C.\n"
                "- **Sounds.** Ids passed to 0x08017112 at a battle's start (0x080076D4).\n\n")

        w.write("## 2. The commands\n\n")
        w.write("The command system 0x080232A4 takes the kind in its first argument, runs the routine the kind's table names\n"
                "for the navi, then reads the kind's damage halfword and flag byte for the navi. The idle's routines call it\n"
                "at 0x080B80D0, 0x080B83A6, 0x080B8468 and 0x080B85EA when their test of the enemy's position and the wait at\n"
                "op-state +0x30 let them. Kind 0 below is with flag 0x1E30 set; with it clear it is nothing for every navi.\n\n")
        w.write("| Navi | Name | Kind 0 | Kind 1, \"B\" | Kind 2, special | Damage 0 / 1 / 2 | Flags 0 / 1 / 2 |\n")
        w.write("|---|---|---|---|---|---|---|\n")
        for n in range(NAVIS):
            cells = []
            for at, _ in ROUTINE_TABLES:
                r = rom.u32(at + 4 * n) & ~1
                name, ret, fields = COMMANDS[r]
                if 0x41 in fields:
                    extra = f"effect kind {fields[0x41]}"
                else:
                    extra = ", ".join(f"+0x{k:02X} 0x{v:X}" for k, v in fields.items() if k != 0x0B)
                cells.append(f"{name} (0x{r:08X}, returns {ret}{'; ' + extra if extra else ''})")
            dmg = " / ".join(str(rom.u16(t + 2 * n)) for t in DAMAGE_TABLES)
            flags = " / ".join(f"0x{rom.u8(t + n):02X}" for t in FLAG_TABLES)
            w.write(f"| {n} | {names[n]} | {cells[0]} | {cells[2]} | {cells[3]} | {dmg} | {flags} |\n")
        w.write("\n- **Kind 0** is nothing to every navi but WindMan with flag 0x1E30 set: its routine switches the wind on.\n"
                " EXE4's kind 0 (its 0x08022350) is the buster for every navi but WindMan.\n"
                "- **Kind 1, \"B\"**, is the buster (action 8) for every navi but Blues, whose is a guard.\n"
                "- **Kind 2, the special**, is each of navis 1 to 12's own move, and a guard for the rest.\n"
                "- **Damage.** The halfword shifted left by NaviStats +0x2B when the routine returned 0 or 1; 10 when it\n"
                " returned 2 (the buster) and +0x2B is not 0, else the halfword. No store to +0x2B is in the routines read:\n"
                " it may come with a copied NaviStats block, which was not followed.\n"
                "- **Flags.** The byte is added to the operation state's +0x28 as itself times 0x100 unless it has 0x80,\n"
                " when itself less 0x7F is taken from it. +0x28 is capped at 0x4000 and floored at 0.\n"
                "- **The wind routines** (0x08023652, 0x08023670) request no action: with an effect of the other kind at\n"
                " the actor's +0x60 they remove it (0x080AFBE4) first, then create one of theirs (0x080AFB1A) there.\n"
                "- **Five states or two.** Each command runs a state machine chosen from 0x080B8240 by navi and kind. Kinds\n"
                " 0 and 1, and the specials of MegaMan, WindMan, NumberMan and navis 13 to 22, have five states; the\n"
                " specials of the other ten navis have two.\n\n")

        w.write("## 3. The idle and the buster\n\n")
        w.write(f"- **One idle for all.** `[[{DISPATCH:08X} + controller*4] + navi*4]`, the controller from NaviStats +0x26,\n"
                f" names {IDLE:08X} for each of the three controllers and the 23 navis: EXE4.5 has no button idle.\n"
                "- **The idle.** r7 is the side's operation state. A request word with 0x600 starts the queued weapon\n"
                " (0x0800D31C); AIData +0x1C with 0x200 runs 0x080B8678; else it jumps to the state at op-state +0xA of\n"
                " 0x080B7FEC, two states.\n"
                "- **The first state** (0x080B7FF4) runs 0x080248E0, which uses a chip waiting at [0x0800C9A8 + 0x4A],\n"
                " then jumps by op-state +0xB (+6 when that is 0xFF) into 0x080B8044, seven words: three of this module and\n"
                " four of another, 0x08027BBC to 0x08027E98, not read.\n"
                f"- **The buster and the charged shot** are weapon routines 0 and 1 of the table at {WEAPONS:08X}, EXE4's:\n"
                " damage is NaviStats +5 plus 1, ten times that for the charged shot. Which routine is the charged shot is\n"
                " NaviStats +0x0A, copied to AIData +0xF by 0x0800C6BC; the navi init 0x080AF5CE copies +0x0A from the\n"
                " NaviStats array at 0x0203A130 to the battle's at 0x0203A330. What fills the first was not read.\n"
                f"- **The buster level.** A byte a navi at {BUSTER_LEVELS:08X} (a 24th byte, 1, follows the 23): 3 for MegaMan,\n"
                " 1 or 2 for the others, times 3 under controller 1 and times 0 otherwise (0x0800C36C); 0x0800C9BC returns it\n"
                " for a navi other than 0.\n\n")

        w.write("## 4. Not read\n\n")
        w.write("- What the kinds 0, 1 and 2 are to the player: who writes the kind to op-state +7.\n")
        w.write("- The operation state (0x02034EF0, 0x1D0 bytes a side): what adds to the gauge at +0x28. What spends it\n"
                " is the chip confirm (docs/exe45/notes/folder.md).\n")
        w.write("- The idle's other states, and the four routines at 0x08027BBC to 0x08027E98.\n")
        w.write("- NaviStats +0x2B's writers, and each navi's own +5, +6 and +7 (the buster's attack, rapid and charge).\n")
        w.write("- What flag 0x1E30 means. It is set at 0x08044796 and cleared at 0x080446E0 and 0x0804472E, three handlers\n"
                " of a state machine at 0x080446B0; it also orders the Program Advance lists (docs/exe45/rom-map.md).\n")
        w.write("- The folder editor's message text, and whether a battle starts with an empty folder slot\n"
                " (docs/exe45/notes/folder.md has the limits themselves).\n")


def main():
    p = argparse.ArgumentParser(description="Generate docs/exe45/navis.md from the EXE4.5 ROM")
    p.add_argument("--out", type=Path, default=rom_re.DOCS_DIR / "exe45" / "navis.md")
    p.add_argument("--check", action="store_true", help="Run the assertions and print what held")
    args = p.parse_args()
    rom = Rom()
    for line in check(rom):
        print("[OK]", line)
    if args.check:
        return 0
    args.out.parent.mkdir(parents=True, exist_ok=True)
    write(rom, args.out)
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
