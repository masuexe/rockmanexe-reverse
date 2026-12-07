#!/usr/bin/env python3
"""Verify EXE1 and OSS documentation, symbol schemas, 240-chip/diff coverage, links, and repo hygiene."""

import csv
import re
import struct
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import oss_re  # noqa: E402
import rom_re  # noqa: E402

EXPECTED_HEADER = ["addr", "rom", "kind", "name", "args_ret", "status", "note_ref", "summary"]
VALID_KINDS = {"fn", "table", "ram", "iwram", "data"}
ELEM_NAMES = {0: "Null", 1: "Elec", 2: "Fire", 3: "Aqua", 4: "Wood"}

HYGIENE_PATTERNS = [
    ("local_home_path", re.compile(r"/" + r"home/")),
    ("downstream_project", re.compile(r"\bsai" + r"to\b", re.IGNORECASE)),
    ("downstream_ext", re.compile(r"\.lu" + r"au\b", re.IGNORECASE)),
    ("p0_token", re.compile(r"\bP" + r"0\b")),
    ("p1_token", re.compile(r"\bP" + r"1\b")),
    ("tbd_token", re.compile(r"\bTB" + r"D\b")),
    ("todo_token", re.compile(r"\bTO" + r"DO\b")),
    ("triple_q", re.compile(r"\?\?\?")),
    ("stub_claim", re.compile(r"were not " + r"disassembled", re.IGNORECASE)),
    ("scratch_ref", re.compile(r"oss_decode_" + r"check\.py")),
    ("inferred_marker", re.compile(r"\(inferred " + r"base\)")),
    ("unknown_slash", re.compile(r"\bUnk" + r"nown/")),
]


def parse_range_cell(text: str) -> list[int]:
    """Expand IDs and a..b / a..=b ranges within a markdown cell or list."""
    out = []
    cleaned = text.replace("`", "")
    # Handle bracketed lists or ranges like 154..156
    for part in re.findall(r"\d+\.\.=?\d+|\d+", cleaned):
        if ".." in part:
            a, b = re.split(r"\.\.=?", part)
            ai, bi = int(a), int(b)
            if ai <= bi <= 255:
                out.extend(range(ai, bi + 1))
        else:
            out.append(int(part))
    return out


def verify_symbols_tsv(path: Path, valid_roms: set[str], arej_bytes: bytes | None = None, aree_bytes: bytes | None = None) -> list[str]:
    errors = []
    seen_addr = set()
    seen_name = {}
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader, None)
        if header != EXPECTED_HEADER:
            return [f"{path.relative_to(REPO_ROOT)}: invalid header {header!r}"]
        for line_no, cols in enumerate(reader, start=2):
            if not cols:
                continue
            if len(cols) != 8:
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: expected 8 columns, got {len(cols)}")
                continue
            addr, rom, kind, name, _sig, status, note_ref, _summary = cols
            if not re.fullmatch(r"0x[0-9A-Fa-f]{8}", addr):
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: bad hex addr {addr!r}")
            if rom not in valid_roms:
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: bad rom {rom!r}")
            if kind not in VALID_KINDS:
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: bad kind {kind!r}")
            if status != "verified":
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: status {status!r} != 'verified'")
            if not (REPO_ROOT / note_ref).is_file():
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: missing note_ref {note_ref!r}")
            key_a = (addr.upper(), rom)
            if key_a in seen_addr:
                errors.append(f"{path.relative_to(REPO_ROOT)}:{line_no}: duplicate (addr, rom) {key_a}")
            seen_addr.add(key_a)
            seen_name.setdefault((name, rom), []).append(addr)
            rows.append((line_no, cols))

    for (name, rom), addrs in sorted(seen_name.items()):
        if len(addrs) > 1:
            errors.append(f"{path.relative_to(REPO_ROOT)}: duplicate symbol name {(name, rom)} at {addrs}")

    if arej_bytes and aree_bytes:
        dim_us = {struct.unpack_from("<I", aree_bytes, (0x080063E0 & 0x01FFFFFF) + i * 4)[0] & ~1: i for i in range(52)}
        dim_jp = {struct.unpack_from("<I", arej_bytes, (0x080063D0 & 0x01FFFFFF) + i * 4)[0] & ~1: i for i in range(52)}
        for line_no, cols in rows:
            addr, rom, _kind, name = cols[0], cols[1], cols[2], cols[3]
            a = int(addr, 16) & ~1
            tbl = dim_us if rom == "AREE" else (dim_jp if rom == "AREJ" else None)
            if tbl and a in tbl:
                m = re.fullmatch(r"Dim([0-9A-Fa-f]{2})_[A-Za-z0-9_]+", name)
                if not m or int(m.group(1), 16) != tbl[a]:
                    errors.append(
                        f"{path.relative_to(REPO_ROOT)}:{line_no}: Dim handler name {name!r} does not match 2-digit hex index 0x{tbl[a]:02X}"
                    )

    if not errors:
        print(f"[OK] {path.relative_to(REPO_ROOT)}: {len(rows)} verified rows, 0 schema/duplicate/Dim collisions")
    return errors


