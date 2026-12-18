#!/usr/bin/env python3
"""Symbol-aware GBA ROM reverse-engineering helper for rockmanexe-reverse.

Zero external dependencies (built-in ARMv4T Thumb-1 disassembler + IWRAM overlay support).

Commands:
  lookup <game> <query>           Search symbols.tsv and docs/<game>/ before disassembling
  disasm <game> <addr>            Thumb-1 disassembly with literal-pool & symbol annotation
  table  <game> <addr>            Dump a pointer table or fixed-stride struct table
  add-symbol <game> <addr> <rom> <name>   Upsert a verified symbol into docs/<game>/symbols.tsv
"""

import argparse
import csv
import os
import re
import struct
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = REPO_ROOT / "docs"

ROM_CANDIDATES = {
    ("exe1", None): ["bn1.gba", "exe1.gba"],
    ("exe1", "AREE"): ["bn1.gba"],
    ("exe1", "AREJ"): ["exe1.gba"],
    ("exe2", None): ["bn2.gba", "exe2.gba"],
    ("exe2", "AE2E"): ["bn2.gba"],
    ("exe2", "AE2J"): ["exe2.gba"],
    ("exe3", None): ["bn3.gba", "exe3.gba"],
    ("exe3", "A6BE"): ["bn3.gba"],
    ("exe3", "A3XE"): ["bn3b.gba"],
    ("exe3", "A6BJ"): ["exe3.gba"],
    ("exe3", "A3XJ"): ["exe3b.gba"],
    ("exe4", None): ["bn4.gba", "exe4.gba"],
    ("exe4", "B4WE"): ["bn4.gba"],
    ("exe4", "B4BE"): ["bn4b.gba"],
    ("exe4", "B4WJ"): ["exe4.gba"],
    ("exe4", "B4BJ"): ["exe4b.gba"],
    ("exe45", None): ["exe45.gba"],
    ("exe45", "BR4J"): ["exe45.gba"],
    ("exe5", None): ["bn5.gba", "exe5.gba"],
    ("exe5", "BRBE"): ["bn5.gba"],
    ("exe5", "BRKE"): ["bn5k.gba"],
    ("exe5", "BRBJ"): ["exe5.gba"],
    ("exe5", "BRKJ"): ["exe5k.gba"],
    ("exe6", None): ["bn6f.gba", "bn6.gba", "exe6f.gba"],
    ("exe6", "BR6E"): ["bn6f.gba"],
    ("exe6", "BR5E"): ["bn6g.gba", "bn6.gba"],
    ("exe6", "BR6J"): ["exe6f.gba"],
    ("exe6", "BR5J"): ["exe6g.gba", "exe6.gba"],
    ("exe6f", None): ["exe6f.gba", "bn6f.gba"],
    ("exegp", None): ["exegp.gba", "exegp_e.gba", "bnbcc.gba"],
    ("exegp", "A89J"): ["exegp.gba"],
    ("exegp", "A89E"): ["exegp_e.gba", "bnbcc.gba"],
}

# Known IWRAM code copy overlays: rom_code -> (iwram_dst, rom_src, length)
IWRAM_OVERLAYS = {
    "AREE": (0x03006800, 0x08180000, 0x0E40),
    "AREJ": (0x03006800, 0x08180000, 0x0E40),
    "AE2E": (0x03006300, 0x081E5800, 0x15B8),
    "AE2J": (0x03006300, 0x081E5800, 0x15B8),
    "A6BE": (0x03005E00, 0x08235F00, 0x17AC),
    "A3XE": (0x03005E00, 0x08235F00, 0x17AC),
    "A6BJ": (0x03005E00, 0x08235B00, 0x17AC),
    "A3XJ": (0x03005E00, 0x08235B00, 0x17AC),
    "B4WE": (0x03005800, 0x08212700, 0x17D0),
    "B4BE": (0x03005800, 0x08212700, 0x17D0),
    "B4WJ": (0x03005800, 0x08212700, 0x17CC),
    "B4BJ": (0x03005800, 0x08212700, 0x17CC),
    "BR4J": (0x03005800, 0x081EE700, 0x1874),
}

TSV_FIELDS = ["addr", "rom", "kind", "name", "args_ret", "status", "note_ref", "summary"]
CONDS = ["eq", "ne", "cs", "cc", "mi", "pl", "vs", "vc", "hi", "ls", "ge", "lt", "gt", "le", "al", "nv"]


def parse_addr(s: str) -> int:
    return int(s.strip(), 16)


def fmt_addr(val: int) -> str:
    return f"0x{val:08X}"


