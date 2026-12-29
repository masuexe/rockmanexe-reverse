# EXE6 Tornado in the Steam executable

Steam Vol. 2 build 21550575 uses the same special-panel doubling calculation in Gregar and Falzar. Both native routines read the 16-bit damage word at attack object offset +0x2C, separate its top three bits with 0xE000, double the low 13 bits, combine the results with OR and store a halfword back. This explains how the port can change the result while all four [packaged EXE6 images](lc-diff.md#reference-images) still match cartridge fingerprints.

## What changes

For an ordinary Tornado that changes variant on grass, ice or volcano, let D denote the damage word before doubling. Each expression is truncated to 16 bits on store.

| Version | Word written to +0x2C |
| --- | --- |
| GBA Japan | `D << 1` |
| GBA US | `(D & 0xF800) \| ((D & 0x07FF) << 1)` |
| Steam | `(D & 0xE000) \| ((D & 0x1FFF) << 1)` |

The [chip action](../exe6/engine/chips.md) encodes WhiteCapsule as 0x4000 and Uninstall as 0x2000. For base damage 20 the following results describe the word before collision processing.

| Input | GBA Japan | GBA US | Steam |
| --- | --- | --- | --- |
| Plain 0x0014 | 0x0028 | 0x0028 | 0x0028 |
| WhiteCapsule 0x4014 | 0x8028 | 0x4028 | 0x4028 |
| Uninstall 0x2014 | 0x4028 | 0x2028 | 0x2028 |
| Double flag 0x8014 | 0x0028 | 0x8028 | 0x8028 |
| Synthetic 0x1014 | 0x2028 | 0x1028 | 0x2028 |

In the [GBA collision decoder](../exe6/engine/field-collision-damage.md), 0x8000 requests double damage and 0x4000 requests paralysis. The Japanese shift moves WhiteCapsule into the double bit and Uninstall into the paralysis bit. Steam retains the original flags for these two inputs. The last row distinguishes Steam from US arithmetic. Whether ordinary gameplay can supply that last input is unknown. A shifted low bit can also set a flag, so preserving the top bits does not mean every flag always stays unchanged.

This is a verified calculation in loaded code. No battle was played to measure HP, status application, duration or network behavior. Normal panels skip this calculation.

## Mapping the routines

All native addresses below are RVAs in `MMBN_LC2.exe`, SHA-256 `5ef80a954fb5d47cf9d3e79f8e37ed8c5629d02d1667975babdaae2fec25f369`. The code was inspected read-only after a normal Steam launch. Use the loaded module base for these RVAs.

| Location | Gregar | Falzar |
| --- | --- | --- |
| GBA JP entry | 0x080CF0F8 | 0x080CD898 |
| GBA JP load / shift / store | 0x080CF114 | 0x080CD8B4 |
| Native entry | 0x01E96A20 | 0x028A3820 |
| Native panel lookup routine | 0x01E98200 | 0x028A4E20 |
| Native arithmetic, end exclusive | [0x01E96BC3, 0x01E96BD4) | [0x028A39C3, 0x028A39D4) |
| Native variant table pointer slot | 0x9EA30 | 0x9DE10 |
| Native panel table pointer slot | 0x9EB08 | 0x9DEE8 |

Match the branch sequence against the JP Thumb entry. The handler checks variant 1 at object +4, looks up the panel using +0x12 and +0x13, writes the selected variant back and skips doubling when the result is still 1. Otherwise it requests panel type 2 and updates +0x2C. Later initialization passes 0x80, 0x0C and 0x17 together and uses the variant table for the rearm interval. Both native implementations use halfword helpers at RVAs 0x2B650 (load) and 0x2B690 (store) and a register write at 0x25830.

The two table pairs tie each routine to its edition. In `exe6/labels.bin` and `exe6f/labels_f.bin`, subtract 0x4000 from each slot above to get the corresponding file offset. At each offset the little-endian word equals the slot plus four. The following bytes match the JP ROM table. The other edition fails both checks at those offsets.

| Table | Length checked | Gregar JP | Falzar JP |
| --- | --- | --- | --- |
| Variant palette and rearm | 14 bytes | 0x080CF1BC | 0x080CD95C |
| Panel triples including default | 12 bytes | 0x080CF3B4 | 0x080CDB54 |

Each checked sequence occurs once in each labels file. Panel IDs 8, 6 and 7 select variants 4, 0 and 6 respectively. The default selects 1.

## Arithmetic verification

Both 17-byte native arithmetic blocks have SHA-256 `ce318b32fe01007ee9f51c2eacc089c0d30183f87a3c1c307183aeeecc084700`. In Unicorn 2.1.4, execute each isolated x86-64 block with EAX set to D and take the low half of EDX at the exclusive end. For the GBA checks, map each corresponding ROM at 0x08000000 so the US literal loads resolve. Set R0 to D, run Thumb from just after the load up to the store and take the low half of R0.

| GBA image | Start | Stop before |
| --- | --- | --- |
| BR5J | 0x080CF116 | 0x080CF118 |
| BR6J | 0x080CD8B6 | 0x080CD8B8 |
| BR5E | 0x080CB826 | 0x080CB832 |
| BR6E | 0x080C9FB6 | 0x080C9FC2 |

All six blocks matched their formulas for every input from 0 through 65535. SHA-256 of the 65536 output words in input order, little-endian, gives these regression checks.

| Group | SHA-256 |
| --- | --- |
| GBA Japan | `1472a7dd7311ed1d0c82f56fc6b2c8e4e87b617fcdbf82722c5d89c8ee6a5ddd` |
| GBA US | `bfea775ebd3ac32ac610fd0e1f091b0e3fa044c08b24617b24cb641a5f5aa6a0` |
| Steam | `9c027470253e72eb741e50ebdb11da0cb4f5d507e8f2ee1335adb488996b1b0a` |
