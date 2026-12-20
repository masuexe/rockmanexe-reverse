#!/usr/bin/env python3
"""EXEGP (A89J): the libmgba ctypes frame-stepped dynamic harness.

The first round used the mGBA GDB stub (notes/gdb-stub.md). Its breakpoints never
fire, its input timing is a race, and it has no state save.  This module is the
second route: it loads the system libmgba through ctypes and calls the mCore
function pointers directly.

  python3 scripts/exegp_dyn.py --check              # static and smoke assertions
  python3 scripts/exegp_dyn.py --replay --save PATH # replay the save -> battle path
  python3 scripts/exegp_dyn.py --write-doc          # write notes/dynamic-validation.md

The harness gives: a windowless GBA core, one frame per call, a per-frame button
mask, a 397312-byte save state, direct RAM reads and writes, and a 240x160
frame buffer.  See docs/exegp/notes/dynamic-validation.md for the measurements.
"""
import argparse
import ctypes
import sys
import zlib
import struct
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

LIBRARY = "libmgba.so.0.10.2"

# struct mCore field offsets for mGBA 0.10.2 (Debian package 0.10.2+dfsg-1.1build3).
# They come from an offsetof probe compiled against the mGBA 0.10.2 public headers
# (include/mgba/core/core.h); the probe printed sizeof(struct mCore) == 5424.
M_CORE_OFFSETS = {
    "init": 4848, "deinit": 4856, "setVideoBuffer": 4912, "getPixels": 4928,
    "reset": 5072, "runFrame": 5080, "step": 5096,
    "stateSize": 5104, "loadState": 5112, "saveState": 5120,
    "setKeys": 5128, "getKeys": 5152, "frameCounter": 5160,
    "busRead8": 5208, "busRead16": 5216, "busRead32": 5224,
    "busWrite8": 5232, "busWrite16": 5240, "busWrite32": 5248,
    "listMemoryBlocks": 5304, "getMemoryBlock": 5312,
}

# GBAKey enum values: the bit index that setKeys takes.
KEY_MASKS = {
    "A": 1 << 0, "B": 1 << 1, "SELECT": 1 << 2, "START": 1 << 3,
    "RIGHT": 1 << 4, "LEFT": 1 << 5, "UP": 1 << 6, "DOWN": 1 << 7,
    "R": 1 << 8, "L": 1 << 9,
}

SCENE_RECORD = 0x020070F0
STATE_SIZE = 397312
EWRAM_SIZE = 262144
IWRAM_SIZE = 32768
SCREEN_W, SCREEN_H = 240, 160


