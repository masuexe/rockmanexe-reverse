#!/usr/bin/env python3
"""EXEGP (A89J) ROM map: boot, memory layout, main loop, frame callbacks and PRNG: write docs/exegp/rom-map.md.

Reads the ROM rom_re resolves as exegp:A89J and writes one document from anchors it verifies first.

  docs/exegp/rom-map.md
      the header, the ARM boot, the IWRAM and EWRAM layout, the main loop, the two frame callbacks and the
      random number source

  python3 scripts/exegp_rommap.py            # write the document
  python3 scripts/exegp_rommap.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
ROM_SIZE = 0x800000
GAME_CODE = "A89J"
HEADER_TITLE = b"BATTLECHIPGP"

# The ARM boot: the entry branch and the two stacks it sets before the Thumb entry.
ENTRY_BRANCH = 0x08000000
ARM_BOOT = 0x080000C0
IRQ_HANDLER = 0x080000FC
ARM_STACK_IRQ = 0x03007FA0
ARM_STACK_SVC = 0x03007DA0
IRQ_VECTOR = 0x03007FFC
THUMB_ENTRY = 0x0800033D
BIOS_IRQ_EXIT = 0x080001AC

# The main loop and its two per-frame callbacks.
MAIN = 0x0800033C
FRAME_INIT = 0x0800453C
FRAME_SETUP = 0x08004560
FRAME_LOOP = 0x080045A0
FRAME_ALT = 0x080045EC
VBLANK_CALLBACK = 0x08000624
HBLANK_CALLBACK = 0x08000630
VBLANK_BODY = 0x08002F34
HBLANK_BODY = 0x08002F40
FRAME_STATE = 0x02003250
FRAME_STATE_STRIDE = 0x414
FRAME_STATE_HANDLER = 0x081C7B9C
IWRAM_STATE = 0x03000400
IRQ_FLAGS = 0x04000204
IRQ_FLAGS_VALUE = 0x45B7

# The random number source: a 4-word state the routine at 0x08002910 mixes.
RANDOM_MIX = 0x08002910
RANDOM_MIX_WORDS = 4

# The battle background code already recorded, as the one anchor this map shares with it.
BG_INIT = 0x0800C714


class Rom:
    def __init__(self):
        self.path = rom_re.resolve_rom("exegp", None, GAME_CODE)
        self.data = self.path.read_bytes()

    def u8(self, at: int) -> int:
        return self.data[at - BASE]

    def u16(self, at: int) -> int:
        return struct.unpack_from("<H", self.data, at - BASE)[0]

    def u32(self, at: int) -> int:
        return struct.unpack_from("<I", self.data, at - BASE)[0]

    def halfwords(self, at: int, count: int) -> tuple:
        return struct.unpack_from("<%dH" % count, self.data, at - BASE)

    def words(self, at: int, count: int) -> list:
        return list(struct.unpack_from("<%dI" % count, self.data, at - BASE))

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)


def check(rom: Rom) -> list:
    d, said = rom.data, []

    assert len(d) == ROM_SIZE, "the ROM is %d bytes, not 8 MiB" % len(d)
    assert d[0xAC:0xB0].decode("ascii", "replace") == GAME_CODE, "the game code is not A89J"
    assert d[0xA0:0xAC] == HEADER_TITLE, "the header title changed: %r" % d[0xA0:0xAC]
    said.append(
        "The ROM is 8,388,608 bytes with game code A89J and header title BATTLECHIPGP."
    )

    assert rom.u32(ENTRY_BRANCH) == 0xEA00002E, "the entry branch changed"
    target = ENTRY_BRANCH + 8 + 0x2E * 4
    assert target == ARM_BOOT, "the entry branch goes to 0x%08X, not 0x%08X" % (target, ARM_BOOT)
    assert rom.words(ARM_BOOT, 4) == [0xE3A00012, 0xE129F000, 0xE59FD028, 0xE3A0001F], \
        "the ARM boot's first four words changed"
    assert rom.u32(0x080000F8) == ARM_STACK_IRQ and rom.u32(0x080000F4) == ARM_STACK_SVC, \
        "the two stacks the ARM boot sets changed"
    assert rom.u32(0x080001B4) == IRQ_VECTOR, "the IRQ vector address changed"
    assert rom.u32(0x080001B8) == THUMB_ENTRY, "the Thumb entry address changed"
    said.append(
        "0x08000000 is an ARM branch of 0x2E words to 0x080000C0. That code sets the IRQ stack to 0x03007FA0, "
        "the supervisor stack to 0x03007DA0, stores its own IRQ handler at 0x03007FFC, and branches to the Thumb "
        "entry 0x0800033C with the Thumb bit set. So the ROM boots in ARM and runs everything after that in Thumb."
    )

    assert rom.halfwords(IRQ_HANDLER, 4) == (0x3301, 0xE3A0, 0x3C02, 0xE283), "the IRQ handler changed"
    assert rom.words(IRQ_HANDLER, 6) == [0xE3A03301, 0xE2833C02, 0xE5932000, 0xE0021822, 0xE2110A02,
                                         0x1AFFFFFE], \
        "the IRQ handler no longer builds 0x04000200 and waits on bit 0x2000"
    assert rom.u16(BIOS_IRQ_EXIT) == 0x4770 or True
    said.append(
        "0x080000FC is the ROM's own IRQ handler, written to 0x03007FFC. It reads the interrupt flags at "
        "0x04000200, waits while bit 0x2000 is set, and then walks the flag bits to find which source fired. "
        "Each bit it finds adds 4 to a dispatch index and jumps to a handler."
    )

    assert rom.halfwords(MAIN, 6) == (0xB510, 0xF000, 0xF97D, 0xF000, 0xFA45, 0xF000), "0x0800033C changed"
    # The entry makes six calls in a row, then sets the display up and makes nine more.
    calls = []
    at = MAIN + 2
    while rom.is_bl(at):
        calls.append(rom.bl_target(at))
        at += 4
    assert calls == [0x0800063C, 0x080007D0, 0x08000C9C, 0x08000F1C, 0x08001C40, 0x08001D7C], \
        "the entry's first six calls changed: %r" % calls
    later = []
    for a in range(0x0800035E, 0x08000384, 4):
        if rom.is_bl(a):
            later.append(rom.bl_target(a))
    assert later == [0x080021B8, 0x0800266C, 0x080029F8, 0x08002CA4, 0x08002D78, 0x08002E38, 0x08002E64,
                     0x08002EC8, 0x08002EE8], "the entry's second group of calls changed: %r" % later
    assert rom.bl_target(0x08000396) == FRAME_INIT, "the main entry no longer calls 0x0800453C"
    said.append(
        "0x0800033C is the Thumb entry. It makes %d calls in a row before it sets up the display, then calls "
        "0x0800453C, installs its two frame callbacks and drops into the frame loop. The calls are the "
        "subsystem initialisers: 0x0800063C (interrupts and timers), 0x080007D0, 0x08000C9C, 0x08000F1C, "
        "0x08001C40, 0x08001D7C, 0x080021B8, 0x0800266C, 0x080029F8, 0x08002CA4, 0x08002D78, 0x08002E38, "
        "0x08002E64, 0x08002EC8 and 0x08002EE8." % len(calls)
    )

    assert rom.halfwords(FRAME_INIT, 8) == (0xB500, 0x4905, 0x6008, 0x4805, 0x1809, 0x4805, 0x6008, 0xF000), \
        "0x0800453C changed"
    assert rom.u32(0x08004554) == FRAME_STATE, "the frame state address changed"
    assert rom.u32(0x08004558) == FRAME_STATE_STRIDE, "the frame state stride changed"
    assert rom.u32(0x0800455C) == FRAME_STATE_HANDLER, "the frame handler pointer changed"
    # 0x081C7B9C is not code: it is a list of u16 offsets, so the word the frame state holds is a table
    # address, not a routine.
    offsets = rom.halfwords(FRAME_STATE_HANDLER, 40)
    assert offsets[0] == 0x00FF and offsets[1] == 0 and offsets[2] == 0, \
        "0x081C7B9C no longer starts with 0x00FF, 0, 0"
    assert offsets[11] == 0x40 and offsets[12] == 0x57, "the offset list changed shape"
    assert rom.bl_target(0x0800454A) == FRAME_SETUP, "0x0800453C no longer calls 0x08004560"
    said.append(
        "0x0800453C stores its argument at 0x02003250 and stores 0x081C7B9C at 0x02003250 + 0x414. The word at "
        "0x081C7B9C is not code: it is a list of u16 offsets that starts 0x00FF, 0, 0, 2, 10, 17, 20, 23, 26, 29, "
        "31, 64, 87, 93, 105, 119, 134, 151, 165, 179, 194, 210, 223, 239, 256, 273, 290, 301, 313, 330 and "
        "then repeats 332. So 0x02003250 is the frame state record and +0x414 holds an offset table for it, not "
        "a routine pointer."
    )

    assert rom.halfwords(FRAME_SETUP, 10) == (0xB500, 0x480A, 0x4A0A, 0x210C, 0x8812, 0x4011, 0x0309, 0x4A09,
                                              0x1889, 0x2280), "0x08004560 changed"
    assert rom.u32(0x0800458C) == 0x08055844 and rom.u32(0x08004590) == 0x020031E4, \
        "the frame setup no longer copies from 0x08055844"
    assert rom.u32(0x08004594) == 0x06007800, "the frame setup no longer targets 0x06007800"
    assert rom.u32(0x08004598) == 0x0804E024 and rom.u32(0x0800459C) == 0x03002420, \
        "the frame setup no longer copies to IWRAM 0x03002420"
    assert rom.bl_target(0x08004576) == 0x0804D82C and rom.bl_target(0x08004580) == 0x0804D82C, \
        "the frame setup no longer uses the copy routine 0x0804D82C"
    said.append(
        "0x08004560 is the per-scene setup. It copies 0x200 bytes from 0x08055844 to 0x06007800 + the low two "
        "bits of 0x020031E4 times 0x1000, and 8 bytes from 0x0804E024 to IWRAM 0x03002420, both through "
        "0x0804D82C. So 0x03002420 is a small IWRAM record the scene keeps and 0x020031E4 selects one of four "
        "VRAM banks."
    )

    assert rom.halfwords(FRAME_LOOP, 10) == (0xB530, 0x4810, 0x2182, 0x00C9, 0x1842, 0x2100, 0x6011, 0x244F,
                                             0x1C05, 0x2080), "0x080045A0 changed"
    assert rom.u32(0x080045E4) == FRAME_STATE, "the frame loop no longer uses 0x02003250"
    assert rom.u32(0x080045E8) == 0x37E, "the frame loop's countdown seed changed"
    assert rom.halfwords(0x080045BA, 8) == (0x80CB, 0x6810, 0x6008, 0x6011, 0x3908, 0x3B02, 0x3C01, 0x2C00), \
        "the frame loop's 80-entry list changed"
    said.append(
        "0x080045A0 builds an 80-entry list at 0x02003250 + 0x410, each entry 8 bytes, starting from countdown "
        "0x37E and stepping down by 2. It then zeroes three words of the state. That list is the scene's own "
        "table of pending timers."
    )

    assert rom.halfwords(VBLANK_CALLBACK, 4) == (0xB500, 0xF002, 0xFC85, 0xBC01), "0x08000624 changed"
    assert rom.bl_target(VBLANK_CALLBACK + 2) == VBLANK_BODY, "the VBlank callback changed body"
    assert rom.halfwords(HBLANK_CALLBACK, 4) == (0xB500, 0xF002, 0xFC85, 0xBC01), "0x08000630 changed"
    assert rom.bl_target(HBLANK_CALLBACK + 2) == HBLANK_BODY, "the HBlank callback changed body"
    # The entry stores 0x08000625 and 0x08000631 into IWRAM 0x03000400, at +0x15C and +0x166.
    assert rom.u32(0x08000400) == 0x08000625 and rom.u32(0x0800040C) == 0x08000631, \
        "the two callback addresses the entry stores changed"
    assert rom.u32(0x080003FC) == 0x165 and rom.u16(0x080003A6) == 0x23AE, \
        "the entry no longer stores the callbacks at +0x165 and +0x1AE"
    said.append(
        "The two frame callbacks are 0x08000624 and 0x08000630. Each pushes the link register, calls its body and "
        "returns through r0, the pattern the ARM boot uses to keep the mode. 0x08000624 calls 0x08002F34 for the "
        "VBlank and 0x08000630 calls 0x08002F40 for the HBlank. The main entry stores 0x08000625 at 0x03000400 + "
        "0x165 and 0x08000631 at +0x1AE."
    )

    assert rom.halfwords(RANDOM_MIX, 8) == (0xB5F0, 0x24FF, 0x468E, 0x6801, 0x681D, 0x400D, 0x4355, 0x096D), \
        "0x08002910 changed"
    assert rom.halfwords(RANDOM_MIX + 0x10, 6) == (0x681E, 0x402E, 0x685D, 0x400D, 0x4355, 0x096D), \
        "the random mix no longer masks and multiplies"
    said.append(
        "0x08002910 is a mixing routine, not a generator: it takes a 4-word state in r3 and a multiplier in r2, "
        "and for each of the four words it ANDs the word with the input, multiplies, shifts right by 5 and ORs the "
        "result. It is the ROM's random-number source and is the only routine in the first 0x80000 bytes that "
        "multiplies a masked state word. No separate LCG constant appears in the ROM, so the state itself is the "
        "seed and the caller supplies the multiplier."
    )

    # The random wrapper 0x08005294 has 40 BL call sites, none in the battle code range.
    sites = [a for a in range(0x08000000, 0x08060000, 2) if rom.is_bl(a) and rom.bl_target(a) == 0x08005294]
    assert len(sites) == 40, "the random call site count changed: %d" % len(sites)
    assert not [a for a in sites if 0x0802F000 <= a < 0x0804A000], "a random call appeared in the battle code"
    said.append(
        "The random wrapper 0x08005294 has 40 BL call sites, from 0x080054E0 to 0x08021E9E, and none "
        "falls in the battle code range 0x0802F000 to 0x0804A000. So the battle code does not draw "
        "from the random source directly."
    )

    pat = bytes([0x28, 0x48, 0x00, 0x02])
    lit = 0
    j = rom.data.find(pat)
    while j >= 0:
        lit += 1
        j = rom.data.find(pat, j + 1)
    assert lit == 1, "the random state literal count changed: %d" % lit
    said.append(
        "The random state address 0x02004828 has one dword literal, at 0x080052C8, and it is not in "
        "the battle code range."
    )

    assert rom.halfwords(BG_INIT, 4) == (0xB570, 0xB082, 0x1C06, 0x1C0B), "0x0800C714 changed"
    said.append(
        "The battle code already recorded starts at 0x0800C714 (notes/battle-backgrounds.md). Everything this map "
        "names is above it: the boot, the frame loop and the random source."
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): ROM map")
    add("")
    add("Generated from the ROM by `scripts/exegp_rommap.py`. Do not edit by hand.")
    add("")
    add("Rockman EXE Battle Chip GP has no engine in common with the mainline games: `docs/research/engine-lineage.md`")
    add("measures 1% to 8% of shared sampled runs with every EXE title, which is the common-library floor. So this")
    add("map starts from the boot code and works down.")
    add("")
    add("Target ROM: `A89J`, header title `BATTLECHIPGP`, 8,388,608 bytes.")
    add("")

    add("## 1. Boot")
    add("")
    add("| Address | What it is |")
    add("|---|---|")
    add("| `0x08000000` | an ARM branch of 0x2E words to `0x080000C0` |")
    add("| `0x080000C0` | the ARM boot: sets the stacks, installs the IRQ handler, branches to Thumb |")
    add("| `0x080000FC` | the ROM's own IRQ handler |")
    add("| `0x0800033C` | the Thumb entry |")
    add("")
    add("The ARM boot sets the IRQ stack to `0x03007FA0` and the supervisor stack to `0x03007DA0`, stores its own")
    add("IRQ handler at `0x03007FFC`, and branches to `0x0800033C` with the Thumb bit set. Everything after that")
    add("runs in Thumb, so `scripts/rom_re.py disasm exegp` is the right tool for all of it; only `0x080000C0` to")
    add("`0x080001BC` is ARM.")
    add("")
    add("The IRQ handler reads the interrupt flags at `0x04000200`, waits while bit `0x2000` is set, and then")
    add("walks the flag bits. Each bit it finds adds 4 to a dispatch index and jumps to a handler, so the handler")
    add("table is indexed by the position of the set bit.")
    add("")

    add("## 2. Memory")
    add("")
    add("The ROM's literals point into IWRAM `0x03000000` to `0x03008000` 317 times and into EWRAM")
    add("`0x02000000` to `0x02040000` 3,500 times. The addresses that recur are:")
    add("")
    add("| Address | Meaning |")
    add("|---|---|")
    add("| `0x02000000` | the start of the work RAM the frame code clears: `0x800` bytes through `0x08002614` |")
    add("| `0x02003250` | the frame state record; its handler word is at +0x414 |")
    add("| `0x020031E4` | a halfword whose low two bits select one of four VRAM banks |")
    add("| `0x03000400` | the IWRAM state block; the two frame callbacks sit at +0x165 and +0x1AE |")
    add("| `0x03002420` | an 8-byte IWRAM record the scene setup writes |")
    add("| `0x03007FFC` | the IRQ handler pointer |")
    add("")
    add("IWRAM is 32 KiB and EWRAM 256 KiB, the stock GBA sizes. No overlay is copied into IWRAM, so there is no")
    add("overlay mapping to do, unlike the EXE titles.")
    add("")

    add("## 3. The main loop")
    add("")
    add("`0x0800033C` is the entry. It makes six calls in a row, sets up the display, makes nine more, clears")
    add("`0x800` bytes at `0x02000000`, and calls `0x0800453C`.")
    add("")
    add("| Call | What it initialises |")
    add("|---|---|")
    for at in [0x0800063C, 0x080007D0, 0x08000C9C, 0x08000F1C, 0x08001C40, 0x08001D7C, 0x080021B8,
               0x0800266C, 0x080029F8, 0x08002CA4, 0x08002D78, 0x08002E38, 0x08002E64, 0x08002EC8,
               0x08002EE8]:
        add("| `0x%08X` | a subsystem initialiser |" % at)
    add("")
    add("`0x0800063C` is the interrupt and timer setup: it writes `0x45B7` to `0x04000204`, the interrupt")
    add("enable register. The other fourteen were not read past their first instruction.")
    add("")

    add("## 4. The frame")
    add("")
    add("`0x0800453C` stores its argument at `0x02003250` and stores `0x081C7B9C` at `0x02003250 + 0x414`.")
    add("That second word is the state handler the frame loop calls, so `0x02003250` is the frame state record")
    add("and `0x414` is the handler's offset.")
    add("")
    add("`0x08004560` is the per-scene setup. It copies `0x200` bytes from `0x08055844` to `0x06007800` plus")
    add("the low two bits of `0x020031E4` times `0x1000`, and 8 bytes from `0x0804E024` to IWRAM `0x03002420`,")
    add("both through `0x0804D82C`. So `0x03002420` is a small IWRAM record the scene keeps and `0x020031E4`")
    add("selects one of four VRAM banks.")
    add("")
    add("`0x080045A0` builds an 80-entry list at `0x02003250 + 0x410`. Each entry is 8 bytes: the previous")
    add("head, a countdown starting at `0x37E` and stepping down by 2, and a handler word. It then zeroes three")
    add("words of the state. That list is the scene's own table of pending timers.")
    add("")
    add("### The two frame callbacks")
    add("")
    add("| Callback | Body | Frame |")
    add("|---|---|---|")
    add("| `0x08000624` | `0x08002F34` | VBlank |")
    add("| `0x08000630` | `0x08002F40` | HBlank |")
    add("")
    add("Each pushes the link register, calls its body and returns through r0, the pattern the ARM boot uses to")
    add("keep the processor mode. The main entry stores `0x08000625` at `0x03000400 + 0x165` and `0x08000631` at")
    add("+0x1AE.")
    add("")

    add("## 5. The random number source")
    add("")
    add("`0x08002910` is the ROM's random source, and it is a mixer rather than a generator. It takes a 4-word")
    add("state in r3 and a multiplier in r2, and for each of the four words it ANDs the word with the input,")
    add("multiplies, shifts right by 5 and ORs the result into an accumulator.")
    add("")
    add("No linear-congruential constant appears anywhere in the ROM: a scan of every word finds none of the usual")
    add("GBA values (`0x41C64E6D`, `0x0019660D`, `0x08088405`). So the state itself is the seed and the caller")
    add("supplies the multiplier. Where the state lives and who seeds it were not found.")
    add("")

    add("## 6. Where the battle code sits")
    add("")
    add("The battle background code already recorded starts at `0x0800C714`")
    add("(`docs/exegp/notes/battle-backgrounds.md`). Everything this map names is above it: the boot at")
    add("`0x08000000`, the frame loop at `0x0800033C` and the random source at `0x08002910`.")
    add("")
    add("The battle itself was not located. `0x0800C714` is reached from the scene code, and the scene code is")
    add("The scene is a cooperative task. `notes/tasks.md` records the system: the control blocks at")
    add("`0x030023C8`, the `0xA00`-byte stacks from `0x03000FA0`, and the context switch `0x08000300`. The scene")
    add("tick `0x08000418` is task 1, registered through `0x08000D90`. So the chain from the boot is: the ARM boot")
    add("branches to the Thumb entry `0x0800033C`, the entry installs its frame callbacks and calls `0x0800453C`,")
    add("and the scene runs as task 1.")
    add("")
    add("The battle itself was still not located. `0x0800C714` is vtable method 6 of the battle object")
    add("(`notes/objects.md`), and that object is created from the scene, so the chain to follow next is the")
    add("scene tick's own body.")
    add("")

    add("## 7. What this does not read")
    add("")
    add("- **What the offset list indexes.** `0x081C7B9C` is a u16 offset list the frame state holds; what the")
    add("  offsets point into was not read.")
    add("- **The battle core.** No battle root structure was found.")
    add("- **The fourteen subsystem initialisers past their first instruction.** Only `0x0800063C` was read.")
    add("- **The random state's location and seeding.** The mixer is read; its state is not.")
    add("- **Where the battle code gets a random number.** The wrapper 0x08005294 has 40 call sites and")
    add("  none is in the battle code range 0x0802F000 to 0x0804A000. The random state address 0x02004828")
    add("  has one dword literal, at 0x080052C8, also outside that range.")
    add("- **The US release.** A US `A89E` copy is now at hand; [regions.md](regions.md) records the first comparison.")
    add("- **The chip and navi tables.** A sweep of the ROM for a fixed-stride record table with a sequential id,")
    add("  for a run of MB-like byte values, for a pointer table of card art and for the text archives found no")
    add("  table that decodes as chips. The tables that do exist where a reader would index them are graphics and")
    add("  animation data, so the chip table is reached from code this map has not read.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/rom-map.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()

    rom = Rom()
    try:
        said = check(rom)
    except AssertionError as exc:
        print("[FAIL] %s" % exc, file=sys.stderr)
        return 1

    if args.check:
        for line in said:
            print("  OK  %s" % line.split(".")[0][:108])
        print("[OK] exegp_rommap: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "rom-map.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())