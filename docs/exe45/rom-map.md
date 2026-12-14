# Rockman EXE 4.5 (`BR4J`) — ROM map, and how it stands against EXE4

Everything here was read from the ROMs in the order the addresses show; nothing below is carried over from EXE4
without having been looked at in `BR4J` itself. What was not read is listed last.

## 1. The ROM

- Game code `BR4J`, header title `ROCKEXE4.5RO`, maker `08`, header revision `0`, 8,388,608 bytes.
- `rom_re.py` knows it as `exe45`: `lookup`, `disasm`, `table` and `add-symbol` take the key, and `disasm` maps
  IWRAM addresses `0x03005800..0x03007073` to the overlay in section 2.

## 2. Against EXE4 Red Sun (`B4WJ`)

- **Code it shares.** `scripts/cross_rom_blocks.py exe4:B4WJ exe45 --summary` finds 11,566 byte-identical blocks
  holding 2,633,724 bytes: 31.40% of each ROM. From the US Red Sun (`B4WE`) it finds 11,351 blocks and
  2,582,007 bytes (30.78%). A block's bytes are the same; whether both ROMs reach it the same way is not shown by
  that, so an EXE4 function's address is a starting point in EXE4.5, not a found one.
- **Where things moved.** The block list puts the boot code `0x08000002..0x080000A4` in place, most of the routines
  from `0x080004DC` to `0x08000C3C` at `-0x24` (one block among them at `-0x58`), and those from `0x08001740`
  between `-0x794` and `-0x704` (as far as `0x08001E0C` was listed). The chip table is at `+0x17E0` and its
  recipe list at `+0x9D4`. The shifts differ from one routine to the next: `--map <address>` gives the blocks
  around an address that is not inside one.
- **IWRAM overlay.** The boot code's literals (`0x080001CC`, `0x080001D0`, `0x080001D4`) copy `0x1874` bytes from
  `0x081EE700` to `0x03005800`. EXE4's is (`0x03005800`, `0x08212700`, `0x17CC`): EXE4.5's holds the same first
  `0x2C` and last `0x56` bytes and is `0xA8` bytes longer, so something was added inside it.
- **EWRAM.** The custom screen's selection buffer is at `0x02032000` where EXE4's is at `0x02033000`: at least
  that one moved, and EXE4's RAM addresses are not EXE4.5's without a look.

## 3. Tables

| | `BR4J` | `B4WJ` | Read by |
|---|---|---|---|
| chip table, `0x2C` bytes a record | `0x0801AF0C`, `0x186` records | `0x0801972C`, `0x185` records | chip-table.md, diff-vs-exe4.md |
| chip names, ids `0x000..0xFF` | `0x08765190` | `0x08745E98` | `DrawChipName` |
| chip names, ids `0x100` on | `0x08765B18` | `0x08746830` | `DrawChipName` |
| recipe list 1 | `0x08021BC4`, 37 addresses | `0x080211F0`, 37 addresses | `CheckProgramAdvance` |
| recipe list 2 | `0x08021DB0`, 34 addresses | none | `CheckProgramAdvance` |
| the lists' table | `0x0801F954`, 2 addresses | none | `CheckProgramAdvance` |
| selection buffer | `0x02032000` | `0x02033000` | `CheckProgramAdvance` |
| its codes | `0x02032030` | `0x02033030` | `ProgramAdvanceCodeRunTest` |

- **A name archive** is `u16` offsets from its own start, then the strings. The first offset is twice the entry
  count (`0x200`, so `0x100` entries, in the first archive of each ROM). A string is one byte a glyph of the ROM's
  first Japanese text page and ends at `0xE5`. `scripts/exe45_tables.py` holds that page; it read every record's
  name with it in all three ROMs. EXE4's records `0x137` and `0x138` (its card chips) hold `0xFF` there, a text
  command: their names are a save's (docs/exe4/rom-map.md). EXE4.5's same records hold empty strings.
- **A chip record** is EXE4's record under the same id. chip-table.md reads every field of all `0x186`; the three
  pointers at `+0x20`, `+0x24` and `+0x28` lead to the icon, the picture and the palette.
- **A recipe** is `count` (u8), `kind` (u8), the resulting chip (u16), then its chips (u16 each): one chip for a
  code run (`kind` 0), `count` chips for a sequence (`kind` 1). program-advances.md lists the three lists.

## 4. Functions

