#!/usr/bin/env python3
"""Look up multilingual terms in an existing local LC index. See docs/research/lc-text.md."""

import argparse
import itertools
import json
import re
import sqlite3
from collections import defaultdict

from lc_text import GAMES, ROOT

# Each hex value is the low 24 bits of an LC address. The second chip bank starts at 256.
# Keep version addresses explicit, since even adjacent tables can move independently.
# Columns: chip names, chip descriptions, NCP name/info, item name/info, battle roster,
# Navi roster, patch names/effects, EXE5 command names. A dash means no known table.
EXE = {
    "exe1": "69B6D4 - 69C3D8 - - - 69DEB4 69E414 - - - - -",
    "exe2j": "7291D0 729B3C 729FA0 72C658 - - 7357DC 735D98 73510C - - - -",
    "exe3": "7057F8 706174 7065EC 708B9C 7E6800 7E69FC 7118A8 711ED0 710FE8 - - - -",
    "exe3b": "705270 705BEC 706064 708614 7E6430 7E662C 711320 711948 710A60 - - - -",
    "exe4": "745E98 746830 749F30 74C670 6E66B8 6E6888 7548F4 6E4BEC 748110 - - - -",
    "exe4b": "7459D4 74636C 749A28 74C168 6E61F4 6E63C4 7543EC 6E4728 747C4C - - - -",
    "exe5": "74B3C0 74BD3C 74C258 74ED60 76E748 76E920 76DC14 76DF54 751444 751C7C 6FF408 6FF808 7099E8",
    "exe5k": "74C830 74D1AC 74D6C8 7501D0 76FBE8 76FDC0 76F0B4 76F3F4 7528B4 7530EC 700874 700C74 70AE58",
    "exe6": "70B2F4 70BC4C 70C164 70EBF0 75FEA0 760100 75EF74 75F37C 710E20 711640 6F8A10 6F8E18 -",
    "exe6f": "70D394 70DCEC 70E204 710C90 761F6C 7621CC 761040 761448 712EC0 7136E0 6FAAA8 6FAEB0 -",
}
COLUMNS = (
    "chip",
    "chip2",
    "chip-info",
    "chip2-info",
    "ncp",
    "ncp-info",
    "item",
    "item-info",
    "battle",
    "navi",
    "patch",
    "effect",
    "command",
)
PA = {
    1: range(202, 238),
    2: range(272, 304),
    3: range(320, 352),
    4: range(320, 350),
    5: range(320, 350),
    6: range(320, 350),
}
MOVES = {3: range(356, 365), 5: range(400, 423), 6: range(400, 411)}
NCP_LAST = {3: 50, 4: 46, 5: 47, 6: 46}
READER = {"kaizou": "patch", "chip": "bonus", "item": "gift", "event": "event"}
# The explicit symbolic key, including the ENG suffix, defines the translation group.
SF = {
    "card": "CHIPNAME CHIPNAME2 CARDNAME CARDNAME2 CARDNAME3",
    "special": "SPCARDNAME",
    "subcard": "SUBCARDNAME",
    "ability": "ABILITYNAME",
    "character": "MANNAME",
    "battle": "EMNAME EMNAME1 EMNAME2",
    "weapon": "WEAPONNAME",
    "item": "ITEMNAME KEYITEMNAME",
    "map": "MAPNAME AREANAME",
    "powerup": "POWERUPNAME",
}


def exe_term(game, column, slot):
    number = int(game[3])
    field = "info" if column.endswith("-info") else "name"
    kind = column.removesuffix("-info")
    if kind.startswith("chip"):
        ident = slot + (256 if kind == "chip2" else 0)
        if ident in PA[number]:
            kind = "pa"
        elif ident in MOVES.get(number, ()):
            kind = "move"
        elif ident == 0 or ident > PA[number][-1]:
            kind = "extra"
        else:
            kind = "chip"
        return kind, field, ident
    if kind == "ncp" and not 1 <= slot <= NCP_LAST[number]:
        return None
    if kind == "patch" and not 1 <= slot <= {5: 111, 6: 117}[number]:
        return None
    if kind == "command":
        if not 100 <= slot <= 123:
            return None
        kind = "move"
        field = "command"
    return kind, field, slot


