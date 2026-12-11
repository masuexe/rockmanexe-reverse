#!/usr/bin/env python3
"""EXE4.5 (BR4J) chips and Program Advances against EXE4 Red Sun: generate the tables of docs/exe45.

Reads the three ROMs rom_re resolves (`exe45`, `exe4:B4WJ` and `exe4:B4WE`) and writes, from the anchors
docs/exe45/rom-map.md verifies:

  docs/exe45/chip-table.md        every EXE4.5 chip record, named
  docs/exe45/program-advances.md  EXE4's recipe list and the two EXE4.5 holds
  docs/exe45/diff-vs-exe4.md      what differs, record by record

None of the three is edited by hand. What their prose says of the ROMs is asserted here first, so
regenerating fails when a ROM or an anchor no longer holds it.

  python3 scripts/exe45_tables.py            # write the three documents
  python3 scripts/exe45_tables.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
STRIDE = 0x2C
CODE_END = (0xE5, 0x00)
ICON_BYTES, PALETTE_BYTES, PICTURE_BYTES = 0x80, 0x20, 0x540

# Byte to glyph: a ROM's first text page in order, 0x00 up (the Japanese page runs to 0xE3, the US one to 0x6F).
JP_PAGE = (
    " 0123456789アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワ熱斗ヲンガギグゲゴ"
    "ザジズゼゾダヂヅデドバビブベボパピプペポァィゥェォッャュョヴABCDEFGHIJKLMNOPQRSTUVWXYZ*-×=:%?+空港ー!現実&、。.・;’\"~"
    "/()「」\ue009\ue00a\ue00b\ue00c_Ƶ周あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわ研究"
    "をんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ"
)
US_PAGE = (
    " 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ*abcdefghijklmnopqrstuvwxyz-×=:%?+÷※ー!&,。.・;\'\"~/()「」αβΩ\ue00c_\ue005"
    "Ƶ□○✕■⋯…#[]><★♥♦♣♠"
)

# What each ROM holds. `lists` are (address, recipes) of its Program Advance recipe lists.
ROMS = {
    "EXE4.5": dict(spec=("exe45", "BR4J"), table=0x0801AF0C, count=0x186, names=(0x08765190, 0x08765B18),
                   lists=((0x08021BC4, 37), (0x08021DB0, 34)), page=JP_PAGE),
    "EXE4": dict(spec=("exe4", "B4WJ"), table=0x0801972C, count=0x185, names=(0x08745E98, 0x08746830),
                 lists=((0x080211F0, 37),), page=JP_PAGE),
    "EXE4 US": dict(spec=("exe4", "B4WE"), table=0x080197EC, count=0x185, names=(0x087481D8, 0x08748C14),
                    lists=((0x080212B0, 37),), page=US_PAGE),
}

# (column, offset, size): a record's fields, its three pointers (+0x20, +0x24, +0x28) apart.
FIELDS = [
    ("codes", 0x00, 4), ("elem", 0x04, 1), ("rar", 0x05, 1), ("+0x06", 0x06, 1), ("fam", 0x07, 1),
    ("+0x08", 0x08, 1), ("flags", 0x09, 1), ("+0x0A", 0x0A, 1), ("act", 0x0B, 1), ("sub", 0x0C, 1),
    ("+0x0D", 0x0D, 1), ("+0x0E", 0x0E, 1), ("+0x0F", 0x0F, 1), ("+0x10", 0x10, 4), ("+0x14", 0x14, 1),
    ("+0x15", 0x15, 1), ("+0x16", 0x16, 1), ("+0x17", 0x17, 1), ("+0x18", 0x18, 2), ("dmg", 0x1A, 2),
    ("lib", 0x1C, 2), ("+0x1E", 0x1E, 1), ("+0x1F", 0x1F, 1),
]
POINTER_SIZES = (ICON_BYTES, PICTURE_BYTES, PALETTE_BYTES)
POINTER_NAMES = ("icon", "picture", "palette")


def fmt_codes(rec: bytes) -> str:
    out = ""
    for b in rec[0:4]:
        if b != 0xFF:
            out += "*" if b == 0x1A else chr(ord("A") + b)
    return out or "-"


def fmt_field(col: str, size: int, value: int) -> str:
    if col == "dmg":
        return f"{value} (var)" if value >= 1000 else str(value)
    if col == "lib":
        return str(value)
    return f"0x{value:0{2 * size}X}"


class Rom:
    def __init__(self, key: str):
        cfg = ROMS[key]
        self.key, self.cfg = key, cfg
        self.path = rom_re.resolve_rom(cfg["spec"][0], None, cfg["spec"][1])
        self.data = self.path.read_bytes()

    def record(self, i: int) -> bytes:
        off = self.cfg["table"] - BASE + STRIDE * i
        return self.data[off:off + STRIDE]

    def parses(self, i: int) -> bool:
        """Whether record i's three pointers lead, four-byte aligned, into the ROM or, as EXE4's card chips' do,
        into EWRAM. The pointer table that follows EXE4.5's table does not: its entries are not aligned."""
        rec = self.record(i)
        if len(rec) < STRIDE:
            return False
        return all(p % 4 == 0 and (BASE <= p < BASE + len(self.data) or 0x02000000 <= p < 0x02040000)
                   for p in struct.unpack_from("<III", rec, 0x20))

    def fields(self, i: int) -> dict:
        rec = self.record(i)
        out = {"codes": rec[0:4]}
        for col, off, size in FIELDS:
            out[col] = int.from_bytes(rec[off:off + size], "little")
        out["ptrs"] = struct.unpack_from("<III", rec, 0x20)
        return out

    def name_entries(self, page_no: int) -> int:
        """A name archive's entry count: its strings begin where its first offset points, 2 bytes an offset."""
        off = self.cfg["names"][page_no] - BASE
        first = struct.unpack_from("<H", self.data, off)[0]
        if first % 2 or first < 2:
            raise ValueError(f"{self.key}: no offset table at {self.cfg['names'][page_no]:#010x}")
        return first // 2

    def name(self, i: int) -> str:
        page_no = i >> 8
        base = self.cfg["names"][page_no] - BASE
        if (i & 0xFF) >= self.name_entries(page_no):
            return "(no entry)"
        off = struct.unpack_from("<H", self.data, base + 2 * (i & 0xFF))[0]
        if self.data[base + off] == 0xFF:
            return ""  # a text command, not text: EXE4's card chips take their names from the save's card data
        out = []
        for b in self.data[base + off: base + off + 64]:
            if b in CODE_END:
                break
            out.append(self.cfg["page"][b] if b < len(self.cfg["page"]) else f"{{{b:02X}}}")
        return "".join(out)

    def pointed(self, i: int, which: int) -> bytes:
        """What record i's pointer `which` leads to, or nothing when it leaves the ROM."""
        p = self.fields(i)["ptrs"][which]
        if not BASE <= p < BASE + len(self.data):
            return b""
        return self.data[p - BASE: p - BASE + POINTER_SIZES[which]]

    def recipe(self, at: int) -> tuple[int, int, int, tuple[int, ...]]:
        """(count, kind, result chip, its chips) of the recipe at `at`: a code run names its one chip, a sequence
        its `count` chips."""

        off = at - BASE
        n, kind = self.data[off], self.data[off + 1]
        result = struct.unpack_from("<H", self.data, off + 2)[0]
        width = 1 if kind == 0 else n
        return n, kind, result, struct.unpack_from(f"<{width}H", self.data, off + 4)

    def recipe_addresses(self, list_no: int) -> list[int]:
        addr, count = self.cfg["lists"][list_no]
        return [struct.unpack_from("<I", self.data, addr - BASE + 4 * k)[0] for k in range(count)]

    def recipes(self, list_no: int) -> list[tuple[int, int, int, tuple[int, ...]]]:
        return [self.recipe(at) for at in self.recipe_addresses(list_no)]


