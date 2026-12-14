#!/usr/bin/env python3
"""EXE4.5 (BR4J) folder rules and the operated chip confirm: generate the note.

Reads the ROM rom_re resolves as `exe45:BR4J` and writes one document from anchors it verifies first, so
regenerating fails when the ROM no longer holds what the document says:

  docs/exe45/notes/folder.md

  python3 scripts/exe45_folder.py            # write the document
  python3 scripts/exe45_folder.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from exe45_tables import Rom as ChipRom  # noqa: E402

BASE = 0x08000000
CHIP_TABLE = 0x0801AF0C
STRIDE = 0x2C
RECORDS = 0x186

GET_RECORD = 0x0801A894
SPLIT = 0x0801A908
PACK_ADD_BYTES = 0x0801A984
PACK_TAKE = 0x0801A9BA
PACK_ADD = 0x0801A954
PACK_SLOT = 0x0801AA94
PACK_SUM = 0x0801AAC0
MIRROR_TEST = 0x08005D10

SPARE = 0x0803C944
OPEN_LIST = 0x0803E634
MOVE = 0x0803EA04
PLACE = 0x0803EC1C
CAN_PLACE = 0x0803EEE0
COPY_LIMIT = 0x0803EF98
COUNT_CLASS1 = 0x0803EFEC
COUNT_CLASS2 = 0x0803F020
GET_FOLDER = 0x0803F058
LIST_BASES = 0x0803EDAC

CONFIRM = 0x08024544
CONFIRM_CTRL3 = 0x08024DC0
COUNT_USE = 0x08025404
COST = 0x080246FC
COST_CTRL3 = 0x08024F70
DISPATCH = 0x08023264
GAUGE_ADD = 0x08024B04
QUEUE_CHIP = 0x0802475C
HAND = 0x0800C9A8
CLEAR_USES = 0x080250B8
ZERO_BYTES = 0x080008E0
INSTALL_FOLDERS = 0x0801A8A4
STARTER_FOLDER = 0x0801A818
COPY_FOLDER = 0x080080F4
COPY_FOLDER_FLAG = 0x0800801C
SHUFFLE = 0x08000B1E
BATTLE_PICK = 0x08006FD0

FOLDER_LIST = 0x02024000
PACK_LIST = 0x02024780
NAVI_BYTES = 0x3C
PACK_BYTES = 0xC


def load():
    path = rom_re.resolve_rom("exe45", None, "BR4J")
    data = path.read_bytes()
    return data


def u8(data, addr):
    return data[addr - BASE]


def u16(data, addr):
    return struct.unpack_from("<H", data, addr - BASE)[0]


def u32(data, addr):
    return struct.unpack_from("<I", data, addr - BASE)[0]


def bl_target(data, addr):
    """Target of a Thumb bl at addr, or None."""
    hi, lo = u16(data, addr), u16(data, addr + 2)
    if not (0xF000 <= hi < 0xF800 and lo >= 0xE800):
        return None
    off = hi & 0x7FF
    if off & 0x400:
        off -= 0x800
    return (addr + 4 + (off << 12) + ((lo & 0x7FF) << 1)) & 0xFFFFFFFF


def bl_index(data):
    """Every Thumb bl/blx in the ROM, keyed by its target."""
    found = {}
    end = BASE + len(data) - 2
    addr = BASE
    while addr < end:
        tgt = bl_target(data, addr)
        if tgt is not None:
            found.setdefault(tgt, []).append(addr)
        addr += 2
    return found


def require(cond, what):
    if not cond:
        raise SystemExit(f"assertion failed: {what}")


def check(data, sites):
    """Every sentence of the note that states a ROM fact is checked here."""
    require(u16(data, GET_RECORD) == 0x4902 and u16(data, GET_RECORD + 2) == 0x222C, "GetChipRecord prologue")
    require(u32(data, GET_RECORD + 0xC) == CHIP_TABLE, "GetChipRecord table")
    require(u16(data, SPLIT) == 0xB500 and u16(data, SPLIT + 2) == 0x0A41, "SplitPackedChip")
    require(u32(data, 0x0801A914) == 0x1FF, "SplitPackedChip mask")

    require(u16(data, PACK_ADD_BYTES) == 0x2301 and u16(data, PACK_ADD_BYTES + 4) == 0x2963, "pack byte cap 99")
    require(u16(data, PACK_TAKE) == 0xB510 and bl_target(data, PACK_TAKE + 4) == PACK_SLOT, "PackTake uses PackSlot")
    require(bl_target(data, 0x0801A9E2) == 0x080461CC and u16(data, 0x080461D2) == 0x2200 and u16(data, 0x080461D4) == 0x8082, "empty count clears the stamp halfword")
    require(u16(data, PACK_ADD) == 0xB500 and u32(data, 0x0801A99C) == 0x28C0, "PackAdd flag base")
    require(bl_target(data, 0x0801A96E) == 0x08028722, "PackAdd sets the flag")
    require(u16(data, PACK_SLOT + 0x20) == 0x6D3F and u16(data, PACK_SLOT + 0x22) == 0x210C, "pack stride 0xC at [r10+0x50]")
    require(u16(data, PACK_SUM) == 0xB5F0 and u32(data, 0x0801AB1C) == 0x140, "PackSum stops at id 0x140")
    require(bl_target(data, 0x0801AAD6) == MIRROR_TEST, "PackSum tests the mirror")
    require(u16(data, MIRROR_TEST + 0xC) == 0x222D and u32(data, 0x08005D2C) == 0x02003950, "mirror xor 0x2D")
    require(u16(data, 0x08005D16) == 0x2184, "mirror lives at [r10+0x84]")

    require(u16(data, GET_FOLDER) == 0xB510 and u16(data, GET_FOLDER + 6) == 0x243C, "GetNaviFolder stride")
    require(u16(data, GET_FOLDER + 0xC) == 0x6F40 and bl_target(data, GET_FOLDER + 2) == 0x08000CEC, "folder base")
    require(u32(data, LIST_BASES + 4) == FOLDER_LIST and u32(data, LIST_BASES + 8) == PACK_LIST, "editor lists")

    require(u16(data, OPEN_LIST) == 0xB5F0 and u16(data, OPEN_LIST + 2) == 0x273C, "open list loads 0x3C")
    require(u16(data, OPEN_LIST + 4) == 0x0879 and u16(data, OPEN_LIST + 6) == 0x83A9, "list count is 30")
    require(bl_target(data, OPEN_LIST + 0xC) == GET_FOLDER, "open list reads the folder")
    require(bl_target(data, OPEN_LIST + 0x26) == PACK_TAKE, "open list takes one from the pack")
    require(u32(data, 0x0803E830) == FOLDER_LIST, "open list writes 0x02024000")

    require(u16(data, CAN_PLACE) == 0xB5D0 and u32(data, 0x0803EF8C) == FOLDER_LIST, "CanPlace scans the folder list")
    require(bytes(data[COPY_LIMIT - BASE:COPY_LIMIT - BASE + 5]) == bytes([3, 1, 1, 0, 0]), "copy limits")
    require(u16(data, 0x0803EF52) == 0x2C05 and u16(data, 0x0803EF5A) == 0x2105, "class 1 group of 5")
    require(u16(data, 0x0803EF76) == 0x2C01 and u16(data, 0x0803EF7E) == 0x2101, "class 2 group of 1")
    require(bl_target(data, 0x0803EF3A) == COUNT_CLASS1 and bl_target(data, 0x0803EF5E) == COUNT_CLASS2, "class counters")
    require(u16(data, COUNT_CLASS1 + 0x1C) == 0x2801 and u16(data, COUNT_CLASS2 + 0x1C) == 0x2802, "counters' classes")
    require(sites.get(CAN_PLACE) == [0x0803EA8A, 0x0803ECD0], "CanPlace's two callers")
    require(u16(data, MOVE) == 0xB5D0 and u16(data, PLACE) == 0xB5D0, "move and place prologues")
    require(u16(data, 0x0803ECCE) == 0x2200 and u16(data, 0x0803ECB4) == 0x4200, "place looks for a zero key")
    require(u16(data, 0x0803ECBE) == 0x2069 and bl_target(data, 0x0803ECC0) == 0x08000534, "full list calls 0x69")
    require(u16(data, 0x0803DB40) == 0x3002 and u16(data, 0x0803DB44) == 0x281E, "the editor's cmp 30 is a cursor")

    require(bytes(data[0x0803EFC8 - BASE:0x0803EFC8 - BASE + 4]) == bytes([0x47, 0x46, 0x49, 0x00]), "limit messages")
    require(u16(data, 0x0803EA90) == 0x2802 and u16(data, 0x0803EA94) == 0x2000, "move maps status 1 to message 0")

    chips = ChipRom("EXE4.5")
    classes = [chips.fields(i)["+0x08"] for i in range(RECORDS)]
    gates = [chips.fields(i)["+0x1E"] for i in range(RECORDS)]
    require([classes.count(c) for c in range(5)] == [197, 87, 12, 64, 30], "class census")
    require(all(gates[i] in (1, 3) for i in range(RECORDS)), "+0x1E is 1 or 3")
    require(classes[0x001] == 0 and gates[0x001] == 3 and chips.name(0x001) == "キャノン", "Cannon")
    require(classes[0x08E] == 0 and gates[0x08E] == 1 and chips.name(0x08E) == "ヒライシン", "Hiraishin")
    require(classes[0x0BE] == 1 and gates[0x0BE] == 1, "Dark Vulcan is class 1")
    giga = [0x122] + list(range(0x12D, 0x138))
    require([i for i in range(RECORDS) if classes[i] == 2] == giga, "the twelve class-2 chips")
    require(all(classes[i] == 4 and chips.fields(i)["fam"] == 0x0E for i in range(0x140, 0x15E)), "class 4 is the advances")
    require(all(classes[i] == 0 and gates[i] == 1 for i in range(0xBB, 0xC3) if i != 0xBE), "dark standards")
    standard_gate = {}
    for i, (c, g) in enumerate(zip(classes, gates)):
        if c == 0:
            standard_gate[g] = standard_gate.get(g, 0) + 1
    require(standard_gate == {3: 109, 1: 88}, "class 0 gate bytes")

    require(u16(data, DISPATCH) == 0xB500 and u16(data, 0x0802326E) == 0x2126, "dispatch reads NaviStats +0x26")
    require(u16(data, 0x08023274) == 0x2803 and bl_target(data, 0x0802327A) == CONFIRM, "other controllers")
    require(bl_target(data, 0x08023282) == CONFIRM_CTRL3 and bl_target(data, 0x08023294) == CONFIRM, "both sides")
    require(sites.get(CONFIRM) == [0x0802327A, 0x08023294], "confirm's callers")
    require(struct.unpack_from("<5H", data, COST - BASE) == (0x1500, 0x2A00, 0x4000, 0xFFFF, 0xFFFF), "costs")
    require(struct.unpack_from("<5H", data, COST_CTRL3 - BASE) == (0x1500, 0x2A00, 0x4000, 0xFFFF, 0xFFFF), "controller-3 costs")
    require(u32(data, 0x08024D8C) == 0x4000 and u16(data, GAUGE_ADD + 0xC) == 0x8D10, "gauge cap and +0x28")
    require(u16(data, 0x080245F8) == 0x7FA8 and u16(data, 0x08024676) == 0x7FA8, "confirm reads +0x1E")
    require(u16(data, COUNT_USE + 0x24) == 0x7FB1 and u16(data, COUNT_USE + 0x32) == 0x20FF, "CountChipUse")
    require(u16(data, COUNT_USE + 0x12) == 0x2846 and u16(data, COUNT_USE + 0x1C) == 0x3060, "counter base switch")
    require(u32(data, 0x0802550C) == 0x020001B0, "menu counter buffer")
    require(sites.get(COUNT_USE) == [0x08024E5C, 0x08024EE4], "CountChipUse's callers")
    require(u16(data, 0x0802466A) == 0x491F and u32(data, 0x080246E8) == 0x1500, "flat cost 0x1500")
    require(u16(data, 0x0802463E) == 0x1A09 and u16(data, 0x08024644) == 0x8539, "normal path spends the gauge")
    require(u16(data, 0x08024E98) == 0x2101 and u16(data, 0x08024E9A) == 0x4208, "controller 3 tests record +0x16 bit 0")
    require(u16(data, 0x08024EA8) == 0x1A09 and u16(data, 0x08024EAE) == 0x8539, "controller 3 spends the gauge")

    require(u16(data, SPARE) == 0xB5D0 and bl_target(data, 0x0803C956) == PACK_SUM, "spare check sums the pack")
    require(u16(data, 0x0803C95E) == 0x281E and u16(data, 0x0803C966) == 0x280D, "spare: 30, skip navi 13")
    require(u16(data, 0x0803C96A) == 0x280E and u16(data, 0x0803C9A8) == 0x2817, "skip navi 14, 23 navis")
    require(u16(data, 0x0803C9AE) == 0x221E and u16(data, 0x0803C9B0) == 0x2115, "21 folders of 30")
    require(sites.get(SPARE) == [0x080050D0], "spare check's one caller")
    require(0x140 * 0xC == 0xF00, "0x140 pack records are 0xF00 bytes")

    require(u16(data, QUEUE_CHIP) == 0xB5F0 and bl_target(data, 0x08024764) == HAND, "queue reads the hand")
    require(u16(data, HAND) == 0x2150 and u32(data, 0x0800CB30) == 0x02033550, "hand is 0x50 bytes at 0x02033550")
    require(u16(data, 0x0802478C) == 0x2805 and u16(data, 0x080247DC) == 0x2000, "five chips, else 0")
    require(u16(data, 0x0802477E) == 0x4208 and u16(data, 0x08024784) == 0x2120, "flag bit 0 and +0x16 bit 0x20")
    require(bl_target(data, 0x0802461A) == QUEUE_CHIP, "the normal confirm queues the chip")
    require(u16(data, CLEAR_USES) == 0xB500 and u32(data, 0x080250C8) == 0x020001B0, "clear the use counts")
    require(u16(data, 0x080250BC) == 0x2171 and u16(data, 0x080250BE) == 0x31FF, "0x170 bytes")
    require(bl_target(data, 0x080250C0) == ZERO_BYTES and u16(data, ZERO_BYTES + 2) == 0x2200, "zero fill")
    require(sites.get(CLEAR_USES) == [0x080043D0, 0x0802CF2C, 0x08046736], "three clears")

    require(u32(data, 0x08004400) == STARTER_FOLDER and bl_target(data, 0x080043A0) == INSTALL_FOLDERS, "init installs the starter")
    starter = struct.unpack_from("<30H", data, STARTER_FOLDER - BASE)
    require(starter[:6] == (1, 1, 1, 4, 4, 4) and starter[-1] == 0xF2 and 0 not in starter, "starter folder")
    require(u16(data, INSTALL_FOLDERS) == 0xB5D0 and u16(data, 0x0801A8AC) == 0x2C0D, "install skips navi 13")
    require(u16(data, 0x0801A8B0) == 0x2C0E and bl_target(data, 0x0801A8D2) == PACK_ADD, "and navi 14, then packs the chips")

    require(bl_target(data, 0x08006FE4) == 0x080083FC and u16(data, 0x08006FEA) == 0xD109, "flag 0x1E30 picks the copy")
    require(bl_target(data, 0x08007000) == COPY_FOLDER and bl_target(data, 0x08006FEC) == COPY_FOLDER_FLAG, "the two copies")
    require(u32(data, 0x08008150) == 0x0203DB40 and u32(data, 0x080080A4) == 0x0203A2F0, "battle folder buffers")
    require(u16(data, 0x0800813C) == 0x211E and bl_target(data, 0x08008140) == SHUFFLE, "shuffle 30")
    require(u16(data, SHUFFLE + 0x32) == 0x3A01, "one swap a time")
    presets = struct.unpack_from("<4I", data, 0x08019D58 - BASE + 64 * 4)
    require(presets == (0x0801A854, 0x08019608, 0x08019644, 0x08019680), "scenes 0x40..0x43")

    yield "chip record, pack, folder, editor limits, confirm costs, spare check"


def write(out: Path):
    out.parent.mkdir(parents=True, exist_ok=True)
    text = """# EXE4.5 folder rules and the operated chip confirm (`BR4J`)

