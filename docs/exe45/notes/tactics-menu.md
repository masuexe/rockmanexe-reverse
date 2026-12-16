# EXE4.5 (BR4J): the UP/DOWN tactics menu

Generated from the EXE4.5 ROM by `scripts/exe45_realop.py`. Do not edit by hand.

Under Controller 3, UP and DOWN open a formation menu. The menu is a 4.5-vs-4.5 feature: it is gated on
flag 0x1E30 being clear, and a 4.5-vs-4 link gets a different, smaller screen instead.

## 1. The gate

The player update calls `0x08008304` for UP and DOWN. It opens the menu only when every one of these holds:

| Test | Routine | Required |
|---|---|---|
| flag 0x1E30 is clear | `0x080083FC` | returns 1 |
| the battle is not paused | `0x08007E7C` | returns 0 |
| no hand is active | `0x08007F46` | returns 0 |
| side 0 is not in PA input | op-state +0x50 | is 0 |
| side 1 is not in PA input | op-state +0x50 | is 0 |

It then ORs `0x0800834C` for both sides. That routine reads the side's 8-byte key record at
`0x020356C0 + side*8` and returns 0 when bit 0x30 of the halfword at +4 is set, so holding both UP and DOWN
cancels the menu. Otherwise it returns `1 << (side*2 + 3)` for DOWN (0x80) and `1 << (side*2 + 2)` for UP
(0x40).

## 2. The record

`0x0801FC8C` is the menu's entry. It zeroes 0xE8 bytes at `0x02035290` and stores the side at record +4.

| Offset | Size | Meaning |
|---|---|---|
| +0x00 | u8 | the top-level state |
| +0x01 | u8 | the sub-state |
| +0x02 | u16 | the nested state of the current sub-state |
| +0x04 | u8 | the side that opened the menu |
| +0x09 | u8 | option flags |
| +0x0A | u16 | a counter the sub-states use |

`0x0801FC9E` is the menu's frame. It jumps to `[0x0801FCB8 + record byte +0]`.

| State | Routine | Role |
|---|---|---|
| 0 | `0x0801FCC8` | the frame setup |
| 1 | `0x0801FE24` | the option sub-machine |
| 2 | `0x0801FD98` | the close and the redraw |

The state table holds exactly three words; the word after them is code, not a fourth state.

## 3. State 0, the frame setup

State 0 sets display mask `0x0E2204C8` through `0x08016A06`, clears `0x0C200000` through `0x080167D6`,
and stores 4 at record +0. It reads the per-side byte at `[[r10+0x18]+0x0D]`, shifts 3 left by twice that
byte, and stores 4 at record +1 when the result matches record +4, else 0. So the menu opens on the option
list that belongs to the local side.

## 4. State 1, the option sub-machine

State 1 jumps to `[0x0801FE3C + record byte +1]`. That table holds eight words. Seven of the eight run a
nested machine of their own on record byte +2, and the eighth, `0x0801FEA2`, is a plain handler.

| Sub-state | Routine | Nested table | Nested states |
|---|---|---|---|
| 0 | `0x0801FEA2` | none | - |
| 1 | `0x0801FFE4` | `0x0801FFF8` | 8 |
| 2 | `0x0802028A` | `0x0802029C` | 7 |
| 3 | `0x0802046E` | `0x08020480` | 2 |
| 4 | `0x0802050C` | `0x08020520` | 5 |
| 5 | `0x0802065C` | `0x08020670` | 2 |
| 6 | `0x0802069C` | `0x080206B0` | 13 |
| 7 | `0x080208A4` | `0x080208B8` | 2 |

Sub-state 0 is the first one the menu enters. It sets record +2 to 1 on its first frame and calls
`0x0802131C` with 4, then reads the key state through `0x08055408` and `0x08055418` and stores the next
sub-state in record +1 from the byte table `0x0801FEEC`.

## 5. The gauge cost

`0x0801FE76` applies the cost. For each side it reads the per-side byte at `[[r10+0x18]+0x14+side]`
(`0x080085CE`) and, when bit 1 of that byte is set, it increments the record's byte at `+6+side`. Once that
byte has reached 1, it subtracts 0x0A from the side's gauge through `0x08024B20`.

So each option costs 10 gauge units and the cost is taken once per side.

## 6. Does the menu pause the battle?

It does not. The menu has no pause of its own: the gate refuses to open while `0x08007E7C` reports a
pause, and nothing in the menu sets one. The battle keeps running while the menu is up, which is why the
gate also refuses to open while a hand is active or either side is in Program Advance input.

## 7. The 4.5-vs-4 advice menu

`0x0801FA0C` is the screen a 4.5-vs-4 link gets instead. It uses the same record, `0x02035290`, but zeroes
only its first 0x10 bytes and stores the side at +4.

| Menu | Entry | Zeroed bytes | Fields |
|---|---|---|---|
| 4.5 vs 4.5 | `0x0801FC8C` | 0xE8 | the whole record |
| 4.5 vs 4 | `0x0801FA0C` | 0x10 | the first 0x10 bytes only |

The advice menu therefore has the target and distance fields and none of the formation options beyond
them. Its own sub-machine runs at `0x0801FA1C`.

## 8. What this does not read

- **What each option means.** The sub-states are named by where they sit in the flow; the option texts
  are not read here, and no text archive was followed for them.
- **Whether the menu syncs over the link.** The record lives in EWRAM and the gate is local, so the menu
  is at least drawn from local state; whether an option travels to the other console was not found.
- **The drawing of the menu.** Its display bits are read; its tiles and OAM are not.

