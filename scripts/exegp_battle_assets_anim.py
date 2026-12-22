#!/usr/bin/env python3
"""EXEGP (A89J): the navi animation-token state and its ROM-only frame decoder.

The runtime state is a 0x80-byte object per battle unit.  Its animation fields
are group byte 0x1C, sub byte 0x1D, token byte 0x1E, script byte 0x74 and
cursor byte 0x75.  This script reads the token/script tables and renders one
token frame from the ROM only.

  python3 scripts/exegp_battle_assets_anim.py --rom ROM --check
  python3 scripts/exegp_battle_assets_anim.py --rom ROM --json animation_state.json
"""
import argparse
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import exegp_battle_assets_decode as D  # noqa: E402

BASE = 0x08000000

# group index and sub index are the two bytes at state+0x1C and state+0x1D.
# The table walk is 0x081CC950[group] -> sub pointer -> token list.
ANIM = {
    200: {"name": "ロックマン", "group": 0, "sub": 0, "state_obj": 0x0200530C,
          "script_table": 0x084406E4, "script_count": 23,
          "token_table": 0x084436E4, "token_count": 37, "mirror": False},
    239: {"name": "ノーマルナビ", "group": 1, "sub": 39, "state_obj": 0x02005280,
          "script_table": 0x08443168, "script_count": 23,
          "token_table": 0x08455E08, "token_count": 30, "mirror": True},
}
# The two coordinates are the origin in the token part block.
ORIGIN_X, ORIGIN_Y = 60, 80
MIRROR_X = 241


def _u16(rom, at):
    return struct.unpack_from("<H", rom, at - BASE)[0]


def _u32(rom, at):
    return struct.unpack_from("<I", rom, at - BASE)[0]


def script_entries(rom, navi_id):
    """Return [[(token, count), ...], ...] for the 23 scripts of one navi.

    Script words are u16 LE: low byte = token, high byte = count.  0xff00
    terminates the script.  A count is the normal duration; an observed
    hit-stop can add frames to the total (see battle-assets-animation.md).
    """
    out = []
    for i in range(ANIM[navi_id]["script_count"]):
        p = _u32(rom, ANIM[navi_id]["script_table"] + 4 * i)
        words = []
        for k in range(256):
            w = _u16(rom, p + 2 * k)
            if w == 0xFF00:
                break
            tok = w & 0xFF
            cnt = w >> 8
            if tok >= ANIM[navi_id]["token_count"] or cnt == 0:
                raise ValueError("bad script word %04X at %08X" % (w, p + 2 * k))
            words.append((tok, cnt))
        else:
            raise ValueError("script has no terminator")
        out.append(words)
    return out


def token_entry(rom, navi_id, token):
    """Return the 8-byte token entry fields for a token."""
    if not (0 <= token < ANIM[navi_id]["token_count"]):
        raise IndexError(token)
    at = ANIM[navi_id]["token_table"] + 8 * token
    ptr = _u32(rom, at)
    return {"pointer": ptr, "part_count": rom[at - BASE + 4], "record": rom[at - BASE + 5]}


def parts(rom, navi_id, token):
    """Return the 12-byte part tuple list of a token."""
    e = token_entry(rom, navi_id, token)
    out = []
    for i in range(e["part_count"]):
        raw = struct.unpack_from("<6h", rom, e["pointer"] - BASE + 12 * i)
        out.append({"sx": raw[0] / 256.0, "sy": raw[1] / 256.0,
                    "packed": raw[2] & 0xFFFF, "tile": raw[3] & 0xFFFF,
                    "w0": raw[4], "w1": raw[5]})
    return out


def token_pixels(rom, navi_id, token):
    """Decode one token into {screen_xy: (r,g,b)} or return (dict, record)."""
    e = token_entry(rom, navi_id, token)
    rec_index = e["record"]
    bank = D.tile_bank(rom, navi_id, rec_index)
    rec = D.record(rom, navi_id, rec_index)
    pal = rec["record"] + rec["palette_off"] + 12 - BASE
    out = {}
    base = D.NAVI[navi_id]["tile_base"]
    # lower part index wins (the same OAM-index priority rule as round 1)
    for part in reversed(parts(rom, navi_id, token)):
        shape, size = part["packed"] & 0xFF, (part["packed"] >> 8) & 0xFF
        w, h = D.SIZES[(shape, size)]
        x = int(60 + part["sx"])
        if ANIM[navi_id]["mirror"]:
            x = MIRROR_X - x - w
        y = int(ORIGIN_Y + part["sy"])
        tile = part["tile"] + base
        for yy in range(h):
            for xx in range(w):
                sx0, sy0 = xx // 8, yy // 8
                px, py = xx % 8, yy % 8
                if ANIM[navi_id]["mirror"]:
                    sx0 = w // 8 - 1 - sx0
                    px = 7 - px
                t = tile + sx0 + sy0 * 32
                tb = bank.get(t)
                if tb is None:
                    continue
                ci = (tb[py * 4 + px // 2] >> (4 * (px & 1))) & 15
                if ci == 0:
                    continue
                c = struct.unpack_from("<H", rom, pal + ci * 2)[0]
                out[(x + xx, y + yy)] = ((c & 31) << 3 | (c & 31) >> 2,
                                         ((c >> 5) & 31) << 3 | ((c >> 5) & 31) >> 2,
                                         ((c >> 10) & 31) << 3 | ((c >> 10) & 31) >> 2)
    return out, rec_index


def check(rom):
    said = []
    for nid in (200, 239):
        ss = script_entries(rom, nid)
        assert len(ss) == 23
        assert all(len(w) > 0 for w in ss)
        assert all(c >= 1 for w in ss for _, c in w)
    a, ra = token_pixels(rom, 200, 4)
    assert ra == 4 and len(a) == 809
    assert (min(x for x, y in a), min(y for x, y in a), max(x for x, y in a), max(y for x, y in a)) == (43, 42, 88, 85)
    b, rb = token_pixels(rom, 239, 7)
    assert rb == 7 and len(b) == 778
    assert (min(x for x, y in b), min(y for x, y in b), max(x for x, y in b), max(y for x, y in b)) == (152, 42, 196, 83)
    said.append("23 scripts per navi; token 4 (Rockman) paints 809 pixels; token 7 (Normal) paints 778")
    return said


def build(rom):
    out = {"schema": "exegp-battle-assets-animation-v1", "navi": {}}
    for nid in (200, 239):
        e = ANIM[nid]
        ss = script_entries(rom, nid)
        toks = [dict(token=t, **token_entry(rom, nid, t)) for t in range(e["token_count"])]
        out["navi"][str(nid)] = {"name": e["name"], "group": e["group"], "sub": e["sub"],
                                   "state_obj": "0x%08X" % e["state_obj"],
                                   "script_table": "0x%08X" % e["script_table"],
                                   "token_table": "0x%08X" % e["token_table"],
                                   "script_count": e["script_count"], "token_count": e["token_count"],
                                   "scripts": [[{"token": t, "count": c} for t, c in w] for w in ss],
                                   "tokens": toks}
    return out


def main():
    ap = argparse.ArgumentParser(description="EXEGP navi animation-token ROM decoder")
    ap.add_argument("--rom", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--json")
    a = ap.parse_args()
    rom = Path(a.rom).read_bytes()
    if a.check:
        for s in check(rom): print("  OK  " + s)
        print("[OK] exegp_battle_assets_anim: %d assertions held" % len(check(rom)))
        return 0
    text = json.dumps(build(rom), ensure_ascii=False, indent=1) + "\n"
    if a.json: Path(a.json).write_text(text, encoding="utf-8")
    else: print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
