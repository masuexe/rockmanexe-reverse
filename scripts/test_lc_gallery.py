"""Run with python3 scripts/test_lc_gallery.py. No Steam installation required."""

import io
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lc_gallery as gallery


def sample_terms(db, games):
    (game,) = games
    for i in range(1, {"exe4": 133, "exe5": 111, "exe6": 117}[game] + 1):
        record = {"id": i, "kind": "patch", "label": f"kaizou{i:03}a.msg"}
        number = 0 if game == "exe4" and i == 133 else i
        yield {
            **record,
            "field": "reader",
            "text": {
                "zh-Hans": f"改造编号{i:03}\n示例\n其他",
                "en": f"Mod Number {number:03}\nSample",
            },
        }
        if game != "exe4":
            yield {**record, "field": "name", "text": {"zh-Hans": f"名称{i}"}}


class GalleryTest(unittest.TestCase):
    def test_patch_mapping(self):
        with patch.object(gallery, "terms", sample_terms):
            by_pos = gallery.patches(None, gallery.SERIES)
        self.assertEqual(len(by_pos), 363)
        self.assertEqual(len({(r["game"], r["number"]) for r in by_pos.values()}), 361)
        for pos, number, printed in [
            (21, "021", "134-A021"),
            (181, "133", "134-B001"),
            (183, "121", "134-G001"),
            (288, "094", "136-B044"),
            (350, "001", "137-A001"),
            (420, "071", "137-B018"),
        ]:
            self.assertEqual(
                (by_pos[pos]["number"], by_pos[pos]["printed"]), (number, printed)
            )
        self.assertEqual(by_pos[181]["reader_heading"]["en"], "Mod Number 000")
        self.assertEqual(by_pos[21]["name"]["zh-Hans"], "示例")
        self.assertEqual(by_pos[288]["name"]["zh-Hans"], "名称94")
        self.assertEqual(
            sorted(i for i, r in by_pos.items() if r["printed"] == "136-D001"),
            [347, 348, 509, 510],
        )
        self.assertNotIn(182, by_pos)

    def test_bounds_and_unknown_directory(self):
        self.assertEqual(
            gallery.assets(2, "card", 21), {"full": 132, "icon": 643, "preview": 1155}
        )
        self.assertEqual(gallery.assets(1, "art", 367)["preview"], 1640)
        for position in (0, 512):
            with self.assertRaises(ValueError):
                gallery.assets(2, "card", position)
        with self.assertRaises(ValueError):
            gallery.directory(io.BytesIO(b"unknown"), 2)

    def test_export_reuses_file_and_rejects_conflict(self):
        header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">II", 128, 128)
        data = header + b"IEND\xaeB`\x82"
        row = {"entries": {"icon": 0}, "position": 1, "kind": "card", "volume": 2}

        def export(payload):
            gallery.images(
                io.BytesIO(payload), [(2, 0, len(payload))], row, ["icon"], True
            )

        with (
            tempfile.TemporaryDirectory() as tmp,
            patch.object(gallery, "ROOT", Path(tmp)),
        ):
            with self.assertRaises(ValueError):
                export(header)
            original_open = Path.open

            def interrupted_open(path, mode="r", *args, **kwargs):
                if mode in ("xb", "wb"):
                    with original_open(path, mode, *args, **kwargs) as fp:
                        fp.write(data[:8])
                    raise OSError("interrupted write")
                return original_open(path, mode, *args, **kwargs)

            with patch.object(Path, "open", interrupted_open):
                with self.assertRaisesRegex(OSError, "interrupted write"):
                    export(data)
            self.assertFalse(any(p.is_file() for p in Path(tmp).rglob("*")))
            export(data)
            export(data)
            dest = Path(row["files"]["icon"])
            self.assertEqual(dest.read_bytes(), data)
            dest.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                export(data)
            self.assertEqual(dest.read_bytes(), b"changed")


if __name__ == "__main__":
    unittest.main()
