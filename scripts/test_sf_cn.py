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

    def test_red_joker_shift_and_sparse_slots(self):
        names = {0: {"ja": "甲", "zh-Hans": "乙"}}
        entries = [{"index": 0, "text": "　"}, {"index": 1, "text": "丙"}]
        for group in ("TEAMNAME", "REASONNAME"):
            (row,) = sf.rr3_static(entries, group, names)
            self.assertEqual(row, (1, group, "丙", "甲", f"RR3_{group}_0", "乙", 0))
        with self.assertRaisesRegex(ValueError, "slot mismatch"):
            list(sf.rr3_static(entries, "CARDNAME", names))
        (row,) = sf.rr3_static(entries, "CARDNAME", {1: names[0]})
        self.assertEqual(row[4], "RR3_CARDNAME_1")

    def test_red_joker_does_not_drop_suffixes(self):
        entries = [
            {"index": 0, "text": "甲{25c7}", "clean": "甲"},
            {"index": 1, "text": "乙嵐", "clean": "乙嵐"},
        ]
        names = {
            i: {"ja": "例", "zh-Hans": name}
            for i, name in enumerate(["甲", "乙<REPLACE  RR3_V2>"])
        }
        rows = list(sf.rr3_static(entries, "EMNAME", names))
        self.assertEqual([row[2] for row in rows], ["甲{25c7}", "乙嵐"])
        self.assertTrue(all(row[-1] for row in rows))

    def test_red_joker_import_uses_clean_dialogue_and_lc_name(self):
        import json
        from contextlib import closing

        with (
            tempfile.TemporaryDirectory() as tmp,
            closing(sqlite3.connect(":memory:")) as db,
        ):
            db.execute("create table corpus(game,label,lang,text)")
            db.executemany(
                "insert into corpus values ('rr3',?,?,?)",
                [
                    ("RR3_CARDNAME_0", "ja", "例"),
                    ("RR3_CARDNAME_0", "zh-Hans", "乙"),
                    ("RR3_CARDNAME_ENG_0", "ja", "別"),
                ],
            )
            db.execute(
                "create table fan(game,bank,slot,category,fan,ja,label,official,unresolved)"
            )
            path = Path(tmp) / "text_data.json"
            block = {
                "count": 1,
                "entries": [{"index": 0, "text": "甲", "clean": "正文"}],
            }
            files = {
                f"mess_{name}.bin": {"blocks": [block]} for name in ("battle", "static")
            }
            with (
                patch.object(sf, "RR3_FILES", {"battle", "static"}),
                patch.object(sf, "RR3_TABLES", ("CARDNAME",)),
            ):
                path.write_text(json.dumps({"rom": "红色鬼牌.nds", "files": files}))
                sf.import_red_joker(db, db, path)
                self.assertEqual(
                    db.execute(
                        "select bank,fan,label from fan order by bank"
                    ).fetchall(),
                    [
                        ("redjoker/battle/0", "正文", None),
                        ("redjoker/static/0", "甲", "RR3_CARDNAME_0"),
                    ],
                )
                path.write_text(json.dumps({"rom": "黑色王牌.nds", "files": files}))
                with self.assertRaisesRegex(ValueError, "Red Joker"):
                    sf.import_red_joker(db, db, path)

    def test_red_joker_missing_on_rebuild_keeps_previous_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            local = root / "sf-cn"
            local.mkdir()
            old = sqlite3.connect(local / "index.sqlite")
            old.execute("create table fan(game)")
            old.execute("insert into fan values(3)")
            old.commit()
            old.close()
            sqlite3.connect(root / "index.sqlite").close()
            previous = (local / "index.sqlite").read_bytes()
            with (
                patch.object(sf, "ROOT", root),
                patch.object(sf, "LOCAL", local),
                patch.object(sf, "populate"),
                self.assertRaisesRegex(FileNotFoundError, "--rr3-json"),
            ):
                sf.build(SimpleNamespace(mods=root, originals=root, rr3_json=None))
            self.assertEqual((local / "index.sqlite").read_bytes(), previous)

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
