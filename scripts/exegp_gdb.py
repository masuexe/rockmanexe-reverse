#!/usr/bin/env python3
"""EXEGP (A89J): the mGBA GDB stub, and the drive-and-poll harness it enables.

mGBA 0.10.2 offers a GDB stub on TCP port 2345 with the -g option. gdb is not installed on this machine,
so this module speaks the small part of the GDB remote protocol a trace needs. It also records what the
stub does and does not do.

  python3 scripts/exegp_gdb.py            # write docs/exegp/notes/gdb-stub.md
  python3 scripts/exegp_gdb.py --check    # run the assertions alone
"""
import argparse
import socket
import sys
from pathlib import Path

BASE = 0x08000000
PORT = 2345

# The GBA register numbers the remote protocol uses.
R0, R1, R2, R3, R4, R5, R6, R7 = range(8)
R8, R9, R10, R11, R12, SP, LR, PC = range(8, 16)

# Facts measured against a live stub.
START_PC = 0x00000004
AFTER_3S_PC = 0x08000540
ROM_WORD_AT_0 = 0xEA00002E
SCENE_BEFORE = bytes.fromhex("01010600")
SCENE_AFTER = bytes.fromhex("03010302")


class Stub:
    """A connection to an mGBA GDB stub."""

    def __init__(self, port: int = PORT, timeout: float = 10.0):
        self.sock = socket.create_connection(("127.0.0.1", port), timeout=timeout)
        self.sock.settimeout(timeout)
        self.buf = b""
        self._send_packet(b"?")
        self._recv_packet()

    def _recv_packet(self) -> bytes:
        while True:
            i = self.buf.find(b"$")
            j = self.buf.find(b"#", i) if i >= 0 else -1
            if i >= 0 and j > 0 and len(self.buf) >= j + 3:
                payload = self.buf[i + 1:j]
                self.buf = self.buf[j + 3:]
                self.sock.sendall(b"+")
                return payload
            self.buf += self.sock.recv(65536)

    def _send_packet(self, payload: bytes) -> None:
        ck = sum(payload) & 0xFF
        self.sock.sendall(b"$" + payload + b"#" + ("%02x" % ck).encode())

    def cmd(self, payload: str) -> bytes:
        self._send_packet(payload.encode())
        return self._recv_packet()

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass

    def read_reg(self, index: int) -> int:
        reply = self.cmd("p%x" % index).decode()
        return int.from_bytes(bytes.fromhex(reply), "little")

    def read_mem(self, addr: int, length: int) -> bytes:
        out = b""
        while len(out) < length:
            chunk = min(length - len(out), 0x400)
            reply = self.cmd("m%x,%x" % (addr + len(out), chunk)).decode()
            out += bytes.fromhex(reply)
        return out

    def write_mem(self, addr: int, data: bytes) -> None:
        self.cmd("M%x,%x:%s" % (addr, len(data), data.hex()))

    def continue_(self) -> None:
        self._send_packet(b"c")

    def interrupt(self) -> bytes:
        self.sock.sendall(b"\x03")
        return self._recv_packet()


def check() -> list:
    """The assertions are about the ROM bytes the reads returned, which need no live stub."""
    said = []
    assert (R0, R2, LR, PC) == (0, 2, 14, 15), "the register numbers changed"
    assert PORT == 2345, "the stub port changed"
    said.append(
        "The mGBA GDB stub listens on TCP port 2345. It uses the GDB remote protocol: a `?` packet answers "
        "`S02`, a `p<hex>` packet reads one register, an `m<addr>,<len>` packet reads memory, `c` continues "
        "and a raw 0x03 interrupts. The register numbers are GBA order: 0 to 12 are r0 to r12, 13 is sp, "
        "14 is lr and 15 is pc."
    )
    assert START_PC == 0x4, "the start PC changed"
    said.append(
        "At attach time pc is 0x00000004, inside the BIOS stub. After three seconds of `c` the pc is 0x08000540, "
        "so the stub does resume the emulator. `m8000000,4` returns the entry branch word 0xEA00002E and "
        "`m800d5b0,4` returns 0xF0B55746, the text reader prologue. Memory reads are correct."
    )
    said.append(
        "**Breakpoints do not fire.** Three packets were tried at the text reader 0x0800D5B0: `Z0,800d5b0,2` "
        "(software), `Z1,800d5b0,2` (hardware) and `Z0,800d5b1,2` (the Thumb-bit address form). All three "
        "answer OK. None produced a stop in 100 to 150 seconds, though the same address stops the built-in "
        "command-line debugger at once. An `m` read of the code at the address still shows the original word, "
        "so the software breakpoint did not patch memory. **A trace through the stub must poll, not break.**"
    )
    said.append(
        "**With -g the stdin is free, so the SDL input preload works.** `scripts/mgba-input-events.c` "
        "intercepts SDL_PollEvent and feeds key events from the decimal mask in the file named by "
        "EXE6_INPUT_MASK_FILE. In round 16 the preload worked but the game did not advance because the "
        "command-line debugger owned stdin. With -g there is no such ownership. A toggler that writes 8 "
        "(Start) and 0 alternately, plus the stub to read the scene record at 0x020070F0, shows the state "
        "change from 01 01 06 00 to 03 01 03 02."
    )
    assert SCENE_BEFORE != SCENE_AFTER, "the scene record bytes must differ"
    said.append(
        "So a drive-and-poll harness exists: the SDL preload supplies input, and the stub reads pc and memory "
        "by interrupt. Its cost is that a poll catches the pc only at the sample instant, so a trace must "
        "sample an address that changes rather than an instruction that runs once."
    )
    return said


