# Controller 3 chip bar and cursor

Verified by static analysis of BR4J on 2026-12-16. This supplements the [hand and gauge notes](real-op-hud.md).
Coordinates below use the 240 × 160 battle screen. For slot `i` in 0..2, let `x = 80*i`.

## Two background layers

HUD bit 24 starts the bar. `0x08017B38` loads the 16 colors at `0x0876FCE0` into
`0x03002BB0` and calls `0x08016D6C` with `0x01000000`. Its entry at `0x08016DF0`
selects `0x08017064`. This places the 30 × 2 map at `0x08017C94` on BG3 at tile (0,18).
Each slot uses ten columns and two rows of consecutive tiles starting at `0x1B4 + 20*i`,
palette bank 11. The frame occupies (x,144) through (x+79,159).

The draw entry at `0x0801592C` selects `0x0801641C`. It puts the 28 × 2 map at
`0x08016818` on BG0 at tile (1,18). Each name spans 64 pixels starting at (x+8,144),
with two unused columns between names. The eight columns use top/bottom tile pairs
starting at `0x1F0 + 16*i`, palette bank 13. The three getters at `0x08024F80`,
`0x08024F8A` and `0x08024F94` read halfwords 0, 1 and 2 of the same hand.
Each goes to `0x0801664E` with the gauge and separate frame and text offsets.

## Frame selection and names

`0x0801664E` masks the chip to nine bits. For occupied slots, chip record byte +8
selects a pointer at `0x080166CC` and a threshold at `0x080166E4`. Values above 2 use row 0.
The copy to `0x0600B680 + 0x280*i` takes 0x280 bytes, or 20 4bpp tiles.

| Class | Gauge threshold | At or above | Below |
| --- | --- | --- | --- |
| 0 | 0x1500 | 0x0876EDE0 | 0x0876F060 |
| 1 | 0x2A00 | 0x0876F2E0 | 0x0876F560 |
| 2 | 0x4000 | 0x0876F7E0 | 0x0876FA60 |

The name comes from `RecordStringBase` at `0x0801F7D4`. An empty slot (masked ID 0x1FF)
clears the 20 frame tiles through `0x08016704` and selects entry 0x1C of `0x08765FEC`
(space and terminator). Both paths call `0x080554A4` with size 8 × 1, font `0x08612E38`,
work buffer `0x02038ED0 + 0x200*i` and destination `0x0600BE00 + 0x200*i`.

When HUD byte +0x1F is nonzero, `0x08016484` increments the halfword at +0x30.
While bit 5 is set it clears a 9 × 2 BG0 area at tile (1 + 10*(byte-1),18).
`0x08017B64` sets the byte and resets this counter.

## Cursor

HUD bit 25 uses the palette loaded from `0x0872211C` by `0x08017ACC`.
`0x080157D8` advances HUD +0x34 only when the gates at `0x08007E20` and
`0x08007E7C` permit it. Every six such ticks it resets +0x34 and advances
phase p at +0x36 modulo six. The combined animation repeats after 36 eligible ticks.

`0x080164CC` reads slot i from operation state +0x3E. It emits three objects through
`0x08029538`, all using OBJ palette 12 and bucket 3.

| Part | Top left | Size | Tile source | OBJ tile |
| --- | --- | --- | --- | --- |
| Top | (x+24,128) | 32 × 16 | 0x0876FD00 + 0x100*(p % 3) | 0x338 |
| Left | (x,144) | 8 × 16 | 0x08770000 + 0x40*(p % 2) | 0x340 |
| Right | (x+72,144) | 8 × 16 | Same as left, flipped horizontally | 0x340 |

## Shuffle notice

Verified on BR4J on 2026-12-16. The [shuffle update](real-op-hud.md#6-the-shuffle)
at `0x08025314` hides the local slot cursor (HUD bit 25) on entry and restores it
on completion. It leaves the three slots (bit 24) visible.

The local call at `0x08025356` starts `0x0801731E`. This sets HUD halfword
`0x02033C90 + 0x32` to 50. It renders string 0x11 of `0x08766060` (at
`0x0876612A`, “SHUFFLE!”) with the regular font `0x08601738` to `0x06009700`.
It enables HUD bit 26 and maps the text immediately. The handler at
`0x08017098` maps eight 8 × 16 cells from `0x08017D0C` to BG3 at tile (11,16)
with palette 13, covering pixels (88,128) through (151,143) above the middle slot.

`0x08015802` decrements the notice timer. At 48 it shows the map again,
at 32 it clears it, at 16 it shows it again, and at zero it disables the
update and clears the map. The visible ranges are 50–33 and 16–1 inclusive.

## Tactics and chip inspection

Verified on BR4J on 2026-12-17. [Tactics setup](tactics-menu.md#3-state-0-the-frame-setup)
calls `0x08016A06` at `0x0801FCCC` with mask `0x0E2204C8`. The routine
intersects the mask with HUD +0x4C and dispatches each matching bit through
the table at `0x08016A2C`. Bit 25 selects `0x08016D2C`, which clears the
cursor through `0x080167C2(0x02000000)`. Bit 24 is absent from the mask.
The three chip slots therefore remain in place under the tactics window.

The R-button viewer calls `0x08017B64` with the slot index plus one at
`0x080208EA`. Both directions repeat this on a change of slot at
`0x080217D0` and `0x0802180E`. Each call restarts the name blink described
above. The exit call at `0x0802092C` passes zero to disable it. The card
setup call at `0x080208F4` hides HUD mask `0x800`, leaving bit 24 intact.
