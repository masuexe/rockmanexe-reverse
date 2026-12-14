# EXE4.5 flag `0x1E30` (`BR4J`)

Read 2026-12-14 from `BR4J`. What the flag changes in battle is [chip-use.md](chip-use.md), [rom-map.md](../rom-map.md) and [navis.md](../navis.md). This note is where the flag is written.

The flag is set in one place and cleared in two. All three are states of one screen. A scan for `mov r0, #0x1E` followed by `mov r1, #0x30` finds those three and `IsFlag0x1E30Clear`; nothing else passes that pair to `SetEventFlag` or `ClearEventFlag`.

## 1. The screen

`0x0803B8F8` reads the byte at `[[r10 + 0x34] + 0]` and calls the word at that byte offset in `0x0803B918`. Byte `0x18` is `0x08043FF0`.

`0x08043FF0` calls the word at `[r5 + 1]` in `0x08044004`. `[r5 + 1]` is a byte offset, so the states are `0x00`, `0x04`, `0x08`, `0x0C`, `0x10`, `0x14`, `0x18` and `0x1C`. The flag is written from states `0x0C`, `0x10` and `0x14`.

| `[r5 + 1]` | Routine | Flag |
|---|---|---|
| `0x0C` | `0x08044690` | cleared from its sub-state 4, `0x080446D0` |
| `0x10` | `0x080446FC` | cleared at `0x0804472E` |
| `0x14` | `0x08044764` | set at `0x08044796` |

State `0x00` (`0x08044030`) stores 4 at `[r5 + 1]` and returns, so the screen leaves it on the next call. State `0x04` (`0x080440EC`) stores 8 at `[r5 + 1]` when `0x080054AA` finds the byte at `0x0200FD10 + 3` not equal to 1. `0x080054AA` compares that byte with 1 and returns with Z set when they are equal; the callers below use `beq` to skip, so the store and the flag writes run when the byte is some other value.

## 2. Leaving the screen clears it

State `0x08` (`0x08044118`) dispatches on `[r5 + 2]` through `0x08044140`. Its first routine (`0x08044158`) moves a cursor with `0x0803C514`: the cursor byte is at `[r5 + 0xC]`, and bits `0x40` and `0x80` of the halfword at `[[r10 + 4] + 4]` change it. When the cursor did not move, `0x0803C9D8(2)` tests bit 1 of the halfword at `[[r10 + 4] + 2]`. If that bit is set the routine plays `0x08000534` with `0x7F` and stores `0x0C` at `[r5 + 1]`.

State `0x0C` starts at sub-state 0 (`0x080446B8`). When the byte at `0x0200FD10 + 3` is not 1 it stores 4 at `[r5 + 2]`. Sub-state 4 is `0x080446D0`. That routine calls `0x080553F8` with `0x40`, calls `0x08055C3E`, and clears flag `0x1E30`. It then tests flag `0x1E1E` (`0x080287AE` with `0x1E`, `0x1E`). Set, it calls `0x080307EC`. Clear, it calls `0x08031800` with 5. It does not run the battle-start calls in section 4.

## 3. Two received blocks

`0x02010F10` is the link block. The routines below write it through `+0x0C`.

- `0x0803C7E8` stores `r0` at `+0x08`, `r1` at `+0x06`, `r2` at `+0x04`, the word `0x4234574A` at `+0x00`, and 0 at `+0x0C`. The bytes of that word are `4A 57 34 42`.
- `0x0803C7D8` stores `r3` at `+0x0A` and then the same fields, with `0x1234` at `+0x0C` instead of 0.
- `0x0803C7E0` stores `r3` at `+0x0A` and falls into `0x0803C7EC`, so `+0x0C` is 0.

`0x0803C81C` takes an index. It returns `0xFF` unless the word at the front of the block it chose is `0x4234574A` and the halfword at `+0x04` equals the index's entry of `0x0803C898`. On a match it returns that block.

`0x08045970` calls `0x0804A49C`, which uses the buffer at `0x0200F8F0`. A result of 2 with a further check can return 0. A result of 4 returns through another path. Any other result returns `0x80`.

`0x08044B40` calls `0x0804A49C` as well.

