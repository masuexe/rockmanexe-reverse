#!/usr/bin/env python3
"""Repo-wide knowledge-base verifier for rockmanexe-reverse.

Zero-dependency, ROM-independent checks:
  1. Every docs/*/symbols.tsv: 8-column schema, hex address format, non-empty
     required fields, no duplicate (addr, rom) entries, and valid note_ref paths.
  2. Every game directory under docs/ (excluding context/ and research/):
     has an INDEX.md, all relative links in INDEX.md and README.md resolve, and
     every .md file under the game directory is linked from its INDEX.md.
  3. Repo hygiene across git-tracked files: no forbidden binary/ROM extensions
     and no machine-specific local home paths.
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"

EXPECTED_SYMBOL_HEADER = [
    "addr",
    "rom",
    "kind",
    "name",
    "args_ret",
    "status",
    "note_ref",
    "summary",
]
VALID_STATUSES = {"verified", "inferred", "unverified", "tentative"}
NON_GAME_DOC_DIRS = {"context", "research"}

FORBIDDEN_EXTENSIONS = {
    ".gba",
    ".srl",
    ".nds",
    ".sav",
    ".jar",
    ".sp",
    ".jam",
    ".mld",
    ".exe",
    ".bin",
    ".pyc",
}
BINARY_SKIP_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf"}

# Split literals so this script does not trigger its own hygiene scan.
LOCAL_PATH_PATTERNS = [
    ("linux_home_path", re.compile(r"/" + r"home/[A-Za-z0-9._-]+/")),
    ("macos_users_path", re.compile(r"/" + r"Users/[A-Za-z0-9._-]+/")),
    ("windows_users_path", re.compile(r"[A-Za-z]:\\" + r"Users\\")),
]

MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def get_tracked_files() -> list[Path]:
    """Return tracked and non-ignored untracked files, falling back to a walk."""
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            stderr=subprocess.DEVNULL,
        )
        rels = [p for p in out.decode("utf-8", errors="surrogateescape").split("\0") if p]
        return [REPO_ROOT / r for r in rels]
    except (OSError, subprocess.CalledProcessError):
        return [
            p
            for p in REPO_ROOT.rglob("*")
            if p.is_file() and ".git" not in p.parts and "__pycache__" not in p.parts
        ]


def verify_symbols_tsv(path: Path) -> tuple[int, list[str]]:
    errors: list[str] = []
    rel = path.relative_to(REPO_ROOT)
    seen_addr: set[tuple[str, str]] = set()
    row_count = 0

    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f, delimiter="\t")
        header = next(reader, None)
        if header != EXPECTED_SYMBOL_HEADER:
            return 0, [f"{rel}: expected header {EXPECTED_SYMBOL_HEADER!r}, got {header!r}"]

        for line_no, cols in enumerate(reader, start=2):
            if not cols or all(not c.strip() for c in cols):
                continue
            if len(cols) != len(EXPECTED_SYMBOL_HEADER):
                errors.append(f"{rel}:{line_no}: expected 8 columns, got {len(cols)}")
                continue

            row_count += 1
            addr, rom, kind, name, _sig, status, note_ref, summary = cols

            if not re.fullmatch(r"0x[0-9A-Fa-f]{4,8}", addr.strip()):
                errors.append(f"{rel}:{line_no}: invalid hex addr {addr!r}")
            if not rom.strip():
                errors.append(f"{rel}:{line_no}: empty rom column")
            if not kind.strip():
                errors.append(f"{rel}:{line_no}: empty kind column")
            if not name.strip():
                errors.append(f"{rel}:{line_no}: empty symbol name")
            if status.strip() not in VALID_STATUSES:
                errors.append(f"{rel}:{line_no}: invalid status {status!r}")
            if not summary.strip():
                errors.append(f"{rel}:{line_no}: empty summary")

            key = (addr.strip().upper(), rom.strip())
            if key in seen_addr:
                errors.append(f"{rel}:{line_no}: duplicate (addr, rom) {key}")
            seen_addr.add(key)

            ref_raw = note_ref.strip()
            if ref_raw and ref_raw != "-":
                for token in re.split(r"[;,]\s*", ref_raw):
                    token_path = token.split("#", 1)[0].strip()
                    if token_path.startswith("docs/"):
                        if not (REPO_ROOT / token_path).exists():
                            errors.append(f"{rel}:{line_no}: missing note_ref {token_path!r}")

    return row_count, errors


def extract_relative_targets(md_path: Path) -> list[str]:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    targets: list[str] = []
    for raw in MD_LINK_RE.findall(text):
        target = raw.strip()
        if not target or target.startswith(("#", "http://", "https://", "mailto:")):
            continue
        # Strip optional title and anchor fragment.
        target = target.split()[0].split("#", 1)[0]
        if target:
            targets.append(target)
    return targets


def verify_markdown_links(md_path: Path) -> tuple[set[Path], list[str]]:
    errors: list[str] = []
    resolved: set[Path] = set()
    rel = md_path.relative_to(REPO_ROOT)

    for target in extract_relative_targets(md_path):
        dest = (md_path.parent / target).resolve()
        if not dest.exists():
            errors.append(f"{rel}: broken link {target!r}")
        else:
            resolved.add(dest)

    return resolved, errors


def verify_indexes() -> list[str]:
    errors: list[str] = []

    readme = REPO_ROOT / "README.md"
    if readme.is_file():
        _, readme_errs = verify_markdown_links(readme)
        errors.extend(readme_errs)
    else:
        errors.append("README.md: missing")

    game_dirs = sorted(
        d for d in DOCS_DIR.iterdir() if d.is_dir() and d.name not in NON_GAME_DOC_DIRS
    )
    for gdir in game_dirs:
        index_path = gdir / "INDEX.md"
        if not index_path.is_file():
            errors.append(f"{gdir.relative_to(REPO_ROOT)}: missing INDEX.md")
            continue

        linked, link_errs = verify_markdown_links(index_path)
        errors.extend(link_errs)

        all_md = {
            p.resolve()
            for p in gdir.rglob("*.md")
            if p.is_file() and p.resolve() != index_path.resolve()
        }
        for unlinked in sorted(all_md - linked):
            errors.append(
                f"{index_path.relative_to(REPO_ROOT)}: unlinked doc "
                f"{unlinked.relative_to(gdir).as_posix()!r}"
            )

    return errors


def verify_hygiene(tracked_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in tracked_files:
        if not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT)
        ext = path.suffix.lower()
        if ext in FORBIDDEN_EXTENSIONS:
            errors.append(f"{rel}: forbidden tracked binary/ROM extension {ext!r}")
            continue
        if ext in BINARY_SKIP_EXTENSIONS:
            continue

        text = path.read_text(encoding="utf-8", errors="replace")
        for line_no, line in enumerate(text.splitlines(), start=1):
            for label, pattern in LOCAL_PATH_PATTERNS:
                if pattern.search(line):
                    errors.append(f"{rel}:{line_no}: {label} leak detected")
    return errors


SECTION_RE = re.compile(r"^## (\d+)\.\s")


def verify_sections(tracked_files: list[Path]) -> list[str]:
    """A note numbers its sections from 1. A repeated number means a stale heading."""
    errors: list[str] = []
    for path in tracked_files:
        if path.suffix.lower() != ".md" or not path.is_file():
            continue
        rel = path.relative_to(REPO_ROOT)
        seen: dict[int, int] = {}
        order: list[int] = []
        for line_no, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            m = SECTION_RE.match(line)
            if not m:
                continue
            n = int(m.group(1))
            if n in seen:
                errors.append(f"{rel}:{line_no}: duplicate section number {n} (first at line {seen[n]})")
            else:
                seen[n] = line_no
                order.append(n)
        if order and order != list(range(order[0], order[0] + len(order))):
            errors.append(f"{rel}: section numbers are not contiguous in order: {order}")
    return errors


def main() -> int:
    all_errors: list[str] = []

    symbol_files = sorted(DOCS_DIR.glob("*/symbols.tsv"))
    total_symbols = 0
    for sym_path in symbol_files:
        count, errs = verify_symbols_tsv(sym_path)
        total_symbols += count
        all_errors.extend(errs)

    index_errs = verify_indexes()
    all_errors.extend(index_errs)

    tracked = get_tracked_files()
    hygiene_errs = verify_hygiene(tracked)
    all_errors.extend(hygiene_errs)

    all_errors.extend(verify_sections(tracked))

    if all_errors:
        print(f"[FAIL] {len(all_errors)} issue(s) found:", file=sys.stderr)
        for err in all_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"[OK] verify_kb: {len(symbol_files)} symbol tables ({total_symbols} rows), "
        f"all game INDEX.md & README.md links, and {len(tracked)} tracked files clean."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())