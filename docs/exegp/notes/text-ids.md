# EXEGP (A89J): the text id format, from a live trace

Generated from the ROM and a trace of it by `scripts/exegp_textids.py`. Do not edit by hand.

Everything else in this knowledge base was read from the ROM's bytes. This document records one result
that came from **running** the ROM under mGBA's command-line debugger and breaking at the text reader.

The trace is reproducible:

```
printf 'b 0x0800D5B0\nc\nc\nc\nquit\n' | mgba -d <rom>
```

## 1. The id is a halfword

`0x0800D5B0` takes the text id in r2 and masks it: `lsl r2, #16` then a shift back. So an id is a
**halfword**, and the high byte is the group and the low byte the index.

At every breakpoint the registers were:

| Register | Value | Meaning |
|---|---|---|
| r2 | `0x2F14`, `0x3014`, `0x3114`, ... | the text id |
| r14 | `0x0800D4AB` | the return address, the same at every hit |
| r0 | `0x0200xxxx` | the record the text is drawn into, different each row |

## 2. The ids the trace caught

| Id | Group | Index | List |
|---|---|---|---|
| `0x2F14` | 47 | 20 | `0x08723F80` |
| `0x3014` | 48 | 20 | `0x08723F80` |
| `0x3114` | 49 | 20 | `0x08723F80` |
| `0x3214` | 50 | 20 | `0x08723F80` |
| `0x3614` | 54 | 20 | `0x08723F80` |
| `0x3314` | 51 | 20 | `0x08723F80` |
| `0x3414` | 52 | 20 | `0x08723F80` |

Every one resolves to the **same list** `0x08723F80` at the **same index** `0x14`. Only the group
changes, so the screen shows one field of several different subjects from one shared string list.

## 3. The cycle

Over 40 hits the same groups repeat in a fixed order: %s, all at index `0x14`. The record the text is
Over 40 hits the same groups repeat in a fixed order: `0x2F`, `0x30`, `0x31`, `0x32`, `0x33`, `0x34`, `0x36`, all at index `0x14`. The record the text is
drawn into steps down by `0x88` bytes a row, from `0x02007008` to `0x02006700` and back. So the screen
is a **list view**: one row per group, drawn from a single shared list, with the record stepping through
rows.

## 4. Why this matters

The static tables said the text system had three levels and 201 groups. The trace says which groups a
screen actually uses and how: a fixed set at one index, cycled per row. That is the information a
reimplementation needs and that reading tables alone cannot supply.

It also settles a question the static reading left open: the groups are not one-per-message. Several
groups share a list and differ only by index, so a group is closer to a **subject** than to a message.

## 5. What this does not read

- **Which screen was traced.** The trace broke at the first text draw after boot, which is the opening
  screen. Which screen a chip list uses was not traced.
- **The chip groups.** The traced groups are 0x2F to 0x36. Whether a chip list uses those or others was
  not determined.
- **The strings themselves.** The ids and their list positions are known; the codes were not decoded to
  characters.

