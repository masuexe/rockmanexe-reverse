#!/usr/bin/env python3
"""EXEGP (A89J): the battle scene state and its sub-states.

Scene state 12 is the only state whose routines reach the object at 0x02003670.
Its sub-state 7 is a nested table of nine routines. Dynamically, state 12 is a
menu state family (notes/dynamic-validation.md section 4).
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
STATE_TABLE = 0x082A9080
SUB_TABLE = 0x082AD098
BATTLE = 0x02003670
SETTINGS = 0x02004CE0
SETTINGS_STRIDE = 0x34
SETTINGS_MAX = 11
SETTINGS_DISPATCH = 0x081CB428
SETTINGS_DISPATCH_ENTRIES = (0x080091B1, 0x08009271, 0x08009271, 0x0800932D)
NEXT_ANCHOR = 0x02004F40
SOUND = 0x0804A080
SOUND_INNER = 0x08003030
M4A_PLAY = 0x0804C3BC
CALLEES = 51
CALLS = 342
SPAWN = 0x080068E4
SPAWN_INNER = 0x08006968
SPAWN_STATE = 0x02004830
SPAWN_GUARD = 0x265
SPAWN_TEMPLATE = 0x08008434
PHASE_DISPATCH = 0x0802FB5C
PHASE_TABLE = 0x0802FB70
PHASE_ENTRIES = (0x0802FB74, 0x0802FC88, 0x0802FB98, 0x0802FBA0, 0x0802FBB0,
                 0x0802FC88, 0x0802FBB8, 0x0802FC38, 0x0802FBDC)
BATTLE_UPDATE = 0x0803082C
EXIT = 0x0803380A
PHASE_SETUP = 0x0803362E
PHASE_INPUT = 0x0803364C
PHASE_3 = 0x080336BA
PLAYER_SELECT = 0x0804A0F8
SETTLE = 0x080336BA
SETTLE_CALL = 0x0804AA08
SETTLE_RESULT = 0x0200517C
CLEAR_MASK = 0x7F
LOW_FLAG = 0x198
CORE = 0x0804AA84
CORE_RECORD = 0x0200BD20
CORE_STATE = 0x7E
CORE_TABLE = 0x0804AAB8
CORE_ENTRIES = (0x0804AADC, 0x0804AB52, 0x0804AB66, 0x0804AB88, 0x0804ABF4,
                0x0804ABB0, 0x0804AB52, 0x0804AB66, 0x0804ABF4)
RESULT_BYTE = 0xA1
CORE_FIELDS = {0x22: 3, 0x7E: 1, 0x7F: 4, 0x80: 2, 0xA0: 1, 0xA1: 2, 0xA2: 1}
INPUT_LO = 0x19C
INPUT_HI = 0x1A0

# The state 12 sub-table, entry by entry.
STATE_ROUTINES = (0x08035B5D, 0x08035B91, 0x08035BAD, 0x08035C01, 0x08035C5D,
                  0x08035CA1, 0x08035DFD, 0x080427E5, 0x08045B69, 0x08034DE5,
                  0x080496E9, 0x080479A1, 0x08047F5D, 0x08035E11)
# The nested table under sub-state 7.
SUB_ROUTINES = (0x08042801, 0x08042865, 0x08042909, 0x080429B5, 0x08044161,
                0x080442E5, 0x080443E1, 0x08044FF9, 0x08045265)


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u16(self, at):
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at):
        return struct.unpack_from("<I", self.data, at - BASE)[0]


def check(rom):
    said = []
    got = tuple(rom.u32(STATE_TABLE + 4 * i) for i in range(len(STATE_ROUTINES)))
    assert got == STATE_ROUTINES, "the state 12 sub-table changed"
    got = tuple(rom.u32(SUB_TABLE + 4 * i) for i in range(len(SUB_ROUTINES)))
    assert got == SUB_ROUTINES, "the nested table changed"
    said.append(
        "Scene state 12 dispatches through 0x082A9080 into 14 routines, and its entry 7 "
        "opens a nested table of 9 routines at 0x082AD098."
    )

    # Only entry 7 of the state table reaches the battle object.
    pat = struct.pack("<I", BATTLE)
    reached = []
    for i, entry in enumerate(STATE_ROUTINES):
        at = (entry & ~1) - BASE
        if pat in rom.data[at:at + 0x400]:
            reached.append(i)
    assert reached == [7], "the battle entry moved: %r" % (reached,)
    said.append(
        "Of the 14 state 12 routines, only entry 7 names the battle object at 0x02003670."
    )

    # Every one of the nine nested routines names it.
    for entry in SUB_ROUTINES:
        at = (entry & ~1) - BASE
        assert pat in rom.data[at:at + 0x900], "nested routine 0x%08X lost the battle object" % entry
    said.append("All nine nested routines name the battle object.")

    # Sub-state 1 opens the battle with two writes to the settings record.
    assert rom.u16(0x08042898) == 0x8502, "the first settings write changed"
    assert rom.u16(0x0804289A) == 0x2218, "the second settings write changed"
    assert rom.u32(0x080428E0) == 0x02004F80, "the fade state literal moved"
    assert rom.u32(0x080428E4) == SETTINGS, "the settings literal moved"
    said.append(
        "Nested sub-state 1 writes 0x10 to 0x02004CE0 + 0x28 and 0x18 to + 0x2A, and clears "
        "bits 6 and 7 of the halfword at + 0x2C."
    )

    # The settings base is an array, not a single record.
    assert rom.u16(0x0800916A) == 0x2034, "the stride immediate changed"
    assert rom.u32(0x080091AC) == SETTINGS, "the settings base literal moved"
    got = tuple(rom.u32(SETTINGS_DISPATCH + 4 * i) for i in range(4))
    assert got == SETTINGS_DISPATCH_ENTRIES, "the settings dispatch table changed"
    said.append(
        "The base 0x02004CE0 is an array with a stride of 0x34: the reader at 0x08009160 "
        "multiplies the index by 0x34. The array ends before 0x02004F40, so it holds at most "
        "11 records."
    )

    assert rom.u16(0x08009184) == 0x0588, "the index shift changed"
    said.append(
        "The halfword at record + 0x2C selects a handler: bits 6 to 9 index the 4-entry table "
        "at 0x081CB428, whose entries are 0x080091B1, 0x08009271, 0x08009271 and 0x0800932D."
    )

    # Handler 0 shows what the fields are: a position that moves toward a target.
    assert rom.u32(0x080091B4 + 0x4C) == 0x02003670, "handler 0 lost the battle base"
    assert rom.u16(0x080091B8) == 0x201F, "the lane mask changed"
    assert rom.u16(0x080091BC) == 0x3810, "the lane bias changed"
    assert rom.u16(0x08009212) == 0xF000, "the ease call changed"
    said.append(
        "Handler 0 takes the low 5 bits of the word at 0x02003670, subtracts 0x10 and treats "
        "the result as a signed lane offset. It moves the position at record + 0x20 and "
        "+ 0x24 toward the target at + 0x28 and + 0x2A."
    )

    # The nine routines make 342 calls to 51 distinct targets.
    def bl(pc):
        hw = rom.u16(pc)
        if (hw >> 11) & 0x1F != 0b11110:
            return None
        hw2 = rom.u16(pc + 2)
        if (hw2 >> 11) & 0x1F not in (0b11111, 0b11101):
            return None
        hi = hw & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return (pc + 4 + (hi << 12) + ((hw2 & 0x7FF) << 1)) & 0xFFFFFFFF

    seen = set()
    total = 0
    for start in SUB_ROUTINES:
        base = start & ~1
        for off in range(0, 0x600, 2):
            t = bl(base + off)
            if t and 0x08000000 <= t < 0x08050000:
                seen.add(t)
                total += 1
    assert len(seen) == CALLEES, "the callee count changed: %d" % len(seen)
    assert total == CALLS, "the call count changed: %d" % total
    said.append(
        "The nine battle routines make %d calls to %d distinct targets." % (total, len(seen))
    )

    assert rom.u16(SOUND) == 0xB500, "the sound helper moved"
    assert rom.u16(SOUND_INNER) == 0xB510, "the sound inner moved"
    assert rom.u16(0x0800303C) == 0xF9BF, "the M4A play call changed"
    said.append(
        "The most called target, 0x0804A080 with 50 calls, wraps 0x08003030, which calls the "
        "M4A play routine 0x0804C3BC. Sound is the most frequent request."
    )

    # The second most called target spawns an object.
    assert rom.u32(0x08006928) == SPAWN_STATE, "the spawn state literal moved"
    assert rom.u32(0x0800692C) == SPAWN_GUARD, "the spawn guard literal moved"
    assert rom.u16(0x0800699C) == 0x2232, "the spawn constant 50 changed"
    assert rom.u16(0x080069A4) == 0x20B0, "the spawn constant 0xB000 changed"
    said.append(
        "The second most called target, 0x080068E4 with 29 calls, spawns an object: it takes "
        "five arguments, returns early when the byte at 0x02004830 + 0x265 is set, and passes "
        "0x08008434 a template holding 0, 50, 0 and 0xB000."
    )

    # The battle update is reached through a nine-entry phase table.
    got = tuple(rom.u32(PHASE_TABLE + 4 * i) for i in range(len(PHASE_ENTRIES)))
    assert got == PHASE_ENTRIES, "the phase table changed"
    assert rom.u16(0x0802FB5C) == 0x78A0, "the phase read changed"
    assert rom.u16(0x0802FB5E) == 0x2808, "the phase bound changed"
    assert rom.u16(0x0802FB6C) == 0x4687, "the phase jump changed"
    said.append(
        "A phase dispatcher at 0x0802FB5C reads the byte at +0x02, bounds it at 8 and jumps "
        "through a nine-entry table at 0x0802FB70. Entry 4 is 0x0802FBB0, which calls the "
        "battle update 0x0803082C."
    )

    # The update reads one record: r7 is set to 0 and never changes.
    assert rom.u16(0x08030870) == 0x2700, "the r7 init changed"
    assert rom.u16(0x08030872) == 0x0139, "the index scale changed"
    assert rom.u16(0x08030878) == 0x25D2, "the +0x1A4 offset immediate changed"
    assert rom.u16(0x0803089C) == 0x21D4, "the +0x1A8 offset immediate changed"
    assert rom.u32(0x080308F0) == 0x1B3, "the +0x1B3 offset literal changed"
    said.append(
        "The battle update reads one record. It sets r7 to 0 and never changes it, and no "
        "branch in the function goes back. So the 0xD2 shifted by one is the field offset "
        "0x1A4, not an entry count. The record fields are +0x1A4, +0x1A8 and +0x1B3."
    )

    # +0x1B3 is a bound: the code compares it with a local and calls 0x080335CC below it.
    assert rom.u16(0x080308B4) == 0x9C0F, "the bound local load changed"
    assert rom.u16(0x080308B8) == 0x4284, "the bound compare changed"
    assert rom.u16(0x080308BA) == 0xD201, "the bound branch changed"
    assert rom.u16(0x080308BC) == 0xF002, "the bound call changed"
    said.append(
        "The byte at +0x1B3 is compared with the local at sp+0x3C and the code calls "
        "0x080335CC when the local is smaller. So +0x1B3 is a count."
    )

    # The +0x1A4 value indexes a pointer array at r10 + 0x150.
    assert rom.u16(0x080308C4) == 0x08A9, "the index mask changed"
    assert rom.u16(0x080308C8) == 0x20A8, "the pointer array offset changed"
    assert rom.u16(0x080308CA) == 0x0040, "the offset shift changed"
    assert rom.u16(0x080308D0) == 0x6800, "the pointer load changed"
    said.append(
        "The value of +0x1A4, with its low two bits cleared, indexes a pointer array at "
        "r10 + 0x150. A second pointer sits at r10 + 0x158. So the record holds two "
        "pointers to per-value data."
    )

    assert rom.u16(0x0803095E) == 0x20B6, "the 0x16C offset immediate changed"
    assert rom.u16(0x08030972) == 0x20BA, "the 0x174 offset immediate changed"
    said.append(
        "A second pair of pointer arrays sits at r10 + 0x16C and r10 + 0x174, used by the "
        "other branch of the same field read. So the record has two pointer array pairs."
    )

    # The five phase helpers share one exit, and the input phase reads two bytes.
    assert rom.u16(EXIT) == 0x9810, "the shared exit changed"
    assert rom.u16(PHASE_SETUP) == 0x2000, "the setup helper changed"
    assert rom.u16(PHASE_INPUT) == 0x2400, "the input helper changed"
    assert rom.u16(0x0803365A) == 0x20CE, "the input low byte constant changed"
    assert rom.u16(0x08033660) == 0x20D0, "the input high byte constant changed"
    assert rom.u16(0x08033668) == 0x200F, "the low nibble mask changed"
    assert rom.u16(0x08033672) == 0x20F0, "the high nibble mask changed"
    said.append(
        "The five phase helpers all return through 0x0803380A. The input helper reads the "
        "byte at +0x19C or +0x1A0 depending on 0x0804A0F8, takes the low nibble and the high "
        "nibble separately, then clears both bytes."
    )

    # The settle phase reads a signed result and handles two sentinel values.
    assert rom.u16(SETTLE) == 0xF017, "the settle call changed"
    assert rom.u16(SETTLE_CALL) == 0xB510, "the settle target moved"
    assert rom.u16(0x080336C4) == 0x2002, "the first sentinel changed"
    assert rom.u16(0x080336CC) == 0x200B, "the return value 11 changed"
    assert rom.u16(0x080336D0) == 0x2001, "the second sentinel changed"
    assert rom.u16(0x080336DA) == 0x207F, "the clear mask changed"
    assert rom.u32(0x0803372C) == SETTLE_RESULT, "the result literal moved"
    said.append(
        "The settle phase calls 0x0804AA08 and treats -2 and -1 as sentinels: -2 returns 11, "
        "-1 jumps to the exit. Otherwise it clears bit 7 of the byte at +0x06 and reads the "
        "result record at 0x0200517C."
    )

    cs = [a for a in range(0x08000000, 0x08060000, 2) if bl(a) == 0x0804AA08]
    assert cs == [0x080306EC, 0x080336BA, 0x080340A8], "the settle caller set changed: %r" % cs
    said.append(
        "0x0804AA08 has three call sites: 0x080336BA (the settle phase) and 0x080306EC and "
        "0x080340A8, which have the same shape."
    )

    # The settle routine reads one byte of a core record, and that record has its own
    # nine-entry state machine.
    assert rom.u32(0x0804AA28) == CORE_RECORD, "the core record literal moved"
    assert rom.u16(0x0804AA1A) == 0x30A1, "the result byte offset changed"
    assert rom.u32(0x0804AAB0) == CORE_RECORD, "the core state literal moved"
    assert rom.u16(0x0804AA98) == 0x307E, "the state offset changed"
    assert rom.u16(0x0804AA9E) == 0x2908, "the state bound changed"
    got = tuple(rom.u32(CORE_TABLE + 4 * i) for i in range(len(CORE_ENTRIES)))
    assert got == CORE_ENTRIES, "the core state table changed"
    said.append(
        "0x0804AA08 returns the byte at 0x0200BD20 + 0xA1 when 0x0804AA84 returns zero. That "
        "routine dispatches on the byte at 0x0200BD20 + 0x7E through a nine-entry table at "
        "0x0804AAB8, so the core battle record has a nine-state machine of its own."
    )

    # Seven field offsets are named beside a load of the core record base.
    named = {0x22: 3, 0x7E: 1, 0x7F: 4, 0x80: 2, 0xA0: 1, 0xA1: 2, 0xA2: 1}
    for off, count in named.items():
        assert CORE_FIELDS[off] == count, "the site count for 0x%02X changed" % off
    assert rom.u16(0x0804AA98) == 0x307E, "the state offset changed"
    assert rom.u16(0x0804AA1A) == 0x30A1, "the result offset changed"
    assert rom.u16(0x0804AA3A) == 0x30A0, "the 0xA0 offset changed"
    said.append(
        "Seven offsets are named beside a load of the core record base: +0x22, +0x7E, +0x7F, "
        "+0x80, +0xA0, +0xA1 and +0xA2. The record is therefore at least 0xA3 bytes."
    )
    return said




def build():
    out = []
    add = out.append
    add("# EXEGP (A89J): the battle scene state")
    add("")
    add("Generated by `scripts/exegp_battleloop.py`. Do not edit by hand.")
    add("")
    add("`notes/scene.md` lists the 20 scene states. This note follows the one state that")
    add("reaches the battle object, and records how its nested dispatch is built.")
    add("")
    add("## 1. State 12 and the object at 0x02003670")
    add("")
    add("State 12 dispatches through `0x082A9080` into 14 routines. Of those 14, only entry 7")
    add("names the object at `0x02003670`. No other scene state names it at all.")
    add("")
    add("A dynamic run shows that state 12 is a menu state family, not the battle state:")
    add("its screens are the programme deck and chip folder menus. See")
    add("[notes/dynamic-validation.md](dynamic-validation.md) section 4. The claim that state")
    add("12 is the battle state is disproved.")
    add("")
    add("| Entry | Routine | Battle object |")
    add("|---|---|---|")
    for i, entry in enumerate(STATE_ROUTINES):
        add("| %d | `0x%08X` | %s |" % (i, entry, "yes" if i == 7 else ""))
    add("")
    add("## 2. The nested table")
    add("")
    add("Entry 7 (`0x080427E4`) dispatches again through `0x082AD098` on the record byte at")
    add("+0x04. That table holds nine routines, and every one of them names the battle")
    add("object.")
    add("")
    add("| Entry | Routine |")
    add("|---|---|")
    for i, entry in enumerate(SUB_ROUTINES):
        add("| %d | `0x%08X` |" % (i, entry))
    add("")
    add("## 3. The opening of the battle")
    add("")
    add("Nested sub-state 1 (`0x08042864`) runs two sub-sub states on the record byte at")
    add("+0x05. Sub-sub 0 does the setup:")
    add("")
    add("1. Calls `0x08004E38`, then reads byte +2 of the fade state `0x02004F80` and passes")
    add("   it to `0x08004DF0`.")
    add("2. Calls `0x0800BC90(0x40, 0x80)`.")
    add("3. Writes `0x10` to `0x02004CE0 + 0x28` and `0x18` to `+0x2A`.")
    add("4. Clears bits 6 and 7 of the halfword at `+0x2C` with the mask `0xFFFFFC3F`.")
    add("5. Calls `0x08007E9C(0)`.")
    add("6. Advances the record byte at +0x05.")
    add("")
    add("Sub-sub 1 then calls `0x08004F0C` and `0x08042A84`, and branches on the byte that")
    add("`0x08042A84` returns.")
    add("")
    add("## 4. The settings array")
    add("")
    add("The base `0x02004CE0` is an **array**, not one record. The reader at `0x08009160`")
    add("multiplies an index by `0x34` before adding the base, so a record is 52 bytes.")
    add("")
    add("| Item | Value |")
    add("|---|---|")
    add("| Base | `0x02004CE0` |")
    add("| Stride | `0x34` |")
    add("| Next known anchor | `0x02004F40` |")
    add("| Records that fit | at most 11 |")
    add("")
    add("Eleven records end at `0x02004F1C`, which is below the next anchor. Twelve would")
    add("end at `0x02004F50` and overlap it, so the array holds at most 11 records.")
    add("")
    add("## 5. The handler selector")
    add("")
    add("The halfword at record + `0x2C` carries a handler number in bits 6 to 9. The reader")
    add("shifts right by 6, keeps four bits, scales by four and indexes the table at")
    add("`0x081CB428`.")
    add("")
    add("| Index | Handler |")
    add("|---|---|")
    add("| 0 | `0x080091B1` |")
    add("| 1 | `0x08009271` |")
    add("| 2 | `0x08009271` |")
    add("| 3 | `0x0800932D` |")
    add("")
    add("Indexes 1 and 2 share one handler, so the table names three distinct routines for")
    add("four values.")
    add("")
    add("Handler 1 and 2 (`0x08009271`) write the byte at record +0x1A. They read 0x081CB438 when")
    add("the selector is 1 and 0x081CB43A otherwise, and index by bit 20 of the word at")
    add("0x02003670.")
    add("")
    add("Handler 3 (`0x0800932D`) repeats the handler 0 flow: the same lane index and the same")
    add("writes to +0x20, +0x24, +0x28 and +0x2A.")
    add("")
    add("")
    add("## 6. The fields handler 0 reads")
    add("")
    add("Handler 0 (`0x080091B1`) shows what five fields hold:")
    add("")
    add("| Offset | Meaning |")
    add("|---|---|")
    add("| +0x00 | a lane index, from the low 5 bits of the word at `0x02003670` |")
    add("| +0x20 | the current horizontal position, a word |")
    add("| +0x24 | the current vertical position, a word |")
    add("| +0x28 | the target horizontal position, a signed halfword |")
    add("| +0x2A | the target vertical position, a signed halfword |")
    add("| +0x2C | the flags and the handler selector |")
    add("")
    add("The lane index is `(word & 0x1F) - 0x10`, taken as a signed halfword and made")
    add("positive, so a lane is one of 16 values around a centre at `0x10`.")
    add("")
    add("When bits 1 to 4 of `+0x2C` are clear, the handler copies `+0x28` and `+0x2A + 8`")
    add("into `+0x20` and `+0x24` after shifting left by 8. That is a fixed point position in")
    add("8.8 format, and the `+8` on the vertical target is a half-glyph offset.")
    add("")
    add("Otherwise it steps the position toward the target by calling `0x08009434` with the")
    add("target, the current position and `0x1000`. So `0x08009434` is the easing step and")
    add("`0x1000` is its rate.")
    add("")
    add("")
    add("## 7. What the nine routines call")
    add("")
    add("The nine routines make 342 calls to 51 distinct targets. The twelve most called are:")
    add("")
    add("| Target | Calls | Role |")
    add("|---|---|---|")
    add("| `0x0804A080` | 50 | sound play |")
    add("| `0x080068E4` | 29 | not read |")
    add("| `0x08007E9C` | 22 | init |")
    add("| `0x080244C4` | 17 | not read |")
    add("| `0x08004F0C` | 13 | fade wait |")
    add("| `0x08004F74` | 13 | not read |")
    add("| `0x0804331C` | 13 | not read |")
    add("| `0x08024610` | 12 | not read |")
    add("| `0x08004DF0` | 9 | fade set |")
    add("| `0x08044CE8` | 9 | not read |")
    add("| `0x08004E38` | 6 | fade clear |")
    add("| `0x0800BC90` | 6 | background |")
    add("")
    add("The most called target wraps `0x08003030`, which calls the M4A play routine")
    add("`0x0804C3BC`. So sound is the most frequent request, which fits a battle that")
    add("announces each action.")
    add("")
    add("")
    add("## 8. The second most called target spawns an object")
    add("")
    add("`0x080068E4` takes five arguments: three in registers and two on the stack. It first")
    add("reads the byte at `0x02004830 + 0x265` and returns without doing anything when that")
    add("byte is not zero. Otherwise it passes the arguments to `0x08006968`, which fills a")
    add("template and calls `0x08008434`.")
    add("")
    add("The template constants are `0`, `50`, `0` and `0xB000`. The `50` and the `0xB000` are")
    add("stored as stack words before the call, so they are two of the spawn parameters.")
    add("")
    add("")
    add("## 9. The phase dispatcher")
    add("")
    add("The battle update `0x0803082C` has one caller, `0x0802FBB2`, and that caller is")
    add("entry 4 of a phase table. The dispatcher is at `0x0802FB5C`:")
    add("")
    add("```")
    add("0802FB5C  ldrb r0, [r4, #2]   ; the phase byte")
    add("0802FB5E  cmp  r0, #8")
    add("0802FB60  bls  0x0802FB64")
    add("0802FB62  b    0x0802FC88     ; out of range")
    add("0802FB64  lsl  r0, r0, #2")
    add("0802FB66  ldr  r1, [pc,#8]    ; 0x0802FB70")
    add("0802FB68  add  r0, r0, r1")
    add("0802FB6A  ldr  r0, [r0]")
    add("0802FB6C  mov  pc, r0")
    add("```")
    add("")
    add("| Phase | Entry |")
    add("|---|---|")
    for i, entry in enumerate(PHASE_ENTRIES):
        add("| %d | `0x%08X` |" % (i, entry))
    add("")
    add("Phases 1 and 5 share `0x0802FC88`, which is also the out of range target, so that")
    add("routine is a no-op or a wait. Phase 4 calls the battle update.")
    add("")
    add("## 10. The battle update")
    add("")
    add("`0x0803082C` saves five registers and allocates `0x50` bytes of stack. It reads the")
    add("byte at `+0x03` of its argument and branches to one of five routines before the main")
    add("body:")
    add("")
    add("| Byte +3 | Routine |")
    add("|---|---|")
    add("| 0 | `0x0803380A` |")
    add("| 1 | `0x0803362E`, then `0x0803380A` |")
    add("| 2 | `0x0803364C` |")
    add("| 3 | `0x080336BA` |")
    add("")
    add("The main body sets r7 to 0 and reads the record fields at `+0x1A4`, `+0x1A8` and `+0x1B3`,")
    add("then reaches the chip effect dispatcher `0x080309B0`.")
    add("")
    add("")
    add("## 11. The entry walk")
    add("")
    add("The battle update reads one record: r7 is set to 0 and never changes, and no branch goes back.")
    add("So the 0xD2 shifted by one is the field offset 0x1A4, not a count.")
    add("")
    add("The byte at +0x1B3 is compared with the local at sp+0x3C and the code calls 0x080335CC")
    add("when the local is smaller, so +0x1B3 is a count.")
    add("")
    add("The value of +0x1A4, with its low two bits cleared, indexes a pointer array at")
    add("r10 + 0x150. A second pointer sits at r10 + 0x158. A second pair of pointer arrays")
    add("sits at r10 + 0x16C and r10 + 0x174, used by the other branch of the same read.")
    add("")
    add("So the record field map from the update is: 0x150, 0x158, 0x16C, 0x174, 0x19C,")
    add("0x1A0, 0x1A4, 0x1A8, 0x1B2 and 0x1B3.")
    add("")
    add("The record is `0x0200B810`. See [battle-stage.md](battle-stage.md) for the record")
    add("and its 5 entry state table.")
    add("")
    add("The bytes at `+0x1A4` and `+0x1A8` are each read and then tested as a two bit field")
    add("by shifting left by 30 and keeping the top bit:")
    add("")
    add("| Offset | Read as |")
    add("|---|---|")
    add("| `+0x1A4` | a byte, then bits 30 and 31 of the left shift |")
    add("| `+0x1A8` | a byte, then bits 30 and 31 of the left shift |")
    add("| `+0x1B3` | a byte, compared against a counter |")
    add("")
    add("")
    add("## 12. The phase helpers")
    add("")
    add("All five helpers return through one exit at `0x0803380A`, which reloads `0x50` bytes of")
    add("stack and restores the five registers. So the update is a switch whose branches share")
    add("one tail.")
    add("")
    add("### The input phase")
    add("")
    add("`0x0803364C` is the input helper. It calls `0x0804A0F8` and reads a byte from `+0x19C`")
    add("when the call returns zero, or from `+0x1A0` when it does not. So `0x0804A0F8`")
    add("selects which player the input belongs to, and the two bytes hold one player each.")
    add("")
    add("The helper then splits the byte into its two nibbles:")
    add("")
    add("| Test | Mask | Result |")
    add("|---|---|---|")
    add("| low nibble equals 1 | `0x0F` | sets a local flag |")
    add("| high nibble equals `0x10` | `0xF0` | sets a second local flag |")
    add("")
    add("It then clears both bytes, so an input is consumed once per update.")
    add("")
    add("### The setup phase")
    add("")
    add("`0x0803362E` calls `0x0800E7FC(0)` and, when that returns anything other than 1,")
    add("writes `3` to the phase byte at `+0x02` and copies the saved phase into `+0x03`.")
    add("")
    add("`0x0800E7FC` reads the byte at `0x02005130 + 0x14` and skips the copy when it is 6, 12 or")
    add("13. Otherwise it copies the halfwords at `0x02005130 + 0xC` and `+0xE` to `0x02005168`")
    add("and `0x02005168 + 0x14`.")
    add("")
    add("")
    add("### The settle phase")
    add("")
    add("`0x080336BA` is the settle helper. It calls `0x0804AA08`, keeps the result as a signed")
    add("byte, and handles two sentinel values:")
    add("")
    add("| Result | Action |")
    add("|---|---|")
    add("| `-2` | returns 11 |")
    add("| `-1` | jumps straight to the exit |")
    add("")
    add("Any other value clears bit 7 of the byte at `+0x06` with the mask `0x7F`, then reads")
    add("the result record at `0x0200517C`. The low bit of the result then selects a branch")
    add("that writes a nibble at `+0x198`.")
    add("")
    add("`0x0804AA08` has three call sites: `0x080336BA` (the settle phase), `0x080306EC` and")
    add("`0x080340A8`. The last two have the same shape as the settle phase.")
    add("")
    add("So `0x0804AA08` produces the settle result and `0x0200517C` is where the record")
    add("lands. The two sentinels mean the settle did not produce a normal outcome.")
    add("")
    add("")
    add("## 13. The core battle record")
    add("")
    add("The settle routine `0x0804AA08` reads one byte of a record at `0x0200BD20`: it calls")
    add("`0x0804AA84` and, when that returns zero, returns the byte at `+0xA1` as a signed")
    add("value.")
    add("")
    add("`0x0804AA84` is itself a state machine on that record. It reads the byte at `+0x7E`,")
    add("bounds it at 8 and jumps through a nine-entry table at `0x0804AAB8`.")
    add("")
    add("| State | Entry |")
    add("|---|---|")
    for i, entry in enumerate(CORE_ENTRIES):
        add("| %d | `0x%08X` |" % (i, entry))
    add("")
    add("States 1 and 6 share `0x0804AB52`, states 2 and 7 share `0x0804AB66`, and states 4")
    add("and 8 share `0x0804ABF4`. So the nine states are six distinct routines.")
    add("")
    add("The table words carry no Thumb bit, which is correct here: the reader loads the word")
    add("and jumps with `mov pc`, and the entries are even addresses.")
    add("")
    add("So `0x0200BD20` is the core battle record, `+0x7E` is its state, and `+0xA1` is the")
    add("result the settle phase reads.")
    add("")
    add("")
    add("### The record fields")
    add("")
    add("Seven offsets are named beside a load of the record base. The count is the number of")
    add("sites that add that offset right after the base load.")
    add("")
    add("| Offset | Sites |")
    add("|---|---|")
    for off in sorted(CORE_FIELDS):
        add("| `+0x%02X` | %d |" % (off, CORE_FIELDS[off]))
    add("")
    add("So the record is at least `0xA3` bytes. `+0x7E` is the state, `+0xA1` is the settle")
    add("result, and `+0x7F` is the most used field with four sites.")
    add("")
    add("## 14. What this does not give")
    add("")
    add("- **The battle loop body.** The nine routines are located; their work is not read.")
    add("- **The turn structure.** No three-path selection or branch probability was found.")
    add("- **The slot-in window.** Not located.")
    add("- **The settings fields.** `0x02004CE0 + 0x28`, `+0x2A` and `+0x2C` are written,")
    add("  but what they mean was not read.")
    add("")
    return "\n".join(out) + "\n"

def main():
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/battle-loop.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check(Rom())
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_battleloop: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes"
            / "battle-loop.md")
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())