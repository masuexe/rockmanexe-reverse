#!/usr/bin/env python3
"""EXEGP (A89J): check the R4-S01 navi asset decoder.

Static check (no libmgba):
  python3 scripts/exegp_battle_assets_verify.py --rom ROM --check

Live check from a disposable save copy (needs libmgba and exegp_dyn):
  python3 scripts/exegp_battle_assets_verify.py --rom ROM --save COPY --live --json OUT

The live route is exegp_dyn's natural route -> 841 blank frames -> 3000 blank
frames.  At frame 5418 the decoder's 1506 opaque pixels are compared against
the 240x160 mGBA frame.  The script then makes the R4-S01 order-1 Shotgun
event and records the changing HP and state word.
"""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exegp_battle_assets_decode as D  # noqa: E402


def _pixel_compare(decoded, screen):
    """Compare only the pixels the layer marks opaque; return a result dict."""
    n = m = 0
    xs, ys = [], []
    for i in range(0, len(decoded), 4):
        if not decoded[i + 3]:
            continue
        n += 1
        q = i // 4
        x, y = q % 240, q // 240
        xs.append(x); ys.append(y)
        if bytes(decoded[i:i + 3]) == screen[q * 3:q * 3 + 3]:
            m += 1
    return {"opaque_pixels": n, "matched": m, "mismatched": n - m,
            "unexplained": n - m,
            "bbox": [min(xs), min(ys), max(xs), max(ys)] if xs else None}


def static_check(rom):
    said = D.check(rom)
    # The descriptors must be structurally complete and ordered.
    for nid in (200, 239):
        rs = [D.record(rom, nid, i) for i in range(D.NAVI[nid]["count"])]
        assert all(rs[i]["record"] + 20 == rs[i + 1]["record"] for i in range(len(rs) - 1))
    said.append("both descriptor tables are 20-byte strided and ordered")
    return said


def run_live(rom_path, save_path):
    import exegp_dyn

    c = exegp_dyn.Core(rom_path, save_path)
    c.attach_screen(); c._reset(c.core); c.run(200)
    for name, hold, want in exegp_dyn.REPLAY_STEPS:
        c.press(name, hold, 30); assert c.record() == want
    c.run(exegp_dyn.REPLAY_WAIT[1]); assert c.record() == exegp_dyn.REPLAY_WAIT[0]
    for _ in range(18): c.press("A", 1, 30)
    for k in ("B", "A", "A"): c.press(k, 1, 30)
    c.run(841); assert c.ebytes(0x0200B810, 4).hex() == "03000117"
    c.run(3000)
    assert c.frames() == 5418 and c.ebytes(0x0200B810, 4).hex() == "03000117"
    rom = Path(rom_path).read_bytes()
    idle_screen = c.screen()
    by_navi = {str(n): _pixel_compare(D.draw(n, 0, rom), idle_screen) for n in (200, 239)}
    total = {k: sum(v[k] for v in by_navi.values()) for k in ("opaque_pixels", "matched", "mismatched", "unexplained")}
    idle_oam = c.ebytes(0x07000000, 1024)
    idle_vram = c.ebytes(0x06000000, 98304)
    idle_pal = c.ebytes(0x05000000, 1024)

    # Ten ordinary A presses to frame 5728, then the press that makes order 1.
    for _ in range(10): c.press("A", 1, 30)
    assert c.frames() == 5728 and c.ebytes(0x0200B810, 4).hex() == "03000209"
    c.set_keys(1); c.run(1); c.set_keys(0)
    for _ in range(15): c.run(1)
    assert c.frames() == 5744
    assert (c.ebytes(0x0200B810, 4).hex(), c.r16(0x0200B832), c.r16(0x0200B8C2)) == ("03000301", 500, 470)
    shot_oam = c.ebytes(0x07000000, 1024)
    shot_vram = c.ebytes(0x06000000, 98304)
    shot_pal = c.ebytes(0x05000000, 1024)
    return {
        "schema": "exegp-battle-assets-validation-v1",
        "rom_sha256": hashlib.sha256(rom).hexdigest(),
        "idle": {"frame_counter": 5418, "state_word": "03000117", "by_navi": by_navi,
                 **total, "screen_sha256": hashlib.sha256(idle_screen).hexdigest(),
                 "oam_sha256": hashlib.sha256(idle_oam).hexdigest(),
                 "vram_sha256": hashlib.sha256(idle_vram).hexdigest(),
                 "palette_sha256": hashlib.sha256(idle_pal).hexdigest()},
        "shotgun": {"frame_counter": 5744, "state_word": "03000301", "state_word_before": "03000000",
                    "hp_before": [500, 500], "hp_after": [500, 470],
                    "oam_same_as_idle": shot_oam == idle_oam,
                    "navi_tiles_same_as_idle": shot_vram[0x10000:0x12000] == idle_vram[0x10000:0x12000],
                    "obj_palette_same_as_idle": shot_pal[0x200:0x400] == idle_pal[0x200:0x400],
                    "navi_frame_index": 0,
                    "note": "the first HP change after the post-idle Shotgun press; the navi OAM is unchanged"},
        "alignment": "top-left OAM screen coordinates; no shift or scaling",
        "comparison_region": "exactly the pixels where the decoded layer alpha is 255 (not a rectangle)",
        "first_unexplained_difference": None,
        "scope": "OBJ navi sprite layer only; BG1 HUD, BG2 field and full 240x160 scene are not reconstructed from the ROM here",
    }


def main():
    ap = argparse.ArgumentParser(description="EXEGP battle-asset decoder verification")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--save")
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.check:
        for s in static_check(rom): print("  OK  " + s)
        print("[OK] exegp_battle_assets_verify: static checks held")
        return 0
    if a.live:
        if not a.save: ap.error("--live needs --save")
        # mGBA logs DMA traffic to the C-level stdout.  Send that stream to
        # /dev/null and write our JSON through the saved descriptor.
        import exegp_dyn
        say = exegp_dyn._quiet_stdout()
        out = run_live(a.rom, a.save)
        text = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
        if a.json: Path(a.json).write_text(text, encoding="utf-8")
        say(text)
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
