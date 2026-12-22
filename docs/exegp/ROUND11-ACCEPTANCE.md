# EXEGP (A89J) round 11 — field actions

See [field programs and the hole gate](notes/round11-fields.md) and the
[observed events](samples/round11/samples.json). R6–R10 are unchanged.

| Batch | Player actions | Opponent actions | First deviation |
|---|---:|---:|---|
| 555 single attempts | 278/278 | 277/277 | none |
| 28 deck entries | 84/84 | 32/32 | none |
| 6 two-setter trials | 18/18 | 9/9 | none |

No early stops. The checked fields are actor record, draw count, resulting
word, both Navi HP values, field value and changed chip (record, before,
after, or no change). The comparison uses the full sequence. Measured
absolute frames accompany continuous samples, outside the prediction.

## Reproduction

Use a disposable A89J and the [R9 route](notes/round9-action-effects.md).
Restore the opening state independently for each input. Events follow
the R9 format with the field byte inserted just before the chip change.

1. **single**. At 2806 install the indicated catalog entries into records
   0 and 12. A zero input means disable the existing chip by clearing SP.
   Set all six selected positions to 400 HP, both Navis to 370, then set
   the field and live word. Advance one frame. The 372 blocked trials
   cover all 31 IDs on the left, right and tied against themselves at
   four words each. The 147 field changes cover seven setters, seven
   starting values and three comparisons (left, right, two setters tied).
   There are 36 additional controls with 4, 68 and 119 on fields 5 and 6.
2. **routes**. At folder frame 1484 change the first inventory ID at
   0x02007480 to 184–190. Exchange the slot map bytes at 0x0200746E
   plus slot 3 and slot 8 (chip 30) or 2 (chip 31). Press B, A, A
   for one frame each with 30 released frames after each. Set the
   pre-selection word to 42D6 or 0293 at frame 2265. Run to 2419.
   Confirm the paths [setter, blade, 68] and [4, 119, empty]. Pulse A
   every 31 frames starting at 2420. No field or battle-record override
   is used after deck setup. This tests normal battle entry with controlled
   inventory and selection inputs. It does not test acquiring the chips.
3. **overwrite**. Restore the standard 2419 snapshot. Set 0 to chip
   189, 12 to 190, 185 or 188 and 2 to 31. Set the live word to B957
   or 0000 to exercise both tie winners. Use the same A schedule.
   Record until the selected positions run out of positive HP and SP.

## Offline check

Run `python3 -B scripts/exegp_round11_check.py --tamper-test`. The
checker regenerates inputs and forecasts without reading observations
into the predictor. It also rejects six mutations. Each ordered batch
was saved and hashed before its emulator trials. SHA-256 uses sorted
keys and compact JSON.

- Single and deck-entry arrays together, `de6d295ca2ef604f4aaa2ea0dbae60eca26dc2e9221124b895953b309a9cd9c4`.
- Separate overwrite array, `f26a2d07057e3d7fe1e038727bd41cf58129be0a7cd98df5a7a78b45c21c7e11`.