def split_md_cells(line: str) -> list[str]:
    """Split a Markdown table row on unescaped pipes outside inline code spans."""
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith(r"\|"):
        s = s[:-1]
    cells, cur, in_code, i = [], [], False, 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("\\|")
            i += 2
            continue
        if ch == "`":
            in_code = not in_code
        elif ch == "|" and not in_code:
            cells.append("".join(cur).strip())
            cur = []
            i += 1
            continue
        cur.append(ch)
        i += 1
    cells.append("".join(cur).strip())
    return cells


def verify_exe1_chips_doc(chips_md: Path, arej_bytes: bytes) -> list[str]:
    errors = []
    txt = chips_md.read_text(encoding="utf-8")
    ct_off = 0x08007D3C & 0x01FFFFFF
    beta_off = 0x0808246C & 0x01FFFFFF

    rom_chips = {}
    for cid in range(240):
        b = arej_bytes[ct_off + cid * 0x1C : ct_off + (cid + 1) * 0x1C]
        rom_chips[cid] = {
            "codes": oss_re.fmt_chip_codes(b[0:5]),
            "elem": ELEM_NAMES.get(b[5], "?"),
            "fam": b[6] >> 2,
            "sub": b[7],
            "rar": b[8],
            "lib": b[9],
            "atk": struct.unpack_from("<H", b, 0x0C)[0],
            "unused": struct.unpack_from("<H", b, 0x0E)[0],
        }

    verified_ids = set()
    lines = txt.splitlines()
    for line_no, line in enumerate(lines, start=1):
        if not line.startswith("|"):
            continue
        cells = split_md_cells(line)
        if len(cells) < 5:
            continue
        c0 = cells[0].strip("`")
        c1 = cells[1].strip("`")
        elem_tok = lambda s: s.strip().split()[0].strip("`")
        num_tok = lambda s: s.strip().strip("`")

        # 1. Batch 3A Master Table (11 cols): | ID | EN | JP | Fam | Sub | Elem | Dmg | Codes | RAR | Lib | Handler |
        if c0.isdigit() and len(cells) == 11 and num_tok(cells[3]).isdigit() and elem_tok(cells[5]) in ELEM_NAMES.values():
            cid = int(c0)
            rc = rom_chips[cid]
            if int(num_tok(cells[3])) != rc["fam"] or int(num_tok(cells[4])) != rc["sub"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] fam/sub mismatch")
            if elem_tok(cells[5]) != rc["elem"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] elem mismatch: {cells[5]} vs {rc['elem']}")
            if int(num_tok(cells[6])) != rc["atk"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] atk mismatch: {cells[6]} vs {rc['atk']}")
            if num_tok(cells[7]) != rc["codes"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] codes mismatch: {cells[7]} vs {rc['codes']}")
            if int(num_tok(cells[8])) != rc["rar"] or int(num_tok(cells[9])) != rc["lib"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] rar/lib mismatch")
            verified_ids.add(cid)
            continue

        # 2. Batch 3B Defense/Support/Summon Table (6 cols):
        # Either "fam=<F> sub=<S>" (3.1..3.3) or "<sub> -> (<dim>, <dsub>); dim[...]" (3.4, fam=13)
        if c1.isdigit() and len(cells) == 6 and "/" in cells[2] and ("fam=" in cells[3] or "dim[" in cells[3]):
            cid = int(c1)
            rc = rom_chips[cid]
            parts = [p.strip() for p in cells[2].split("/")]
            if len(parts) == 3:
                codes_s = parts[0].strip("`").replace(",", "")
                el_s = parts[1].split()[0].strip("`")
                u0e = int(parts[2].strip("`"), 16)
                if codes_s != rc["codes"]:
                    errors.append(f"chips.md:{line_no} chip[{cid}] codes mismatch: {codes_s} vs {rc['codes']}")
                if el_s != rc["elem"]:
                    errors.append(f"chips.md:{line_no} chip[{cid}] elem mismatch: {el_s} vs {rc['elem']}")
                if u0e != rc["unused"]:
                    errors.append(f"chips.md:{line_no} chip[{cid}] +0x0E mismatch: 0x{u0e:04X} vs 0x{rc['unused']:04X}")
            mf = re.search(r"fam=(\d+)", cells[3])
            fam_val = int(mf.group(1)) if mf else 13
            if fam_val != rc["fam"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] fam mismatch: {fam_val} vs {rc['fam']}")
            ms = re.search(r"sub=(\d+)", cells[3]) or re.search(r"`(\d+)\s*->\s*\(", cells[3])
            if not ms or int(ms.group(1)) != rc["sub"]:
                errors.append(f"chips.md:{line_no} chip[{cid}] sub mismatch in {cells[3]!r} vs {rc['sub']}")
            verified_ids.add(cid)
            continue

        # 3. Batch 3C Navi Master Table (13 cols): | ID | Chip | Code | Elem | Atk | Rarity | Lib | Sub | ...
        if c0.isdigit() and len(cells) == 13 and elem_tok(cells[3]) in ELEM_NAMES.values() and num_tok(cells[4]).isdigit():
            cid = int(c0)
            rc = rom_chips[cid]
            if num_tok(cells[2]) != rc["codes"] or elem_tok(cells[3]) != rc["elem"] or int(num_tok(cells[4])) != rc["atk"]:
                errors.append(f"chips.md:{line_no} Navi[{cid}] master code/elem/atk mismatch")
            if int(num_tok(cells[5])) != rc["rar"] or int(num_tok(cells[6])) != rc["lib"] or int(num_tok(cells[7])) != rc["sub"]:
                errors.append(f"chips.md:{line_no} Navi[{cid}] master rar/lib/sub mismatch")
            verified_ids.add(cid)
            continue

        # 4. Batch 3C Per-Navi Table (8 cols): | Version | ID | Code | Elem | Atk | Dim | Sub | ...
        if c1.isdigit() and len(cells) == 8 and elem_tok(cells[3]) in ELEM_NAMES.values() and num_tok(cells[4]).isdigit():
            cid = int(c1)
            rc = rom_chips[cid]
            if num_tok(cells[2]) != rc["codes"] or elem_tok(cells[3]) != rc["elem"] or int(num_tok(cells[4])) != rc["atk"]:
                errors.append(f"chips.md:{line_no} Navi[{cid}] detail code/elem/atk mismatch")
            verified_ids.add(cid)
            continue

        # 5. Batch 3D Zeta/Omega PAs (8 cols): | ID | Name | Window | Base Chip (Dmg/Elem) | ...
        if c0.isdigit() and len(cells) == 8 and ("Zeta" in cells[2] or "Omega" in cells[2]):
            cid = int(c0)
            rc = rom_chips[cid]
            if rc["fam"] != 15 or rc["atk"] != 0:
                errors.append(f"chips.md:{line_no} PA[{cid}] expected fam=15 atk=0")
            mb = re.search(r"\(`(\d+)`,\s*(\d+)\s+(Null|Elec|Fire|Aqua|Wood)\)", cells[3])
            if not mb:
                errors.append(f"chips.md:{line_no} PA[{cid}] failed to parse base chip info {cells[3]!r}")
            else:
                bid, batk, bel = int(mb.group(1)), int(mb.group(2)), mb.group(3)
                if batk != rom_chips[bid]["atk"] or bel != rom_chips[bid]["elem"]:
                    errors.append(f"chips.md:{line_no} PA[{cid}] base chip[{bid}] mismatch: ({batk},{bel}) vs ({rom_chips[bid]['atk']},{rom_chips[bid]['elem']})")
            verified_ids.add(cid)
            continue

        # 6. Batch 3D Beta/Sigma PAs (7 cols): | ID | Name | Queue Count | Tier Damages | ...
        if c0.isdigit() and len(cells) == 7 and "uses:" in cells[2]:
            cid = int(c0)
            rc = rom_chips[cid]
            if rc["fam"] != 20 or rc["atk"] != 0:
                errors.append(f"chips.md:{line_no} PA[{cid}] expected fam=20 atk=0")
            q_bytes = arej_bytes[beta_off + rc["sub"] * 10 : beta_off + (rc["sub"] + 1) * 10]
            unique_q = []
            for qb in q_bytes:
                if qb == 0xFF:
                    break
                if qb not in unique_q:
                    unique_q.append(qb)
            expected_atks = [rom_chips[qb]["atk"] for qb in unique_q]
            m_dmgs = [int(x) for x in re.findall(r"\d+", cells[3])]
            if m_dmgs != expected_atks:
                errors.append(f"chips.md:{line_no} PA[{cid}] tier damages {m_dmgs} != ROM queue chip ATKs {expected_atks}")
            verified_ids.add(cid)
            continue

        # 7. Batch 3D PwrCanon & Dimming PAs (7 cols): | ID | Name | fam/sub | Atk | ...
        if c0.isdigit() and len(cells) == 7 and "fam=" in cells[2]:
            cid = int(c0)
            rc = rom_chips[cid]
            mf = re.search(r"fam=(\d+),\s*sub=(\d+)", cells[2])
            if not mf or int(mf.group(1)) != rc["fam"] or int(mf.group(2)) != rc["sub"]:
                errors.append(f"chips.md:{line_no} PA[{cid}] fam/sub mismatch")
            if int(num_tok(cells[3])) != rc["atk"]:
                errors.append(f"chips.md:{line_no} PA[{cid}] atk mismatch: {cells[3]} vs {rc['atk']}")
            verified_ids.add(cid)
            continue

        # 8. Batch 3D Unused XX slots (12 cols): | ID | Hex | Name | codes | elem | fam/sub | rar/lib | atk | unused | ...
        if c0.isdigit() and len(cells) == 12 and elem_tok(cells[4]) in ELEM_NAMES.values():
            cid = int(c0)
            rc = rom_chips[cid]
            if num_tok(cells[3]) != rc["codes"] or elem_tok(cells[4]) != rc["elem"]:
                errors.append(f"chips.md:{line_no} XX[{cid}] codes/elem mismatch")
            if int(num_tok(cells[7])) != rc["atk"]:
                errors.append(f"chips.md:{line_no} XX[{cid}] atk mismatch: {cells[7]} vs {rc['atk']}")
            verified_ids.add(cid)
            continue

    missing = sorted(set(range(240)) - verified_ids)
    if missing:
        errors.append(f"docs/exe1/chips.md failed full cross-check on {len(missing)} IDs: {missing[:20]}")
    if not errors:
        print(f"[OK] docs/exe1/chips.md: 240/240 distinct ChipTable IDs parsed and cross-checked against AREJ ROM")
    return errors