def rows(db, game):
    if game in EXE:
        for column, address in zip(COLUMNS, EXE[game].split(), strict=True):
            if address == "-":
                continue
            label = "0x08" + address
            sql = (
                "SELECT slot,lang,text,unresolved FROM corpus WHERE label=? AND game=?"
            )
            for slot, lang, text, bad in db.execute(sql, (label, game)):
                term = exe_term(game, column, slot)
                if term:
                    yield (*term, label, slot, lang, text, bad)
        sql = "SELECT label,slot,lang,text,unresolved FROM corpus WHERE game=? AND package='reader.dat'"
        for label, slot, lang, text, bad in db.execute(sql, (game,)):
            match = re.fullmatch(r"([a-z]+)(\d+)([ab])\.msg", label)
            if match:
                family, number, side = match.groups()
                yield (
                    READER[family],
                    ("reader" if side == "a" else "result"),
                    int(number),
                    label,
                    slot,
                    lang,
                    text,
                    bad,
                )
    else:
        categories = {}
        for kind, names in SF.items():
            for name in names.split():
                categories[name] = (kind, "name")
                categories[name.replace("NAME", "INFO")] = (kind, "info")
        sql = """SELECT label,slot,lang,text,unresolved FROM corpus
               WHERE game=? AND (member LIKE '%name%' OR member LIKE '%info%')"""
        for label, slot, lang, text, bad in db.execute(sql, (game,)):
            match = re.fullmatch(r"RR[123]_([A-Z0-9]+)(?:_ENG)?_(\d+)", label)
            if match and match[1] in categories:
                yield (
                    *categories[match[1]],
                    int(match[2]),
                    label,
                    slot,
                    lang,
                    text,
                    bad,
                )


def terms(db, games):
    for game in games:
        grouped = defaultdict(dict)
        flagged = defaultdict(list)
        for kind, field, ident, label, slot, lang, text, bad in rows(db, game):
            key = kind, field, ident, label, slot
            if lang in grouped[key]:
                raise ValueError(f"Duplicate term {game} {key} {lang}")
            grouped[key][lang] = text
            if bad:
                flagged[key].append(lang)
        for key, translations in sorted(grouped.items()):
            kind, field, ident, label, slot = key
            record = {
                "game": game,
                "kind": kind,
                "id": ident,
                "field": field,
                "label": label,
                "slot": slot,
                "text": translations,
            }
            if key in flagged:
                record["unresolved"] = flagged[key]
            yield record


def matches(row, args):
    filters = ("kind", "id", "field", "label")
    if any(
        getattr(args, k) is not None and row[k] != getattr(args, k) for k in filters
    ):
        return False
    return args.term is None or any(
        args.term == text.strip() if args.exact else args.term in text
        for text in row["text"].values()
    )


def related(db, anchor):
    # Report the matching language as evidence. Equal names can still be homonyms.
    source = anchor["text"]
    for row in terms(db, [*GAMES, "rr1", "rr2", "rr3"]):
        if row["game"] == anchor["game"] or row["field"] not in ("name", "command"):
            continue
        matched = [
            lang
            for lang, text in row["text"].items()
            if lang in source
            and text.strip() == source[lang].strip()
            and lang not in anchor.get("unresolved", ())
            and lang not in row.get("unresolved", ())
        ]
        if matched:
            yield {**row, "matched_on": sorted(matched)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("term", nargs="?", help="Substring in any available language")
    parser.add_argument("--game", choices=(*GAMES, "exe2", "rr1", "rr2", "rr3"))
    parser.add_argument(
        "--kind",
        choices=sorted(
            set(SF)
            | set(READER.values())
            | {"chip", "pa", "move", "navi", "ncp", "effect", "extra"}
        ),
    )
    parser.add_argument(
        "--id",
        type=lambda n: int(n, 0),
        help="Decimal or hexadecimal, scoped to game and table",
    )
    parser.add_argument(
        "--field", choices=("name", "info", "command", "reader", "result")
    )
    parser.add_argument(
        "--exact",
        action="store_true",
        help="Match a complete value, ignoring outer whitespace",
    )
    parser.add_argument(
        "--label", help="Exact source label, including any bank or ENG suffix"
    )
    parser.add_argument(
        "--related",
        action="store_true",
        help="Find same-language name matches in other versions and titles for one selected name",
    )
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("Limit must be positive")
    if args.game == "exe2":
        args.game = "exe2j"
    games = [args.game] if args.game else [*GAMES, "rr1", "rr2", "rr3"]
    db = sqlite3.connect((ROOT / "index.sqlite").as_uri() + "?mode=ro", uri=True)
    results = (row for row in terms(db, games) if matches(row, args))
    if args.related:
        anchors = [row for row in results if row["field"] in ("name", "command")]
        if len(anchors) != 1:
            parser.error(
                f"Expected one name, found {len(anchors)}. Narrow the search with --game, --kind, --id or --label."
            )
        results = related(db, anchors[0])
    for row in itertools.islice(results, args.limit):
        print(json.dumps(row, ensure_ascii=False))
    db.close()


if __name__ == "__main__":
    main()