def rom_search_dirs():
    dirs = []
    env_dir = os.environ.get("EXE_REVERSE_LOCAL_DIR")
    if env_dir:
        dirs.append(Path(env_dir) / "roms")
        dirs.append(Path(env_dir))
    home = Path.home()
    dirs.extend([
        home / "projects" / "gba" / "roms",
        home / "projects" / "exe-reverse" / "roms",
        REPO_ROOT / "roms",
    ])
    return [d for d in dirs if d.is_dir()]


def resolve_rom(game: str, rom_path: str | None, rom_code: str | None) -> Path:
    if rom_path:
        p = Path(rom_path).expanduser()
        if p.is_file():
            return p
        raise FileNotFoundError(f"ROM not found: {p}")

    code_u = rom_code.upper() if rom_code else None
    cands = ROM_CANDIDATES.get((game, code_u)) or ROM_CANDIDATES.get((game, None)) or []
    search_dirs = rom_search_dirs()
    for d in search_dirs:
        for fn in cands:
            p = d / fn
            if p.is_file():
                return p
    raise FileNotFoundError(
        f"Could not locate ROM for game={game} code={code_u} in {[str(d) for d in search_dirs]}; pass --rom <path>"
    )


class GbaRom:
    def __init__(self, path: Path):
        self.path = path
        self.data = path.read_bytes()
        self.code = self.data[0xAC:0xB0].decode("ascii", errors="replace")
        self.iwram = IWRAM_OVERLAYS.get(self.code)

    def map_addr(self, addr: int) -> int:
        if 0x08000000 <= addr < 0x08000000 + len(self.data):
            return addr - 0x08000000
        if self.iwram:
            dst, src, length = self.iwram
            if dst <= addr < dst + length:
                return (src - 0x08000000) + (addr - dst)
        raise ValueError(f"Address {fmt_addr(addr)} outside ROM / known IWRAM overlay for {self.code}")

    def u16(self, addr: int) -> int:
        return struct.unpack_from("<H", self.data, self.map_addr(addr))[0]

    def u32(self, addr: int) -> int:
        return struct.unpack_from("<I", self.data, self.map_addr(addr))[0]


