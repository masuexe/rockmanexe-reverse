# Star Force 1–3 (流星洛克人 1–3) Battle Card Tables & Pixel Art Format

Verified against original Japanese NDS ROMs (`ssr1p.nds` / `ssr1l.nds` / `ssr1d.nds`, `ssr2d.nds` / `ssr2s.nds`, `ssr3b.nds` / `ssr3r.nds`). All three games ship with uncompressed ARM9 binaries (`compStaticEnd == 0`) and version-identical card art archives across sibling versions.

## 1. Common Element & Class Bitfield (`b0`)

Across Star Force 1, 2, and 3, the first byte of each card parameter record encodes both card class and primary element:
- `(b0 >> 5) & 3`: Card class (`0` = Standard, `1` = MEGA, `2` = GIGA, `3` = Special / Star Force)
- `(b0 >> 2) & 7`: Primary element (`0` = Null, `1` = Fire, `2` = Aqua, `3` = Elec, `4` = Wood)

## 2. Star Force 1 (`ssr1p` / `ssr1l` / `ssr1d`)

- **Card parameter table** (ARM9, stride `44` bytes, 0-indexed by internal card ID; `#1` = Cannon):
  - `ssr1p`: base `0x020BE3AC` (`#1` Cannon at `0x020BE3D8`)
  - `ssr1l` / `ssr1d`: base `0x020BE3B0` (`#1` Cannon at `0x020BE3DC`)
  - Signature at `#1` Cannon: `01 06 0D 01 00 00 28 00`
  - Key fields:
    - `+0x00` (`u8`): `b0` (class + element)
    - `+0x06` (`u16`): base damage; values `>= 0x8000` index the SP boss-clear-time damage table via `lo = raw_dmg & 0xFF` (`1..13`, skipping `7`)
    - `+0x20` (`u8`): bit `0` (`rec[32] & 1`) indicates whether the card displays a numeric damage value
    - `+0x24` (`u32`): tile sheet offset inside `datbin/com/battlecard.bin[3]`
    - `+0x28` (`u32`): palette offset inside `datbin/com/battlecard.bin[3]` (`+4` skips the `05 00 10 00` 4-byte header)
  - Slot ranges: `1..150` Standard, `151..168` Boktai Wave Battle Cards, `181..207` MEGA common, `208..210` Pegasus MEGA, `211..213` Leo MEGA, `214..216` Dragon MEGA, `231..235` Pegasus GIGA, `236..240` Leo GIGA, `241..245` Dragon GIGA, `247` Andromeda (communication card).
- **SP boss-clear-time damage table** (ARM9, stride `22` bytes = `11 × u16`, descending from fastest/max to slowest/min clear time):
  - `ssr1p`: `0x020BE28C` (`lo = 1` Taurus Fire SP `280..180`, ..., `lo = 12` Leo Kingdom SP `400..300`, `lo = 13` Dragon Sky SP `330..230`).
- **Card pixel art (`datbin/com/battlecard.bin[3]`)**:
  - `0x00..0x67`: header + 8-piece OAM layout covering `72×56` (`63` 4bpp tiles; visible card art occupies `72×54`, bottom 2 rows unused).
  - `0x68`: `229` consecutive tile sheets × `2060` bytes (`12`-byte header `40 00 40 00 0C 00 00 00 40 00 00 00` + `64 × 32` 4bpp tiles).
  - `0x73324`: `229` consecutive palettes × `36` bytes (`4`-byte header `05 00 10 00` + `16 × u16` BGR555).
  - **Andromeda (`id = 247`) exception**: `battlecard.bin[3]` sheet `219` is a blank placeholder; the real 16-color palette (`05 00 10 00 00 00 BF 5B FB 42 35 32 4E 21...`) and `2060`-byte tile sheet are embedded in ARM9 (e.g. `ssr1p` ARM9 `+0x106E6C` / `+0x106ED4`).

## 3. Star Force 2 (`ssr2d` / `ssr2s`)

Card tables are byte-identical between `ssr2d` and `ssr2s`:
- **Standard table** (`150` entries, stride `24` bytes): ARM9 `0x020B6660` (`#1..#150`).
- **MEGA table** (`42` entries, stride `16` bytes): ARM9 `0x020B60A0` (`RR2_CARDNAME_181..222`, followed by extra/blank/command entries up to `0x020B6660`).
- **GIGA table** (`15` entries, stride `16` bytes): ARM9 `0x020B5BE0` (`RR2_CARDNAME_231..245`).
  - `+0x03` (`u8`): version ID (`1` = Berserk, `2` = Ninja, `3` = Saurian).
