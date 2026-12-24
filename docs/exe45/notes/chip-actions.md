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
| Z-Saber | `0x080B7BAC` (action `0x70`) skips command input only when `NaviStats +0x26 == 2` (`0x080B7C04`), not for Controller 3 (`+0x26 == 3`). On the 3rd slash's hitbox frame (`[r7+0x12] == 2`, `[r7+0x10] == 12`, `0x080B7CB8`), `[r7+0x34]` is set to `1`. Over the next 12 frames (`0x080B7F3E`), holding A (`AIData +0x1C & 0x01`) while pressing Left and B (`AIData +0x1E` ORed across a 3-frame ring matching `0x22`) plays SFX `0x10B`, increments `[r7+0x30]` from 3 to 4, and fires the 4th-slash wave (`0x080A044E`, attack `0x58`). Releasing A sets `[r7+0x34] = 0xFF` and aborts the window. |
| LaserMan SP and DS | 0x0808F6CC skips the direction check when the link flag is clear. Course 0 fires straight ahead. |
| DeltaRayEdge | 0x0808BBD8 selects phase 0x1C. At 0x0808BE3E GetOpTarget supplies the target. The first candidate is (x − side sign, y − 1). A null target or invalid panel fails. At 0x0808BDBA the call to 0x0808BEB0 accepts follow-ups automatically under IsRealOperation, up to three strikes subject to valid corners. |

## Description archives

The pointers at 0x0802165C and 0x08021660 select 0x0876937C for IDs
below 0x100 and 0x0876BC60 for IDs starting at 0x100. Index the relative
halfword offsets by the low byte. All 286 selectable chips and 30
Program Advances have the prologue FC 06 E7 02 F0 00 00. E8 separates
lines and E4 selects the next glyph page. The corresponding name
archives at 0x08765190 and 0x08765B18 omit the prologue.

## Further action checks (BR4J, 2026-12-21)

* Magnum attack 0x50 at 0x0809EFEC loads the user's body through
  0x0800C318 at 0x0809F024 and hides the user at 0x0809F070. Unlike
  HolyDream, it never calls 0x0800C192. The sight uses +0x60 as a
  column counter at 0x0809F1FC. The user returns at 0x0809F1DC.
* Slasher has bit 7 of record byte +0x16 set. The controller goes
  directly to the hand read. The action tests for an intruder at
  0x080B69CA before consulting any key. Only its wait phase at
  0x080B69E4 tests bit 0 of AIData +0x1C and exits on release.
  [Controller 3 still updates that pad](controller3-battle.md).
* Final Gun arms [charge source 2](charge-glow.md) at 0x08027EBE.
  The mode preempts the shoulder stance pulse at 0x08024FF4.
  There is no additional red pulse in the body shader calls at
  0x08014694 through 0x080146AC.
* TimeBomb attack 0x4B plays 0xB0 at 0x0809E678, 0xE3 at 0x0809E7BC
  and 0x0809E7E0, 0xE4 at 0x0809E804, and 0xBC at 0x0809E868.
  The countdown intervals after the three cues are 60, 60 and 30
  ticks. Removal at 0x0809E8A2 plays 0x70 only with zero HP.
  Its dimming controller places via `0x080ADEBC` -> `0x080ADDA0` ->
  `0x080ADE6C`: finds the opponent's frontmost solid column, filters
  rows 3..1 with `0x0F880080` (side 0) / `0x0F8800A0` (side 1) at
  `0x080ADE64` (falling back to any solid enemy panel in that column),
  then checks `PanelWordAccept(x, y, 0x00010010, 0x0F800000)` at
  `0x080ADEFE` (spawning attack `0x4B` at `0x0809E8D4`, or effect row
  `2` puff at `0x080ADF1E` when occupied). `0x0809E720` re-checks
  `0x00010010` / `0x0F880080` once the rise animation completes.
* GigaCannon's body afterimage at 0x080B4FD0 uses the actual Navi
  and form via 0x0800C318. The arm uses the Navi index. The third
  afterimage at 0x080B5034 looks up only the form table 0x0801979C.
* The SuperSpread shooter at 0x080B6694 uses attachment row 0x1C
  (0C-2A, no lift), animation twice the Navi index, then one higher.
  0x080B66E2 passes the panel ahead to the wave. 0x0809C316 subtracts
  one side step before placing it, so it first appears at the user.

### Summon and projectile coordinates

| Object | Placement or animation |
|---|---|
| Roll | At 0x08085D68 she vanishes in animation 4. At 0x08085E80 she starts animation 10. The whip uses a separate attachment at 0x08085EB0 (row 7, 0C-0F, animation 0, steps during the freeze). At 0x08085F4E the body returns to animation 0. |
| BurnerMan | 0x08083638 spawns both pillars two columns forward and one row above and below. 0x0809C112 adds the signed 16.16 offsets at 0x0809C12C to x, +8.5 above and −8.5 below, independent of side. |
| ShadeMan | 0x0808018A centers the body. The crush at 0x0809B0EC subtracts 12 from y and 8 from x, independent of side. |
| HolyDream | 0x080A4686 adds 40 times the side sign to x. 0x080A4696 reads the 23 height bytes at 0x080A46D8. Every entry adds 20 to z, including Forte. |
