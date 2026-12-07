#!/usr/bin/env python3
"""Symbol-aware NDS ROM reverse-engineering helper for Rockman EXE Operate Shooting Star (B6XJ).

Zero external dependencies. Reuses BLZ decompression from starforce/audit_nds_touch.py
and ARMv4T/ARMv5TE Thumb+ARM decoders from rom_re.py.

Commands:
  info                      Show NDS header, ARM9/ITCM/DTCM, FNT files, and 22 OV9 RAM slots
  ov-list [--slot 0x...]    List OV9 overlays (optionally filtered by RAM load address)
  ov-dump <oid>             Inspect or dump a decompressed OV9 overlay
  disasm <target> <addr>    Disassemble ARM9, ITCM, DTCM, or ov<N> with docs/oss/symbols.tsv notes
  table <target> <addr>     Dump pointer or fixed-stride tables from ARM9/ITCM/DTCM/ov<N>
  archive <name>            Inspect NitroFS (offset, size|0x80000000) containers and LZ11/' MSG' entries
  sdat                      List sound_data.sdat SYMB/INFO entries (SEQ, SBNK, SWAR, STREAM)
  diff-exe1                 Compare AREJ (exe1.gba) vs B6XJ (exe1oss.nds) ChipTable and PA tables
"""

import argparse
import json
import os
import re
import struct
import sys
from collections import defaultdict
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import rom_re  # noqa: E402
from starforce.audit_nds_touch import blz_decompress  # noqa: E402


def default_oss_rom_paths():
    cands = []
    env_dir = os.environ.get("EXE_REVERSE_LOCAL_DIR")
    if env_dir:
        cands.extend([Path(env_dir) / "roms" / "exe1oss.nds", Path(env_dir) / "exe1oss.nds"])
    home = Path.home()
    cands.extend([
        home / "projects" / "nds" / "roms" / "exe1oss.nds",
        rom_re.REPO_ROOT / "roms" / "exe1oss.nds",
    ])
    return cands


def resolve_oss_rom(rom_path: str | None) -> Path:
    if rom_path:
        p = Path(rom_path).expanduser()
        if p.is_file():
            return p
        raise FileNotFoundError(f"OSS ROM not found: {p}")
    for p in default_oss_rom_paths():
        if p.is_file():
            return p
    raise FileNotFoundError("Could not locate exe1oss.nds; pass --rom <path>")


def lz11_decompress(src: bytes) -> bytes:
    """Decompress Nintendo DS extended LZ77 (0x11) stream."""
    if not src or src[0] != 0x11:
        raise ValueError(f"Expected LZ11 header 0x11, got 0x{src[0]:02X}" if src else "Empty LZ11 stream")
    out_len = src[1] | (src[2] << 8) | (src[3] << 16)
    pos = 4
    out = bytearray()
    n = len(src)
    while len(out) < out_len and pos < n:
        flags = src[pos]
        pos += 1
        for i in range(8):
            if len(out) >= out_len or pos >= n:
                break
            if flags & (0x80 >> i):
                b1 = src[pos]
                pos += 1
                top = b1 >> 4
                if top == 0:
                    b2, b3 = src[pos], src[pos + 1]
                    pos += 2
                    length = (((b1 & 0xF) << 4) | (b2 >> 4)) + 0x11
                    disp = (((b2 & 0xF) << 8) | b3) + 1
                elif top == 1:
                    b2, b3, b4 = src[pos], src[pos + 1], src[pos + 2]
                    pos += 3
                    length = (((b1 & 0xF) << 12) | (b2 << 4) | (b3 >> 4)) + 0x111
                    disp = (((b3 & 0xF) << 8) | b4) + 1
                else:
                    b2 = src[pos]
                    pos += 1
                    length = top + 1
                    disp = (((b1 & 0xF) << 8) | b2) + 1
                for _ in range(length):
                    if len(out) >= out_len:
                        break
                    if disp > len(out):
                        raise ValueError(f"LZ11 back-reference disp={disp} exceeds decoded size {len(out)}")
                    out.append(out[-disp])
            else:
                out.append(src[pos])
                pos += 1
    return bytes(out)


class MemoryRegionView:
    """Address-mapped reader for ARM9 + ITCM + DTCM + optional OV9 overlay."""

    def __init__(self, regions: list[tuple[int, bytes]]):
        self.regions = regions

    def read(self, addr: int, size: int) -> bytes:
        for base, buf in self.regions:
            if base <= addr and addr + size <= base + len(buf):
                off = addr - base
                return buf[off : off + size]
        raise ValueError(f"Address 0x{addr:08X} (+{size}) outside loaded OSS memory regions")

    def u16(self, addr: int) -> int:
        return struct.unpack_from("<H", self.read(addr, 2), 0)[0]

    def u32(self, addr: int) -> int:
        return struct.unpack_from("<I", self.read(addr, 4), 0)[0]


