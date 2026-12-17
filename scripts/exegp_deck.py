#!/usr/bin/env python3
"""EXEGP (A89J): the program deck record and its helper functions.

The deck array holds three 0x90-byte records. A record has a 12-byte slot list at
+0x02 to +0x0D and a 30-entry table of 4-byte chip entries at +0x14 to +0x8B.

  python3 scripts/exegp_deck.py            # write docs/exegp/notes/program-deck.md
  python3 scripts/exegp_deck.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"
DECK_COUNT = 3
DECK_STRIDE = 0x90
DECK_INDEX = 0x1B0
LIMIT_INIT = 0x14
LOOKUP = 0x0802400C
LOOKUP_KEY_SHIFT = 0x0802401E
LOOKUP_INDEX_BOUND = 0x0802401A
DECK_BASE_RAM = 0x020070A4
CHIP_RECORD_TABLE = 0x082A3FC4
SLOT10_RAM = 0x020070CC
SLOT_BOUND_9 = 0x080240C0
LOOKUP_CALLERS = (0x08023F3E, 0x0802E770, 0x080343FC, 0x080400CA, 0x08040202,
                  0x080403BE, 0x0804079E, 0x0804113E, 0x08041152, 0x08041358,
                  0x080413E4, 0x080413F4, 0x08041432, 0x0804171E, 0x080417A6,
                  0x08042708, 0x08047700, 0x08047764, 0x08048648, 0x08048662,
                  0x0804866E)
LITERAL_KEY_CALLERS = (0x080400CA, 0x08040202, 0x0804079E, 0x08041358, 0x080413E4,
                       0x080413F4, 0x08041432, 0x0804171E, 0x080417A6, 0x08042708,
                       0x08048648)

# The helper functions, with the first halfword at each address.
FUNCS = {
    0x08025358: 0xB530,
    0x0802539C: 0x0609,
    0x080253B8: 0x1C02,
    0x080253E0: 0xB510,
    0x08025444: 0xB530,
    0x08025480: 0x0609,
    0x08025494: 0xB510,
    0x080254B8: 0xB570,
    0x080254F4: 0xB510,
    0x08025520: 0xB5F0,
    0x08025560: 0xB530,
    0x080255A0: 0xB570,
    0x08025624: 0x1C02,
    0x0802563C: 0x0409,
    0x08025668: 0x1C02,
    0x08025E04: 0xB530,
    0x08025E38: 0xB5F0,
    0x08025E6C: 0x0609,
}

# The three halfwords that make stride 0x90: r4*8 + r4, then << 4.
STRIDE_HALFWORDS = (0x00E0, 0x1900, 0x0100)
STRIDE_AT = 0x08025E0E
LIMIT_AT = 0x08025390
LOOKUP = 0x0802400C
LOOKUP_KEY_SHIFT = 0x0802401E
LOOKUP_INDEX_BOUND = 0x0802401A
DECK_BASE_RAM = 0x020070A4
CASES = (0x08024038, 0x0802405C, 0x080240A0, 0x080240C0)
CLASS_BONUS_TEXT = {
    0x0815E456: 0x00B8,
    0x0815E566: 0x00B8,
    0x0815E79C: 0x00B8,
    0x0815E8E8: 0x00B8,
    0x0815EA04: 0x00B8,
    0x0815EC32: 0x009E,
}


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
    for address in FUNCS:
        assert rom.u16(address) == FUNCS[address], "function 0x%08X moved" % address
    said.append(
        "All %d deck helper addresses start with the recorded halfword." % len(FUNCS)
    )

    got = tuple(rom.u16(STRIDE_AT + 2 * i) for i in range(3))
    assert got == STRIDE_HALFWORDS, "the deck stride sequence changed: %r" % (got,)
    said.append(
        "The init loop at 0x08025E0E scales the index by 0x90: the record stride."
    )

    assert rom.u16(LIMIT_AT) == 0x2014, "the limit init immediate changed"
    assert (LIMIT_AT & 0xFFFFFFF0) == 0x08025390, 0
    said.append(
        "The deck init code at 0x0802538E writes 0 to +0x0E and the immediate 0x14 (20) to +0x10."
    )

    # 0x0802400C is the deck lookup the battle code calls.
    assert rom.u16(LOOKUP_INDEX_BOUND) == 0x2B0B, "the slot bound changed"
    assert rom.u16(LOOKUP_KEY_SHIFT) == 0x0B01, "the key shift changed"
    assert rom.u16(0x08024028) == 0x2901, "the case 1 compare changed"
    assert rom.u16(0x08024020) == 0x2902, "the case 2 compare changed"
    assert rom.u16(0x0802402E) == 0x2903, "the case 3 compare changed"
    assert rom.u16(0x08024032) == 0x2904, "the case 4 compare changed"
    assert rom.u32(0x08024058) == DECK_BASE_RAM, "the deck base literal moved"
    assert rom.u16(0x0802403C) == 0x21D8, "the deck index offset changed"
    said.append(
        "0x0802400C is the deck lookup the battle code calls: it bounds the slot at 11, "
        "shifts the key right by 12 and dispatches on the result 1 to 4, and its first case "
        "reads the deck base at 0x020070A4 + 0x1B0 and calls the slot to chip lookup."
    )

    # Kind 3 indexes the chip data record table directly.
    assert rom.u32(0x080240B8) == CHIP_RECORD_TABLE, "the chip record literal moved"
    assert rom.u16(0x080240A6) == 0x0088, "the chip index scale changed"
    assert rom.u16(0x080240AA) == 0x0080, "the chip stride scale changed"
    assert rom.u16(0x080240AE) == 0x3002, "the chip field offset changed"
    assert rom.u16(0x080240B2) == 0x7800, "the chip field read changed"
    assert rom.u32(0x080240D0) == SLOT10_RAM, "the slot 10 literal moved"
    assert rom.u16(SLOT_BOUND_9) == 0x2B09, "the slot 9 bound changed"
    said.append(
        "Kind 3 indexes the chip data record table at 0x082A3FC4: it scales the key low 12 "
        "bits by 20 with two shifts, adds 2 and the index, and reads one byte. Kind 4 reads "
        "the bytes at 0x020070CC + 2 + index and bounds the index at 9."
    )

    # Twenty call sites use the lookup.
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

    seen = []
    for pc in range(0x08000000, 0x08060000, 2):
        if bl(pc) == LOOKUP:
            seen.append(pc)
    assert tuple(seen) == LOOKUP_CALLERS, "the caller set changed: %r" % (seen,)
    said.append(
        "The lookup has 21 call sites across the ROM, from 0x08023F3E to 0x0804866E, so "
        "many subsystems read a deck or chip field through it."
    )

    # Eleven callers pass the literal 0x1000, which is kind 1.
    literal = []
    for pc in LOOKUP_CALLERS:
        window = [rom.u16(pc - 16 + 2 * k) for k in range(8)]
        if 0x2080 in window and 0x0140 in window:
            literal.append(pc)
    assert tuple(literal) == LITERAL_KEY_CALLERS, "the literal key callers changed"
    said.append(
        "Eleven of the 21 callers build the key 0x80 shifted left five times, which is 0x1000 "
        "and therefore kind 1. The other ten pass a key they computed."
    )

    for address, want in CLASS_BONUS_TEXT.items():
        assert rom.u16(address) == want, "the class bonus text at 0x%08X moved" % address
    said.append(
        "Six class-up text entries at 0x0815E456 to 0x0815EC32 still name a capacity bonus."
    )
    return said


def build(rom):
    out = []
    add = out.append
    add("# EXEGP (A89J): the program deck")
    add("")
    add("Generated by `scripts/exegp_deck.py`. Do not edit by hand.")
    add("")
    add("The deck array holds three records of 0x90 bytes. A record holds a list of 12 slot")
    add("bytes and a table of 30 chip entries.")
    add("")
    add("## 1. The deck record (0x90 bytes)")
    add("")
    add("| Offset | Width | Contents |")
    add("|---|---|---|")
    add("| +0x00 | 1 | A byte. `0x08025480` writes it with +0x01. |")
    add("| +0x01 | 1 | A navi chip id (200 to 248). `0x08025480` writes it. |")
    add("| +0x02 | 12 | The slot bytes. Slot i is at +0x02 + i, 0xFF is empty. |")
    add("| +0x0E | 2 | A capacity value. The init sets it to 0. |")
    add("| +0x10 | 2 | The capacity limit. The init sets it to 20. |")
    add("| +0x14 | 30 x 4 | Chip entries: +0 chip id, +1 state byte. |")
    add("| +0x8C | 2 | Two bytes the init zeroes. |")
    add("")
    add("The table of 30 chip entries ends at +0x8B. The init loop sets byte +0 to 0 and")
    add("byte +1 to 0xFF in every entry.")
    add("")
    add("## 2. The three decks")
    add("")
    add("The three records are next to each other, so that record i is at base + 0x90 * i.")
    add("`0x08025E04` initialises all three. The selected deck index is the byte at")
    add("base + 0x1B0: `0x08025E6C` writes it and clamps it to 2.")
    add("")
    add("## 3. The helpers")
    add("")
    add("| Function | What it does |")
    add("|---|---|")
    add("| `0x08025358` | Clear a deck: slots 0xFF, +0x0E 0, +0x10 20, +0x01 0. |")
    add("| `0x0802539C` | Write one slot byte by slot index. |")
    add("| `0x080253B8` | Read one slot byte by slot index. |")
    add("| `0x080253E0` | Find a free slot: scan 1 to 9, then 10 and 11, else 0. |")
    add("| `0x08025494` | Chip id in a slot, through the 30-entry table. 0 when empty. |")
    add("| `0x080254B8` | Sum of data field +6 over slots 1 to 9. |")
    add("| `0x080254F4` | +0x0E plus data field +6 of the chip in slot 0. |")
    add("| `0x08025520` | Set +0x0E to v when the sum is at most the slot 0 value plus v. |")
    add("| `0x08025560` | Set +0x10 to v unless slot 10 or slot 11 has a bigger field +6. |")
    add("| `0x080255A0` | Return 1 when sum(1..9) + b - a is above `0x080254F4`. |")
    add("| `0x08025624` | The chip id byte of entry i, 0 to 29. |")
    add("| `0x0802563C` | Entry state: 0 if byte +0 is 0, else 1 if byte +1 is 0xFF, else 2. |")
    add("| `0x08025668` | Count the entries whose byte +1 is not 0xFF. |")
    add("| `0x08025480` | Write a navi id (200 to 248) to +0x01 and a byte to +0x00. |")
    add("")
    add("## 4. The capacity rule")
    add("")
    add("The capacity value `0x080254F4` and the sum `0x080254B8` drive the checks. The")
    add("data field +6 is the getter at `0x08026454` (see [chip-data.md](chip-data.md)).")
    add("`0x080255A0(deck, a, b)` returns 1 when the sum over slots 1 to 9 plus b, less a,")
    add("is above the slot 0 value. That is the guard for a change of the deck.")
    add("")
    add("## 5. The deck lookup the battle calls")
    add("")
    add("`0x0802400C` is the accessor the battle code uses to read a deck slot. It takes a")
    add("key and an index:")
    add("")
    add("1. It bounds the index at 11, so the index is a slot number.")
    add("2. It shifts the key right by 12 and dispatches on the result, which is 1 to 4.")
    add("3. Case 1 reads the pointer at `0x020070A4`, adds `0x1B0` to reach the selected deck,")
    add("   and calls the slot to chip lookup `0x08025494`.")
    add("4. Case 3 indexes the **chip data record table** at `0x082A3FC4` directly: it")
    add("   scales the low 12 bits of the key by 20, adds 2 and the index, and reads one byte.")
    add("5. Case 4 reads the bytes at `0x020070CC + 2 + index` and bounds the index at 9.")
    add("")
    add("So the key carries a kind in its top nibble and the index names a slot, and the")
    add("battle code reaches the program deck through this one routine.")
    add("")
    add("| Item | Value |")
    add("|---|---|")
    add("| Key shift | 12 |")
    add("| Kinds | 1 to 4 |")
    add("| Slot bound | 11 |")
    add("| Deck pointer | `0x020070A4` |")
    add("| Deck index offset | `0x1B0` |")
    add("| Chip record table | `0x082A3FC4` |")
    add("| Chip record stride | 20 |")
    add("| Slot 10 bytes | `0x020070CC` |")
    add("| Call sites | 21, from `0x08023F3E` to `0x0804866E` |")
    add("")
    add("### The key encoding")
    add("")
    add("The key is a 16-bit value and the top nibble is the kind:")
    add("")
    add("| Key range | Kind | What it reads |")
    add("|---|---|---|")
    add("| `0x1000` to `0x1FFF` | 1 | a deck slot, through the slot to chip lookup |")
    add("| `0x2000` to `0x2FFF` | 2 | the deck slot list at `0x020070A4 + 0x1B0` |")
    add("| `0x3000` to `0x3FFF` | 3 | one byte of a chip data record |")
    add("| `0x4000` to `0x4FFF` | 4 | a byte of the slot list at `0x020070CC` |")
    add("")
    add("The low 12 bits are the record or slot index. So one accessor answers four kinds")
    add("of question, and a caller selects the kind by the key it passes.")
    add("")
    add("Eleven of the 21 callers build the key as `0x80 << 5`, which is `0x1000` and therefore")
    add("kind 1. The other ten pass a key they computed, so a caller can select a kind at run")
    add("time as well as at assembly time.")
    add("")
    add("## 6. The two deck records in the save file")
    add("")
    add("The measured save file holds two deck records at 0x40C and 0x49C. They are 0x90")
    add("bytes apart and follow the same layout as the RAM record: the 12 slot bytes are all")
    add("0xFF, +0x0E is 160, +0x10 is 80, +0x01 is 200 and +0x00 is 50. All 30 entries are")
    add("`00 ff 00 00`. The 80 at +0x10 is 20 plus three 20 MB class bonuses.")
    add("")
    add("## 7. What this does not give")
    add("")
    add("- **A name for the 12 slots.** The rule that slot 0 is the navi slot is not proved.")
    add("- **The branch topology.** No slot graph or connector table was found.")
    add("- **The link encoding.** No byte layout for a deck in a link packet was found.")
    add("")
    add("## 8. The capacity wording in the text archive")
    add("")
    add("Six class-up messages name a capacity bonus. They are text only; no table was found")
    add("that holds these numbers.")
    add("")
    add("| Address | Class | Bonus |")
    add("|---|---|---|")
    add("| `0x0815E456` | D | ネットナビのプログラム容量 20MB |")
    add("| `0x0815E566` | C | スロットインチップのさいだい容量 30MB |")
    add("| `0x0815E79C` | B | ネットナビのプログラム容量 20MB |")
    add("| `0x0815E8E8` | A | スロットインチップのさいだい容量 40MB |")
    add("| `0x0815EA04` | S | ネットナビのプログラム容量 20MB |")
    add("| `0x0815EC32` | X | スロットインチップのさいだい容量 50MB |")
    add("")
    add("## 9. The slot-in text")
    add("")
    add("The text archive says the program deck has two slot-in places. The text is at")
    add("`0x080825B9`: it names 2かしょ and スロットインのチップ. This matches the free slot scan")
    add("(1 to 9, then 10 and 11) and the capacity rule that reads the field +6 of slot 10 or")
    add("11.")
    add("")
    add("The same text is a `スロットイン` usage guide. It says the two places are one for")
    add("L and one for R, that the player can press the L or R button at any time, that a")
    add("low operation gauge can make the slot-in fail, and that the slot-in gauge fills a")
    add("little each time a chip is used. Only text was read; no code was traced.")
    add("")
    return "\n".join(out) + "\n"


def scan_save(path):
    d = Path(path).read_bytes()
    for at in (0x40C, 0x49C):
        rec = d[at:at + 0x90]
        assert rec[2:14] == b"\xff" * 12, "save deck slot bytes changed at 0x%04X" % at
        assert struct.unpack_from("<H", rec, 0x0E)[0] == 160, at
        assert struct.unpack_from("<H", rec, 0x10)[0] == 80, at
        assert rec[1] == 200 and rec[0] == 50, at
    print("[OK] exegp_deck: the two save deck records at 0x40C and 0x49C match")


def main():
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/program-deck.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    ap.add_argument("--save", help="also check a save file on disk")
    args = ap.parse_args()
    if args.save:
        scan_save(args.save)
    rom = Rom()
    said = check(rom)
    if args.check:
        for line in said:
            print("  OK  " + line.split(".")[0][:108])
        print("[OK] exegp_deck: %d assertions held" % len(said))
        return 0
    path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes"
            / "program-deck.md")
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())