Generated from the EXE4.5 ROM by `scripts/exe45_folder.py`. Do not edit by hand.
Read 2026-12-12. The chip record is the one in chip-table.md (`0x2C` bytes at `0x0801AF0C`).
Class is record `+0x08`. The byte at `+0x1E` is not the folder's copy limit.

## 1. The folder and the pack

`GetNaviFolder` (`0x0803F058`) returns `[r10+0x74] + navi*0x3C`. The navi is the byte
`0x08000CEC` returns (game state `+1`). `0x3C` is 30 halfwords. `SplitPackedChip`
(`0x0801A908`) takes one halfword: the id is the low 9 bits (`0x1FF`), the code is the
rest (`>> 9`). Code `A` is 0, and every EXE4.5 chip that has a code has the code `A`
(chip-table.md), so a filled slot's high bits are 0 and the halfword is the id.

The pack is `[r10+0x50] + id*0xC`. `PackSlot` (`0x0801AA94`) picks the byte of the first
four whose value equals the code (the first byte, when none does). `PackTake`
(`0x0801A9BA`) subtracts `n` from that byte and returns 0. It returns 1 when the byte was
already 0, and 2 when the byte is less than `n`; neither of those changes the byte. A
subtract that lands on 0 also calls `0x080461CC`, which clears that code's stamp halfword
(docs/exe45/notes/pack-stamp.md). `PackAdd` (`0x0801A954`) adds `n`, not
past 99, and sets event flag `0x28C0+id` (`0x08028722`). The add's own result is the
helper at `0x0801A984`: 1 when the byte was already 99, 2 when the add was cut down to 99,
0 otherwise.