- A result of 4 stores message `0x1F` (`0x08044ADC`) and returns 2.
- A result other than 2 or 4 stores message `0x1E` and returns 1.
- A result of 2 reads the block reached from `0x0200F8F0` through `0x0804A304`. The first word must be `0x4234574A`. The halfword at `+0x04` must equal the entry `[r5 + 0x14]` names in `0x08044C08`: `0`, `1`, `0x10`, `0x11`, `0x4000` for entries 0 to 4. On that match, if `0x0804A3B4` returned nonzero, the halfword at `+0x08` is split into `[r5 + 0x16]` (the high byte) and `[r5 + 0x15]` (the low byte). `0x08044C6C` then compares bits 2 to 4 of the word at `[0x0200F8F0 + 0x48]` with the byte `[0x08044CA0 + [r5 + 0x14]]`, and on an equal compare requires `0x08044C30` to return 2. That whole check returning 0 makes `0x08044B40` return `r0` 0 and `r1` 0. The check returning `0xFF` still returns `r0` 0, with `r1` 1, after storing a message byte from `0x08044C20`. A failed compare of the first word or of `+0x04` stores `0x1F` or that same kind of byte and returns `0xFF`.

The caller at `0x080443E2` then:

- `r0` 0 and `r1` 0: stores `0x10` at `[r5 + 1]` (section 4 clears the flag), calls `0x08044CA8` with `[r5 + 0x15]` and `[r5 + 0x16]`, and if bit 0 of `[r5 + 0x14]` is set clears flag `0x1E28`.
- `r0` 0 and `r1` not 0: does not take that store.
- `r0` 2: waits on `0x08055408(8)` and bit 0 or bit 1 of `[[r10 + 4] + 2]`, then stores `0x14` at `[r5 + 2]`.
- `r0` 1: bit 1 of that halfword stores `0x10` at `[r5 + 2]`.

Messages `0x1E`, `0x1F` and `0x25` are ids stored at `[r5 + 0x13]`. The strings were not read.

## 4. Starting the battle

State `0x10` (`0x080446FC`) and state `0x14` (`0x08044764`) both begin with `0x080358B4`, `0x08031716`, `0x080449A8`, `0x08055B9C` and `0x08055BD8`, and both run the rest of the state when the byte at `0x0200FD10 + 3` is not 1. Past that gate:

- State `0x10` calls `0x080EB4C0`, `0x08055C3E`, `0x0804FC54` and `0x08002EEE` with `0x21`, then clears `0x1E30`.
- State `0x14` calls `0x08055C3E`, `0x0804FC54`, `0x08002EEE` with `0x21` and `0x08045328`, then sets `0x1E30`. It loads record 99 of the table at `0x080C7598` (`0x08008192`: `0xC` bytes a record, 100 records, `0` through `99`) and calls `0x08004E2C` with `r1` 1, `r2` `0xFF` and `r3` 0. `r4` is the byte at `0x080447E8 + [r5 + 0x16]`. Those bytes are `00 01 02 03 04 05 06 07 08 09 0B 0C 0D 0E`. `0x08004E2C` stores `r4` at `[[r10 + 0x40] + 0x0F]`, the record pointer at `+0x2C`, and `0xFF` at `+0x0B`, then calls `0x080006A8` and `0x08000534` with `0x78`.

State `0x14` is reached from `0x0804459C`, entry 2 of `0x08044470`, when `[r5 + 0x17]` is 2. Entry 1 (`0x0804450C`) calls `0x0803C81C(3)`. When the block it returns has `0x1234` at `+0x0C`, the routine stores message `0x25` and a window through `0x0803C7D8(0x30, 0, 0x4000, 0)` and does not change `[r5 + 0x17]`. Otherwise it requires the halfword at `+0x06` to be 1 and the low byte of `+0x08` to be 1. The halfword at `+0x0A` then decides: `0x10` or more stores 2 at `[r5 + 0x17]`, so the next call takes `0x0804459C` and the flag is set; less than `0x10` stores that halfword plus 1 at `[r5 + 0x18]`.

After the flag write, both states call `0x08006A38`, store 8 at `[[r10 + 0] + 0]`, and call `0x080017A8`, `0x08001968`, `0x08001E94`, `0x08001F8E`, `0x0800165C`, `0x080294C4`, `0x0802963C` and `0x08005AB8`. `r5` is then `[r10 + 0x40]`.

## 5. What that leaves

Clear, battle uses record `+0x1F`, the navi folder at `[r10 + 0x74]`, and list 2 of the Program Advances first. Set, it uses `+0x0D`, the folder at `[r10 + 0x4C]`, and EXE4's list first. The back-out in section 2 and the matching block in `0x08044B40` are the clears. The block whose `+0x0A` has reached `0x10` is the set, and that start installs record 99. The text of messages `0x1E`, `0x1F` and `0x25` was not read, so the names on the screen were not read from the ROM.
