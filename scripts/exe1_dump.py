#!/usr/bin/env python3
"""EXE1 (AREE / AREJ) dual-ROM table dumper and cross-verification tool.

Zero external dependencies. Reuses rom_re.py ROM resolution.

Usage:
  python3 scripts/exe1_dump.py --verify
  python3 scripts/exe1_dump.py --chips
  python3 scripts/exe1_dump.py --pas
  python3 scripts/exe1_dump.py --songs
  python3 scripts/exe1_dump.py --dump-chips /path/to/out.json
"""

import argparse
import json
import struct
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import rom_re  # noqa: E402

PROFILES = {
    "AREE": {
        "r10": 0x0800046C,
        "chip_table": 0x08007D70,
        "pa_root": 0x0807CBB4,
        "sprites": 0x08012690,
        "portraits": 0x08012B20,
        "chip_names": 0x0869D57C,
        "mplay_table": 0x080A0F9C,
        "song_table": 0x080A111C,
        "stage_field_tiles": 0x08004F7C,
        "panel_blocks": 0x0800666C,
        "bg_battle": 0x0801323C,
        "em00atk_jt": 0x08057698,
        "dim_jt": 0x080063E0,
    },
    "AREJ": {
        "r10": 0x0800045C,
        "chip_table": 0x08007D3C,
        "pa_root": 0x0807C910,
        "sprites": 0x08012614,
        "portraits": 0x08012AA4,
        "chip_names": 0x0869B6D4,
        "mplay_table": 0x080A0D7C,
        "song_table": 0x080A0EFC,
        "stage_field_tiles": 0x08004F6C,
        "panel_blocks": 0x0800665C,
        "bg_battle": 0x080131C0,
        "em00atk_jt": 0x08057440,
        "dim_jt": 0x080063D0,
    },
}

ELEMENTS = ["Null", "Elec", "Fire", "Aqua", "Wood"]

# JP katakana table for 0x0B..0x5D (verified against AREJ DialogueFont & ChipNames)
JP_KANA = (
    "アイウエオカキクケコサシスセソタチツテト"
    "ナニヌネノハヒフヘホマミムメモヤユヨ"
    "ラリルレロワヰヱヲン"
    "ガギグゲゴザジズゼゾダヂヅデドバビブベボパピプペポ"
    "ァィゥェォッャュョヮ"
)
JP_HIRA = (
    "あいうえおかきくけこさしすせそたちつてと"
    "なにぬねのはひふへほまみむめもやゆよ"
    "らりるれろわをん"
    "がぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽ"
    "ぁぃぅぇぉっゃゅょ"
)


def decode_text(rom: rom_re.GbaRom, tbl_addr: int, idx: int, is_jp: bool) -> str:
    base = rom.map_addr(tbl_addr)
    rel = struct.unpack_from("<H", rom.data, base + idx * 2)[0]
    p = base + rel
    out = []
    while p < len(rom.data):
        b = rom.data[p]
        p += 1
        if b == 0xE7:
            break
        if b == 0x00:
            out.append(" ")
        elif 0x01 <= b <= 0x0A:
            out.append(chr(ord("0") + b - 1))
        elif b == 0x5E:
            out.append("ー" if is_jp else "-")
        elif 0x5F <= b <= 0x78:
            out.append(chr(ord("A") + b - 0x5F))
        elif 0x79 <= b <= 0x92:
            out.append(chr(ord("a") + b - 0x79))
        elif is_jp and 0x0B <= b <= 0x5D:
            k = b - 0x0B
            out.append(JP_KANA[k] if k < len(JP_KANA) else f"<{b:02X}>")
        elif is_jp and 0x93 <= b <= 0xE4:
            k = b - 0x93
            out.append(JP_HIRA[k] if k < len(JP_HIRA) else f"<{b:02X}>")
        elif b in (0xE5, 0xE6):
            arg = rom.data[p]
            p += 1
            out.append(f"<{b:02X}:{arg:02X}>")
        else:
            out.append(f"<{b:02X}>")
    return "".join(out)


def fmt_codes(codes: list[int]) -> str:
    return "".join(chr(ord("A") + c) for c in codes if c != 0xFF) or "-"


def read_chips(rom: rom_re.GbaRom, code: str):
    prof = PROFILES[code]
    is_jp = code == "AREJ"
    base = rom.map_addr(prof["chip_table"])
    chips = []
    for i in range(240):
        off = base + i * 0x1C
        c0, c1, c2, c3, c4, elem, fam, sub, rar, lib, sort_k, atk, unu, icon_p, art_p, pal_p = struct.unpack_from(
            "<9BBHHH3I", rom.data, off
        )
        codes = [c0, c1, c2, c3, c4]
        chips.append({
            "id": i,
            "name": decode_text(rom, prof["chip_names"], i, is_jp),
            "codes": codes,
            "codes_str": fmt_codes(codes),
            "element": elem,
            "element_name": ELEMENTS[elem] if elem < len(ELEMENTS) else f"UNK({elem})",
            "family": fam,
            "family_idx": fam // 4,
            "subfamily": sub,
            "rarity": rar,
            "library_num": lib,
            "sort_key": sort_k,
            "attack": atk,
            "unused": unu,
            "icon_ptr": f"0x{icon_p:08X}",
            "art_ptr": f"0x{art_p:08X}",
            "pal_ptr": f"0x{pal_p:08X}",
        })
    return chips