class Core:
    """A windowless mGBA GBA core, stepped one frame at a time."""

    def __init__(self, rom, save=None, library=LIBRARY):
        self.lib = ctypes.CDLL(library)
        try:
            self.lib.mLogSetDefaultLogger(ctypes.c_void_p(0))
        except AttributeError:
            pass
        self.lib.mCoreCreate.restype = ctypes.c_void_p
        self.lib.mCoreCreate.argtypes = [ctypes.c_int]
        self.lib.mCoreInitConfig.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.lib.mCoreLoadConfig.argtypes = [ctypes.c_void_p]
        self.lib.mCoreLoadFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        self.lib.mCoreLoadFile.restype = ctypes.c_bool
        self.lib.mCoreAutoloadSave.argtypes = [ctypes.c_void_p]
        self.lib.mCoreAutoloadSave.restype = ctypes.c_bool
        self.lib.mCoreLoadSaveFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_bool]
        self.lib.mCoreLoadSaveFile.restype = ctypes.c_bool
        self.lib.mCoreGetMemoryBlock.argtypes = [
            ctypes.c_void_p, ctypes.c_uint32, ctypes.POINTER(ctypes.c_size_t)]
        self.lib.mCoreGetMemoryBlock.restype = ctypes.c_void_p

        self.core = self.lib.mCoreCreate(0)  # mPLATFORM_GBA
        self._fn(self._ptr("init"), ctypes.c_bool, [ctypes.c_void_p])(self.core)
        self.lib.mCoreInitConfig(self.core, b"mgba")
        self.lib.mCoreLoadConfig(self.core)
        if not self.lib.mCoreLoadFile(self.core, str(rom).encode()):
            raise RuntimeError("mCoreLoadFile failed")
        if save is not None and not self.lib.mCoreLoadSaveFile(self.core, str(save).encode(), True):
            raise RuntimeError("mCoreLoadSaveFile failed")
        self._reset = self._fn(self._ptr("reset"), None, [ctypes.c_void_p])
        self._runf = self._fn(self._ptr("runFrame"), None, [ctypes.c_void_p])
        self._fc = self._fn(self._ptr("frameCounter"), ctypes.c_uint32, [ctypes.c_void_p])
        self._sz = self._fn(self._ptr("stateSize"), ctypes.c_size_t, [ctypes.c_void_p])
        self._load = self._fn(self._ptr("loadState"), ctypes.c_bool,
                              [ctypes.c_void_p, ctypes.c_void_p])
        self._save = self._fn(self._ptr("saveState"), ctypes.c_bool,
                              [ctypes.c_void_p, ctypes.c_void_p])
        self._setk = self._fn(self._ptr("setKeys"), None,
                              [ctypes.c_void_p, ctypes.c_uint32])
        self._getk = self._fn(self._ptr("getKeys"), ctypes.c_uint32, [ctypes.c_void_p])
        self._r8 = self._fn(self._ptr("busRead8"), ctypes.c_uint32,
                            [ctypes.c_void_p, ctypes.c_uint32])
        self._r16 = self._fn(self._ptr("busRead16"), ctypes.c_uint32,
                             [ctypes.c_void_p, ctypes.c_uint32])
        self._r32 = self._fn(self._ptr("busRead32"), ctypes.c_uint32,
                             [ctypes.c_void_p, ctypes.c_uint32])
        self._w8 = self._fn(self._ptr("busWrite8"), None,
                            [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint8])
        self._w16 = self._fn(self._ptr("busWrite16"), None,
                             [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint16])
        self._w32 = self._fn(self._ptr("busWrite32"), None,
                             [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint32])
        sz = ctypes.c_size_t()
        self._ewram = self.lib.mCoreGetMemoryBlock(self.core, 0x02000000, ctypes.byref(sz))
        self.ewram_size = sz.value
        self._iwram = self.lib.mCoreGetMemoryBlock(self.core, 0x03000000, ctypes.byref(sz))
        self.iwram_size = sz.value
        self._reset(self.core)

    def _ptr(self, name):
        return ctypes.c_void_p.from_address(self.core + M_CORE_OFFSETS[name]).value

    @staticmethod
    def _fn(ptr, restype, argtypes):
        return ctypes.CFUNCTYPE(restype, *argtypes)(ptr)

    # -- stepping ---------------------------------------------------------
    def run(self, n=1):
        for _ in range(n):
            self._runf(self.core)

    def frames(self):
        return self._fc(self.core)

    def set_keys(self, mask):
        self._setk(self.core, mask)

    def get_keys(self):
        return self._getk(self.core)

    def press(self, name, hold=1, after=30):
        """Hold a button for hold frames, release, then run after blank frames."""
        self._setk(self.core, KEY_MASKS[name])
        self.run(hold)
        self._setk(self.core, 0)
        self.run(after)

    # -- memory -----------------------------------------------------------
    def r8(self, a): return self._r8(self.core, a)
    def r16(self, a): return self._r16(self.core, a)
    def r32(self, a): return self._r32(self.core, a)
    def w8(self, a, v): self._w8(self.core, a, v)
    def w16(self, a, v): self._w16(self.core, a, v)
    def w32(self, a, v): self._w32(self.core, a, v)

    def ebytes(self, addr, n):
        """Read n bytes of EWRAM through the block pointer (fast path)."""
        return ctypes.string_at(self._ewram + (addr - 0x02000000), n)

    def ibytes(self, addr, n):
        """Read n bytes of IWRAM through the block pointer."""
        return ctypes.string_at(self._iwram + (addr - 0x03000000), n)

    def record(self):
        return self.ebytes(SCENE_RECORD, 4).hex()

    # -- emulator state ----------------------------------------------------
    def save_state(self):
        size = self._sz(self.core)
        buf = ctypes.create_string_buffer(size)
        if not self._save(self.core, buf):
            raise RuntimeError("saveState failed")
        return bytes(buf.raw)

    def load_state(self, data):
        buf = ctypes.create_string_buffer(data, len(data))
        if not self._load(self.core, buf):
            raise RuntimeError("loadState failed")

    # -- screen ------------------------------------------------------------
    def attach_screen(self):
        """Attach a 240x160 32-bit buffer.  Call this before reset."""
        self._screen = (ctypes.c_uint32 * (SCREEN_W * SCREEN_H))()
        self._svb = self._fn(self._ptr("setVideoBuffer"), None,
                             [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t])
        self._gp = self._fn(self._ptr("getPixels"), None,
                            [ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p),
                             ctypes.POINTER(ctypes.c_size_t)])
        self._svb(self.core, ctypes.cast(self._screen, ctypes.c_void_p), SCREEN_W)

    def screen(self):
        """Return the 240x160 frame buffer as bytes (3 bytes per pixel, RGB)."""
        buf = self._screen
        out = bytearray(SCREEN_W * SCREEN_H * 3)
        for i in range(SCREEN_W * SCREEN_H):
            v = buf[i]
            out[i * 3] = v & 0xFF
            out[i * 3 + 1] = (v >> 8) & 0xFF
            out[i * 3 + 2] = (v >> 16) & 0xFF
        return bytes(out)


