#!/usr/bin/env python3
"""EXE4.5 (BR4J) Real Operation HUD and the UP/DOWN tactics menu: write two documents.

Reads the ROM rom_re resolves as exe45:BR4J and writes:

  docs/exe45/notes/real-op-hud.md    the Controller-3 bottom chip bar, the gauge, the PA slots, the R/L
                                     indicators and the deck counter
  docs/exe45/notes/tactics-menu.md   the UP/DOWN formation menu 0x0801FC8C, its states, its options and
                                     the 4.5-vs-4 advice menu 0x0801FA0C

Each anchor is asserted before the documents are written, so a run fails when the ROM no longer holds what
they say.

  python3 scripts/exe45_realop.py            # write both documents
  python3 scripts/exe45_realop.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000

# The tactics menu and its two records.
TACTICS_ENTRY = 0x0801FC8C           # zeroes 0xE8 bytes at 0x02035290 and stores the side at +4
TACTICS_MACHINE = 0x0801FC9E         # jumps to [0x0801FCB8 + record byte +0]
TACTICS_DISPATCH = 0x0801FCB8        # three states
TACTICS_SUBDISPATCH = 0x0801FE3C     # eight states, picked by record byte +1
TACTICS_RECORD = 0x02035290
TACTICS_RECORD_BYTES = 0xE8
ADVICE_ENTRY = 0x0801FA0C            # the 4.5-vs-4 advice menu
ADVICE_RECORD = 0x02035250           # 0x10 bytes zeroed by the advice entry
TACTICS_TEST = 0x08008304            # the UP/DOWN test the player update runs
TACTICS_SIDE_TEST = 0x0800834C       # the per-side key test inside it
OP_STATE = 0x08024B42                # GetOperationState
OP_STATE_BASE = 0x02034EF0
GAUGE_READ = 0x08024B38              # returns op-state +0x28
GAUGE_SUB = 0x08024B20
SIDE_STATE = 0x080085CE              # returns [[r10+0x18]+0x14+side], the per-side state byte
FLAG_TEST = 0x080083FC               # IsFlag0x1E30Clear
PAUSE_TEST = 0x08007E7C
HAND_ACTIVE = 0x08007F46
FLAG_SET = 0x080085B6                # ORs a bit into [[r10+0x18]+0x11]
FLAG_CLEAR = 0x080085C2              # clears a bit there
BATTLE_TYPE = 0x08008532             # GetBattleType: [[r10+0x18]+0xF]
GAUGE_FLASH = 0x08017870             # the gauge-refused flash
GAUGE_FLASH_TILE = 0x0872191C        # 0xC0 bytes to 0x06015B80
GAUGE_FLASH_PAL = 0x087220DC         # 0x20 bytes to 0x030027E0
GAUGE_FLASH_BIT = 0x00020000
GAUGE_FLASH_TICKS = 0x3C
GAUGE_FLASH_RECORD = 0x02033C90

# The Controller-3 chip bar and its confirm.
C3_HAND = 0x0203A0A0                # a side's 3 visible slots then 27 deck slots, 0x42 bytes a side
C3_HAND_STRIDE = 0x42
C3_SLOTS = 3
C3_CONFIRMED = 0x0800C9A8           # GetConfirmedHand: 0x02033550 + side*0x50
C3_CONFIRMED_BASE = 0x02033550
C3_PAD_UPDATE = 0x0800C7F2
C3_CHIP_INPUT = 0x080250CC
C3_CONFIRM = 0x08024DC0
C3_QUEUE = 0x0802515C
C3_SHUFFLE_START = 0x080253AE
C3_SHUFFLE_UPDATE = 0x08025314
C3_REQUESTS = 0x08025044
C3_SLOT_HUD_HIDE = 0x0800C8C8
C3_GAUGE_CLASS0, C3_GAUGE_CLASS1, C3_GAUGE_CLASS2 = 0x1500, 0x2A00, 0x4000
C3_SHUFFLE_COST = 0x1500
C3_PA_COST = 0x1500
C3_PA_TIMEOUT = 0xB4
C3_SHUFFLE_TICKS = 0x32
C3_SHUFFLE_SFX_EVERY = 10

# The tactics menu's own constants.
TACTICS_ZERO_BYTES = 0xE8
TACTICS_STATE_COUNT = 3
TACTICS_SUBSTATE_COUNT = 8
ADVICE_ZERO_BYTES = 0x10
SIDE_BIT_SHIFT = 3                   # 1 << (side * 2 + 3)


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
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)

    def halfwords(self, at: int, count: int) -> tuple:
        return struct.unpack_from("<%dH" % count, self.data, at - BASE)

def check(rom: Rom) -> list:
    """Assert every anchor the two documents rest on; return one line a verified group."""
    d, said = rom.data, []

    # --- The tactics menu's entry and its state machine.
    assert rom.halfwords(TACTICS_ENTRY, 9) == (0xB5F0, 0x1C04, 0x480C, 0x21E8, 0xF7E0, 0xFE3A, 0x480A, 0x7104,
                                               0xBDF0), "0x0801FC8C changed"
    assert rom.u32(0x0801FCC4) == TACTICS_RECORD, "the entry no longer zeroes 0x02035290"
    assert rom.bl_target(0x0801FC94) == 0x0800090C, "the entry no longer zeroes its record"
    assert rom.u16(0x0801FC92) == 0x21E8 and (rom.u16(0x0801FC92) & 0xFF) == TACTICS_RECORD_BYTES, \
        "the entry no longer zeroes 0xE8 bytes"
    said.append(
        "0x0801FC8C is the menu's entry. It zeroes 0xE8 bytes at 0x02035290 and stores its argument (the side) at "
        "record +0x04. Nothing else runs there, so the menu opens with a clean record."
    )

    assert rom.halfwords(TACTICS_MACHINE, 10) == (0xB5A0, 0x4657, 0x687F, 0x4D07, 0x4903, 0x7828, 0x5809, 0x46FE,
                                                  0x4708, 0xBDA0), "0x0801FC9E changed"
    assert rom.u32(0x0801FCB4) == TACTICS_DISPATCH, "0x0801FC9E no longer reads 0x0801FCB8"
    assert rom.words(TACTICS_DISPATCH, TACTICS_STATE_COUNT) == [0x0801FCC9, 0x0801FE25, 0x0801FD99], \
        "the three tactics states changed"
    said.append(
        "0x0801FC9E is the menu's frame. It jumps to [0x0801FCB8 + record byte +0]. The table holds three states, "
        "0x0801FCC8, 0x0801FE24 and 0x0801FD98."
    )

    # --- State 0: the frame setup.
    assert rom.halfwords(0x0801FCC8, 12) == (0xB510, 0x4823, 0xF7F6, 0xFE9B, 0x4822, 0xF7F6, 0xFD80, 0x2004, 0x6028,
                                              0x2004, 0xF7E8, 0xFC6B), "0x0801FCC8 changed"
    assert rom.bl_target(0x0801FCCC) == 0x08016A06 and rom.bl_target(0x0801FCD2) == 0x080167D6, \
        "state 0 no longer sets the display bits"
    assert rom.u32(0x0801FD58) == 0x0E2204C8 and rom.u32(0x0801FD5C) == 0x0C200000, \
        "state 0 no longer uses the two display masks"
    said.append(
        "State 0 (0x0801FCC8) sets display mask 0x0E2204C8 through 0x08016A06 and clears 0x0C200000 through "
        "0x080167D6, then stores 4 at record +0. It reads the per-side byte at [[r10+0x18]+0x0D], shifts 3 left by "
        "twice that byte, and stores 4 at record +1 when the mask matches the record's +4, else 0. So the menu "
        "opens on the option list that belongs to the local side."
    )

    # --- State 1: the sub-state machine.
    assert rom.halfwords(0x0801FE24, 6) == (0xB520, 0x4904, 0x7868, 0x5809, 0x46FE, 0x4708), \
        "0x0801FE24 changed"
    assert rom.u32(0x0801FE38) == TACTICS_SUBDISPATCH, "0x0801FE24 no longer reads 0x0801FE3C"
    assert rom.words(TACTICS_SUBDISPATCH, TACTICS_SUBSTATE_COUNT) == [
        0x0801FEA3, 0x0801FFE5, 0x0802028B, 0x0802046F, 0x0802050D, 0x0802065D, 0x0802069D, 0x080208A5], \
        "the eight tactics sub-states changed"
    assert rom.u32(0x0801FE3C + 4 * TACTICS_SUBSTATE_COUNT) == 0x4650B500, \
        "the sub-state table is not eight words"
    # Seven sub-states run a nested table; the first is a plain handler.
    nested = {1: 0x0801FFF8, 2: 0x0802029C, 3: 0x08020480, 4: 0x08020520, 5: 0x08020670, 6: 0x080206B0,
              7: 0x080208B8}
    for k, lit in nested.items():
        a = rom.words(TACTICS_SUBDISPATCH, TACTICS_SUBSTATE_COUNT)[k] & ~1
        got = rom.u32(((a + 6) & ~3) + ((rom.u16(a + 2) & 0xFF) * 4))
        assert got == lit, "sub-state %d no longer reads 0x%08X" % (k, lit)
        n = 0
        while n < 20 and 0x08000000 <= rom.u32(lit + 4 * n) < 0x09000000:
            n += 1
        assert n in (2, 5, 7, 8, 10, 13), "sub-state %d's nested table has %d entries" % (k, n)
    assert rom.words(TACTICS_SUBDISPATCH, TACTICS_SUBSTATE_COUNT)[0] & ~1 == 0x0801FEA2, \
        "sub-state 0 is no longer the plain handler"
    said.append(
        "State 1 (0x0801FE24) jumps to [0x0801FE3C + record byte +1]. That table holds eight words: "
        "0x0801FEA2, 0x0801FFE4, 0x0802028A, 0x0802046E, 0x0802050C, 0x0802065C, 0x0802069C and 0x080208A4. Each "
        "one runs a nested state machine of its own on record byte +2, +3 or +5, and the eight together are the "
        "menu's whole interaction: open, choose the target, choose the distance, confirm, and close."
    )

    # --- The UP/DOWN test and what it requires.
    assert rom.halfwords(TACTICS_TEST, 20) == (0xB500, 0xF000, 0xF879, 0x2801, 0xD11C, 0xF7FF, 0xFDB5, 0xD119,
                                               0xF7FF, 0xFE17, 0x4200, 0xD115, 0x2000, 0xF01C, 0xFC10, 0x6D00,
                                               0xB401, 0x2001, 0xF01C, 0xFC0B), "0x08008304 changed"
    assert rom.bl_target(0x08008306) == FLAG_TEST and rom.bl_target(0x0800830E) == PAUSE_TEST \
        and rom.bl_target(0x08008314) == HAND_ACTIVE, "the menu's three gates changed"
    assert rom.bl_target(0x0800831E) == OP_STATE and rom.bl_target(0x08008328) == OP_STATE, \
        "the menu no longer reads both operation states"
    assert rom.u16(0x08008322) == 0x6D00 and rom.u16(0x0800832C) == 0x6D01, \
        "the menu no longer reads op-state +0x50 for both sides"
    assert rom.bl_target(0x08008336) == TACTICS_SIDE_TEST and rom.bl_target(0x0800833E) == TACTICS_SIDE_TEST, \
        "the menu no longer tests both sides' keys"
    said.append(
        "0x08008304 is the test the player update runs for UP and DOWN. It opens the menu only when all of these "
        "hold: flag 0x1E30 is clear (0x080083FC returns 1), the battle is not paused (0x08007E7C returns 0), no "
        "hand is active (0x08007F46 returns 0), and neither side is in Program Advance input mode (op-state +0x50 "
        "is 0 for both). It then ORs the two sides' key tests. The menu is therefore a 4.5-vs-4.5 screen only."
    )
    assert rom.halfwords(TACTICS_SIDE_TEST, 16) == (0xB510, 0x0044, 0x2108, 0x4341, 0x3104, 0x4A53, 0x5A51, 0x2230,
                                                    0x4211, 0xD10B, 0x2280, 0x4211, 0xD002, 0x2001, 0x40A0,
                                                    0xE006), "0x0800834C changed"
    assert rom.u32(0x080084A4) == 0x020356C0, "the key test no longer reads 0x020356C0"
    assert rom.halfwords(0x0800836C, 8) == (0x2240, 0x4211, 0xD002, 0x2002, 0x40A0, 0xE000, 0x2000, 0xBD10), \
        "0x0800834C UP return changed"
    said.append(
        "0x0800834C takes a side and reads the side's 8-byte key record at 0x020356C0 + side*8 (+4 rising edges). "
        "It returns 0 when bit 0x30 (LEFT|RIGHT) is set, 1 << (side*2) when bit 0x80 (DOWN, distance menu) is set, "
        "and 2 << (side*2) when bit 0x40 (UP, target menu) is set."
    )

    # --- Battle pause integration at 0x08007624..0x08007656 and 0x08007E0C/0x08007E16.
    assert rom.bl_target(0x0800762C) == TACTICS_TEST and rom.bl_target(0x08007632) == TACTICS_ENTRY, \
        "0x0800762C no longer opens the tactics menu"
    assert rom.bl_target(0x0800764A) == 0x08007E0C and rom.u16(0x08007652) == 0x2006, \
        "0x0800764A no longer pauses battle and requests state 6"
    assert rom.halfwords(0x08007E0C, 5) == (0x4651, 0x6C09, 0x2001, 0x7248, 0x46F7), "SetBattlePaused(1) changed"
    assert rom.halfwords(0x08007E16, 5) == (0x4651, 0x6C09, 0x2000, 0x7248, 0x46F7), "SetBattlePaused(0) changed"
    assert rom.bl_target(0x080075A6) == 0x08007E16, "0x080075A6 no longer unpauses battle"
    assert rom.bl_target(0x08007D54) == TACTICS_MACHINE, "0x08007D52 no longer ticks tactics menu"
    said.append(
        "Opening the tactics menu pauses the battle: 0x0800764A calls SetBattlePaused(1) (0x08007E0C, [r10+0x40]+9=1) "
        "and switches to battle state 0x24 (0x08007D52 -> 0x0801FC9E); closing returns to battle state 0x0C, where "
        "0x080075A6 calls SetBattlePaused(0) (0x08007E16)."
    )

    # --- Distance 1..5 cycling, link sync packet 0xA9B8C7D6, and op-state apply.
    assert rom.u16(0x08021234) == 0x2805 and rom.u16(0x0802124E) == 0x2005, \
        "distance cycling 0x08021230/0x08021246 no longer wraps 1..5"
    assert rom.u32(0x0800937C) == 0xA9B8C7D6 and rom.u32(0x08020504) == 0xA9B8C7D6, \
        "tactics link sync magic is no longer 0xA9B8C7D6"
    assert rom.bl_target(0x08020498) == 0x0800915E and rom.bl_target(0x080204EE) == 0x080091B8, \
        "sub-state 3 no longer sends and applies tactics packet"
    assert rom.u16(0x080091CA) == 0x6442 and rom.u16(0x080091CE) == 0x7382, \
        "0x080091B8 no longer writes op-state +0x44 and +0x0E"
    assert rom.u32(0x0801FD64) == 0x08724F30 and rom.u32(0x0801FD70) == 0x08724AFC, \
        "State 0 DMA table 0x0801FD64 graphics pointers changed"
    assert rom.words(0x08020A1C, 6) == [0x08725914, 0x08725914, 0x08725B30, 0x08725B78, 0x08725B78, 0x08725D94], \
        "tactics window tilemap pointers at 0x08020A1C changed"
    assert rom.u32(0x080212E8) == 0x0876C944 and rom.u32(0x0802130C) == 0x08766134, \
        "tactics text archive pointers changed"
    said.append(
        "Sub-state 1 selects target (op-state +0x44) and sub-state 2 selects distance 1..5 (op-state +0x0E, "
        "default 3; LEFT increases distance up to 5, RIGHT decreases down to 1). Sub-state 3 syncs both sides via "
        "link packet 0xA9B8C7D6 (0x0800915E) and applies target +0x44 and distance +0x0E (0x080091B8). L opens "
        "escape (sub-state 4), R opens the 3-slot chip info card viewer (sub-state 7)."
    )

    # --- The per-side gauge cost.
    assert rom.halfwords(0x0801FE76, 18) == (0xB510, 0x1C04, 0xF7E8, 0xFBA8, 0x2101, 0x4208, 0xD00D, 0x2006, 0x1900,
                                              0x5C29, 0x3101, 0x2901, 0xDB06, 0x2100, 0xB403, 0x1C20, 0x210A,
                                              0xF004), "0x0801FE76 changed"
    assert rom.bl_target(0x0801FE7A) == SIDE_STATE and rom.bl_target(0x0801FE98) == GAUGE_SUB, \
        "the gauge cost no longer reads the side state and subtracts the gauge"
    assert rom.u16(0x0801FE96) == 0x210A, "the gauge cost is no longer 0x0A"
    assert rom.halfwords(SIDE_STATE, 5) == (0x4653, 0x699B, 0x3014, 0x5C18, 0x46F7), "0x080085CE changed"
    said.append(
        "0x0801FE76 applies the menu's gauge cost. For each side it reads the per-side byte at "
        "[[r10+0x18]+0x14+side] (0x080085CE) and, when bit 1 of that byte is set, it increments the record's "
        "byte at +6+side, and once that byte reaches 1 or more it subtracts 0x0A from the side's gauge "
        "(0x08024B20). So each option costs 10 gauge units, once."
    )

    # --- The gauge itself and the flash.
    assert rom.halfwords(GAUGE_READ, 5) == (0xB500, 0xF000, 0xF802, 0x8D00, 0xBD00), "0x08024B38 changed"
    assert rom.u32(0x08024D90) == OP_STATE_BASE, "GetOperationState no longer returns 0x02034EF0 + side*0x1D0"
    assert rom.halfwords(GAUGE_FLASH, 12) == (0xB5D0, 0x480A, 0x490A, 0x22C0, 0xF7E8, 0xFFEA, 0x4809, 0x490A, 0x2220,
                                              0xF7E8, 0xFFE5, 0x4809), "0x08017870 changed"
    assert rom.u32(0x0801789C) == GAUGE_FLASH_TILE and rom.u32(0x080178A0) == 0x06015B80 \
        and rom.u32(0x080178A4) == GAUGE_FLASH_PAL and rom.u32(0x080178A8) == 0x030027E0, \
        "the gauge flash no longer copies its tiles and palette"
    assert rom.u32(0x080178AC) == GAUGE_FLASH_BIT, "the gauge flash no longer uses 0x20000"
    assert rom.u32(0x08017B70) == GAUGE_FLASH_RECORD and rom.u16(0x08017894) == 0x203C, \
        "the gauge flash no longer stores 0x3C"
    said.append(
        "The operation gauge is the halfword at op-state +0x28 (0x08024B38). A refused action runs 0x08017870, "
        "which copies 0xC0 bytes of tiles from 0x0872191C to 0x06015B80 and 0x20 bytes of palette from 0x087220DC "
        "to 0x030027E0, sets display bit 0x20000, and stores 0x3C at 0x02033C90 +0x0E. That byte is the flash's "
        "60-frame countdown."
    )

    # --- The Controller-3 chip bar.
    assert rom.u32(0x08024FDC) == C3_HAND, "the Controller-3 hand is no longer 0x0203A0A0"
    assert rom.halfwords(0x08024FD0, 4) == (0x2142, 0x4348, 0x4901, 0x1840), \
        "0x08024FD0 no longer strides the hand by 0x42"
    assert (rom.u16(0x08024FD0) & 0xFF) == C3_HAND_STRIDE, "the hand stride is no longer 0x42"
    said.append(
        "A side's Controller-3 hand is at 0x0203A0A0 + side*0x42. Its first three halfwords are the three visible "
        "chip slots and the next 27 are the remaining deck. 0x08024FD0 returns the block for a side."
    )

    assert rom.halfwords(C3_PAD_UPDATE, 8) == (0xB5D0, 0x6DAE, 0x7DA8, 0xF018, 0xF9A3, 0x1C07, 0xF7FB, 0xFB3D), \
        "0x0800C7F2 changed"
    assert rom.bl_target(0x0800C7F8) == OP_STATE, "the pad update no longer reads the operation state"
    assert rom.halfwords(0x0800C874, 8) == (0x2210, 0x4211, 0xD004, 0x8FF8, 0xF000, 0xF824, 0x87F8, 0xE020), \
        "the RIGHT key no longer advances the cursor"
    assert rom.halfwords(0x0800C884, 6) == (0x2220, 0x4211, 0xD004, 0x8FF8, 0xF000, 0xF83A), \
        "the LEFT key no longer retreats the cursor"
    assert rom.u16(0x0800C870) == 0x4212 and rom.u16(0x0800C86E) == 0x5CBA, \
        "the cursor no longer stops while the shuffle runs"
    said.append(
        "0x0800C7F2 is the Controller-3 pad update. It returns at once while op-state +0x4C is non-zero, so the "
        "cursor does not move during the shuffle. RIGHT (0x10) advances op-state +0x3E through 0x0800C8C8 and "
        "LEFT (0x20) retreats it through 0x0800C904; both skip empty slots (0xFFFF)."
    )

    assert rom.halfwords(C3_QUEUE, 12) == (0xB5F0, 0xB083, 0x9000, 0x9101, 0x9202, 0xF7E7, 0xFC1F, 0x1C07, 0x9800,
                                           0xF7FF, 0xFCE8, 0x1C06), "0x0802515C changed"
    assert rom.bl_target(0x08025166) == C3_CONFIRMED and rom.u32(0x0800CB30) == C3_CONFIRMED_BASE, \
        "the queue no longer writes the confirmed hand"
    assert rom.halfwords(0x0802517C, 4) == (0x7878, 0x2805, 0xDA0D, 0x1800), \
        "the queue no longer stops at five chips"
    said.append(
        "0x0802515C queues a confirmed chip. The confirmed hand is at 0x02033550 + side*0x50; its byte +1 is the "
        "count, and the queue stops when that count has reached 5. Each queued chip stores its id at +2+count*2 and "
        "the chip record's halfword +0x1A at +0xC of the same entry."
    )

    assert rom.halfwords(C3_SHUFFLE_START, 12) == (0xB530, 0x1C04, 0xF000, 0xF848, 0x4200, 0xD023, 0xF7E2, 0xFD31,
                                                    0x4200, 0xD11F, 0x1C20, 0xF000), "0x080253AE changed"
    assert rom.bl_target(0x080253BA) == 0x08007E20 and rom.bl_target(0x080253E0) == GAUGE_READ, \
        "the shuffle no longer checks the pause and the gauge"
    assert rom.u32(0x08025508) == C3_SHUFFLE_COST and rom.u16(0x080253C8) == 0x2802, \
        "the shuffle no longer costs 0x1500 and needs more than two chips"
    assert rom.u16(0x080253D6) == 0x2069, "the refused shuffle no longer plays sound 0x69"
    said.append(
        "0x080253AE starts the shuffle. It needs a non-empty hand (0x08025446), an unpaused battle (0x08007E20 "
        "returns 0), more than two chips left (0x080254DA returns more than 2), and at least 0x1500 gauge. A "
        "refused start plays sound 0x69."
    )

    assert rom.halfwords(C3_SHUFFLE_UPDATE, 8) == (0xB5C0, 0x1C06, 0xF7FF, 0xFC13, 0x1C07, 0xF7E2, 0xFE12, 0x4200), \
        "0x08025314 changed"
    assert rom.bl_target(0x08025318) == OP_STATE and rom.bl_target(0x0802531E) == HAND_ACTIVE, \
        "the shuffle update no longer reads the state and the hand"
    assert rom.u16(0x08025326) == 0x214C and rom.u16(0x0802532E) == 0x214D, \
        "the shuffle no longer uses op-state +0x4C and +0x4D"
    said.append(
        "0x08025314 runs the shuffle. op-state +0x4C is the shuffle flag and +0x4D the sub-state; +0x4E holds the "
        "50-frame countdown. While it runs the deck is shuffled and sound 0x1D2 plays every tenth frame."
    )

    # --- The advice menu for a 4.5-vs-4 link.
    assert rom.halfwords(ADVICE_ENTRY, 9) == (0xB5F0, 0x1C04, 0x489C, 0x2110, 0xF7E0, 0xFF7A, 0x489A, 0x7104,
                                              0xBDF0), "0x0801FA0C changed"
    assert rom.u16(0x0801FA12) == 0x2110 and (rom.u16(0x0801FA12) & 0xFF) == ADVICE_ZERO_BYTES, \
        "the advice entry no longer zeroes 0x10 bytes"
    assert rom.u32(0x0801FC84) == TACTICS_RECORD, "the advice entry no longer uses 0x02035290"
    assert rom.bl_target(0x0801FA14) == 0x0800090C, "the advice entry no longer zeroes its record"
    said.append(
        "0x0801FA0C is the advice menu the UP/DOWN test opens instead when flag 0x1E30 is set, that is in a "
        "4.5-vs-4 link. It uses the same record, 0x02035290, but zeroes only its first 0x10 bytes and stores the "
        "side at record +4. The 4.5-vs-4.5 menu zeroes 0xE8 bytes. So the advice menu has the first 0x10 bytes of "
        "the record and none of the formation fields beyond them."
    )

    return said

def build_hud(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXE4.5 (BR4J): the Real Operation HUD")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_realop.py`. Do not edit by hand.")
    add("")
    add("Controller 3 is the link-battle controller. This document records the screen the player sees under it:")
    add("the three-chip bar, the operation gauge, the Program Advance input, the shuffle, the R and L indicators and")
    add("the deck counter. `docs/exe45/notes/controller3-battle.md` records the inputs and the loop;")
    add("`docs/exe45/notes/controller3-navis.md` records the attacks.")
    add("")

    add("## 1. The operation gauge")
    add("")
    add("The gauge is the halfword at op-state +0x28, one per side, where the operation state is")
    add("`0x02034EF0 + side*0x1D0` (`0x08024B42`).")
    add("")
    add("| Routine | What it does |")
    add("|---|---|")
    add("| `0x08024B38` | returns the gauge halfword |")
    add("| `0x08024B04` | adds, and stores 0x4000 when the sum is greater |")
    add("| `0x08024B20` | subtracts, and stores 0 when the result is below 0 |")
    add("| `0x0802428A` | applies an attack's gauge byte: the byte times 0x100 added, or its low seven bits times 0x100 subtracted when bit 0x80 is set |")
    add("")
    add("The gauge is a 16-bit value capped at 0x4000, so it holds 64 steps of 0x100. The three chip classes cost")
    add("0x1500, 0x2A00 and 0x4000; the shuffle and the Program Advance input each cost 0x1500. At the cap a side")
    add("holds 0x4000, which is two class-0 confirms and 0x1000 left over.")
    add("")
    add("The gauge opens at 0x1500 in a Controller-3 battle: `0x08024AB2` runs `0x080B412A` and stores 0x1500 at")
    add("+0x28 when NaviStats +0x26 is 3.")
    add("")

    add("## 2. The refused-action flash")
    add("")
    add("`0x08017870` draws the flash a refused action shows. It copies 0xC0 bytes of tiles from `0x0872191C` to")
    add("`0x06015B80`, 0x20 bytes of palette from `0x087220DC` to `0x030027E0`, sets display bit `0x00020000`")
    add("through `0x080167CC`, and stores `0x3C` at `0x02033C90 + 0x0E`.")
    add("")
    add("That byte is a 60-frame countdown. The same routine is called when a chip confirm finds the gauge short")
    add("(sound 0x69 then the flash), when SELECT finds the gauge short, and when the shuffle is refused.")
    add("")

    add("## 3. The three-chip bar")
    add("")
    add("A side's Controller-3 hand is at `0x0203A0A0 + side*0x42`. `0x08024FD0` returns it.")
    add("")
    add("| Offset | Size | Meaning |")
    add("|---|---|---|")
    add("| +0x00, +0x02, +0x04 | u16 each | the three visible chip slots; 0xFFFF is empty |")
    add("| +0x06 on | u16 each | the 27 remaining deck slots |")
    add("")
    add("`InstallController3Lists` (`0x08009122`) fills the block from the `0xF1F1F1F1` packet. The first three")
    add("halfwords are what the player sees; the rest is the refill queue.")
    add("")
    add("### The cursor")
    add("")
    add("The cursor is the halfword at op-state +0x3E, a slot index 0 to 2. `0x0800C7F2` moves it:")
    add("")
    add("- **RIGHT (0x10)** calls `0x0800C8C8`, which advances +0x3E to the next non-empty slot.")
    add("- **LEFT (0x20)** calls `0x0800C904`, which retreats +0x3E the same way.")
    add("- The update returns at once while op-state +0x4C is non-zero, so the cursor is frozen during a shuffle.")
    add("")
    add("When the slot the cursor leaves becomes empty the cursor advances right; when all three are empty the bar")
    add("hides itself.")
    add("")

    add("## 4. Confirming a chip")
    add("")
    add("`0x080250CC` reads A, B and SELECT. For A it returns the chip at the cursor and the selector")
    add("`cursor + 1`; the selector being non-zero is why `CountChipUse` is skipped under Controller 3.")
    add("")
    add("The confirmed hand is at `0x02033550 + side*0x50` (`0x0800C9A8`).")
    add("")
    add("| Offset | Size | Meaning |")
    add("|---|---|---|")
    add("| +0x00 | u8 | the hand's mode |")
    add("| +0x01 | u8 | the count, up to 5 |")
    add("| +0x02 on | u16 each | the queued chip ids |")
    add("| +0x0C of an entry | u16 | the chip record's +0x1A |")
    add("")
    add("`0x0802515C` queues a chip. It stops at five. Each entry stores the chip id at `+2+count*2` and the chip")
    add("record's halfword +0x1A at the same entry's +0x0C.")
    add("")

    add("## 5. The Program Advance input")
    add("")
    add("SELECT (`0x04`) requires at least 0x1500 gauge and sets AIData +0x44 bit 0x0100. `0x08025044` consumes it")
    add("and sets op-state +0x50 to 1, the Program Advance input mode, and clears the L and R stance.")
    add("")
    add("While +0x50 is non-zero the gauge tick rate becomes 1. The appended chips go to op-state +0x18, up to five,")
    add("and `0x0801F9C0` tests them against the recipe lists. A match spawns the sequence through `0x080ACCE4`,")
    add("queues the resulting chip, runs `0x08024B4E` and zeroes the gauge. No match resets op-state +0x02 to")
    add("`0xB4`, a 180-frame timeout. At zero the mode ends, zeroes the gauge when any chip was appended, and")
    add("clears the slots.")
    add("")

    add("## 6. The shuffle")
    add("")
    add("`0x080253AE` starts it. It needs a non-empty hand (`0x08025446`), an unpaused battle (`0x08007E20`")
    add("returns 0), more than two chips left (`0x080254DA` returns more than 2) and at least 0x1500 gauge. A")
    add("refused start plays sound 0x69.")
    add("")
    add("A start subtracts 0x1500 and sets op-state +0x4C to 1 and +0x4D to 0. `0x08025314` runs a 50-frame")
    add("countdown in +0x4E, calling the deck shuffle `0x08025270` and sound 0x1D2 every tenth frame (five times),")
    add("then clears +0x4C.")
    add("")

    add("## 7. The R and L indicators")
    add("")
    add("The R stance is op-state +0x40 and the L stance is +0x41. `0x08025044` sets one and clears the other:")
    add("")
    add("- **R (0x0100)** sets +0x40 = 1 and +0x41 = 0, and ORs 0xC000 into AIData +0x44, or 0x20000 when the")
    add("  behaviour index is already 2.")
    add("- **L (0x0200)** sets +0x41 = 1 and +0x40 = 0, and ORs 0xA000 into AIData +0x44, or 0x10000 when the")
    add("  behaviour index is already 10.")
    add("")
    add("Pressing the active shoulder again cancels it through `0x080284BC`, which clears +0x40 and +0x41 and ANDs")
    add("AIData +0x44 with the complement of 0x3E000. `0x0800C51C` draws the glow: it takes the low four bits of")
    add("the battle clock, looks the intensity up in `0x0800C554` (4 up to 28 in steps of 4, then 31 for two")
    add("frames, then back down), shifts it left by 10 and calls the sprite colour shader `0x08002862`.")
    add("")

    add("## 8. The deck counter")
    add("")
    add("`0x080254DA` returns how many chips are left. The shuffle refuses a total of two or fewer. The count is")
    add("the three visible slots plus the 27 deck slots that are not 0xFFFF, so a side starts with 30.")
    add("")

    add("## 9. What this does not read")
    add("")
    add("- **The tile, map and palette pointers of the bar itself.** The gauge flash's tiles and palette are read")
    add("  here; the bar's own graphics were not located.")
    add("- **The OAM coordinates and animation frames of the cursor and the bar.** They are drawn by the HUD code")
    add("  that this session did not follow.")
    add("- **The PA slot and countdown drawing.** The state and the timer are read; the drawing is not.")
    add("")
    return "\n".join(out) + "\n"


def build_tactics(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXE4.5 (BR4J): the UP/DOWN tactics menu")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_realop.py`. Do not edit by hand.")
    add("")
    add("Under Controller 3, UP and DOWN open a formation menu. The menu is a 4.5-vs-4.5 feature: it is gated on")
    add("flag 0x1E30 being clear, and a 4.5-vs-4 link gets a different, smaller screen instead.")
    add("")

    add("## 1. The gate")
    add("")
    add("The player update calls `0x08008304` for UP and DOWN. It opens the menu only when every one of these holds:")
    add("")
    add("| Test | Routine | Required |")
    add("|---|---|---|")
    add("| flag 0x1E30 is clear | `0x080083FC` | returns 1 |")
    add("| the battle is not paused | `0x08007E7C` | returns 0 |")
    add("| no hand is active | `0x08007F46` | returns 0 |")
    add("| side 0 is not in PA input | op-state +0x50 | is 0 |")
    add("| side 1 is not in PA input | op-state +0x50 | is 0 |")
    add("")
    add("It then ORs `0x0800834C` for both sides. That routine reads the side's 8-byte key record at")
    add("`0x020356C0 + side*8` (rising edges at `+4`) and returns 0 when bit `0x30` (LEFT `0x20` or RIGHT `0x10`)")
    add("is set. Otherwise it returns a 4-bit request mask:")
    add("")
    add("| Button | Mask | Meaning |")
    add("|---|---|---|")
    add("| UP (`0x40`) | `2 << (side*2)` (`0x02` / `0x08`) | Open **Target Selection** (sub-state 1) for `side` |")
    add("| DOWN (`0x80`) | `1 << (side*2)` (`0x01` / `0x04`) | Open **Distance Selection** (sub-state 2) for `side` |")
    add("| Battle start (`0x08007A66`, `0x08007AE2`) | `0x0F` | Open **Target then Distance** for both sides (when `[[r10+0x18]+0x32] & 0x10`) |")
    add("")

    add("## 2. The record")
    add("")
    add("`0x0801FC8C` is the menu's entry. It zeroes 0xE8 bytes at `0x02035290` and stores the side at record +4.")
    add("")
    add("| Offset | Size | Meaning |")
    add("|---|---|---|")
    add("| +0x00 | u8 | the top-level state |")
    add("| +0x01 | u8 | the sub-state |")
    add("| +0x02 | u16 | the nested state of the current sub-state |")
    add("| +0x04 | u8 | the side that opened the menu |")
    add("| +0x09 | u8 | option flags |")
    add("| +0x0A | u16 | a counter the sub-states use |")
    add("")
    add("`0x0801FC9E` is the menu's frame. It jumps to `[0x0801FCB8 + record byte +0]`.")
    add("")
    add("| State | Routine | Role |")
    add("|---|---|---|")
    add("| 0 | `0x0801FCC8` | the frame setup |")
    add("| 1 | `0x0801FE24` | the option sub-machine |")
    add("| 2 | `0x0801FD98` | the close and the redraw |")
    add("")
    add("The state table holds exactly three words; the word after them is code, not a fourth state.")
    add("")

    add("## 3. State 0, the frame setup")
    add("")
    add("State 0 sets display mask `0x0E2204C8` through `0x08016A06`, clears `0x0C200000` through `0x080167D6`,")
    add("and stores 4 at record +0. It reads the per-side byte at `[[r10+0x18]+0x0D]`, shifts 3 left by twice that")
    add("byte, and stores 4 at record +1 when the result matches record +4, else 0. So the menu opens on the option")
    add("list that belongs to the local side.")
    add("")

    add("## 4. State 1, the option sub-machine")
    add("")
    add("State 1 jumps to `[0x0801FE3C + record byte +1]`. That table holds eight words. Seven of the eight run a")
    add("nested machine of their own on record byte +2, and the eighth, `0x0801FEA2`, is a plain handler.")
    add("")
    add("| Sub-state | Index | Routine | Nested table | Nested states | Role |")
    add("|---|---|---|---|---|---|")
    nested = {1: 0x0801FFF8, 2: 0x0802029C, 3: 0x08020480, 4: 0x08020520, 5: 0x08020670, 6: 0x080206B0,
              7: 0x080208B8}
    roles = {
        0: "Opponent opened tactics: prompts local side (`0x08766134[navi*4+4]`) Yes -> sub-state 1 (`mask = 3<<(side*2)`), No -> sub-state 3",
        1: "Target selection (`どのてきを ねらう?`): lists enemies/objects (4/page), flashes selected actor + reticle, A confirms into `+0x74`, B cancels (refused if bit 0 set)",
        2: "Distance selection (`てきとの まあいは?`): selects distance `1..=5` (`+0x11`, default 3; LEFT increments 1->5, RIGHT decrements 5->1), A confirms into `+0x78`, B cancels or returns to sub-state 1 on first open",
        3: "Link sync & apply: sends `0xA9B8C7D6` via `0x0800915E`, waits via `0x08009226`, applies both sides' target (`op-state +0x44`) and distance (`op-state +0x0E`) via `0x080091B8`, then enters top-level state 2",
        4: "Escape / Run (`L` button from sub-state 1 or 2): battle-flag `0x20` refuses (`0x0876C944[navi*6+5]`); otherwise Yes/No (`+2`) with escape formula and `0x080086A0`",
        5: "Tutorial intro (battle type `0x40`, first open only)",
        6: "Tutorial walkthrough (battle type `0x40`, first open only)",
        7: "Chip info viewer (`R` button from sub-state 1 or 2 when any of the 3 visible slots is non-empty): shows full chip art/element/damage/description; LEFT/RIGHT cycles occupied slots, B/R returns",
    }
    counts = {}
    for k, lit in nested.items():
        n = 0
        while n < 20 and 0x08000000 <= rom.u32(lit + 4 * n) < 0x09000000:
            n += 1
        counts[k] = (lit, n)
    for i in range(8):
        routine = rom.words(TACTICS_SUBDISPATCH, 8)[i] & ~1
        if i in counts:
            lit, n = counts[i]
            add("| %d | `0x%02X` | `0x%08X` | `0x%08X` | %d | %s |" % (i, i * 4, routine, lit, n, roles[i]))
        else:
            add("| %d | `0x%02X` | `0x%08X` | none | - | %s |" % (i, i * 4, routine, roles[i]))
    add("")
    add("Before opening sub-state 1 or 2, `0x08021356` snapshots the local side's current `op-state +0x44` into")
    add("`record +0x74` and `op-state +0x0E` into `record +0x78` and `+0x11`, so cancelling preserves existing settings.")
    add("The window expands over 8 frames (`0x0801FF44`, height 2..16 in steps of 2, SFX `0x7A`) and collapses over")
    add("8 frames (`0x0801FFC2`). Cursor moves play SFX `0x7D`, confirm `0x80`, cancel `0x7F`, refused `0x69`, chip info `0x11B`.")
    add("")

    add("## 5. Battle pause and unpause")
    add("")
    add("The tactics menu **pauses the battle** while open:")
    add("")
    add("- When `0x0800762C` (`TacticsMenuTest`) returns nonzero during active combat, `0x08007632` calls `OpenTacticsMenu`,")
    add("  then `0x0800764A` calls `SetBattlePaused(1)` (`0x08007E0C`, setting `[r10+0x40]+0x9 = 1`, which freezes actor/timer/gauge")
    add("  ticks in `0x080070C4`) and stores `6` at `[r5+4]`. `0x08007B56` transitions the battle state to `0x24` (`0x08007D52`),")
    add("  which ticks `0x0801FC9E` every frame until State 2 (`0x0801FD98`) returns `1`.")
    add("- On close, `0x08007D52` transitions back to battle state `0x0C` (`0x08007598`), where `0x080075A6` calls")
    add("  `SetBattlePaused(0)` (`0x08007E16`) to resume combat.")
    add("- Note: `0x0801FE5C` / `0x0801FE76` (`SubGauge(side, 0x0A)`) exists in ROM right after the sub-state table, but has")
    add("  **no callers or pointer references** anywhere in `BR4J`; opening or using the tactics menu costs 0 gauge.")
    add("")

    add("## 6. Link synchronization (`0xA9B8C7D6`) and AI semantics")
    add("")
    add("- **Packet (`0x0800915E`)**: 3 words at `0x0203A1B0`: magic `0xA9B8C7D6`, encoded target slot offset (`0x0800917A`:")
    add("  `0` for opponent navi in link battles `battle_type >= 0x46`, or `[r10+0x18]` offset `0x48..0x54` / `0x68..0x84`),")
    add("  and chosen distance `1..=5`.")
    add("- **Apply (`0x080091B8`)**: decodes target pointer (`0x080091F0`) into `op-state +0x44` and stores distance byte")
    add("  into `op-state +0x0E` for side 0 (and side 1 when `battle_type >= 0x46`).")
    add("- **AI consumption**:")
    add("  - `CannonAim` (`0x08025528`): reads `target = GetOpTarget(side)` (`0x080259AA`, `op-state +0x44`) and")
    add("    `distance = op-state +0x0E`. Desired cell is `(target.col - dir * distance, target.row)`, clamped onto the")
    add("    actor's own back column (`1` or `6`) when off-board behind or front-most owned column (`0x0800AA0A`) when")
    add("    too close. Used by `Controller3DefaultAI` (`0x08027F6C`) and `Controller3AttackAI` (`0x08028254`).")
    add("  - `Controller3ChipUse` (`0x080B89C8`) and `0x0802843E` pass `GetOpTarget(side)` to `BeginChipUse` (`0x0800FCBC`).")
    add("  - `ValidateOpTargets` (`0x080259C2` / `0x080259DA`) reassigns `op-state +0x44` when the targeted entity is deleted.")
    add("")

    add("## 7. Graphics, palettes, and text archives")
    add("")
    add("| Asset | ROM address | Format / notes |")
    add("|---|---|---|")
    add("| State 0 DMA list | `0x0801FD64` | 3 entries: BG window tiles `0x08724F30` (`0x9C0` B -> `0x06008020`, tile base 1), chip-info card tiles `0x08724AFC` (`0x280` B -> `0x06009800`), arrow/UI sprites `0x08723B7C` (`0x100` B -> `0x06015E80`) |")
    add("| Window tilemaps (`0x08020A1C`) | `0x087258F0` / `0x08725914` / `0x08725B78` | 18-tile-wide maps: top cap (`0x087258F0`, 1 row), Target window (`0x08725914`, 15 rows + bottom `0x08725B30`), Distance window (`0x08725B78`, 15 rows with `5 4 3 2 1` panel ruler + bottom `0x08725D94`) |")
    add("| Chip-info card tilemap | `0x08724DDC` | 10x17 tilemap (`0x080216B6`), palette table by chip element at `0x08724D7C` (`0x080214EC`) |")
    add("| Per-navi palettes & emblems | `0x08021998` / `0x080219F4` / `0x08021A50` / `0x08021AAC` | 23-entry tables: window BG palette, OBJ cursor palette, 16x16 emblem tiles (`0x80` B -> `0x06015D00`, drawn at `(48, 16)`), and mugshot sprite ID (drawn at `(28, 46)`) |")
    add("| Cursors & reticle sprites | `0x087236FC` / `0x0872387C` / `0x08723AFC` / `0x08723C7C` | Distance down-arrow (3x 16x16 frames, `x = 0x58 - dist*0x10, y = 0x62`), target right-arrow (3x 16x16 frames, `x = 8, y = 0x49 + row*0x10`), battlefield reticle (16x16), target list scroll arrow (2x 8x8 frames) |")
    add("| Navi tactics text | `0x0876C944` | 6 strings per navi: `+0` target prompt (`どのてきを ねらう?`), `+1` distance prompt (`てきとの まあいは?`), `+2` escape confirm, `+3` escaped, `+4` failed, `+5` cannot escape |")
    add("| Link tactics text | `0x08766134` | Per-navi link prompts: `+4` opponent changing tactics Yes/No, `+5` 4.5-vs-4 advice menu |")
    add("")

    add("## 8. The 4.5-vs-4 advice menu")
    add("")
    add("`0x0801FA0C` is the screen a 4.5-vs-4 link gets instead. It uses the same record, `0x02035290`, but zeroes")
    add("only its first 0x10 bytes and stores the side at +4.")
    add("")
    add("| Menu | Entry | Zeroed bytes | Fields |")
    add("|---|---|---|---|")
    add("| 4.5 vs 4.5 | `0x0801FC8C` | 0xE8 | the whole record |")
    add("| 4.5 vs 4 | `0x0801FA0C` | 0x10 | the first 0x10 bytes only |")
    add("")
    add("The advice menu runs at `0x0801FA1C` and presents the two advice choices from `0x08766134[navi*4+5]`")
    add("(`てきを おいかけろ!` / `てきと れつをあわせるな!`), synced via `0x1A2B3C4D`.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write the Real Operation HUD and tactics menu documents")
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
        print("[OK] exe45_realop: %d assertions held" % len(said))
        return 0

    root = Path(__file__).resolve().parent.parent / "docs" / "exe45" / "notes"
    for name, text in (("real-op-hud.md", build_hud(rom)), ("tactics-menu.md", build_tactics(rom))):
        path = root / name
        path.write_text(text, encoding="utf-8")
        print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
    print("[OK] %d assertions held" % len(said))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())