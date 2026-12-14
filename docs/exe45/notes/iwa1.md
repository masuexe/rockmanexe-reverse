# EXE4.5 chip `0x185`, イワ1 (`BR4J`)

Read 2026-12-14 from `BR4J`. EXE4's chip table stops at `0x184`. This is the extra record.

The `0x2C` bytes match `0x183` (ガッツマシンガン) except the picture and the palette. Both use icon `0x08760230`. `0x183`'s picture is `0x08737F30` and its palette is `0x0875B7F0`. `0x185`'s picture and palette are both `0x087268D0`, the same pointer record `0x171` uses for its picture and palette.

The shared fields are: code `A`, element 0, rarity 0, `+0x06` = 6, family `0x0C`, class 3, flags 0, counter 0, action `0x10`, sub 0, `+0x0D` 0, parameter 0, damage 0, library 0, `+0x1E` = 1, `+0x1F` = 0. Action `0x10` is used by these two records and no others.

`0x0800DFC6` fills an attack block from a chip id and returns the action byte. For this record that is `0x10`, with damage 0 and the parameter word 0. No instruction loads the constant `0x185`, and the id is not one of the `mov` plus `0xFF` chip ids. It is not in the starter folder and not a Program Advance result. Class 3 is the folder limit of 0 (notes/folder.md), so `FolderCanPlace` refuses the first copy.