- **Common fields** (both 24B and 16B structs):
  - `+0x00` (`u8`): `b0` (class + element)
  - `+0x04` (`u8`): bit `0` (`rec[4] & 1`) indicates displayed numeric damage
  - `+0x08` (`u16`): 1-based tile sheet index in `datbin/com/battlecard.bin[0]`
  - `+0x0A` (`u16`): 1-based palette index in `datbin/com/battlecard.bin[0]`
  - `+0x0E` (`u16`): base damage; values `>= 0x8000` index the SP table via `idx = raw_dmg & 0x7F` (`1..15`, skipping `7`)
- **SP boss-clear-time damage table** (ARM9 `0x020B023C`, stride `22` bytes = `11 × u16`, descending from max to min):
  - `idx = 1` Dark Phantom SP `300..200`, ..., `idx = 15` Apollo Flame SP `350..250`.
- **Card pixel art (`datbin/com/battlecard.bin[0]`)**:
  - Identical container format to SF1: `0x68` starts `269` tile sheets × `2060` bytes (`72×54` visible art in `72×56` 8-OAM layout), followed at `0x87504` by `269` palettes × `36` bytes (`05 00 01 00` + 32B BGR555).

## 4. Star Force 3 (`ssr3b` / `ssr3r`)

- **Card parameter table** (ARM9, stride `16` bytes, 0-indexed by internal card ID `RR3_CARDNAME_<id>`):
  - `ssr3b`: base `0x020CA914` (`#1` Cannon at `0x020CA924`)
  - `ssr3r`: base `0x020CA92C` (`#1` Cannon at `0x020CA93C`)
  - Signature at `#1` Cannon: `01 FF 01 18 03 00 A7 00 28 00`
  - Fields:
    - `+0x00` (`u8`): `b0` (class + primary element)
    - `+0x01` (`u8`): version (`0xFF` = shared, `0x00` = Black Ace, `0x01` = Red Joker)
    - `+0x02` (`u8`): `b2` — bit `0` (`0x01`) = display numeric damage; bit `7` (`0x80`) = **Sword** performance icon
    - `+0x03` (`u8`): `b3` — bit `0` (`0x01`) = **Break** performance icon; bit `2` (`0x04`) = **Wind** performance icon
    - `+0x04` (`u16`): tile sheet member index inside `datbin/com/card.bin` (`3..166`)
    - `+0x06` (`u16`): palette member index inside `datbin/com/card.bin` (`167..622`, raw 32-byte BGR555)
    - `+0x08` (`u16`): base damage
    - `+0x0A..+0x0F` (`6 × u8`): additional attack/level parameters
- **Card pixel art (`datbin/com/card.bin`, 623 LZ11-compressed SF archive members)**:
  - Members `0`, `1`, `2` contain the OAM layouts for the three physical card tiers:
    - Standard (`2060` B, or `4108` B for 2-frame sheets): `card.bin[0]` layout = `72×56` (8 OAM pieces, 63 tiles), visible art crop `(0, 0, 72, 54)` -> **`72×54`**
    - MEGA (`3468` B, or `6924` B for 2-frame sheets): `card.bin[1]` layout = `96×72` (5 OAM pieces, 108 tiles), visible art crop `(3, 2, 93, 70)` -> **`90×68`**
    - GIGA (`4940` B): `card.bin[2]` layout = `112×88` (12 OAM pieces, 154 tiles), visible art crop `(2, 2, 110, 86)` -> **`108×84`**
  - Members `167..622`: `456` standalone 32-byte 16-color BGR555 palettes.
- **Folder ID-sort master table (`datbin/com/subscreen_infotbl.bin[4]`, `5698` bytes = `407 × 14` bytes = `7 × u16` per row, 0-indexed by `card_id - 1`)**:
  - Column 0 (`u16` at `+0x00`): in-game Folder ID-sort key (`1..397`), interleaving all `205` regular Library cards (`1..205`), `190` Illegal cards (`208..397`: `116` Standard, `63` MEGA, `11` GIGA), and `2` event/distribution cards (`207` Acid Illegal at sort key `375`, `206` Crimson Meteor at sort key `397`). Filtering to `card_id <= 205` yields the exact regular Library ordering.
  - Column 1 (`u16` at `+0x02`): Japanese kana sort key.
  - Special damage note: `card_id = 251` (Muramasa) has `(b2 & 1) == 1` with `dmg == 0`, indicating dynamic `???` damage (missing HP).

