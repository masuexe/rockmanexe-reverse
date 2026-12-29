#!/usr/bin/env python3
"""Query GBA / Legacy Collection evidence. See docs/research/lc-diff.md."""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from functools import cache
from pathlib import Path
from zipfile import BadZipFile, ZipFile

import rom_re
from lc_text import STEAM

CONTEXT = rom_re.DOCS_DIR / "context"
STATUSES = ("reported", "observed", "located", "verified", "unchanged")
GAMES = tuple(f"exe{i}" for i in range(1, 7))


def baselines():
    with (CONTEXT / "lc-roms.tsv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


@cache
def symbols(game, code):
    return rom_re.load_symbols(game, code)[1]


def findings(game=None, code=None):
    for row in json.loads((CONTEXT / "lc-diff.json").read_text(encoding="utf-8")):
        if game and row["game"] != game:
            continue
        if code and code not in row["sites"]:
            continue
        if code and "native" in row:
            row["native"] = {code: row["native"][code]}
        sites = []
        for variant, entries in row["sites"].items():
            if code and variant != code:
                continue
            names = symbols(row["game"], variant)
            for addr, size, detail in entries:
                name = names.get(int(addr, 16), {}).get("name")
                sites.append(
                    {
                        "code": variant,
                        "addr": addr,
                        "size": size,
                        "symbol": name,
                        "detail": detail,
                    }
                )
        yield {**row, "sites": sites}


def lookup(row, query):
    """Match only documented sites, including the low bit of Thumb pointers."""
    native = re.fullmatch(r"rva:(?:0x)?([0-9a-f]{1,8})", query, re.IGNORECASE)
    if native:
        addr = int(native[1], 16)
        return any(
            addr == int(block["entry"], 16)
            or 0 <= addr - int(block["rva"], 16) < block["size"]
            for block in row.get("native", {}).values()
        )
    address = re.fullmatch(r"(?:0x|sub_)?([\da-f]{7,8})", query, re.IGNORECASE)
    for site in row["sites"]:
        if address:
            offset = int(address[1], 16) - int(site["addr"], 16)
            if 0 <= offset < site["size"]:
                return True
        elif site["symbol"] and site["symbol"].casefold() == query.casefold():
            return True
    return False


def search(row, query):
    fields = [v for v in row.values() if isinstance(v, str)]
    fields.extend(
        v for site in row["sites"] for v in site.values() if isinstance(v, str)
    )
    fields.extend(
        v
        for block in row.get("native", {}).values()
        for v in block.values()
        if isinstance(v, str)
    )
    return any(query.casefold() in value.casefold() for value in fields)


def check_executable(row, steam):
    volume = 1 if row["game"] in GAMES[:3] else 2
    path = (
        steam
        / f"MegaMan_BattleNetwork_LegacyCollection_Vol{volume}"
        / "exe"
        / row["module"]
    )
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"installed_exe_sha256": digest, "matches_exe": digest == row["exe_sha256"]}


def check_image(row, steam, rom=None):
    volume = 1 if row["game"] in GAMES[:3] else 2
    package = row["member"].split("/")[0] + ".dat"
    folder = steam / f"MegaMan_BattleNetwork_LegacyCollection_Vol{volume}" / "exe/data"
    with ZipFile(folder / package) as archive:
        image = archive.read(row["member"])
    result = {"installed_sha1": hashlib.sha1(image).hexdigest()}
    result["matches_snapshot"] = result["installed_sha1"] == row["lc_sha1"]
    if rom:
        other = rom.read_bytes()
        for data in (image, other):
            if len(data) != 0x800000 or data[0xAC:0xB0] != row["code"].encode():
                raise ValueError(f"expected 8 MiB {row['code']} images")
        digest = hashlib.sha1(other).hexdigest()
        result.update(
            local_sha1=digest,
            local_revision=str(other[0xBC]),
            local_matches_retail=digest == row["retail_sha1"],
        )
        result.update(differences(other, image))
    return result