def read_pas(rom: rom_re.GbaRom, code: str):
    prof = PROFILES[code]
    ptrs = [rom.u32(prof["pa_root"] + i * 4) for i in range(3)]
    all_pas = []
    for count_chips, tbl_addr in zip([3, 4, 5], ptrs):
        off = rom.map_addr(tbl_addr)
        stride = count_chips * 2 + 2
        idx = 0
        while True:
            first = struct.unpack_from("<H", rom.data, off)[0]
            if (first & 0xFF) == 0xFF:
                break
            vals = struct.unpack_from(f"<{count_chips + 1}H", rom.data, off)
            ingredients = [
                {"chip_id": v & 0xFF, "code": chr(ord("A") + (v >> 8))}
                for v in vals[:-1]
            ]
            all_pas.append({
                "kind_chips": count_chips,
                "index": idx,
                "ingredients": ingredients,
                "output_id": vals[-1],
            })
            off += stride
            idx += 1
    return ptrs, all_pas


def read_sprites(rom: rom_re.GbaRom, code: str):
    prof = PROFILES[code]
    sprites = [rom.u32(prof["sprites"] + i * 4) for i in range(345)]
    portraits = [rom.u32(prof["portraits"] + i * 4) for i in range(53)]
    return sprites, portraits


def read_songs(rom: rom_re.GbaRom, code: str):
    prof = PROFILES[code]
    base = rom.map_addr(prof["song_table"])
    songs = []
    for i in range(238):
        hdr, ply, _ = struct.unpack_from("<IHH", rom.data, base + i * 8)
        songs.append({"id": i, "header": hdr, "player": ply})
    return songs


def require(cond: bool, msg: str):
    if not cond:
        raise RuntimeError(msg)


def verify_dual():
    us = rom_re.GbaRom(rom_re.resolve_rom("exe1", None, "AREE"))
    jp = rom_re.GbaRom(rom_re.resolve_rom("exe1", None, "AREJ"))
    require(us.code == "AREE" and jp.code == "AREJ", f"Unexpected ROM codes: {us.code}, {jp.code}")

    # 1. ChipTable parity & pointer bounds
    us_chips = read_chips(us, "AREE")
    jp_chips = read_chips(jp, "AREJ")
    for uc, jc in zip(us_chips, jp_chips):
        for k in ("codes", "element", "family", "subfamily", "rarity", "library_num", "attack", "unused"):
            require(uc[k] == jc[k], f"Chip {uc['id']} field {k} mismatch: US={uc[k]} JP={jc[k]}")
        for rom, c in ((us, uc), (jp, jc)):
            for pk in ("icon_ptr", "art_ptr", "pal_ptr"):
                addr = int(c[pk], 16)
                off = rom.map_addr(addr)
                require(0 <= off < len(rom.data), f"Invalid {pk}={c[pk]} on chip {c['id']}")
    print("[OK] ChipTable: 240 x 0x1C B entries match gameplay fields & valid pointers across AREE/AREJ")

    # 2. ProgramAdvanceTable parity
    us_ptrs, us_pas = read_pas(us, "AREE")
    jp_ptrs, jp_pas = read_pas(jp, "AREJ")
    require(len(us_pas) == 82 and us_pas == jp_pas, f"PA mismatch: US={len(us_pas)} JP={len(jp_pas)}")
    counts = {n: sum(1 for p in us_pas if p["kind_chips"] == n) for n in (3, 4, 5)}
    require(counts == {3: 41, 4: 7, 5: 34}, f"Unexpected PA counts: {counts}")
    print(f"[OK] ProgramAdvanceTable: 82 recipes ({counts}) match 100% across AREE/AREJ")

    # 3. Sprites & Portraits
    for rom, code in ((us, "AREE"), (jp, "AREJ")):
        sp, pt = read_sprites(rom, code)
        require(pt == sp[292:345], f"{code} PortraitPointers != Sprites[292..344]")
        lz_cnt = 0
        for idx, raw_ptr in enumerate(sp):
            comp = bool(raw_ptr & 0x80000000)
            addr = raw_ptr & 0x7FFFFFFF
            off = rom.map_addr(addr)
            if comp:
                lz_cnt += 1
                require(rom.data[off] == 0x10, f"{code} sprite {idx} expected LZ77 0x10 at +0")
            else:
                hdr = rom.u32(addr)
                require(((hdr >> 16) & 0xFF) == 0x01, f"{code} sprite {idx} hdr={hdr:#x}")
        require(lz_cnt == 83, f"{code} compressed count={lz_cnt}")
    print("[OK] Sprites: 345 entries (262 raw + 83 LZ77) & 53 portraits valid across AREE/AREJ")

    # 4. M4A Song Table
    us_songs = read_songs(us, "AREE")
    jp_songs = read_songs(jp, "AREJ")
    for s_us, s_jp in zip(us_songs, jp_songs):
        require(s_us["player"] == s_jp["player"], f"Song {s_us['id']} player mismatch")
        us.map_addr(s_us["header"])
        jp.map_addr(s_jp["header"])
    dummy_hdr_us = us_songs[0x17]["header"]
    require(all(s["header"] == dummy_hdr_us for s in us_songs[0x17:0x64]), "Expected dummy songs at 0x17..0x63")
    require(all(s["header"] != dummy_hdr_us for s in us_songs[0x64:]), "Expected valid SFX songs at 0x64..")
    print("[OK] M4A gSongTable: 238 entries (23 BGM, 77 dummy, 138 SFX) valid across AREE/AREJ")

    # 5. Master table pointer checks
    for rom, code in ((us, "AREE"), (jp, "AREJ")):
        prof = PROFILES[code]
        for i in range(32):
            val = rom.u32(prof["r10"] + i * 4)
            require((0x02000000 <= val < 0x02040000) or (0x03000000 <= val < 0x03008000), f"{code} r10[{i}]={val:#x}")
        for i in range(30):
            require(bool(rom.u32(prof["em00atk_jt"] + i * 4) & 1), f"{code} em00atk[{i}] not Thumb")
        for i in range(52):
            require(bool(rom.u32(prof["dim_jt"] + i * 4) & 1), f"{code} dim[{i}] not Thumb")
        for i in range(17):
            src = rom.u32(prof["stage_field_tiles"] + i * 12)
            rom.map_addr(src)
            rom.map_addr(rom.u32(prof["panel_blocks"] + i * 4))
            rom.map_addr(rom.u32(prof["bg_battle"] + i * 12))
    print("[OK] Master pointers (r10[32], em00atk[30], dim[52], stages/panels/bgs[17]) verified in AREE/AREJ")


