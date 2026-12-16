# EXEGP (A89J): the resource descriptors

Generated from the ROM by `scripts/exegp_resources.py`. Do not edit by hand.

A 38-entry table names every resource the game loads, and the Thumb bit tells a routine from a region.
This document records it.

## 1. The table

`0x081CC334` holds **38** pointers, every one inside the ROM. The word `0x01010101` sits before the
table and `0x01080108` after it, so 38 is the table's true length.

| Kind | Count | How it is told |
|---|---|---|
| code | 14 | the entry is odd, so it carries the Thumb bit |
| data | 24 | the entry is even |

## 2. The data regions

The 24 data entries name only **ten distinct addresses**, in four regions:

| Address | What it is |
|---|---|
| `0x08140000`, `0x08140008` | region A, and region A offset 8 |
| `0x08160000`, `0x08160008` | region B, and region B offset 8 |
| `0x081C0000` | region C |
| `0x081E0000` | region D |
| `0x0807D95C`, `0x0807DB3C`, `0x0807DC9C`, `0x0807DE5C` | four blocks in the 0x0807xxxx area |

So the descriptors are a resource list over a handful of regions, not a list of distinct addresses. That
is why no literal names the individual tables: they are reached from a region base.

## 3. Region D and the record tables

`0x081E0000` is the region that holds the `0x20`-stride record tables. Those tables were first noted
while looking for the chip table and were then found to have no literal reference at all. This table
explains that: the region is named once, as a base, and the individual tables are offsets from it.

The four `0x20`-stride tables found there hold records of a repeating four-record pattern whose second
word runs `0x02ED`, `0x06F4`, `0x06F5` and then zero. That pattern does not decode as chip data: the
records carry a small id, a type byte of 3, and one or two small parameters. They look like script or
event records, not chips.

## 4. What this does not read

## 4. The table has no reference

The table has **no reference anywhere in the ROM**. No literal holds `0x081CC334` or `0x081CC335`, and no
pointer list contains it. Its own entries name `0x081C0000` and `0x081E0000` as data values, so the table
is itself data that something reaches by base plus offset rather than by a literal.

That is the same pattern the `0x081E` record tables showed, and it is why searching for a literal
reference to either finds nothing. The search method was wrong, not the observation.

## 5. What this does not read

- **What each descriptor loads.** The 38 entries are recorded; the loader that consumes them was not
  followed, so which region holds chips, which navis and which text was not determined.
- **The 14 code entries.** They are routines the descriptor list names; their bodies were not read.
- **The chip table.** It is still unfound. This table narrows where it can be, to the four regions above.

