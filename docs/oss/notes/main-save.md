# Operate Shooting Star main game backup (B6XJ rev 0)

The main game uses the first `0x8000` bytes of the backup device. A fresh game in DeSmuME produced a `0x10000`-byte raw dump, plus an emulator footer in its DSV. Initialization already writes the volume header and two empty bank headers. Neither is playable until a nonzero generation is committed. All integers below are little endian.

## Volume and banks

- ARM9 `0x020016E4` checks the 16-byte signature (`exe1ds_v1001` with four trailing zero bytes, literal at `0x02024AC0`). Offsets `+0x10`, `+0x14`, `+0x1C`, `+0x20`, `+0x24` hold `0`, `0x8000`, `2`, `0x3280`, `0x80` in a fresh main volume. Offset `+0x18` is the IEEE CRC-32 of the first 44 bytes with that word zeroed.
- The two banks start at `0x0080` and `0x3300`. The 28-byte header contains `BANK`, index, generation, header CRC-32, payload CRC-32, stored length, decoded length (seven 32-bit words). `0x02001778` checks the header. `0x020017C0` zeroes **both** CRC fields before hashing those 28 bytes. A generation of zero means empty.
- Data begins one page (`0x80` bytes) into the bank, at `0x0100` or `0x3380`. Both lengths are `0x2860` for a normal main-game save. The data CRC covers the stored length without page padding. `0x02001A50` finds the highest valid unsigned generation. `0x02001A98` orders candidates for `0x02001D20`, which reads and checks each payload (`0x02001D7C`). A bad data CRC disqualifies that bank. In a tie the first bank was loaded.

## Main data

The decoded data starts at `gPlayerState` (`0x02024B20`) in RAM. Offsets below are relative to the data, excluding both headers.

| Offset | Meaning |
|---|---|
| `+0x0014..16` | Buster attack, rapid, charge (0 to 4 displayed as 1 to 5) |
| `+0x001E`, `+0x0020` | Current HP, maximum HP (u16 each) |
| `+0x011C` | 30 ordered two-byte card pairs, ID then code. Codes 0..25 are A..Z and `0x1B` is the wildcard. |
| `+0x0158` | Start of the inventory records initialized separately from the folder at OV0 `0x0206BA5C` |
| `+0x1058` | Event flags at `0x02025B78`, MSB-first |
| `+0x10D9` | Character selection byte. The status page uses SS when bit mask `0x40` is set or both bits of `0x18` are set. |

The new-game routine at OV0 `0x0206BA52` copies 60 bytes from `0x02084C44` to `0x02024C3C`. The status screen calls `0x0205CE38` from OV10 `0x021AB8D6` and related sites. It tests flag 9 first, then flags 11 and 12 via `0x0206714C`, which adds `0x400` to the flag number before the standard event bit test. The separate portrait check `0x0205CE1C` uses flag 10 in place of 11.

## Reproduction

Start a clean game, obtain the PET, save, swap folder slots 1 and 5, and save again. The banks have generations 1 and 2. Only the two pairs and the play time differed inside the payloads. Changing one byte of bank 1's folder without updating its CRC caused the DS loader to recover bank 0. Setting both generations to 2 with valid headers also loaded bank 0.

In disposable test copies with corrected CRCs, buster bytes `02 03 04` displayed levels 3/4/5. Character bytes `0x18`, `0x38`, `0x40` displayed SS, while `0x00`, `0x10`, `0x28` displayed EXE. A current HP of 180 with maximum HP 380 displayed 180 on the status screen.

## Folder stock and library flags

Verified on B6XJ rev 0, 2026-12-17. The 30 equipped pairs are included in stock. OV0 `0x0206BA5C` clears 240 records of 16 bytes starting at `gPlayerState + 0x158`. The loop at `0x0206BA68` adds each initial folder pair once via `0x0206BC82`.

- `0x0206BD30` searches the first five bytes of the chip table entry for the raw code. Entry `i` and code position `j` select byte `0x158 + 16*i + j`. An unknown code falls back to position zero. The increment saturates at 99.
- `0x0206BD5C` locates the matching 16-bit acquisition order at `0x158 + 16*i + 6 + 2*j`. The writer at `0x02070DD8` copies the counter at `0x020271A4` there and decrements the counter.
- `0x020670FE` sets event bit `0x100 + i`, MSB first. The index is the internal card ID. For example, Cannon A and Cannon B share bit 6 of byte `0x1078` and occupy count bytes `0x168` and `0x169`.

A separate 64 KiB backup with 30 ordered cards, matching stock and flags, two valid generations and a PET-equipped start in Lan's room loaded in DeSmuME. Both character choices displayed 1,000 HP and three level-5 stats. Saving from the EXE status profile advanced generation 2 to 3 while retaining the 60 folder bytes and a valid data CRC.