def main():
    p = argparse.ArgumentParser(description="EXE1 dual-ROM dumper & cross-verifier")
    p.add_argument("--verify", action="store_true", help="Cross-verify AREE vs AREJ tables and pointers")
    p.add_argument("--chips", action="store_true", help="Print decoded ChipTable (AREE + AREJ)")
    p.add_argument("--pas", action="store_true", help="Print decoded Program Advance recipes")
    p.add_argument("--songs", action="store_true", help="Print M4A song table summary")
    p.add_argument("--dump-chips", help="Write full ChipTable + PA JSON to path")
    args = p.parse_args()

    if args.verify:
        verify_dual()

    us = rom_re.GbaRom(rom_re.resolve_rom("exe1", None, "AREE"))
    jp = rom_re.GbaRom(rom_re.resolve_rom("exe1", None, "AREJ"))
    us_chips = read_chips(us, "AREE")
    jp_chips = read_chips(jp, "AREJ")
    _, pas = read_pas(us, "AREE")

    if args.chips:
        for u, j in zip(us_chips, jp_chips):
            print(
                f"{u['id']:3d} lib={u['library_num']:3d} {u['name']:10s} ({j['name']:10s}) "
                f"codes={u['codes_str']:5s} elem={u['element_name']:4s} fam={u['family_idx']:2d}({u['family']:#04x}) "
                f"sub={u['subfamily']:2d} rar={u['rarity']} atk={u['attack']:4d}"
            )

    if args.pas:
        for pa in pas:
            parts = " + ".join(f"{us_chips[g['chip_id']]['name']} {g['code']}" for g in pa["ingredients"])
            out_n = us_chips[pa["output_id"]]["name"]
            print(f"[{pa['kind_chips']}-chip #{pa['index']:2d}] {parts} -> {pa['output_id']} ({out_n})")

    if args.songs:
        for s in read_songs(us, "AREE"):
            kind = "BGM" if s["id"] <= 0x16 else ("DUMMY" if s["id"] <= 0x63 else "SFX")
            print(f"0x{s['id']:02X} ({s['id']:3d}) [{kind:5s}] ply={s['player']:2d} hdr=0x{s['header']:08X}")

    if args.dump_chips:
        for u, j in zip(us_chips, jp_chips):
            u["jp_name"] = j["name"]
        payload = {"chips": us_chips, "pas": pas}
        Path(args.dump_chips).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        print(f"Wrote {len(us_chips)} chips and {len(pas)} PAs to {args.dump_chips}")


if __name__ == "__main__":
    main()