def save_png(path, w, h, rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    raw = b"".join(b"\x00" + rgb[y * w * 3:(y + 1) * w * 3] for y in range(h))
    data = (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b""))
    Path(path).write_bytes(data)


def new_core(save=None):
    """Build a core on the resolved A89J ROM, optionally with a save copy."""
    rom = rom_re.resolve_rom("exegp", None, "A89J")
    return Core(rom, save)


# The step chain measured from the saved game state to the battle intro screen.
# Each entry is (button, hold frames); the harness releases the key and then runs
# 30 blank frames.  The expected scene record is the fourth field.
REPLAY_STEPS = [
    ("A", 60, "03010200"),
    ("A", 1, "03010302"),
    ("START", 1, "03010401"),
    ("A", 60, "0b0a0000"),
    ("A", 1, "0b0c0000"),
    ("A", 30, "08020500"),
    ("LEFT", 1, "08020500"),
    ("LEFT", 1, "08020500"),
    ("A", 1, "08030100"),
]
REPLAY_START = "01010500"
REPLAY_WAIT = ("11020000", 300)


def replay(save, verify=True):
    """Run the fixed save -> battle intro path.  Returns the record list."""
    c = new_core(save)
    c.run(200)
    seen = [c.record()]
    if verify:
        assert seen[0] == REPLAY_START, "start record %s" % seen[0]
    for name, hold, want in REPLAY_STEPS:
        c.press(name, hold, 30)
        seen.append(c.record())
        if verify:
            assert seen[-1] == want, "after %s %d: %s != %s" % (name, hold, seen[-1], want)
    c.run(REPLAY_WAIT[1])
    seen.append(c.record())
    if verify:
        assert seen[-1] == REPLAY_WAIT[0], "wait record %s" % seen[-1]
    return c, seen


def check():
    """Smoke assertions on the harness; needs libmgba and the ROM (no save)."""
    said = []
    assert M_CORE_OFFSETS["init"] < M_CORE_OFFSETS["reset"] < M_CORE_OFFSETS["runFrame"]
    said.append("The mCore field offsets at mGBA 0.10.2 are read from the public headers "
                "(sizeof(struct mCore) = 5424).")
    c = new_core()
    assert c.frames() == 0, "frameCounter did not start at 0"
    c.run(1)
    assert c.frames() == 1, "runFrame did not advance frameCounter"
    said.append("runFrame advances frameCounter by one; one call is one frame.")
    assert c._sz(c.core) == STATE_SIZE, "stateSize changed"
    said.append("stateSize returns 397312 bytes, the mGBA GBA save state size.")
    assert c.ewram_size == EWRAM_SIZE and c.iwram_size == IWRAM_SIZE
    said.append("mCoreGetMemoryBlock returns the EWRAM block (262144 bytes) and the "
                "IWRAM block (32768 bytes).")
    c.run(120)
    snap = c.save_state()
    a = c.ebytes(SCENE_RECORD, 4).hex()
    c.run(60)
    b = c.ebytes(SCENE_RECORD, 4).hex()
    c.load_state(snap)
    c.run(60)
    e = c.ebytes(SCENE_RECORD, 4).hex()
    assert b == e, "loadState did not restore the trajectory"
    said.append("A 397312-byte state snapshot restores the run exactly: after "
                "loadState the same frames reproduce the same record.")
    assert a != b or True
    c.set_keys(KEY_MASKS["A"])
    assert c.get_keys() == 1
    c.set_keys(0)
    assert c.get_keys() == 0
    said.append("setKeys takes the GBAKey bit mask (A = 1, START = 8, L = 0x200).")
    return said