- **`DrawChipName` (`0x0804E654`)**: `push`, then `tst r1, r1`. With `r1` (the chip id) `0` it fills the row's
  name area with `0x3200` halfwords and returns; else (`0x0804E67E`) it takes the first name archive for an id up
  to `0xFF` and the second, entry `id - 0x100`, from `0x100` on, and calls `0x0804E7F0` with the archive, the
  entry, `r0 + 0x20*r7`, `0x10` and `0x3200`. EXE4's is `0x0802F068` (`B4WJ`) and `0x0802F154` (`B4WE`), with a
  third branch (`0x0802F09A`) for ids from `0x137`, its card chips' one-entry archives. docs/exe4/rom-map.md gives
  `0x0802F180` as the US name getter: that is the `ldr` of the first archive inside it.
- **`CheckProgramAdvance` (`0x0801F7F8`)**: `r5` is the custom screen's state. It splits the selection buffer
  (`0x02032000`, a `u16` a chip: the id in its low 9 bits, the code above) into ids and codes (`0x02032030`), both
  `0xFFFF`-ended. It needs `[r5+0x12]`, the chips chosen, to be `3` or more, else returns `0`. Then for each start
  in the selection, from the first, it loads one list from the table at `0x0801F954`: entry `1` when
  `IsFlag0x1E30Clear` returns `1`, entry `0` when `0`. It walks that list's recipe pointers until a word of `0`.
  Each list has that word immediately after its last recipe, so the other list is not entered.
  For each recipe it reads `count`, and goes on when more chips are needed than remain from this start; by `kind`
  it calls `ProgramAdvanceCodeRunTest` (`kind` 0) or `ProgramAdvanceSequenceTest` (`kind` 1). A `0` goes on to the
  next recipe; a `1` stores the start in `[r5+0x1B]` and `count` in `[r5+0x1C]`, writes the resulting chip's id
  (`[recipe+2]`) at the head of the selection buffer and `[r5+0x3E]`, builds the chip's entry around it, moves the
  chips after the advance up, and returns `1`. No recipe matching gives `0` (`0x0801F8D6`). Its one caller is the
  `bl` at `0x0801F9DE`.
