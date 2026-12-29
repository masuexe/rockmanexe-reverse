#!/usr/bin/env python3
"""Private Star Force NDS fan translation lookup. See docs/research/sf-cn.md."""

import argparse
import csv
import hashlib
import itertools
import json
import os
import re
import sqlite3
import struct
import tempfile
import unicodedata
from collections import defaultdict
from contextlib import closing
from functools import cache
from pathlib import Path
from zipfile import ZipFile

from lc_terms import terms
from lc_text import ROOT

LOCAL = ROOT / "sf-cn"
PLUGINS = ROOT / "TextPet/TextPet/plugins"
VERSIONS = {1: ("dragon", "leo", "pegasus"), 2: ("dinosaur", "shinobi")}
# ARM9-relative offsets for Pegasus. Dragon and Leo relocate these two regions differently.
ARM = {
    "CHIPNAME": (0xD25CC, 0xD4F18),
    "EMNAME1": (0xD30A4, 0xD5AAC),
    "EMNAME2": (0xD3C6C, 0xD67F4),
    "MANNAME": (0xD0EC8, 0xD77BC),
    "ITEMNAME": (0xD1520, 0xD7E34),
    "MAPNAME": (0xD1BA4, 0xD8818),
}
MESS = {
    1054: "ITEMNAME",
    1056: "CARDNAME",
    1057: "CARDNAME2",
    1060: "MANNAME",
    1061: "MAPNAME",
    1062: "EMNAME1",
    1063: "EMNAME2",
    1071: "ABILITYNAME",
}
FONT_IDS = {
    1: "a2cae5031325e644baf5548c8eebf296673bd9c0e267bfb9610e0be9ea567457",
    2: "cfe8a0088f9085bfbc2d60270b5b4f5487dfd7e0272fd6516618f17213f965de",
}


def read_nds(path):
    data = path.read_bytes()
    fnt, size, fat, length = struct.unpack_from("<4I", data, 64)
    names = data[fnt : fnt + size]
    files = list(struct.iter_unpack("<II", data[fat : fat + length]))

    def walk(index, prefix):
        pos, fid = struct.unpack_from("<IH", names, index * 8)
        while names[pos]:
            tag = names[pos]
            pos += 1
            name = prefix + names[pos : pos + (tag & 127)].decode("ascii")
            pos += tag & 127
            if tag & 128:
                (child,) = struct.unpack_from("<H", names, pos)
                pos += 2
                yield from walk(child & 4095, name + "/")
            else:
                start, end = files[fid]
                fid += 1
                if (
                    name.endswith(("/mess.bin", "/fonts/font1.bin"))
                    or name == "fonts/font1.bin"
                ):
                    yield name.rsplit("/", 1)[1], data[start:end]

    offset, _, _, size = struct.unpack_from("<4I", data, 32)
    return dict(walk(0, ""), arm=data[offset : offset + size], game=data[12:16])


def lz10(data, size):
    if int.from_bytes(data[:4], "little") != size * 256 + 16:
        raise ValueError("inconsistent LZ10 length")
    pos = 4
    out = bytearray()
    while len(out) < size:
        flags = data[pos]
        pos += 1
        for bit in range(7, -1, -1):
            if len(out) >= size:
                break
            if flags & (1 << bit):
                hi, lo = data[pos : pos + 2]
                pos += 2
                distance = 1 + (hi & 15) * 256 + lo
                for _ in range(3 + (hi >> 4)):
                    out.append(out[-distance])
            else:
                out.append(data[pos])
                pos += 1
    return bytes(out[:size])


def scripts(data, arm=False):
    (first,) = struct.unpack_from("<H", data)
    if not first or first % 2 or (arm and first != 512):
        raise ValueError("invalid script table")
    starts = list(struct.unpack_from(f"<{first // 2}H", data))
    starts.append(data.index(b"\xe6\0", starts[-1]) + 2 if arm else len(data))
    if starts != sorted(starts):
        raise ValueError("invalid script offsets")
    return [data[a:b] for a, b in itertools.pairwise(starts)]


def archives(data):
    (start,) = struct.unpack_from("<I", data)
    for pos in range(0, start - 8, 8):  # last record is a sentinel
        offset, length = struct.unpack_from("<II", data, pos)
        if not length:
            continue
        chunk = (
            lz10(memoryview(data)[offset:], length & 0x7FFFFFFF)
            if length >> 31
            else data[offset : offset + length]
        )
        yield pos // 8, scripts(chunk)


def index(first, second):
    if first == 0xE4:
        return 0xE4 + second
    return (first - 0xD0) * 0xE4 + second + 0xD0


