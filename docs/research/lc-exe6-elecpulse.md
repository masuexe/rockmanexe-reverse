# EXE6 ElecPulse2 hold time

Steam Vol. 2 build 21550575 extends ElcPuls2's hold counter from **5 to 60**. The action calls its exit routine 55 updates later. The other two chips in the series keep their original timing.

Count the raise as tick 0. The pulse fires on tick 1 and spends the first hold count on that same tick. Lowering starts on the next update after the hold reaches zero. The lower phase initializes a separate timer to 6, decrements it immediately and exits when the result goes negative. That phase takes seven updates.

| Chip | GBA hold | Steam hold | First lower tick, GBA → Steam | Exit call tick, GBA → Steam |
| --- | ---: | ---: | --- | --- |
| ElcPuls1 | 55 | 55 | 56 → 56 | 62 → 62 |
| ElcPuls2 | 5 | 60 | 6 → 61 | 12 → 67 |
| ElcPuls3 | 55 | 55 | 56 → 56 | 62 → 62 |

These are isolated action updates. The first frame accepting a new input in a live battle remains unmeasured. Hit effects, interruptions, time stops and network play were outside the test.

## How the counter changes

The [chip records](../exe6/engine/chip-table.md) for IDs 0x022 through 0x024 specify action 0x42, a duration of 60 and variant values 0, 1 and 2. On the packaged GBA side all four versions use the same hold selection. The native code reads the duration before testing the variant.

| Implementation | Variant 1 (ElcPuls2) | Other variants |
| --- | --- | --- |
| GBA | 5 | duration − 5 |
| Steam | duration | duration − 5 |

The duration and variant are bytes +0x0E and +0x0F of the action variables. The resulting counter is stored at +0x12 as a halfword. The pulse object's lifetime and the user's hold time are separate quantities.

## Locations

All native entries are relative to the loaded `MMBN_LC2.exe`, SHA-256 `5ef80a954fb5d47cf9d3e79f8e37ed8c5629d02d1667975babdaae2fec25f369`. Verify the installed file with [lc_diff.py](lc-diff.md) before relying on an RVA.

| Location | Gregar | Falzar |
| --- | --- | --- |
| GBA JP fire entry | 0x080F5278 | 0x080F3F48 |
| GBA US fire entry | 0x080EF8E8 | 0x080EE5A8 |
| Native fire entry | 0x02103F90 | 0x02AD9D80 |
| Native hold selection, end exclusive | [0x021040C1, 0x021041A9) | [0x02AD9EB1, 0x02AD9F99) |
| Native lower entry | 0x02104450 | 0x02ADA240 |
| Native exit call site | 0x02104680 | 0x02ADA470 |
| Dispatcher table pointer slot | 0x71640 | 0x71368 |
| ElcPuls2 row, labels file offset | 0x3985C | 0x39144 |

The raise phase uses animation 0x0A and coil attachment 0x2B. The fire phase advances that attachment, selects the hold, spawns the pulse with the link at object +0x4C and decrements the hold. Lowering reverses the attachment step and clears both links. For the GBA hold selection, add 0x1A to the fire entry and examine 14 bytes. The lower phase starts at fire +0x5C.

For the edition mapping, inspect the dispatcher immediately preceding the three native phase handlers. As in the [Tornado comparison](lc-exe6-tornado.md), subtract 0x4000 from the pointer slot to obtain the file offset in Gregar's `exe6/labels.bin` or Falzar's `exe6f/labels_f.bin`. The four words are the slot plus 4, 0x10, 0x18 and 0x20 in that order. Each sequence fails in the other file at the same offset. The three chip records are 44 bytes apart, with the action parameters at row +0x10.

## Verification scope

The loaded Steam code was inspected read-only. Both 232-byte hold selection blocks have SHA-256 `6d448e150cac539505fca8f5ff88d3eb6d87be761d839a288d5b1a096ed879e1`. The four packaged images retain the cartridge fingerprints and the original short branch.

Unicorn 2.1.4 ran the fire and lower handlers in isolation, using the three chip parameter sets in each of six implementations. The fixture starts after raise, with phase 4, substep 0, timer +0x10 set to 1 and a valid coil object. Each step dispatches on the phase byte. The GBA runs skip the facing and spawn sequence and stop at the exit call. The native runs retain the register, stack and arithmetic helpers, stub the instrumentation, facing and spawn calls, and record entry to the exit routine. All 18 runs gave the table above. No game binaries or process snapshots are needed for the offline index.