def load_symbols(game: str, rom_code: str | None = None):
    rows = []
    tsv_path = DOCS_DIR / game / "symbols.tsv"
    if tsv_path.is_file():
        with open(tsv_path, "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("addr"):
                    rows.append(r)

    if game in ("exe6", "exe6f"):
        ranges_path = DOCS_DIR / "context" / "exe6f-battle-ranges.tsv"
        if ranges_path.is_file():
            with open(ranges_path, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 3:
                        rows.append({
                            "addr": fmt_addr(parse_addr(parts[0])),
                            "rom": "BR6J",
                            "kind": "fn",
                            "name": parts[2],
                            "args_ret": f"end={parts[1]}",
                            "status": "verified",
                            "note_ref": "docs/context/exe6f-battle-ranges.tsv",
                            "summary": f"Matched JP Falzar battle range [{parts[0]}, {parts[1]})",
                        })

    code_u = rom_code.upper() if rom_code else None
    addr_map = {}
    for r in rows:
        a = parse_addr(r["addr"]) & ~1
        r_rom = (r.get("rom") or "").upper()
        if code_u and r_rom not in (code_u, "ALL", ""):
            continue
        addr_map[a] = r
    return rows, addr_map


def reg_list(mask: int, extra: str = "") -> str:
    regs = [f"r{i}" for i in range(8) if (mask >> i) & 1]
    if extra:
        regs.append(extra)
    return "{" + ", ".join(regs) + "}"


def fmt_sym_note(sym: dict) -> str:
    sig = sym.get("args_ret", "")
    sig_s = f"({sig})" if sig and sig != "-" else ""
    st = sym.get("status", "")
    st_s = f" [{st}]" if st else ""
    summ = (sym.get("summary") or "")[:72]
    return f"{sym['name']}{sig_s}{st_s}" + (f" -- {summ}" if summ else "")


def disasm_thumb_one(rom: GbaRom, pc: int, addr_map: dict):
    pc &= ~1
    hw = rom.u16(pc)
    top5 = (hw >> 11) & 0x1F

    # Format 19: BL / BLX (two halfwords)
    if top5 == 0b11110:
        try:
            hw2 = rom.u16(pc + 2)
        except ValueError:
            hw2 = 0
        top5_2 = (hw2 >> 11) & 0x1F
        if top5_2 in (0b11111, 0b11101):
            hi = hw & 0x7FF
            if hi & 0x400:
                hi -= 0x800
            lo = hw2 & 0x7FF
            is_blx = top5_2 == 0b11101
            base_pc = ((pc + 4) & ~3) if is_blx else (pc + 4)
            target = (base_pc + (hi << 12) + (lo << 1)) & 0xFFFFFFFF
            mnem = "blx" if is_blx else "bl"
            sym = addr_map.get(target & ~1) or addr_map.get(target)
            comment = f" ; {fmt_sym_note(sym)}" if sym else ""
            return 4, f"{hw:04x} {hw2:04x}", f"{mnem:<7} 0x{target:08X}{comment}", False

    raw = f"{hw:04x}     "

    # Format 2: add/sub
    if (hw >> 11) == 0b00011:
        imm_flag = (hw >> 10) & 1
        op = (hw >> 9) & 1
        rn_imm = (hw >> 6) & 7
        rs = (hw >> 3) & 7
        rd = hw & 7
        mnem = "sub" if op else "add"
        rhs = f"#{rn_imm}" if imm_flag else f"r{rn_imm}"
        return 2, raw, f"{mnem}     r{rd}, r{rs}, {rhs}", False

    # Format 1: move shifted register
    if (hw >> 13) == 0b000:
        op = (hw >> 11) & 3
        imm5 = (hw >> 6) & 0x1F
        rs = (hw >> 3) & 7
        rd = hw & 7
        mnem = ["lsl", "lsr", "asr"][op]
        if op == 0 and imm5 == 0:
            return 2, raw, f"mov     r{rd}, r{rs}", False
        return 2, raw, f"{mnem}     r{rd}, r{rs}, #{imm5}", False

    # Format 3: mov/cmp/add/sub imm8
    if (hw >> 13) == 0b001:
        op = (hw >> 11) & 3
        rd = (hw >> 8) & 7
        imm8 = hw & 0xFF
        mnem = ["mov", "cmp", "add", "sub"][op]
        return 2, raw, f"{mnem}     r{rd}, #0x{imm8:X} ; ({imm8})", False

    # Format 4: ALU
    if (hw >> 10) == 0b010000:
        op = (hw >> 6) & 0xF
        rs = (hw >> 3) & 7
        rd = hw & 7
        mnems = [
            "and", "eor", "lsl", "lsr", "asr", "adc", "sbc", "ror",
            "tst", "neg", "cmp", "cmn", "orr", "mul", "bic", "mvn",
        ]
        return 2, raw, f"{mnems[op]:<7} r{rd}, r{rs}", False

    # Format 5: Hi-reg / BX
    if (hw >> 10) == 0b010001:
        op = (hw >> 8) & 3
        h1 = (hw >> 7) & 1
        h2 = (hw >> 6) & 1
        rs = ((hw >> 3) & 7) | (h2 << 3)
        rd = (hw & 7) | (h1 << 3)
        rnames = [f"r{i}" for i in range(13)] + ["sp", "lr", "pc"]
        if op == 3:
            mnem = "blx" if h1 else "bx"
            is_ret = (not h1) and (rs == 14)
            return 2, raw, f"{mnem:<7} {rnames[rs]}", is_ret
        mnem = ["add", "cmp", "mov"][op]
        return 2, raw, f"{mnem:<7} {rnames[rd]}, {rnames[rs]}", False

    # Format 6: PC-relative load
    if (hw >> 11) == 0b01001:
        rd = (hw >> 8) & 7
        imm = (hw & 0xFF) << 2
        lit_addr = ((pc + 4) & ~3) + imm
        try:
            val = rom.u32(lit_addr)
            sym = addr_map.get(val & ~1) or addr_map.get(val)
            extra = f" -> {fmt_sym_note(sym)}" if sym else ""
            return 2, raw, f"ldr     r{rd}, [pc, #0x{imm:X}] ; [0x{lit_addr:08X}] = 0x{val:08X}{extra}", False
        except ValueError:
            return 2, raw, f"ldr     r{rd}, [pc, #0x{imm:X}] ; [0x{lit_addr:08X}]", False

    # Format 7 & 8: load/store reg offset
    if (hw >> 12) == 0b0101:
        ro = (hw >> 6) & 7
        rb = (hw >> 3) & 7
        rd = hw & 7
        subop = (hw >> 9) & 7
        mnems = ["str", "strh", "strb", "ldsb", "ldr", "ldrh", "ldrb", "ldsh"]
        return 2, raw, f"{mnems[subop]:<7} r{rd}, [r{rb}, r{ro}]", False

    # Format 9: load/store imm offset
    if (hw >> 13) == 0b011:
        b = (hw >> 12) & 1
        l = (hw >> 11) & 1
        off5 = (hw >> 6) & 0x1F
        rb = (hw >> 3) & 7
        rd = hw & 7
        imm = off5 * (1 if b else 4)
        mnem = ("ldrb" if l else "strb") if b else ("ldr" if l else "str")
        return 2, raw, f"{mnem:<7} r{rd}, [r{rb}, #0x{imm:X}]", False

    # Format 10: halfword load/store
    if (hw >> 12) == 0b1000:
        l = (hw >> 11) & 1
        imm = ((hw >> 6) & 0x1F) * 2
        rb = (hw >> 3) & 7
        rd = hw & 7
        mnem = "ldrh" if l else "strh"
        return 2, raw, f"{mnem:<7} r{rd}, [r{rb}, #0x{imm:X}]", False

    # Format 11: SP-relative load/store
    if (hw >> 12) == 0b1001:
        l = (hw >> 11) & 1
        rd = (hw >> 8) & 7
        imm = (hw & 0xFF) * 4
        mnem = "ldr" if l else "str"
        return 2, raw, f"{mnem:<7} r{rd}, [sp, #0x{imm:X}]", False

    # Format 12: load address
    if (hw >> 12) == 0b1010:
        sp = (hw >> 11) & 1
        rd = (hw >> 8) & 7
        imm = (hw & 0xFF) * 4
        if sp:
            return 2, raw, f"add     r{rd}, sp, #0x{imm:X}", False
        target = ((pc + 4) & ~3) + imm
        return 2, raw, f"adr     r{rd}, 0x{target:08X}", False

    # Format 13: add offset to SP
    if (hw >> 8) == 0b10110000:
        s = (hw >> 7) & 1
        imm = (hw & 0x7F) * 4
        mnem = "sub" if s else "add"
        return 2, raw, f"{mnem:<7} sp, #0x{imm:X}", False

    # Format 14: push/pop
    if (hw & 0xF600) == 0xB400:
        l = (hw >> 11) & 1
        r = (hw >> 8) & 1
        rlist = hw & 0xFF
        if l:
            return 2, raw, f"pop     {reg_list(rlist, 'pc' if r else '')}", bool(r)
        return 2, raw, f"push    {reg_list(rlist, 'lr' if r else '')}", False

    # Format 15: ldmia/stmia
    if (hw >> 12) == 0b1100:
        l = (hw >> 11) & 1
        rb = (hw >> 8) & 7
        rlist = hw & 0xFF
        mnem = "ldmia" if l else "stmia"
        return 2, raw, f"{mnem:<7} r{rb}!, {reg_list(rlist)}", False

    # Format 16 & 17: conditional branch / SWI
    if (hw >> 12) == 0b1101:
        cond = (hw >> 8) & 0xF
        imm8 = hw & 0xFF
        if cond == 0xF:
            return 2, raw, f"swi     0x{imm8:02X}", False
        if cond == 0xE:
            return 2, raw, f".hword  0x{hw:04X}", False
        s8 = imm8 - 256 if imm8 >= 128 else imm8
        target = (pc + 4 + (s8 << 1)) & 0xFFFFFFFF
        return 2, raw, f"b{CONDS[cond]:<6} 0x{target:08X}", False

    # Format 18: unconditional branch
    if (hw >> 11) == 0b11100:
        off11 = hw & 0x7FF
        if off11 & 0x400:
            off11 -= 0x800
        target = (pc + 4 + (off11 << 1)) & 0xFFFFFFFF
        sym = addr_map.get(target & ~1)
        extra = f" ; {fmt_sym_note(sym)}" if sym else ""
        return 2, raw, f"b       0x{target:08X}{extra}", False

    return 2, raw, f".hword  0x{hw:04X}", False


ARM_REGS = [f"r{i}" for i in range(13)] + ["sp", "lr", "pc"]


def arm_reg_list(mask: int) -> str:
    return "{" + ", ".join(ARM_REGS[i] for i in range(16) if (mask >> i) & 1) + "}"


def fmt_arm_shift(op2: int) -> str:
    rm = ARM_REGS[op2 & 0xF]
    st = ["lsl", "lsr", "asr", "ror"][(op2 >> 5) & 3]
    if op2 & 0x10:
        rs = ARM_REGS[(op2 >> 8) & 0xF]
        return f"{rm}, {st} {rs}"
    amt = (op2 >> 7) & 0x1F
    if amt == 0:
        if st == "lsl":
            return rm
        if st == "ror":
            return f"{rm}, rrx"
        amt = 32
    return f"{rm}, {st} #{amt}"


def disasm_arm_one(rom, pc: int, addr_map: dict):
    pc &= ~3
    w = rom.u32(pc)
    raw = f"{w:08x}"
    cond = (w >> 28) & 0xF
    cs = "" if cond >= 0xE else CONDS[cond]

    # Unconditional BLX imm (ARMv5TE)
    if cond == 0xF and ((w >> 25) & 7) == 0b101:
        imm = w & 0x00FFFFFF
        if imm & 0x00800000:
            imm -= 0x01000000
        h = (w >> 24) & 1
        target = (pc + 8 + (imm << 2) + (h << 1)) & 0xFFFFFFFF
        sym = addr_map.get(target & ~1) or addr_map.get(target)
        comment = f" ; {fmt_sym_note(sym)}" if sym else ""
        return 4, raw, f"blx     0x{target:08X}{comment}", False

    if cond == 0xF:
        return 4, raw, f".word   0x{w:08X}", False

    # BX / BLX Rm
    if (w & 0x0FFFFFF0) in (0x012FFF10, 0x012FFF30):
        rm = w & 0xF
        mnem = "blx" if (w & 0x20) else "bx"
        is_ret = (cond == 0xE) and (mnem == "bx") and (rm == 14)
        return 4, raw, f"{mnem + cs:<8} {ARM_REGS[rm]}", is_ret

    # B / BL
    if ((w >> 25) & 7) == 0b101:
        l_bit = (w >> 24) & 1
        imm = w & 0x00FFFFFF
        if imm & 0x00800000:
            imm -= 0x01000000
        target = (pc + 8 + (imm << 2)) & 0xFFFFFFFF
        mnem = ("bl" if l_bit else "b") + cs
        sym = addr_map.get(target & ~1) or addr_map.get(target)
        comment = f" ; {fmt_sym_note(sym)}" if sym else ""
        return 4, raw, f"{mnem:<8} 0x{target:08X}{comment}", False

    # LDM / STM
    if ((w >> 25) & 7) == 0b100:
        p, u, s, wb, l_bit = (w >> 24) & 1, (w >> 23) & 1, (w >> 22) & 1, (w >> 21) & 1, (w >> 20) & 1
        rn = (w >> 16) & 0xF
        mask = w & 0xFFFF
        suffix = ["da", "ia", "db", "ib"][(p << 1) | u]
        if rn == 13 and not l_bit and p and not u and wb:
            mnem = "push" + cs
            return 4, raw, f"{mnem:<8} {arm_reg_list(mask)}", False
        if rn == 13 and l_bit and not p and u and wb:
            mnem = "pop" + cs
            is_ret = (cond == 0xE) and bool(mask & 0x8000)
            return 4, raw, f"{mnem:<8} {arm_reg_list(mask)}", is_ret
        mnem = ("ldm" if l_bit else "stm") + suffix + cs
        bang = "!" if wb else ""
        hat = "^" if s else ""
        is_ret = (cond == 0xE) and bool(l_bit and (mask & 0x8000))
        return 4, raw, f"{mnem:<8} {ARM_REGS[rn]}{bang}, {arm_reg_list(mask)}{hat}", is_ret

    # LDR / STR / LDRB / STRB
    if ((w >> 26) & 3) == 0b01:
        i_reg, p, u, b, wb, l_bit = (w >> 25) & 1, (w >> 24) & 1, (w >> 23) & 1, (w >> 22) & 1, (w >> 21) & 1, (w >> 20) & 1
        rn = (w >> 16) & 0xF
        rd = (w >> 12) & 0xF
        mnem = ("ldr" if l_bit else "str") + ("b" if b else "") + cs
        sign = "" if u else "-"
        if not i_reg:
            imm12 = w & 0xFFF
            if rn == 15 and p and not b and l_bit:
                lit_addr = (pc + 8 + (imm12 if u else -imm12)) & 0xFFFFFFFF
                try:
                    val = rom.u32(lit_addr)
                    sym = addr_map.get(val & ~1) or addr_map.get(val)
                    extra = f" -> {fmt_sym_note(sym)}" if sym else ""
                    return 4, raw, f"{mnem:<8} {ARM_REGS[rd]}, [pc, #{sign}0x{imm12:X}] ; [0x{lit_addr:08X}] = 0x{val:08X}{extra}", False
                except ValueError:
                    pass
            off_s = f"#{sign}0x{imm12:X}" if imm12 else ""
        else:
            off_s = f"{sign}{fmt_arm_shift(w & 0xFFF)}"
        if p:
            addr_s = f"[{ARM_REGS[rn]}" + (f", {off_s}]" if off_s else "]") + ("!" if wb else "")
        else:
            addr_s = f"[{ARM_REGS[rn]}], {off_s or '#0'}"
        is_ret = (cond == 0xE) and l_bit and (rd == 15)
        return 4, raw, f"{mnem:<8} {ARM_REGS[rd]}, {addr_s}", is_ret

    # Halfword / signed byte load-store (Format: 000 P U I W L Rn Rd hi4 1 SH 1 lo4)
    if (w & 0x0E000090) == 0x00000090 and ((w >> 5) & 3) != 0:
        p, u, i_imm, wb, l_bit = (w >> 24) & 1, (w >> 23) & 1, (w >> 22) & 1, (w >> 21) & 1, (w >> 20) & 1
        sh = (w >> 5) & 3
        if not (not l_bit and sh != 1):
            rn, rd = (w >> 16) & 0xF, (w >> 12) & 0xF
            ty = {1: "h", 2: "sb", 3: "sh"}[sh]
            mnem = ("ldr" if l_bit else "str") + ty + cs
            sign = "" if u else "-"
            if i_imm:
                imm8 = ((w >> 4) & 0xF0) | (w & 0xF)
                off_s = f"#{sign}0x{imm8:X}" if imm8 else ""
            else:
                off_s = f"{sign}{ARM_REGS[w & 0xF]}"
            if p:
                addr_s = f"[{ARM_REGS[rn]}" + (f", {off_s}]" if off_s else "]") + ("!" if wb else "")
            else:
                addr_s = f"[{ARM_REGS[rn]}], {off_s or '#0'}"
            return 4, raw, f"{mnem:<8} {ARM_REGS[rd]}, {addr_s}", False

    # Data processing
    if ((w >> 26) & 3) == 0b00:
        # Exclude multiply / misc extension encodings with bit 7 & bit 4 set when not imm
        if not ((w & 0x02000090) == 0x00000090):
            i_bit = (w >> 25) & 1
            op = (w >> 21) & 0xF
            s_bit = (w >> 20) & 1
            rn = (w >> 16) & 0xF
            rd = (w >> 12) & 0xF
            ops = ["and", "eor", "sub", "rsb", "add", "adc", "sbc", "rsc", "tst", "teq", "cmp", "cmn", "orr", "mov", "bic", "mvn"]
            if op in (8, 9, 10, 11) and not s_bit:
                return 4, raw, f".word   0x{w:08X}", False
            if i_bit:
                rot = ((w >> 8) & 0xF) * 2
                imm8 = w & 0xFF
                val = ((imm8 >> rot) | (imm8 << (32 - rot))) & 0xFFFFFFFF if rot else imm8
                rhs = f"#0x{val:X}"
            else:
                rhs = fmt_arm_shift(w & 0xFFF)
            s_sfx = "s" if (s_bit and op not in (8, 9, 10, 11)) else ""
            mnem = ops[op] + s_sfx + cs
            if op in (13, 15):  # mov, mvn
                is_ret = (cond == 0xE) and (op == 13) and (rd == 15) and (rhs == "lr")
                return 4, raw, f"{mnem:<8} {ARM_REGS[rd]}, {rhs}", is_ret
            if op in (8, 9, 10, 11):  # tst, teq, cmp, cmn
                return 4, raw, f"{mnem:<8} {ARM_REGS[rn]}, {rhs}", False
            is_ret = (cond == 0xE) and (rd == 15)
            return 4, raw, f"{mnem:<8} {ARM_REGS[rd]}, {ARM_REGS[rn]}, {rhs}", is_ret

    return 4, raw, f".word   0x{w:08X}", False


def cmd_lookup(args):
    game = args.game.lower()
    if game in ("pon", "lon", "doja"):
        game = "mobile"
    query = args.query.strip()
    rows, _ = load_symbols(game, args.code)

    print(f"=== Symbol Lookup: game={game} query={query!r} ===")
    q_low = query.lower()
    q_addr = None
    if re.fullmatch(r"(?:0x)?[0-9a-fA-F]{7,8}", query):
        q_addr = parse_addr(query) & ~1

    sym_hits = []
    for r in rows:
        a = parse_addr(r["addr"]) & ~1
        if q_addr is not None:
            if a == q_addr or abs(a - q_addr) <= 0x40:
                sym_hits.append((abs(a - q_addr), r))
        else:
            blob = " ".join(str(r.get(k, "")) for k in TSV_FIELDS).lower()
            if q_low in blob:
                sym_hits.append((0, r))

    sym_hits.sort(key=lambda x: (x[0], parse_addr(x[1]["addr"])))
    if sym_hits:
        print(f"Matched {len(sym_hits)} symbol(s):")
        for dist, r in sym_hits[: args.max_hits]:
            tag = "EXACT" if (q_addr is not None and dist == 0) else (f"+/-0x{dist:X}" if q_addr is not None else "MATCH")
            print(
                f"  [{tag}] {r['addr']} ({r.get('rom','')}) {r.get('kind','')} {r['name']}"
                f" ({r.get('args_ret','')}) [{r.get('status','')}] -> {r.get('summary','')}"
                f"  ({r.get('note_ref','')})"
            )
    else:
        print("  (no matches in symbols.tsv)")

    search_roots = [DOCS_DIR / game, DOCS_DIR / "common"]
    if game in ("exe6", "exe6f"):
        search_roots.extend([DOCS_DIR / "context", DOCS_DIR / "research"])
    elif game == "exe3":
        search_roots.append(DOCS_DIR / "exe4" / "against-exe3.md")

    doc_hits = []
    needles = [q_low]
    if q_addr is not None:
        needles.append(f"{q_addr:08x}")
        needles.append(f"{q_addr:x}")

    for root in search_roots:
        files = [root] if root.is_file() else (sorted(root.rglob("*.md")) if root.is_dir() else [])
        for fp in files:
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    for lineno, line in enumerate(f, 1):
                        ll = line.lower()
                        if any(n in ll for n in needles):
                            rel = fp.relative_to(REPO_ROOT)
                            doc_hits.append((str(rel), lineno, line.strip()[:160]))
                            if len(doc_hits) >= args.max_hits * 2:
                                break
            except OSError:
                continue

    print(f"\n=== Doc Mentions ({len(doc_hits)} found, max {args.max_hits} shown) ===")
    if not doc_hits:
        print("  (no doc mentions found)")
    for rel, ln, txt in doc_hits[: args.max_hits]:
        print(f"  {rel}:{ln}: {txt}")


def cmd_disasm(args):
    game = args.game.lower()
    rom_path = resolve_rom(game, args.rom, args.code)
    rom = GbaRom(rom_path)
    rom_code = args.code or rom.code
    _, addr_map = load_symbols(game, rom_code)

    pc = parse_addr(args.addr) & (~3 if args.arm else ~1)
    hdr_sym = addr_map.get(pc)
    hdr_extra = f"  [{fmt_sym_note(hdr_sym)}]" if hdr_sym else ""
    mode = "ARM32" if args.arm else "Thumb"
    print(f"; ROM: {rom_path.name} ({rom.code}) [{mode}] @ {fmt_addr(pc)}{hdr_extra}")

    for i in range(args.count):
        if i > 0 and pc in addr_map:
            print(f"; --- {fmt_sym_note(addr_map[pc])} ---")
        size, raw, text, is_ret = disasm_arm_one(rom, pc, addr_map) if args.arm else disasm_thumb_one(rom, pc, addr_map)
        print(f"0x{pc:08X}: {raw}  {text}")
        pc += size
        if args.until_ret and is_ret:
            break


def cmd_table(args):
    game = args.game.lower()
    rom_path = resolve_rom(game, args.rom, args.code)
    rom = GbaRom(rom_path)
    rom_code = args.code or rom.code
    _, addr_map = load_symbols(game, rom_code)

    addr = parse_addr(args.addr)
    off = rom.map_addr(addr)
    print(f"; Table @ {fmt_addr(addr)} in {rom_path.name} ({rom.code}), entries={args.entries}, stride=0x{args.stride:X}")
    for i in range(args.entries):
        eoff = off + i * args.stride
        if eoff + args.stride > len(rom.data):
            break
        chunk = rom.data[eoff : eoff + args.stride]
        if args.ptrs and args.stride == 4:
            val = struct.unpack_from("<I", chunk, 0)[0]
            sym = addr_map.get(val & ~1) or addr_map.get(val)
            note = f"  ; {fmt_sym_note(sym)}" if sym else ""
            print(f"  [{i:3d} / 0x{i:02X}] {fmt_addr(addr + i * 4)}: {fmt_addr(val)}{note}")
        else:
            hexs = " ".join(f"{b:02X}" for b in chunk)
            print(f"  [{i:3d} / 0x{i:02X}] {fmt_addr(addr + i * args.stride)}: {hexs}")


def cmd_add_symbol(args):
    game = args.game.lower()
    tsv_path = DOCS_DIR / game / "symbols.tsv"
    tsv_path.parent.mkdir(parents=True, exist_ok=True)

    addr_val = parse_addr(args.addr)
    if args.kind == "fn":
        addr_val &= ~1
    addr_norm = fmt_addr(addr_val)
    rom_norm = args.rom.upper()

    rows = {}
    if tsv_path.is_file():
        with open(tsv_path, "r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f, delimiter="\t"):
                if r.get("addr"):
                    rows[(fmt_addr(parse_addr(r["addr"])), (r.get("rom") or "").upper())] = r

    key = (addr_norm, rom_norm)
    existed = key in rows
    rows[key] = {
        "addr": addr_norm,
        "rom": rom_norm,
        "kind": args.kind,
        "name": args.name,
        "args_ret": args.sig,
        "status": args.status,
        "note_ref": args.note,
        "summary": args.summary.replace("\t", " ").replace("\n", " "),
    }

    sorted_rows = sorted(rows.values(), key=lambda r: (parse_addr(r["addr"]), r["rom"]))
    with open(tsv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=TSV_FIELDS, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(sorted_rows)

    action = "Updated" if existed else "Added"
    print(f"{action} {addr_norm} ({rom_norm}) {args.name} in {tsv_path.relative_to(REPO_ROOT)} (total={len(sorted_rows)})")


def main():
    p = argparse.ArgumentParser(description="Symbol-aware Rockman EXE ROM RE helper")
    sub = p.add_subparsers(dest="cmd", required=True)

    p_lu = sub.add_parser("lookup", help="Search symbols.tsv and docs before disassembling")
    p_lu.add_argument("game", help="Game key: exe1..exe6, exe6f, exe45, exegp")
    p_lu.add_argument("query", help="Hex address or keyword")
    p_lu.add_argument("--code", help="Optional 4-char ROM code filter (e.g. A6BE, A3XE)")
    p_lu.add_argument("--max-hits", type=int, default=20)
    p_lu.set_defaults(func=cmd_lookup)

    p_da = sub.add_parser("disasm", help="Disassemble Thumb-1 instructions with symbol annotation")
    p_da.add_argument("game", help="Game key: exe1..exe6, exe6f, exe45, exegp")
    p_da.add_argument("addr", help="ROM or IWRAM address (e.g. 0x08007558 or 0x03007020)")
    p_da.add_argument("--count", type=int, default=50, help="Max instructions")
    p_da.add_argument("--until-ret", action="store_true", help="Stop at first pop {..., pc} or bx lr")
    p_da.add_argument("--rom", help="Explicit ROM file path")
    p_da.add_argument("--code", help="4-char ROM code (e.g. A6BE, A3XE, A6BJ, A3XJ)")
    p_da.add_argument("--arm", action="store_true", help="Disassemble ARM32 instructions instead of Thumb")
    p_da.set_defaults(func=cmd_disasm)

    p_tb = sub.add_parser("table", help="Dump pointer or fixed-stride ROM table")
    p_tb.add_argument("game", help="Game key: exe1..exe6, exe6f, exe45, exegp")
    p_tb.add_argument("addr", help="ROM table address")
    p_tb.add_argument("--entries", type=int, default=16)
    p_tb.add_argument("--stride", type=int, default=4)
    p_tb.add_argument("--ptrs", action="store_true", help="Decode 4-byte entries as pointers with symbol notes")
    p_tb.add_argument("--rom", help="Explicit ROM file path")
    p_tb.add_argument("--code", help="4-char ROM code")
    p_tb.set_defaults(func=cmd_table)

    p_as = sub.add_parser("add-symbol", help="Add or update a verified symbol in docs/<game>/symbols.tsv")
    p_as.add_argument("game", help="Game key: exe1..exe6, exe45")
    p_as.add_argument("addr", help="Hex address (e.g. 0x08007558)")
    p_as.add_argument("rom", help="4-char ROM code or ALL (e.g. A6BE, A3XE, ALL)")
    p_as.add_argument("name", help="Symbol identifier")
    p_as.add_argument("--kind", default="fn", choices=["fn", "table", "ram", "iwram", "data"])
    p_as.add_argument("--sig", default="-", help="Args/return signature or size")
    p_as.add_argument("--status", default="verified", choices=["verified", "inferred", "wip"])
    p_as.add_argument("--note", default="-", help="Relative doc path (e.g. docs/exe3/notes/foo.md)")
    p_as.add_argument("--summary", required=True, help="Concise verified description")
    p_as.set_defaults(func=cmd_add_symbol)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