def table(text):
    chars = {}
    for line in text.splitlines():
        key, value = line.split("=", 1)
        key = int(key, 16)
        if key in (0xE9, 0xE900):
            continue
        if key > 255:
            key = index(key >> 8, key & 255)
        chars[key] = (
            value[1:] if len(value) == 2 and value.startswith(chr(92)) else value
        )
    return chars


def source(g, suffix):
    name = "Ryuusei-No-Rockman-" + ("2-" if g == 2 else "") + "CN"
    with ZipFile(LOCAL / (name + ".zip")) as archive:
        (path,) = [s for s in archive.namelist() if s.endswith("/" + suffix)]
        return archive.read(path)


def cn_table(g, font, jp):
    if hashlib.sha256(font).hexdigest() != FONT_IDS[g]:
        raise ValueError("unverified font revision")
    if g == 2:
        return table(source(2, "tools/plugins/rnr2-utf8-cn.tbl").decode("utf-8-sig"))
    # Match exact 8x16 glyphs. SFont stores four 2-bit pixels per byte,
    # the game's font1 has two 4-bit pixels per byte.
    glyphs = defaultdict(set)
    for name in [
        "muzai/font-muzai-8x12.mod.shadow",
        "gb2312/gb2312.purified.shifted.shadow",
    ]:
        data = source(1, "scripts/sfonts/" + name + ".sfont")
        if data[:2] != b"\x08\x10":
            raise ValueError(name)
        for code, bitmap in struct.iter_unpack("<I3x32s", data[6:]):
            glyphs[bitmap].add(chr(code))
    result = dict(jp)
    result.update(enumerate("0123456789", 486))
    result.update(enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 497))
    result.update(enumerate("abcdefghijklmnopqrstuvwxyz", 525))
    result.update({483: " ", 484: '"', 485: "'", 523: chr(92), 551: "{", 552: "}"})
    for i in range(553, len(font) // 64):
        raw = font[i * 64 : i * 64 + 64]
        bitmap = bytes(
            (a & 3) | ((a >> 2) & 12) | ((b & 3) << 4) | ((b & 48) << 2)
            for a, b in zip(raw[::2], raw[1::2])
        )
        choices = [c for c in glyphs[bitmap] if "一" <= c <= "鿿"]
        if len(choices) == 1:
            result[i] = choices[0]
    # Confirmed in the translation project's 0D4EC8 #1 and 0D65CC #244.
    # Glyph 1553 is ambiguous in font1. Only 晚 matches all 144 font3 pixels.
    result.update({467: "昴", 1553: "晚", 1685: "毁"})
    return result


@cache
def commands(g):
    ini = (PLUGINS / f"mmsf{g}.ini").read_text("utf-8-sig")
    rules = defaultdict(list)
    for block in re.split(r"(?m)^\[(?:Command|Extension)\]", ini)[1:]:
        fields = dict(re.findall(r"(?m)^(name|base|mask) = (.+)", block.split("[")[0]))
        mask = bytes.fromhex(fields["mask"])
        base = bytes.fromhex(fields["base"]).ljust(len(mask), b"\0")
        checks = [(i, m, b & m) for i, (m, b) in enumerate(zip(mask, base)) if m]
        rules[base[0]].append((len(mask), checks, fields["name"]))
    return rules


def decode(data, g, chars, cn=True):
    pos = 0
    out = []
    while pos < len(data):
        a = data[pos]
        pos += 1
        if a == 0xE6:
            if g == 2 and data[pos : pos + 1] == b"\xeb":  # endOption
                out.append("\n")
                pos += 1
                continue
            break
        if a == 0xE9:
            out.append("\n")
            pos += g == 1
        elif a <= 0xE4:
            if a == 0xE4 or (cn and a >= 0xD0):
                if pos >= len(data):
                    out.append("�")
                    break
                a = index(a, data[pos])
                pos += 1
            out.append(chars.get(a, "�"))
        else:
            for size, checks, name in commands(g)[a]:
                if pos - 1 + size > len(data) or any(
                    data[pos - 1 + i] & m != v for i, m, v in checks
                ):
                    continue
                pos += size - 1
                if name.startswith("print") and name != "printStarCardValue":
                    out.append("⟨" + name + "⟩")
                if name in ("clearMsg", "keyWait", "msgClose"):
                    out.append("\n")
                break
            else:
                out.append("�")
    return "".join(out).strip()


def versions(g, mods, originals):
    reference = None
    for version in VERSIONS[g]:
        jp = read_nds(originals / f"ssr{g}{version[0]}.nds")
        cn = read_nds(mods / f"ssr{g}_{version}_cn.nds")
        if cn["game"] != jp["game"]:
            raise ValueError(version)
        data = (jp["mess.bin"], cn["mess.bin"], cn["font1.bin"])
        arm = {}
        if g == 1:
            for name, (j, c) in ARM.items():
                if version != "pegasus":
                    j += 4
                    c += 68 if name == "MAPNAME" else 36
                arm[name] = (scripts(jp["arm"][j:], True), scripts(cn["arm"][c:], True))
        if reference is None:
            reference = (data, arm)
        elif reference != (data, arm):
            raise ValueError(f"distinct banks in {version}")
    return reference


def display(text):
    text = text.replace("_CMD_insert_attackstar()", "").replace(
        "<REPLACE  RR2_XA>", "Xa"
    )
    return re.sub(r"<REPLACE\s+RR[12]_(EX|SP|IF|GX|DX|SX|V5)>", r"\1", text)


def key(text):
    text = text.replace("[cross]", "×")
    text = unicodedata.normalize("NFKC", display(text))
    return re.sub(r"[\s\[\]]", "", text)


def align(rows, names):
    # The LC compacts empty slots. Only join equal-length banks in numeric
    # order, checking each Japanese spelling (including repeated names).
    labels = sorted(names, key=lambda label: int(label.rsplit("_", 1)[1]))
    if names and len(labels) != len(rows):
        raise ValueError(f"bank length mismatch for {labels[0]}")
    for i, (slot, ja, fan) in enumerate(rows):
        label = labels[i] if labels else None
        if label and (
            not ja
            or "�" in ja
            or "⟨" in ja
            or key(ja) != key(names[label].get("ja", ""))
        ):
            label = None
        yield slot, ja, fan, label


def populate(db, lc, g, mods, originals):
    (jmess, cmess, font), arm = versions(g, mods, originals)
    if g == 1:
        jp = table((PLUGINS / "rnr1-utf8.tbl").read_text("utf-8-sig"))
    else:
        jp = table(source(2, "tools/plugins/rnr2-utf8.tbl").decode("utf-8-sig"))
    cn = cn_table(g, font, jp)
    groups = defaultdict(dict)
    for row in terms(lc, [f"rr{g}"]):
        if row["field"] != "name":
            continue
        label = row["label"]
        if "_ENG_" not in label:
            groups[label.split("_")[1]][label] = row["text"]
    refs = dict(archives(jmess)) if g == 2 else {}
    seen = set()

    def save(bank, entries, group=None, original=None):
        if group:
            seen.add(group)
        rows = []
        for slot, raw in enumerate(entries):
            if raw in (b"", b"\xe6", b"\xe6\0"):
                continue
            fan = decode(raw, g, cn)
            if not fan:
                continue
            ja = decode(original[slot], g, jp, False) if group else ""
            rows.append((slot, ja, fan))
        if group and not groups[group]:
            raise ValueError(f"Missing LC group {group}")
        for slot, ja, fan, label in align(rows, groups[group]):
            official = groups[group].get(label, {})
            db.execute(
                "INSERT INTO fan VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    g,
                    bank,
                    slot,
                    group,
                    fan,
                    ja or None,
                    label,
                    display(official["zh-Hans"]) if official.get("zh-Hans") else None,
                    int("�" in fan),
                ),
            )

    for name, (ja, zh) in arm.items():
        save("arm9/" + name, zh, name, ja)
    for i, entries in archives(cmess):
        group = MESS.get(i) if g == 2 else None
        save(f"mess/{i}", entries, group, refs.get(i))
    expected = set(ARM) if g == 1 else set(MESS.values())
    if seen != expected:
        raise ValueError(f"missing NDS banks: {expected - seen}")


