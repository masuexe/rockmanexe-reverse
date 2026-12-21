#!/usr/bin/env python3
"""Build and search a private Legacy Collection corpus. See docs/research/lc-text.md."""

import argparse
import collections
import hashlib
import itertools
import json
import os
import re
import sqlite3
import struct
import tempfile
from functools import cache
from pathlib import Path
from zipfile import ZipFile

ROOT = (
    (
        Path(os.getenv("EXE_REVERSE_LOCAL_DIR", Path.home() / "projects/exe-reverse"))
        / "private/lc"
    )
    .expanduser()
    .resolve()
)
STEAM = Path("/mnt/c/Program Files (x86)/Steam/steamapps/common")
GAMES = (
    "exe1",
    "exe2j",
    "exe3",
    "exe3b",
    "exe4",
    "exe4b",
    "exe5",
    "exe5k",
    "exe6",
    "exe6f",
)
BN_LANG = {"chs": "zh-Hans", "cht": "zh-Hant", "eng": "en", "jap": "ja"}
SF_LANG = {0: "ja", 1: "en", 12: "zh-Hant", 13: "zh-Hans"}
SCHEMA = """
CREATE TABLE sources(id INTEGER PRIMARY KEY, game TEXT, package TEXT, member TEXT, sha256 TEXT,
                     UNIQUE(package,member));
CREATE TABLE messages(source INTEGER REFERENCES sources, label TEXT, slot INTEGER, lang TEXT,
                      text TEXT, unresolved INTEGER, raw BLOB, uuid TEXT);
CREATE VIEW corpus AS SELECT game, label, slot, lang, text, unresolved, package, member, raw, uuid
                      FROM messages JOIN sources ON source=sources.id;
"""


def source(db, game, package, member, data):
    digest = hashlib.sha256(data).hexdigest()
    return db.execute(
        "INSERT INTO sources VALUES(NULL,?,?,?,?)", (game, package, member, digest)
    ).lastrowid


def add(db, sid, label, slot, lang, text, unresolved=0, raw=None, uuid=None):
    if text.strip():
        db.execute(
            "INSERT INTO messages VALUES(?,?,?,?,?,?,?,?)",
            (sid, label, slot, lang, text, unresolved, raw, uuid),
        )


def glyphs(game, language, archive):
    name = (
        f"bnlc-bn{game}"
        if language == "eng"
        else f"exeac-exe{game}" + ("" if language == "jap" else "-" + language)
    )
    path = ROOT / "HikariCalyx/TextPet/plugins" / (name + "-utf8.tbl")
    pairs = (
        line.split("=", 1) for line in path.read_text(encoding="utf-8-sig").splitlines()
    )
    table = {int(k, 16): v.replace("\\n", "\n") for k, v in pairs}
    # Vol. 2 stores the original Chinese character sequence after the bitmap data.
    # Keep TextPet button labels and special glyphs in the private-use range.
    if game >= 4 and language in ("chs", "cht"):
        member = next(
            n
            for n in archive.namelist()
            if n.endswith("/" + language + "_mojiFont.fnt")
        )
        count = max(table) - 0x6400 + 1
        data = archive.read(member)
        if struct.unpack_from("<I", data, len(data) - 2 * count - 4)[0] != count:
            raise ValueError(f"Font table size mismatch in {member}")
        for code, ch in enumerate(data[-2 * count :].decode("utf-16le"), 0x6400):
            if "\u4e00" <= ch <= "\u9fff":
                table[code] = ch
    return table


@cache
def commands(game, short):
    name = f"mmbn{game}" + ("s" if short else ("" if game == 3 else "-lc"))
    ini = (ROOT / "TextPet/TextPet/plugins" / (name + ".ini")).read_text(
        encoding="utf-8-sig"
    )
    result = collections.defaultdict(list)
    for block in re.split(r"(?m)^\[(?:Command|Extension)\]", ini)[1:]:
        params = dict(re.findall(r"(?m)^(name|base|mask) = (.+)", block.split("[")[0]))
        mask = bytes.fromhex(params["mask"])
        base = bytes.fromhex(params["base"]).ljust(len(mask), b"\0")
        checks = [(i, m, v & m) for i, (m, v) in enumerate(zip(mask, base)) if m]
        result[base[0]].append((len(mask), checks, params["name"]))
    return result