def differences(left, right):
    """Count same-offset byte differences, keeping only the first 16 runs."""
    if len(left) != len(right):
        raise ValueError("image sizes differ")
    ranges = []
    count = runs = 0
    if left != right:
        for i, (a, b) in enumerate(zip(left, right)):
            if a == b:
                continue
            count += 1
            if i == 0 or left[i - 1] == right[i - 1]:
                runs += 1
                if runs <= 16:
                    ranges.append({"addr": f"0x{0x08000000 + i:08X}", "size": 0})
            if runs <= 16:
                ranges[-1]["size"] += 1
    return {"different_bytes": count, "runs": runs, "first_ranges": ranges}


def emit(row):
    print(json.dumps(row, ensure_ascii=False))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd, help_text in [
        ("list", "list findings"),
        ("search", "substring in finding or site"),
        ("lookup", "symbol, GBA address or rva:0x... within a recorded site"),
        ("stats", "count evidence by game"),
        ("roms", "compare ROM fingerprints"),
    ]:
        p = sub.add_parser(cmd, help=help_text)
        if cmd in ("search", "lookup"):
            p.add_argument("game", choices=GAMES)
            p.add_argument("query")
        else:
            p.add_argument("game", nargs="?", choices=GAMES)
        if cmd != "stats":
            p.add_argument("--code", type=str.upper, help="restrict to a GBA game code")
        if cmd in ("roms", "lookup"):
            p.add_argument(
                "--steam", type=Path, default=STEAM, help="steamapps/common directory"
            )
        if cmd == "lookup":
            p.add_argument(
                "--check",
                action="store_true",
                help="require a matching installed executable for native results",
            )
        if cmd == "roms":
            p.add_argument(
                "--check", action="store_true", help="verify installed Steam images"
            )
            p.add_argument(
                "--rom",
                type=Path,
                help="compare a local image with Steam (requires --code)",
            )
        elif cmd != "stats":
            p.add_argument("--kind")
            p.add_argument("--status", choices=STATUSES)
            p.add_argument("--layer", choices=["rom", "resource", "runtime", "host"])
            p.add_argument(
                "--verified",
                action="store_true",
                help="only verified or unchanged findings",
            )

    args = parser.parse_args(argv)
    code = getattr(args, "code", None)
    images = [
        r
        for r in baselines()
        if (not args.game or r["game"] == args.game) and (not code or r["code"] == code)
    ]
    if not images:
        parser.error("unknown game/code combination")
    if args.command == "roms":
        if args.rom and not code:
            parser.error("--rom requires --code")
        failed = False
        for row in images:
            row["snapshot_matches_retail"] = row["lc_sha1"] == row["retail_sha1"]
            if args.check or args.rom:
                try:
                    row.update(check_image(row, args.steam, args.rom))
                except (OSError, BadZipFile, KeyError, ValueError) as err:
                    parser.error(f"{row['code']}: {err}")
                failed |= not row["matches_snapshot"]
            emit(row)
        return int(failed)

    rows = list(findings(args.game, code))
    if args.command == "stats":
        for game in (args.game,) if args.game else GAMES:
            group = [r for r in images if r["game"] == game]
            counts = Counter(r["status"] for r in rows if r["game"] == game)
            emit(
                {
                    "game": game,
                    "images": len(group),
                    "retail_matches": sum(
                        r["lc_sha1"] == r["retail_sha1"] for r in group
                    ),
                    "findings": counts,
                }
            )
        return 0

    check_native = args.command == "lookup" and args.check
    matched = False
    failed = False
    for row in rows:
        if args.status and row["status"] != args.status:
            continue
        if args.kind and row["kind"] != args.kind:
            continue
        if args.layer and row["layer"] != args.layer:
            continue
        if args.verified and row["status"] not in ("verified", "unchanged"):
            continue
        if args.command == "lookup" and not lookup(row, args.query):
            continue
        if args.command == "search" and not search(row, args.query):
            continue
        if check_native:
            if "native" not in row:
                continue
            try:
                row.update(check_executable(row, args.steam))
            except OSError as err:
                parser.error(str(err))
            if not row["matches_exe"]:
                failed = True
                del row["native"]
                row["warning"] = (
                    "Executable differs from recorded build. RVAs withheld pending revalidation."
                )
        matched = True
        emit(row)
    return int(check_native and (failed or not matched))


if __name__ == "__main__":
    raise SystemExit(main())
