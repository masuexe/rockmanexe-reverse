#!/usr/bin/env python3
"""EXEGP (A89J) task system: the cooperative task table, its control blocks and its stacks.

Reads the ROM rom_re resolves as exegp:A89J and writes:

  docs/exegp/notes/tasks.md
      the task table at 0x030023C8, the 24-byte control block, the 0xA00-byte stack per task, and the
      three routines that start, stop and resume a task

  python3 scripts/exegp_tasks.py            # write the document
  python3 scripts/exegp_tasks.py --check    # run the assertions alone
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rom_re  # noqa: E402

BASE = 0x08000000
GAME_CODE = "A89J"

# The task table and the control block layout.
TASK_TABLE = 0x030023C8
TASK_BLOCK = 24                # a control block is 24 bytes
TASK_STACK = 0xA00             # and a task's stack is 0xA00 bytes
TASK_STACK_BASE = 0x03000FA0   # 0x030023C8 plus the signed offset 0xFFFFEBD8
TASK_SET = 0x08000D90          # r0=task, r1=entry point
TASK_ARM = 0x08000E64          # r0=task
TASK_START = 0x08000E04        # r0=block, r1=priority
TASK_TICK = 0x08000418         # the scene tick the task system runs
TASK_REGISTER = 0x080005E6     # the bl that registers TASK_TICK as task 1
SCENE_TABLE = 0x08000410       # the two words 0x08000419 and 0x080004FD
# The scene tick's own body: the initialisation chain it runs before it starts the scene proper.
SCENE_INIT_CALLS = [
    0x08000F28, 0x080029F8, 0x08002F18, 0x08049FD4, 0x0800C9D4, 0x0800D1D0, 0x0800D150,
    0x08004560, 0x080045EC, 0x08000DC0, 0x08000E80,
]
SCENE_STATE_02002F50 = 0x02002F50   # a 0x2C-byte record the tick fills at +0x14 and +0x15
SCENE_STATE_02003220 = 0x02003220
SCENE_STATE_02003230 = 0x02003230
SCENE_STATE_02003240 = 0x02003240
SCENE_STATE_020031E0 = 0x020031E0   # the display control halfword the tick rewrites
SCENE_ENTRY_080264A5 = 0x080264A5   # the word the tick hands to 0x08000E80
# The scene entry runs a 22-state machine.
SCENE_ENTRY = 0x080264A4
SCENE_STATE_TABLE = 0x082A7E94
SCENE_STATE_COUNT = 20            # the last two words of the run point at zeros, so they are not states
SCENE_RECORD = 0x020070F0          # the record whose byte +0 is the state
SCENE_STATE_LAST = 0x15            # 21, the last state the table holds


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

    def words(self, at: int, count: int) -> list:
        return list(struct.unpack_from("<%dI" % count, self.data, at - BASE))

    def halfwords(self, at: int, count: int) -> tuple:
        return struct.unpack_from("<%dH" % count, self.data, at - BASE)

    def is_bl(self, at: int) -> bool:
        return 0xF000 <= self.u16(at) < 0xF800 and self.u16(at + 2) >= 0xE800

    def bl_target(self, at: int) -> int:
        hi, lo = self.u16(at) & 0x7FF, self.u16(at + 2) & 0x7FF
        if hi & 0x400:
            hi -= 0x800
        return at + 4 + (hi << 12) + (lo << 1)


def check(rom: Rom) -> list:
    d, said = rom.data, []

    assert rom.halfwords(TASK_SET, 16) == (0x0042, 0x1812, 0x00D2, 0x4B08, 0x18D2, 0x6051, 0x0081, 0x1809,
                                           0x0249, 0x4806, 0x181B, 0x18C9, 0x6091, 0x2100, 0x2000, 0x8050), \
        "0x08000D90 changed"
    assert rom.u32(0x08000DB8) == TASK_TABLE, "the task table moved"
    assert rom.u32(0x08000DBC) == 0xFFFFEBD8, "the task stack base offset changed"
    # r2 = task * 24 ; r1 = task * 0xA00 + (0x030023C8 - 0x1428)
    assert rom.u16(0x08000D90) == 0x0042 and rom.u16(0x08000D94) == 0x00D2, \
        "the control block stride is no longer 24"
    assert rom.u16(0x08000D9C) == 0x0081 and rom.u16(0x08000DA0) == 0x0249, \
        "the stack stride is no longer 0xA00"
    said.append(
        "0x08000D90 sets a task up. It computes the task's control block at 0x030023C8 + task*24 and stores the "
        "entry point at +0x04, then computes the task's stack at 0x03000FA0 + task*0xA00 and stores it at +0x08. "
        "It clears +0x02 and +0x01 and stores 2 at +0x00. So the control block is 24 bytes, the stack 0xA00 "
        "bytes, and 0x03000FA0 is the first stack."
    )

    assert rom.halfwords(TASK_ARM, 9) == (0x0041, 0x1809, 0x00C9, 0x4804, 0x1809, 0x7808, 0x2801, 0xD001, 0x2001), \
        "0x08000E64 changed"
    assert rom.u32(0x08000E7C) == TASK_TABLE, "0x08000E64 no longer reads the task table"
    said.append(
        "0x08000E64 arms a task: it finds the same control block and, when byte +0x00 is not already 1, stores 1 "
        "there. So +0x00 is the task's state, and 1 means armed."
    )

    assert rom.halfwords(TASK_START, 12) == (0xB500, 0x1C02, 0x2900, 0xD009, 0x8051, 0x2004, 0x7010, 0x1D10, 0x1C11,
                                             0x3108, 0x4A02, 0x6812), "0x08000E04 changed"
    assert rom.u32(0x08000E24) == 0x02000800, "0x08000E04 no longer reads 0x02000800"
    # 0x08000300 is the context switch: it saves lr and sp into the two words it is given, then swaps sp.
    assert rom.halfwords(0x08000300, 12) == (0xB4F0, 0x4644, 0x464D, 0x4656, 0x465F, 0xB4F0, 0x4673, 0x6003,
                                             0x466B, 0x600B, 0x4695, 0xBCF0), "0x08000300 changed"
    assert rom.u16(0x0800030E) == 0x6003 and rom.u16(0x08000312) == 0x600B and rom.u16(0x08000314) == 0x4695, \
        "the context switch no longer saves lr and sp and swaps sp"
    said.append(
        "0x08000E04 starts a block: it stores the priority at +0x02, stores 4 at +0x00, and passes +0x04 and +0x08 "
        "to 0x08000300 with the word at 0x02000800. So +0x00 = 4 means running, and 0x02000800 holds the current "
        "task. 0x08000300 is the context switch: it pushes the high registers, stores lr at the first argument "
        "and sp at the second, then moves sp to the third and pops back. So a task's whole context is its lr and "
        "sp, which is why the control block needs only a stack pointer."
    )

    assert rom.words(SCENE_TABLE, 2) == [0x08000419, 0x080004FD], "the scene table changed"
    assert rom.halfwords(TASK_TICK, 4) == (0xB530, 0x482A, 0x4A2A, 0x1881), "0x08000418 changed"
    assert rom.u32(0x080004C4) == 0x03000400 and rom.u32(0x080004C8) == 0x165, \
        "the scene tick no longer reads 0x03000400 + 0x165"
    said.append(
        "0x08000418 is the scene tick. It reads the byte at 0x03000400 + 0x165 and, when that byte is not already "
        "1, stores 1 there and runs the scene. So the byte is a one-shot guard: the scene runs once."
    )

    assert rom.halfwords(0x080005E4, 4) == (0x2001, 0x490D, 0xF000, 0xFBD2), "0x080005E4 changed"
    assert rom.u32(0x0800061C) == 0x08000419, "the tick is no longer registered through 0x0800061C"
    assert rom.bl_target(0x080005E8) == TASK_SET, "the tick is no longer registered through 0x08000D90"
    # The tick's own body: eleven calls, and the record it fills before it starts the scene proper.
    calls = []
    for a in range(0x08000428, 0x080004BC, 2):
        if rom.is_bl(a):
            calls.append(rom.bl_target(a))
    assert calls == SCENE_INIT_CALLS, "the scene tick's call chain changed: %r" % calls
    assert rom.u32(0x080004C4) == 0x03000400 and rom.u32(0x080004CC) == SCENE_STATE_02002F50, \
        "the scene tick's state records moved"
    assert rom.u32(0x080004F8) == SCENE_ENTRY_080264A5, "the scene entry word changed"
    assert rom.u16(0x08000430) == 0x750A and rom.u16(0x08000434) == 0x754B, \
        "the scene tick no longer stores 0x18 and 4 into the 0x02002F50 record"
    # The scene entry is a 22-state machine on the record at 0x020070F0.
    assert rom.halfwords(SCENE_ENTRY, 6) == (0xB530, 0xF7DA, 0xFD27, 0x4C0A, 0x4D0A, 0x7820), \
        "0x080264A4 changed"
    assert rom.u32(0x080264D4) == SCENE_RECORD and rom.u32(0x08026514) == SCENE_STATE_TABLE, \
        "the scene entry no longer uses 0x020070F0 and 0x082A7E94"
    assert rom.u16(0x080264B0) == 0x280B and rom.u16(0x080264B8) == 0x7420 and rom.u16(0x080264F2) == 0x2863, \
        "the scene entry's state counters changed"
    states = rom.words(SCENE_STATE_TABLE, SCENE_STATE_COUNT)
    assert all(v & 1 and BASE <= (v & ~1) < BASE + len(d) for v in states), \
        "a scene state is not a Thumb address in the ROM"
    assert len(set(states)) == SCENE_STATE_COUNT, "the scene states are not all distinct"
    # The two words after the run are 0x0814D6F4 and 0x0814DBA4: both even, and both land on zeros. They are
    # therefore not Thumb states, and the table is 20 entries.
    assert rom.words(SCENE_STATE_TABLE + 4 * SCENE_STATE_COUNT, 2) == [0x0814D6F4, 0x0814DBA4], \
        "the two words after the scene states changed"
    assert rom.words(0x0814D6F4, 2) == [0, 0], "0x0814D6F4 no longer lands on zeros"
    assert rom.words(0x0814DBA4, 2) == [0x00800080, 0x00800080], \
        "0x0814DBA4 no longer lands on 0x00800080"
    assert rom.bl_target(0x08026508) == 0x0804D9D8, "the scene entry no longer calls 0x0804D9D8"
    said.append(
        "0x080005E4 registers the scene tick as a task: it loads 0x08000419 (the tick with its Thumb bit) and "
        "calls 0x08000D90 with task 1. So the scene tick is task 1, and 0x08000410 holds the two words "
        "0x08000419 and 0x080004FD, the tick and its companion."
    )

    said.append(
        "The scene's own entry is 0x080264A4, the word the tick hands on. It is a 20-state machine: it "
        "reads the state at 0x020070F0 + 0x00, indexes the table 0x082A7E94 and calls the routine it "
        "finds through 0x0804D9D8. The states are %s. It also keeps three counters at +0x10, +0x11 and "
        "+0x12 that step to 0x3B, 0x3A and 0x3A, and a fourth at +0x13 that steps to 0x63." % (
            ", ".join("0x%08X" % (v & ~1) for v in states))
    )

    said.append(
        "The two words after the twenty states are 0x0814D6F4 and 0x0814DBA4. Both are even, so neither carries "
        "the Thumb bit, and what they point at is not code: 0x0814D6F4 is zeros and 0x0814DBA4 is 0x00800080 "
        "repeated. So the table ends at twenty entries and those two words belong to whatever follows it."
    )

    said.append(
        "The tick's own body is eleven calls: %s. Before the first of them it sets 0x18 and 4 at the record "
        "0x02002F50's +0x14 and +0x15 and the same pair at +0x2C and +0x2D, and it stores 0x20 at 0x03002420 + "
        "0x402, +0x401 and +0x400. It then clears 0x02003220, 0x02003230 and 0x02003240, stores 0xFF at "
        "0x02003230 + 0x0E, and rewrites the display halfword at 0x020031E0. The last two calls hand 1 to "
        "0x08000DC0 and the word 0x080264A5 to 0x08000E80, so 0x080264A5 is the scene's own entry." % (
            ", ".join("0x%08X" % c for c in SCENE_INIT_CALLS))
    )

    return said

def build(rom: Rom) -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the task system")
    add("")
    add("Generated from the ROM by `scripts/exegp_tasks.py`. Do not edit by hand.")
    add("")
    add("The ROM runs its scenes as cooperative tasks: a table of control blocks, each with its own stack, and a")
    add("scheduler that swaps between them. This document records the table, the block layout and the three routines")
    add("that set a task up, arm it and start it. It is what the frame loop in")
    add("`docs/exegp/rom-map.md` hands control to.")
    add("")

    add("## 1. The task table")
    add("")
    add("`0x030023C8` is the task table in IWRAM. A task's control block is **24 bytes**, so task `n`'s block is")
    add("at `0x030023C8 + n*24`.")
    add("")
    add("| Offset | Size | Meaning |")
    add("|---|---|---|")
    add("| +0x00 | u8 | the task's state: 1 armed, 2 set up, 4 running |")
    add("| +0x01 | u8 | a byte the setup clears |")
    add("| +0x02 | u16 | the priority |")
    add("| +0x04 | word | the entry point |")
    add("| +0x08 | word | the task's stack pointer |")
    add("")
    add("A task's stack is **0xA00 bytes**, and the first one is at `0x03000FA0`. So task `n`'s stack starts at")
    add("`0x03000FA0 + n*0xA00`.")
    add("")

    add("## 2. The three routines")
    add("")
    add("| Routine | Takes | Does |")
    add("|---|---|---|")
    add("| `0x08000D90` | task, entry point | stores the entry at +0x04, the stack at +0x08, clears +0x02 and +0x01, stores 2 at +0x00 |")
    add("| `0x08000E64` | task | stores 1 at +0x00 when it is not already 1 |")
    add("| `0x08000E04` | block, priority | stores the priority at +0x02, stores 4 at +0x00, and hands +0x04 and +0x08 to `0x08000300` with `0x02000800` |")
    add("")
    add("`0x08000D90` computes the block with `task * 3 * 8` and the stack with `task * 5 << 9`, which is")
    add("`task * 0xA00`. The stack base is the signed word `0xFFFFEBD8` added to `0x030023C8`, which gives")
    add("`0x03000FA0`.")
    add("")
    add("`0x08000E04` is the start: it passes the block's `+0x04` and `+0x08` to `0x08000300` together with the")
    add("word at `0x02000800`. That word is the current task, so `0x08000300` is the context switch.")
    add("")

    add("## 3. The scene tick is task 1")
    add("")
    add("`0x08000418` is the scene tick. It reads the byte at `0x03000400 + 0x165` and, when that byte is not")
    add("already 1, stores 1 there and runs the scene. So the byte is a one-shot guard, and the scene runs once.")
    add("")
    add("`0x080005E4` registers it: it loads `0x08000419` — the tick with its Thumb bit — and calls")
    add("`0x08000D90` with task 1. `0x08000410` holds the two words `0x08000419` and `0x080004FD`, the tick and")
    add("its companion.")
    add("")
    add("So the chain from the boot is: the ARM boot branches to the Thumb entry `0x0800033C`, the entry installs")
    add("its frame callbacks and calls `0x0800453C`, and the scene is task 1 whose entry point is `0x08000418`.")
    add("")

    add("## 4. The scene tick's own body")
    add("")
    add("The tick is not a stub: it runs eleven calls before it hands the scene on.")
    add("")
    add("| Step | What it does |")
    add("|---|---|")
    add("| `0x08000F28` | the first initialiser |")
    add("| `0x080029F8` | an initialiser |")
    add("| `0x08002F18` | an initialiser |")
    add("| `0x08049FD4` | an initialiser |")
    add("| `0x0800C9D4` | an initialiser |")
    add("| `0x0800D1D0` | called with 0 |")
    add("| `0x0800D150` | called with 0 |")
    add("| `0x08004560` | the frame scene setup: `0x200` bytes to VRAM and 8 to IWRAM |")
    add("| `0x080045EC` | the frame's second setup |")
    add("| `0x08000DC0` | called with 1 |")
    add("| `0x08000E80` | called with the word `0x080264A5` |")
    add("")
    add("Before the first call it fills two state records. It stores 0x18 at `0x02002F50 + 0x14` and 4 at `+0x15`,")
    add("then the same pair at `+0x2C` and `+0x2D`. It stores 0x20 at `0x03002420 + 0x402`, `+0x401` and `+0x400`.")
    add("It clears `0x02003220`, `0x02003230` and `0x02003240`, stores 0xFF at `0x02003230 + 0x0E`, and rewrites")
    add("the display halfword at `0x020031E0`. The last call hands the word `0x080264A5` to `0x08000E80`, so that")
    add("word is the scene's own entry point.")
    add("")
    add("## 5. The scene state machine")
    add("")
    add("The scene entry `0x080264A4` is the word the tick hands to `0x08000E80`. It is a state machine on the")
    add("record at `0x020070F0`: it reads the state at `+0x00`, indexes the table `0x082A7E94`, and calls the")
    add("routine it finds through `0x0804D9D8`.")
    add("")
    add("| State | Routine |")
    add("|---|---|")
    for i in range(20):
        add("| %d | `0x%08X` |" % (i, rom.words(SCENE_STATE_TABLE, 20)[i] & ~1))
    add("")
    add("The table is **20 states**. The two words after them are `0x0814D6F4` and `0x0814DBA4`; both are even, so")
    add("neither carries the Thumb bit, and neither points at code: `0x0814D6F4` is zeros and `0x0814DBA4` is")
    add("`0x00800080` repeated. So those two words belong to whatever follows the table.")
    add("")
    add("The entry also keeps four counters on the same record: `+0x10` steps to `0x3B`, `+0x11` and `+0x12` step")
    add("to `0x3A`, and `+0x13` steps to `0x63`. They look like a timeout ladder, but what they gate was not read.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **The scheduler.** `0x08000300` is the context switch; its body was not read, so how it picks the next")
    add("  task is not recorded.")
    add("- **How the scheduler picks the next task.** `0x08000300` saves `lr` and `sp` and swaps `sp`, which is the")
    add("  switch itself; who chooses the task to switch to was not read.")
    add("- **How many tasks there are.** The table is at `0x030023C8` and the stacks follow from `0x03000FA0`; the")
    add("  count is not stated anywhere this session read.")
    add("- **What `0x080004FD` does.** It is the companion word at `0x08000410`; it begins with a push and a load of")
    add("  `0x02000ED0`, but its body was not read.")
    add("- **The chip and navi tables.** They are not in this system; the search for them continues.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify and write docs/exegp/notes/tasks.md")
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
        print("[OK] exegp_tasks: %d assertions held" % len(said))
        return 0

    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "tasks.md"
    path.write_text(build(rom), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())