class OssRom:
    def __init__(self, path: Path):
        self.path = path
        self.data = path.read_bytes()
        self.title = self.data[0:12].decode("ascii", errors="replace").rstrip("\x00")
        self.code = self.data[12:16].decode("ascii", errors="replace")
        self.maker = self.data[16:18].decode("ascii", errors="replace")
        self.rev = self.data[0x1E]
        self.arm9_off, self.arm9_entry, self.arm9_ram, self.arm9_sz = struct.unpack_from("<4I", self.data, 0x20)
        self.arm7_off, self.arm7_entry, self.arm7_ram, self.arm7_sz = struct.unpack_from("<4I", self.data, 0x30)
        self.fnt_off, self.fnt_sz, self.fat_off, self.fat_sz = struct.unpack_from("<4I", self.data, 0x40)
        self.ov9_off, self.ov9_sz, self.ov7_off, self.ov7_sz = struct.unpack_from("<4I", self.data, 0x50)

        self.fat = [
            struct.unpack_from("<2I", self.data, self.fat_off + i * 8)
            for i in range(self.fat_sz // 8)
        ]

        raw_arm9 = self.data[self.arm9_off : self.arm9_off + self.arm9_sz]
        sig_pos = raw_arm9.find(b"\x21\x06\xc0\xde")
        self.sdk_ver = 0
        self.autoload_entries = []
        self.arm9_full = raw_arm9
        if sig_pos >= 0x1C:
            al_start, al_end, _, _, _, comp_end, self.sdk_ver, _ = struct.unpack_from(
                "<8I", raw_arm9, sig_pos - 0x1C
            )
            if comp_end != 0 and 0 < (comp_end - self.arm9_ram) <= len(raw_arm9):
                c_off = comp_end - self.arm9_ram
                self.arm9_full = blz_decompress(raw_arm9[:c_off]) + raw_arm9[c_off:]
            al_off = al_start - self.arm9_ram
            al_stop = al_end - self.arm9_ram
            cur = 0
            if 0 <= al_off < al_stop <= len(self.arm9_full):
                # Static body ends right before the first autoload payload; find total payload sum.
                entries = []
                total_payload = 0
                for p in range(al_off, al_stop, 12):
                    vma, sz, bss = struct.unpack_from("<3I", self.arm9_full, p)
                    entries.append((vma, sz, bss))
                    total_payload += sz
                static_end = al_off - total_payload
                self.arm9 = self.arm9_full[:static_end]
                cur = static_end
                for vma, sz, bss in entries:
                    self.autoload_entries.append((vma, sz, bss, self.arm9_full[cur : cur + sz]))
                    cur += sz
            else:
                self.arm9 = self.arm9_full
        else:
            self.arm9 = raw_arm9

        self.overlays = []
        for i in range(self.ov9_sz // 32):
            oid, ram, rsz, bss, sinit_s, sinit_e, fid, flags = struct.unpack_from(
                "<8I", self.data, self.ov9_off + i * 32
            )
            self.overlays.append({
                "id": oid,
                "ram": ram,
                "ram_size": rsz,
                "bss_size": bss,
                "sinit_start": sinit_s,
                "sinit_end": sinit_e,
                "fid": fid,
                "flags": flags,
                "compressed": bool(flags & 0x01000000),
                "comp_size": flags & 0x00FFFFFF,
            })

        self.files = self._walk_fnt(0)

    def _walk_fnt(self, dir_idx: int, prefix: str = "") -> dict[str, int]:
        out = {}
        sub_off, fid, _ = struct.unpack_from("<IHH", self.data, self.fnt_off + dir_idx * 8)
        p = self.fnt_off + sub_off
        while p < self.fnt_off + self.fnt_sz:
            b = self.data[p]
            p += 1
            if b == 0:
                break
            is_dir = bool(b & 0x80)
            nlen = b & 0x7F
            name = self.data[p : p + nlen].decode("ascii", errors="replace")
            p += nlen
            if is_dir:
                sub_id = struct.unpack_from("<H", self.data, p)[0] & 0xFFF
                p += 2
                out.update(self._walk_fnt(sub_id, prefix + name + "/"))
            else:
                out[prefix + name] = fid
                fid += 1
        return out

    def fat_bytes(self, fid: int) -> bytes:
        s, e = self.fat[fid]
        return self.data[s:e]

    def overlay_bytes(self, oid: int) -> bytes:
        ov = self.overlays[oid]
        raw = self.fat_bytes(ov["fid"])
        if ov["compressed"]:
            dec = blz_decompress(raw[: ov["comp_size"]] if ov["comp_size"] else raw)
            return dec
        return raw

    def memory_view(self, target: str) -> tuple[MemoryRegionView, str]:
        regions = [(self.arm9_ram, self.arm9)]
        for vma, _, _, payload in self.autoload_entries:
            if payload:
                regions.append((vma, payload))
        t = target.lower()
        if t in ("arm9", "itcm", "dtcm"):
            return MemoryRegionView(regions), t
        m = re.fullmatch(r"ov[_-]?(\d+)", t)
        if not m:
            raise ValueError(f"Unknown target {target!r}; expected arm9, itcm, dtcm, or ov<N>")
        oid = int(m.group(1))
        if not (0 <= oid < len(self.overlays)):
            raise ValueError(f"Overlay {oid} out of range (0..{len(self.overlays)-1})")
        ov = self.overlays[oid]
        ov_data = self.overlay_bytes(oid)
        # Put selected overlay first so it takes precedence if anything overlaps
        regions.insert(0, (ov["ram"], ov_data))
        return MemoryRegionView(regions), f"ov{oid}"


def classify_overlay_bytes(buf: bytes) -> str:
    if len(buf) >= 4 and buf[:4] == b"!jbO":
        return "data:!jbO"
    if len(buf) >= 4 and buf[:4] == b" MSG":
        return "data:MSG"
    if len(buf) < 8:
        return "tiny"
    # Check Thumb push {... lr} prologues or ARM STMFD / B / LDR patterns
    thumb_push = sum(1 for i in range(0, min(len(buf), 512) - 1, 2) if (struct.unpack_from("<H", buf, i)[0] & 0xFF00) == 0xB500)
    arm_cond_e = sum(1 for i in range(0, min(len(buf), 512) - 3, 4) if (buf[i + 3] >> 4) == 0xE)
    first_hw = struct.unpack_from("<H", buf, 0)[0]
    first_w = struct.unpack_from("<I", buf, 0)[0]
    if (first_hw & 0xFF00) == 0xB500 or thumb_push >= 2:
        return "code:thumb"
    if (first_w >> 28) == 0xE and arm_cond_e >= 8:
        return "code:arm"
    if thumb_push >= 1 or arm_cond_e >= 24:
        return "mixed/code"
    return "data"


def cmd_info(args):
    rom_path = resolve_oss_rom(args.rom)
    oss = OssRom(rom_path)
    print(f"ROM: {rom_path.name}  title={oss.title!r}  code={oss.code}  maker={oss.maker}  rev={oss.rev}  size={len(oss.data)} B")
    print(f"ARM9: file_off=0x{oss.arm9_off:X}  raw=0x{oss.arm9_sz:X}  dec=0x{len(oss.arm9_full):X}  static=0x{len(oss.arm9):X}  ram=0x{oss.arm9_ram:08X}  entry=0x{oss.arm9_entry:08X}  sdk=0x{oss.sdk_ver:08X}")
    for idx, (vma, sz, bss, _) in enumerate(oss.autoload_entries):
        print(f"  Autoload[{idx}]: vma=0x{vma:08X}  size=0x{sz:X}  bss=0x{bss:X}")
    print(f"ARM7: file_off=0x{oss.arm7_off:X}  size=0x{oss.arm7_sz:X}  ram=0x{oss.arm7_ram:08X}  entry=0x{oss.arm7_entry:08X}")
    print(f"OV9: {len(oss.overlays)} overlays ({sum(1 for o in oss.overlays if o['compressed'])} compressed), OV7: {oss.ov7_sz // 32}")

    print("\n=== Named NitroFS Files ===")
    for name, fid in sorted(oss.files.items(), key=lambda kv: kv[1]):
        s, e = oss.fat[fid]
        print(f"  fid={fid:4d}  {name:26s}  off=0x{s:08X}  size={e - s:9d} (0x{e - s:X})")

    slots = defaultdict(list)
    for ov in oss.overlays:
        slots[ov["ram"]].append(ov)

    print(f"\n=== OV9 RAM Load Slots ({len(slots)}) ===")
    for ram in sorted(slots):
        lst = slots[ram]
        min_id, max_id = min(o["id"] for o in lst), max(o["id"] for o in lst)
        min_sz, max_sz = min(o["ram_size"] for o in lst), max(o["ram_size"] for o in lst)
        sample_types = []
        for o in lst[:3]:
            sample_types.append(classify_overlay_bytes(oss.overlay_bytes(o["id"])))
        kinds = "/".join(dict.fromkeys(sample_types))
        print(
            f"  0x{ram:08X}: count={len(lst):3d}  ids={min_id:4d}..{max_id:<4d}  "
            f"size=0x{min_sz:X}..0x{max_sz:X}  sample={kinds}"
        )


def cmd_ov_list(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    slot_filter = rom_re.parse_addr(args.slot) if args.slot else None
    for ov in oss.overlays:
        if slot_filter is not None and ov["ram"] != slot_filter:
            continue
        dec = oss.overlay_bytes(ov["id"])
        kind = classify_overlay_bytes(dec)
        print(
            f"OV{ov['id']:4d}  ram=0x{ov['ram']:08X}  rsz=0x{ov['ram_size']:06X}  "
            f"bss=0x{ov['bss_size']:05X}  fid={ov['fid']:4d}  comp={int(ov['compressed'])}  {kind}"
        )


def cmd_ov_dump(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    ov = oss.overlays[args.oid]
    dec = oss.overlay_bytes(args.oid)
    kind = classify_overlay_bytes(dec)
    print(f"OV{args.oid}: ram=0x{ov['ram']:08X} rsz=0x{ov['ram_size']:X} dec=0x{len(dec):X} bss=0x{ov['bss_size']:X} comp={ov['compressed']} kind={kind}")
    if args.out:
        Path(args.out).write_bytes(dec)
        print(f"Wrote {len(dec)} bytes to {args.out}")
    if args.words:
        for i in range(0, min(len(dec), args.words * 4), 4):
            val = struct.unpack_from("<I", dec, i)[0]
            print(f"  +0x{i:04X} (0x{ov['ram'] + i:08X}): 0x{val:08X}")
    if args.strings:
        for m in re.finditer(rb"[\x20-\x7E]{5,64}", dec):
            print(f"  +0x{m.start():05X}: {m.group(0).decode('ascii')}")


def cmd_disasm(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    mem, norm_target = oss.memory_view(args.target)
    _, addr_map = rom_re.load_symbols("oss", oss.code)
    raw_addr = rom_re.parse_addr(args.addr)
    mode = args.mode
    if mode is None:
        if raw_addr & 1:
            mode = "thumb"
        elif norm_target == "arm9":
            mode = "arm"
        else:
            mode = "thumb"
    pc = raw_addr & (~3 if mode == "arm" else ~1)
    hdr_sym = addr_map.get(pc)
    hdr_extra = f"  [{rom_re.fmt_sym_note(hdr_sym)}]" if hdr_sym else ""
    print(f"; OSS ({oss.code}) {norm_target} [{mode.upper()}] @ 0x{pc:08X}{hdr_extra}")
    for i in range(args.count):
        if i > 0 and pc in addr_map:
            print(f"; --- {rom_re.fmt_sym_note(addr_map[pc])} ---")
        size, raw, text, is_ret = (
            rom_re.disasm_arm_one(mem, pc, addr_map)
            if mode == "arm"
            else rom_re.disasm_thumb_one(mem, pc, addr_map)
        )
        print(f"0x{pc:08X}: {raw}  {text}")
        pc += size
        if args.until_ret and is_ret:
            break


def cmd_table(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    mem, norm_target = oss.memory_view(args.target)
    _, addr_map = rom_re.load_symbols("oss", oss.code)
    addr = rom_re.parse_addr(args.addr)
    print(f"; OSS ({oss.code}) {norm_target} Table @ 0x{addr:08X}, entries={args.entries}, stride=0x{args.stride:X}")
    for i in range(args.entries):
        ea = addr + i * args.stride
        try:
            chunk = mem.read(ea, args.stride)
        except ValueError:
            break
        if args.ptrs and args.stride == 4:
            val = struct.unpack_from("<I", chunk, 0)[0]
            sym = addr_map.get(val & ~1) or addr_map.get(val)
            note = f"  ; {rom_re.fmt_sym_note(sym)}" if sym else ""
            print(f"  [{i:3d} / 0x{i:02X}] 0x{ea:08X}: 0x{val:08X}{note}")
        else:
            hexs = " ".join(f"{b:02X}" for b in chunk)
            print(f"  [{i:3d} / 0x{i:02X}] 0x{ea:08X}: {hexs}")


def parse_container_entries(blob: bytes):
    first_off = struct.unpack_from("<I", blob, 0)[0]
    count = first_off // 8
    entries = []
    for i in range(count):
        off, raw_sz = struct.unpack_from("<2I", blob, i * 8)
        comp = bool(raw_sz & 0x80000000)
        sz = raw_sz & 0x7FFFFFFF
        if sz == 0 or off >= len(blob):
            dec = b""
        elif comp:
            dec = lz11_decompress(blob[off:])
        else:
            dec = blob[off : off + sz]
        entries.append((i, off, comp, sz, dec))
    return entries


def cmd_archive(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    if args.name.isdigit():
        fid = int(args.name)
    else:
        if args.name not in oss.files:
            raise KeyError(f"NitroFS file {args.name!r} not found. Available: {sorted(oss.files)}")
        fid = oss.files[args.name]
    blob = oss.fat_bytes(fid)
    entries = parse_container_entries(blob)
    print(f"Archive {args.name} (fid={fid}, raw={len(blob)} B): {len(entries)} entries")
    if args.extract:
        out_dir = Path(args.extract)
        out_dir.mkdir(parents=True, exist_ok=True)
        for i, _, _, _, dec in entries:
            (out_dir / f"{i:04d}.bin").write_bytes(dec)
        print(f"Extracted {len(entries)} entries to {out_dir}")
        return
    if args.dump is not None:
        i, off, comp, sz, dec = entries[args.dump]
        print(f"Entry[{i}] off=0x{off:X} comp={comp} sz=0x{sz:X} dec=0x{len(dec):X}")
        for r in range(0, min(len(dec), 512), 16):
            row = dec[r : r + 16]
            hx = " ".join(f"{b:02X}" for b in row)
            asc = "".join(chr(b) if 32 <= b < 127 else "." for b in row)
            print(f"  0x{r:04X}: {hx:<48s}  {asc}")
        return
    for i, off, comp, sz, dec in entries:
        magic = dec[:4]
        tag = ""
        if magic == b"!jbO":
            tag = "!jbO"
        elif magic == b" MSG":
            ver, cnt = struct.unpack_from("<2H", dec, 4)
            tag = f"MSG(v={ver},n={cnt})"
        elif len(dec) == 0:
            tag = "EMPTY"
        else:
            tag = f"raw:{dec[:8].hex()}"
        print(f"  [{i:3d}] off=0x{off:06X} comp={int(comp)} dec=0x{len(dec):05X}  {tag}")


def read_sdat_names(sdat: bytes, symb_off: int, rec_off_in_symb: int) -> list[str]:
    if rec_off_in_symb == 0:
        return []
    base = symb_off + rec_off_in_symb
    cnt = struct.unpack_from("<I", sdat, base)[0]
    names = []
    for i in range(cnt):
        noff = struct.unpack_from("<I", sdat, base + 4 + i * 4)[0]
        if noff:
            end = sdat.find(b"\x00", symb_off + noff)
            names.append(sdat[symb_off + noff : end].decode("ascii", errors="replace"))
        else:
            names.append("")
    return names


def cmd_sdat(args):
    oss = OssRom(resolve_oss_rom(args.rom))
    target_name = "com/sound_data_dl.sdat" if args.dl else "sound_data.sdat"
    sdat = oss.fat_bytes(oss.files[target_name])
    symb_off, symb_sz, info_off, info_sz, sfat_off, sfat_sz, sfile_off, _ = struct.unpack_from("<8I", sdat, 0x10)
    print(f"SDAT {target_name}: size=0x{len(sdat):X} SYMB=0x{symb_off:X}({symb_sz}) INFO=0x{info_off:X}({info_sz}) FAT=0x{sfat_off:X}")
    kinds = ["SEQ", "SEQARC", "BANK", "WAVEARC", "PLAYER", "GROUP", "PLAYER2", "STRM"]
    symb_ptrs = struct.unpack_from("<8I", sdat, symb_off + 8) if symb_off else (0,) * 8
    info_ptrs = struct.unpack_from("<8I", sdat, info_off + 8)
    for k_idx, k_name in enumerate(kinds):
        names = read_sdat_names(sdat, symb_off, symb_ptrs[k_idx]) if symb_off else []
        ib = info_off + info_ptrs[k_idx]
        icnt = struct.unpack_from("<I", sdat, ib)[0]
        print(f"\n=== {k_name} (info={icnt}, symb={len(names)}) ===")
        if k_name in ("SEQ", "BANK", "WAVEARC", "STRM", "SEQARC") or args.all:
            for i in range(icnt):
                rec_off = struct.unpack_from("<I", sdat, ib + 4 + i * 4)[0]
                nm = names[i] if i < len(names) else ""
                if rec_off == 0 and not nm:
                    continue
                extra = ""
                if rec_off and k_name == "SEQ":
                    fid, _, bnk, vol, cpr, ppr, ply = struct.unpack_from("<HHBBBBB", sdat, info_off + rec_off)
                    extra = f"file={fid:3d} bnk={bnk:2d} vol={vol:3d} ply={ply}"
                elif rec_off and k_name == "STRM":
                    fid, _, vol, pri, ply = struct.unpack_from("<HHBBB", sdat, info_off + rec_off)
                    extra = f"file={fid:3d} vol={vol:3d} ply={ply}"
                elif rec_off and k_name == "BANK":
                    fid, _, w0, w1, w2, w3 = struct.unpack_from("<HH4H", sdat, info_off + rec_off)
                    extra = f"file={fid:3d} swars={[w for w in (w0, w1, w2, w3) if w != 0xFFFF]}"
                elif rec_off and k_name in ("WAVEARC", "SEQARC"):
                    fid = struct.unpack_from("<H", sdat, info_off + rec_off)[0]
                    extra = f"file={fid:3d}"
                print(f"  [{i:3d} / 0x{i:02X}] {nm:24s} {extra}")


def fmt_chip_codes(codes: bytes | list[int] | tuple[int, ...]) -> str:
    out = []
    for c in codes:
        if c == 0xFF:
            continue
        if c == 27:
            out.append("*")
        elif 0 <= c < 26:
            out.append(chr(65 + c))
        else:
            out.append(f"?{c}")
    return "".join(out) or "-"


def fmt_code_byte(c: int) -> str:
    if c == 27:
        return "*"
    if 0 <= c < 26:
        return chr(65 + c)
    return f"?{c}"


def parse_pa_tables(buf: bytes, base_vma: int, ptr_table_vma: int) -> dict[int, list[dict]]:
    ptrs = struct.unpack_from("<3I", buf, ptr_table_vma - base_vma)
    out = {}
    for n, p in zip((3, 4, 5), ptrs):
        off = p - base_vma
        rows = []
        while buf[off] != 0xFF:
            pairs = [tuple(struct.unpack_from("<BB", buf, off + k * 2)) for k in range(n)]
            pa_id = struct.unpack_from("<H", buf, off + 2 * n)[0]
            rows.append({"pa_id": pa_id, "ingredients": pairs})
            off += 2 * n + 2
        out[n] = rows
    return out


def compute_diff_exe1(exe1_bytes: bytes, oss: OssRom) -> dict:
    arej_ct_off = 0x08007D3C & 0x01FFFFFF
    ov0 = oss.overlay_bytes(0)
    ov0_ram = oss.overlays[0]["ram"]
    b6xj_ct_off = 0x02082E44 - ov0_ram

    field_counts = {
        "codes": 0,
        "element": 0,
        "family": 0,
        "family_flags": 0,
        "subfamily": 0,
        "rarity": 0,
        "library_num": 0,
        "sort_key": 0,
        "lock_on_cat": 0,
        "atk": 0,
        "legacy_pad": 0,
        "art_overlay_id": 240,
    }
    chip_diffs = []
    lock_on_chips = []
    new_or_repurposed = []

    for cid in range(240):
        ea = exe1_bytes[arej_ct_off + cid * 0x1C : arej_ct_off + (cid + 1) * 0x1C]
        ob = ov0[b6xj_ct_off + cid * 0x20 : b6xj_ct_off + (cid + 1) * 0x20]

        ea_codes, ob_codes = list(ea[0:5]), list(ob[0:5])
        ea_elem, ob_elem = ea[5], ob[5]
        ea_fam, ob_fam = ea[6] >> 2, ob[6] >> 2
        ea_fam_raw, ob_fam_raw = ea[6], ob[6]
        ea_sub, ob_sub = ea[7], ob[7]
        ea_rar, ob_rar = ea[8], ob[8]
        ea_lib, ob_lib = ea[9], ob[9]
        ea_sort, ob_sort = struct.unpack_from("<H", ea, 0x0A)[0], struct.unpack_from("<H", ob, 0x0A)[0]
        ob_lock = struct.unpack_from("<H", ob, 0x0C)[0]
        ea_atk, ob_atk = struct.unpack_from("<H", ea, 0x0C)[0], struct.unpack_from("<H", ob, 0x0E)[0]
        ea_pad, ob_pad = struct.unpack_from("<H", ea, 0x0E)[0], struct.unpack_from("<H", ob, 0x10)[0]
        ob_ov = struct.unpack_from("<H", ob, 0x12)[0]

        changed = {}
        if ea_codes != ob_codes:
            field_counts["codes"] += 1
            changed["codes"] = [fmt_chip_codes(ea_codes), fmt_chip_codes(ob_codes)]
        if ea_elem != ob_elem:
            field_counts["element"] += 1
            changed["element"] = [ea_elem, ob_elem]
        if ea_fam != ob_fam:
            field_counts["family"] += 1
            changed["family"] = [ea_fam, ob_fam]
        if (ea_fam_raw & 3) != (ob_fam_raw & 3):
            field_counts["family_flags"] += 1
            changed["family_flags"] = [ea_fam_raw & 3, ob_fam_raw & 3]
        if ea_sub != ob_sub:
            field_counts["subfamily"] += 1
            changed["subfamily"] = [ea_sub, ob_sub]
        if ea_rar != ob_rar:
            field_counts["rarity"] += 1
            changed["rarity"] = [ea_rar, ob_rar]
        if ea_lib != ob_lib:
            field_counts["library_num"] += 1
            changed["library_num"] = [ea_lib, ob_lib]
        if ea_sort != ob_sort:
            field_counts["sort_key"] += 1
            changed["sort_key"] = [ea_sort, ob_sort]
        if ob_lock != 0:
            field_counts["lock_on_cat"] += 1
            changed["lock_on_cat"] = [0, ob_lock]
            lock_on_chips.append({"id": cid, "lock_on_cat": ob_lock})
        if ea_atk != ob_atk:
            field_counts["atk"] += 1
            changed["atk"] = [ea_atk, ob_atk]
        if ea_pad != ob_pad:
            field_counts["legacy_pad"] += 1
            changed["legacy_pad"] = [ea_pad, ob_pad]

        if ea_fam == 63 and ob_fam != 63:
            new_or_repurposed.append({"id": cid, "kind": "populated", "atk": ob_atk, "codes": fmt_chip_codes(ob_codes), "lib": ob_lib, "art_ov": ob_ov})
        elif ea_fam != 63 and ob_fam == 63:
            new_or_repurposed.append({"id": cid, "kind": "cleared", "atk": ob_atk, "codes": fmt_chip_codes(ob_codes), "lib": ob_lib, "art_ov": ob_ov})

        if changed:
            chip_diffs.append({
                "id": cid,
                "codes_oss": fmt_chip_codes(ob_codes),
                "atk_oss": ob_atk,
                "art_ov": ob_ov,
                "changed": changed,
            })

    ov9 = oss.overlay_bytes(9)
    ov9_ram = oss.overlays[9]["ram"]
    pa_arej = parse_pa_tables(exe1_bytes, 0x08000000, 0x0807C910)
    pa_b6xj = parse_pa_tables(ov9, ov9_ram, 0x021D0088)

    pa_diff = {}
    for n in (3, 4, 5):
        key = lambda r: (r["pa_id"], tuple(tuple(p) for p in r["ingredients"]))
        sa = {key(r) for r in pa_arej[n]}
        so = {key(r) for r in pa_b6xj[n]}
        fmt_r = lambda item: {
            "pa_id": item[0],
            "ingredients": [[cid, fmt_code_byte(code)] for cid, code in item[1]],
        }
        pa_diff[str(n)] = {
            "arej_count": len(pa_arej[n]),
            "b6xj_count": len(pa_b6xj[n]),
            "removed": [fmt_r(x) for x in sorted(sa - so)],
            "added": [fmt_r(x) for x in sorted(so - sa)],
        }

    return {
        "arej_chiptable": "0x08007D3C",
        "b6xj_chiptable": "0x02082E44",
        "arej_pa_table": "0x0807C910",
        "b6xj_pa_table": "0x021D0088",
        "field_counts": field_counts,
        "new_or_repurposed": new_or_repurposed,
        "lock_on_chips": lock_on_chips,
        "chip_diffs": chip_diffs,
        "pa_diff": pa_diff,
    }


def cmd_diff_exe1(args):
    exe1_path = rom_re.resolve_rom("exe1", args.exe1, "AREJ")
    oss_path = resolve_oss_rom(args.rom)
    diff = compute_diff_exe1(exe1_path.read_bytes(), OssRom(oss_path))
    if args.json:
        print(json.dumps(diff, indent=2))
        return

    print(f"EXE1 (AREJ {exe1_path.name}) vs OSS (B6XJ {oss_path.name})")
    print(f"ChipTable: {diff['arej_chiptable']} (240x0x1C B) -> OV0 {diff['b6xj_chiptable']} (240x0x20 B)")
    fc = diff["field_counts"]
    print(
        f"Changed field counts across 240 entries: "
        + ", ".join(f"{k}={fc[k]}" for k in ("codes", "element", "family", "subfamily", "rarity", "library_num", "sort_key", "lock_on_cat", "atk", "legacy_pad"))
    )

    print(f"\n=== Code Changes ({fc['codes']}) ===")
    for d in diff["chip_diffs"]:
        if "codes" in d["changed"]:
            a, b = d["changed"]["codes"]
            print(f"  chip[{d['id']:3d}]  {a:<6s} -> {b:<6s}")

    print(f"\n=== ATK Changes ({fc['atk']}) ===")
    for d in diff["chip_diffs"]:
        if "atk" in d["changed"]:
            a, b = d["changed"]["atk"]
            print(f"  chip[{d['id']:3d}]  {a:4d} -> {b:4d} ({b - a:+d})")

    print(f"\n=== Repurposed / New Slots ({len(diff['new_or_repurposed'])}) ===")
    for r in diff["new_or_repurposed"]:
        print(f"  chip[{r['id']:3d}]  {r['kind']:<9s}  codes={r['codes']:<6s}  atk={r['atk']:4d}  lib={r['lib']:3d}  art_ov={r['art_ov']}")

    print(f"\n=== ProgramAdvanceTable ({diff['arej_pa_table']} -> OV9 {diff['b6xj_pa_table']}) ===")
    tot_a = sum(diff["pa_diff"][str(n)]["arej_count"] for n in (3, 4, 5))
    tot_b = sum(diff["pa_diff"][str(n)]["b6xj_count"] for n in (3, 4, 5))
    print(f"Total recipes: {tot_a} -> {tot_b}")
    for n in ("3", "4", "5"):
        pd = diff["pa_diff"][n]
        print(f"  PA{n}: {pd['arej_count']} -> {pd['b6xj_count']} (-{len(pd['removed'])} / +{len(pd['added'])})")
        for x in pd["removed"]:
            ings = " + ".join(f"{cid}[{c}]" for cid, c in x["ingredients"])
            print(f"    - PA {x['pa_id']:3d}: {ings}")
        non_omega = [x for x in pd["added"] if not (n == "4" and 212 <= x["pa_id"] <= 221)]
        omega_cnt = len(pd["added"]) - len(non_omega)
        if omega_cnt:
            print(f"    + ({omega_cnt} Omega 4-chip PA recipes for IDs 212..221)")
        for x in non_omega:
            ings = " + ".join(f"{cid}[{c}]" for cid, c in x["ingredients"])
            print(f"    + PA {x['pa_id']:3d}: {ings}")


def main():
    p = argparse.ArgumentParser(description="Rockman EXE Operate Shooting Star (B6XJ) NDS RE helper")
    p.add_argument("--rom", help="Explicit path to exe1oss.nds")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_in = sub.add_parser("info", help="Show NDS header, autoload regions, FNT files, and 22 OV9 RAM slots")
    p_in.set_defaults(func=cmd_info)

    p_ol = sub.add_parser("ov-list", help="List OV9 overlays")
    p_ol.add_argument("--slot", help="Filter by RAM load address (e.g. 0x021A42E0)")
    p_ol.set_defaults(func=cmd_ov_list)

    p_od = sub.add_parser("ov-dump", help="Inspect or extract a decompressed OV9 overlay")
    p_od.add_argument("oid", type=int, help="Overlay ID (0..1113)")
    p_od.add_argument("--words", type=int, default=0, help="Print first N u32 words")
    p_od.add_argument("--strings", action="store_true", help="Scan ASCII strings")
    p_od.add_argument("--out", help="Write decompressed bytes to path")
    p_od.set_defaults(func=cmd_ov_dump)

    p_da = sub.add_parser("disasm", help="Disassemble ARM9, ITCM, DTCM, or ov<N>")
    p_da.add_argument("target", help="arm9, itcm, dtcm, or ov<N>")
    p_da.add_argument("addr", help="Hex RAM address")
    p_da.add_argument("--count", type=int, default=40)
    p_da.add_argument("--until-ret", action="store_true")
    p_da.add_argument("--mode", choices=["thumb", "arm"], help="Force Thumb or ARM32 decoding")
    p_da.set_defaults(func=cmd_disasm)

    p_tb = sub.add_parser("table", help="Dump pointer or fixed-stride table from ARM9/ov<N>")
    p_tb.add_argument("target", help="arm9, itcm, dtcm, or ov<N>")
    p_tb.add_argument("addr", help="Hex RAM address")
    p_tb.add_argument("--entries", type=int, default=16)
    p_tb.add_argument("--stride", type=int, default=4)
    p_tb.add_argument("--ptrs", action="store_true")
    p_tb.set_defaults(func=cmd_table)

    p_ar = sub.add_parser("archive", help="Inspect NitroFS container archives")
    p_ar.add_argument("name", help="NitroFS path (e.g. com/common.bin, jpn/localize.bin) or numeric FAT ID")
    p_ar.add_argument("--dump", type=int, help="Hex dump a single decompressed entry index")
    p_ar.add_argument("--extract", help="Extract all decompressed entries to directory")
    p_ar.set_defaults(func=cmd_archive)

    p_sd = sub.add_parser("sdat", help="List sound_data.sdat SEQ/BANK/WAVEARC/STRM entries")
    p_sd.add_argument("--dl", action="store_true", help="Inspect com/sound_data_dl.sdat instead")
    p_sd.add_argument("--all", action="store_true", help="Also list PLAYER/GROUP tables")
    p_sd.set_defaults(func=cmd_sdat)

    p_df = sub.add_parser("diff-exe1", help="Diff AREJ (exe1.gba) vs B6XJ (exe1oss.nds) ChipTable and PA tables")
    p_df.add_argument("--exe1", help="Explicit path to EXE1 JP ROM (AREJ)")
    p_df.add_argument("--json", action="store_true", help="Emit full machine-readable JSON diff")
    p_df.set_defaults(func=cmd_diff_exe1)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
