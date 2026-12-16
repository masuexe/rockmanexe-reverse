# EXE4.5 (BR4J): what flag 0x1E30 changes in a battle

Generated from the EXE4.5 ROM by `scripts/exe45_chips_bonus.py`. Do not edit by hand.

Flag 0x1E30 separates the two battle kinds. `0x080083FC` tests it and returns 1 when it is clear, and
the two kinds are:

- **clear**: a 4.5-vs-4.5 battle, the native one;
- **set**: a 4.5-vs-4 link, where EXE4's rules apply.

A scan of every BL encoding finds 158 calls to `0x080083FC`. Most are screen and menu code. Fourteen
sit in battle routines and change what the battle does. This document lists all fourteen.

## 1. The flag itself

`0x080083FC` is ten halfwords: it loads `0x1E` and `0x30`, calls `TestEventFlag` (`0x080287AE`), and
returns 1 when the test cleared. `notes/flag-1e30.md` records where the flag is set and cleared.

## 2. The fourteen battle routines

| Routine | Name | What the flag changes |
|---|---|---|
| `0x08008304` | TacticsMenuTest | the UP/DOWN tactics menu opens only when the flag is clear |
| `0x08008E24` | PackLinkNaviStats | NaviStats +0x26 = 3 when the flag is clear, 2 when it is set |
| `0x0800C51C` | ApplyController3StancePulse | the R/L stance glow draws only when the flag is clear |
| `0x0800D31C` | StartQueuedAttack | the flag clear zeroes the actor's +0x4C before the queued attack |
| `0x0800FBB8` | DispatchChipUse | the flag picks the chip-use category: +0x1F clear, +0x0D set |
| `0x08011268` | ActorDelay | the flag clear skips 0x0801178C on the delay's fallback |
| `0x08013A4A` | BlockCountDamage | the flag picks 0x08000028 or 0x08000008 for the block-count mask |
| `0x08016EAA` | ShowEmotionWindowBit | the flag clear hides the emotion window |
| `0x0801F7F8` | CheckProgramAdvance | the flag picks recipe list 2 (clear) or list 1 (set) |
| `0x080232A4` | OperatedCommand | the flag picks the command routine table: kind 0 set or clear |
| `0x08024A4A` | ClearOneOperation | the flag set zeroes 0x1D0 bytes, clear zeroes only 0x60 |
| `0x08024BAC` | StartController3Move | the flag picks the move's ending lag |
| `0x08024D04` | StartOperatedMode | the flag picks op-state +0x2E = 0x1E0 (set) or 0x168 (clear) |
| `0x080ACC48` | ActorRecordStart | the flag picks display mask 0x10 or 0x03000010 |

## 3. The six that change a mechanic outright

### Controller 3

`PackLinkNaviStats` (`0x08008E24`) writes NaviStats +0x26. With the flag clear it writes 3, with it set
2. Controller 3 is what runs the three-chip bar, the operation gauge, the R and L attacks and the
UP/DOWN menu, so **the whole Controller-3 system is a 4.5-vs-4.5 feature**. A 4.5-vs-4 link runs EXE4's
controller 2 instead.

### The operation state's lifetime

`ClearOneOperation` (`0x08024A4A`) zeroes the operation state at `0x02034EF0 + side*0x1D0`. With the
flag set it zeroes the whole `0x1D0` bytes; with it clear it zeroes only the first `0x60`. So a
4.5-vs-4.5 battle keeps the fields above +0x60 across a battle, and a 4.5-vs-4 link does not.

### The operated mode's timer

`StartOperatedMode` (`0x08024D04`) stores `0x1E0` at op-state +0x2E with the flag set and `0x168` with it
clear. That halfword is the operated mode's own countdown, so the two kinds give it different lengths.

### The block-count damage mask

`BlockCountDamage` (`0x08013A4A`) adds to a block's +0x34 every six counts on a panel whose byte is 4.
It picks mask `0x08000028` with the flag set and `0x08000008` with it clear, so the two kinds read
different bits of the same word.

### The display mask a battle record starts with

`ActorRecordStart` (`0x080ACC48`) picks display mask `0x10` with the flag set and `0x03000010` with it
clear, then initialises `0x02035290` from the actor's +0x60.

### The delay's fallback

`ActorDelay` (`0x08011268`) runs `0x0801178C` when the flag is set and skips it when clear, after the
actor's +0xA routine has returned.

## 4. The three that change what a player may do

| Routine | Flag clear | Flag set |
|---|---|---|
| `TacticsMenuTest` `0x08008304` | the UP/DOWN tactics menu opens | it does not |
| `DispatchChipUse` `0x0800FBB8` | the chip record's +0x1F is the category | +0x0D is |
| `CheckProgramAdvance` `0x0801F7F8` | recipe list 2 | EXE4's list 1 |

The third matters most for a folder: list 2 holds 34 sequences of EXE4.5's own and list 1 holds EXE4's 37,
and a code run cannot be met in either kind because every EXE4.5 chip has the one code `A`.

## 5. The two that change a navi's own attack

- `StartQueuedAttack` (`0x0800D31C`) zeroes the actor's +0x4C before it starts a queued attack when the
  flag is clear, and leaves it when set.
- `StartController3Move` (`0x08024BAC`) picks the move's ending lag from the flag.
- `OperatedCommand` (`0x080232A4`) walks a different routine table: kind 0 with the flag set and kind 0
  with it clear are two different tables of 23 routines.

## 6. What this does not read

- **The other 144 call sites.** They are screen, menu and text code; the flag is asked all over the game
  and not every asking changes a battle.
- **The flag's own setters.** `notes/flag-1e30.md` records them.
- **Whether the two kinds differ in invincibility frames, counter timing or the win test.** Nothing in the
  fourteen sites reads those, so if they differ the difference is elsewhere and was not found.

