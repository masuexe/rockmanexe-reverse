# rockmanexe-reverse

Shared clean-room ROM reverse-engineering knowledge base, verified symbol tables, and disassembly tooling for **Mega Man Battle Network / Rockman EXE (EXE1–EXE6, EXE4.5, EXE5DS, Battle Chip GP, OSS)**, **DoJa Mobile (PoN / LoN)**, and **Mega Man Star Force**.

> **Important**: This repository is public and contains **only** clean-room documentation, symbol tables, address maps, and analysis scripts. **Never commit ROM images (`*.gba`, `*.srl`, `*.nds`, `*.dat`), DoJa mobile packages (`*.jar`, `*.sp`, `*.jam`, `*.mld`), saves (`*.sav`), or copyrighted game assets.**

See [REPORT.md](REPORT.md) for the short overall report on the EXE4.5 and EXEGP work.

---

## Legacy Collection differences

[Compare GBA and Steam builds](docs/research/lc-diff.md) with `python3 scripts/lc_diff.py stats`, `python3 scripts/lc_diff.py lookup exe2 BattleModeMain` or `python3 scripts/lc_diff.py search exe6 Tornado`. Use `roms --check` to validate local Steam images. A ROM fingerprint only describes the packaged image.

## Legacy Collection text

For official EXE and Star Force terminology, [search the local multilingual message index](docs/research/lc-text.md) with `python3 scripts/lc_text.py search "term"`. For categorized names and IDs, use `python3 scripts/lc_terms.py --game exe1 --kind chip --id 1`. For [gallery images and printed IDs](docs/research/lc-gallery.md), run `python3 scripts/lc_gallery.py --game exe4 --number 021`. Keep the corpus and exported images in the private data directory.

## Directory Layout

