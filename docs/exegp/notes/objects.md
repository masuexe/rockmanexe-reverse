# EXEGP (A89J): the battle-object framework

Generated from the ROM by `scripts/exegp_objects.py`. Do not edit by hand.

The battle reaches its objects through a vtable rather than by direct calls. This document records the
vtable, the kind table beside it, and the object state record. It is the frame the chip and navi code has
to hang from, so it comes before those tables.

## 1. The vtable

`0x081CC47C` holds 24 words. Every one is a distinct Thumb address in the ROM, and they fall into eight
methods by three variants. The layout is **variant-major**: the entry for a method and a variant is at
`variant * 8 + method`. Within a method the three variant addresses ascend for all eight methods, which
method-major grouping does not do, so that ordering is what proves the layout.

| Method | Variant 0 | Variant 1 | Variant 2 | Role |
|---|---|---|---|---|
| 0 | `0x0800C338` | `0x0800C354` | `0x0800C368` | **a size pair** at +0x16 and +0x18 (see the paragraph after the table) |
| 1 | `0x0800C39C` | `0x0800C3AC` | `0x0800C3B0` | partly read: variant 1 is a no-op (bx lr); variant 0 calls 0x0800C150; variant 2 loops over the halfword at 0x02003670 |
| 2 | `0x0800C44C` | `0x0800C45C` | `0x0800C460` | partly read: variant 1 is a no-op (bx lr); variant 0 calls 0x0800C150; variant 2 loops over the halfword at 0x02003670 (same shape as method 1, different body) |
| 3 | `0x0800C4F8` | `0x0800C530` | `0x0800C534` | partly read: variant 1 is a no-op (bx lr); variant 0 reads byte +0x14 and the table 0x0832AB80 via 0x0800BFF8; variant 2 reads 0x02003670 |
| 4 | `0x0800C598` | `0x0800C628` | `0x0800C66C` | partly read: variant 0 like method 3 variant 0 (byte +0x14, table 0x0832AB80); variant 1 increments the byte at +0x34 (bound 0x18); variant 2 writes 0xFFF8 words to r1 |
| 5 | `0x0800C6A0` | `0x0800C6D8` | `0x0800C6DC` | partly read: variant 0 like method 3 variant 0; variant 1 is a no-op (bx lr); variant 2 reads the byte at 0x02003670 and writes 0xFFF8 |
| 6 | `0x0800C714` | `0x0800C7C0` | `0x0800C848` | **the background**: 0x0800C714 setup, 0x0800C7C0 step, 0x0800C848 offset write |
| 7 | `0x0800C970` | `0x0800C98C` | `0x0800C9A0` | same as method 0: the code is identical except the branch targets |

Entries 6, 14 and 22 are method 6's three variants: `notes/battle-backgrounds.md` records
`0x0800C714`, `0x0800C7C0` and `0x0800C848` there. So method 6 is the background's. The other
seven methods were skimmed and are noted in the table above.

Method 0 is a size pair on the halfwords at +0x16 and +0x18. Variant 1 (0x0800C354) decrements
both with a 0x3F mask. Variant 2 (0x0800C368) writes the halved values (+0x16 >> 1 and
+0x18 >> 1) to the buffer in r1, up to r2 entries. Variant 0 (0x0800C338) calls 0x0800C018
with (r1, r2, 4, 4, 2).

## 2. Why a direct call search finds nothing

A search of every BL encoding in the ROM for a call to `0x0800C714`, `0x0800C7C0` or `0x0800C848`
finds **none**. The three are reached only through the vtable: the only references to them are the words
at `0x081CC494`, `0x081CC4B4` and `0x081CC4D4`, which are vtable entries 6, 14 and 22 with the Thumb
bit set.

That matters for the rest of this ROM: a routine that no BL reaches is not dead code here, it is a method
some object's variant calls.

## 3. The kind table

`0x081CC438` is a signed-byte table a kind, read by `0x0800C000`. That routine returns its first
argument unchanged when the argument equals the second or is at or below `0x3B`, and otherwise returns
the signed byte at `0x081CC438 + kind`.

| Kind | Value |
|---|---|
| `0x3C` | 0 |
| `0x3D` | 1 |
| `0x3E` | 2 |
| `0x3F` | 3 |
| `0x40` | 4 |
| `0x41` | 5 |
| `0x42` | 0 |
| `0x43` | 0 |

So kinds at or below `0x3B` pass through and kinds above it are remapped. The first eight remapped
values are 0, 1, 2, 3, 4, 5, 0 and 0, which looks like six real kinds and two aliases.

One call site shows the kind in use. At 0x0800C1CC the code reads the signed kind byte at
0x081CC438 + the kind (through 0x0800BFF8), shifts it left by two, and reads the vtable
word at 0x081CC47C + value * 4. It then calls 0x0804D9E0 with the record and that word.
There is no times-eight variant arithmetic in this site, so this site picks a vtable
entry directly from the remapped kind.

## 4. The object state

`0x02003670` is the battle object's state record. `0x0800C264` reads a byte at `0x02003670 + 0x11AE`
and tests bit `0x04` of it, so `+0x11AE` is one of the record's flag bytes.

| Address | Meaning |
|---|---|
| `0x02003670` | the battle object's state record |
| `+0x11AE` | a flag byte; bit 0x04 is tested by `0x0800C264` |
| `0x081CC47C` | the vtable the object's kind selects |
| `0x081CC438` | the kind remap table |

## 5. The three record tables

Three indexed accessors sit beside the vtable. The first two turn a 16-bit index into a record address;
the third turns a 16-bit value into one of four pointers.

| Accessor | Stride | Table | How the index scales |
|---|---|---|---|
| `0x08011A40` | 0x20 | `0x081D3CC0` | index times 0x20 |
| `0x08011A5C` | 4 | `0x081CD2A8` | index times 4 |
| `0x08011A74` | - | `0x08265280` | the top two bits of a 16-bit value select one of four words |

The first two return a record address without loading through it, so the caller reads the record itself.
0x081CD2A8 holds 4-byte records rather than pointers, and its first eight read as the halfword pairs
0x3104 0x0000, 0x8600 0x0203, 0x8648 0x0104, 0x8690 0x0005, 0x86D8 0xFF06, 0x8620 0xFE07, 0x8668 0xFD08
and 0x86B0 0xFC09.

The third does load: it keeps only the top two bits of its 16-bit argument and reads the word at
`0x08265280 + that`, so it selects one of four pointers, 0x082720B4, 0x082720C0, 0x082720C8 and 0x082720D0.

So the ROM keeps two record strides here, 0x20 bytes and 4 bytes, beside a 4-entry pointer table. Which of
them holds chips, navis or decks was not determined; the accessors are recorded because they are the places
a table read from code would land.

## 6. What this does not read

- **Which variant an object picks.** One call site at 0x0800C1CC reads the remapped kind and
  indexes the vtable directly (no times-eight arithmetic). How an object picks a variant was
  not traced.
- **What each method does.** The roles above are read from each group's first routine and from where the
  background routines sit. The bodies were not followed.
- **The chip and navi tables.** They are in the top-level chips.md and navis.md; this note only
  covers the object frame.

