# A89J neutral program targets

Verified 2026-12-22 using controlled records in the R4-S01 battle.
This covers ordinary attacks during the three pairs, before Slot-In or Navi
actions. The experiment changes RAM after selection. It does not establish
deck legality, natural CPU loadouts, KO rules or animation timing in other states.

## Four target rules

Use the [R9 attempt and accuracy order](round9-action-effects.md) and
[R10 field adjustment](round10-stage.md). The programs below have neutral
element and catalog AP divisible by ten. Each hit removes AP from the
opposing Navi. Apply the following additional damage to the **selected**
opposing records, clamping each HP independently to zero.

| IDs | +8 word | Additional chip damage | Extra target draws |
|---|---|---|---|
| 1–3 | 0000 | None | 0 |
| 4–7 | 0010 | AP to the last positive HP in path order, if any | 0 |
| 16–19 | 0020 | AP to each of the three slots with positive HP | 0 |
| 23–25 | 0031 | AP to path index word % 3, including empty or dead positions | 1 on hit |

SP zero does not protect a record. A miss skips target selection. On field 5
the [hole check](round11-fields.md) blocks 23–25 before accuracy and target
draws. When all three defender slots are dead or empty, the Navi still takes
damage on a hit. A random target still consumes a draw. The +8 word alone
does not establish these rules for any other ID.

## Cannon family speed

Checked 2026-12-28 against both [regional catalogs](../regions.md). Read four
little-endian halfwords from `gChipData + 16 × ID` at base `0x082A1AE0` (A89J)
or `0x0822740C` (A89E). Both builds give the following base values.

| ID | Chip | HP (+0) | SP (+2) | AP (+4) | MB (+6) |
|---|---|---:|---:|---:|---:|
| 1 | Cannon | 60 | 150 | 60 | 10 |
| 2 | HiCannon | 90 | 140 | 80 | 20 |
| 3 | M-Cannon | 150 | 110 | 120 | 40 |

The catalog SP at +2 becomes the initial SP at +4 of the 12-byte battle
record. Under the [ordinary pair comparison](round8-live-initiative.md),
these three neutral chips compare current SP when paired against each other.
With both records eligible and base speeds unchanged, Cannon precedes
HiCannon and HiCannon precedes M-Cannon. This ordering follows from the
catalog and the verified comparison rule.

## Reproduction and controls

Use temporary copies and the [R9 probe procedure](round9-action-effects.md#reproduction).
Start with the default entry, seed E2EA. Pulse A for one frame at 2420 + 31k.
Restore absolute frame 2806 before each intervention. The record base is
0x0200B83C with stride 12. Replace all six halfwords with ID | accuracy << 8,
HP, SP, AP, effect word and zero, using the catalog at 0x082A1AE0 + 16 × ID.
Set both Navi records (-1 and 11) to the same tested Navi and set the two
defense bytes at 0x0200B818/19 from catalog byte 13. Use the first selected
record on the acting side (0 or 12). Set the opposing path (12/14/18 or
0/2/5) to the chosen control with SP zero. Other actor positions are unchanged.

Cross the following inputs for 19,600 one-frame checks. All matched on
Navi HP, six selected HP/SP pairs, field and resulting word at 2807.

- 14 IDs above, both actor sides, fields 0–6 at 0x0200B82D.
- Live words 0000, 0505, B957, 7CCD, 1534 at 0x020070F8.
- Five paths consisting of ID 19 with HP triples (300,300,300), (30,77,0),
  (0,0,0), (300,0,11), or three empty records.
- Mirrored Navi IDs 200, 239, 208, 210.

Separate controls on field 0 with the default Navis and live word 0000 set
every unselected program record in 0–10 and 12–21 to ID 19 at 300 HP. Both
sides attacking with 4, 7, 19, 23 or 68 left those records intact with either
three 300 HP targets or three destroyed targets. In particular 68 with all
targets destroyed dealt 60 to the Navi alone.

## Continuous checks

Restore frame 2419 instead, keep word B957, and install the six program
records with their catalog HP and SP. Set both Navis to 200 and both defense
bytes to 89. Do not intervene again. For field 0 and path IDs (1,7,19)
versus (1,7,23), the results are as follows.

| Frame | Actor record | Word after | Navi HP | Program HP changes |
|---|---|---|---|---|
| 2807 | 0 | 7CCD | 500/440 | none |
| 3138 | 12 | E33D | 440/440 | none |
| 3479 | 14 | E82D | 370/440 | 5 drops from 300 to 230 |
| 4037 | 2 | C54C | 370/370 | 18 drops from 40 to 0 |
| 4693 | 5 | FAA6 | 370/330 | 12 drops from 60 to 20 and 14 from 150 to 110 |

Record 18 loses eligibility before it can act. Two further controls use
the same procedure.

- Field 0 with (23,18,6) versus (24,2,17) visits 7CCD, 1534, C54C,
  FAA6, 22A9, 19BB. At 5649 HP is 320/340 and chip HP is
  (20,150,70) versus (50,60,60).
- Field 2 with (3,25,17) versus (16,6,1) visits CEB8, E533, 1534,
  E82D, 609E, 22A9. At 5276 HP is 430/360 and chip HP is
  (140,60,150) versus (100,70,40). IDs 25 and 1 missed.
