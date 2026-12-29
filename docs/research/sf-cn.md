# Star Force NDS fan translation lookup

[The lookup script](../../scripts/sf_cn.py) reads the local Simplified Chinese fan editions. Use it to find alternative names and check how a term appears in context. The [Legacy Collection index](lc-text.md) remains the source for official Simplified Chinese. Run from the repository root with Python 3.10 or later.

## Search

```sh
python3 scripts/sf_cn.py search 小玉镇 --names
python3 scripts/sf_cn.py search 回音镇 --game 2 --bank mess/1061 --slot 1
python3 scripts/sf_cn.py search --label RR1_CHIPNAME_10
python3 scripts/sf_cn.py search --game 2 --category ABILITYNAME --aliases
python3 scripts/sf_cn.py search 蓄力射击 --game 1 --limit 3
python3 scripts/sf_cn.py search --game 3 --bank redjoker/static/6 --slot 0
python3 scripts/sf_cn.py search --game 3 --category CARDNAME --aliases
python3 scripts/sf_cn.py search --game 3 蓄力射击
python3 scripts/sf_cn.py verify ~/projects/wiki/wavebattlenetwork/data/terminology/sf-fan.tsv
```

Results are JSON Lines. Search matches a substring in the fan text, Japanese name or official Chinese name. It ignores whitespace, square brackets and width differences. Names appear first. Use `--names` for structured records only. Use `--aliases` for spelling differences after normalization and basic placeholder filtering. These are candidates, including repeated names, name fragments and unused slots. Check the game context before adding a Wiki alias. The verification command rechecks the selected Wiki rows against both local databases. It requires the NDS references and LC labels in matching order, and checks the manually selected English example at the corresponding ENG suffix.

## Local inputs

Build the official [LC index](lc-text.md) first. This tool reads its SQLite database and the existing TextPet plugins under `$EXE_REVERSE_LOCAL_DIR/private/lc` (default `~/projects/exe-reverse/private/lc`). Store the following two source ZIPs under its `sf-cn/` subdirectory. The lookup reads only font data and text tables from the archives. It never runs third-party code.

| Local filename | Upstream revision | Use |
| --- | --- | --- |
| Ryuusei-No-Rockman-CN.zip | [Steve-xmh, f2a92ff](https://github.com/Steve-xmh/Ryuusei-No-Rockman-CN/tree/f2a92ff14dfed47489d6f36c727ba641b6c272b9) | 8×16 SFont references, font layout and embedded name script evidence |
| Ryuusei-No-Rockman-2-CN.zip | [Steve-xmh, 99b5b60](https://github.com/Steve-xmh/Ryuusei-No-Rockman-2-CN/tree/99b5b60c5dea9ff34a935d396f48f8ca55efa986) | Japanese and expanded Chinese character tables |

Both projects document that complete translated scripts are omitted. The five local NDS images supply the fan text for the first two games. Keep images, fonts, source archives and extracted text private. Only curated name pairs and source references go into the Wiki repository.

```sh
python3 scripts/sf_cn.py build --originals ~/projects/nds/roms --mods ~/roms/nds/mods
python3 scripts/test_sf_cn.py
```

The original filenames are `ssr1d.nds`, `ssr1l.nds`, `ssr1p.nds`, `ssr2d.nds`, and `ssr2s.nds`. Their fan counterparts use `ssr1_{dragon,leo,pegasus}_cn.nds` and `ssr2_{dinosaur,shinobi}_cn.nds`. The builder verifies game codes, font revisions and equality of the indexed banks across variants of each title. It replaces the private `sf-cn/index.sqlite` only after all selected inputs build successfully. Updating a translation requires checking the font, offsets and text alignment again. An existing index can be searched without any ROMs.

## Star Force 1 and 2 evidence and limits

- For the first game, compare the unmodified and translated ARM9 tables for cards, enemies, bosses, characters, items and maps. The tables move by version. Decode additional Chinese glyphs by matching the displayed 8×16 pixels. The embedded scripts 0D4EC8 slot 1 and 0D65CC slot 244 confirm 昴 and 毁. Glyph 1553 matches 晚 in the 12×12 font. The main message archive also contains dialogue and weapon names, such as bank 102.
- For the second game, read the LZ10 message archive and the translation project's character table. The selected banks cover items (1054), cards (1056–1057), characters (1060), maps (1061), battle names (1062–1063) and abilities (1071). Dialogue, system text and unclassified records are searchable by bank and slot. TextPet command masks skip control parameters. Dynamic values appear as tokens. A zero unresolved count only describes decoder coverage.
- NDS and LC numbers can differ. Pair nonblank records in numeric order within each bank and require matching Japanese names. Preserve both identifiers. 小玉镇 is NDS bank 1061 slot 1, while 回音镇 is RR2_MAPNAME_0. English banks may omit different entries, so search them separately with `lc_terms.py`. Never join by suffix alone.
- The local build contains 12,312 and 13,981 nonempty records respectively, including 1,166 and 1,257 structured names. Of these, 1,162 and 1,250 match LC entries. Four dynamic player locations and seven dynamic combo names remain unpaired. The 631 and 737 alias candidates count rows, not unique terms.

## Star Force 3 Black Ace and Red Joker

The optional third input is a user-provided plain-text export. The build looks for `流星洛克人3_红色鬼牌_完全汉化版_text/text_data.json` under `--mods`. To use another location, pass `--rr3-json PATH`. A fresh installation without the export can still build games 1 and 2. If a previous index contains game 3, a missing export stops the rebuild to preserve the existing data.

The importer reads only JSON and uses `redjoker/<file>/<block>` with a zero-based entry number. For example, `redjoker/battle/6` slot 2 contains 蓄力射击. Dialogue uses the supplied clean text. Static names use the tagged text because cleaning can remove distinguishing suffixes. The local export contains 10,191 nonblank records in 18 files, including 1,647 static records across 19 tables.

The Japanese and official Chinese columns for game 3 both come from the LC. The export has no separate Japanese reference. The importer checks the complete occupied slot set of each mapped table. In blocks 1 and 2 (REASONNAME and TEAMNAME) NDS slot 1 maps to LC slot 0. Other blocks retain their original slot numbers, including gaps. This checks table structure only. Review meaning and version manually before adding a pair to the Wiki. The index flags 147 names with uncertain glyphs or suffixes and excludes them from the 1,089 candidate rows. The 18 indexed files under `datbin/jpn/mess_*.bin` matched byte for byte between the local Black Ace and Red Joker 完全汉化版 images. Both editions use the same index. The `redjoker/` prefix identifies the source export.
