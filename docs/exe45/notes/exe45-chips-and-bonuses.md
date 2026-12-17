# EXE4.5 (BR4J): the chips it adds, and the damage bonuses

Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.

EXE4.5's chip table is EXE4's with ten records added at the end. `docs/exe45/chip-table.md` decodes all
`0x186` records; `docs/exe45/diff-vs-exe4.md` lists every field that changed. This document reads the ten
new chips under Controller 3, and the path a damage bonus takes.

## 1. The ten new chips

The record layout is `chip-table.md`'s: +0x05 element, +0x06 rarity, +0x07 family, +0x08 a byte, +0x09
flags, +0x0A a byte, +0x0B the action, +0x0C the sub-action, +0x0D the flag-set chip-use category,
+0x18 a sort halfword, +0x1A the damage halfword, +0x1C the library number and +0x1F the flag-clear
chip-use category.

| id | name | elem | rar | fam | +0x08 | flags | act | sub | +0x0D | damage | lib | +0x1F |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `0x119` | マーキング | 0x04 | 0x0A | 0x0C | 0x00 | 0x40 | 0x20 | 0x0F | 0x00 | 40 | 187 | 0x00 |
| `0x11A` | キャノンモード | 0x04 | 0x1E | 0x0C | 0x00 | 0x40 | 0x20 | 0x0E | 0x05 | 40 | 188 | 0x05 |
| `0x11B` | ホウガンモード | 0x04 | 0x28 | 0x0C | 0x00 | 0x40 | 0x20 | 0x0E | 0x05 | 40 | 189 | 0x05 |
| `0x11C` | ソードモード | 0x04 | 0x32 | 0x0C | 0x00 | 0x40 | 0x20 | 0x0E | 0x05 | 40 | 190 | 0x05 |
| `0x11D` | ファイアプラス | 0x04 | 0x50 | 0x0C | 0x01 | 0x41 | 0x0C | 0x4C | 0x00 | 40 | 29 | 0x00 |
| `0x11E` | サンダープラス | 0x04 | 0x50 | 0x0C | 0x01 | 0x41 | 0x0C | 0x4C | 0x00 | 40 | 30 | 0x00 |
| `0x11F` | アクアパワー | 0x04 | 0x50 | 0x0C | 0x01 | 0x41 | 0x0C | 0x4C | 0x00 | 40 | 31 | 0x00 |
| `0x120` | ウッドパワー | 0x04 | 0x50 | 0x0C | 0x01 | 0x41 | 0x0C | 0x4C | 0x00 | 40 | 32 | 0x00 |
| `0x121` | ブラックウエポン | 0x04 | 0x40 | 0x0C | 0x01 | 0x41 | 0x0C | 0x4B | 0x00 | 0 | 33 | 0x00 |
| `0x122` | ファイナルガン | 0x04 | 0x50 | 0x0C | 0x02 | 0x42 | 0x20 | 0x0E | 0x05 | 50 | 45 | 0x05 |

All ten share family 0x0C and element 4. Three groups fall out of +0x08 and the action:

- **+0x08 = 0, action 0x20**: マーキング, the three mode chips and ファイナルガン.
- **+0x08 = 1, action 0x0C**: the five boosts. ブラックウエポン alone has damage 0.
- **+0x08 = 2, action 0x20**: ファイナルガン alone, and it alone has damage 50.

## 2. Their chip-use categories

`0x0800FBFC` holds 48 chip-use routines. `DispatchChipUse` (`0x0800FBB8`) reads the record's +0x1F
while flag 0x1E30 is clear and +0x0D while it is set. All ten new chips put the same value in both
bytes, so the flag does not change how they behave.

| Chip | Category | Routine | What the routine does |
|---|---|---|---|
| マーキング | 0x00 | `0x08025E98` | a two-state dispatcher: wait for the object's shape and state, then fire |
| キャノンモード | 0x05 | `0x080260F8` | clears the running byte and sets the result, so it fires at once |
| ホウガンモード | 0x05 | `0x080260F8` | the same |
| ソードモード | 0x05 | `0x080260F8` | the same |
| the five boosts | 0x00 | `0x08025E98` | the same dispatcher マーキング uses |
| ファイナルガン | 0x05 | `0x080260F8` | fires at once |

### Category 0

`0x08025E98` jumps to `[0x08025EAC + slot byte +0]`. The two entries are `0x08025EB4` and
`0x08025F18`. The first is `ChipUseShape`: it takes the chip record's +0x17 as a shape, reads the
object's column and row from its +0x12 and +0x13, tests them through `0x08025E52`, and then tests the
object's state through `0x08025E3C`, which returns 1 when `[[object+0x54]+0x64]` has none of bits
0x02, 0x08 and 0x20. It stores 1 in the slot's +3 when the object is clear and the chip fires.

### Category 5

`0x080260F8` is six halfwords: a push, two stores and a return. It clears the slot's +2 and sets its
+3 to 1, so a chip in category 5 fires on the frame it is confirmed with no condition at all.

## 3. The damage path

`ReadHandDamage` (`0x0800E074`) copies the selected hand slot's chip record into the attack block.

- The record's +0x1A goes to the block's +8. Chip `0xBC` is the exception: its value comes from
  `0x0801AB20`.
- The block's +4 selects one of two bonus routines: `0x0800D016` when +4 is non-zero and
  `0x0800D060` when it is 0.
- Each returns `0x8000` or `0x4000` for exact NaviStats +0x24 and record +0x07 pairs, and the result
  is added to the block's +8. So those two words are damage multiplier bits, not a plain addition.

`0x0800D016` returns `0x8000` for three pairs:

| NaviStats +0x24 | record +0x07 |
|---|---|
| 9 | 0x0B or 0x0C |
| 0x0B | 1 |
| 7 | 6 |

`0x0800D060` returns `0x4000` when NaviStats +0x24 is 6, the record's +0x09 has bit 0x02 and not bit
0x01, and the record's +0x07 is 0x0C or 2.

### The bonus halfword

NaviStats +0x36 is the bonus halfword, read by `0x0800FDE2` through `0x0800E314`. It is separate from
NaviStats +0x2B, which scales the Controller-3 attack tables. A hand slot copies it into the attack block
only when the chip record's +0x09 has bit 0x02, as `notes/hand-bonus.md` records.

## 5. The battle SFX ids the notes already record

These ids are recorded at their call sites in `notes/controller3-battle.md` and
`notes/tactics-menu.md`. They are collected here so an extractor has one list.

| SFX | Meaning |
|---|---|
| `0x69` | refused: the gauge flash on a failed chip use, and the tactics refused sound |
| `0x7A` | the tactics window opens |
| `0x7D` | a tactics menu move |
| `0x7F` | a tactics menu cancel |
| `0x80` | a tactics menu confirm |
| `0x11B` | the chip info panel |
| `0x1C2` | a chip use succeeds |
| `0x1D2` | one step of the deck shuffle (5 steps) |

## 6. What this does not read

- **What each of the ten chips does once it fires.** The category and the action byte are read; the
  action routines behind 0x20 and 0x0C were not followed.
- **The three mode chips' effect on the player's attacks.** Their sub-action 0x0E and the +0x0D category
  are read, but what the mode changes was not traced.
- **The five boosts' bonus value.** They carry action 0x0C and sub 0x4C or 0x4B, but which field the
  boost writes was not found.
- **The SP damage formula.** The ROM has no separate SP table in the chip record; an SP chip's damage is
  the same halfword, so an SP scaling must be applied by the caller, and that caller was not found.

