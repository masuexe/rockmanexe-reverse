#!/usr/bin/env python3
"""Clean-room NDS ROM Touch Interaction Auditor for Mega Man Star Force 1 / 2 / 3.

Pure Python 3 standard library (no third-party dependencies).
Parses NitroROM headers, FAT, ARM9 main binary, and full ARM9 Overlay Table (OVT),
locates Nitro SDK PXI/TP (PXI_FIFO_TAG_TOUCHPANEL = 6), identifies the game-side
Touch Engine, and runs an exhaustive backward XREF + singleton-literal audit across
arm9.bin and every ARM9 overlay.

Usage:
    python3 scripts/starforce/audit_nds_touch.py /path/to/ssr1d.nds
    python3 scripts/starforce/audit_nds_touch.py --json /path/to/ssr3b.nds
"""
import argparse
import json
import os
import struct
import sys
from collections import defaultdict

ARM9_BASE = 0x02000000

# Verified game profiles (JP releases; can be extended for US/EU builds)
PROFILES = {
    "A6CJ": {  # SF1 Dragon (JP)
        "game": "SF1",
        "pxi_set_cb": 0x02096568,
        "tp_init": 0x0209A5EC,
        "api_ranges": [(0x0202D8E0, 0x0202E400)],
        "singletons": [0x0212C1BC, 0x0212C20C],
        "dwc_overlay": 10,
    },
    "A6BJ": {  # SF1 Leo (JP)
        "game": "SF1",
        "pxi_set_cb": 0x02096568,
        "tp_init": 0x0209A5EC,
        "api_ranges": [(0x0202D8E0, 0x0202E400)],
        "singletons": [0x0212C1BC, 0x0212C20C],
        "dwc_overlay": 10,
    },
    "A6AJ": {  # SF1 Pegasus (JP)
        "game": "SF1",
        "pxi_set_cb": 0x02096568,
        "tp_init": 0x0209A5EC,
        "api_ranges": [(0x0202D8E0, 0x0202E400)],
        "singletons": [0x0212C1BC, 0x0212C20C],
        "dwc_overlay": 10,
    },
    "YRWJ": {  # SF2 Zerker x Saurian (JP)
        "game": "SF2",
        "pxi_set_cb": 0x02090974,
        "tp_init": 0x020940F4,
        "api_ranges": [(0x0201F204, 0x0201F970), (0x02006100, 0x02006580)],
        "singletons": [0x02100CD8, 0x020ECFB8],
        "dwc_overlay": 178,
    },
    "YRVJ": {  # SF2 Zerker x Ninja (JP)
        "game": "SF2",
        "pxi_set_cb": 0x02090974,
        "tp_init": 0x020940F4,
        "api_ranges": [(0x0201F204, 0x0201F970), (0x02006100, 0x02006580)],
        "singletons": [0x02100CD8, 0x020ECFB8],
        "dwc_overlay": 178,
    },
    "CRBJ": {  # SF3 Black Ace (JP)
        "game": "SF3",
        "pxi_set_cb": 0x020929BC,
        "tp_init": 0x0209613C,
        "api_ranges": [(0x0201B3A8, 0x0201B9CC), (0x0201BA20, 0x0201BF7C)],
        "singletons": [0x02102180, 0x02102184, 0x02102194],
        "dwc_overlay": 13,
    },
    "CRRJ": {  # SF3 Red Joker (JP)
        "game": "SF3",
        "pxi_set_cb": 0x020929BC,
        "tp_init": 0x0209613C,
        "api_ranges": [(0x0201B3A8, 0x0201B9CC), (0x0201BA20, 0x0201BF7C)],
        "singletons": [0x02102180, 0x02102184, 0x02102194],
        "dwc_overlay": 13,
    },
}


def blz_decompress(data: bytes) -> bytes:
    """Decompress Nintendo DS backward LZ77 (BLZ / MI_UncompressBackward)."""
    if len(data) < 8:
        return data
    extra_size = struct.unpack_from("<I", data, len(data) - 4)[0]
    header_info = struct.unpack_from("<I", data, len(data) - 8)[0]
    top_size = header_info >> 24
    bottom_size = header_info & 0x00FFFFFF
    if bottom_size == 0 or bottom_size > len(data) or top_size > bottom_size or top_size < 8:
        return data
    prefix_len = len(data) - bottom_size
    out_len = len(data) + extra_size
    out = bytearray(out_len)
    out[:prefix_len] = data[:prefix_len]
    src = len(data) - top_size
    dst = out_len
    while src > prefix_len and dst > prefix_len:
        src -= 1
        flags = data[src]
        for _ in range(8):
            if src <= prefix_len or dst <= prefix_len:
                break
            if flags & 0x80:
                src -= 2
                if src < prefix_len:
                    break
                b1 = data[src + 1]
                b0 = data[src]
                length = ((b1 >> 4) & 0xF) + 3
                disp = (((b1 & 0xF) << 8) | b0) + 3
                for _ in range(length):
                    dst -= 1
                    out[dst] = out[dst + disp]
            else:
                src -= 1
                dst -= 1
                out[dst] = data[src]
            flags = (flags << 1) & 0xFF
    return bytes(out)


