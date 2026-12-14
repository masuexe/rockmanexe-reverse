# EXE4.5 bulletin boards (`BR4J`)

Read 2026-12-14 from `BR4J`. The two words at `0x0804B380 + index * 8` are LZ77 sources. `0x0804B7FC` decompresses the first to `0x0202E000` and the second to `0x02032000` (`swi 0x11` at `0x080EC158`). The table holds 6 pairs, indexes 0 through 5.

The first archive is the list of posts: a name, spaces, then the title. The second is the post itself. `0x0804B5A4` loads the second archive from the record's `+0x04` and calls `OpenTextString` with the byte at `0x02022000 + [screen + 0x14] + [screen + 0x18]`.

| Index | Posts in the list / in the bodies | The first post |
|---|---|---|
| 0 | 48 / 49 | バトルケイジバン. The opening says the practice programs are done and this board is for techniques people found. |
| 1 | 48 / 48 | ゴールドトーナメント. It says the board is for battlers entered in that tournament. |
| 2 | 49 / 48 | イナリ. It says reaching the board means the reader is confident at net battles. |
| 3 | 48 / 48 | ウラ. The opening is ウェルカーム and asks how the under-net feels. |
| 4 | 48 / 48 | ジョーモンデンキ. The opening welcomes the reader to that shop's page. |
| 5 | 48 / 48 | ウラケイジバン. The opening calls it that and asks for posts. |

`0x0804B3B0` stores the index at `[0x0200FCB0 + 4]` and the record `0x0804B2A8 + index * 0x24` at `[0x0200FCB0 + 0x1C]`. That record's first two words are the two RAM destinations. Its word at `+0x0C` is `0x2100 + index * 0x40`, and `0x0804BD88` adds a post's byte to it and calls `TestEventFlag`.

Text command `0xFB`, subcommand 4, is `0x08051B4C`. The byte after that pair is the index. It calls `0x08005074`, which calls `0x0804B3B0` and stores `0x20` at `[[r10 + 0x40] + 0]`.
