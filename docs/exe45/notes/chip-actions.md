# Real Operation chip actions and chip descriptions

Verified against BR4J on 2026-12-21. For native battles use controller 3
and [flag 0x1E30 clear](flag-1e30-battle-audit.md). An identical chip
record in EXE4 can still lead to a different action here.

## Disappearing and reappearing

The selector at 0x080ABD4A uses actor 0x68 (spawn 0x08093FD8) with the
flag clear. The EXE4 link path uses effect 0x0C. Actor 0x68 dispatches
at 0x08093EDC. Its init at 0x08093EFC selects animation 4 on departure
and 3 on arrival. At 0x08093F66 it calls 0x0800C192 with r7 pointing to
the copy's +0x60. The update at 0x08093F74 hides the player on departure
and restores the player at the end of arrival. The copy releases its own
layer through 0x0800BEE6 at 0x08093FCA.

The layer belongs to the temporary body, independently of the
[player's layers](navi-layers.md). The same helper is called at
0x08090D9E (BugCharge), 0x08091652 (glowing image), 0x080A45C4
(HolyDream) and 0x080A7ADC (DarkNeo). It reads NaviStats +0x23, using
the form table at 0x0801979C for zero or the 23-entry dispatch at
0x0800C1D0 for nonzero IDs.

| ID | Navi | Actor | Selection |
|---:|---|---|---|
| 3 | WindMan | 0x5C | row 2 |
| 5 | FireMan | 0x57 | 10-08, +6 = 1 |
| 11 | AquaMan | 0x5C | row 1 |
| 17 | KnightMan | 0x57 | 10-47, +6 = 0 |
| 22 | Forte | 0x57 | 10-53, +6 = 1 |

## Forte

The player copy uses 08-21 with cape 10-53 (0x0800C2A2, r4 =
0x00015310). The chip summon is a separate actor 0x4F at 0x0808F784.
Its init at 0x0808F7CE uses 08-19 and a cape animation offset of 14.
At 0x0808F8C6 the volley counter starts at 24. Each volley calls
0x0808F950 twice (0x0808F8EA and 0x0808F8EE), eight ticks between
volleys. Actor 0x50 at 0x0808FAC0 is the other Forte chip, with four
throws at timer values 105, 85, 65 and 45.

Attack 0x72 at 0x080A23B8 uses the variant timers at 0x080A2410 and
modifiers at 0x080A2494. Variant 1 (chip) highlights the panel for ten
ticks and uses modifier 3. Variant 2 (operated rapid fire) takes one
tick without highlighting and uses modifier 1. Both test panel bit
0x10 at impact. Both use effect 0x57 (0x080A2456, row at 0x080AA628
+ 4 × 0x57, sprite 10-54, animation 0) and sound 0xBB.

## Action branches

| Chip | Native battle |
|---|---|
| NumberBall 1–3 | 0x0808D6B0 checks the link flag. At 0x0808D6CC the count is variant + 2, giving 2, 3 and 4 balls. |
| BugCharge | 0x08090E06 takes the IsRealOperation branch for five shots. The first follows the 41-tick wind-up and subsequent shots are 16 ticks apart (0x08090E46). |
| GunDelSol | 0x080B731C skips the held-A check for nonzero NaviStats +0x26. The durations at 0x080B7318 are 60, 90, 120 and 120 ticks. |
| VariableSword and NeoVariable | 0x080B6B5A and 0x080B762C read the operation state's swing index at +0x12 for nonzero NaviStats +0x26. Indices 5 and 3 respectively give the ordinary Sword (0x080B6BF0 and 0x080B76C4). |
| LaserMan SP and DS | 0x0808F6CC skips the direction check when the link flag is clear. Course 0 fires straight ahead. |
| DeltaRayEdge | 0x0808BBD8 selects phase 0x1C. At 0x0808BE3E GetOpTarget supplies the target. The first candidate is (x − side sign, y − 1). A null target or invalid panel fails. At 0x0808BDBA the call to 0x0808BEB0 accepts follow-ups automatically under IsRealOperation, up to three strikes subject to valid corners. |

## Description archives

The pointers at 0x0802165C and 0x08021660 select 0x0876937C for IDs
below 0x100 and 0x0876BC60 for IDs starting at 0x100. Index the relative
halfword offsets by the low byte. All 286 selectable chips and 30
Program Advances have the prologue FC 06 E7 02 F0 00 00. E8 separates
lines and E4 selects the next glyph page. The corresponding name
archives at 0x08765190 and 0x08765B18 omit the prologue.
