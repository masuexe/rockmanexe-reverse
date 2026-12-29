# Legacy Collection text lookup

Use [lc_text.py](../../scripts/lc_text.py) to check published terminology against a local Steam install. Querying an existing index needs only Python 3.10+ and SQLite. Run from the repository root.

```sh
python3 scripts/lc_text.py stats
python3 scripts/lc_text.py search "チャージ" --series exe --lang ja --limit 5
python3 scripts/lc_text.py search --game exe1 --label 0x0869B6D4 --slot 1
python3 scripts/lc_text.py search --game exe5 --label chip001a.msg
python3 scripts/lc_text.py search --series sf --lang zh-Hans "战斗卡"
python3 scripts/lc_text.py search --game rr1 --label RR1_ANDROMEDA_0
python3 scripts/lc_text.py search --unresolved --limit 5
```

Search is a literal, case-sensitive substring match including line breaks. Output is JSON Lines, limited to 20 matches by default. Omit the search term to list all languages for a known label and slot. Check the actual source before treating a parallel entry as a translation. In particular, Star Force often stores English separately under an `_ENG_` key. The lookup preserves those keys.

For Star Force 1 and 2 NDS Chinese fan names and dialogue, use the [separate local fan index](sf-cn.md). It does not modify the official corpus.

## Look up a chip, card or other term

[lc_terms.py](../../scripts/lc_terms.py) reads the same local index. It groups translations by version, original table and slot, so it works on an existing database without rebuilding. Results are JSON Lines. Each includes the source label and zero-based slot for use with `lc_text.py search`.

```sh
python3 scripts/lc_terms.py --game exe6 --kind pa --id 0x140
python3 scripts/lc_terms.py --game exe3 --kind ncp --id 1
python3 scripts/lc_terms.py --game exe5 --kind patch --id 111
python3 scripts/lc_terms.py --kind move --field command --game exe5
python3 scripts/lc_terms.py --game rr1 --kind card --label RR1_CHIPNAME_206
python3 scripts/lc_terms.py --kind character "星河"
python3 scripts/lc_terms.py --exact "Cannon" --field name
python3 scripts/lc_terms.py --game exe1 --kind chip --id 1 --related
```

Use `--related` with one name to list exact name matches in other titles or variants. The `matched_on` array shows which languages agree after trimming outer whitespace. These are candidates for terminology review. Shared spelling alone cannot show that two items have the same effect. Use `--label` to select one bank when a number is ambiguous.

| Group | How to interpret the number |
| --- | --- |
| EXE `chip`, `pa`, `extra` | Chip table ID, with 256 added for the second bank. PA ranges are 202–237, 272–303, 320–351 and 320–349 for EXE1, 2, 3 and 4–6 respectively. The tables include reserved and non-equippable entries. |
| EXE `move` | Selected EXE3, 5 and 6 attack entries from chip tables. EXE5 also has a separate command list at slots 100–123, marked `field=command`. |
| EXE `ncp`, `patch`, `effect` | Program number, modification card number or effect string slot respectively. An effect slot does not identify a card. Reader filenames give the numeric ID for `patch`, `bonus`, `gift` and `event`. Reader results are separate from the card title. |
| Star Force `card`, `special`, `subcard`, `ability`, `character`, `weapon`, `powerup`, `map` | Numeric suffix of the original key, local to that bank. Some character strings are name fragments. Keep separate banks, English files, names and descriptions apart even when their suffixes agree. For instance RR1_CHIPNAME_206 and RR1_CHIPNAME_ENG_206 have different Japanese values. |
| `battle`, `navi`, `item` | Original roster or item table slots. The battle tables can contain both enemies and allies. |

The table selection covers 24,877 source entries and 79,319 localized strings on the tested install. The original full-text search also covers dialogue and unclassified tables. When updating addresses, compare every selected table across both variants at the same slot and language. EXE3–6 paired tables matched in this build. The shared reader data is indexed once per title.

## Coverage and evidence