# Red Joker fan text is an existing JSON export. No ROM parsing is needed.
RED_JOKER = "流星洛克人3_红色鬼牌_完全汉化版_text/text_data.json"
RR3_TABLES = (
    "KEYWORD",
    "REASONNAME",
    "TEAMNAME",
    "MANNAME",
    "EMNAME",
    "NICKNAME",
    "AREANAME",
    "G_AREANAME",
    "KEYITEMNAME",
    "WEAPONNAME",
    "SUBCARDNAME",
    "POWERUPNAME",
    "FOLDERNAME",
    "ABILITYNAME",
    "POPUPNAME",
    "CARDNAME",
    "SPCARDNAME",
    "SSERVERNAME",
    "NOISE_CHG_NAME",
)
RR3_FILES = {
    "battle",
    "check",
    "field",
    "game",
    "lock",
    "npc",
    "static",
    "sub",
    "subevent",
    "talk",
    *(f"ch{i}" for i in range(1, 9)),
}


def rr3_names(lc):
    groups = defaultdict(lambda: defaultdict(dict))
    for label, lang, text in lc.execute(
        "SELECT label,lang,text FROM corpus WHERE game='rr3' AND lang IN ('ja','zh-Hans')"
    ):
        prefix, _, suffix = label.rpartition("_")
        category = prefix.removeprefix("RR3_")
        if category in RR3_TABLES and suffix.isdecimal():
            groups[category][int(suffix)][lang] = text
    return groups


