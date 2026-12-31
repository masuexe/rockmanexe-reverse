#!/usr/bin/env python3
"""EXEGP (A89J): build the machine-readable navi sprite metadata.

This script reads only the ROM.  It writes
docs/exegp/samples/battle-assets/navi_descriptors.json with the two
20-byte-record descriptor tables that the R4-S01 battle uses.

  python3 scripts/exegp_battle_assets_metadata.py --rom ROM
  python3 scripts/exegp_battle_assets_metadata.py --rom ROM --check
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path

BASE = 0x08000000
GAME_CODE = "A89J"

# Both clusters were found from the live VRAM update queue at frame 2268
# (notes/battle-assets.md).  The record fields and counts are checked here.
NAVIS = {
    200: {"name": "ロックマン", "table": 0x084576E4, "count": 32, "tile_base_tile": 0x00},
    239: {"name": "ノーマルナビ", "table": 0x08563E34, "count": 23, "tile_base_tile": 0x10},
}
RECORD_SIZE = 20

FIELDS = [
    (0x00, "tile_offset", "u32", "relative to the record address; tile source address = record + this"),
    (0x04, "tile_bytes", "u32", "low 22 bits: raw 4bpp tile byte count"),
    (0x08, "chunk_bytes", "u16", "bytes in one upload chunk (0x80 = 4 tiles, 0x100 = 8 tiles)"),
    (0x0A, "copy_flags", "u16", "bit 0 direct copy; bits 3..7: destination tile step = ((v>>3)&31)<<8 bytes"),
    (0x0C, "palette_offset", "u32", "relative to the record address; palette block address = record + this"),
    (0x10, "palette_bytes", "u32", "byte length of the palette block (0x100 Rockman, 0x140 Normal)"),
]


def u16(rom, a):
    return struct.unpack_from("<H", rom, a - BASE)[0]


def u32(rom, a):
    return struct.unpack_from("<I", rom, a - BASE)[0]


def records(rom, navi_id):
    info = NAVIS[navi_id]
    out = []
    for i in range(info["count"]):
        rec = info["table"] + i * RECORD_SIZE
        f0 = u32(rom, rec)
        f1 = u32(rom, rec + 4)
        f2a = u16(rom, rec + 8)
        f2b = u16(rom, rec + 10)
        f3 = u32(rom, rec + 12)
        f4 = u32(rom, rec + 16)
        tile = rec + f0
        pal = rec + f3
        assert 0 < f0 < 0x400000 and 0 < f1 < 0x4000
        assert tile + min(f1, 0x2000) < 0x08000000 + len(rom)
        assert 0 < f3 < 0x400000 and 0 < f4 <= 0x400
        assert f2a and f2b & 1
        out.append({
            "index": i,
            "record": rec,
            "tile_offset": f0,
            "tile_source": tile,
            "tile_bytes": f1,
            "chunk_bytes": f2a,
            "copy_flags": f2b,
            "palette_offset": f3,
            "palette_block": pal,
            "palette_bytes": f4,
            "palette_first": pal + 12,
            "tile_tiles": f1 // 32,
        })
    return out


def build(rom, path):
    out = {
        "schema": "exegp-battle-assets-v1",
        "generated_by": "scripts/exegp_battle_assets_metadata.py",
        "game_code": GAME_CODE,
        "rom_sha256": hashlib.sha256(rom).hexdigest(),
        "record_size": RECORD_SIZE,
        "fields": [{"offset": o, "name": n, "type": t, "meaning": m} for o, n, t, m in FIELDS],
        "navi": {},
    }
    for navi_id, info in NAVIS.items():
        rs = records(rom, navi_id)
        out["navi"][str(navi_id)] = {
            "name": info["name"],
            "table": info["table"],
            "record_count": info["count"],
            "tile_base_tile": info["tile_base_tile"],
            "records": rs,
        }
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return out


def check(rom):
    said = []
    for navi_id, info in NAVIS.items():
        rs = records(rom, navi_id)
        assert [r["record"] for r in rs] == [info["table"] + 20 * i for i in range(info["count"])]
        assert all(rs[i]["tile_source"] < rs[i + 1]["tile_source"] for i in range(len(rs) - 1))
        assert all(rs[i]["palette_block"] < rs[i + 1]["palette_block"] for i in range(len(rs) - 1))
    r = records(rom, 200)[0]
    assert (r["tile_source"], r["tile_bytes"], r["chunk_bytes"], r["copy_flags"],
            r["palette_block"], r["palette_bytes"]) == (0x08457964, 0x400, 0x80, 0x21,
                                                          0x08457D58, 0x100)
    n = records(rom, 239)[0]
    assert (n["tile_source"], n["tile_bytes"], n["chunk_bytes"], n["copy_flags"],
            n["palette_block"], n["palette_bytes"]) == (0x08564000, 0x600, 0x100, 0x21,
                                                          0x085645F4, 0x140)
    said.append("The Rockman descriptor table is 32 x 20 bytes at 0x084576E4; record 0 is the idle frame.")
    said.append("The Normal Navi descriptor table is 23 x 20 bytes at 0x08563E34; record 0 is the idle frame.")
    return said


def main():
    ap = argparse.ArgumentParser(description="Build EXEGP navi sprite descriptor metadata")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    said = check(rom)
    if a.check:
        for s in said:
            print("  OK  " + s)
        print("[OK] exegp_battle_assets_metadata: %d assertions held" % len(said))
        return 0
    out = a.out or (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "samples"
                    / "battle-assets" / "navi_descriptors.json")
    build(rom, out)
    print("[OK] wrote %s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
