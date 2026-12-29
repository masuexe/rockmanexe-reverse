# PoN folders, selection and contact shapes

These observations concern the local JP and English PoN applications. Player slots and network victory rules in a separate simulator are outside the scope of the source game.

## Folder and draw order

- `CpCanvas.TipSet` reads entry 21 as 510 pairs of internal Tip ID and code. The first two are buster IDs 0 and 1 with code 100. Exclude these and the trailing zero pair for 507 folder combinations, IDs 2–180. Codes 1–26 are letters and 100 is the wildcard.
- `Tip.init` uses 212 fixed 16-byte name fields in entry 22 (NUL-terminated when shorter, Windows-31J) and 213 eight-byte rows in entry 23. In the first 181 stat rows the two languages differ only at byte 1, the sort key. Entries 21, 24, 25, 26 and 36 matched across these samples.
- `Folder.FolCh` checks 30 slots. IDs 2–124 allow four of the same ID across all codes. IDs 125–176 are Mega and 177–180 Giga, one per ID. The base totals are five Mega and one Giga. The regular chip memory check uses the player's capacity, initially 4.
- `Folder.RandSet` takes the regular slot first. Draw a Java Random integer, shift right one bit unsigned and take the remainder modulo 30. Repeat on a used slot. Calling nextInt with a bound instead changes the mapping. A JVM probe with seed 721 and zero-based regular slot 3 produced [3, 13, 27, 26, 22] in both versions. Replacing hand slots 0 and 2 yielded [14, 13, 11, 26, 22].

## Custom Screen

`CasOk`, `CasCh` and `TipIn` allow up to five chips in selection order. All IDs may be equal regardless of code, or all non-wildcard codes must agree. A mixed-code run of a single ID cannot be extended with a different ID. The normal Custom gauge advances by one toward 128 per battle update in `BattleMain`.

`PASet` uses the 34 eight-byte recipes in entry 20. `PACh` checks a contiguous sequence of three or four selections. `PaNo` permits one wildcard substitution for a required code. Code zero imposes no code requirement.

## Attack shapes

For the [shot contact](pon-shot-contacts.md) path, `Attack.HitCheck` mode 0 traverses the attack row. Zero length goes to the edge. Sword variants can limit this to one or two cells. Mode 1 uses `HitSet4` for three rows starting one above the user in the next column. Mode 3 covers the next two columns across those rows. Effects 11–15 have three steps and retain the hit mask across four eligible updates including the terminator. A JVM probe using the attack and target handlers for IDs 39, 40, 41 and 187 verified the different reaches. ID 39 still hit a target entering on the fourth eligible update. Recovery IDs 92–99 pass through `HitExp` mode 26 with maximum HP clamping.
