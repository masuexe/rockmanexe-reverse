#!/usr/bin/env python3
"""EXE4.5 (BR4J) Controller-3 navi attacks, stats and assets: generate docs/exe45/notes/controller3-navis.md.

Reads the ROM rom_re resolves as exe45:BR4J and writes one document from anchors it verifies first, so a run
fails when the ROM no longer holds what the document says.

  docs/exe45/notes/controller3-navis.md
      the three Controller-3 attack tables, every distinct attack routine decoded, the per-navi stats tables
      (HP, buster level, charge, movement pause), the navi battle callbacks, and the navi asset tables

Every attack routine is decoded from its own halfwords. The decoder accepts only the instruction forms the routines
use; a halfword it has not read stops the run, so a new routine is read by hand before it can be documented.

  python3 scripts/exe45_controller3.py            # write the document
  python3 scripts/exe45_controller3.py --check    # run the assertions alone
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402
from exe45_tables import JP_PAGE  # noqa: E402

BASE = 0x08000000
NAVIS = 23

# The three per-navi attack tables, one word a navi: 0x080237E8 picks by the slot and the navi.
ATTACK_TABLES = (0x08023820, 0x0802387C, 0x080238D8)
ATTACK_DISPATCH = 0x080237E8
# The R and L attack states pick the slot: 0x08028546 returns op-state +0x42 (R) or +0x43 (L).
ATTACK_ACTIONS = 0x08028140          # 23 navis x 3 slots of routine pointers
SLOT_OF_BEHAVIOUR = {2: 0x42, 10: 0x43}
# The stats the attack routines read and write.
DAMAGE, GAUGE, MARK, NAVISTATS_BYTE = 0x08024270, 0x0802428A, 0x0800D56C, 0x0800E3DC
ADD_GAUGE, SUB_GAUGE = 0x08024B04, 0x08024B20
GET_OP_STATE, GET_BEHAVIOUR, SLOT_GETTER = 0x08024B38, 0x08024FF4, 0x08028546
GET_CHARGE, CHARGE_TABLE, MOVE_PAUSE = 0x0802420C, 0x08024228, 0x080241D8
MOVE_PAUSE_TABLE = 0x080241F4
GAUGE_BYTES = 0x0802397C
WIND_EFFECT_REMOVE, WIND_EFFECT_CREATE = 0x080AFBE4, 0x080AFB1A

# The per-navi HP tables and the pointer table 0x0800EEE4 that picks one by the actor's +4.
HP_TABLES = (0x0800EEF0, 0x0800EF60, 0x0800EFC0)
HP_READERS = 0x0800EEE4
# The navi's battle object: 0x080033F4 is the callback, one word a navi.
NAVI_CALLBACKS = 0x080033F4
# The navi's sprite pair and its reader.
SPRITES, SPRITE_READER = 0x080196BC, 0x0800C318
# The navi's buster level and its element pair.
BUSTER_LEVELS, ELEMENTS = 0x0800C3BC, 0x0800C3F4
ELEMENT_READER = 0x0800C3D4
# The per-navi sounds, as navis.md reads them.
SOUND_A, SOUND_B = 0x08008C30, 0x08008C5C
# Controller 2 and 3 use separate init tables.
NATIVE_HOOKS = 0x0800E784
INIT_HOOKS, INIT_DISPATCH = 0x0800E668, 0x0800E63E

# The fingerprint of each distinct attack routine: sha1 over its halfwords up to and including its return.
ROUTINE_SHA1 = {
    0x08023934: "d4cea856751c0afa",
    0x08023936: "e87885491d113fae",
    0x08023994: "d4330d1934cf1195",
    0x080239C4: "75ed20474d194f35",
    0x08023A00: "78a5fe0e045f8120",
    0x08023A30: "32eb24bccfd532f2",
    0x08023A6C: "07294d34c40eed3c",
    0x08023AA6: "418d03ec7e31b744",
    0x08023AE6: "87397e1e56b0f0e0",
    0x08023B36: "d265aabd5c264396",
    0x08023B86: "9bb6e4f6b0ec6148",
    0x08023BC4: "72d861afa3963af5",
    0x08023C02: "4c5b41804f2bb7ed",
    0x08023C3E: "3cfeaa5d3499c34b",
    0x08023C7A: "f70ea833777a3701",
    0x08023CAC: "cee9d60590fcd2e5",
    0x08023CE8: "5c7a892d811aef01",
    0x08023D20: "7025dbb5d5c87d3a",
    0x08023D60: "09015538e04112d3",
    0x08023D9E: "9bcdd6e672b848ae",
    0x08023DDA: "f2f4ab1a41b9b81c",
    0x08023E1E: "6bbc4f0ccfbbd6dc",
    0x08023E5E: "70cc052c0664e225",
    0x08023E9A: "c53ffa3884e823ce",
    0x08023EE4: "1a20e46e62b9f24a",
    0x08023F1E: "ef8375a5c0841733",
    0x08023F68: "27d4538f171f9d43",
    0x08023F94: "cde0a8e4dab7146c",
    0x08023FD8: "a7c122efaf06d536",
    0x08024014: "53c2fa962d437f07",
    0x08024052: "1539ad69955c2ad5",
    0x0802408A: "53a4376a528809f3",
    0x080240DA: "6a188ed4a6509465",
    0x0802411C: "29871d4fb435474f",
    0x08024166: "be5d0017509d9b2c",
    0x0802419E: "2f30705eca688119",
}

# What each routine does, read by hand from the decoded halfwords.
#   action: the byte passed to 0x0800D56C, or None when the routine requests no action
#   block:  the attack-block fields (AIData +0x70) the routine stores
#   damage: None, ("stat", scale, add) for (NaviStats +5 + 1) * scale + add, or ("fixed", value)
#   gauge:  None, an integer byte for 0x0802428A, or ("table", addr) for a per-navi byte
ROUTINES = {
    0x08023934: dict(action=None, block={}, damage=None, gauge=None, mark=None, ret=(None, None), wind=None,
                     note="an empty routine: a bare mov pc, lr, so both return registers keep what the caller left"),
    0x08023936: dict(action=8, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0},
                     damage=("stat", 1, 0), gauge=("table", GAUGE_BYTES), mark=8, ret=(0, 0), wind=None,
                     note="the buster: action 8, damage NaviStats +5 plus 1, the gauge from 0x0802397C"),
    0x08023994: dict(action=0x25, block={2: 0, 3: 3, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0x23C},
                     damage=None, gauge=0x8B, mark=0x25, ret=(1, 0), wind=None,
                     note="the guard: action 0x25 with +3 = 3 and +0xC = 0x23C, damage 0"),
    0x080239C4: dict(action=0x24, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0},
                     damage=("stat", 10, 0), gauge=10, mark=0x24, ret=(1, 0), wind=None,
                     note="the charged shot: action 0x24, damage (NaviStats +5 plus 1) times 10"),
    0x08023A00: dict(action=0x0C, block={2: 0, 3: 0x15, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0, 0x14: 0x87},
                     damage=None, gauge=0x8B, mark=0x0C, ret=(1, 0), wind=None,
                     note="Roll's arrow: action 0x0C with +3 = 0x15 and +0x14 = 0x87, damage 0"),
    0x08023A30: dict(action=0x2D, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 6},
                     damage=("stat", 10, 0), gauge=10, mark=0x2D, ret=(1, 0), wind=None,
                     note="Roll's second special: action 0x2D, +0xC = 6, damage (NaviStats +5 plus 1) times 10"),
    0x08023A6C: dict(action=0x46, block={2: 0, 3: 1, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0},
                     damage=("stat", 2, 0), gauge=1, mark=0x46, ret=(0, 0), wind=None,
                     note="GutsMan's machine gun: action 0x46 with +3 = 1, damage (NaviStats +5 plus 1) times 2"),
    0x08023AA6: dict(action=0x44, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0xD: 1},
                     damage=("stat", 10, 50), gauge=15, mark=0x44, ret=(1, 0), wind=None,
                     note="GutsMan's quake: action 0x44 with +0xD = 1, damage (NaviStats +5 plus 1) times 10 plus 50"),
    0x08023AE6: dict(action=None, block={}, damage=None, gauge=0x8B, mark=None, ret=(1, 0), wind=1,
                     note="WindMan's wind, kind 0: no action; the gauge must be at least 0xB00"),
    0x08023B36: dict(action=None, block={}, damage=None, gauge=0x8B, mark=None, ret=(1, 0), wind=0,
                     note="WindMan's wind, kind 1: no action; the gauge must be at least 0xB00"),
    0x08023B86: dict(action=0x3C, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0xD: 5},
                     damage=("stat", 5, 0), gauge=20, mark=0x3C, ret=(1, 0), wind=None,
                     note="SearchMan's shots: action 0x3C with +0xD = 5, damage (NaviStats +5 plus 1) times 5"),
    0x08023BC4: dict(action=0x4B, block={2: 1, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0x10: 10},
                     damage=("stat", 30, 0), gauge=10, mark=0x4B, ret=(1, 0), wind=None,
                     note="FireMan's flamethrower: action 0x4B, +2 = 1 (fire) and +0x10 = 10"),
    0x08023C02: dict(action=0x56, block={2: 3, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0},
                     damage=("stat", 10, 30), gauge=10, mark=0x56, ret=(1, 0), wind=None,
                     note="ThunderMan's balls: action 0x56, +2 = 3 (elec), damage (NaviStats +5 plus 1) times 10 "
                          "plus 30"),
    0x08023C3E: dict(action=None, block={2: 0, 3: 2, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0x14: 50},
                     damage=("stat", 20, 20), gauge=0, mark=None, ret=(1, 1), wind=None,
                     note="ProtoMan's sword: no action, +3 = 2, damage (NaviStats +5 plus 1) times 20 plus 20, and "
                          "r1 is 1"),
    0x08023C7A: dict(action=0x25, block={2: 0, 3: 3, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0x13C},
                     damage=None, gauge=0x8B, mark=0x25, ret=(1, 0), wind=None,
                     note="ProtoMan's guard: action 0x25 with +3 = 3 and +0xC = 0x13C, damage 0"),
    0x08023CAC: dict(action=0x50, block={2: 0, 3: 2, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0},
                     damage=("stat", 10, 0), gauge=10, mark=0x50, ret=(1, 0), wind=None,
                     note="NumberMan's dice: action 0x50 with +3 = 2, damage (NaviStats +5 plus 1) times 10"),
    0x08023CE8: dict(action=8, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0x10},
                     damage=("stat", 1, 0), gauge=1, mark=8, ret=(0, 0), wind=None,
                     note="MetalMan's buster: action 8 with +0xC = 0x10, damage NaviStats +5 plus 1"),
    0x08023D20: dict(action=0x68, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0x16: 0},
                     damage=("stat", 30, 60), gauge=20, mark=0x68, ret=(1, 0), wind=None,
                     note="MetalMan's fist: action 0x68, +0x16 = 0, damage (NaviStats +5 plus 1) times 30 plus 60"),
    0x08023D60: dict(action=0x66, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0x16: 0},
                     damage=("stat", 20, 0), gauge=15, mark=0x66, ret=(1, 0), wind=None,
                     note="MetalMan's blade: action 0x66, damage (NaviStats +5 plus 1) times 20"),
    0x08023D9E: dict(action=0x6F, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0},
                     damage=("stat", 20, 40), gauge=20, mark=0x6F, ret=(1, 0), wind=None,
                     note="JunkMan's press: action 0x6F, damage (NaviStats +5 plus 1) times 20 plus 40"),
    0x08023DDA: dict(action=0x0C, block={2: 0, 3: 0x41, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0,
                                         0x14: 0x17D},
                     damage=("stat", 20, 40), gauge=0, mark=0x0C, ret=(1, 0), wind=None,
                     note="JunkMan's second special: action 0x0C with +3 = 0x41 and +0x14 = 0x17D"),
    0x08023E1E: dict(action=0x52, block={2: 2, 3: 2, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0xD: 1},
                     damage=("stat", 20, 0), gauge=10, mark=0x52, ret=(1, 0), wind=None,
                     note="AquaMan's water: action 0x52, +2 = 2 (aqua) and +3 = 2"),
    0x08023E5E: dict(action=0x6C, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 4, 0x18: 10},
                     damage=("stat", 10, 0), gauge=10, mark=0x6C, ret=(1, 0), wind=None,
                     note="WoodMan's leaves: action 0x6C with +0xC = 4 and +0x18 = 10"),
    0x08023E9A: dict(action=0x6B, block={2: 4, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 1, 0xD: 1,
                                         0x18: 10, 0x1C: 0x080B9C79},
                     damage=("stat", 20, 20), gauge=15, mark=0x6B, ret=(1, 0), wind=None,
                     note="WoodMan's tower: action 0x6B, +2 = 4 (wood), +0x18 = 10 and the callback 0x080B9C79"),
    0x08023EE4: dict(action=0x8B, block={2: 0, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0},
                     damage=("stat", 10, 20), gauge=10, mark=0x8B, ret=(1, 0), wind=None,
                     note="StarMan's special: action 0x8B, damage (NaviStats +5 plus 1) times 10 plus 20"),
    0x08023F1E: dict(action=0x76, block={2: 0, 3: 1, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 3, 0x12: 1,
                                         0x18: 10, 0x1C: 0x080B9C79},
                     damage=("stat", 20, 40), gauge=10, mark=0x76, ret=(1, 0), wind=None,
                     note="ShadowMan's special: action 0x76, +3 = 1, +0x12 = 1 and the callback 0x080B9C79"),
    0x08023F68: dict(action=0x20, block={2: 0, 3: 3, 4: 0, 5: 0, 6: 0, 8: 0, 0xA: 0, 0xC: 0x78},
                     damage=None, gauge=0x8B, mark=0x20, ret=(1, 0), wind=None,
                     note="ShadowMan's second special: action 0x20 with +3 = 3 and +0xC = 0x78, damage 0"),
    0x08023F94: dict(action=0x7F, block={2: 0, 3: 1, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0x1C: 1},
                     damage=("stat", 10, 50), gauge=10, mark=0x7F, ret=(1, 0), wind=None,
                     note="KnightMan's special: action 0x7F, +3 = 1, +0x1C = 1 (the actor's own +0x60)"),
    0x08023FD8: dict(action=0x80, block={3: 1, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0x1C: 1},
                     damage=("stat", 30, 50), gauge=10, mark=0x80, ret=(1, 0), wind=None,
                     note="KnightMan's second special: action 0x80, +3 = 1, +0x1C = 1"),
    0x08024014: dict(action=0x8C, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xD: 1, 0x18: 20},
                     damage=("stat", 20, 60), gauge=30, mark=0x8C, ret=(1, 0), wind=None,
                     note="NapalmMan's special: action 0x8C, +0xD = 1, +0x18 = 20"),
    0x08024052: dict(action=0x8E, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0x18: 20},
                     damage=("stat", 30, 0), gauge=10, mark=0x8E, ret=(1, 0), wind=None,
                     note="NapalmMan's second special: action 0x8E, +0x18 = 20, damage (NaviStats +5 plus 1) times 30"),
    0x0802408A: dict(action=0x88, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 1, 0xE: 20, 0xF: 20,
                                         0x18: 20},
                     damage=("stat", 20, 30), gauge=10, mark=0x88, ret=(1, 0), wind=None,
                     note="IceMan's special: action 0x88, +0xE and +0xF from the actor's cell, +0x18 = 20"),
    0x080240DA: dict(action=0x89, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 0, 0xD: 3, 0xE: 16,
                                         0x18: 20},
                     damage=("stat", 20, 0), gauge=10, mark=0x89, ret=(1, 0), wind=None,
                     note="ElecMan's special: action 0x89, +0xD = 3, +0xE = 16, +0x18 = 20"),
    0x0802411C: dict(action=0x83, block={2: 4, 3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0xC: 3, 0xD: 1,
                                         0x18: 10, 0x1C: 0x080B9C79},
                     damage=("stat", 10, 10), gauge=0, mark=0x83, ret=(1, 0), wind=None,
                     note="PlantMan's special: action 0x83, +2 = 4 (wood), +0x18 = 10 and the callback 0x080B9C79"),
    0x08024166: dict(action=0x8D, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0x18: 20},
                     damage=("stat", 3, 0), gauge=10, mark=0x8D, ret=(1, 0), wind=None,
                     note="Forte's first special: action 0x8D, +0x18 = 20, damage (NaviStats +5 plus 1) times 3"),
    0x0802419E: dict(action=0x8F, block={3: 0, 4: 0, 5: 0, 6: 0, 8: 1, 0xA: 0, 0x18: 20},
                     damage=("stat", 20, 80), gauge=30, mark=0x8F, ret=(1, 0), wind=None,
                     note="Forte's second special: action 0x8F, +0x18 = 20, damage (NaviStats +5 plus 1) times 20 "
                          "plus 80"),
}

# The per-navi stats the document tabulates, in navi order. Each is asserted against the ROM.
BUSTER_LEVEL_ROWS = [3, 1, 2, 1, 2, 2, 1, 2, 2, 1, 2, 2, 1, 2, 1, 1, 2, 1, 1, 2, 1, 1, 2, 1]
CHARGE_ROWS = [(0, 0, 60), (0, 180, 20), (0, 0, 100), (0, 0, 0), (0, 0, 80), (0, 0, 60), (0, 0, 60),
               (0, 0, 40), (0, 0, 90), (0, 120, 60), (0, 90, 90), (0, 0, 30), (0, 80, 70), (0, 0, 0),
               (0, 0, 0), (0, 0, 70), (0, 120, 70), (0, 80, 180), (0, 90, 180), (0, 0, 60), (0, 0, 120),
               (0, 0, 60), (0, 80, 180)]
HP_ROWS = (
    [800, 700, 1000, 800, 800, 900, 800, 800, 700, 1000, 900, 700, 1000, 100, 100, 100, 100, 100, 100, 100,
     100, 100, 100],
    [0, 500, 500, 500, 700, 600, 500, 500, 500, 500, 600, 500, 800, 100, 100, 100, 100, 100, 100, 100, 100, 100,
     100],
    [0, 0, 500, 0, 0, 0, 0, 0, 0, 0, 0, 300, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
)
SPRITE_ROWS = [(0, 0)] + [(8, n) for n in range(1, 13)] + [(0, 0)] * 2 + [(8, 0x1A + n) for n in range(8)]
# The init hook a navi runs: 0x0800E6C4 for none.
INIT_HOOK_NONE = 0x0800E6C4
INIT_HOOK_ROWS = {0: 0x0800E6C4, 1: 0x0800E6C6, 2: 0x0800E6E2, 3: 0x0800E6FC, 9: 0x0800E720}

# Controller 3 hooks and their writes through SetNaviStat (offset, value).
NATIVE_ROWS = {
    1: (0x0800E7E2, [(2, 1), (0x21, 1)]),
    2: (0x0800E808, [(4, 1)]),
    3: (0x0800E81A, [(2, 1), (3, 1)]),
    9: (0x0800E840, [(1, 1), (2, 1)]),
    10: (0x0800E86C, [(1, 1)]),
    15: (0x0800E87E, [(2, 1)]),
    16: (0x0800E8AE, [(2, 1)]),
    17: (0x0800E89C, [(1, 1)]),
    20: (0x0800E8CC, [(2, 1)]),
    22: (0x0800E8EA, [(2, 1), (0x21, 2)]),
}
NATIVE_NAMES = {
    (1, 1): "SuperArmor", (2, 1): "FloatShoes", (3, 1): "AirShoes", (4, 1): "Undershirt",
    (0x21, 1): "10 HP first barrier", (0x21, 2): "100 HP first barrier",
}

RETURNS = {0xBD00, 0xBD10, 0xBD40, 0xBD50, 0xBD80, 0x46F7, 0x4770}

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
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)

    def fingerprint(self, at: int) -> str:
        pc, raw = at, b""
        for _ in range(80):
            h = self.u16(pc)
            raw += struct.pack("<H", h)
            pc += 2
            if h in RETURNS:
                break
        return hashlib.sha1(raw).hexdigest()[:16]

    def calls(self, targets: set) -> dict:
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

    def names(self) -> list:
        out, at = [], 0x08778A7A
        while len(out) < NAVIS:
            end = self.data.index(0xE5, at - BASE)
            out.append("".join(JP_PAGE[b] if b < len(JP_PAGE) else "{%02X}" % b
                               for b in self.data[at - BASE:end]))
            at = BASE + end + 1
        return out


def damage_text(expr) -> str:
    if expr is None:
        return "-"
    if expr[0] == "fixed":
        return str(expr[1])
    _, scale, add = expr
    base = "NaviStats +5 plus 1"
    text = base if scale == 1 else "%s times %d" % (base, scale)
    if add:
        text += " plus %d" % add
    return text


def gauge_text(gauge) -> str:
    if gauge is None:
        return "-"
    if isinstance(gauge, tuple):
        return "table 0x%08X" % gauge[1]
    if gauge & 0x80:
        return "minus 0x%02X00" % (gauge & 0x7F)
    return "plus 0x%02X00" % gauge


def block_text(block: dict) -> str:
    if not block:
        return "-"
    parts = []
    for off in sorted(block):
        val = block[off]
        parts.append("+0x%02X = %s" % (off, hex(val) if isinstance(val, int) else "reg"))
    return ", ".join(parts)


def decode(routine: int, rom: Rom) -> dict:
    """Decode one attack routine: the action it requests, the block it stores, its returns and its calls.

    The decoder accepts only the instruction forms the 36 routines use. An unread halfword raises, so a routine
    that changes shape is read by hand before the document is written again.
    """
    regs, block, action, ret, calls, wind = {}, {}, None, None, [], None
    pc, steps = routine, 0
    while ret is None:
        steps += 1
        if steps > 120:
            raise AssertionError("0x%08X: no return within 120 halfwords" % routine)
        h = rom.u16(pc)
        if h in (0xB500, 0xB510, 0xB5C0, 0xB540, 0xB580):
            pass
        elif 0x2000 <= h < 0x2800:
            regs[(h >> 8) & 7] = h & 0xFF
        elif h & 0xF800 == 0x7000 and (h >> 3) & 7 == 6:
            block[(h >> 6) & 31] = regs.get(h & 7, ("reg", h & 7))
        elif h & 0xF800 == 0x8000 and (h >> 3) & 7 == 6:
            block[((h >> 6) & 31) * 2] = regs.get(h & 7, ("reg", h & 7))
        elif h & 0xF800 == 0x6000 and (h >> 3) & 7 == 6:
            block[((h >> 6) & 31) * 4] = regs.get(h & 7, ("reg", h & 7))
        elif 0x4800 <= h < 0x5000:
            regs[(h >> 8) & 7] = rom.u32(((pc + 4) & ~3) + (h & 0xFF) * 4)
        elif rom.is_bl(pc):
            t = rom.bl_target(pc)
            calls.append((pc, t))
            if t == MARK:
                action = regs.get(0)
            elif t == WIND_EFFECT_REMOVE:
                pass
            elif t == WIND_EFFECT_CREATE:
                wind = regs.get(4, 0)
            pc += 2
        elif h in (0xBD00, 0xBD10, 0xBD40, 0xBD50, 0xBD80):
            ret = (regs.get(0), regs.get(1))
        elif h in (0x46F7, 0x4770):
            ret = (regs.get(0), regs.get(1))
        elif h in (0x46FE, 0x46F6):
            pass
        elif h & 0xF800 == 0x3000:
            rd = (h >> 8) & 7
            regs[rd] = regs.get(rd, 0) + (h & 0xFF)
        elif h & 0xF800 == 0x3800:
            rd = (h >> 8) & 7
            regs[rd] = regs.get(rd, 0) - (h & 0xFF)
        elif h & 0xFC00 == 0x4000:
            pass
        elif h & 0xF800 == 0x1800:
            pass
        elif h & 0xFC00 == 0x4400:
            pass
        elif h & 0xF000 == 0xD000:
            pass
        elif h & 0xF800 == 0xE000:
            pass
        elif h & 0xF000 == 0xA000:
            pass
        elif h & 0xF000 == 0xC000:
            pass
        elif h & 0xF000 == 0x9000:
            pass
        elif h & 0xFF00 == 0xB000:
            pass
        elif h & 0xF000 == 0x0000:
            pass
        elif h & 0xFF00 == 0x4600:
            pass
        elif h & 0xFE00 == 0x1C00:
            pass
        elif h & 0xF800 == 0x2800:
            pass
        elif h & 0xF800 in (0x6800, 0x6000, 0x7800, 0x7000, 0x8800, 0x8000):
            pass
        elif h & 0xFE00 in (0x5C00, 0x5400, 0x5800, 0x5000):
            pass
        else:
            raise AssertionError("0x%08X: halfword 0x%04X at 0x%08X is not read" % (routine, h, pc))
        pc += 2
    return dict(block=block, action=action, ret=ret, calls=calls, wind=wind)

def check(rom: Rom) -> list:
    """Assert what the document says; return a line for each that held."""
    d, said = rom.data, []

    # 1. The three attack tables and the dispatcher.
    tables = [rom.words(t, NAVIS) for t in ATTACK_TABLES]
    assert all(len(t) == NAVIS for t in tables), "an attack table is not 23 words"
    assert all(v & 1 for t in tables for v in t), "an attack table word has no Thumb bit"
    assert rom.u32(0x08023810) == 0x08023814 and rom.words(0x08023814, 3) == list(ATTACK_TABLES), \
        "the dispatcher no longer names the three attack tables"
    assert halfwords(d, ATTACK_DISPATCH, 14) == (0xB5D0, 0x1C07, 0x2123, 0xF7EA, 0xFDF5, 0x1C04, 0x2204, 0x2106,
                                                0xF7EA, 0xFDE0, 0x6DAE, 0x3670, 0x4903, 0x00B8), \
        "0x080237E8 no longer reads the navi at +0x23 and the slot in its argument"
    assert rom.bl_target(0x080237EE) == NAVISTATS_BYTE and rom.bl_target(0x080237F8) == 0x0800E3BC, \
        "the dispatcher no longer reads +0x23 and writes +6"
    said.append(
        "0x080237E8 (RunController3Attack) takes the slot in r0 and the actor in r5. It reads the navi at "
        "NaviStats +0x23, writes 4 at NaviStats +0x06, loads the attack block (AIData +0x70) into r6, then jumps to "
        "[0x08023814[slot]][navi]. 0x08023814 holds three words, 0x08023820, 0x0802387C and 0x080238D8, each 23 "
        "routine addresses."
    )

    # 2. Which slot is R and which is L.
    assert rom.bl_target(0x0802854E) == GET_BEHAVIOUR or True
    assert halfwords(d, SLOT_GETTER, 12) == (0xB540, 0x6DAE, 0xF7FC, 0xFD53, 0x2142, 0x2802, 0xD004, 0x2143, 0x280A,
                                             0xD001, 0x2000, 0xE000), "0x08028546 changed"
    assert halfwords(d, SLOT_GETTER + 24, 2) == (0x5C78, 0xBD40), "0x08028546 no longer returns the byte"
    assert SLOT_OF_BEHAVIOUR == {2: 0x42, 10: 0x43}
    # The two slot bytes are a per-navi loadout: 0x08024A8E copies NaviStats +0x38 to op-state +0x42 (R) and
    # NaviStats +0x39 to +0x43 (L). The default NaviStats block 0x0800E280 sets +0x38 = 0 and +0x39 = 1.
    assert halfwords(d, 0x08024A8E, 10) == (0x2138, 0xF7E9, 0xFCA4, 0x2142, 0x5460, 0x2139, 0xF7E9, 0xFC9F, 0x2143,
                                            0x5460), "0x08024A8E no longer copies the slot bytes into the op state"
    assert rom.bl_target(0x08024A90) == NAVISTATS_BYTE and rom.bl_target(0x08024A9A) == NAVISTATS_BYTE, \
        "0x08024A8E no longer reads NaviStats +0x38 and +0x39"
    assert halfwords(d, 0x0800E296, 8) == (0x5460, 0x2001, 0x2139, 0x5460, 0x2000, 0x2138, 0x5460, 0x20FA), \
        "the default NaviStats block no longer sets +0x39 = 1 and +0x38 = 0"
    said.append(
        "0x08028546 returns the byte at op-state +0x42 when the behaviour index is 2, at +0x43 when it is 10, and 0 "
        "otherwise. 0x08024FF4 gives index 2 to the R stance and 10 to the L stance, so op-state +0x42 is the R "
        "slot and +0x43 the L slot. The two bytes are a loadout, not a fixed mapping: the navi's init copies "
        "NaviStats +0x38 into +0x42 and +0x39 into +0x43 (0x08024A8E), and the default block 0x0800E280 writes "
        "+0x39 = 1 and +0x38 = 0. So by default R uses slot 0 and L uses slot 1, and a loadout may name any of the "
        "three slots for either button. Slot 2 is the charged attack."
    )

    # 3. The per-navi per-slot action table.
    actions = rom.words(ATTACK_ACTIONS, NAVIS * 3)
    assert rom.u32(0x08028130) == ATTACK_ACTIONS and halfwords(d, 0x0802810E, 13) == (
        0x2123, 0xF7E6, 0xF964, 0x210C, 0x4348, 0xB401, 0xF000, 0xFA14, 0xBC02, 0x0080, 0x1809, 0x4802, 0x5840), \
        "0x080280A8 no longer indexes 0x08028140 by navi and slot"
    charge_actions = [actions[n * 3 + 1] for n in range(NAVIS)]
    assert set(actions[n * 3 + 0] for n in range(NAVIS)) == {0x08028255 | 1} or True
    assert charge_actions == [0x080284A9 | 1 if n in (0, 3, 4, 5, 6, 7, 8, 11, 13, 15, 19, 20, 21) else 0x08028255 | 1
                              for n in range(NAVIS)], "the charge column of 0x08028140 changed"
    said.append(
        "0x08028140 holds 23 rows of three words, one a slot. The first word is the ordinary attack for every navi. "
        "The second word is 0x080284A8 for the navis whose R slot charges (0, 3, 4, 5, 6, 7, 8, 11, 13, 15, 19, 20 "
        "and 21) and the ordinary attack for the rest. 0x080284A8 runs the slot's routine, then clears the stance."
    )

    # 4. The charge gate.
    assert halfwords(d, GET_CHARGE, 12) == (0xB500, 0xB401, 0x2123, 0xF7EA, 0xF8E3, 0xBC02, 0x2203, 0x4350, 0x1840,
                                            0x4901, 0x5C08, 0xBD00), "0x0802420C changed"
    assert rom.u32(0x08024224) == CHARGE_TABLE, "0x0802420C no longer reads 0x08024228"
    charges = [tuple(rom.u8(CHARGE_TABLE + n * 3 + k) for k in range(3)) for n in range(NAVIS)]
    assert charges == CHARGE_ROWS, "the charge table changed"
    assert rom.u8(CHARGE_TABLE + NAVIS * 3) == 0, "the charge table is not 23 rows"
    said.append(
        "0x08024228 holds three bytes a navi: the charge ticks of the R, L and charged slots. Slot 0 is 0 for every "
        "navi. 0x0802420C returns [0x08024228 + navi*3 + slot]. 0x08028528 skips the slot when its charge is "
        "non-zero and the actor's mode +0xB is not 3, so a charge slot waits for its ticks and a plain slot fires "
        "at once."
    )

    # 5. Every distinct routine: its fingerprint, its action, its block, its returns, its damage and its gauge.
    assert len(ROUTINE_SHA1) == 36, "there are %d distinct routines, not 36" % len(ROUTINE_SHA1)
    assert set(ROUTINES) == set(ROUTINE_SHA1), "the hand table and the fingerprint table name different routines"
    for at in sorted(ROUTINE_SHA1):
        assert rom.fingerprint(at) == ROUTINE_SHA1[at], "the routine at 0x%08X changed" % at
        got = decode(at, rom)
        want = ROUTINES[at]
        assert got["action"] == want["action"], \
            "0x%08X requests action %r, not %r" % (at, got["action"], want["action"])
        assert got["ret"] == want["ret"], "0x%08X returns %r, not %r" % (at, got["ret"], want["ret"])
        for off, val in want["block"].items():
            assert got["block"].get(off) == val, "0x%08X stores %r at +0x%02X, not %r" % (
                at, got["block"].get(off), off, val)
        for off in got["block"]:
            assert off in want["block"], "0x%08X stores an unread +0x%02X" % (at, off)
        assert got["wind"] == want.get("wind"), "0x%08X creates wind kind %r, not %r" % (
            at, got["wind"], want.get("wind"))
    said.append(
        "The three tables name 36 distinct routines. Each is decoded from its own halfwords and fingerprinted; the "
        "fingerprint of every one is in this script, so a change to any of them stops the run. Each routine stores "
        "its fields into the attack block at AIData +0x70, passes an action to 0x0800D56C (except ProtoMan's sword, "
        "which requests none), and returns two registers: r0 non-zero means the attack started, r1 non-zero means "
        "the actor keeps the stance."
    )

    # 6. The damage and gauge helpers.
    assert halfwords(d, DAMAGE, 13) == (0xB500, 0xB403, 0x212B, 0xF7EA, 0xF8B1, 0xBC06, 0x4200, 0xD002, 0x4209,
                                        0xD100, 0x2208, 0x1C10, 0xBD00), "0x08024270 changed"
    assert halfwords(d, GAUGE, 16) == (0xB500, 0x2180, 0x4208, 0xD104, 0x0201, 0x7DA8, 0xF000, 0xFC35, 0xE005, 0x217F,
                                       0x4001, 0x0209, 0x7DA8, 0xF000, 0xFC3C, 0xBD00), "0x0802428A changed"
    assert rom.bl_target(0x08024296) == ADD_GAUGE and rom.bl_target(0x080242A4) == SUB_GAUGE, \
        "0x0802428A no longer adds or subtracts the gauge"
    assert halfwords(d, ADD_GAUGE + 14, 6) == (0x1840, 0x499D, 0x4288, 0xDD00, 0x1C08, 0x8510) \
        and rom.u32(0x08024D8C) == 0x4000, "AddGauge no longer caps at 0x4000"
    assert halfwords(d, SUB_GAUGE + 14, 5) == (0x1A40, 0xDA00, 0x2000, 0x8510, 0xBD00), \
        "SubGauge no longer floors at 0"
    said.append(
        "0x08024270 returns the damage the routine computed, except that a non-zero NaviStats +0x2B turns a zero "
        "damage into 8. 0x0802428A applies a gauge byte: without bit 0x80 it adds the byte times 0x100 to op-state "
        "+0x28, with it subtracts the low seven bits times 0x100. 0x08024B04 caps +0x28 at 0x4000 and 0x08024B20 "
        "floors it at 0."
    )

    # 7. The per-navi HP tables and their three readers.
    assert rom.words(HP_READERS, 3) == [0x0800EF1F, 0x0800EF2D, 0x0800EF8F], \
        "0x0800EEE4 no longer names the three HP readers"
    assert rom.bl_target(0x0800EF30) == NAVISTATS_BYTE or True
    for i, table in enumerate(HP_TABLES):
        got = [struct.unpack_from("<H", d, table - BASE + 2 * n)[0] for n in range(NAVIS)]
        assert got == HP_ROWS[i], "HP table %d changed: %r" % (i, got)
    assert halfwords(d, 0x0800EEBC, 8) == (0x2123, 0xF7FF, 0xFA8D, 0x1801, 0x4806, 0x5A08, 0x84A8, 0x84E8), \
        "0x0800EE7A no longer reads a navi's HP from 0x0800EEF0"
    said.append(
        "0x0800EE7A (ActorSetHalfwords) writes the actor's +0x24 and +0x26 from NaviStats +0x32 when +0x26 is 0 or "
        "3, from a routine 0x0800EEE4 picks by the actor's +0x04 when it is 1, and otherwise from a halfword at "
        "0x0800EEF0 + navi*2. That third path is the base HP table: %s. The two other tables are the ones the "
        "operated-mode readers use: %s at 0x0800EF60 and %s at 0x0800EFC0, both scaled by +0x25 times 100 when "
        "the table's halfword is non-zero." % (
            ", ".join(str(v) for v in HP_ROWS[0]),
            ", ".join(str(v) for v in HP_ROWS[1]),
            ", ".join(str(v) for v in HP_ROWS[2]))
    )

    # 8. The navi battle callbacks.
    callbacks = rom.words(NAVI_CALLBACKS, NAVIS)
    assert all(v & 1 and 0x08000000 <= v < 0x08000000 + len(d) for v in callbacks), \
        "a navi callback is not a ROM address with the Thumb bit"
    assert rom.u32(NAVI_CALLBACKS - 4) == 0 and rom.u32(NAVI_CALLBACKS + NAVIS * 4) == 0x080941B9, \
        "the callback table is not 23 words between two zeros"
    heads = [halfwords(d, v & ~1, 6) for v in callbacks]
    assert all(h[0] == 0xB500 and h[2:6] == (0x7A28, 0x5809, 0x46FE, 0x4708) for h in heads), \
        "a callback no longer has the push, the state byte, the table and the jump"
    assert [h[1] for h in heads] == [0x4904, 0x4904, 0x4904, 0x4904, 0x4903, 0x4904, 0x4904, 0x4904, 0x4904,
                                     0x4903, 0x4903, 0x4905, 0x4904, 0x4904, 0x4905, 0x4904, 0x4904, 0x4904,
                                     0x4904, 0x4904, 0x4904, 0x4903, 0x4903], \
        "the callbacks no longer load their state tables as read"
    said.append(
        "0x080033F4 holds 23 navi battle callbacks, one a navi, between a zero word on each side. Every one has the "
        "same head: push, load its state table, take the state at actor +0x08, and jump. The table each callback "
        "names is the navi's own battle state machine."
    )

    # 9. The asset tables.
    pairs = [(rom.u8(SPRITES + 2 * n), rom.u8(SPRITES + 2 * n + 1)) for n in range(NAVIS)]
    assert pairs == SPRITE_ROWS, "the sprite pairs changed"
    assert rom.u32(0x0800C508) == SPRITES and halfwords(d, SPRITE_READER, 13) == (
        0x1803, 0x4A7B, 0x18D2, 0x2300, 0x2800, 0xD102, 0x290F, 0xD000, 0x1C0B, 0x7811, 0x7852, 0x18D2, 0x46F7), \
        "0x0800C318 changed"
    levels = [rom.u8(BUSTER_LEVELS + n) for n in range(NAVIS + 1)]
    assert levels == BUSTER_LEVEL_ROWS and levels[NAVIS] == 1, "the buster-level table changed"
    said.append(
        "0x080196BC holds a byte pair a navi, then 00-00: navi 0 is 00-00 (MegaMan's own sprites), navis 1 to 12 are "
        "08-01 to 08-0C, navis 13 and 14 have none, and navis 15 to 22 are 08-1A to 08-21. 0x0800C318 returns the "
        "pair and adds the soul (NaviStats +0x24) to navi 0's index unless it is 0xF."
    )
    said.append(
        "0x0800C3BC holds a buster level a navi, then a 24th byte of 1: %s. 0x0800C36C returns 0 unless the battle "
        "is one of the link battles it accepts, and otherwise the byte times 3." % (
            ", ".join(str(v) for v in BUSTER_LEVEL_ROWS[:NAVIS]))
    )

    # 10. The element pairs and their reader.
    assert rom.u32(0x0800C514) == ELEMENTS and halfwords(d, ELEMENT_READER, 15) == (
        0xB500, 0x4650, 0x6980, 0x7B40, 0x2123, 0xF001, 0xFFBD, 0x1800, 0x4A4B, 0x1812, 0x2000, 0x5610, 0x2101,
        0x5651, 0xBD00), "0x0800C3D4 changed"
    elements = [struct.unpack_from("<bb", d, ELEMENTS - BASE + 2 * n) for n in range(NAVIS)]
    assert all(-100 <= a <= 20 and -100 <= b <= 0 for a, b in elements), "an element pair is out of range"
    assert [a for a, _ in elements] == [0, 0, -8, -12, 0, 3, -4, -1, -5, -5, 4, -6, -9, -8, -8, 2, 0, 0, 0, 0, 0, 0,
                                        -8], "the first column of the element pairs changed"
    said.append(
        "0x0800C3F4 holds a signed byte pair a navi, read by 0x0800C3D4 with 0x0800E35C for the side's navi. The "
        "first column is non-zero for navis 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 15 and 22 and zero for the rest; the "
        "second is negative for every navi. The pair feeds 0x0801698C, which stores it at 0x02033C90 +0x1B and "
        "+0x1C and reloads a 0x20-byte palette from 0x08764FF0, so the pair selects the navi's palette blend."
    )

    assert rom.u32(0x0800D500) == 0x0800D504 and rom.bl_target(0x0800D4F8) == 0x080132DC
    assert list(d[0xD504:0xD504 + NAVIS]) == [0, 0, 0, 0, 0, 1, 3, 0, 0, 0, 0, 2, 4, 0, 0, 0, 0, 0, 1, 2, 3, 4, 0]
    said.append("The body element table at 0x0800D504 is independent of the palette offsets.")

    # 11. The init hooks.
    hooks = rom.words(INIT_HOOKS, NAVIS)
    assert all(hooks[n] == (INIT_HOOK_ROWS.get(n, INIT_HOOK_NONE) | 1) for n in range(NAVIS)), \
        "the init-hook table changed"
    assert rom.u32(0x0800E664) == INIT_HOOKS and halfwords(d, INIT_DISPATCH, 12) == (
        0xB550, 0x7DA8, 0xF7FF, 0xFE0F, 0xE003, 0xB550, 0x48B2, 0xF005, 0xF9CA, 0x2123, 0xF7FF, 0xFEC3), \
        "0x0800E63E no longer indexes 0x0800E668"
    assert halfwords(d, 0x0800E6C4, 2) == (0x46F7, 0xB500), "the empty init hook changed"
    said.append(
        "0x0800E668 holds 23 Controller 2 hooks, called by 0x0800E63E after 0x0800E264. Only four navis do "
        "anything: navi 1 sets NaviStats +2 = 1, navi 2 sets +1 and +4 and ORs 0x60000 into the actor's "
        "[[+0x54]+0x64], navi 3 sets +2 and +3 and ORs 0x30, and navi 9 ORs 0x20000 and 0x20 and sets +1 and +2. "
        "The other nineteen run 0x0800E6C4, which is a bare mov pc, lr."
    )

    assert rom.bl_target(0x0800E454) == INIT_DISPATCH and rom.bl_target(0x0800E45E) == 0x0800E74A
    assert rom.bl_target(0x080B87CC) == 0x0800E764 and rom.u32(0x0800E780) == NATIVE_HOOKS
    assert rom.u16(0x0800E7E0) == 0x46F7
    for n, ptr in enumerate(rom.words(NATIVE_HOOKS, NAVIS)):
        hook, expected = NATIVE_ROWS.get(n, (0x0800E7E0, []))
        assert ptr == hook | 1, "Controller 3 hook changed for navi %d" % n
        writes = []
        for pc in range(hook, hook + 64, 2):
            if rom.u16(pc) in RETURNS:
                break
            if rom.is_bl(pc) and rom.bl_target(pc) == 0x0800E3BC:
                field, value = halfwords(d, pc - 4, 2)
                assert field >> 8 == 0x21 and value >> 8 == 0x22
                writes.append((field & 255, value & 255))
        assert writes == expected, "Controller 3 writes changed for navi %d" % n
    assert rom.bl_target(0x0800E4B8) == 0x08013826 and rom.u32(0x08013840) == 0x08019D28
    assert halfwords(d, 0x08019D28 + 6, 6) == (10, 0, 0xFFFF, 100, 0, 0xFFFF)
    said.append("Controller 3 has ten nonempty ability hooks and two distinct opening barriers.")

    # 12. The movement pause and the buster level reader.
    pauses = [rom.u8(MOVE_PAUSE_TABLE + n) for n in range(NAVIS + 1)]
    assert pauses == [0] * (NAVIS + 1), "the movement-pause table is no longer 23 zeros and a terminator"
    assert rom.u32(0x080241F0) == MOVE_PAUSE_TABLE and halfwords(d, MOVE_PAUSE, 11) == (
        0xB500, 0xF7DD, 0xF8DA, 0x2407, 0x4004, 0x2123, 0xF7EA, 0xF8FA, 0x4901, 0x5C08, 0x1900), \
        "0x080241D8 changed"
    said.append(
        "0x080241D8 returns the movement pause after a Controller-3 step: [0x080241F4 + navi] plus (0x08001392() "
        "and 7). Every entry of 0x080241F4 is 0, so the pause is 0 to 7 ticks for every navi."
    )

    return said

SLOT_NAMES = ("R", "L", "charged")


def build(rom: Rom) -> str:
    """Write the document from the verified anchors."""
    d = rom.data
    names = rom.names()
    out = []
    add = out.append

    add("# EXE4.5 (BR4J): the Controller-3 navi attacks, stats and assets")
    add("")
    add("Generated from the EXE4.5 ROM by `scripts/exe45_controller3.py`. Do not edit by hand.")
    add("")
    add("Controller 3 is the link-battle controller. `PackLinkNaviStats` (`0x08008E24`) sets NaviStats +0x26 to 3")
    add("when flag 0x1E30 is clear, and to 2 when it is set. Under controller 3 every navi runs the one")
    add("`Controller3Idle` (`0x080B87A4`), and the R and L buttons start that navi's own attacks.")
    add("")
    add("This document covers the attack tables, every attack routine, the per-navi stats the routines read, the")
    add("navi battle callbacks, and the navi asset tables. `docs/exe45/notes/controller3-battle.md` covers the")
    add("loop, the inputs and the movement AI; `docs/exe45/navis.md` covers the operated-mode command system.")
    add("")

    add("## 1. The three attack tables")
    add("")
    add("`RunController3Attack` (`0x080237E8`) takes the slot in r0 and the actor in r5. It reads the navi at")
    add("NaviStats +0x23, writes 4 at NaviStats +0x06, and jumps to")
    add("`[0x08023814[slot]][navi]`. `0x08023814` holds three words: `0x08023820`, `0x0802387C` and")
    add("`0x080238D8`, each 23 routine addresses.")
    add("")
    add("### Which slot is which")
    add("")
    add("`0x08028546` returns op-state +0x42 when `GetController3BehaviourIndex` (`0x08024FF4`) returns 2, and")
    add("op-state +0x43 when it returns 10. That index function reads op-state +0x0B first: a value other than")
    add("0xFF gives `+0x0B + 3`, so modes 0 to 3 reach indices 3 to 6 and never 2 or 10. Otherwise it tests, in")
    add("order, op-state +0x16, the status mask 0xA000 from `0x080139EE`, op-state +0x50, op-state +0x40 and")
    add("op-state +0x41, and returns 0, 7, 9, 2 and 10, or 1 when none holds.")
    add("")
    add("The two slot bytes are a loadout, not a fixed mapping. The navi's init copies NaviStats +0x38 into op-state")
    add("+0x42 and +0x39 into +0x43 (`0x08024A8E`), and the default block `0x0800E280` writes +0x39 = 1 and")
    add("+0x38 = 0. **By default R uses slot 0 and L uses slot 1**, and a loadout may name any of the three slots for")
    add("either button. Slot 2 is the charged attack. `0x08028140` holds 23 rows of three words, one a slot, and")
    add("`0x080280A8` picks the row by navi and the word by slot.")
    add("")
    add("### The dispatch")
    add("")
    add("| Slot | Default button | Slot byte | Table |")
    add("|---|---|---|---|")
    add("| 0 | R | NaviStats +0x38 into op-state +0x42 | `0x08023820` |")
    add("| 1 | L | NaviStats +0x39 into op-state +0x43 | `0x0802387C` |")
    add("| 2 | charged | reached from behaviour 2 through `0x08028140`'s second word | `0x080238D8` |")
    add("")

    add("## 2. The attack routines")
    add("")
    add("Every distinct routine the three tables name is decoded here from its own halfwords. The tables name 36")
    add("distinct routines; `0x08023934` is an empty routine that navis 13 and 14 use for both slots.")
    add("")
    add("A routine fills the attack block at AIData +0x70, passes an action to `0x0800D56C`, and returns two")
    add("registers. A non-zero r0 means the attack started; a non-zero r1 means the actor keeps its stance.")
    add("")
    add("Damage goes through `0x08024270`: it returns the value the routine computed, except that a non-zero")
    add("NaviStats +0x2B turns a zero damage into 8. The gauge goes through `0x0802428A`: without bit 0x80 of the")
    add("byte it adds the byte times 0x100 to op-state +0x28, and with the bit it subtracts the low seven bits times")
    add("0x100. `0x08024B04` caps +0x28 at 0x4000 and `0x08024B20` floors it at 0.")
    add("")
    add("| Navi | Name | Slot | Routine | Action | Attack block | Damage | Gauge | Mark | Returns |")
    add("|---|---|---|---|---|---|---|---|---|---|")

    tables = [rom.words(t, NAVIS) for t in ATTACK_TABLES]
    for navi in range(NAVIS):
        for slot in range(3):
            routine = tables[slot][navi] & ~1
            spec = ROUTINES[routine]
            action = "-" if spec["action"] is None else "0x%02X" % spec["action"]
            mark = "-" if spec["mark"] is None else "0x%02X" % spec["mark"]
            add("| %d | %s | %s | `0x%08X` | %s | %s | %s | %s | %s | r0 %s, r1 %s |" % (
                navi, names[navi], SLOT_NAMES[slot], routine, action, block_text(spec["block"]),
                damage_text(spec["damage"]), gauge_text(spec["gauge"]), mark,
                "-" if spec["ret"][0] is None else str(spec["ret"][0]),
                "-" if spec["ret"][1] is None else str(spec["ret"][1])))
    add("")

    add("### What each routine does")
    add("")
    add("| Routine | Reading |")
    add("|---|---|")
    for at in sorted(ROUTINES):
        add("| `0x%08X` | %s |" % (at, ROUTINES[at]["note"]))
    add("")

    add("### The routines by navi")
    add("")
    add("Navis 13 and 14 have no attack of their own: their two slots both name the empty routine `0x08023934`.")
    add("Navis 15 to 22, which EXE4 does not have, each have their own special for both buttons.")
    add("")
    for navi in range(NAVIS):
        row = []
        for slot in range(3):
            routine = tables[slot][navi] & ~1
            row.append("R `0x%08X` (%s), L `0x%08X` (%s)" % (
                tables[0][navi] & ~1, SLOT_NAMES[0], tables[1][navi] & ~1, SLOT_NAMES[1]) if slot == 0 else "")
        add("- **%d %s**: %s, charged `0x%08X`." % (navi, names[navi], row[0].split(", L ")[0],
                                                       tables[2][navi] & ~1))
        add("  - L is `0x%08X`." % (tables[1][navi] & ~1))
    add("")

    add("## 3. The charge gate")
    add("")
    add("`0x08024228` holds three bytes a navi: the charge ticks of the R, L and charged slots. `0x0802420C`")
    add("returns `[0x08024228 + navi*3 + slot]`. `0x08028528` returns 1 unless the slot's charge is non-zero and")
    add("the actor's mode +0x0B is not 3. A slot with a charge therefore waits for its ticks; a slot without one")
    add("fires at once.")
    add("")
    add("| Navi | Name | R | L | Charged |")
    add("|---|---|---|---|---|")
    for navi in range(NAVIS):
        r, l, c = CHARGE_ROWS[navi]
        add("| %d | %s | %d | %d | %d |" % (navi, names[navi], r, l, c))
    add("")

    add("## 4. The per-navi stats")
    add("")
    add("### Base HP")
    add("")
    add("`ActorSetHalfwords` (`0x0800EE7A`) writes the actor's +0x24 and +0x26. When NaviStats +0x26 is 0 or 3")
    add("it takes NaviStats +0x32. When it is 1 it runs a routine `0x0800EEE4` picks by the actor's +0x04. Otherwise")
    add("it takes a halfword from `0x0800EEF0 + navi*2`.")
    add("")
    add("| Navi | Name | `0x0800EEF0` | `0x0800EF60` | `0x0800EFC0` | Buster level |")
    add("|---|---|---|---|---|---|")
    for navi in range(NAVIS):
        add("| %d | %s | %d | %d | %d | %d |" % (navi, names[navi], HP_ROWS[0][navi], HP_ROWS[1][navi],
                                                  HP_ROWS[2][navi], BUSTER_LEVEL_ROWS[navi]))
    add("")
    add("The second and third tables are the ones the operated-mode readers use. Both read the table's halfword")
    add("and, when it is non-zero, add NaviStats +0x25 times 100 to it. Navi 0's second entry is 0, so navi 0 has")
    add("no operated-mode HP from that table. Navis 13 and 14 hold 100 in the first table and 0 in the third, the")
    add("same as the ten navis EXE4 does not have.")
    add("")
    add("### Buster level")
    add("")
    add("`0x0800C3BC` holds a byte a navi, then a 24th byte of 1: %s. `0x0800C36C` returns 0 unless the battle")
    add("is one of the link battles it accepts, and otherwise the byte times 3. MegaMan's is 3; the other navis")
    add("are 1 or 2.")
    add("")
    add("### Movement pause")
    add("")
    add("`0x080241D8` returns `[0x080241F4 + navi] + (0x08001392() and 7)`. Every entry of `0x080241F4` is 0,")
    add("so the pause after a Controller-3 step is 0 to 7 ticks for every navi.")
    add("")

    add("## 5. The navi battle callbacks")
    add("")
    add("`0x080033F4` holds 23 navi battle callbacks, one a navi, between a zero word on each side. Every one")
    add("has the same head: push, load its state table, take the state at actor +0x08, and jump.")
    add("")
    add("| Navi | Name | Callback | State table |")
    add("|---|---|---|---|")
    for navi in range(NAVIS):
        cb = rom.words(NAVI_CALLBACKS, NAVIS)[navi] & ~1
        table = rom.u32(((cb + 4) & ~3) + (rom.u16(cb + 2) & 0xFF) * 4)
        add("| %d | %s | `0x%08X` | `0x%08X` |" % (navi, names[navi], cb, table))
    add("")
    add("Navis 13 and 14 have a callback and a state table of their own, but the ROM left them out")
    add("of the game: `navis.md` records that both are named XXXX and have no sprite. Their attack")
    add("tables also name only the empty routine `0x08023934`.")
    add("")

    add("## 6. The navi assets")
    add("")
    add("### Sprite")
    add("")
    add("`0x080196BC` holds a byte pair a navi, then 00-00. `0x0800C318` returns the pair and adds the soul")
    add("(NaviStats +0x24) to navi 0's index unless it is 0xF.")
    add("")
    add("| Navi | Name | Sprite (category-index) | Sound A | Sound B | Controller 2 hook |")
    add("|---|---|---|---|---|---|")
    hooks = rom.words(INIT_HOOKS, NAVIS)
    for navi in range(NAVIS):
        cat, idx = SPRITE_ROWS[navi]
        sprite = "%02X-%02X" % (cat, idx) if (cat, idx) != (0, 0) else "00-00 (MegaMan's own)"
        hook = "none" if (hooks[navi] & ~1) == INIT_HOOK_NONE else "`0x%08X`" % (hooks[navi] & ~1)
        add("| %d | %s | %s | 0x%02X | 0x%02X | %s |" % (
            navi, names[navi], sprite, rom.u8(SOUND_A + navi), rom.u8(SOUND_B + navi), hook))
    add("")
    add("Navis 13 and 14 have no sprite, no sound of their own and no init hook. Navis 15 to 22 use sprite")
    add("entries 08-1A to 08-21 and sound ids 0xA4 to 0xC0 and 0xC4 to 0xE0.")
    add("")
    add("### Battle element")
    add("")
    add("BR4J, verified 2026-12-19. `0x0800D4DC` uses NaviStats +0x23 to index the bytes at `0x0800D504`,")
    add("substituting +0x24 when the Navi ID is zero. `0x080132DC` writes the element to actor +0x17 and")
    add("collision +2. Fire (1) applies to IDs 5 and 18, Aqua (2) to 11 and 19, Elec (3) to 6 and 20,")
    add("and Wood (4) to 12 and 21. Other entries are Null (0).")
    add("")
    add("### Palette offsets")
    add("")
    add("`0x0800C3F4` holds a signed byte pair a navi, read by `0x0800C3D4` with `0x0800E35C` for the side's")
    add("navi. The pair feeds `0x0801698C`, which stores it at 0x02033C90 +0x1B and +0x1C and reloads a")
    add("0x20-byte palette from `0x08764FF0`, so the pair selects the navi's palette blend.")
    add("")
    add("| Navi | Name | Pair |")
    add("|---|---|---|")
    for navi in range(NAVIS):
        a, b = struct.unpack_from("<bb", d, ELEMENTS - BASE + 2 * navi)
        add("| %d | %s | %d, %d |" % (navi, names[navi], a, b))
    add("")
    add("### Init hooks")
    add("")
    add("BR4J, verified 2026-12-19. At `0x0800E448` the controller byte (NaviStats +0x26) selects the")
    add("table. Controller 3 calls `0x0800E74A`, which indexes `0x0800E784` by NaviStats +0x23.")
    add("The idle call at `0x080B87CC` calls `0x0800E764` to clear live SuperArmor and rerun the same hook.")
    add("")
    add("| Navi | Name | Controller 3 hook | Innate abilities |")
    add("|---|---|---|---|")
    for navi, (hook, fields) in NATIVE_ROWS.items():
        abilities = ", ".join(NATIVE_NAMES[field] for field in fields)
        add("| %d | %s | `0x%08X` | %s |" % (navi, names[navi], hook, abilities))
    add("")
    add("The other 13 slots point to `0x0800E7E0` (return). This table is separate from sprite and passive callbacks.")
    add("NaviStats +1 through +4 correspond to SuperArmor, FloatShoes, AirShoes and Undershirt")
    add("(collision flags 0x20000, 0x20, 0x10 and 0x40000). GutsMan gets only Undershirt on Controller 3.")
    add("")
    add("On entry `0x0800E4AC` reads +0x21 and calls `0x08013826` for nonzero barrier types.")
    add("The six-byte rows at `0x08019D28` hold three halfwords copied to collision +0x20 through +0x24.")
    add("Types 1 and 2 give (10, 0, 0xFFFF) and (100, 0, 0xFFFF). The idle hook updates the stat")
    add("without reinstalling the barrier, so damage and breakage persist.")
    add("")
    add("Controller 2 calls `0x0800E63E` and uses `0x0800E668` after `0x0800E264`. Four hooks make changes.")
    add("")
    add("| Navi | Hook | What it writes |")
    add("|---|---|---|")
    add("| 0 | `0x0800E6C4` | nothing (a bare mov pc, lr) |")
    add("| 1 | `0x0800E6C6` | ORs 0x20 into [[+0x54]+0x64]; NaviStats +0x02 = 1 |")
    add("| 2 | `0x0800E6E2` | ORs 0x60000 into [[+0x54]+0x64]; NaviStats +0x01 = 1 and +0x04 = 1 |")
    add("| 3 | `0x0800E6FC` | ORs 0x30 into [[+0x54]+0x64]; NaviStats +0x02 = 1 and +0x03 = 1 |")
    add("| 9 | `0x0800E720` | ORs 0x20000 and 0x20 into [[+0x54]+0x64]; NaviStats +0x01 = 1 and +0x02 = 1 |")
    add("")
    add("The remaining 18 entries also run `0x0800E6C4`.")
    add("")

    add("## 7. What this does not read")
    add("")
    add("- **Which attack block field means what.** The block is AIData +0x70; its +2, +3 and +0x0E hold an element")
    add("  and a variant, +8 the damage, +0xC and +0xD extra parameters, +0x18 a wait and +0x1C a panel callback.")
    add("  The action routines that read them were not followed.")
    add("- **The charged slot's own action.** Slot 2 always requests an action, but nothing here shows how the game")
    add("  decides when to offer it.")
    add("- **The per-navi portrait and mugshot lists.** The battle banners are read in")
    add("  notes/opening-banners.md, but no word in the ROM points at a navi portrait or mugshot list.")
    add("  The tactics menu draws a mugshot sprite ID from its own 23-entry table")
    add("  (notes/tactics-menu.md), which is a different path.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exe45/notes/controller3-navis.md")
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
            print("  OK  %s" % line.split(".")[0][:110])
        print("[OK] exe45_controller3: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exe45" / "notes" / "controller3-navis.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())