def verify_oss_diff_doc(diff_md: Path, arej_bytes: bytes, oss: oss_re.OssRom) -> list[str]:
    errors = []
    txt = diff_md.read_text(encoding="utf-8")
    diff = oss_re.compute_diff_exe1(arej_bytes, oss)

    def section_text(start_pat: str, end_pat: str) -> str:
        m = re.search(start_pat + r"([\s\S]*?)(?:" + end_pat + r"|\Z)", txt)
        return m.group(1) if m else ""

    # 1. Section A: All 54 Code Changes
    sec_a = section_text(r"### A\. All `54` Code Changes", r"### B\.")
    code_doc_ids = set()
    for line in sec_a.splitlines():
        if line.startswith("|") and not line.startswith("| ID") and not line.startswith("| :---"):
            c0 = line.strip().strip("|").split("|")[0]
            code_doc_ids.update(parse_range_cell(c0))
    exp_codes = {d["id"] for d in diff["chip_diffs"] if "codes" in d["changed"]}
    if code_doc_ids != exp_codes:
        errors.append(f"diff-vs-exe1.md Code diff set mismatch: missing={sorted(exp_codes - code_doc_ids)}, extra={sorted(code_doc_ids - exp_codes)}")

    # 2. Section B: All 47 ATK Changes
    sec_b = section_text(r"### B\. All `47` ATK Changes", r"### C\.")
    atk_doc_ids = set()
    for line in sec_b.splitlines():
        if line.startswith("|") and not line.startswith("| ID") and not line.startswith("| :---"):
            c0 = line.strip().strip("|").split("|")[0]
            atk_doc_ids.update(parse_range_cell(c0))
    exp_atks = {d["id"] for d in diff["chip_diffs"] if "atk" in d["changed"]}
    if atk_doc_ids != exp_atks:
        errors.append(f"diff-vs-exe1.md ATK diff set mismatch: missing={sorted(exp_atks - atk_doc_ids)}, extra={sorted(atk_doc_ids - exp_atks)}")

    # 3. Section C: Rarity, Library, Repurposed & fam=13 Consolidation
    sec_c = section_text(r"### C\. All `14` Rarity Changes", r"### D\.")
    c_lines = sec_c.splitlines()
    rar_line = next((l for l in c_lines if l.startswith("- **Rarity")), "")
    lib_line = next((l for l in c_lines if l.startswith("- **Library")), "")
    rar_body = rar_line.split(":", 1)[1] if ":" in rar_line else ""
    lib_body = lib_line.split(":", 1)[1] if ":" in lib_line else ""
    rar_doc_ids = {x for tok in re.findall(r"`(\d+(?:\.\.\d+)?)\s+[A-Za-z][^`]*`", rar_body) for x in parse_range_cell(tok.split()[0])}
    lib_doc_ids = {x for tok in re.findall(r"`(\d+(?:\.\.\d+)?)\s+[A-Za-z][^`]*`", lib_body) for x in parse_range_cell(tok.split()[0])}
    exp_rar = {d["id"] for d in diff["chip_diffs"] if "rarity" in d["changed"]}
    exp_lib = {d["id"] for d in diff["chip_diffs"] if "library_num" in d["changed"]}
    if rar_doc_ids != exp_rar:
        errors.append(f"diff-vs-exe1.md Rarity diff set mismatch: {sorted(exp_rar - rar_doc_ids)} / {sorted(rar_doc_ids - exp_rar)}")
    if lib_doc_ids != exp_lib:
        errors.append(f"diff-vs-exe1.md Library diff set mismatch: {sorted(exp_lib - lib_doc_ids)} / {sorted(lib_doc_ids - exp_lib)}")

    fam_doc_ids = set()
    for l in c_lines:
        if "->" in l and ("fam" in l or "Sub" in l or re.match(r"^\s*-\s*`\d+", l)):
            for tok in re.findall(r"^\s*-\s*`([^`]+)`", l):
                fam_doc_ids.update(parse_range_cell(tok))
            # Also handle second chip on same line e.g. `147` (`Barrier`...)
            for tok in re.findall(r",\s*`(\d+)`\s*\(", l):
                fam_doc_ids.add(int(tok))
    exp_fam = {d["id"] for d in diff["chip_diffs"] if "family" in d["changed"]}
    if fam_doc_ids != exp_fam:
        errors.append(f"diff-vs-exe1.md Family diff set mismatch: missing={sorted(exp_fam - fam_doc_ids)}, extra={sorted(fam_doc_ids - exp_fam)}")

    # 4. Section D: All 43 lock_on_cat Chips
    sec_d = section_text(r"### D\. All `43` `lock_on_cat`", r"## 3\.")
    lock_doc_ids = set()
    for line in sec_d.splitlines():
        if line.startswith("| `Cat"):
            c2 = line.strip().strip("|").split("|")[2]
            for tok in re.findall(r"`(\d+(?:\.\.\d+)?)`", c2):
                lock_doc_ids.update(parse_range_cell(tok))
    exp_lock = {x["id"] for x in diff["lock_on_chips"]}
    if lock_doc_ids != exp_lock:
        errors.append(f"diff-vs-exe1.md lock_on_cat set mismatch: missing={sorted(exp_lock - lock_doc_ids)}, extra={sorted(lock_doc_ids - exp_lock)}")

    # 5. PA Diff counts and changed/added IDs
    sec_pa = section_text(r"## 3\. Programmatic `ProgramAdvanceTable` Diff", r"## 4\.")
    pa_doc_ids = set()
    for tok in re.findall(r"`(\d+(?:\.\.\d+)?)`", sec_pa):
        for val in parse_range_cell(tok):
            if 200 <= val <= 239:
                pa_doc_ids.add(val)
    exp_pa = {item["pa_id"] for n in ("3", "4", "5") for item in diff["pa_diff"][n]["removed"] + diff["pa_diff"][n]["added"]}
    if not exp_pa.issubset(pa_doc_ids):
        errors.append(f"diff-vs-exe1.md missing PA diff IDs: {sorted(exp_pa - pa_doc_ids)}")
    for hdr, a, b in [("`PA3`", 41, 42), ("`PA4`", 7, 93), ("`PA5`", 34, 34)]:
        if f"| {hdr}" not in sec_pa or f"| `{a}` | `{b}` |" not in sec_pa:
            errors.append(f"diff-vs-exe1.md missing PA summary count row {hdr}: {a} -> {b}")

    if not errors:
        print(
            f"[OK] docs/oss/diff-vs-exe1.md: exact table coverage for codes={len(exp_codes)}, "
            f"atk={len(exp_atks)}, fam={len(exp_fam)}, lock_on={len(exp_lock)}, rar={len(exp_rar)}, "
            f"lib={len(exp_lib)}, PA_diff_ids={len(exp_pa)}"
        )
    return errors


