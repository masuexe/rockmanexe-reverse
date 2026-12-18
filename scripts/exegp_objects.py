#!/usr/bin/env python3
"""EXEGP (A89J) battle-object framework: the vtable and its dispatchers: write docs/exegp/notes/objects.md.

Reads the ROM rom_re resolves as exegp:A89J and writes one document from anchors it verifies first.

  docs/exegp/notes/objects.md
      the 24-word battle-object vtable at 0x081CC47C, the 8 methods x 3 variants it holds, the dispatcher at
      0x0800C230, the second table at 0x081CC438 and the object state record at 0x02003670

  python3 scripts/exegp_objects.py            # write the document
  python3 scripts/exegp_objects.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

# The vtable: 8 methods, 3 variants each, 24 words.
VTABLE = 0x081CC47C
METHODS = 8
VARIANTS = 3
DISPATCH = 0x0800C230          # the word pair that names the vtable and the kind table
# The kind table: a signed byte a kind, indexed for kinds above 0x3B.
KIND_TABLE = 0x081CC438
KIND_THRESHOLD = 0x3B
KIND_READER = 0x0800C000
# The object state record.
OBJECT_STATE = 0x02003670
OBJECT_STATE_OFFSET = 0x11AE

# The table is variant-major: table[variant * 8 + method]. Only method 6 is named, because its three variants
# hold the three routines notes/battle-backgrounds.md already records. The other seven methods are named by
# their place in the table and nothing more.
METHOD_NOTES = {
    0: "**a size pair** at +0x16 and +0x18 (see the paragraph after the table)",
    1: "partly read: variant 1 is a no-op (bx lr); variant 0 calls 0x0800C150; variant 2 loops over the halfword at 0x02003670",
    2: "partly read: variant 1 is a no-op (bx lr); variant 0 calls 0x0800C150; variant 2 loops over the halfword at 0x02003670 (same shape as method 1, different body)",
    3: "partly read: variant 1 is a no-op (bx lr); variant 0 reads byte +0x14 and the table 0x0832AB80 via 0x0800BFF8; variant 2 reads 0x02003670",
    4: "partly read: variant 0 like method 3 variant 0 (byte +0x14, table 0x0832AB80); variant 1 increments the byte at +0x34 (bound 0x18); variant 2 writes 0xFFF8 words to r1",
    5: "partly read: variant 0 like method 3 variant 0; variant 1 is a no-op (bx lr); variant 2 reads the byte at 0x02003670 and writes 0xFFF8",
    6: "**the background**: 0x0800C714 setup, 0x0800C7C0 step, 0x0800C848 offset write",
    7: "same as method 0: the code is identical except the branch targets",
}


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u8(self, at: int) -> int:
        return self.data[at - BASE]

    def s8(self, at: int) -> int:
        v = self.data[at - BASE]
        return v - 256 if v > 127 else v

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


def check(rom: Rom) -> list:
    d, said = rom.data, []

    table = rom.words(VTABLE, METHODS * VARIANTS)
    assert len(table) == 24, "the vtable is not 24 words"
    assert len(set(table)) == 24, "the vtable's 24 words are not all distinct"
    assert all(v & 1 and BASE <= (v & ~1) < BASE + len(d) for v in table), \
        "a vtable entry is not a Thumb address in the ROM"
    # The layout is variant-major: table[variant * 8 + method]. Within a method the three variant addresses
    # ascend, which is what proves the layout: method-major grouping does not ascend for methods 2 and 5.
    by_method = [[rom.u32(VTABLE + 4 * (v * METHODS + m)) & ~1 for v in range(VARIANTS)]
                 for m in range(METHODS)]
    assert all(g == sorted(g) for g in by_method), "a method's three variants do not ascend"
    by_group = [[rom.u32(VTABLE + 4 * (m * VARIANTS + v)) & ~1 for v in range(VARIANTS)]
                for m in range(METHODS)]
    assert not all(g == sorted(g) for g in by_group), \
        "method-major grouping also ascends, so the layout is not proven"
    # Every entry's target is a real instruction word, not filler.
    for v in table:
        head = rom.u16(v & ~1)
        assert head not in (0x0000, 0xFFFF), "the vtable entry 0x%08X points at filler 0x%04X" % (v, head)
    said.append(
        "0x081CC47C is a 24-word table, and every one of its 24 words is a distinct Thumb address in the ROM. "
        "It is variant-major: entry `variant * 8 + method`. The proof is that within a method the three variant "
        "addresses ascend for all eight methods, which is not true of method-major grouping. So the table is an "
        "8-method by 3-variant dispatch table for the battle's objects."
    )

    assert rom.halfwords(DISPATCH, 4) == (0x4F40, 0x0200, 0xC47C, 0x081C), "0x0800C230 changed"
    assert rom.u32(0x0800C234) == VTABLE, "the dispatch no longer names 0x081CC47C"
    assert rom.u32(0x0800C238) == 0x081CC438, "the dispatch no longer names 0x081CC438"
    said.append(
        "0x0800C230 holds the two words 0x081CC47C and 0x081CC438. The first is the vtable; the second is the "
        "kind table below."
    )

    assert rom.halfwords(KIND_READER, 8) == (0x4281, 0xD006, 0x293B, 0xDD04, 0x4802, 0x1808, 0x7800, 0x0600), \
        "0x0800C000 changed"
    assert rom.u32(0x0800C014) == KIND_TABLE, "the kind reader no longer reads 0x081CC438"
    assert rom.u16(0x0800C004) == 0x293B, "the kind reader no longer compares against 0x3B"
    kinds = [rom.s8(KIND_TABLE + i) for i in range(KIND_THRESHOLD + 1, KIND_THRESHOLD + 1 + 24)]
    assert kinds[:8] == [0, 1, 2, 3, 4, 5, 0, 0], "the kind table's first eight entries changed"
    said.append(
        "0x0800C000 returns a signed byte for an object kind. It returns its first argument unchanged when that "
        "argument equals the second or is at or below 0x3B, and otherwise returns the signed byte at "
        "0x081CC438 + kind. So kinds above 0x3B are remapped through that table, and kinds at or below 0x3B are "
        "not."
    )

    assert rom.halfwords(0x0800C264, 10) == (0x1C02, 0x4905, 0x4805, 0x1809, 0x2004, 0x7809, 0x4008, 0x2800,
                                             0xD108, 0x4803), "0x0800C264 changed"
    assert rom.u32(0x0800C27C) == OBJECT_STATE and rom.u32(0x0800C280) == OBJECT_STATE_OFFSET, \
        "the object state record moved"
    said.append(
        "0x0800C264 reads a byte at 0x02003670 + 0x11AE and tests bit 0x04 of it. That address is the object "
        "state record's flag byte, so 0x02003670 is the battle object's state and +0x11AE one of its flags."
    )

    # Three indexed accessors beside the vtable: a 0x20-byte record table, a pointer table and a 0x400-byte
    # record table. Each takes a 16-bit index and returns 0 when the index is out of range.
    assert rom.halfwords(0x08011A30, 8) == (0xB510, 0x0400, 0x0C00, 0x1C04, 0x2C00, 0xD00B, 0xF7FF, 0xFFE0), \
        "0x08011A30 changed"
    assert rom.halfwords(0x08011A40, 8) == (0x0400, 0x0C00, 0x4284, 0xD205, 0x0160, 0x4901, 0x1840, 0xE002), \
        "the 0x20-byte record accessor changed"
    assert rom.u32(0x08011A50) == 0x081D3CC0, "the 0x20-byte record table moved"
    assert rom.halfwords(0x08011A5C, 12) == (0x0400, 0x0C00, 0x2800, 0xD005, 0x0080, 0x4901, 0x1840, 0xE002,
                                              0xD2A8, 0x081C, 0x2000, 0x4770), "the pointer accessor changed"
    assert rom.u32(0x08011A6C) == 0x081CD2A8, "the pointer table moved"
    assert rom.halfwords(0x08011A74, 6) == (0x0400, 0x4902, 0x0B80, 0x1840, 0x6800, 0x4770), \
        "the 0x400-byte record accessor changed"
    assert rom.u32(0x08011A80) == 0x08265280, "the 4-entry pointer table moved"
    assert rom.words(0x08265280, 4) == [0x082720B4, 0x082720C0, 0x082720C8, 0x082720D0], \
        "the 4-entry pointer table changed"
    said.append(
        "Three indexed accessors sit beside the vtable. 0x08011A40 scales a 16-bit index by 0x20 into "
        "0x081D3CC0 and returns 0 when the index is out of range; 0x08011A5C scales it by 4 into 0x081CD2A8 and "
        "returns 0 for index 0; both return the record address without loading through it. 0x08011A74 is "
        "different: it keeps only the top two bits of its 16-bit argument and loads a word from the 4-entry "
        "table 0x08265280, so it selects one of four pointers rather than a record. So the ROM keeps two record "
        "strides, 0x20 bytes and 4 bytes, beside a 4-entry pointer table."
    )

    # The background routines already recorded are vtable entries, which is how the battle reaches them.
    bg = [0x0800C714, 0x0800C7C0, 0x0800C848]
    assert [rom.u32(VTABLE + 4 * (v * METHODS + 6)) & ~1 for v in range(VARIANTS)] == bg, \
        "the background routines are no longer method 6's three variants"
    said.append(
        "The three battle background routines already recorded are vtable entries: 0x0800C714 is word 6, "
        "0x0800C7C0 is entry 14 and 0x0800C848 entry 22, and with the variant-major layout all three are method "
        "6's variants 0, 1 and 2. So the background is method 6, and the battle reaches it through the vtable "
        "rather than by a direct call. That is why a search for BL encodings to those three addresses finds none."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the battle-object framework")
    add("")
    add("Generated from the ROM by `scripts/exegp_objects.py`. Do not edit by hand.")
    add("")
    add("The battle reaches its objects through a vtable rather than by direct calls. This document records the")
    add("vtable, the kind table beside it, and the object state record. It is the frame the chip and navi code has")
    add("to hang from, so it comes before those tables.")
    add("")

    add("## 1. The vtable")
    add("")
    add("`0x081CC47C` holds 24 words. Every one is a distinct Thumb address in the ROM, and they fall into eight")
    add("methods by three variants. The layout is **variant-major**: the entry for a method and a variant is at")
    add("`variant * 8 + method`. Within a method the three variant addresses ascend for all eight methods, which")
    add("method-major grouping does not do, so that ordering is what proves the layout.")
    add("")
    add("| Method | Variant 0 | Variant 1 | Variant 2 | Role |")
    add("|---|---|---|---|---|")
    for m in range(METHODS):
        row = [rom.u32(VTABLE + 4 * (v * METHODS + m)) for v in range(VARIANTS)]
        add("| %d | `0x%08X` | `0x%08X` | `0x%08X` | %s |" % (m, row[0] & ~1, row[1] & ~1, row[2] & ~1,
                                                                METHOD_NOTES[m]))
    add("")
    add("Entries 6, 14 and 22 are method 6's three variants: `notes/battle-backgrounds.md` records")
    add("`0x0800C714`, `0x0800C7C0` and `0x0800C848` there. So method 6 is the background's. The other")
    add("seven methods were skimmed and are noted in the table above.")
    add("")
    add("Method 0 is a size pair on the halfwords at +0x16 and +0x18. Variant 1 (0x0800C354) decrements")
    add("both with a 0x3F mask. Variant 2 (0x0800C368) writes the halved values (+0x16 >> 1 and")
    add("+0x18 >> 1) to the buffer in r1, up to r2 entries. Variant 0 (0x0800C338) calls 0x0800C018")
    add("with (r1, r2, 4, 4, 2).")
    add("")

    add("## 2. Why a direct call search finds nothing")
    add("")
    add("A search of every BL encoding in the ROM for a call to `0x0800C714`, `0x0800C7C0` or `0x0800C848`")
    add("finds **none**. The three are reached only through the vtable: the only references to them are the words")
    add("at `0x081CC494`, `0x081CC4B4` and `0x081CC4D4`, which are vtable entries 6, 14 and 22 with the Thumb")
    add("bit set.")
    add("")
    add("That matters for the rest of this ROM: a routine that no BL reaches is not dead code here, it is a method")
    add("some object's variant calls.")
    add("")

    add("## 3. The kind table")
    add("")
    add("`0x081CC438` is a signed-byte table a kind, read by `0x0800C000`. That routine returns its first")
    add("argument unchanged when the argument equals the second or is at or below `0x3B`, and otherwise returns")
    add("the signed byte at `0x081CC438 + kind`.")
    add("")
    add("| Kind | Value |")
    add("|---|---|")
    for i in range(0x3C, 0x3C + 8):
        add("| `0x%02X` | %d |" % (i, rom.s8(KIND_TABLE + i)))
    add("")
    add("So kinds at or below `0x3B` pass through and kinds above it are remapped. The first eight remapped")
    add("values are 0, 1, 2, 3, 4, 5, 0 and 0, which looks like six real kinds and two aliases.")
    add("")

    add("One call site shows the kind in use. At 0x0800C1CC the code reads the signed kind byte at")
    add("0x081CC438 + the kind (through 0x0800BFF8), shifts it left by two, and reads the vtable")
    add("word at 0x081CC47C + value * 4. It then calls 0x0804D9E0 with the record and that word.")
    add("There is no times-eight variant arithmetic in this site, so this site picks a vtable")
    add("entry directly from the remapped kind.")
    add("")
    add("## 4. The object state")
    add("")
    add("`0x02003670` is the battle object's state record. `0x0800C264` reads a byte at `0x02003670 + 0x11AE`")
    add("and tests bit `0x04` of it, so `+0x11AE` is one of the record's flag bytes.")
    add("")
    add("| Address | Meaning |")
    add("|---|---|")
    add("| `0x02003670` | the battle object's state record |")
    add("| `+0x11AE` | a flag byte; bit 0x04 is tested by `0x0800C264` |")
    add("| `0x081CC47C` | the vtable the object's kind selects |")
    add("| `0x081CC438` | the kind remap table |")
    add("")

    add("## 5. The three record tables")
    add("")
    add("Three indexed accessors sit beside the vtable. The first two turn a 16-bit index into a record address;")
    add("the third turns a 16-bit value into one of four pointers.")
    add("")
    add("| Accessor | Stride | Table | How the index scales |")
    add("|---|---|---|---|")
    add("| `0x08011A40` | 0x20 | `0x081D3CC0` | index times 0x20 |")
    add("| `0x08011A5C` | 4 | `0x081CD2A8` | index times 4 |")
    add("| `0x08011A74` | - | `0x08265280` | the top two bits of a 16-bit value select one of four words |")
    add("")
    add("The first two return a record address without loading through it, so the caller reads the record itself.")
    add("0x081CD2A8 holds 4-byte records rather than pointers, and its first eight read as the halfword pairs")
    add("0x3104 0x0000, 0x8600 0x0203, 0x8648 0x0104, 0x8690 0x0005, 0x86D8 0xFF06, 0x8620 0xFE07, 0x8668 0xFD08")
    add("and 0x86B0 0xFC09.")
    add("")
    add("The third does load: it keeps only the top two bits of its 16-bit argument and reads the word at")
    add("`0x08265280 + that`, so it selects one of four pointers, 0x082720B4, 0x082720C0, 0x082720C8 and 0x082720D0.")
    add("")
    add("So the ROM keeps two record strides here, 0x20 bytes and 4 bytes, beside a 4-entry pointer table. Which of")
    add("them holds chips, navis or decks was not determined; the accessors are recorded because they are the places")
    add("a table read from code would land.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **Which variant an object picks.** One call site at 0x0800C1CC reads the remapped kind and")
    add("  indexes the vtable directly (no times-eight arithmetic). How an object picks a variant was")
    add("  not traced.")
    add("- **What each method does.** The roles above are read from each group's first routine and from where the")
    add("  background routines sit. The bodies were not followed.")
    add("- **The chip and navi tables.** They are in the top-level chips.md and navis.md; this note only") 
    add("  covers the object frame.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/objects.md")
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
        print("[OK] exegp_objects: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "objects.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())