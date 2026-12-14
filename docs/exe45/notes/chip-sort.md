# EXE4.5 chip record `+0x18` (`BR4J`)

Read 2026-12-14 from `BR4J`. The field is a halfword. [diff-vs-exe4.md](../diff-vs-exe4.md) lists 285 records whose value differs from EXE4 Red Sun; across the `0x186` records the halfword runs from 0 to 255.

It is not read by the battle. Three list builders load it and store it in the high half of a list entry's word at `+0x04`, with the chip key in the low half (`halfword << 16`, then OR the key).

| Builder | List | The store |
|---|---|---|
| `0x0803C70C` | `0x02024000`, the folder list (notes/folder.md) | `0x0803C774` |
| `0x0803E848` | `0x02024780`, the pack list | `0x0803E89C` |
| the routine around `0x0804EB72` | the entry in `r7` | `0x0804EBB4` |

The same builders pack other record fields the same way, into other words of the `0x20`-byte entry:

- `+0x1C`, the library number, into the word at `+0x00` (`0x0803C764`, `0x0803E894`)
- family `+0x07` into `+0x10` (`0x0803C77C`, `0x0803E8A4`, `0x0804EBBC`)
- the byte at `+0x06` into `+0x18` (`0x0803C784`, `0x0804EBC4`)

`0x0803CDE0`, called while the first list is built, reads damage `+0x1A` and `+0x09` bit 1 and returns 0, 1 or 5. That result is shifted into another word of the entry. It does not read `+0x18`.