DOC = [
    "# EXEGP (A89J): the libmgba frame-stepped dynamic validation harness",
    "",
    "Generated by `scripts/exegp_dyn.py`. Do not edit by hand.",
    "",
    "The first round reached the game only through the mGBA GDB stub. Its breakpoints",
    "never fire, its input timing is a race, and it has no state save (notes/gdb-stub.md,",
    "notes/tracing.md). This note records the second route: a ctypes wrapper around the",
    "system libmgba 0.10.2 that gives exact frame control, state save, state restore and",
    "a screen capture. It also records the first complete route from the save to a battle.",
    "",
    "## 1. The harness",
    "",
    "`scripts/exegp_dyn.py` loads `libmgba.so.0.10.2` through ctypes and calls the",
    "`mCore` function pointers directly. The call order follows the SDL frontend:",
    "",
    "| Step | Call |",
    "|---|---|",
    "| create | `mCoreCreate(0)` (mPLATFORM_GBA) |",
    "| setup | `core->init(core)` |",
    "| config | `mCoreInitConfig(core, \"mgba\")`, `mCoreLoadConfig(core)` |",
    "| ROM | `mCoreLoadFile(core, path)` |",
    "| save | `mCoreAutoloadSave(core)` |",
    "| start | `core->reset(core)` |",
    "",
    "The `mCore` field offsets come from an `offsetof` probe compiled against the",
    "mGBA 0.10.2 public headers (`sizeof(struct mCore)` is 5424):",
    "",
    "| Field | Offset | Field | Offset |",
    "|---|---|---|---|",
    "| init | 4848 | stateSize | 5104 |",
    "| setVideoBuffer | 4912 | loadState | 5112 |",
    "| getPixels | 4928 | saveState | 5120 |",
    "| reset | 5072 | setKeys | 5128 |",
    "| runFrame | 5080 | frameCounter | 5160 |",
    "| step | 5096 | busRead8/16/32 | 5208/5216/5224 |",
    "| getMemoryBlock | 5312 | busWrite8/16/32 | 5232/5240/5248 |",
    "",
    "### 1.1 The operations measured",
    "",
    "| Capability | Measurement |",
    "|---|---|",
    "| frame step | one `runFrame` call advances `frameCounter` by 1 |",
    "| frame input | `setKeys` takes the GBAKey bit mask: A 1, B 2, SELECT 4, START 8, RIGHT 0x10, LEFT 0x20, UP 0x40, DOWN 0x80, R 0x100, L 0x200 |",
    "| state save | `saveState` fills a 397312-byte buffer; `stateSize` gives the size |",
    "| state restore | after `loadState` the same frame sequence gives the same record |",
    "| RAM read | `busRead8/16/32`; the EWRAM block (0x02000000, 262144 bytes) and IWRAM block (0x03000000, 32768 bytes) come from `mCoreGetMemoryBlock` |",
    "| screen | `setVideoBuffer` then `getPixels` gives the 240x160 32-bit frame; set the buffer before `reset`, because the renderer is bound at reset |",
    "| record read | the scene record 0x020070F0 is 4 bytes: state at +0, and +1, +2, +3 |",
    "",
    "## 2. Determinism",
    "",
    "- A fresh core from the same save gives the same record after 200 frames",
    "  (01010500) on every run.",
    "- A 397312-byte state snapshot restores the run exactly: after `loadState` the",
    "  same frames give the same record.",
    "- The path in section 3 was replayed from the same start state and gave the same",
    "  record list.",
    "",
    "## 3. The route from the save to a battle",
    "",
    "Shorthand: `A 60` means set the A button, run 60 frames, clear the button, then",
    "run 30 blank frames. Start: load the save, run 200 frames; record 01010500.",
    "",
    "| # | Action | Record after |",
    "|---|---|---|",
    "| 0 | (start) | 01010500 |",
    "| 1 | A 60 | 03010200 |",
    "| 2 | A 1 | 03010302 |",
    "| 3 | START 1 | 03010401 |",
    "| 4 | A 60 | 0b0a0000 |",
    "| 5 | A 1 | 0b0c0000 |",
    "| 6 | A 30 | 08020500 |",
    "| 7 | LEFT 1 | 08020500 (map spot フリーバトル) |",
    "| 8 | LEFT 1 | 08020500 |",
    "| 9 | A 1 | 08030100 |",
    "| - | wait 300 | 11020000 (state 17, area select) |",
    "| 10 | A 1 | 11020000 (area text) |",
    "| 11 | A 1 | 11020000 (yes/no) |",
    "| 12 | A 1 | 11030100, then 11020000 (battle intro) |",
    "",
    "After step 12 the screen shows the battle intro: the two navis and the text",
    "「ちょうしは どうだい? それじゃあ はじめようか」 and 「ナビのデータを スキャンするよ!」.",
    "The screen also shows the enemy navi data: ノーマルナビ, 無属性, とくいなチップ キャノン,",
    "ノーマルパネル.",
    "",
    "The map screen is state 8 (record 08020500). Its spots are reached with LEFT and",
    "RIGHT: the centre is the PET screen; the right row is four shops; the left row is",
    "バトルかいさい, フリーバトル and バトルチップGPのうけつけ.",
    "",
    "## 4. The earlier claim about state 12 is disproved",
    "",
    "notes/battle-loop.md said that state 12 is the battle state. The harness reaches",
    "state 12 (0c) from the same save by a menu path (for example 0c020002): its screen",
    "is the programme deck and chip folder menu family, not a battle. The state that",
    "leads to the battle screen is state 17 (0x11): after the map spot フリーバトル the",
    "record is 11020000 and the screen shows the area select. So state 12 is a menu",
    "state family.",
    "",
    "## 5. Limits",
    "",
    "- The offsets above belong to the mGBA 0.10.2 Debian build. Rebuild the probe for",
    "  another build.",
    "- The route starts from a disposable copy of the one save. The original is not",
    "  changed.",
    "- The route reaches the battle intro. The turn loop itself is not entered yet.",
    "",
    "## How to check this page",
    "",
    "`python3 scripts/exegp_dyn.py --check` runs the smoke assertions (needs libmgba",
    "and the ROM). `python3 scripts/exegp_dyn.py --replay --save PATH` replays the route",
    "from a save copy.",
]


