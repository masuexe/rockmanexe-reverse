# A89J round 28 — Roll and ProtoMan against Normal Navi

Verified on 2026-12-24 in Japanese A89J with mGBA, field 0 and empty
R/L. The examples below put Roll (201) or ProtoMan (203) on the left
and Normal Navi (239) on the right. The same openings also ran with
sides swapped. Seeds and RNG words are hexadecimal.

## Order and accuracy on empty grids

Normal Navi has 50 SP and acts before both Roll (20 SP) and ProtoMan
(40 SP). Its fourth draw gives a roll of `word % 99 + 1`. The cutoff
is 75 against Roll (100 + 70 − 95) and 77 against ProtoMan
(100 + 70 − 93). A hit takes 30 HP.

Against defense 75, Roll and ProtoMan have limits of 104 and 113.
Both skip the [accuracy draw](round9-action-effects.md). Roll takes
three draws. ProtoMan uses a fourth draw for targeting on an unblocked
hit, even on an empty grid. Draw counts here exclude victory.

Selection ends at 2496. Normal Navi acts at 2807. HP lists left then
right after the reply.

| Left | Seed | Roll by 239 | Word in → after 239 → after reply | Reply frame | HP |
|---|---|---|---|---|---|
| 201 | 001D | 75 | EB6B → F704 → FAE0 | 3138 | 400 / 450 |
| 201 | 008D | 76 | 16AE → DD7F → FF79 | 3230 | 400 / 450 |
| 203 | 0045 | 77 | 6003 → 9D4E → 8E82 | 3138 | 520 / 440 |
| 203 | 0084 | 78 | 4163 → F263 → 1398 | 3230 | 550 / 440 |

At 001D Roll drops to 370 and restores 30 on her reply. At 008D
she stays at 400. The identical final HP masks the different outcomes.

## Barrier and Muramasa

Put Muramasa (37) in left slot 1 and Barrier (145) in right slot 1.
Normal Navi arms the shield at 2807. At 3230 the sword takes two
draws and changes no HP in either run. The cutoff is 86 (100 + 61 − 75).

* **0218** gives 1537 (roll 86). The sword consumes the shield.
  Normal Navi misses at 3851 (FFF9, roll 91). At 4285 Roll takes
  the opponent to 450 (A045), or ProtoMan takes it to 440 (3DE5).
* **016B** gives 269F (roll 87). The sword misses. Normal Navi hits
  at 3665 (7F11, roll 58). Its shield absorbs the reply at 4006.
  Both replies take three draws to 4E63. Roll heals from 370 to 400,
  ProtoMan stays at 520 and the opponent remains at 500.

For a larger heal, leave Roll's grid empty. Put chip 3 in slot 1 and
145 in slot 3 on the right. At E2EA chip 3 hits at 2807, leaving Roll
at 280. Barrier activates at 3138 and Normal Navi hits at 3572. Roll
heals from 250 to 300 at 3882 (E82D → FAA6) while the shield blocks
her attack.

For expiry, give both ProtoMan and Normal Navi 145 in slots 1 and 2.
At 0047 Normal Navi misses at 3665 (F893, roll 78). Its shield blocks
ProtoMan at 4099 (CDA8). ProtoMan's remaining shield expires at 4719
(2CC8) before restoration at 4731 with zero draws. As in
[round 27](round27-navi-mirrors.md), shield use is inferred from
damage, draw counts and expiry events.

## ProtoMan targets after Normal Navi acts

Leave ProtoMan's grid empty. Give Normal Navi chip 7 in slots 1, 3
and 6. Both selected paths are 1/3/6. In the gap runs omit just the
indicated slot. The other chips spend their SP before either Navi acts.

| Slot | Full seed | Frame | ProtoMan word in → out | Gap seed | Frame | ProtoMan word in → out |
|---|---|---|---|---|---|---|
| 1 | 0081 | 4688 | E51E → C507 | 006D | 4161 | B168 → 53B5 |
| 3 | 006D | 4811 | EC3A → 6D66 | 0099 | 4161 | BA72 → C91C |
| 6 | 006F | 4811 | 5889 → 8C5D | 006F | 4285 | 8DE4 → EB88 |

Each reply costs four draws and reduces Normal Navi from 500 to 440.
The final word modulo three indexes the original path from zero.
A spent chip drops from 150 to 90. A gap leaves both remaining chips
intact with no redraw. The gap index is inferred from the word sequence.

## Reproduction

Use the image and disposable save in [round 22](round22-variable.md#1-reproduction)
with the [round 20 harness](round20-navis.md) in
`scripts/exegp_round20_navis.py`. Call `opening` with the seed, then
`install` both full `side` records at 2419. Leave unspecified slots
empty. Run `capture` with limit 55001 and pulse A at 2420 + 31k.
Frames count completed runFrame calls. Follow the word at 0x020070F8
and Navi HP at 0x0200B832 and 0x0200B8C2. Slot HP is at the Navi HP
address plus 12 times the slot number. No state edits follow installation.