def rr3_static(block, category, names):
    # Only these two banks drop their initial blank in the LC.
    shift = int(category in ("REASONNAME", "TEAMNAME"))
    occupied = {e["index"] - shift for e in block if e["text"].strip()}
    if not occupied or occupied != names.keys():
        raise ValueError(f"Red Joker slot mismatch: {category}")
    for entry in block:
        slot = entry["index"]
        fan = entry["text"].strip()
        if not fan:
            continue
        ident = slot - shift
        translations = names[ident]
        # The export's clean field removes glyph tags, including version suffixes.
        flagged = any(c in fan for c in "{�") or "<REPLACE" in translations["zh-Hans"]
        yield (
            slot,
            category,
            fan,
            translations["ja"],
            f"RR3_{category}_{ident}",
            translations["zh-Hans"],
            int(flagged),
        )


def import_red_joker(db, lc, path):
    doc = json.loads(path.read_text("utf-8-sig"))
    if "红色鬼牌" not in Path(doc["rom"]).name:
        raise ValueError("Expected the Red Joker text export")
    files = doc["files"]
    if set(files) != {f"mess_{part}.bin" for part in RR3_FILES}:
        raise ValueError("Unexpected Red Joker message file set")
    if len(files["mess_static.bin"]["blocks"]) != len(RR3_TABLES):
        raise ValueError("Unexpected Red Joker static table count")
    groups = rr3_names(lc)
    for file in sorted(files):
        part = file[5:-4]
        blocks = files[file]["blocks"]
        if not blocks:
            raise ValueError(f"Missing blocks: {file}")
        for number, block in enumerate(blocks):
            bank = f"redjoker/{part}/{number}"
            entries = block["entries"]
            if block["count"] != len(entries) or any(
                e["index"] != i for i, e in enumerate(entries)
            ):
                raise ValueError(f"Invalid entry numbering in {bank}")
            if part == "static":
                category = RR3_TABLES[number]
                rows = rr3_static(entries, category, groups[category])
            else:
                rows = (
                    (e["index"], None, clean, None, None, None, int("�" in clean))
                    for e in entries
                    if (clean := e["clean"].strip())
                )
            db.executemany(
                "INSERT INTO fan VALUES(3,?,?,?,?,?,?,?,?)",
                ((bank, *row) for row in rows),
            )


def build(args):
    LOCAL.mkdir(mode=0o700, exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=LOCAL) as directory:
        tmp = Path(directory) / "index.sqlite"
        with (
            closing(sqlite3.connect(tmp)) as db,
            closing(
                sqlite3.connect((ROOT / "index.sqlite").as_uri() + "?mode=ro", uri=True)
            ) as lc,
        ):
            db.execute("""CREATE TABLE fan(game INTEGER,bank TEXT,slot INTEGER,category TEXT,
                          fan TEXT,ja TEXT,label TEXT,official TEXT,unresolved INTEGER,
                          PRIMARY KEY(game,bank,slot))""")
            for g in VERSIONS:
                populate(db, lc, g, args.mods, args.originals)
            source3 = args.rr3_json or args.mods / RED_JOKER
            if source3.is_file() or args.rr3_json:
                import_red_joker(db, lc, source3)
            elif (LOCAL / "index.sqlite").exists():
                with closing(
                    sqlite3.connect(
                        (LOCAL / "index.sqlite").as_uri() + "?mode=ro", uri=True
                    )
                ) as old:
                    if old.execute("SELECT 1 FROM fan WHERE game=3 LIMIT 1").fetchone():
                        raise FileNotFoundError(
                            f"Existing index includes Red Joker. Supply --rr3-json: {source3}"
                        )
            db.commit()
            for row in db.execute(
                "SELECT game,count(*),count(category),count(official),sum(unresolved) FROM fan GROUP BY game"
            ):
                print(
                    "game={} scripts={} names={} matched={} unresolved={}".format(*row)
                )
        # A failed build must leave the last verified index intact.
        tmp.chmod(0o600)
        os.replace(tmp, LOCAL / "index.sqlite")


