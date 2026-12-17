# EXEGP (A89J): the navi entries

The navi entries are the tail of the chip tables. This page records the navi id range
and what the shared tables hold for it.

## 1. The navi id range

Chip ids 200 to 248 are the navi entries. That is 49 ids and 46 different names, because
ids 244 to 247 all hold `ナビ`. The predicate at `0x08026464` returns 1 when the chip id
is over 199, which is this same boundary.

The range belongs to the same tables as the other chip ids: the name pointer array at
`0x082A6248`, the description master at `0x082A6A18`, the description groups at
`0x082A6DFC` and the 16-byte chip data record at `0x082A1AE0` all index 0 to 248.

| Chip id | Name |
|---|---|
| 200 | ロックマン |
| 201 | ロール |
| 202 | ガッツマン |
| 203 | ブルース |
| 204 | ターボマン |
| 205 | リング |
| 206 | フォルテGS |
| 207 | フォルテ |
| 208 | アイスマン |
| 209 | ファイアマン |
| 210 | エレキマン |
| 211 | ウッドマン |
| 212 | スカルマン |
| 213 | ナンバーマン |
| 214 | エアーマン |
| 215 | クイックマン |
| 216 | サンダーマン |
| 217 | ゲートマン |
| 218 | シャークマン |
| 219 | シャドーマン |
| 220 | ナイトマン |
| 221 | マグネットマン |
| 222 | フリーズマン |
| 223 | スネークマン |
| 224 | トードマン |
| 225 | ヒートマン |
| 226 | カラードマン |
| 227 | マジックマン |
| 228 | フラッシュマン |
| 229 | ビーストマン |
| 230 | プラントマン |
| 231 | フレイムマン |
| 232 | メタルマン |
| 233 | キングマン |
| 234 | サイトスタイル |
| 235 | ヒートガッツ |
| 236 | エレキブラザー |
| 237 | ウッドシールド |
| 238 | アクアカスタム |
| 239 | ノーマルナビ |
| 240 | ノーマルナビ[V2] |
| 241 | ノーマルナビ[V3] |
| 242 | ノーマルナビ[V4] |
| 243 | ノーマルナビ[V5] |
| 244 | ナビ |
| 245 | ナビ |
| 246 | ナビ |
| 247 | ナビ |
| 248 | ノーマルナビX |

## 2. The navi data records

The 16-byte chip data record for a navi id holds the same fields as for a chip id. For
example, id 200 (`ロックマン`) has +0 = 500, +2 = 30, +4 = 50 and +6 = 170. The meaning
of those fields is not established. See [notes/chip-data.md](notes/chip-data.md).

## 3. What is not found yet

- **A separate navi table.** No table with navi-only fields (base HP, rank, a level rule,
  a passive skill, a sprite or portrait index) was located.
- **The navi name to sprite link.** No table was found that maps a navi id to a sprite.