def verify_markdown_links() -> list[str]:
    errors = []
    for doc in [REPO_ROOT / "README.md", REPO_ROOT / "docs" / "exe1" / "INDEX.md", REPO_ROOT / "docs" / "oss" / "INDEX.md"]:
        txt = doc.read_text(encoding="utf-8")
        for m in re.finditer(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]+)?\)", txt):
            target = m.group(1)
            if target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = (doc.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"Broken link in {doc.relative_to(REPO_ROOT)}: {target!r}")
    if not errors:
        print("[OK] Markdown relative links verified across README.md, docs/exe1/INDEX.md, docs/oss/INDEX.md")
    return errors


def verify_hygiene() -> list[str]:
    errors = []
    targets = [
        *sorted((REPO_ROOT / "docs" / "exe1").rglob("*")),
        *sorted((REPO_ROOT / "docs" / "oss").rglob("*")),
        REPO_ROOT / "scripts" / "rom_re.py",
        REPO_ROOT / "scripts" / "exe1_dump.py",
        REPO_ROOT / "scripts" / "oss_re.py",
        REPO_ROOT / "scripts" / "verify_exe1_oss_docs.py",
        REPO_ROOT / "README.md",
    ]
    checked = 0
    for p in targets:
        if not p.is_file():
            continue
        checked += 1
        txt = p.read_text(encoding="utf-8", errors="replace")
        for pat_name, rx in HYGIENE_PATTERNS:
            for m in rx.finditer(txt):
                line_no = txt.count("\n", 0, m.start()) + 1
                errors.append(f"Hygiene {pat_name} in {p.relative_to(REPO_ROOT)}:{line_no}: {m.group(0)!r}")

    git_out = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
        text=True,
    )
    for rel in git_out.splitlines():
        if Path(rel).suffix.lower() in {".gba", ".nds", ".sav", ".srl", ".jar", ".sp", ".jam", ".mld"}:
            errors.append(f"Forbidden binary inside repo tree: {rel}")

    if not errors:
        print(f"[OK] Public-repo hygiene: {checked} files scanned, 0 leaks/stubs/binaries")
    return errors


def main() -> int:
    arej_path = rom_re.resolve_rom("exe1", None, "AREJ")
    aree_path = rom_re.resolve_rom("exe1", None, "AREE")
    oss_path = oss_re.resolve_oss_rom(None)
    arej_bytes = arej_path.read_bytes()
    aree_bytes = aree_path.read_bytes()
    oss = oss_re.OssRom(oss_path)

    errors = []
    errors.extend(verify_symbols_tsv(REPO_ROOT / "docs" / "exe1" / "symbols.tsv", {"AREE", "AREJ", "ALL"}, arej_bytes, aree_bytes))
    errors.extend(verify_symbols_tsv(REPO_ROOT / "docs" / "oss" / "symbols.tsv", {"B6XJ", "ALL"}))
    errors.extend(verify_exe1_chips_doc(REPO_ROOT / "docs" / "exe1" / "chips.md", arej_bytes))
    errors.extend(verify_oss_diff_doc(REPO_ROOT / "docs" / "oss" / "diff-vs-exe1.md", arej_bytes, oss))
    errors.extend(verify_markdown_links())
    errors.extend(verify_hygiene())

    if errors:
        print("\nFAILURES:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        return 1
    print("\nALL EXE1 + OSS VERIFICATION CHECKS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