| Path | Contents |
| :--- | :--- |
| `docs/exe1/` | EXE1 (`AREE`/`AREJ`) — [INDEX](docs/exe1/INDEX.md), [symbols.tsv](docs/exe1/symbols.tsv), [rom-map.md](docs/exe1/rom-map.md), [extract-map.md](docs/exe1/extract-map.md), [chips.md](docs/exe1/chips.md), `notes/` |
| `docs/exe2/` | EXE2 (`AE2E`/`AE2J`) — [INDEX](docs/exe2/INDEX.md), [symbols.tsv](docs/exe2/symbols.tsv), [rom-map.md](docs/exe2/rom-map.md), [extract-map.md](docs/exe2/extract-map.md), `notes/` |
| `docs/exe3/` | EXE3 (`A6BE`/`A3XE`/`A6BJ`/`A3XJ`) — [INDEX](docs/exe3/INDEX.md), [symbols.tsv](docs/exe3/symbols.tsv), [rom-map.md](docs/exe3/rom-map.md), [extract-map.md](docs/exe3/extract-map.md), [chips.md](docs/exe3/chips.md), `notes/` |
| `docs/exe4/` | EXE4 (`B4WE`/`B4BE`/`B4WJ`/`B4BJ`) — [INDEX](docs/exe4/INDEX.md), [symbols.tsv](docs/exe4/symbols.tsv), [rom-map.md](docs/exe4/rom-map.md), [against-exe3.md](docs/exe4/against-exe3.md), [navis.md](docs/exe4/navis.md), [regions.md](docs/exe4/regions.md), `notes/` |
| `docs/exe45/` | EXE4.5 (`BR4J`) — [INDEX](docs/exe45/INDEX.md), [OVERVIEW](docs/exe45/OVERVIEW.md), [symbols.tsv](docs/exe45/symbols.tsv), [rom-map.md](docs/exe45/rom-map.md), [chip-table.md](docs/exe45/chip-table.md), [program-advances.md](docs/exe45/program-advances.md), [diff-vs-exe4.md](docs/exe45/diff-vs-exe4.md), [navis.md](docs/exe45/navis.md), `notes/` |
| `docs/exe5/` | EXE5 (`BRBE`/`BRKE`/`BRBJ`/`BRKJ`) & EXE5DS — [INDEX](docs/exe5/INDEX.md), [symbols.tsv](docs/exe5/symbols.tsv), [rom-map.md](docs/exe5/rom-map.md), [regions.md](docs/exe5/regions.md), [ds-map.md](docs/exe5/ds-map.md), `notes/` |
| `docs/exe6/` | EXE6 (`BR6E`/`BR5E`/`BR6J`/`BR5J`) — [INDEX](docs/exe6/INDEX.md), [symbols.tsv](docs/exe6/symbols.tsv), & full 21-document `engine/` ROM specification |
| `docs/exegp/` | Battle Chip GP (`A89J`) — [INDEX](docs/exegp/INDEX.md), [OVERVIEW](docs/exegp/OVERVIEW.md), [symbols.tsv](docs/exegp/symbols.tsv), [rom-map.md](docs/exegp/rom-map.md), [regions.md](docs/exegp/regions.md), [chips.md](docs/exegp/chips.md), [extract-map.md](docs/exegp/extract-map.md), `notes/` |
| `docs/exen1b/` | Rockman EXE N1 Battle (WSC) — [INDEX](docs/exen1b/INDEX.md), [sound-driver.md](docs/exen1b/sound-driver.md) |
| `docs/exetm/` | Rockman EXE Transmission (`GREJ08`/`GREE08`, GameCube) — [INDEX](docs/exetm/INDEX.md), [audio.md](docs/exetm/audio.md) |
| `docs/exews/` | Rockman EXE WS (WSC) — [INDEX](docs/exews/INDEX.md), [sound-driver.md](docs/exews/sound-driver.md) |
| `docs/mobile/` | DoJa Mobile (*Phantom of Network* / *Legend of Network*) — [INDEX](docs/mobile/INDEX.md), [formats-and-protocol.md](docs/mobile/formats-and-protocol.md), [pon-vs-lon-bytecode.md](docs/mobile/pon-vs-lon-bytecode.md), `surveys/`, `symbols/` |
| `docs/oss/` | Operate Shooting Star (`B6XJ`) — [INDEX](docs/oss/INDEX.md), [symbols.tsv](docs/oss/symbols.tsv), [rom-map.md](docs/oss/rom-map.md), [extract-map.md](docs/oss/extract-map.md), [diff-vs-exe1.md](docs/oss/diff-vs-exe1.md) |
| `docs/starforce/` | Mega Man Star Force 1–3 (NDS) — [INDEX](docs/starforce/INDEX.md), [cards.md](docs/starforce/cards.md) |
| `docs/context/` | ROM manifest, baseline audit, and `exe6f` (`BR6J`) matched battle function ranges |
| `docs/research/` | Focused research reports (`exe6f` input/buster, Star Force 2/3 custom gauge, [engine lineage](docs/research/engine-lineage.md) of the GBA ROMs) |
| `scripts/` | Reusable analysis tooling: **`scripts/rom_re.py`** (GBA Thumb-1/ARM32 disassembler & KB CLI), **`scripts/verify_kb.py`** (repo-wide symbol schema, index coverage, link & hygiene verifier), **`scripts/exe1_dump.py`** (EXE1 dual-ROM verification & dumper), **`scripts/oss_re.py`** (OSS NDS overlay/container/SDAT & `diff-exe1` helper), **`scripts/verify_exe1_oss_docs.py`** (EXE1/OSS symbol, coverage & repo hygiene verifier), **`scripts/mobile/survey_doja.py`** (DoJa `.jar`/`.sp`/`.jam` surveyor), **`scripts/cross_rom_blocks.py`** (byte-identical block map between two GBA ROMs), **`scripts/engine_lineage.py`** (sampled run fingerprint across ROMs), **`scripts/cross_rom_funcs.py`** (a Thumb function's place in another GBA ROM, by its instructions), **`scripts/exe45_tables.py`** (EXE4.5 chip, Program Advance and diff tables, with their assertions), **`scripts/exe45_navis.py`** (EXE4.5 navi and command tables, with their assertions), **`scripts/exe45_folder.py`** (EXE4.5 folder rules and the operated chip confirm, with their assertions) |

---

## Agent / Researcher Workflow (Read First, Record After)

1. **Lookup existing knowledge BEFORE disassembling**:
   ```bash
   python3 scripts/rom_re.py lookup exe3 0x0804735E
   python3 scripts/rom_re.py lookup exe3 BugStyle
   ```
2. **Disassemble with automatic symbol & literal-pool annotation** (only when not already verified):
   ```bash
   python3 scripts/rom_re.py disasm exe3 0x08007558 --count 50
   python3 scripts/oss_re.py diff-exe1
   ```
   The tools automatically resolve GBA/NDS ROM files from `$EXE_REVERSE_LOCAL_DIR/roms`, `~/projects/gba/roms`, `~/projects/nds/roms`, or `--rom <path>`, annotating `bl`/`blx` targets and PC-relative literal pool entries directly from `docs/<game>/symbols.tsv`. Run `python3 scripts/verify_kb.py` after updating any knowledge-base docs or symbol tables (and `python3 scripts/verify_exe1_oss_docs.py` for EXE1/OSS ROM-backed checks).
3. **Persist new verified findings back to this repo**:
   ```bash
   python3 scripts/rom_re.py add-symbol exe3 0x080XXXXX A6BE MyFuncName \
     --kind fn --sig "r5=obj" --status verified \
     --note "docs/exe3/notes/my-topic.md" \
     --summary "Short verified description"
   ```
   Write multi-paragraph mechanics, frame timings, or struct layouts to `docs/<game>/notes/<topic>.md`, then commit and push to `origin/main`.