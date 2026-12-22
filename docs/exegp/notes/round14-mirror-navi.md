# A89J round 14 — the 200/200 mirror and other Navi actions

This note records the new mirror control route and the first other-element
Navi action probes.  The sample is [samples/round14/samples.json](../samples/round14/samples.json).

## 1. Inputs

At frame 2419 of the natural baseline (E2EA selection, field 0) install the
six program records from the catalog at 0x082A1AE0 + 16 * id.  A record is
`[id | accuracy<<8, HP, SP, AP, w6, 0]`.  Use ids 1, 7, 19 for records
0, 2, 5 and ids 1, 7, 23 for records 12, 14, 18.  Set records -1 and 11 to
the catalog entry of Navi 200 (tag 0x61C8, HP 500, SP 30, AP 50, w6 0x10).
Set 0x0200B818 and 0x0200B819 to 89.  Do not change a byte after this
installation.  This is a controlled record install, as in the main-branch
neutral-programs note; no deck edit can set the opponent slots.

The first five events reproduce the main-branch neutral note exactly:
2807 B957 -> 7CCD; 3138 E33D; 3479 E82D; 4037 C54C; 4693 FAA6 at HP 370/330
and gauge 25/25.

## 2. The complete captured route

The table is the 26 semantic events from 2419 to the post-battle state.
`acts` is from the record whose SP becomes 0; `sp` and `chp` are the
same fields as in the round-13 sample.

| frame | stage after | word | HP | gauge | sp | chip HP | draws |
|---:|---|---|---|---|---|---|---:|
| 2807 | 03000301 | B957->7CCD | 500/500->500/440 | 5/5 | 0:150->0 | - | 3 |
| 3138 | 03000301 | 7CCD->E33D | 500/440->440/440 | 10/10 | 12:150->0 | - | 2 |
| 3479 | 03000301 | E33D->E82D | 440/440->370/440 | 15/15 | 14:80->0 | 5:300->230 | 2 |
| 4037 | 03000301 | E82D->C54C | 370/440->370/370 | 20/20 | 2:80->0 | 18:40->0 | 1 |
| 4693 | 03000301 | C54C->FAA6 | 370/370->370/330 | 25/25 | 5:50->0 | 12:60->20;14:150->110 | 2 |
| 5432 | 03000301 | FAA6->8B44 | 370/330->320/330 | 30/30 | 11:30->0 | 5:230->180 | 4 |
| 5990 | 03000301 | 8B44->3A58 | 320/330->320/280 | 35/35 | -1:30->0 | 14:110->60 | 3 |
| 6579 | 02000000 | 3A58->9CE7 | 320/280->320/280 | 35/35 | restore SP | - | 1 |
| 6580 | 03000201 | 9CE7->DE81 | 320/280->320/280 | 35/35 | selection 2 | - | 8 |
| 6868 | 03000301 | DE81->691C | 320/280->290/280 | 40/40 | 13:180->0 | 7:130->100 | 1 |
| 7416 | 03000301 | 691C->F9F7 | 290/280->290/220 | 45/45 | 0:150->0 | - | 2 |
| 7757 | 03000301 | F9F7->1D5A | 290/220->230/220 | 50/50 | 16:150->0 | - | 2 |
| 8097 | 03000301 | 1D5A->A656 | 230/220->230/160 | 55/55 | 3:90->0 | 20:60->0 | 1 |
| 8754 | 03000301 | A656->F39D | 230/160->230/160 | 60/60 | 7:90->0 | - | 2 |
| 9183 | 03000301 | F39D->F72F | 230/160->180/160 | 65/65 | 11:30->0 | 7:100->50 | 4 |
| 9741 | 03000504 | F72F->D7D1 | 180/160->180/160 | 65/0 | Slot-In entry | - | 2 |
| 9894 | 03000301 | D7D1->C6A5 | 180/160->120/160 | 70/5 | 22:150->0 | - | 2 |
| 10236 | 03000301 | C6A5->9C56 | 120/160->120/110 | 75/10 | -1:30->0 | 16:60->10 | 3 |
| 10857 | 02000000 | 9C56->92D1 | 120/110->120/110 | 75/10 | restore SP | - | 1 |
| 10858 | 03000200 | 92D1->5FF2 | 120/110->120/110 | 75/10 | selection 3 | - | 8 |
| 11146 | 03000301 | 5FF2->3527 | 120/110->120/20 | 80/15 | 1:90->0 | - | 3 |
| 11663 | 03000301 | 3527->E50A | 120/20->60/20 | 85/20 | 12:150->0 | - | 2 |
| 12004 | 03000301 | E50A->163D | 60/20->10/20 | 90/25 | 15:100->0 | 6:40->0 | 1 |
| 12660 | 04000301 | 163D->E32D | 10/20->10/0 | 95/30 | 3:90->0 | 15:70->10 | 2 |
| 13396 | 04020609 | E32D->F535 | 10/0->10/0 | 95/30 | post battle | - | 3 |
| 13775 | 00000000 | F535->ED8D | 10/0->10/0 | 95/30 | post battle | - | 1 |

The battle-end transition is at 12660: stage 04000301, opponent HP 0,
player HP 10.  The stage then runs 04010301, 04010000, 04020603 ... 04020609,
04020000, 04030000, 04040000, 00000000.  The state-word sequence is in the
sample around these milestones; the detailed dialog text was not read.
The full 273-row stage scan is not committed as a raw dump.

## 3. Navi action matrix at 4693

At 4693 HP 370/330 and word FAA6.  Replace records -1 and 11 with the
catalog Navi id shown and their defense bytes with catalog byte 13, keep
HP.  The first two post-pair actions:

| player Navi | opponent Navi | first actor : damage | chip targets |
|---:|---:|---|---|
| 200 | 200 | 11:50; then -1:50 | 5:230->180, then 14:110->60 |
| 200 | 239 | 11:30 | none |
| 200 | 208 | 11:60 | none |
| 200 | 210 | 11:20 | all three: 0,2,5 each -20 |
| 200 | 209 | 11:60 | none |
| 200 | 211 | 11:80 | none |
| 208 | 200 | -1:60; then 11:50 | none; then 5:230->180 |
| 239 | 200 | -1:30; then 11:50 | none; then 5:230->180 |

The first actor follows the same element/SP comparison as the selected
pairs.  The damage equals the Navi catalog AP in these samples.  ID 210
hits all three selected records; the other tested IDs did not change chip
HP in their first action.  The action kind is fixed by the Navi id row:
200 is the charge-shot action (3 draws as record -1, 4 draws as record 11),
239 is the ordinary Normal Navi action (4 draws).  No per-use attack-kind
choice was observed.  The table is a controlled probe, not a general Navi
combat model.

## 4. Gaps

The whole route is captured from 2419 to the end, but no general simulator
covers every chip in its later turns.  The Navi matrix covers only the two
post-pair actions after 4693.  The special-attack selection condition is not
found; the measured kinds are fixed by id.  No winner text or reward screen
address is read.
