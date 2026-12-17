# Real Operation opening banners

Verified on BR4J, 2026-12-16. These paths cover 4.5 vs 4.5 with flag `0x1E30` clear
and the Real Operation gate at `0x08024B6C` passing.

## Round announcement and tactics

`0x08007A2C` tests the round number at `[r5+0x1A]`. Zero skips the announcement
and goes directly to the tactics gate. A nonzero number runs the following sequence.

1. Set the halfword at `[r5+0x28]` to 10 and wait until decrementing it yields a negative result.
2. At `0x08007A8C`, call `0x08017112(0, round)` once. Poll `0x080170DC` until it returns zero.
3. At `0x08007AB0`, repeat the countdown from 10 before testing the tactics gate.

Both branches pass mask `0x0F` to `0x0801FC8C` (calls at `0x08007A68` and
`0x08007AE4`). Each side gets Target followed by Distance. The [tactics menu](tactics-menu.md)
synchronizes both choices before returning. State `0x24` at `0x08007D52` waits for
`0x0801FC9E` to finish and switches to state `0x0C`.

## Start of combat

Menu setup increments `[[r10+0x18]+8]` at `0x0801FD30` unless already saturated at
`0xFF`. The Real Operation branch at `0x08007548` shows a banner only when this
count is 1. It sets both arguments to zero at `0x0800755C` and calls `0x08017112`
at `0x0800756A`. The separate path at `0x08007562` selects the numbered TURN banner.
Later changes of tactics skip the opening announcement.

## Banner records

`0x08017112` stores the number at `0x02035760+9`. For ID zero and a nonzero number,
it substitutes ID `0x30` before storing the ID at `+1`. The ID is a byte offset
into the pointer table at `0x08017D2C`.

| ID | Record | Text | Origin (x, y) | Blue bar width |
|---|---|---|---|---|
| `0x30` | `0x08018208` | BATTLE n START! | 40, 64 | 160 px |
| `0x00` | `0x08017E10` | BATTLE START! | 52, 64 | 136 px |
| `0x0C` | `0x08017F0C` | TURN n START! | 48, 64 | 144 px |

The 20 pointers at record `+4` each supply an 8×16 cell. Palette indices 3, 4
and 5 form the bar inside these cells. Its top edge is on row 3 and its bottom
edge on row 12. The palette comes from `0x0876ED80` (`0x080171CA`).
For type 1 records, `+0x54` gives the digit position. A single digit selects
blank tens (index 10) and shifts the pair four pixels left at `0x08017192`.

**No sound field.** A banner record carries no sound id: the fields read here are the
cell pointers at `+4`, the digit position at `+0x54` and the bar width. So the battle
start sound is played elsewhere, and this note does not name it.

## Result banners and bar widths

Verified on BR4J, 2026-12-17. ID `0x08` selects ROCKMAN DELETED at
`0x08017EB8`. The 160×16 canvas starts at (44, 64). Its blue bar spans
152 pixels, from screen x=44 through x=195, with the final cell blank.

Across all 57 records in `0x08017D2C`, the rightmost column containing a
palette index from 3 to 5 gives the bar width when counted from column 1.
All 55 bars are centered on x=120, so their width is `240 - 2 * record[0]`.
Only the two Program Advance records (`0x24` and `0x34`) lack a bar.
For instance, YOU WIN and YOU LOSE both use 96 pixels, DRAW uses 72,
and FINAL TURN uses 120. Letter strokes can obscure different parts of
the same bar, including the edges on long Navi names.

## Waiting for the other player

During the tactics exchange at `0x08020488`, the link path (battle type at
least `0x46`) calls `0x08017AF8` at `0x080204A4`. The copy list at `0x08017B18`
loads 20 tiles from `0x0876E940` to `0x06009380` and the palette from
`0x0876ED80` to `0x03002B90`. These tiles spell サクセンヘンコウ中…
The ordinary Custom label uses a separate copy list at `0x080176D4`.

The initializer enables HUD bit 23 and sets the byte at `0x02033C90+0x18`
to 63. The update handler at `0x0801557C` increments it modulo 64. At zero
the draw handler at `0x080163BC` writes the 10×2 map at `0x080163F4`
(entries `0xA09C` through `0xA0AF`) to BG3 column 19, row 4. This puts
the 80×16 label at (152, 32), eight pixels from the right edge.
At 32 the handler clears the same rectangle. When both sides have confirmed,
`0x080204F2` through `0x080204FA` disable the label and clear it.