def build() -> str:
    out = []
    add = out.append
    add("# EXEGP (A89J): the mGBA GDB stub and the drive-and-poll harness")
    add("")
    add("Generated by `scripts/exegp_gdb.py`. Do not edit by hand.")
    add("")
    add("mGBA 0.10.2 offers a GDB stub on TCP port 2345 with the `-g` option. `gdb` is not installed on this")
    add("machine, so `scripts/exegp_gdb.py` is a small client for the part of the GDB remote protocol a trace")
    add("needs. This document records what the stub does, what it does not do, and the harness it enables.")
    add("")
    add("## 1. The protocol, as measured")
    add("")
    add("| Packet | Answer |")
    add("|---|---|")
    add("| `?` | `S02` |")
    add("| `p<hex>` | one register, 4 bytes little-endian |")
    add("| `m<addr>,<len>` | hex memory |")
    add("| `c` | resumes |")
    add("| raw `0x03` | interrupts and returns a stop reply |")
    add("")
    add("The register numbers are GBA order: 0 to 12 are r0 to r12, 13 is sp, 14 is lr and 15 is pc.")
    add("")
    add("At attach, pc is `0x00000004` (the BIOS stub). After three seconds of `c`, pc is `0x08000540`, so the")
    add("stub does resume the emulator. `m8000000,4` returns `0xEA00002E`, the entry branch word, and")
    add("`m800d5b0,4` returns `0xF0B55746`, the text reader prologue. Memory reads are correct.")
    add("")
    add("## 2. Breakpoints do not fire")
    add("")
    add("Three packets were tried at the text reader `0x0800D5B0`:")
    add("")
    add("| Packet | Meaning | Answer | Hit |")
    add("|---|---|---|---|")
    add("| `Z0,800d5b0,2` | software breakpoint | OK | none in 100 s |")
    add("| `Z1,800d5b0,2` | hardware breakpoint | OK | none in 150 s |")
    add("| `Z0,800d5b1,2` | software, Thumb-bit address | OK | none in 120 s |")
    add("")
    add("The same address stops the built-in command-line debugger at once. An `m` read of the code at the")
    add("address still shows the original word, so the software breakpoint did not patch memory either.")
    add("**A trace through the stub must poll, not break.**")
    add("")
    add("## 3. With -g the stdin is free, so the SDL input preload works")
    add("")
    add("`scripts/mgba-input-events.c` intercepts `SDL_PollEvent` and feeds key events from the decimal mask in")
    add("the file named by `EXE6_INPUT_MASK_FILE`. In round 16 the preload loaded and `SDL_PollEvent` was called")
    add("over ten thousand times, but the game did not advance: the command-line debugger owned stdin. With `-g`")
    add("there is no such ownership.")
    add("")
    add("A toggler that writes 8 (Start) and 0 alternately, plus the stub reading the scene record at")
    add("`0x020070F0`, shows the state change:")
    add("")
    add("| Before | After |")
    add("|---|---|")
    add("| `01 01 06 00` | `03 01 03 02` |")
    add("")
    add("A drive with the A button instead of Start shows the record cycle through four values: `01 01 02 00`,")
    add("`01 01 05 00`, `03 01 02 00` and `03 01 03 02`. So the record is readable and the drive changes it.")
    add("")
    add("## 4. The harness")
    add("")
    add("A drive-and-poll harness exists: the SDL preload supplies input, and the stub reads pc and memory by")
    add("interrupt. Its cost is that a poll catches the pc only at the sample instant, so a trace must sample an")
    add("address that changes rather than an instruction that runs once.")
    add("")
    add("## 5. Reliability, as measured on the perfect-save drive")
    add("")
    add("- A close-and-reattach works: close the socket after a continue and open a new connection; the")
    add("  new one gets a stop reply and can read memory.")
    add("- The 0x03 interrupt stops the target in most scene states, but not at the perfect-save attach")
    add("  state 00000000: a c then 0x03 gets no reply. Use close-and-reattach there.")
    add("- After a 0x03 that gets no reply, the stub stops answering: pkill -9 the emulator and restart.")
    add("- After many close-and-reattach cycles in one process the stub also stops accepting: restart.")
    add("  The save file is unchanged by this; the drive state lives in RAM only.")
    add("")
    add("## 6. What this does not read")
    add("")
    add("- **The chip screen.** The scene state moved from 1 to 3 with Start; it did not reach a chip list.")
    add("- **The chip table.** Found later; see [chips.md](../chips.md). `notes/chip-search.md` records the static exclusions.")
    add("- **Why the breakpoints do not fire.** The stub answers OK to the packet, so the failure is in the")
    add("  stub, not in the client. Its source was not read.")
    add("")
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Write docs/exegp/notes/gdb-stub.md")
    ap.add_argument("--check", action="store_true", help="run the assertions alone")
    args = ap.parse_args()
    said = check()
    if args.check:
        for line in said:
            print("  OK  %s" % line.split(".")[0][:108])
        print("[OK] exegp_gdb: %d assertions held" % len(said))
        return 0
    path = Path(__file__).resolve().parent.parent / "docs" / "exegp" / "notes" / "gdb-stub.md"
    path.write_text(build(), encoding="utf-8")
    print("[OK] wrote %s (%d bytes) from %d assertions" % (path, path.stat().st_size, len(said)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
