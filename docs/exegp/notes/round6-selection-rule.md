# EXEGP (A89J): round-6 the automatic slot selection rule

## 1. The generator 0x0803FDC8

A 16-bit generator that is not documented before. It reads the u16 at the scene
record 0x020070F0 + 8 (0x020070F8), and in one call:

    t = (state + 0x8D94) * 5            (u32)
    state = ((t & 0xFF) << 8) | ((t >> 8) & 0xFF)
    return state                        (u16)

The low bit of the return value is used by the chooser.

## 2. The chooser 0x08028F44 (gBattleStageArrayInit)

Called from the battle stage state-2 handler 0x08028865, two call sites:
0x08028884 and 0x080288B0 (once per side), with r3 = 0. In that branch (at
0x08028FCA) it loops r5 = 3, 4, 5 with prev = 0:

    b = rng() & 1
    slot = prev + (r5 - 2) + b
    prev = slot
    byte 0x0200B950 + r5 = slot          (slots: 0x0200B953..0x0200B955)
    pointer 0x0200B960 + 4*r5 = 0x0200B830 + 12*slot   (record = slot-1)

With slot = 1 the pointer is 0x0200B83C = record 0, so the record is slot-1.
The formula admits exactly the eight candidate paths: after prev 1, r5=4 gives 3
or 4; after prev 2 it gives 4 or 5; then r5=5 gives 6/7, 7/8 or 8/9.

## 3. Checks from the emulator

| selection | state 0x020070F8 before | generator outputs, low bits | path | observed |
|---|---|---|---|---|
| turn 1 (frame 2266) | 0xE2EA | 7632, DE12, 3E1A -> 0,0,0 | 1-3-6 | 1-3-6 |
| turn 3 boundary | 0xCF97 | D7D1, F9FA, C6A5 -> 1,0,1 | 2-4-8 | 2-4-8 |

Force test: at the turn-3 boundary, before the change, write state 0x020070F8 = 0;
after one frame the slot array became 020508 (2-5-8) and the pointer list record
1. 2-5-8 is the path for bits 1,1,0 from state 0 (as predicted). So the state
drives the choice.

## 4. What this gives

- The choice is not a hidden table: it is 3 bits from the 16-bit generator state
  at 0x020070F8, applied to the 2/3/4 branching grid.
- The state is in the saved game state, so the choice is replayable: same state,
  same path.
- It is the same routine and the same formula at the turn boundary (verified at
  turn 3) as at the battle start (turn 1).

## 5. What this does not give

- The meaning of the other call sites (r3=1 at 0x0803040E/0x08030444/...); one
  branch there reads record +2 and +0xE and rng &3. Not decoded.
- Whether the generator state seeds from the save remains open.

## 6. The opponent list uses the next three bits (same formula)

After the player's three bits the generator continues. Turn 1: the next three bits
are 0,0,1 -> path 1-3-7; 11 + [1,3,7] plus the root 11 gives [11,12,14,18], the
opponent list. Turn 3: next bits 1,0,0 -> path 2-4-7 -> [11,13,15,18], also
observed. So both sides use the same formula on consecutive generator outputs.
The turn-1 selection consumes 8 calls: 3 player, 3 opponent, then 2 more (meaning
unknown). The 0x0200B95B byte array equals the opponent path: t1 [1,3,7], t3
[2,4,7] (matches the opponent list).

## 7. Frame checks

In mGBA with the R5-S01 input schedule, sample 0x020070F8 immediately
before and after advancing one frame. Turn 1 uses the absolute frame number.
Later frames are relative to the post-warm-up snapshot at frame 2419.

| Turn | Frame advanced | Before | Player bits | Opponent bits | Other bits | After |
|---|---|---|---|---|---|---|
| 1 | 2266 | 0xE2EA | 000 | 001 | 11 | 0xB957 |
| 2 | +3825 | 0x8B44 | 000 | 101 | 11 | 0x8F0F |
| 3 | +8780 | 0xCF97 | 101 | 100 | 11 | 0xF9A1 |

The preceding frames +3824 and +8779 advance the state once each
(0x19BB → 0x8B44 and 0xF72F → 0xCF97). Starting one frame early
obscures the boundary between the two paths. In turn 3 the seventh
output is 0x92D1 and the eighth is 0xF9A1.

For each frame restore the pre-frame snapshot, use the original word or
replace it with each multiple of 1021 from 0 through 65344, then advance
once with the same input. In all 198 trials both three-byte paths at
0x0200B953 and 0x0200B95B matched draws 1–3 and 4–6 respectively, and
the final word matched draw 8. This checks the sampled frames only.
