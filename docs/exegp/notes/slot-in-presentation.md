# Slot-In presentation and sound timing (A89J)

Verified 2026-12-30 with the [round 16 player input fixture](round16-player-slot-in.md), mGBA 0.10.2 and the Japanese cartridge. Frame numbers are post-step. Keep the one-frame A pulses every 31 frames starting at 2420. Use L at 3135 with gauge 65 (success) or 5 (miss). These dialogue timings depend on input.

## Audio and state dispatch

BattleSlotInStep dispatches on stage byte +3 through the ten pointers at 0x08033B74. The successful branch starts at state 4, the miss at state 1. Read the active song header pointers at 0x0200CFD0 and 0x0200D010 and match against the song table at 0x08160658 (stride 8).

| Frame | Event | Song | Header | Play call |
| --- | --- | --- | --- | --- |
| 3135 | L registered, both runs | 114 | 0x081C7194 | |
| 3139 | Miss, state 1 | 108 | 0x081C707C | 0x08033C5E |
| 3139 | Success, state 4, operator line | 163 | 0x081C79D0 | 0x08033D80 |
| 3210 | Successful portrait object initialized | 110 | 0x081C70DC | 0x0801CC46 |

The miss does not show the full-height portrait. Song 108 is not the successful portrait cue. On success the operator speaks first, then the portrait crosses the screen, then the chip insertion message appears. The following attack starts at 3384 in this run.

## Portrait motion

The object at 0x020065E0 in this fixture has kind 0x0B, operator byte +0x10 and side +0x11. The lookup at 0x080244A8 accepts 50 through 56. A non-portrait operator can switch speedlines without showing the large portrait. The side selects blue (0x3D) or orange (0x3E).

With bit 2 of 0x0200481E set, track the three OAM regions at y = 0, 64 and 128. The left portrait appears for 82 frames (3211–3292 inclusive). Its signed left edge starts at −34, then −12, 5, 18, 27 and 34. It reaches 55 at 3227 and 56 at 3247. The entrance flash fades through 3239. A second brightening affects the background behind the portrait from 3247 as the speedlines take over. At 3279 it moves **right**, through 59, 64, 71, 80, 91, 104, 119, 135 and onward to 231. The chip report state begins at 3293.

The entrance at 0x0801CD10 uses 8.8 coordinates, adding the arithmetic right shift of the remaining distance by two, substituting one unit for a zero step. Arrival sets a 30-tick counter. Exit speed starts at 1 pixel/tick and grows by 2 before each move, capped at 16 (0x0801CD6A).

Right-side control only, not a natural opponent trace: populate opponent R/L with 4/9, redirect the successful request before 3139 from stage +0x194 to +0x198 (0 and 2), with deck reference 0x3002 at +0x16. The observed object has operator 0x56 and skips the portrait. Forcing its operator byte to 53 just before initialization at 3210 produces a right-side portrait entering at x = 211, holding at 121, exiting **left** from 3276 and reaching −54 at 3289. Do not assume identical frame counts on both sides or across display modes.