def decode(data, game, table, short=False):
    codes = commands(game, short)
    pos = 0
    out = []
    bad = 0
    while pos < len(data):
        a = data[pos]
        if a in table:
            out.append(table[a])
            pos += 1
            continue
        if 0x64 <= a <= 0x7F and pos + 1 < len(data):
            key = a * 256 + data[pos + 1]
            if key in table:
                out.append(table[key])
                pos += 2
                continue
        for size, checks, name in codes.get(a, ()):
            if pos + size > len(data) or any(
                data[pos + j] & mask != value for j, mask, value in checks
            ):
                continue
            # The fixed mask does not include variable-size jump and reward lists.
            if name == "select":
                size = data[pos + 1]
                if size < 3:
                    continue
            elif name == "jumpRandom":
                mask = {1: 255, 2: 127}.get(game, 63)
                size += ((data[pos + 1] & mask) + 1) * (1 if game == 1 else 2)
            elif name.startswith("startGiveRandom"):
                size += (data[pos + 2] + 1) * {
                    "startGiveRandomChipCode": 2,
                    "startGiveRandomItem": 1,
                    "startGiveRandomZenny": 4,
                }[name]
            if pos + size > len(data):
                continue
            if name.startswith("print"):
                out.append("⟨" + name + "⟩")
            elif (
                name in ("clearMsg", "msgOpen", "keyWait", "end")
                and out
                and out[-1] != "\n"
            ):
                out.append("\n")
            pos += size
            # Some final scripts have a single 05 after the terminator. Keep it in raw.
            if name == "end" and pos + 1 == len(data) and data[pos] == 5:
                pos += 1
            break
        else:
            bad += 1
            out.append(f"⟦{a:02X}⟧")
            pos += 1
    text = "".join(out).strip("\n")
    if bad and not short:
        other = decode(data, game, table, True)
        if other[1] < bad:
            return other
    return text, bad


def scripts(data):
    if not data:
        return
    size = int.from_bytes(data[:2], "little")
    if size < 2 or size % 2 or size > len(data):
        raise ValueError("Invalid script table length")
    offsets = (*struct.unpack_from(f"<{size // 2}H", data), len(data))
    for slot, (a, b) in enumerate(itertools.pairwise(offsets)):
        if not size <= a <= b <= len(data):
            raise ValueError("Invalid script offsets")
        yield slot, data[a:b]


def archives(index, pack):
    count, _, _ = struct.unpack_from("<III", index)
    if len(index) != 12 * (count + 1):
        raise ValueError("Invalid MPAK index size")
    for addr, offset, length in struct.iter_unpack("<III", index[12:]):
        if offset + length > len(pack):
            raise ValueError("Out-of-range MPAK entry")
        yield f"0x{addr:08X}", pack[offset : offset + length]


def load_bn(db, steam):
    tables = {}
    reader = steam / "MegaMan_BattleNetwork_LegacyCollection_Vol2/exe/data/reader.dat"
    for variant in GAMES:
        game = int(variant[3])
        volume = 1 if game <= 3 else 2
        folder = (
            steam / f"MegaMan_BattleNetwork_LegacyCollection_Vol{volume}" / "exe/data"
        )
        print("Reading", variant, flush=True)
        with ZipFile(folder / (variant + ".dat")) as z:
            for lang, locale in BN_LANG.items():
                table = glyphs(game, lang, z)
                if variant in ("exe4", "exe5", "exe6"):
                    tables[game, lang] = table
                prefix = f"{variant}/data/msg/message_{lang}"
                index = z.read(prefix + ".map")
                pack = z.read(prefix + ".mpak")
                sid = source(
                    db, variant, variant + ".dat", prefix + ".mpak", index + pack
                )
                for label, block in archives(index, pack):
                    for slot, data in scripts(block):
                        text, bad = decode(data, game, table)
                        add(db, sid, label, slot, locale, text, bad, data)
    with ZipFile(reader) as z:
        for member in z.namelist():
            if not member.endswith(".msg"):
                continue
            _, variant, code, name = member.split("/")
            game = int(variant[3])
            lang = {"S": "chs", "T": "cht", "E": "eng", "J": "jap"}[code]
            block = z.read(member)
            sid = source(db, variant.lower(), "reader.dat", member, block)
            for slot, data in scripts(block):
                text, bad = decode(data, game, tables[game, lang])
                add(db, sid, name, slot, BN_LANG[lang], text, bad, data)


