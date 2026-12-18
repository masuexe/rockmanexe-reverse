# EXEGP (A89J): ROM map

Generated from the ROM by `scripts/exegp_rommap.py`. Do not edit by hand.

Rockman EXE Battle Chip GP has no engine in common with the mainline games: `docs/research/engine-lineage.md`
measures 1% to 8% of shared sampled runs with every EXE title, which is the common-library floor. So this
map starts from the boot code and works down.

Target ROM: `A89J`, header title `BATTLECHIPGP`, 8,388,608 bytes.

## 1. Boot

| Address | What it is |
|---|---|
| `0x08000000` | an ARM branch of 0x2E words to `0x080000C0` |
| `0x080000C0` | the ARM boot: sets the stacks, installs the IRQ handler, branches to Thumb |
| `0x080000FC` | the ROM's own IRQ handler |
| `0x0800033C` | the Thumb entry |

The ARM boot sets the IRQ stack to `0x03007FA0` and the supervisor stack to `0x03007DA0`, stores its own
IRQ handler at `0x03007FFC`, and branches to `0x0800033C` with the Thumb bit set. Everything after that
runs in Thumb, so `scripts/rom_re.py disasm exegp` is the right tool for all of it; only `0x080000C0` to
`0x080001BC` is ARM.

The IRQ handler reads the interrupt flags at `0x04000200`, waits while bit `0x2000` is set, and then
walks the flag bits. Each bit it finds adds 4 to a dispatch index and jumps to a handler, so the handler
table is indexed by the position of the set bit.

## 2. Memory

The ROM's literals point into IWRAM `0x03000000` to `0x03008000` 317 times and into EWRAM
`0x02000000` to `0x02040000` 3,500 times. The addresses that recur are:

| Address | Meaning |
|---|---|
| `0x02000000` | the start of the work RAM the frame code clears: `0x800` bytes through `0x08002614` |
| `0x02003250` | the frame state record; its handler word is at +0x414 |
| `0x020031E4` | a halfword whose low two bits select one of four VRAM banks |
| `0x03000400` | the IWRAM state block; the two frame callbacks sit at +0x165 and +0x1AE |
| `0x03002420` | an 8-byte IWRAM record the scene setup writes |
| `0x03007FFC` | the IRQ handler pointer |

IWRAM is 32 KiB and EWRAM 256 KiB, the stock GBA sizes. No overlay is copied into IWRAM, so there is no
overlay mapping to do, unlike the EXE titles.

## 3. The main loop

`0x0800033C` is the entry. It makes six calls in a row, sets up the display, makes nine more, clears
`0x800` bytes at `0x02000000`, and calls `0x0800453C`.

| Call | What it initialises |
|---|---|
| `0x0800063C` | a subsystem initialiser |
| `0x080007D0` | a subsystem initialiser |
| `0x08000C9C` | a subsystem initialiser |
| `0x08000F1C` | a subsystem initialiser |
| `0x08001C40` | a subsystem initialiser |
| `0x08001D7C` | a subsystem initialiser |
| `0x080021B8` | a subsystem initialiser |
| `0x0800266C` | a subsystem initialiser |
| `0x080029F8` | a subsystem initialiser |
| `0x08002CA4` | a subsystem initialiser |
| `0x08002D78` | a subsystem initialiser |
| `0x08002E38` | a subsystem initialiser |
| `0x08002E64` | a subsystem initialiser |
| `0x08002EC8` | a subsystem initialiser |
| `0x08002EE8` | a subsystem initialiser |

`0x0800063C` is the interrupt and timer setup: it writes `0x45B7` to `0x04000204`, the interrupt
enable register. The other fourteen were not read past their first instruction.

## 4. The frame

`0x0800453C` stores its argument at `0x02003250` and stores `0x081C7B9C` at `0x02003250 + 0x414`.
That second word is the state handler the frame loop calls, so `0x02003250` is the frame state record
and `0x414` is the handler's offset.

`0x08004560` is the per-scene setup. It copies `0x200` bytes from `0x08055844` to `0x06007800` plus
the low two bits of `0x020031E4` times `0x1000`, and 8 bytes from `0x0804E024` to IWRAM `0x03002420`,
both through `0x0804D82C`. So `0x03002420` is a small IWRAM record the scene keeps and `0x020031E4`
selects one of four VRAM banks.

`0x080045A0` builds an 80-entry list at `0x02003250 + 0x410`. Each entry is 8 bytes: the previous
head, a countdown starting at `0x37E` and stepping down by 2, and a handler word. It then zeroes three
words of the state. That list is the scene's own table of pending timers.

### The two frame callbacks

| Callback | Body | Frame |
|---|---|---|
| `0x08000624` | `0x08002F34` | VBlank |
| `0x08000630` | `0x08002F40` | HBlank |

Each pushes the link register, calls its body and returns through r0, the pattern the ARM boot uses to
keep the processor mode. The main entry stores `0x08000625` at `0x03000400 + 0x165` and `0x08000631` at
+0x1AE.

## 5. The random number source

`0x08002910` is the ROM's random source, and it is a mixer rather than a generator. It takes a 4-word
state in r3 and a multiplier in r2, and for each of the four words it ANDs the word with the input,
multiplies, shifts right by 5 and ORs the result into an accumulator.

No linear-congruential constant appears anywhere in the ROM: a scan of every word finds none of the usual
GBA values (`0x41C64E6D`, `0x0019660D`, `0x08088405`). So the state itself is the seed and the caller
supplies the multiplier. Where the state lives and who seeds it were not found.

## 6. Where the battle code sits

The battle background code already recorded starts at `0x0800C714`
(`docs/exegp/notes/battle-backgrounds.md`). Everything this map names is above it: the boot at
`0x08000000`, the frame loop at `0x0800033C` and the random source at `0x08002910`.

The battle itself was not located. `0x0800C714` is reached from the scene code, and the scene code is
The scene is a cooperative task. `notes/tasks.md` records the system: the control blocks at
`0x030023C8`, the `0xA00`-byte stacks from `0x03000FA0`, and the context switch `0x08000300`. The scene
tick `0x08000418` is task 1, registered through `0x08000D90`. So the chain from the boot is: the ARM boot
branches to the Thumb entry `0x0800033C`, the entry installs its frame callbacks and calls `0x0800453C`,
and the scene runs as task 1.

The battle itself was still not located. `0x0800C714` is vtable method 6 of the battle object
(`notes/objects.md`), and that object is created from the scene, so the chain to follow next is the
scene tick's own body.

## 7. What this does not read

- **What the offset list indexes.** `0x081C7B9C` is a u16 offset list the frame state holds; what the
  offsets point into was not read.
- **The battle core.** No battle root structure was found.
- **The fourteen subsystem initialisers past their first instruction.** Only `0x0800063C` was read.
- **The random state's location and seeding.** The mixer is read; its state is not.
- **Where the battle code gets a random number.** The wrapper 0x08005294 has 40 call sites and
  none is in the battle code range 0x0802F000 to 0x0804A000. The random state address 0x02004828
  has one dword literal, at 0x080052C8, also outside that range.
- **The US release.** A US `A89E` copy is now at hand; [regions.md](regions.md) records the first comparison.
- **The chip and navi tables.** A sweep of the ROM for a fixed-stride record table with a sequential id,
  for a run of MB-like byte values, for a pointer table of card art and for the text archives found no
  table that decodes as chips. The tables that do exist where a reader would index them are graphics and
  animation data, so the chip table is reached from code this map has not read.

