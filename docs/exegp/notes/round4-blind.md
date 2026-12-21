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

## 5. Follow-up comparison at frame resolution

Using disposable A89J and research save copies, repeat the natural entry
for both decks. Apply the swap in the chip folder for R4-B01 only. After
battle entry at absolute frame 2418 advance one warm-up frame, then press
A for one frame and release for 30 frames, 310 times. Read both HP words
after every frame. The following observations apply to this input schedule.

Both runs give the same [pre-selection words](round6-selection-rule.md#7-frame-checks)
at 0x020070F8 and the same two paths, including the empty opponent records.
The paths were read from 0x0200B953 and 0x0200B95B after each selection
and checked against the pointer lists at the ends of HP-changing cycles.

| Selection frame | Word before | Player | Opponent |
|---|---|---|---|
| 2266 absolute | 0xE2EA | 1-3-6 | 1-3-7 |
| +3825 | 0x8B44 | 1-3-6 | 2-4-8 |
| +8780 | 0xCF97 | 2-4-8 | 2-4-7 |

Both runs change HP at the same 17 frames relative to frame 2419.

    388 936 1494 1866 2176 2832 3136 4139 4687
    5245 5617 6175 6800 7136 8002 9068 9585

At +9068 the baseline has 320 / 60 HP and R4-B01 has 320 / 90 HP.
Both reach 320 / 0 at +9585. The two swapped chips have equal SP.
These measurements establish the timing for this pair of decks only.
