#!/usr/bin/env python3
"""Look up local Legacy Collection art and printed cards. See docs/research/lc-gallery.md."""

import argparse
import hashlib
import json
import sqlite3
import struct
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from lc_terms import terms
from lc_text import ROOT, STEAM

# sha256 of the count and directory only. Positional joins require a known layout.
DIRECTORIES = {
    1: (3033, "f9de2524f5fc3cb6d997638ec08dee3908351d84efbc6b17d8f9f4d79ae1ecd7"),
    2: (4729, "fe99f4b5d737d520f6c31166c96231e1ff135cbf7c696ae5e00adbe02db396af"),
}
# (volume, family) -> count and zero-based starts of the three PNG runs.
RUNS = {
    (1, "art"): (534, 202, 736, 1274),
    (2, "art"): (578, 1719, 2297, 2879),
    (2, "card"): (511, 112, 623, 1135),
}
SIZES = {"full": (1920, 1080), "icon": (128, 128), "preview": (800, 450)}
# First card position (1-based), count, first reader ID, prefix on the card.
# The printed sequence restarts with each prefix. Bass Cross has two images per game.
SERIES = {
    "exe4": [
        (1, 30, 1, "134-A"),
        (31, 30, 31, "134-D"),
        (61, 30, 61, "134-E"),
        (91, 30, 91, "134-F"),
        (183, 12, 121, "134-G"),
        (181, 1, 133, "134-B"),
    ],
    "exe5": [
        (195, 50, 1, "136-A"),
        (245, 50, 51, "136-B"),
        (337, 10, 101, "136-C"),
        (347, 1, 111, "136-D"),
        (348, 1, 111, "136-D"),
    ],
    "exe6": [
        (350, 53, 1, "137-A"),
        (403, 53, 54, "137-B"),
        (499, 10, 107, "137-C"),
        (509, 1, 117, "136-D"),
        (510, 1, 117, "136-D"),
    ],
}


def directory(stream, volume):
    count, fingerprint = DIRECTORIES[volume]
    raw = stream.read(4 + 12 * count)
    if hashlib.sha256(raw).hexdigest() != fingerprint:
        raise ValueError(
            f"Unrecognized Vol. {volume} directory. Recheck positions before use."
        )
    entries = list(struct.iter_unpack("<III", raw[4:]))
    if stream.seek(0, 2) != sum(entries[-1][1:]):
        raise ValueError(f"Unexpected length for Vol. {volume}")
    return entries


def assets(volume, kind, position):
    count, full, icon, preview = RUNS[volume, kind]
    if not 1 <= position <= count:
        raise ValueError(f"Invalid {kind} position {position} for Vol. {volume}")
    return {
        "full": full + position - 1,
        "icon": icon + position - 1,
        "preview": preview + position - 1,
    }


def patches(db, games):
    by_position = {}
    for game in games:
        records = {
            (r["id"], r["field"]): r for r in terms(db, [game]) if r["kind"] == "patch"
        }
        for start, count, first, prefix in SERIES[game]:
            for i in range(count):
                number = first + i
                reader = records[number, "reader"]
                messages = reader["text"]
                if messages["zh-Hans"].splitlines()[0] != f"改造编号{number:03}":
                    raise ValueError(
                        f"Reader number mismatch: {game} {reader['label']}"
                    )
                if game == "exe4" and any(
                    len(m.splitlines()) < 2 for m in messages.values()
                ):
                    raise ValueError(f"Missing name in {reader['label']}")
                if game == "exe4":
                    names = {
                        lang: msg.splitlines()[1].strip()
                        for lang, msg in messages.items()
                    }
                else:
                    names = {
                        lang: "".join(msg.splitlines()).strip()
                        for lang, msg in records[number, "name"]["text"].items()
                    }
                by_position[start + i] = {
                    "game": game,
                    "number": f"{number:03}",
                    "name": names,
                    "printed": f"{prefix}{i + 1:03}",
                    "reader": reader["label"],
                    "reader_heading": {
                        k: v.splitlines()[0] for k, v in messages.items()
                    },
                }
    return by_position


def export_png(dest, raw):
    if not dest.exists():
        # Publish a complete file without replacing a concurrent export.
        with TemporaryDirectory(dir=dest.parent) as tmp:
            staged = Path(tmp) / dest.name
            staged.write_bytes(raw)
            try:
                dest.hardlink_to(staged)
                return
            except FileExistsError:
                pass
    if dest.read_bytes() != raw:
        raise ValueError(f"Existing file differs: {dest}")


def images(stream, entries, row, sizes, export):
    for size in sizes:
        index = row["entries"][size]
        key, offset, length = entries[index]
        stream.seek(offset)
        raw = stream.read(length if export else 24)
        dims = SIZES[size]
        # Two preview entries are themselves 1080p in the Vol. 1 archive.
        if size == "preview" and row["volume"] == 1 and index in (1640, 1642):
            dims = SIZES["full"]
        if (
            raw[:8] != b"\x89PNG\r\n\x1a\n"
            or raw[12:16] != b"IHDR"
            or raw[16:24] != struct.pack(">II", *dims)
        ):
            raise ValueError(f"Unexpected image header at entry {index}")
        if export:
            if len(raw) != length or not raw.endswith(b"IEND\xaeB`\x82"):
                raise ValueError(f"Incomplete PNG at entry {index}")
            folder = ROOT / "gallery" / f"vol{row['volume']}" / row["kind"] / size
            folder.mkdir(parents=True, exist_ok=True)
            dest = folder / f"{row['position']:04}-{key:08x}.png"
            export_png(dest, raw)
            row.setdefault("files", {})[size] = str(dest)


