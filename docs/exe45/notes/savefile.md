# EXE4.5 SRAM save format (`BR4J`)

Verified in `BR4J` on 2026-12-19.

## 1. Save image, XOR mask and shift

- **Image size**: `0xC7A8` bytes (`0x0804AB18`), transferred between EWRAM `0x02000000` and SRAM `0x0E000000` by `SaveGameToSram` (`0x0804AA3A`) and `LoadGameFromSram` (`0x0804AAAA`).
- **XOR mask**: stored as a 32-bit word at `0x02003C84` (`[0x02003C80 + 0x04]`).
  - `GenerateSaveMask` (`0x08005C90`) draws a non-zero RNG word (`mvn` != 0) into `0x02003C84`.
  - `MaskSaveBuffer` (`0x08005C60`) and `UnmaskSaveBuffer` (`0x08005C78`) XOR every byte of `[0x02000000..0x0200C7A8)` with the low byte of `0x02003C84`, then write the 32-bit mask word back unmasked at `0x02003C84`.
- **Shift**: 32-bit word at `0x02003C80` (`[0x02003C80 + 0x00]`).
  - `ApplySaveShiftPointers` (`0x08005AF2`) masks the shift word with `0x3C` (multiples of 4 up to `0x3C`) and populates the 24 pointers `[r10+0x40..0x9C]` as `0x02004AD0 + (shift & 0x3C) + gSaveBlockOffsets[i]`.
  - `UnshiftSaveBlock` (`0x08005AB8`) resets `0x02003C80` to `0`, copies `0x57B8` bytes from `0x02004AD0 + old_shift` down to `0x02004AD0`, and recomputes `[r10+0x40..0x9C]` with shift `0`.

## 2. Game signature and checksum

- **Signature**: 20-byte ASCII string `"ROCKMANEXE4RO 040607"` at `0x0804ABA0`.
  - `WriteSaveGameName` (`0x0804AB38`) copies 20 bytes to `[r10+0x44] + 0x54` (`0x4BA8 + shift`).
  - `VerifySaveGameName` (`0x0804AB7C`) compares `[r10+0x44] + 0x54` against `0x0804ABA0`, returning `0` on match.
- **Checksum**: 32-bit word at `[r10+0x44] + 0x34` (`0x4B88 + shift`).
  - `ComputeSaveChecksum` (`0x0804AB1C`) clears `[r10+0x44] + 0x34`, sums all `0xC7A8` unmasked bytes from `0x02000000` through `0x0200C7A7` inclusive (including byte `0`), adds `0x38`, and stores the result at `[r10+0x44] + 0x34`.
  - `VerifySaveChecksum` (`0x0804AB4A`) performs the same sum after zeroing `[r10+0x44] + 0x34` and returns `0` when it matches the stored word.

## 3. Shifted block table (`gSaveBlockOffsets`, `0x080059FC`)

All 24 `u32` offsets added to `0x02004AD0 + shift` to form `[r10+0x40..0x9C]`:

| `r10` slot | Table offset | Unshifted EWRAM | Notable fields |
|---|---|---|---|
| `r10+0x40` | `0x0000` | `0x02004AD0` | `+0x01`: current navi ID (`0x08000CEC`, `0..=22`, 13/14 unused) |
| `r10+0x44` | `0x0084` | `0x02004B54` | `+0x34`: checksum (`0x4B88`); `+0x54`: game name (`0x4BA8`) |
| `r10+0x48` | `0x011C` | `0x02004BEC` | Event flags (`TestEventFlag`) |
| `r10+0x4C` | `0x0740` | `0x02005210` | Flag-`0x1E30`-set folder bank |
| `r10+0x50` | `0x07F8` | `0x020052C8` | Chip pack (`0x0C` bytes per chip ID) |
| `r10+0x54` | `0x16FC` | `0x020061CC` | Per-navi inventory (`0x30` bytes/navi: `+0x21` HP Memory, `+0x22` BusterUP) |
| `r10+0x74` | `0x2A30` | `0x02007500` | Per-navi folders (`0x3C` bytes = 30 `u16`/navi; `id = v & 0x1FF`, `code = v >> 9`) |
| `r10+0x78` | `0x3A60` | `0x02008530` | Per-navi `NaviStats` (`0x40` bytes/navi: `+0x05` attack, `+0x30..+0x35` HP/max/base, `+0x38` R slot, `+0x39` L slot) |

Remaining entries in `0x080059FC`: `+0x58`=`0x1B50`, `+0x5C`=`0x2914`, `+0x60`=`0x2938`, `+0x64`=`0x2A04`, `+0x68`=`0x2A18`, `+0x6C`=`0x2A1C`, `+0x70`=`0x2A20`, `+0x7C`=`0x4024`, `+0x80`=`0x4728`, `+0x84`=`0x4B7C`, `+0x88`=`0x4D80`, `+0x8C`=`0x4F84`, `+0x90`=`0x4F8C`, `+0x94`=`0x4F94`, `+0x98`=`0x4F9C`, `+0x9C`=`0x57A0`.
