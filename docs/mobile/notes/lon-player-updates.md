# LoN JP 1.00.01 player, Custom Screen and placed objects

Checked the Japanese classes with `javap -private -c` and the corresponding ScratchPad tables. Numbers below are JVM offsets within each method. The timings assume no skills, time stop or boss-specific rules. See also the [battle tables](lon-battle-tables.md), [Trance timeline](../pon-vs-lon-bytecode.md) and [save layout](../formats-and-protocol.md).

## Grounded player

- `CpCanvas.exe` uses integer 1000 / 16 (62 ms). In `BattleMain`, direction input at 3686–3861 precedes `Rock.Move` at 4816, hit passes at 5071 and 5139, draw at 5239 and gauge updates at 5607–5670. The ordinary gauge gains one unit per active update and caps at 128.
- `Rock.Move` and `Check` perform the departure and landing checks on consecutive updates. Leaving a cracked panel uses `NoChara(flo)`. Normal ice sliding is disabled for Aqua.
- Entry 41 motions 0/1/2 are idle, buster and hurt, each one tick. Idle has no loop bit. Draw returns it to tick zero. A nonlethal normal flinch on update zero returns to idle at 17, accepts new movement at 18 and loses invulnerability at 30.
- `BattleMain` 4243–4580 tests the held counter against a strict threshold of 42 minus five times charge level, plus the form offset. With charge level one, the first charged counts in normal/Flame/Aqua/Thunder/Tomahawk/Blues/Search order are 38, 43, 38, 43, 58, 48 and 48.
- `Attack.Set` 175–305 multiplies tips 0 and 1 by attack level plus buster boosts, including one more level for Flame. Charged tips 263–268 add the boosted level times 20/10/20/20/20/2 respectively to base power, plus any pending power bonus.

## Folders and Trance

- In Save(0), word zero begins at payload offset 400. `CpCanvas.Save` 220–282 packs four 30-slot folders into words 30–89. Each word holds two indices into entry 21, even slot in the low 16 bits. `Load` 2368–2443 reads the first three folders' regular slot indices from words 511–513 and their enable bits from word 514 (least significant first).
- `Folder.RandSet` 0–165 fills empty positions. The one-time regular chip uses its original folder index. Other draws use an unsigned right shift of a Java random int by one, modulo 30, retrying used indices.
- `Rock.SetArm` 35–91 changes the **hand size** for Flame by one (cap eight) and gives Search three shuffles. Normal and Trance selections both check a five-slot cap at Custom offsets 5090 and 5233. The sacrifice occupies the first slot. Its element has to be available in `trans_zan`, and `TipIn` clears that flag. Search returns unselected positions to the draw pool and retains the selection (5350–5453).
- `Rock.TipNext` 126–277 adds 40/20/20/10/40/30 for matching elements and 10 for neutral chips in Blues. Aqua restores 5 percent of maximum HP on a water chip whose type is not 2.
- `CpCanvas.PalSet(0, zoku)` reads entry 4. A directory of 91 big-endian byte lengths precedes RGB triples. The first seven palettes have 16 colors apiece and apply to sheet zero. Keep the sheet's transparent index.

## StoneCube

Tip 120 references attack 72 and pattern 64. `Attack.SetOki` 17–278 checks positive panel type, current occupancy and reserved occupancy. Each side has two slots and uses the replacement pointer when full. `Okimono.Set` 42–89 decodes kind 1 as 200 HP, motion 93 and an initial drop counter of 1500. `Move` 8–30 decrements this counter and calls Off when it reaches one. Do not infer other object lifetimes from this example.