def find(args):
    cards = {}
    if args.kind == "patch":
        db = sqlite3.connect((ROOT / "index.sqlite").as_uri() + "?mode=ro", uri=True)
        try:
            cards = patches(db, [args.game] if args.game else SERIES)
        finally:
            db.close()
    kind = "card" if args.kind == "patch" else args.kind
    sizes = SIZES if args.size == "all" else [args.size]
    for (volume, group), (count, *_) in RUNS.items():
        if group != kind or args.volume not in (None, volume):
            continue
        path = (
            args.steam
            / f"MegaMan_BattleNetwork_LegacyCollection_Vol{volume}/launcher/data/vol{volume}.dat"
        )
        with path.open("rb") as stream:
            entries = directory(stream, volume)
            for pos in range(1, count + 1):
                if args.position not in (None, pos):
                    continue
                row = {
                    "volume": volume,
                    "kind": kind,
                    "position": pos,
                    "entries": assets(volume, kind, pos),
                }
                if args.kind == "patch":
                    if pos not in cards:
                        continue
                    row.update(cards[pos])
                    if args.number is not None and args.number != int(row["number"]):
                        continue
                    if args.printed and args.printed.upper() != row["printed"]:
                        continue
                    if args.term and not any(
                        args.term.casefold() in v.casefold()
                        for v in row["name"].values()
                    ):
                        continue
                images(stream, entries, row, sizes, args.export)
                yield row


def browse(rows, kind):
    folder = ROOT / "gallery"
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    items = []
    games = set()
    for row in rows:
        volume, pos = row["volume"], row["position"]
        game = row.get("game", f"Vol. {volume}").upper()
        games.add(game)
        names = row.get("name", {})
        label = f"{game} · {pos:03}"
        title = "卡图" if kind == "card" else "插画"
        info = f"Vol. {volume} · 资源组内序号 {pos:03}"
        if kind == "patch":
            title = names["zh-Hans"]
            label = f"{game} No.{row['number']}"
            info = f"卡面 ID {row['printed']} · 资源组内序号 {pos:03}"
            if row["game"] == "exe4" and row["number"] == "133":
                info += " · 卡面标为 000"
        words = " ".join(
            [label, row.get("printed", ""), title, *names.values()]
        ).lower()
        files = row["files"]
        image = Path(files["preview"]).relative_to(folder).as_posix()
        link = Path(files.get("full", files["preview"])).relative_to(folder).as_posix()
        items.append(
            f'<a href="{link}" target="_blank" rel="noopener" data-game="{game}" data-search="{escape(words)}">'
            f'<img loading="lazy" width="800" height="450" alt="{escape(title)}" src="{image}">'
            f"<b><em>{label}</em>{escape(title)}</b><small>{info}</small></a>"
        )
    options = "".join(f"<option>{game}</option>" for game in sorted(games))
    if kind != "patch":
        template = template.replace(
            "搜索卡名、改造编号或卡面 ID", "搜索卷次或资源组内序号"
        )
    page = folder / f"{kind}.html"
    page.write_text(
        template.replace("<!-- games -->", options).replace(
            "<!-- items -->", "\n".join(items)
        ),
        encoding="utf-8",
    )
    print(page)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "term", nargs="?", help="substring in a localized patch card name"
    )
    parser.add_argument("--game", choices=SERIES)
    parser.add_argument(
        "--number", type=int, help="Simplified Chinese reader number, e.g. 021"
    )
    parser.add_argument("--printed", help="ID printed on the image, e.g. 134-A021")
    parser.add_argument("--kind", choices=("patch", "card", "art"), default="patch")
    parser.add_argument("--volume", type=int, choices=(1, 2))
    parser.add_argument(
        "--position", type=int, help="one-based position in this archive group"
    )
    parser.add_argument("--size", choices=(*SIZES, "all"), default="full")
    parser.add_argument(
        "--export", action="store_true", help="copy matching PNGs to private/lc/gallery"
    )
    parser.add_argument(
        "--browse",
        action="store_true",
        help="build the full local HTML catalog for this kind (previews by default)",
    )
    parser.add_argument("--steam", type=Path, default=STEAM)
    args = parser.parse_args()
    if args.kind != "patch" and any(
        x is not None for x in (args.term, args.game, args.number, args.printed)
    ):
        parser.error("Use name, game or number filters with --kind patch only")
    if args.volume == 1 and args.kind != "art":
        parser.error("Vol. 1 contains the art group only")
    if args.browse:
        if any(
            x is not None
            for x in (
                args.term,
                args.game,
                args.number,
                args.printed,
                args.position,
                args.volume,
            )
        ):
            parser.error("Use --browse with --kind only, then search in the catalog")
        args.size = "all" if args.export else "preview"
        args.export = True
    try:
        if args.browse:
            browse(find(args), args.kind)
            return
        found = False
        for row in find(args):
            print(json.dumps(row, ensure_ascii=False))
            found = True
        if not found:
            parser.exit(1, "No matching gallery entry.\n")
    except (OSError, sqlite3.Error, KeyError, ValueError) as exc:
        parser.exit(2, f"Gallery lookup failed: {exc}\n")


if __name__ == "__main__":
    main()