def load_sf(db, steam):
    # Use REasy as a format reader. Resolve whole-file replacements before indexing.
    from file_handlers.msg.msg_handler import MsgHandler
    from file_handlers.pak.pakfile import PakFile, read_entry, stream_reads
    from file_handlers.pak.utils import filepath_hash

    root = steam / "MegaMan StarForce LegacyCollection"
    listing = ROOT / "REE.PAK.Tool/Projects/MMSFLC_STM_Release.list"
    names = listing.read_text(encoding="utf-8-sig").splitlines()
    expected = {filepath_hash(n): n for n in names if ".msg." in n}
    if not expected:
        raise ValueError("Empty Star Force file list")
    found = set()
    base = root / "re_chunk_000.pak"
    for path in [
        *sorted(root.glob("re_chunk_000.pak.patch_*.pak"), reverse=True),
        base,
    ]:
        print("Reading", path.name, flush=True)
        with path.open("rb") as stream:
            pak = PakFile()
            pak.read_contents(stream, expected)
            entries = [e for e in pak.entries if e.path and ".msg." in e.path]
            for entry in sorted(entries, key=lambda e: e.offset):
                member = entry.path
                if member in found:
                    continue
                data = read_entry(
                    entry, stream_reads(stream), chunk_table=pak.chunk_table
                )
                msg = MsgHandler()
                msg.read(data)
                game = member.split("/")[3]
                sid = source(db, game, path.name, member, data)
                for slot, item in enumerate(msg.entries):
                    for code, text in zip(
                        msg.useLanguages, item["content"], strict=True
                    ):
                        if text.strip():
                            add(
                                db,
                                sid,
                                item["name"],
                                slot,
                                SF_LANG.get(code, f"lang-{code}"),
                                text,
                                uuid=str(item["uuid"]),
                            )
                found.add(member)
    missing = set(expected.values()) - found
    if missing:
        raise ValueError(f"{len(missing)} Star Force message files missing")


def build(target, steam):
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / "index.sqlite"
        db = sqlite3.connect(stage)
        try:
            db.executescript(SCHEMA)
            load_bn(db, steam)
            load_sf(db, steam)
            db.execute("CREATE INDEX lookup ON messages(label,lang,slot)")
            db.execute("CREATE INDEX by_source ON messages(source)")
            for game in (*GAMES, "rr1", "rr2", "rr3", "common"):
                locales = {
                    r[0]
                    for r in db.execute(
                        "SELECT DISTINCT lang FROM corpus WHERE game=?", (game,)
                    )
                }
                if not set(BN_LANG.values()) <= locales:
                    raise ValueError(f"Missing languages for {game}: {locales}")
            if not db.execute(
                "SELECT 1 FROM corpus WHERE package='reader.dat' LIMIT 1"
            ).fetchone():
                raise ValueError("Missing card reader messages")
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
                raise ValueError("SQLite integrity error")
        finally:
            db.close()
        stage.chmod(0o600)
        stage.replace(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    make = sub.add_parser("build")
    make.add_argument(
        "--steam", type=Path, default=STEAM, help="Steam steamapps/common folder"
    )
    sub.add_parser("stats")
    search = sub.add_parser("search")
    search.add_argument("term", nargs="?", default="")
    search.add_argument("--game", help="Exact stem, e.g. exe3b, exe6f, rr1, common")
    search.add_argument(
        "--series",
        choices=("exe", "sf"),
        help="EXE including reader, or Star Force including common UI",
    )
    search.add_argument("--lang", choices=list(BN_LANG.values()))
    search.add_argument(
        "--label", help="Full address, reader filename or Star Force message name"
    )
    search.add_argument("--slot", type=lambda n: int(n, 0))
    search.add_argument("--limit", type=int, default=20)
    search.add_argument("--unresolved", action="store_true")
    args = parser.parse_args()
    target = ROOT / "index.sqlite"
    if args.action == "build":
        build(target, args.steam)
    db = sqlite3.connect(target.as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    if args.action != "search":
        sql = "SELECT game, lang, count(*) AS rows, sum(unresolved>0) AS flagged FROM corpus GROUP BY game,lang ORDER BY game,lang"
        values = []
    else:
        if args.limit < 1:
            parser.error("Limit must be positive")
        terms = ["instr(text,?)>0"]
        values = [args.term]
        if args.series:
            terms.append(
                "game LIKE 'exe%'" if args.series == "exe" else "game NOT LIKE 'exe%'"
            )
        if args.label and re.fullmatch(r"0[xX][0-9a-fA-F]+", args.label):
            args.label = f"0x{int(args.label, 16):08X}"
        if args.game == "exe2":
            args.game = "exe2j"
        for field in ("label", "slot", "lang", "game"):
            if (value := getattr(args, field)) is not None:
                terms.append(field + "=?")
                values.append(value)
        if args.unresolved:
            terms.append("unresolved>0")
        sql = (
            "SELECT game,label,slot,lang,text,unresolved,package,member FROM corpus WHERE "
            + " AND ".join(terms)
            + " LIMIT ?"
        )
        values.append(args.limit)
    for row in db.execute(sql, values):
        print(json.dumps(dict(row), ensure_ascii=False))
    db.close()


if __name__ == "__main__":
    main()
