"""Synthetic tests. No local game data required."""

import sqlite3
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import sf_cn as sf


class TestFanIndex(unittest.TestCase):
    def test_lz10_overlap_and_length(self):
        self.assertEqual(
            sf.lz10(bytes.fromhex("10 06 00 00 20 41 42 10 01"), 6), b"ABABAB"
        )
        with self.assertRaises(ValueError):
            sf.lz10(bytes.fromhex("10 05 00 00"), 6)

    def test_banks_skip_sentinel(self):
        data = bytes.fromhex(
            "10 00 00 00 08 00 00 00 18 00 00 00 ff ff 00 00 04 00 06 00 41 e6 42 e6"
        )
        self.assertEqual(list(sf.archives(data)), [(0, [b"A\xe6", b"B\xe6"])])
        with self.assertRaises(ValueError):
            sf.scripts(bytes.fromhex("04 00 03 00"))

    def test_glyph_pages_and_newlines(self):
        table = sf.table("D000=甲\nE405=乙\nE9=\\n")
        self.assertEqual(
            sf.decode(bytes.fromhex("d0 00 e9 e4 05 e6"), 2, table), "甲\n乙"
        )
        self.assertEqual(
            sf.decode(bytes.fromhex("d0 00 e9 00 e4 05 e6 00"), 1, table), "甲\n乙"
        )
        self.assertEqual(sf.decode(bytes.fromhex("d0"), 1, table), "�")
        self.assertEqual(
            sf.decode(bytes.fromhex("d0 e6"), 2, {0xD0: "丙"}, False), "丙"
        )

    def test_option_terminator_does_not_end_message(self):
        self.assertEqual(
            sf.decode(bytes.fromhex("01 e6 eb 02 e6"), 2, {1: "是", 2: "否"}), "是\n否"
        )

    def test_join_requires_matching_japanese_in_numeric_order(self):
        labels = {"RR2_TEST_10": {"ja": "名前"}, "RR2_TEST_2": {"ja": "字"}}
        pairs = list(sf.align([(3, "字", "甲"), (14, "名前", "乙")], labels))
        self.assertEqual([r[-1] for r in pairs], ["RR2_TEST_2", "RR2_TEST_10"])
        pairs = list(sf.align([(3, "別", "甲"), (14, "⟨print⟩", "乙")], labels))
        self.assertEqual([r[-1] for r in pairs], [None, None])
        with self.assertRaises(ValueError):
            list(sf.align([(3, "字", "甲")], labels))

    def test_key(self):
        self.assertEqual(sf.key("甲　Ｖ[EX]"), sf.key("甲V<REPLACE  RR2_EX>"))
        self.assertEqual(sf.key("甲_CMD_insert_attackstar()"), "甲")
        self.assertNotEqual(sf.key("甲[EX]"), sf.key("甲[SP]"))

    def test_failed_build_preserves_previous_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            local = root / "sf-cn"
            local.mkdir()
            previous = local / "index.sqlite"
            previous.write_bytes(b"prior")
            sqlite3.connect(root / "index.sqlite").close()
            with (
                patch.object(sf, "ROOT", root),
                patch.object(sf, "LOCAL", local),
                self.assertRaises(FileNotFoundError),
            ):
                sf.build(SimpleNamespace(mods=root, originals=root))
            self.assertEqual(previous.read_bytes(), b"prior")


if __name__ == "__main__":
    unittest.main()