| Steam resources | Game filters | Nonblank rows in the tested install |
| --- | --- | ---: |
| Battle Network Vol. 1 | `exe1`, `exe2j` (alias `exe2`), `exe3`, `exe3b` | 181,407 |
| Battle Network Vol. 2 including the card reader | `exe4`, `exe4b`, `exe5`, `exe5k`, `exe6`, `exe6f` | 348,108 |
| Star Force and shared interface | `rr1`, `rr2`, `rr3`, `common` | 350,786 |

Rows count each version and language separately. Languages are `ja`, `en`, `zh-Hans` and `zh-Hant`. This covers message resources only. Text drawn into images, executables, mods and other non-message assets is outside the scan.

- **Battle Network** reads 40 MAP/MPAK pairs in 10 game ZIPs. Each map has a 12-byte header followed by little-endian address, offset and size triples. Keep the full address as the label. Each block begins with a little-endian 16-bit script offset table, with its first offset equal to the table byte length. A zero-size block has no scripts. The card reader adds 3,584 MSG members, keyed by filename and game. The reader files are shared within a title and indexed under its unsuffixed stem.
- **Decoding** uses TextPet command masks and glyph tables. For Vol. 2 Chinese ideographs the installed font's trailing UTF-16 table takes precedence. Six EXE5 Simplified Chinese mappings differed from the reference table. The search text retains button tokens, uses ⟨print…⟩ for dynamic values and ⟦XX⟧ for unknown bytes. 96 indexed rows had unknown bytes in the tested install. These flags measure parser coverage. A clean flag alone cannot establish translation quality or which script branch runs.
- **Star Force** reads 4,787 distinct MSG paths, including 29 replacements in patch 001. Patch 002 contained no replacements. The newest numbered patch wins per path. The source path, original message name, entry number, UUID and line endings are preserved. There is no slot-based join between the English and Japanese files.

The SQLite `corpus` view exposes `game, label, slot, lang, text, unresolved, package, member, raw, uuid`. `raw` holds the original EXE script bytes and `uuid` identifies a Star Force entry. `sources.sha256` covers the MAP followed by its MPAK, or the individual MSG payload. Keep all databases, dumps, plugins and game files outside this public repository.

## Rebuild from a local copy

Set `EXE_REVERSE_LOCAL_DIR` to the private data root if needed. Its default is `~/projects/exe-reverse`. The builder writes `private/lc/index.sqlite` there and replaces it only after both readers and integrity checks succeed. Run it again after Steam updates. It does not start or modify the games.

Use these checkouts under `private/lc`. Revisions below identify the tested reader inputs.

| Directory | Upstream | Revision |
| --- | --- | --- |
| `TextPet` | [Prof9/TextPet](https://github.com/Prof9/TextPet) for command definitions | `6c6d70561290b42d8261f6d76b03051d534c7032` |
| `HikariCalyx` | [HikariCalyx/TextPet](https://github.com/HikariCalyx/TextPet) for the expanded Chinese and other glyph tables | `d4af178c2761bbccfaca96233c775b300c14bfb2` |
| `REasy` | [REasy](https://github.com/seifhassine/REasy) for PAK and MSG reading | `51336e71740970d350af1a2827ce82d8bdfaf2da` |
| `REE.PAK.Tool` | [Ekey/REE.PAK.Tool](https://github.com/Ekey/REE.PAK.Tool) for the MMSFLC Steam path list | `d22c15314e84eecd31480acfe692092c48043ac0` |

The archive layout follows [RockmanEXEZone/MMBNLC-Scripts](https://github.com/RockmanEXEZone/MMBNLC-Scripts). No external executable is required for the EXE archives. The tested REasy checkout uses Python 3.15 lazy imports.

```sh
lc="${EXE_REVERSE_LOCAL_DIR:-$HOME/projects/exe-reverse}/private/lc"
uv venv --python 3.15 "$lc/.native"
uv pip install --python "$lc/.native/bin/python" numpy mmh3 zstandard PySide6-Essentials xxhash
PYTHONPATH="$lc/REasy" "$lc/.native/bin/python" scripts/lc_text.py build
```

The default Steam root is the Windows C drive's standard Steam library mounted in WSL. For other libraries append `--steam "/path/to/steamapps/common"` to the build command.