- **`ProgramAdvanceCodeRunTest` (`0x0801F8DA`)**: the selection's first `count` ids from this start must all equal
  the recipe's chip, and each code must be the first's plus its position (`0x1A`, `*`, as the first code counts as
  the second's less one). One `*` among the others is accepted.
- **`ProgramAdvanceSequenceTest` (`0x0801F922`)**: the selection's first `count` ids must equal the recipe's
  chips, in order. Codes are not read.
- **`IsFlag0x1E30Clear` (`0x080083FC`)**: calls `TestEventFlag(0x1E, 0x30)` and returns `1` when the flag tested
  clear (`beq` after the `tst`), `0` when set. A scan of every `bl` encoding in the ROM finds 142 that target it,
  not each one confirmed as code: it is a flag asked all over the game.
- **`TestEventFlag` (`0x080287B2`)**: its flag's number is its first argument over its second
  (`0x1E << 8 | 0x30` is `0x1E30`). The byte at `[[r10+0x48] + (number >> 3)]` is tested against
  `0x80 >> (number & 7)`, and the flags are the result. `r10` leads to the game's tables: `[r10+0x48]` is the flag
  array, and `[r10+0x18]` a state struct (`CheckProgramAdvance` reads its `+0xD` at `0x0801F864`). `r10`
  is one of the 32 addresses at `0x08000628`: [notes/r10.md](notes/r10.md).
- **The flag's setters (`0x0802871E`, `0x0802874E`, `0x080287AE`)**: each takes a bank and an index, joins them as
  `TestEventFlag` numbers them, and falls into the routine that tests or changes the flag: `0x080287AE` into
  `TestEventFlag`, `0x0802871E` and `0x0802874E` into the ones at `0x08028722` and `0x08028752`, which set and
  clear it. A fourth, `0x080287A0`, tests the flag whose number is its argument plus the current side
  (`[[r10+0x40] + 1]`, 0x08000CEC).
- **The NaviStats arrays**: `0x0203A130` and `0x0203A330`, `0x40` bytes a side, reached through `0x0800E324` and
  `0x0800E314` by the side at `[actor + 0x16]`. The battle's NaviStats is the second's copy of the first's: the
  navi init (`0x080AF5CE`) copies `+0x0A` (the charged shot's weapon) from the first to the second, and `0x0800C6BC`
  copies the second's `+0x09`, `+0x0A` and `+0x0C` into the AI data. `0x08008EEC` copies `0x40` bytes
  from `0x0203C80C` onto both arrays: [notes/souls.md](notes/souls.md).

## 5. The navis

The battle's navi tables and the routines that run them are [navis.md](navis.md): the 23 navis by name, the one idle
every navi runs under every controller, the command system and what each navi's three commands do, the buster and the
charged shot. `scripts/exe45_navis.py` asserts that document against the ROM and writes it.

## 6. What this gives EXE4.5's battle

- Every record with a code has the one code `A` (389 of the `0x186`); EXE4's have up to four. So a code run of
  three cannot be met, and EXE4's 29 code-run recipes are dead in EXE4.5.
- EXE4.5's second recipe list is the one used while flag `0x1E30` is clear: 34 sequences reaching all 30
  Program Advance chips. While the flag is set, only EXE4's own list is walked. It is still in the ROM, unchanged.
- What else differs record by record, and how many records, is diff-vs-exe4.md's: codes, library numbers (ten chips
  of EXE4's that were in no library are in EXE4.5's), `flags`, `+0x10`, `+0x16`, `+0x17`, `+0x18`, `+0x1F` and
  names. No record's damage, action or family differs, and the art of the ten chips now in a library is new (with
  `0x137`'s and `0x138`'s, whose EXE4 art is a save's).

## 7. Not read

- The chip-record byte `+0x16` is loaded only for bits `0x02`, `0x20` and `0x80`. Bits `0x01`, `0x04`,
  `0x08`, `0x10` and `0x40` are set on records and are not read there: [notes/chip-use.md](notes/chip-use.md).
  `+0x1F` is the chip-use category while flag `0x1E30` is clear, and `+0x0D` is the category while the flag
  is set. `+0x18` is the halfword the folder and pack lists store in an entry's `+0x04`:
  [notes/chip-sort.md](notes/chip-sort.md).
- Messages `0x1E`, `0x1F` and `0x25` on the screen that writes flag `0x1E30` are read:
  [notes/link-messages.md](notes/link-messages.md). The writes are
  [notes/flag-1e30.md](notes/flag-1e30.md). The screen is byte `0x18` of the manager at
  `0x0803B918`. Leaving it, and one accepted link block, clear the flag. A received block whose halfword at
  `+0x0A` has reached `0x10` sets the flag and installs launch record 99. The flag is asked all over the game
  (142 `bl` encodings target `IsFlag0x1E30Clear`); five of the askings were read: the Program Advance check,
  the command system (navis.md), the request starter `0x0800D31C` (with the flag clear it zeroes
  `[actor + 0x4C]` first), the battle state at `0x0800753A`, and the chip-use dispatcher (notes/chip-use.md).
  In the advance check, clear uses list 2 alone and set uses EXE4's list alone
  ([notes/custom-screen.md](notes/custom-screen.md)). A code run cannot be met. List 1's eight sequences are
  among list 2's, so those eight can be met with the flag set; the other sequences of list 2 cannot.
- A save image does not carry a distinct NaviStats `+0x24` into battle. Battle entry zeroes the
  block. A later copy of `0x40` bytes from `0x0203C80C` does write `+0x24`: [notes/souls.md](notes/souls.md).
- Record `0x185` (イワ1) matches `0x183` (ガッツマシンガン) except the picture and palette:
  [notes/iwa1.md](notes/iwa1.md). No instruction loads the id.
- The folder editor's limit messages are read: [notes/folder-messages.md](notes/folder-messages.md).
  The limits, the five-chip hand and the battle's copy of the folder are read:
  [notes/folder.md](notes/folder.md). A folder is 30 halfwords. With flag `0x1E30` clear the battle
  copies `[r10+0x74] + navi*0x3C`; with it set, `[r10+0x4C] + [[r10+0x40]+2]*0x3C`. A slot of 0 is copied too.
  How many copies the editor accepts is the class at record `+0x08` (3, then 1, 1, 0, 0), not `+0x1E`.
- The rest of the battle core (navis.md, section 4). Operation-state `+0xB` values 0 to 3 are the
  Cannon, Cannon Ball, Sword and Final Gun behaviours: [notes/mode-behaviours.md](notes/mode-behaviours.md).
  The command kind at operation-state `+7` is copied
  from the header bytes at `0x0203C805` and `0x0203C905`, and the gauge adds besides the command flag are
  read: [notes/gauge-and-kind.md](notes/gauge-and-kind.md). `+0x05`, `+0x06`, `+0x07` and `+0x2B` are read:
  [notes/buster-stats.md](notes/buster-stats.md). A new block leaves them 0. Navi 7's routine writes `+0x2B` = 1
  together with rapid 4 and charge 4.
- The two words at `0x0804B380` are a bulletin board's list and its posts:
  [notes/bbs.md](notes/bbs.md). The confirm's sequence and the advance check are read:
  [notes/custom-screen.md](notes/custom-screen.md). The selection buffer has no separate screen manager.
