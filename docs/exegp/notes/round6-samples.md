# EXEGP (A89J): the round-6 machine-readable sample

`docs/exegp/samples/round6/samples.json` (schema `exegp-round6-sample-v1`, sample
R6-S01) extends the round-5 R5-S01 sample with the round-6 selection fields:

- top: rom_version, player, opponent, final_state
- turns: player_selected_slots, opponent_selected_slots, player_selected_records,
  opponent_selected_records, candidate_paths (the 8 paths), chosen_path,
  selection_state {generator_addr 0x020070F8, state_before/after, bits,
  player_bits, opponent_bits}, executed_records, action_queue/remaining_records/
  turn_end_reason (null)
- events: selection_origin (selected / slot_in / charge_shot), chip_hp_before/after
  (null), action_type (damage / recovery / charge_shot)

The three turn selection states:

| turn | state_before | bits | player | opponent | chosen | executed_records |
|---:|---|---|---|---|---|---|
| 1 | 0xE2EA | 0,0,0,0,0,1,1,1 | 0,0,0 | 0,0,1 | 1-3-6 | 0,12,2,14,5,11 |
| 2 | 0x19BB | 0,0,0,0,1,0,1,1,1 | 0,0,0 | 1,0,1 | 1-3-6 | 13,0,2,15,5,11,21 |
| 3 | 0xCF97 | 1,0,1,1,0,0,1 | 1,0,1 | 1,0,0 | 2-4-8 | 1,3 |

executed_records includes record 21 (slot in) in turn 2; the selected list does
not. See notes/round6-selection-rule.md, round6-record21-slotin.md.
