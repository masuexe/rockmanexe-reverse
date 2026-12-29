"""Run with python3 scripts/test_lc_diff.py. No game files required."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import lc_diff as diff


def run_query(*args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        status = diff.main(args)
    return status, [json.loads(line) for line in output.getvalue().splitlines()]


class QueryTest(unittest.TestCase):
    def test_index(self):
        images = diff.baselines()
        self.assertEqual(len(images), 20)
        by_code = {r["code"]: r for r in images}
        self.assertEqual(len(by_code), len(images))
        for r in images:
            self.assertIn((r["game"], r["code"]), diff.rom_re.ROM_CANDIDATES)
            for key in ("lc_sha1", "retail_sha1"):
                self.assertRegex(r[key], "^[a-f0-9]{40}$")
        ids = set()
        for r in diff.findings():
            self.assertNotIn(r["id"], ids)
            ids.add(r["id"])
            self.assertIn(r["status"], diff.STATUSES)
            self.assertTrue((diff.rom_re.REPO_ROOT / r["source"]).is_file())
            if "native" in r:
                self.assertRegex(r["exe_sha256"], "^[a-f0-9]{64}$")
                self.assertEqual(
                    set(r["native"]), {site["code"] for site in r["sites"]}
                )
            for site in r["sites"]:
                image = by_code[site["code"]]
                self.assertEqual(
                    (image["game"], image["build"]), (r["game"], r["build"])
                )
                start = int(site["addr"], 16)
                self.assertGreaterEqual(start, 0x08000000)
                self.assertGreater(site["size"], 0)
                self.assertLessEqual(start + site["size"], 0x08800000)

    def test_stats(self):
        status, rows = run_query("stats")
        self.assertEqual(status, 0)
        self.assertEqual(sum(r["images"] for r in rows), 20)
        self.assertEqual(sum(r["retail_matches"] for r in rows), 19)
        _, rows = run_query("roms", "exe2", "--code", "ae2j")
        self.assertFalse(rows[0]["snapshot_matches_retail"])

    def test_search_and_evidence(self):
        for term in ("tOrNaDo", "龙卷风", "トルネード"):
            _, rows = run_query("search", "exe6", term)
            self.assertEqual(
                {r["status"] for r in rows}, {"reported", "unchanged", "verified"}
            )
        _, rows = run_query("list", "exe6", "--kind", "bugfix", "--verified")
        self.assertEqual([r["id"] for r in rows], ["tornado-host"])
        _, rows = run_query("list", "exe4", "--verified", "--layer", "resource")
        self.assertEqual([r["id"] for r in rows], ["reader-039-068"])

    def test_lookup(self):
        for term in ("battlemodeMAIN", "0x08005825", "sub_800581C"):
            _, rows = run_query("lookup", "exe2", term, "--status", "located")
            self.assertEqual([r["id"] for r in rows], ["battle-mode-calls"])
        self.assertEqual(run_query("lookup", "exe2", "0x08005826")[1], [])
        self.assertEqual(
            run_query("lookup", "exe2", "0x08005822", "--code", "AE2E")[1], []
        )
        _, rows = run_query("lookup", "exe4", "ApplyCard068_MegEnBom", "--code", "B4WJ")
        self.assertEqual({s["code"] for s in rows[0]["sites"]}, {"B4WJ"})

    def test_native_lookup(self):
        for addr in ("rva:0x01E96A20", "RVA:1e96bc3", "rva:1e96bd3"):
            _, rows = run_query("lookup", "exe6", addr, "--code", "BR5J")
            self.assertEqual([r["id"] for r in rows], ["tornado-host"])
            self.assertEqual(set(rows[0]["native"]), {"BR5J"})
        for addr in ("rva:1e96bd4", "0x01E96BC3", "rva:28a39c3"):
            self.assertEqual(run_query("lookup", "exe6", addr, "--code", "BR5J")[1], [])
        _, rows = run_query("lookup", "exe6", "0x080CD8B6", "--layer", "host")
        self.assertEqual(rows[0]["native"]["BR6J"]["rva"], "0x028A39C3")

    def test_pulse_timing(self):
        for addr in ("rva:21040c1", "rva:2ad9f98", "0x080F5292", "0x080F3F62"):
            _, rows = run_query("lookup", "exe6", addr, "--layer", "host")
            self.assertEqual([r["id"] for r in rows], ["elecpulse2-hold"])
        self.assertEqual(run_query("lookup", "exe6", "rva:21041a9")[1], [])
        _, rows = run_query("search", "exe6", "電氣脈衝2", "--verified")
        self.assertEqual({r["layer"] for r in rows}, {"rom", "host"})

    def test_executable_version(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "MegaMan_BattleNetwork_LegacyCollection_Vol2/exe"
            folder.mkdir(parents=True)
            exe = folder / "MMBN_LC2.exe"
            args = ["lookup", "exe6", "rva:01e96bc3", "--steam", temp, "--check"]
            with (
                contextlib.redirect_stderr(io.StringIO()),
                self.assertRaises(SystemExit) as err,
            ):
                run_query(*args)
            self.assertEqual(err.exception.code, 2)
            exe.write_bytes(b"updated")
            status, rows = run_query(*args)
            self.assertEqual(status, 1)
            self.assertFalse(rows[0]["matches_exe"])
            self.assertNotIn("native", rows[0])
            self.assertIn("warning", rows[0])
            row = next(r for r in diff.findings("exe6") if r["id"] == "tornado-host")
            row["exe_sha256"] = hashlib.sha256(b"updated").hexdigest()
            self.assertTrue(diff.check_executable(row, Path(temp))["matches_exe"])
            self.assertEqual(run_query("lookup", "exe6", "rva:0", "--check"), (1, []))

    def test_bad_code(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            diff.main(["roms", "exe2", "--code", "BR6J"])


class ComparisonTest(unittest.TestCase):
    def test_runs(self):
        result = diff.differences(bytes(36), b"\1\1\0" * 12)
        self.assertEqual(result["different_bytes"], 24)
        self.assertEqual(result["runs"], 12)
        self.assertEqual(result["first_ranges"][0], {"addr": "0x08000000", "size": 2})
        result = diff.differences(bytes(41), b"\1\0" * 20 + b"\1")
        self.assertEqual(result["runs"], 21)
        self.assertEqual(len(result["first_ranges"]), 16)

    def test_install_and_local_are_separate(self):
        with tempfile.TemporaryDirectory() as temp:
            steam = Path(temp)
            folder = steam / "MegaMan_BattleNetwork_LegacyCollection_Vol2/exe/data"
            folder.mkdir(parents=True)
            image = bytearray(0x800000)
            image[172:176] = b"BR6J"
            with ZipFile(folder / "exe6f.dat", "w", ZIP_DEFLATED) as z:
                z.writestr("exe6f/rom_f.srl", image)
            rom = steam / "sample.gba"
            rom.write_bytes(image)
            status, rows = run_query(
                "roms", "--steam", temp, "--code", "BR6J", "--rom", str(rom)
            )
            self.assertEqual(status, 1)
            self.assertFalse(rows[0]["matches_snapshot"])
            self.assertFalse(rows[0]["local_matches_retail"])
            self.assertEqual(rows[0]["different_bytes"], 0)
            record = {**rows[0], "lc_sha1": hashlib.sha1(image).hexdigest()}
            image[175] = ord("E")
            rom.write_bytes(image)
            with self.assertRaises(ValueError):
                diff.check_image(record, steam, rom)


if __name__ == "__main__":
    unittest.main()
