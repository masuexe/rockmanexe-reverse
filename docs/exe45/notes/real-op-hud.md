# EXE4.5 (BR4J): the Real Operation HUD

Generated from the EXE4.5 ROM by `scripts/exe45_realop.py`. Do not edit by hand.

Controller 3 is the link-battle controller. This document records the screen the player sees under it:
the three-chip bar, the operation gauge, the Program Advance input, the shuffle, the R and L indicators and
the deck counter. `docs/exe45/notes/controller3-battle.md` records the inputs and the loop;
`docs/exe45/notes/controller3-navis.md` records the attacks.

## 1. The operation gauge

The gauge is the halfword at op-state +0x28, one per side, where the operation state is
`0x02034EF0 + side*0x1D0` (`0x08024B42`).

| Routine | What it does |
|---|---|
| `0x08024B38` | returns the gauge halfword |
| `0x08024B04` | adds, and stores 0x4000 when the sum is greater |
| `0x08024B20` | subtracts, and stores 0 when the result is below 0 |
| `0x0802428A` | applies an attack's gauge byte: the byte times 0x100 added, or its low seven bits times 0x100 subtracted when bit 0x80 is set |

The gauge is a 16-bit value capped at 0x4000, so it holds 64 steps of 0x100. The three chip classes cost
0x1500, 0x2A00 and 0x4000; the shuffle and the Program Advance input each cost 0x1500. At the cap a side
holds 0x4000, which is two class-0 confirms and 0x1000 left over.

The gauge opens at 0x1500 in a Controller-3 battle: `0x08024AB2` runs `0x080B412A` and stores 0x1500 at
+0x28 when NaviStats +0x26 is 3.

## 2. The refused-action flash

`0x08017870` draws the flash a refused action shows. It copies 0xC0 bytes of tiles from `0x0872191C` to
`0x06015B80`, 0x20 bytes of palette from `0x087220DC` to `0x030027E0`, sets display bit `0x00020000`
through `0x080167CC`, and stores `0x3C` at `0x02033C90 + 0x0E`.

That byte is a 60-frame countdown. The same routine is called when a chip confirm finds the gauge short
(sound 0x69 then the flash), when SELECT finds the gauge short, and when the shuffle is refused.

## 3. The three-chip bar

A side's Controller-3 hand is at `0x0203A0A0 + side*0x42`. `0x08024FD0` returns it.

| Offset | Size | Meaning |
|---|---|---|
| +0x00, +0x02, +0x04 | u16 each | the three visible chip slots; 0xFFFF is empty |
| +0x06 on | u16 each | the 27 remaining deck slots |

`InstallController3Lists` (`0x08009122`) fills the block from the `0xF1F1F1F1` packet. The first three
halfwords are what the player sees; the rest is the refill queue.

### The cursor

The cursor is the halfword at op-state +0x3E, a slot index 0 to 2. `0x0800C7F2` moves it:

- **RIGHT (0x10)** calls `0x0800C8C8`, which advances +0x3E to the next non-empty slot.
- **LEFT (0x20)** calls `0x0800C904`, which retreats +0x3E the same way.
- The update returns at once while op-state +0x4C is non-zero, so the cursor is frozen during a shuffle.

When the slot the cursor leaves becomes empty the cursor advances right; when all three are empty the bar
hides itself.

## 4. Confirming a chip

`0x080250CC` reads A, B and SELECT. For A it returns the chip at the cursor and the selector
`cursor + 1`; the selector being non-zero is why `CountChipUse` is skipped under Controller 3.

The confirmed hand is at `0x02033550 + side*0x50` (`0x0800C9A8`).

| Offset | Size | Meaning |
|---|---|---|
| +0x00 | u8 | the hand's mode |
| +0x01 | u8 | the count, up to 5 |
| +0x02 on | u16 each | the queued chip ids |
| +0x0C of an entry | u16 | the chip record's +0x1A |

`0x0802515C` queues a chip. It stops at five. Each entry stores the chip id at `+2+count*2` and the chip
record's halfword +0x1A at the same entry's +0x0C.

## 5. The Program Advance input

SELECT (`0x04`) requires at least 0x1500 gauge and sets AIData +0x44 bit 0x0100. `0x08025044` consumes it
and sets op-state +0x50 to 1, the Program Advance input mode, and clears the L and R stance.

While +0x50 is non-zero the gauge tick rate becomes 1. The appended chips go to op-state +0x18, up to five,
and `0x0801F9C0` tests them against the recipe lists. A match spawns the sequence through `0x080ACCE4`,
queues the resulting chip, runs `0x08024B4E` and zeroes the gauge. No match resets op-state +0x02 to
`0xB4`, a 180-frame timeout. At zero the mode ends, zeroes the gauge when any chip was appended, and
clears the slots.

## 6. The shuffle

`0x080253AE` starts it. It needs a non-empty hand (`0x08025446`), an unpaused battle (`0x08007E20`
returns 0), more than two chips left (`0x080254DA` returns more than 2) and at least 0x1500 gauge. A
refused start plays sound 0x69.

A start subtracts 0x1500 and sets op-state +0x4C to 1 and +0x4D to 0. `0x08025314` runs a 50-frame
countdown in +0x4E, calling the deck shuffle `0x08025270` and sound 0x1D2 every tenth frame (five times),
then clears +0x4C.

## 7. The R and L indicators

The R stance is op-state +0x40 and the L stance is +0x41. `0x08025044` sets one and clears the other:

- **R (0x0100)** sets +0x40 = 1 and +0x41 = 0, and ORs 0xC000 into AIData +0x44, or 0x20000 when the
  behaviour index is already 2.
- **L (0x0200)** sets +0x41 = 1 and +0x40 = 0, and ORs 0xA000 into AIData +0x44, or 0x10000 when the
  behaviour index is already 10.

Pressing the active shoulder again cancels it through `0x080284BC`, which clears +0x40 and +0x41 and ANDs
AIData +0x44 with the complement of 0x3E000. `0x0800C51C` draws the glow: it takes the low four bits of
the battle clock, looks the intensity up in `0x0800C554` (4 up to 28 in steps of 4, then 31 for two
frames, then back down), shifts it left by 10 and calls the sprite colour shader `0x08002862`.

## 8. The deck counter

`0x080254DA` returns how many chips are left. The shuffle refuses a total of two or fewer. The count is
the three visible slots plus the 27 deck slots that are not 0xFFFF, so a side starts with 30.

## 9. What this does not read

- **The tile, map and palette pointers of the bar itself.** The gauge flash's tiles and palette are read
  here; the bar's own graphics were not located.
- **The OAM coordinates and animation frames of the cursor and the bar.** They are drawn by the HUD code
  that this session did not follow.
- **The PA slot and countdown drawing.** The state and the timer are read; the drawing is not.

