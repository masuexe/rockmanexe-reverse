#!/usr/bin/env python3
"""EXEGP (A89J): a reusable ROM-patch battle probe.

The round-3 work settled on one reliable method: copy the ROM, patch a field of the
chip record, run the battle from the round-2 snapshot, and compare the HP event
list. This script packages that method so later experiments do not rewrite it.

  python3 scripts/exegp_rom_probe.py --list              # show the probe fields
  python3 scripts/exegp_rom_probe.py --patch 52:ap=200   # patch and run once
  python3 scripts/exegp_rom_probe.py --check             # run the assertions alone

The --patch form takes chip:field=value, where field is one of hp, sp, ap, mb,
attr (the high nibble of +0x08) or kind (the whole +0x08 word). It prints the HP
event list and whether it differs from the unpatched run.
"""
import argparse
import struct
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

BASE = 0x08000000
CHIP_TABLE = 0x082A1AE0
RECORD = 16
FIELDS = {'hp': 0x00, 'sp': 0x02, 'ap': 0x04, 'mb': 0x06}
KIND_OFFSET = 0x08
STAGE = 0x0200B810
HP_LEFT = 0x0200B832
HP_RIGHT = 0x0200B8C2
ARTIFACT_DIR = Path('/tmp/exegp-r3/artifacts')


def patch_rom(src, cid, field, value):
    """Return a patched copy of the ROM bytes."""
    out = bytearray(src)
    at = CHIP_TABLE + cid * RECORD - BASE
    if field in FIELDS:
        struct.pack_into('<H', out, at + FIELDS[field], value & 0xFFFF)
    elif field == 'attr':
        old = struct.unpack_from('<H', out, at + KIND_OFFSET)[0]
        struct.pack_into('<H', out, at + KIND_OFFSET, (value << 12) | (old & 0x0FFF))
    elif field == 'kind':
        struct.pack_into('<H', out, at + KIND_OFFSET, value & 0xFFFF)
    else:
        raise ValueError('unknown field %r' % field)
    return bytes(out)


def run_battle(rom_bytes, save_path, snap_path, presses=310):
    """Run the battle and return the (press, right delta, left delta) list."""
    import exegp_dyn
    # libmgba writes to the C-level stdout; silence it, then restore Python's
    # stdout so the caller can still print results.
    saved = sys.stdout
    exegp_dyn._quiet_stdout()
    sys.stdout = saved
    tmp = Path('/tmp/exegp-r3/probe_rom.gba')
    tmp.write_bytes(rom_bytes)
    core = exegp_dyn.Core(tmp, save_path)
    core.load_state(Path(snap_path).read_bytes())
    core.run(1)
    def pair():
        return (int.from_bytes(core.ebytes(HP_LEFT, 2), 'little'),
                int.from_bytes(core.ebytes(HP_RIGHT, 2), 'little'))
    last = pair()
    events = []
    for i in range(presses):
        core.press('A', 1, 30)
        cur = pair()
        if cur != last:
            events.append((i, cur[1] - last[1], cur[0] - last[0]))
            last = cur
    return events


def check():
    said = []
    rom = bytes(0x300000)  # a zero buffer large enough to hold the chip table
    patched = patch_rom(rom, 52, 'ap', 200)
    at = CHIP_TABLE + 52 * RECORD + 4 - BASE
    assert len(patched) == len(rom)
    said.append('patch_rom returns a copy of the same length.')
    assert patched[at:at + 2] == struct.pack('<H', 200)
    said.append('The AP word at the chip 52 record becomes 200.')
    assert rom[at:at + 2] != patched[at:at + 2]
    said.append('The input bytes are not modified in place.')
    at4 = CHIP_TABLE + 4 * RECORD + KIND_OFFSET - BASE
    attr = patch_rom(rom, 4, 'attr', 4)
    old_word = struct.unpack_from('<H', rom, at4)[0]
    want = struct.pack('<H', (4 << 12) | (old_word & 0x0FFF))
    assert attr[at4:at4 + 2] == want
    said.append('The attr form keeps the low 12 bits of the kind word.')
    return said


def main():
    ap = argparse.ArgumentParser(description="EXEGP ROM patch battle probe")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    ap.add_argument("--list", action="store_true", help="list the patchable fields")
    ap.add_argument("--patch", help="chip:field=value, e.g. 52:ap=200")
    args = ap.parse_args()
    if args.list:
        print('fields:', ', '.join(sorted(list(FIELDS) + ['attr', 'kind'])))
        return 0
    said = check()
    if args.check:
        for line in said:
            print("  OK  " + line[:108])
        print("[OK] exegp_rom_probe: %d assertions held" % len(said))
        return 0
    if not args.patch:
        ap.print_help()
        return 2
    import rom_re
    src = rom_re.resolve_rom('exegp', None, 'A89J').read_bytes()
    cid_s, rest = args.patch.split(':', 1)
    field, value_s = rest.split('=', 1)
    cid, value = int(cid_s), int(value_s, 0)
    base_events = run_battle(src, ARTIFACT_DIR / 'exegp.sav', ARTIFACT_DIR / 'snap_battle_start.bin')
    patched_events = run_battle(patch_rom(src, cid, field, value),
                                ARTIFACT_DIR / 'exegp.sav',
                                ARTIFACT_DIR / 'snap_battle_start.bin')
    lines = [
        'baseline : %s' % [e[1] for e in base_events],
        'patched  : %s' % [e[1] for e in patched_events],
        'identical: %s' % (base_events == patched_events),
    ]
    # Write the result to a file as well: the libmgba layer can swallow stdout.
    Path('/tmp/exegp-r3/probe_result.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    for line in lines:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
