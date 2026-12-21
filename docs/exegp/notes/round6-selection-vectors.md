# EXEGP (A89J): round-6 selection rule test vectors

From notes/round6-selection-rule.md: generator nxt(x) = ((t&0xff)<<8)|((t>>8)&0xff)
with t=(x+0x8D94)*5 (u32); path from three low bits: r5=3,4,5, slot=prev+(r5-2)+b.

| state 0x020070F8 | bits | path | how observed |
|---|---|---|---|
| 0xE2EA | 0,0,0 | 1-3-6 | turn 1 real state |
| 0xCF97 | 1,0,1 | 2-4-8 | turn 3 real state |
| 0x0000 | 1,1,0 | 2-5-8 | state written at turn 3 boundary |

The turn-1 selection advances the generator from 0xE2EA to 0xB957: 8 calls (the
player path uses the first 3). The consumers of the remaining 5 calls are not
identified (candidate: the opponent list). At the turn-3 boundary the state moves
0xCF97 -> 0xF9A1 in 7 calls: the first 3 give the player path.
