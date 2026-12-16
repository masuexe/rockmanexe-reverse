# EXEGP (A89J): the task system

Generated from the ROM by `scripts/exegp_tasks.py`. Do not edit by hand.

The ROM runs its scenes as cooperative tasks: a table of control blocks, each with its own stack, and a
scheduler that swaps between them. This document records the table, the block layout and the three routines
that set a task up, arm it and start it. It is what the frame loop in
`docs/exegp/rom-map.md` hands control to.

## 1. The task table

`0x030023C8` is the task table in IWRAM. A task's control block is **24 bytes**, so task `n`'s block is
at `0x030023C8 + n*24`.

| Offset | Size | Meaning |
|---|---|---|
| +0x00 | u8 | the task's state: 1 armed, 2 set up, 4 running |
| +0x01 | u8 | a byte the setup clears |
| +0x02 | u16 | the priority |
| +0x04 | word | the entry point |
| +0x08 | word | the task's stack pointer |

A task's stack is **0xA00 bytes**, and the first one is at `0x03000FA0`. So task `n`'s stack starts at
`0x03000FA0 + n*0xA00`.

## 2. The three routines

| Routine | Takes | Does |
|---|---|---|
| `0x08000D90` | task, entry point | stores the entry at +0x04, the stack at +0x08, clears +0x02 and +0x01, stores 2 at +0x00 |
| `0x08000E64` | task | stores 1 at +0x00 when it is not already 1 |
| `0x08000E04` | block, priority | stores the priority at +0x02, stores 4 at +0x00, and hands +0x04 and +0x08 to `0x08000300` with `0x02000800` |

`0x08000D90` computes the block with `task * 3 * 8` and the stack with `task * 5 << 9`, which is
`task * 0xA00`. The stack base is the signed word `0xFFFFEBD8` added to `0x030023C8`, which gives
`0x03000FA0`.

`0x08000E04` is the start: it passes the block's `+0x04` and `+0x08` to `0x08000300` together with the
word at `0x02000800`. That word is the current task, so `0x08000300` is the context switch.

## 3. The scene tick is task 1

`0x08000418` is the scene tick. It reads the byte at `0x03000400 + 0x165` and, when that byte is not
already 1, stores 1 there and runs the scene. So the byte is a one-shot guard, and the scene runs once.

`0x080005E4` registers it: it loads `0x08000419` — the tick with its Thumb bit — and calls
`0x08000D90` with task 1. `0x08000410` holds the two words `0x08000419` and `0x080004FD`, the tick and
its companion.

So the chain from the boot is: the ARM boot branches to the Thumb entry `0x0800033C`, the entry installs
its frame callbacks and calls `0x0800453C`, and the scene is task 1 whose entry point is `0x08000418`.

## 4. The scene tick's own body

The tick is not a stub: it runs eleven calls before it hands the scene on.

| Step | What it does |
|---|---|
| `0x08000F28` | the first initialiser |
| `0x080029F8` | an initialiser |
| `0x08002F18` | an initialiser |
| `0x08049FD4` | an initialiser |
| `0x0800C9D4` | an initialiser |
| `0x0800D1D0` | called with 0 |
| `0x0800D150` | called with 0 |
| `0x08004560` | the frame scene setup: `0x200` bytes to VRAM and 8 to IWRAM |
| `0x080045EC` | the frame's second setup |
| `0x08000DC0` | called with 1 |
| `0x08000E80` | called with the word `0x080264A5` |

Before the first call it fills two state records. It stores 0x18 at `0x02002F50 + 0x14` and 4 at `+0x15`,
then the same pair at `+0x2C` and `+0x2D`. It stores 0x20 at `0x03002420 + 0x402`, `+0x401` and `+0x400`.
It clears `0x02003220`, `0x02003230` and `0x02003240`, stores 0xFF at `0x02003230 + 0x0E`, and rewrites
the display halfword at `0x020031E0`. The last call hands the word `0x080264A5` to `0x08000E80`, so that
word is the scene's own entry point.

## 5. What this does not read

- **The scheduler.** `0x08000300` is the context switch; its body was not read, so how it picks the next
  task is not recorded.
- **How the scheduler picks the next task.** `0x08000300` saves `lr` and `sp` and swaps `sp`, which is the
  switch itself; who chooses the task to switch to was not read.
- **How many tasks there are.** The table is at `0x030023C8` and the stacks follow from `0x03000FA0`; the
  count is not stated anywhere this session read.
- **What `0x080004FD` does.** It is the companion word at `0x08000410`; it begins with a push and a load of
  `0x02000ED0`, but its body was not read.
- **The chip and navi tables.** They are not in this system; the search for them continues.

