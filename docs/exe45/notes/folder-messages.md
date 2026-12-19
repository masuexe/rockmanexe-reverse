# EXE4.5 folder-limit messages (`BR4J`)

Read 2026-12-14 from `BR4J`. `0x0803C5A4` LZ77-decompresses `0x0803C5BC + navi * 4` into `0x0202BA7C`. The table has 23 sources. Navis 0, 13 and 14 share `0x086E1068`. Each archive has 76 messages, ids 0 through `0x4B`.

`0x0803EFA4` reads one of `0x47, 0x46, 0x49` by the value in `r0`. When that value is not 1 it adds the class left in `r2`, then calls `0x0804F7B6` with the archive. `0x0803EA96` and `0x0803ECDC` pass 2 when `FolderCanPlace` returned 2, and 0 when it returned 1. `0x0803DDA4` passes 1 when a list entry's key halfword is 0 and the byte at `[r5 + 0x40]` is 0.

A byte `0xE4` and the byte after it are one glyph, as in the link messages. These strings use `0x50` 入, `0x65` 枚 and `0xB5` 同.

| Id | Who asks | ロックマン's words |
|---|---|---|
| `0x46` | `r0` 1, no class added | チップをフォルダに / the halfword `0x0803EFA4` stored at text-state `+0x4C`, then 枚になってないよ! / へんしゅうをやめる? |
| `0x47` | per-chip, class 0 | 同じチップは / 3枚までだよ! |
| `0x48` | per-chip, class 1 | 同じメガクラスチップは / 1枚しか入れられないよ |
| `0x49` | per-chip, class 2 | 同じギガクラスチップは / 1枚しか入れられないよ |
| `0x4A` | per-chip class 3, and the class-1 group | メガクラスチップは / 5枚しか入れられないよ |
| `0x4B` | per-chip class 4, and the class-2 group | ギガクラスチップは / 1枚しか入れられないよ |

A group refusal for class 3 or 4 asks for `0x4C` or `0x4D`. Those ids are past the 76 messages.

The numbers and the class names are the same in every archive. The ending is the navi's. ロックマン, ロール, navis 13 and 14, and スターマン use the lines above. The others:

| Navis | The 3-card line ends | The other lines end |
|---|---|---|
| ガッツマン | 3枚まででガス! | 入れられんでガス |
| ウインドマン, フォルテ | 3枚までだ・・・ | 入れられないぞ |
| サーチマン, ブルース | 3枚までです | 入れられません |
| ファイアマン, ナパームマン | 3枚までだぜ! | 入れられないぜ |
| サンダーマン | 3枚までだぞ・・・ | 入れられんぞ |
| ナンバーマン | 3枚までですよ | 入れられませんよ |
| メタルマン | 3枚までだ | 入れられないぞ |
| ウッドマン, エレキマン | 3枚までだぞ | 入れられないぞ |
| シャドーマン | 3枚までだ・・・ | 入れられんぞ |
| ナイトマン | 3枚までですぞ | 入れられませんぞ |
| アイスマン | 3枚までです! | 入れられないです |
| プラントマン | 3枚までだよ | 入れられないよ |
| ジャンクマン | オナジ チップハ / 3マイ マデダゾ | イレラレナイゾ・・・, and メガ / ギガ are written メガクラスチップハ / ギガクラスチップハ |

## Navi Select and weapon names

Navi Select uses the 21 bytes at `0x080394A4`. The rows in screen order,
from left to right, are the following decimal [navi IDs](../navis.md).

| Row | IDs |
|---|---|
| Top | 0, 1, 2, 8, 5, 12 |
| Middle | 3, 4, 11, 6, 9, 10, 7 |
| Bottom | 15, 18, 19, 20, 21, 17, 16, 22 |

`0x08039498` reads the ID at a zero-based position. `0x08039486` scans for
the first matching ID and returns its position, without a length check.
The unused IDs 13 and 14 have no position.

The folder archive also contains the weapon names. At `0x080D3852` the
current navi ID from `0x08000CEC` indexes the 23 pointers at `0x080D38A0`.
Each points to a four-byte row starting at `0x080D38FC + 4 * id`. The
first three bytes are message IDs in [command slot](controller3-navis.md)
order. The two entry points read the slot from the menu state at
`[r10+0x34]`, a halfword at +0x3A for `0x080D3834` or a byte at +0x0E
for `0x080D383E`. The call to `0x080554A4` uses the decompressed archive
at `0x0202BA7C` and the selected message ID.

All 23 archives agree on messages 3 through 37. For instance, Forte
(ID 22) uses messages 6, 35 and 36. ThunderMan's third command uses 37
and ElecMan's uses 15.