def search(args):
    query = "SELECT * FROM fan WHERE 1"
    params = []
    for field in ("game", "bank", "slot", "label", "category"):
        value = getattr(args, field)
        if value is not None:
            query += f" AND {field}=?"
            params.append(value)
    if args.names:
        query += " AND category IS NOT NULL"
    if args.aliases:
        query += """ AND unresolved=0 AND official IS NOT NULL AND folded(fan)!=folded(official)
                     AND fan NOT LIKE '%未定%' AND fan NOT LIKE '%⟨%' AND official NOT LIKE '%<REPLACE%'
                     AND official NOT LIKE '%_CMD%' AND official NOT LIKE '%待定%'
                     AND NOT (game=3 AND ja='あき' AND official='空')"""
    if args.term:
        columns = ("fan", "ja", "official")
        query += (
            " AND ("
            + " OR ".join(f"instr(folded({field}),?)" for field in columns)
            + ")"
        )
        params.extend([key(args.term)] * len(columns))
    query += " ORDER BY category IS NULL,game,bank,slot LIMIT ?"
    with closing(
        sqlite3.connect((LOCAL / "index.sqlite").as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.create_function("folded", 1, lambda s: key(s) if s else "")
        if (
            args.game == 3
            and not db.execute("SELECT 1 FROM fan WHERE game=3 LIMIT 1").fetchone()
        ):
            raise SystemExit(
                "No Red Joker text in the local index. Rebuild with --rr3-json."
            )
        db.row_factory = sqlite3.Row
        for row in db.execute(query, params + [args.limit]):
            print(
                json.dumps(
                    {k: v for k, v in dict(row).items() if v is not None},
                    ensure_ascii=False,
                )
            )


def verify(args):
    """Recheck selected Wiki examples without publishing any text."""
    with (
        args.path.open(encoding="utf-8") as f,
        closing(
            sqlite3.connect((LOCAL / "index.sqlite").as_uri() + "?mode=ro", uri=True)
        ) as db,
        closing(
            sqlite3.connect((ROOT / "index.sqlite").as_uri() + "?mode=ro", uri=True)
        ) as lc,
    ):
        count = 0
        for row in csv.DictReader(f, delimiter="\t"):
            for ref, label in zip(
                row["nds"].split("，"), row["lc"].split("，"), strict=True
            ):
                game, bank, slot = ref.split()
                records = db.execute(
                    "SELECT fan,ja,official,label FROM fan WHERE game=? AND bank=? AND slot=? AND unresolved=0",
                    (int(game), bank, int(slot.removeprefix("#"))),
                ).fetchall()
                if len(records) != 1:
                    raise ValueError(ref)
                fan, ja, official, source_label = records[0]
                if (
                    fan.replace("　", ""),
                    ja,
                    official.replace("　", ""),
                    source_label,
                ) != (
                    row["fan"],
                    row["ja"],
                    row["official"],
                    label,
                ):
                    raise ValueError(f"source mismatch: {ref} {label}")
                # Only recheck manually selected English pairs. Never infer them for other records.
                en_label = "_ENG_".join(label.rsplit("_", 1))
                en = lc.execute(
                    "SELECT text FROM corpus WHERE game=? AND label=? AND lang='en'",
                    ("rr" + game, en_label),
                ).fetchall()
                if en != [(row["en"],)]:
                    raise ValueError(en_label)
                count += 1
        if not count:
            raise ValueError("no examples")
        print(f"verified {count} source pairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(required=True)
    v = sub.add_parser("verify")
    v.add_argument("path", type=Path)
    v.set_defaults(run=verify)
    b = sub.add_parser("build")
    b.add_argument("--mods", type=Path, default=Path.home() / "roms/nds/mods")
    b.add_argument("--originals", type=Path, default=Path.home() / "projects/nds/roms")
    b.add_argument(
        "--rr3-json",
        type=Path,
        help="Red Joker text_data.json, auto-detected under --mods",
    )
    b.set_defaults(run=build)
    s = sub.add_parser("search")
    s.add_argument("term", nargs="?")
    s.add_argument("--game", type=int, choices=(*VERSIONS, 3))
    s.add_argument("--category")
    s.add_argument("--names", action="store_true")
    s.add_argument(
        "--aliases",
        action="store_true",
        help="only aligned names with different wording",
    )
    s.add_argument("--bank")
    s.add_argument("--slot", type=int)
    s.add_argument("--label")
    s.add_argument("--limit", type=int, default=20)
    s.set_defaults(run=search)
    args = parser.parse_args()
    if getattr(args, "limit", 1) < 1:
        parser.error("--limit must be positive")
    args.run(args)


if __name__ == "__main__":
    main()
