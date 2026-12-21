# EXEGP (A89J): round 4 blind sample (held-out deck)

## 1. The held-out deck

At the chip folder snapshot, swap deck slot 2 and slot 4 only.

| Field | Before | After |
|---|---:|---:|
| slot 2 value | 4 (entry 4, chip 31) | 1 (entry 1, chip 6) |
| slot 4 value | 1 (entry 1, chip 6) | 4 (entry 4, chip 31) |

Sample id R4-B01. The sample fails no other field.

## 2. The prediction (written before the run)

From notes/record-table-alignment.md the record copy is slot order: record 1 = slot 2
and record 3 = slot 4. After the swap record 1 has chip 6 (HP 90, SP 90, AP 60) and
record 3 has chip 31 (HP 130, SP 90, AP 90). The round-3 owner map gives record 1 ->
press 292 (x1) and record 3 -> press 309 (x1).

So the prediction is: the 17-event list is unchanged except the last two:
press 292 becomes 0,-60 (was 0,-90) and press 309 becomes 0,-90 (was 0,-60). All other
15 events, and all 7 turn-1 events, are unchanged.

## 3. The run

The natural route from the same chip folder snapshot after the swap gives:
first 15 same; (292, 0, -60); (309, 0, -90); total 17; end 320 / 0.

| Item | Value |
|---|---|
| events | 17 |
| hits vs the prediction | 17 / 17 |
| first divergence | none |

## 4. What this does not give

- A prediction of the chosen path: the path is a record-owner map, not a rule.
- A repeated random pick; the sample is one fixed input.
