# rockmanexe-reverse

Shared clean-room ROM reverse-engineering knowledge base, verified symbol tables, and disassembly tooling for **Mega Man Battle Network / Rockman EXE (EXE1–EXE6, EXE5DS)**, **DoJa Mobile (PoN / LoN)**, and **Mega Man Star Force**.

> **Important**: This repository is public and contains **only** clean-room documentation, symbol tables, address maps, and analysis scripts. **Never commit ROM images (`*.gba`, `*.srl`, `*.nds`, `*.dat`), DoJa mobile packages (`*.jar`, `*.sp`, `*.jam`, `*.mld`), saves (`*.sav`), or copyrighted game assets.**

---

## Directory Layout

| Path | Contents |
| :--- | :--- |
| `docs/exe3/` | EXE3 (`A6BE`/`A3XE`/`A6BJ`/`A3XJ`) — [INDEX](docs/exe3/INDEX.md), [symbols.tsv](docs/exe3/symbols.tsv), [rom-map.md](docs/exe3/rom-map.md), [extract-map.md](docs/exe3/extract-map.md), [chip-audit.md](docs/exe3/chip-audit.md), `notes/` |
| `docs/exe4/` | EXE4 (`B4WE`/`B4BE`/`B4WJ`/`B4BJ`) — [rom-map.md](docs/exe4/rom-map.md), [against-exe3.md](docs/exe4/against-exe3.md), [navis.md](docs/exe4/navis.md), [regions.md](docs/exe4/regions.md) |
| `docs/exe5/` | EXE5 (`BRBE`/`BRKE`/`BRBJ`/`BRKJ`) & EXE5DS — [rom-map.md](docs/exe5/rom-map.md), [regions.md](docs/exe5/regions.md), [ds-map.md](docs/exe5/ds-map.md) |
| `docs/exe6/` | EXE6 (`BR6E`/`BR5E`/`BR6J`/`BR5J`) — [INDEX](docs/exe6/INDEX.md) & full 21-document `engine/` ROM specification |
| `docs/mobile/` | DoJa Mobile (*Phantom of Network* / *Legend of Network*) — [INDEX](docs/mobile/INDEX.md), [formats-and-protocol.md](docs/mobile/formats-and-protocol.md), [pon-vs-lon-bytecode.md](docs/mobile/pon-vs-lon-bytecode.md), `surveys/`, `symbols/` |
| `docs/common/` | Cross-game formats: [asset-formats.md](docs/common/asset-formats.md), [extraction-recipes.md](docs/common/extraction-recipes.md), [navicust.md](docs/common/navicust.md), [patch-cards.md](docs/common/patch-cards.md), [text-rendering.md](docs/common/text-rendering.md), [custom-screen-actions.md](docs/common/custom-screen-actions.md), [versions.md](docs/common/versions.md) |
| `docs/context/` | ROM manifest, baseline audit, and `exe6f` (`BR6J`) matched battle function ranges |
| `docs/research/` | Focused research reports (`exe6f` input/buster, Star Force 2/3 custom gauge) |
| `scripts/` | Reusable analysis tooling: **`scripts/rom_re.py`** (GBA Thumb-1 disassembler & KB CLI), **`scripts/mobile/survey_doja.py`** (DoJa `.jar`/`.sp`/`.jam` surveyor) |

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
   ```
   The tool automatically resolves ROM files from `$EXE_REVERSE_LOCAL_DIR/roms`, `~/projects/gba/roms`, or `--rom <path>`, annotating `bl` targets and PC-relative literal pool entries directly from `docs/<game>/symbols.tsv`.
3. **Persist new verified findings back to this repo**:
   ```bash
   python3 scripts/rom_re.py add-symbol exe3 0x080XXXXX A6BE MyFuncName \
     --kind fn --sig "r5=obj" --status verified \
     --note "docs/exe3/notes/my-topic.md" \
     --summary "Short verified description"
   ```
   Write multi-paragraph mechanics, frame timings, or struct layouts to `docs/<game>/notes/<topic>.md`, then commit and push to `origin/main`.