def check(roms: dict) -> list[str]:
    """Assert what the documents say; return a line for each that held."""
    f, e, u = roms["EXE4.5"], roms["EXE4"], roms["EXE4 US"]
    said = []
    for r in roms.values():
        assert len(r.cfg["page"]) in (0x70, 0xE4), f"{r.key}: its text page has {len(r.cfg['page'])} glyphs"
        assert r.parses(r.cfg["count"] - 1), f"{r.key}: its last record does not parse"
        assert not r.parses(r.cfg["count"]), f"{r.key}: a record follows the table"
    said.append("Each table ends where its anchor says: the record after the last does not parse in any of the three ROMs.")

    regional = {col: [i for i in range(e.cfg["count"]) if e.fields(i)[col] != u.fields(i)[col]]
                for col, _s, _z in FIELDS}
    differ = [col for col, ids in regional.items() if ids]
    assert set(differ) == {"+0x06", "+0x16", "+0x18"}, f"EXE4: its regions differ at {differ}"
    said.append(f"EXE4 Red Sun's Japanese and US tables read the same under the same ids but at "
                f"{', '.join(differ)} ({', '.join(str(len(regional[c])) for c in differ)} records).")

    coded = [i for i in range(f.cfg["count"]) if f.record(i)[0] != 0xFF]
    stray = [i for i in coded if f.record(i)[0:4] != b"\x00\xFF\xFF\xFF"]
    assert not stray, f"EXE4.5: records {[hex(i) for i in stray]} have a code that is not A alone"
    said.append(f"EXE4.5: each of the {len(coded)} records with a code has the one code A.")

    for r in (f, e):
        bad = [i for i in range(r.cfg["count"])
               if r.fields(i)["elem"] and r.fields(i)["fam"] not in (r.fields(i)["elem"] - 1, 14)]
        bad += [i for i in range(r.cfg["count"])
                if r.fields(i)["fam"] <= 3 and r.fields(i)["elem"] != r.fields(i)["fam"] + 1]
        assert not bad, f"{r.key}: element and family disagree at {[hex(i) for i in bad]}"
    said.append("In both ROMs a chip with an element has the family of it or the family program advance, and a chip "
                "of the fire, aqua, elec or wood family has that element.")

    for r in roms.values():
        got = [(r.fields(i)["dmg"], r.fields(i)["lib"]) for i in (1, 2, 3)]
        assert got == [(40, 1), (80, 2), (120, 3)], f"{r.key}: {got}"
    said.append("Cannon, Hi-Cannon and M-Cannon read 40, 80, 120 and 1, 2, 3 at +0x1A and +0x1C in all three ROMs.")

    for r in roms.values():
        odd = [i for i in range(r.cfg["count"]) if "{" in r.name(i) or r.name(i) == "(no entry)"]
        assert not odd, f"{r.key}: names not read at {[hex(i) for i in odd]}"
    said.append("Every record's name is read from its ROM's archive with its first text page alone.")

    assert f.recipes(0) == e.recipes(0), "EXE4.5's first recipe list is not EXE4's"
    kinds = {kind for _, kind, _, _ in f.recipes(1)}
    assert kinds == {1}, f"EXE4.5's second list holds recipes of kind {kinds}"
    said.append(f"EXE4.5's first recipe list is EXE4's {len(e.recipes(0))} recipes; its second holds "
                f"{len(f.recipes(1))}, each a sequence of named chips.")
    return said


