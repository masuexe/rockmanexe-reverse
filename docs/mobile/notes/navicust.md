# Mobile program slots and battle modifiers

Checked 2027-01-02 against PoN JP 1.00.00 and LoN JP 1.00.01. Both archives match the JP symbol maps. Offsets below are decimal JVM bytecode offsets, with PoN first in each pair. Program IDs start at zero.

## Slot allocation

- CpCanvas.SetUp at 1497 / 1297 opens entries 18 and 19. The first is an uncompressed array of four-byte records, 29 / 31 records. Skill.<init> at 20–53 takes param from bytes 0–1 in big-endian order and you (slot cost) from byte 3, unsigned. Names and descriptions use the [text tables](../formats-and-protocol.md). Entry 13 is raw, with the last blank 30-byte line omitted on PoN.
- CpCanvas.init at 408 / 374 initializes Edit.max_slot to 3. GetItem at 665 / 647 adds 3 for item type 7 and caps it at 12.
- Edit.Set at 0–186 / 0–141 rejects an overflow before writing. Each occurrence occupies a consecutive run of you cells in Edit.set, appends one entry to Edit.set2, increases set_cnt and now_slot, and consumes an inventory copy. The high byte of each occupied cell identifies the allocation. PoN resolves a set2 inventory index via the low byte of skill_list. Bits 8–15 hold its element and 16–23 its remaining copies. LoN uses the program ID directly and decrements skill_list[id].
- PoN Edit.ZokuCh weights elements 1–4 by occupied cells. The unique largest total wins. Opposite pairs or a four-way tie yield neutral. For adjacent tied winners choose the next in cyclic order (4 and 1 yield 1). For three winners choose the predecessor of the missing element. The resulting Edit.r_zoku feeds Rock.init at 194 and BattleMain at 4519, where charged shot IDs in order are 1, 209, 210, 211, 212.

## Recalculation

CpCanvas.SkillRun resets attack and charge to 1, Mega capacity to 5 and Giga capacity to 1 at 58. Mode 2 uses the incoming base HP. Other modes remove old HP bonuses and reverse the badge penalty before resetting. Mode 0 skips applying the new programs. The remaining modes count each set2 entry in skill_kouka and apply the following effects before rechecking folders with Folder.FolCh.

| Effect | PoN | LoN |
| --- | --- | --- |
| Custom +1 and +2 | 0, 1 | 0, 1 |
| Mega +1 and +2, Giga +1 | 2, 3, 4 | 2, 3, 4 |
| SuperArmor, initial barrier, AirShoes | 5, 6, 7 | 5, 6, 7 |
| FloatShoes | — | 8 |
| UnderShirt | 8 | 9 |
| BodyPack | 9 | 10 |
| Attack +1, Charge +1 | 16, 17 | 19, 20 |
| Attack MAX, Charge MAX | 18, 19 | 21, 22 |
| BusterPack | 20 | 23 |
| Saito badge | 22 | 18 |
| HP additions | 23–28 | 25–30 |

- Badge at 144 / 136 halves base HP using integer division, adds one Custom and one Mega, grants the initial barrier and BodyPack, and adds one Arm Time on LoN. HP additions are applied **after** the division at 352 / 361 using the count times param.
- BodyPack enables SuperArmor, AirShoes and UnderShirt, plus FloatShoes on LoN. BusterPack grants three attack and three charge levels once. The +1 programs stack. MAX and the final clamp both use level 5.
- BtSet at 1619 / 1387 computes the initial hand from 5 plus the Custom bonuses and caps it at 10 / 8. BattleMain at 4311 / 4243 computes the charge threshold as 42 minus five times the charge level. LoN adds 0, 5, 0, 5, 20, 10 or 10 according to form.
- Rock.init at 204 / 184 starts attack 113 / 270 for the initial barrier and sets movement flags. Rock.Hit at 146 / 174 allows UnderShirt to leave 1 HP only if HP before this hit exceeded 1. See [PoN hit checks](pon-player-updates.md).
- PoN BtSet at 78 sets sec_cha from program 15. LoN BattleMain at 2089 applies program 11 when leaving battle, recovering one tenth of max HP up to max HP. LoN program 24 extends [Trance](../pon-vs-lon-bytecode.md).

## Contact and first Custom Screen

- Rock.Hit at 69–108 / 103–142 deducts the incoming hit from the barrier and ends that hit without carrying excess damage over to HP. The initial attack uses pattern 69 / 92. Attack.HitExp at 368 / 378 copies parameter 11 (10 for these patterns) into Rock.bari. SuperArmor skips the hurt action while preserving the 30-update grace period on a flinching hit.
- Rock.Check at 55 in both games bypasses the hole check with AirShoes. It does not change panel ownership.
- PoN BattleTip at 3542–3656 consumes sec_cha on an empty ADD and redraws without starting the battle. Closing the initial selection clears it at 3815.