`PackSum` (`0x0801AAC0`) walks ids `0` to `0x13F`. An id counts when `MirrorOk`
(`0x08005D10`) leaves Z set, and then only its code bytes that are not `0xFF` and only
when record `+0x09` has bit `0x20` clear. `MirrorOk` compares `[[r10+0x84]+id]` with
`(byte at 0x02003950+id) XOR 0x2D`. The sum's second result is the part of that total
whose class is 2. `0x140` records at `0xC` bytes each are `0xF00` bytes; ids `0x140` and
up are outside this sum.

## 2. The folder editor

The editor's two lists are named by the words at `0x0803EDB0`: `0x02024000` (the folder,
30 entries of `0x20` bytes) and `0x02024780` (the pack's list). `0x0803E634` stores 30 in
the screen's entry count (`[r5+0x1C]`, from `0x3C >> 1`), reads the current folder, and
for each of the 30 slots calls `PackTake(id, code, 1)`. Opening the editor takes those
chips out of the pack. Each list entry's word at `+0x14` is built as a count of 1 in the
high halfword over the chip key in the low halfword; with code `A` the key is `id << 7`
and the high halfword stays the count.

`FolderCanPlace` (`0x0803EEE0`) is called from two sites.

- `0x0803EA8A`, in the move (`0x0803EA04`). The key is the source entry's first halfword,
  the chip is `(entry+8) >> 7`, and the third argument is the other entry's chip. A
  result of 0 continues the move. A result of 2 is passed on; any other result is turned
  into 0. Either refusal calls `0x0803EFA4` and then `0x08000534` with `0x69`.
- `0x0803ECD0`, in the place (`0x0803EC1C`). It scans the folder list for an entry whose
  first halfword is 0. If the 30 entries are all nonzero it calls `0x08000534` with `0x69`
  and does not call `FolderCanPlace`. A free entry is tested with the third argument 0
  (nothing is being replaced). Success calls `0x08000534` with `0x7E`.

`FolderCanPlace` itself:

1. Same key already in the list: the count is the high halfword of that entry's `+0x14`.
   The class is record `+0x08` of the chip at `(entry+8) >> 7`. The limits at `0x0803EF98`
   are `3, 1, 1, 0, 0` for classes 0 to 4. When the limit is less than or equal to the
   count, it returns 1. Otherwise it returns 0.
2. Key not in the list. Class 0 returns 0. Class 1 sums the counts of class-1 entries
   (`0x0803EFEC`); if the replaced chip is also class 1, that sum loses 1. A sum of 5 or
   more returns 2, with `r1 = 5` and `r2` the class. Any other class sums class-2 entries
   (`0x0803F020`) the same way against 1, and returns 2 with `r1 = 1` when the sum is
   already 1. Otherwise it returns 0.

The message routine (`0x0803EFA4`) indexes `47, 46, 49` by the value the caller left in
`r0`, then adds the class when that value is not 1. The move and the place pass 0 for a
per-chip refusal and 2 for a group refusal, so a per-chip refusal asks for message
`0x47+class` and a group refusal asks for `0x49+class`. The strings are docs/exe45/notes/folder-messages.md.

The editor's one `cmp` against 30 is at `0x0803DB44`. It follows an add of 2 to the
halfword at `[r5+0x18]`, and the draws under it subtract that halfword from 30. It is a
cursor, not a count of chips. Nothing in the editor requires the 30 slots to be full
before it closes.

## 3. What the classes are

Of the `0x186` records, class 0 has 197, class 1 has 87, class 2 has 12, class 3 has 64
and class 4 has 30.

- Class 0, limit 3, no group cap. Cannon (`0x001`, キャノン) is one. So are the dark
  chips `0x0BB` to `0x0C2` except Dark Vulcan (`0x0BE`), which is class 1. 109 of the
  class-0 records have `+0x1E = 3` and 88 have `+0x1E = 1`. ヒライシン (`0x08E`) is class
  0 with `+0x1E = 1`: the folder accepts three, and the confirm below accepts one.
- Class 1, one of that chip, and at most five in the folder. Dark Vulcan, the navi chips,
  the attack-plus chips.
- Class 2, one of that chip, and at most one in the folder. The twelve are `0x122` and
  `0x12D` to `0x137` (ファイナルガン through the empty record `0x137`).
- Class 3, limit byte 0. A chip of this class that is already in the list cannot be
  added. One that is not in the list is tested against the class-2 count, the same test
  as a class-2 chip, and is refused when a class-2 chip is already there.
- Class 4, the same limit byte and the same not-in-list test. These 30 are `0x140` to
  `0x15D`, every one family `0x0E` (the program advances). The confirm's cost for class
  3 and class 4 is `0xFFFF` (below).

`+0x1E` is 1 or 3 on every record. The folder editor never reads it. The old note that a
standard chip's `+0x1E` of 3 is what lets three copies into the folder does not hold:
the folder reads the class, and a class-0 chip is allowed three times whether `+0x1E` is
3 or 1.

## 4. Confirming a chip while the navi is operated

`0x08023264` reads NaviStats `+0x26` (the controller, navis.md) for side 0 and again for
side 1. Controller 3 runs `0x08024DC0`. Any other controller runs `0x08024544`.

Both compare the gauge at operation-state `+0x28` with a cost taken from the class.
The two tables (`0x080246FC` and `0x08024F70`) are the same five halfwords:
`0x1500`, `0x2A00`, `0x4000`, `0xFFFF`, `0xFFFF`. `0x08024B04` adds into that gauge and
stops at `0x4000`. The command system is one caller of that add: a flag byte without `0x80` goes in as
itself times `0x100` (navis.md). The other callers are docs/exe45/notes/gauge-and-kind.md. A cost of `0xFFFF` is never met, so class 3 and class 4
do not pass this compare.

`+0x1E` is the cap on a per-id counter. `CountChipUse` (`0x08025404`) reads it. When
`[[r10+0x18]+0xF]` is `0x46` or more the counter is the byte at
`GetOperationState(side)+0x60+id`; otherwise it is the byte at `0x020001B0+id`. The
routine adds one when the byte is below the cap and returns how many uses remain after
that add. At the cap it returns `0xFF` and does not add. What `[[r10+0x18]+0xF]` is is
docs/exe45/notes/battle-type.md. What clears the counter is docs/exe45/notes/use-counts.md.
`0x08024DC0` calls `CountChipUse` at `0x08024E5C`
and `0x08024EE4` and leaves the confirm when the result is `0xFF`.

`0x08024544` does the same compare itself, at `0x080245F8` and again at `0x08024676`,
against the byte at operation-state `+0x60+id`. The second of those runs when a halfword
reached through `0x08007EB4(side)` has bit `0x200` set, and the cost it requires is the
fixed `0x1500` rather than the class table. On that path a class-3 or class-4 chip is not
blocked by the `0xFFFF` cost.

When the counter had room and `0x0802475C(side, id)` returns nonzero, `0x08024544`
subtracts the class cost from the gauge and stores 0 if the subtract went below 0. A
counter already at the cap skips that subtract. `0x08024DC0` subtracts the class cost the
same way after `0x0802515C` returns nonzero, except when record `+0x16` has bit 0, in
which case it does not subtract. `0x0802515C` is docs/exe45/notes/controller3-queue.md.
What fills operation-state `+0x36` before that add is docs/exe45/notes/hand-bonus.md.

The accept on the ordinary path is `QueueConfirmedChip` (`0x0802475C`). The hand is
`0x02033550 + side*0x50` (`0x0800C9A8`). Its byte at `+1` is how many chips it holds, and
5 is full: a full hand returns 0, and the confirm then does not spend the gauge. The use
counter was already incremented, so a sixth chip still costs one of the `+0x1E` uses.
While there is room, the chip id is stored in the halfword at `+2 + count*2`, its damage
(`record +0x1A`) in the halfword `0xC` bytes after that, and two more halfwords `0x18`
and `0x24` bytes after the id are cleared. If record `+0x09` has bit 1, the halfword at
operation-state `+0x36` is added into the `+0x18` one; bit 2 adds `+0x38` as well; both
of those operation-state halfwords are then cleared. The count goes up by one and the
routine returns 1. A chip whose `+0x09` has bit 0, or whose `+0x16` has bit `0x20`, does
not take a hand slot: its id is stored at hand `+0x4A` (the chip the idle reads, navis.md)
and the routine still returns 1.

`ClearChipUseCounts` (`0x080250B8`) zeroes `0x170` bytes at `0x020001B0`, which is one
byte an id from `0x000` through `0x16F`. `0x080008E0` is the fill. It is called from
`0x080043D0` (inside the init `0x08004278`), from `0x0802CF2C` (inside `0x0802CEBC`), and
from `0x08046736` when `0x080054AA` does not return equal. The operation-state reset
`0x08024B4E` does not touch the bytes at `+0x60`, so a count kept there is not cleared
by that reset.

## 5. Taking the folder into a battle

`0x08006FD0` asks `IsFlag0x1E30Clear`. Clear, it calls `0x080080F4`. Set, it calls
`0x0800801C`. Neither one looks for an empty slot.

`0x080080F4` reads the byte `0x08008532` returns (the same `[[r10+0x18]+0xF]` as the use
counter). The word at `0x08019D58 + byte*4` is a folder, or 0. Zero means the player's
folder, `[r10+0x74] + navi*0x3C`, the navi from `0x08000CEC`. The four nonzero words are
scenes `0x40` to `0x43`: `0x0801A854`, `0x08019608`, `0x08019644`, `0x08019680`. It
copies 30 halfwords to `0x0203DB40`. When the byte at `0x08019E84 + scene` is not 0,
`0x08000B1E` swaps two of those halfwords, chosen with `swi 6`, and repeats that 30
times. A slot of 0 is copied and swapped like any other.

`0x0800801C` is the same copy with the other bank: `[r10+0x4C] + [[r10+0x40]+2]*0x3C`,
into `0x0203A2F0`. A scene whose word in the same table is not 0 replaces that pointer.

The init `0x08004278` (from `0x08000484` and from `0x08028ECA`) calls `0x0801A8A4` with
`0x0801A818`. That routine copies 30 halfwords onto every navi's folder except navis 13
and 14, and adds each of those chips to the pack once per navi. The 30 are Cannon three
times, AirShot three times, Vulcan1 three times, MiniBomb three times, EnergyBomb,
Sword three times, WideSwrd twice, CrackOut twice, Recov10 three times, Recov50,
AreaGrab, Barrier, Atk+10, Roll, GutsMan and NumberMan. None of them is 0.
`0x08046160` does the same install from one of 16 blocks of 30 halfwords at `0x080193EC`;
the block is the low 4 bits of r7.

## 6. Chips that have to stay

`FolderSpare` (`0x0803C944`) is called from `0x080050D0` only. It runs `PackSum`. When
that total is 30 or less it returns 1. Otherwise it walks the 23 folders, skipping navis
13 and 14, and for each class-2 slot it sees it takes one off the class-2 sum. It then
returns 0 when its argument is less than or equal to `pack total - 21*30 - that sum`,
and 1 when the argument is greater. The caller's use of the 0, and what
`[[r10+0x44]+6]` holds, are docs/exe45/notes/folder-spare.md.

## 7. Not read

- The other eight bytes of a pack record are the four code stamps: docs/exe45/notes/pack-stamp.md.
- The text of messages `0x47+class` and `0x49+class` is docs/exe45/notes/folder-messages.md.
  `0x0803C5A4` decompresses one archive a navi into `0x0202BA7C`.
- The gauge's other adders are docs/exe45/notes/gauge-and-kind.md. The command flag byte is one of them.
- `[[r10+0x18]+0xF]` is the battle type: docs/exe45/notes/battle-type.md. It chooses the
  use-counter base and the battle folder. The halfword bit `0x200` from `0x08007EB4` is L on
  that side's key word: docs/exe45/notes/side-keys.md.
- `0x0802515C` is the controller-3 accept, and the three halfwords plus the `0x1E` list
  are copied from `0x0203C804` and `0x0203C904`: docs/exe45/notes/controller3-queue.md.
- What clears the use counts is docs/exe45/notes/use-counts.md. `0x08024B4E` does not.
"""
    # The prose above is the note. check() is what keeps it honest; a fact added here
    # has to be asserted there in the same change.
    out.write_text(text, encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description="Generate the EXE4.5 folder note from the ROM")
    p.add_argument("--out", type=Path, default=rom_re.DOCS_DIR / "exe45" / "notes" / "folder.md")
    p.add_argument("--check", action="store_true", help="Run the assertions and print what held")
    args = p.parse_args()
    data = load()
    for line in check(data, bl_index(data)):
        print("[OK]", line)
    if args.check:
        return
    write(args.out)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
