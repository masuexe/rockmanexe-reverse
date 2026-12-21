# EXEGP (A89J): the round-5 machine-readable sample

`docs/exegp/samples/round5/samples.json` (schema `exegp-round5-sample-v1`) holds
one sample, R5-S01: the round-4 baseline, augmented with the round-5 turn and
selection fields.

- top: sample_id, entry (natural), experiment_type (normal_game_input), player_navi,
  opponent_navi, player_deck, opponent_deck (null), initial_hp, initial_state,
  input_log, turns, events, final_hp, result, evidence, unknown_fields.
- turns[3]: turn_index, start_frame, end_frame, selected_slots, selected_records,
  candidate_slots (null), action_order, random_state_before/after (null).
- events[17]: event_index, frame, press, turn, actor, target, record, source_slot,
  chip_id, action_type (null), hp_before, hp_after, sp, ap, hit_result (null),
  damage, recovery, evidence.

The turn selection fields come from the pointer lists at 0x0200B96C (player) and
0x0200B984 (opponent) and the 3-byte slot arrays at 0x0200B953/0x0200B95B:

| turn | player slots | player records | opponent records |
|---:|---|---|---|
| 1 | 1,3,6 | 0,2,5 | 11,12,14,18 |
| 2 | 1,3,6 | 0,2,5 | 11,13,15,19 |
| 3 | 2,4,8 | 1,3,7 | 11,13,15,18 |

start_frame values: 2512, 6263, 11223; end_frame 6262, 11222, 12029 (frameCounter
after the press when 03000201 first appears). The event frame values use the same
frameCounter from a state loaded from snap_battle_natural (2419 after load).
Unknown fields are null and listed in unknown_fields. The chosen-free fields (sp,
ap) are from the record table for the record owners only; others are null.
