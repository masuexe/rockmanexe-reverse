# A89J round 15 — Rust-ready opponent Slot-In rules

These fragments extend the [round-14 state machine](round14-state-machine.md)
and the [round-15 note](round15-slot-in.md).

```rust
// Opponent R/L records are records 21 (R) and 22 (L).
// A record is valid when its tag (first 16-bit word) is non-zero.
fn pick_slot_record(recs: &Records, gauge_opp: u8) -> Option<u8> {
    if gauge_opp >= 70 && recs.tag(21) != 0 {
        Some(21)
    } else if recs.tag(22) != 0 {
        Some(22)
    } else {
        None
    }
}

enum SlotOutcome { None, Short, Success }

// Do not change w when the check fails.  The next ordinary action draws from
// the same word (no double draw).
fn slot_check(recs: &Records, gauge_opp: u8, w: &mut u16) -> Option<(SlotOutcome, u8)> {
    if gauge_opp < 60 { return None; }
    let rec = pick_slot_record(recs, gauge_opp)?;
    let v1 = nxt(*w);
    if v1 % 100 >= 50 { return None; }
    let v2 = nxt(v1);
    let cut = SUB3_CUT[(gauge_opp / 5).min(20) as usize];
    *w = v2;
    let outcome = if v2 % 100 < cut { SlotOutcome::Success } else { SlotOutcome::Short };
    Some((outcome, rec))
}

// Call after every action, and after a selection (before the first action).
fn after_action_slot_check(state: &mut Battle) {
    if let Some((outcome, rec)) = slot_check(&state.recs, state.gauges.opponent, &mut state.word) {
        state.gauges.opponent = 0;
        match outcome {
            SlotOutcome::Success => {
                // stage 03000504..03000507; the chosen record acts next
                state.inserted_record = rec;
            }
            SlotOutcome::Short => {
                // stage 03000501 -> 03000502 -> 03000000.
                // If actions remain, the next ordinary action runs in this
                // turn.  After the tail pair, go to the turn end (restore and
                // the next selection).
            }
            SlotOutcome::None => {}
        }
    }
}

// The inserted action needs the chosen record HP > 0 and SP > 0.
// Entry itself needs only a non-zero tag.

// Chip 85 has no chip target: damage the opposing Navi only (2 draws).
```

## Open

- More post-selection Slot-In seeds to confirm the trigger timing.
- The exact state that writes stage+0x198 (0x20 vs 0x02) is not decoded.