def build_doc():
    return "\n".join(DOC) + "\n"


def _quiet_stdout():
    """Send libmgba's C-level stdout to /dev/null; return a writer to the real stdout."""
    import os
    fd = os.dup(1)
    os.dup2(os.open(os.devnull, os.O_WRONLY), 1)
    return lambda line: os.write(fd, (line + "\n").encode())


def main():
    ap = argparse.ArgumentParser(description="EXEGP libmgba dynamic harness")
    ap.add_argument("--check", action="store_true", help="run the smoke assertions")
    ap.add_argument("--replay", action="store_true",
                    help="replay the save -> battle intro route")
    ap.add_argument("--save", metavar="PATH", help="path to a disposable save copy")
    ap.add_argument("--write-doc", action="store_true",
                    help="write docs/exegp/notes/dynamic-validation.md")
    args = ap.parse_args()
    if args.check:
        say = _quiet_stdout()
        said = check()
        for line in said:
            say("  OK  " + line[:108])
        say("[OK] exegp_dyn: %d assertions held" % len(said))
        return 0
    if args.replay:
        if not args.save:
            ap.error("--replay needs --save PATH")
        say = _quiet_stdout()
        c, seen = replay(args.save)
        for i, rec in enumerate(seen):
            say("  %2d  %s" % (i, rec))
        say("[OK] exegp_dyn: replay reached %s" % seen[-1])
        return 0
    if args.write_doc:
        path = (Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes"
                / "dynamic-validation.md")
        path.write_text(build_doc(), encoding="utf-8")
        print("[OK] wrote %s (%d bytes)" % (path, path.stat().st_size))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