def row(cells: list) -> str:
    """A table row. A name made of question marks (record 0x171's is the game's own) has them escaped: three in a
    row are this repository's mark of a stub, which that name is not."""
    out = []
    for c in cells:
        text = "" if c is None else str(c)
        out.append(text.replace("?", "\\?") if "?" * 3 in text else text)
    return "| " + " | ".join(out) + " |"


def write_chip_table(f: Rom, u: Rom, out: Path):
    head = ["id", "name", "EXE4 US name", "codes"] + [col for col, _, _ in FIELDS[1:]] + list(POINTER_NAMES)
    lines = [
        "# EXE4.5 (BR4J) chip inventory",
        "",
        "Generated from the EXE4.5 ROM by `scripts/exe45_tables.py`, its names read from the ROM's own chip-name",
        "archives. Do not edit by hand.",
        "",
        f"Record for chip `id` = `0x{f.cfg['table']:08X} + 0x{STRIDE:X}*id`; {f.cfg['count']} records, `0x000` to",
        f"`0x{f.cfg['count'] - 1:03X}`. The record is EXE4's, the same {STRIDE} bytes at the same offsets",
        "(docs/exe4/rom-map.md; docs/exe6/engine/chip-table.md reads the engine's fields of EXE6's table).",
        "What EXE4.5 changed is in diff-vs-exe4.md.",
        "",
        "Columns:",
        "",
        "- **codes** (+0x00..+0x03): A–Z = 0..25, `*` = 0x1A, 0xFF = empty slot (omitted); `-` = none. Each of the",
        "  records with a code has the one code `A`.",
        "- **elem** (+0x04): 0 Null, 1 Fire, 2 Aqua, 3 Elec, 4 Wood. A chip with an element has the family of it, or",
        "  the family program advance; a chip of the fire, aqua, elec or wood family has that element.",
        "- **rar** (+0x05), **+0x06**, **+0x08**: the bytes as they stand; what they mean is not verified here.",
        "- **fam** (+0x07): the chip family, as EXE4's rules read it (docs/exe4/rom-map.md: fire 0, aqua 1, elec 2,",
        "  wood 3, recovery 4, plus 5, sword 6, invisible 7, break 8, summon 9, wind 10, metal 11, null 12, program",
        "  advance 14, the souls' chips 15).",
        "- **flags** (+0x09): by its bits as EXE6's: 0x01 dimming chip, 0x02 has damage, 0x04 Navi chip, 0x08 standard",
        "  library, 0x10 variable-damage display, 0x40 library, 0x80 damage recomputed each frame.",
        "- **act** (+0x0B): the action; **sub** (+0x0C): its variant. **+0x10** is four bytes.",
        "- **dmg** (+0x1A), **lib** (+0x1C): the base damage and the library number; `var` marks 1000 and above, where",
        "  EXE6's table keeps a formula's index. **+0x18** is two bytes; **+0x1E** and **+0x1F** one each.",
        "- **icon**, **picture**, **palette** (+0x20, +0x24, +0x28): where the ROM keeps the icon, the picture and the",
        "  palette; `-` when the pointer does not lead into the ROM.",
        "- **EXE4 US name**: the US Red Sun ROM's name of the same id; empty where the archive holds no text (EXE4's",
        "  card chips `0x137` and `0x138` keep a text command there, and take their names from a save).",
        "",
        row(head),
        "|" + "---|" * len(head),
    ]
    for i in range(f.cfg["count"]):
        v = f.fields(i)
        cells = [f"`{i:03X}`", f.name(i), u.name(i) if i < u.cfg["count"] else "", fmt_codes(f.record(i))]
        cells += [fmt_field(col, size, v[col]) for col, _, size in FIELDS[1:]]
        cells += [f"`0x{p:08X}`" if f.pointed(i, k) else "-" for k, p in enumerate(v["ptrs"])]
        lines.append(row(cells))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_program_advances(f: Rom, e: Rom, out: Path):
    lines = [
        "# EXE4.5 (BR4J) and EXE4 (B4WJ) Program Advance recipes",
        "",
        "Generated by `scripts/exe45_tables.py`. Do not edit by hand. How the custom screen walks a list is in",
        "rom-map.md; the names are each ROM's own.",
        "",
        "A recipe is `count` (u8), `kind` (u8), the resulting chip (u16), then its chips (u16 each). `kind` 0 is a code",
        "run, `count` copies of one chip whose codes rise by one, and names that one chip. `kind` 1 is a sequence and",
        "names its `count` chips, to be met in that order whatever their codes. A list is a table of the recipes'",
        "addresses, in the order the screen tries them.",
        "EXE4.5 holds EXE4's list unchanged and a second one of its own. The screen's code run test (rom-map.md)",
        "wants each code one above the last; with the one code `A` on every EXE4.5 chip, no run of three can be met.",
        "",
    ]
    for owner, r in (("EXE4.5", f), ("EXE4", e)):
        for list_no, (addr, _) in enumerate(r.cfg["lists"], 1):
            recipes = r.recipes(list_no - 1)
            lines += [f"## {owner}: list {list_no} (`0x{addr:08X}`, {len(recipes)} recipes)", "",
                      "| # | recipe | count | kind | result | chips |", "|---|---|---|---|---|---|"]
            for k, (at, (n, kind, result, chips)) in enumerate(zip(r.recipe_addresses(list_no - 1), recipes)):
                if kind == 0:
                    parts = f"{n} x `{chips[0]:03X}` {r.name(chips[0])}"
                else:
                    parts = " + ".join(f"`{c:03X}` {r.name(c)}" for c in chips)
                lines.append(row([k, f"`0x{at:08X}`", n, kind, f"`{result:03X}` {r.name(result)}", parts]))
            lines.append("")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_diff(f: Rom, e: Rom, out: Path):
    shared = e.cfg["count"]
    changed = {col: [i for i in range(shared) if e.fields(i)[col] != f.fields(i)[col]] for col, _, _ in FIELDS}
    renamed = [i for i in range(shared) if e.name(i) != f.name(i)]
    graphics = {name: [i for i in range(shared) if e.pointed(i, k) != f.pointed(i, k)]
                for k, name in enumerate(POINTER_NAMES)}

    def count(k: int) -> str:
        return "1 change" if k == 1 else f"{k} changes"

    def versus(title: str, ids: list, render, none: str = "No shared record differs here.") -> None:
        if not ids:
            lines.extend([f"## {title}", "", none, ""])
            return
        lines.extend([f"## {title}", "", "| id | EXE4 name | EXE4 | EXE4.5 | EXE4.5 name |", "|---|---|---|---|---|"])
        lines.extend(row([f"`{i:03X}`", e.name(i), render(e, i), render(f, i), f.name(i)]) for i in ids)
        lines.append("")

    def value(col):
        size = {c: s for c, _, s in FIELDS}[col]
        return lambda r, i: fmt_codes(r.record(i)) if col == "codes" else fmt_field(col, size, r.fields(i)[col])

    # Section numbers follow the fields that have changes: 3 codes, 4 library numbers, 5 damage, then one per field.
    other = [col for col in ("elem", "rar", "+0x06", "fam", "+0x08", "flags", "+0x0A", "act", "sub", "+0x0D", "+0x0E",
                             "+0x0F", "+0x10", "+0x14", "+0x15", "+0x16", "+0x17", "+0x18", "+0x1E", "+0x1F")
             if changed[col]]
    added_no = 7 + len(other)

    lines = [
        "# EXE4.5 (BR4J) against EXE4 Red Sun (B4WJ): chips and Program Advances",
        "",
        "Generated by `scripts/exe45_tables.py`. Do not edit by hand. Both are the Japanese ROMs; EXE4's US table",
        "holds the same chips under the same ids (chip-table.md gives each id's US name). Field names are",
        "chip-table.md's.",
        "",
        "## 1. Tables",
        "",
        "| | EXE4 (`B4WJ`) | EXE4.5 (`BR4J`) |",
        "|---|---|---|",
        f"| chip table | `0x{e.cfg['table']:08X}` | `0x{f.cfg['table']:08X}` |",
        f"| records | {shared} (`0x000`..`0x{shared - 1:03X}`) | {f.cfg['count']} (`0x000`..`0x{f.cfg['count'] - 1:03X}`) |",
        f"| names, ids `0x000`..`0xFF` | `0x{e.cfg['names'][0]:08X}` | `0x{f.cfg['names'][0]:08X}` |",
        f"| names, ids `0x100` on | `0x{e.cfg['names'][1]:08X}` | `0x{f.cfg['names'][1]:08X}` |",
        f"| recipe list 1 | `0x{e.cfg['lists'][0][0]:08X}` | `0x{f.cfg['lists'][0][0]:08X}` |",
        f"| recipe list 2 | none | `0x{f.cfg['lists'][1][0]:08X}` |",
        "",
        f"Records `0x000`..`0x{shared - 1:03X}` are one chip each in both ROMs; EXE4.5 adds `0x{shared:03X}` (section {added_no}).",
        "",
        "## 2. How many of the shared records differ, by field",
        "",
        "| field | records that differ |",
        "|---|---|",
    ]
    lines.extend(row([col, len(ids)]) for col, ids in changed.items())
    lines.extend(row([f"{name} (the bytes its pointer leads to)", len(ids)]) for name, ids in graphics.items())
    lines += [row(["name", len(renamed)]), ""]

    n = 3
    versus(f"{n}. Codes: all {count(len(changed['codes']))}", changed["codes"], value("codes"))
    n += 1
    versus(f"{n}. Library numbers: all {count(len(changed['lib']))}", changed["lib"], value("lib"))
    n += 1
    versus(f"{n}. Damage", changed["dmg"], value("dmg"),
           "No shared record's damage differs between the two ROMs.")
    n += 1
    for col in other:
        versus(f"{n}. `{col}`: all {count(len(changed[col]))}", changed[col], value(col))
        n += 1
    versus(f"{n}. Names: all {count(len(renamed))}", renamed, lambda r, i: r.name(i))
    n += 1
    lines[-1:] = [
        f"## {n}. The record EXE4.5 adds: `0x{shared:03X}`",
        "",
        "| name | codes | " + " | ".join(col for col, _, _ in FIELDS[1:]) + " |",
        "|---|---|" + "---|" * (len(FIELDS) - 1),
    ]
    v = f.fields(shared)
    lines.append(row([f.name(shared), fmt_codes(f.record(shared))] + [fmt_field(c, s, v[c]) for c, _, s in FIELDS[1:]]))
    n += 1
    first, second = f.recipes(0), f.recipes(1)
    sequences = {(kind, result, chips) for _, kind, result, chips in first if kind == 1}
    runs = len([1 for _, kind, _, _ in first if kind == 0])
    own = len([1 for _, kind, result, chips in second if (kind, result, chips) in sequences])
    results = {result for _, kind, result, _ in first if kind == 1} | {r for _, _, r, _ in second}
    assert len(results) == 0x15D - 0x140 + 1, f"the two lists reach {len(results)} Program Advance chips"
    lines += [
        "",
        f"## {n}. Program Advances",
        "",
        f"EXE4.5's first list is EXE4's {len(first)} recipes, recipe for recipe: {len(sequences)} sequences and {runs}",
        f"code runs. Its second, `0x{f.cfg['lists'][1][0]:08X}`, holds {len(second)} sequences: the {own} that are",
        f"EXE4's own sequences and {len(second) - own} more. Together the sequences reach all {len(results)} Program",
        "Advance chips, `0x140` to `0x15D`. program-advances.md lists all three lists.",
        "",
    ]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return n


def main():
    p = argparse.ArgumentParser(description="Generate docs/exe45's chip, Program Advance and diff tables")
    p.add_argument("--out-dir", type=Path, default=rom_re.DOCS_DIR / "exe45")
    p.add_argument("--check", action="store_true", help="Run the assertions and print what held")
    args = p.parse_args()

    roms = {key: Rom(key) for key in ROMS}
    for line in check(roms):
        print("[OK]", line)
    if args.check:
        return 0

    f, e, u = roms["EXE4.5"], roms["EXE4"], roms["EXE4 US"]
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_chip_table(f, u, args.out_dir / "chip-table.md")
    write_program_advances(f, e, args.out_dir / "program-advances.md")
    write_diff(f, e, args.out_dir / "diff-vs-exe4.md")
    print(f"wrote chip-table.md, program-advances.md and diff-vs-exe4.md to {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