def parse_nds(rom_path: str):
    with open(rom_path, "rb") as f:
        rom = f.read()
    title = rom[0:12].decode("ascii", errors="ignore").strip("\x00")
    code = rom[12:16].decode("ascii", errors="ignore")
    arm9_off, arm9_entry, arm9_ram, arm9_size = struct.unpack_from("<4I", rom, 0x20)
    _, _, fat_off, fat_size = struct.unpack_from("<4I", rom, 0x40)
    ovt9_off, ovt9_size = struct.unpack_from("<2I", rom, 0x50)

    arm9 = rom[arm9_off : arm9_off + arm9_size]
    # Check Nitro SDK module params for ARM9 BLZ compression
    sig_pos = arm9.find(b"\x21\x06\xc0\xde")
    sdk_ver = 0
    if sig_pos >= 0x1C:
        comp_end, sdk_ver = struct.unpack_from("<2I", arm9, sig_pos - 8)
        if comp_end != 0 and 0 < (comp_end - arm9_ram) <= len(arm9):
            c_off = comp_end - arm9_ram
            arm9 = blz_decompress(arm9[:c_off]) + arm9[c_off:]

    fat = [struct.unpack_from("<2I", rom, fat_off + i * 8) for i in range(fat_size // 8)]
    overlays = []
    for i in range(ovt9_size // 32):
        oid, ram, rsz, bss, _, _, fid, flags = struct.unpack_from("<8I", rom, ovt9_off + i * 32)
        s, e = fat[fid]
        raw = rom[s:e]
        if flags & 1:
            dec = blz_decompress(raw[: (flags >> 8)])
        else:
            dec = raw
        overlays.append((oid, ram, rsz, dec))

    return {
        "title": title,
        "code": code,
        "sdk_ver": sdk_ver,
        "arm9_ram": arm9_ram,
        "arm9": arm9,
        "overlays": overlays,
    }


def index_calls(arm9: bytes, arm9_ram: int, overlays):
    call_map = defaultdict(list)

    def scan(data: bytes, base: int, mod: str):
        n = len(data)
        for off in range(0, n - 3, 4):
            insn = struct.unpack_from("<I", data, off)[0]
            if (insn & 0x0F000000) == 0x0B000000 and (insn >> 28) != 0xF:
                imm = insn & 0x00FFFFFF
                if imm & 0x00800000:
                    imm -= 0x01000000
                dest = (base + off + 8 + (imm << 2)) & 0xFFFFFFFF
                if 0x02000000 <= dest < 0x02400000:
                    call_map[dest].append((mod, base + off, "A"))
            elif (insn & 0xFE000000) == 0xFA000000:
                imm = insn & 0x00FFFFFF
                if imm & 0x00800000:
                    imm -= 0x01000000
                h = (insn >> 24) & 1
                dest = (base + off + 8 + (imm << 2) + (h << 1)) & 0xFFFFFFFF
                if 0x02000000 <= dest < 0x02400000:
                    call_map[dest].append((mod, base + off, "AX"))
        for off in range(0, n - 3, 2):
            hi, lo = struct.unpack_from("<2H", data, off)
            if (hi & 0xF800) == 0xF000 and (lo & 0xF800) in (0xF800, 0xE800):
                s_imm = hi & 0x7FF
                if s_imm & 0x400:
                    s_imm -= 0x800
                l_imm = lo & 0x7FF
                pc = base + off
                base_pc = ((pc + 4) & ~3) if (lo & 0xF800) == 0xE800 else (pc + 4)
                dest = (base_pc + (s_imm << 12) + (l_imm << 1)) & 0xFFFFFFFF
                if 0x02000000 <= dest < 0x02400000:
                    call_map[dest].append((mod, pc, "TX" if (lo & 0xF800) == 0xE800 else "T"))

    scan(arm9, arm9_ram, "arm9")
    for oid, ram, _, data in overlays:
        scan(data, ram, f"ov_{oid:04d}")
    return call_map


def find_thumb_fn_start(data: bytes, base: int, pc: int):
    off = pc - base
    if off < 0 or off >= len(data):
        return None
    for back in range(0, min(off, 0x800), 2):
        hw = struct.unpack_from("<H", data, off - back)[0]
        if (hw & 0xFF00) == 0xB500:
            return base + off - back
    return None


def scan_literals(arm9: bytes, arm9_ram: int, overlays, targets):
    tset = set(targets)
    hits = defaultdict(list)
    for off in range(0, len(arm9) - 3, 4):
        v = struct.unpack_from("<I", arm9, off)[0]
        if v in tset:
            hits["arm9"].append((arm9_ram + off, v))
    for oid, ram, _, data in overlays:
        m = f"ov_{oid:04d}"
        for off in range(0, len(data) - 3, 4):
            v = struct.unpack_from("<I", data, off)[0]
            if v in tset:
                hits[m].append((ram + off, v))
    return hits


def audit_rom(rom_path: str):
    info = parse_nds(rom_path)
    code = info["code"]
    if code not in PROFILES:
        raise SystemExit(f"Unsupported ROM game code {code!r} ({info['title']}). Supported: {sorted(PROFILES)}")
    prof = PROFILES[code]
    arm9 = info["arm9"]
    arm9_ram = info["arm9_ram"]
    overlays = info["overlays"]
    ov_meta = {f"ov_{oid:04d}": (ram, rsz) for oid, ram, rsz, _ in overlays}
    dwc_mod = f"ov_{prof['dwc_overlay']:04d}"

    cmap = index_calls(arm9, arm9_ram, overlays)
    api_ranges = prof["api_ranges"]
    in_api = lambda a: any(lo <= a < hi for lo, hi in api_ranges)

    # Depth 1: direct API callers + direct singleton literal references
    lit_hits = scan_literals(arm9, arm9_ram, overlays, prof["singletons"])
    arm9_d1_fns = set()
    ov_reasons = defaultdict(set)

    for fn in sorted(a for a in cmap.keys() if in_api(a)):
        for m, pc, _ in cmap[fn]:
            if m == dwc_mod:
                continue
            if m == "arm9":
                if not in_api(pc):
                    ef = find_thumb_fn_start(arm9, arm9_ram, pc)
                    if ef:
                        arm9_d1_fns.add(ef)
            else:
                ov_reasons[m].add(f"api:0x{fn:08X}")

    for m, lst in lit_hits.items():
        if m == dwc_mod:
            continue
        for pc, val in lst:
            if m == "arm9":
                if not in_api(pc):
                    ef = find_thumb_fn_start(arm9, arm9_ram, pc)
                    if ef:
                        arm9_d1_fns.add(ef)
            else:
                ov_reasons[m].add(f"lit:0x{val:08X}")

    # Depth 2 & Depth 3: overlay callers of ARM9 touch wrappers
    arm9_d2_fns = set()
    for fn in arm9_d1_fns:
        for m, pc, _ in cmap.get(fn, []):
            if m == dwc_mod:
                continue
            if m == "arm9":
                ef = find_thumb_fn_start(arm9, arm9_ram, pc)
                if ef and ef not in arm9_d1_fns and not in_api(ef):
                    arm9_d2_fns.add(ef)
            else:
                ov_reasons[m].add(f"d2:0x{fn:08X}")

    for fn in arm9_d2_fns:
        for m, _, _ in cmap.get(fn, []):
            if m != "arm9" and m != dwc_mod:
                ov_reasons[m].add(f"d3:0x{fn:08X}")

    # Exclude non-touch generic bitset helper in SF3 (0x0201B9CC..0x0201BA1F) if present
    touch_overlays = {}
    for m in sorted(ov_reasons.keys()):
        ram, rsz = ov_meta[m]
        touch_overlays[m] = {
            "ram_addr": f"0x{ram:08X}",
            "ram_size": f"0x{rsz:X}",
            "reasons": sorted(ov_reasons[m]),
        }

    return {
        "rom": os.path.basename(rom_path),
        "game": prof["game"],
        "title": info["title"],
        "code": code,
        "sdk_version": f"0x{info['sdk_ver']:08X}",
        "arm9_size": len(arm9),
        "total_overlays": len(overlays),
        "dwc_overlay": dwc_mod,
        "tp_init": f"0x{prof['tp_init']:08X}",
        "singletons": [f"0x{s:08X}" for s in prof["singletons"]],
        "arm9_touch_callers_count": len(arm9_d1_fns),
        "touch_overlay_count": len(touch_overlays),
        "touch_overlays": touch_overlays,
    }


def main():
    ap = argparse.ArgumentParser(description="Audit NDS touch interactions in Star Force 1/2/3 ROMs.")
    ap.add_argument("roms", nargs="+", help="Path(s) to .nds ROM file(s)")
    ap.add_argument("--json", action="store_true", help="Emit JSON output")
    args = ap.parse_args()

    results = [audit_rom(p) for p in args.roms]
    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
        return

    for r in results:
        print(
            f"=== {r['game']} | {r['rom']} [{r['code']}] SDK={r['sdk_version']} "
            f"| OV9={r['total_overlays']} | Touch OVs={r['touch_overlay_count']} (excl. {r['dwc_overlay']}) ==="
        )
        print(f"  TP_Init={r['tp_init']} Singletons={r['singletons']} ARM9_d1_callers={r['arm9_touch_callers_count']}")
        for m, meta in r["touch_overlays"].items():
            print(f"  {m:8s} ram={meta['ram_addr']} sz={meta['ram_size']:>7s} via={meta['reasons'][:6]}")


if __name__ == "__main__":
    main()
