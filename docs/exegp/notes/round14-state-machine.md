# A89J round 14 — Rust-ready Slot-In and mirror additions

These fragments extend the [round-13 state machine](round13-state-machine.md).
They contain only the round-14 verified parts.

```rust
struct Round14 {
    gauge_player: u8,   // 0x0200B99A = stage + 0x18A
    gauge_opp: u8,      // 0x0200B99B = stage + 0x18B
    // stage +2 and +3 carry the Slot-In state word (03000501..03000507)
}

fn after_action_gain(g: &mut Round14) {
    g.gauge_player = g.gauge_player.saturating_add(5);
    g.gauge_opp = g.gauge_opp.saturating_add(5);
}

fn player_press_allowed(g: &Round14) -> bool { g.gauge_player > 4 }
fn opponent_auto_allowed(g: &Round14) -> bool { g.gauge_opp >= 60 }

// A player L or R one-frame press, after the gauge check:
fn player_slot_entry(g: &mut Round14) {
    g.gauge_player = 0;          // observed; not a subtraction
    // stage goes 03000501 -> 03000502 -> 03000000; no new record action
    // in this observed branch.  L and R both do this.
}

// Opponent automatic entry at the measured 10640 example.  WORD is the
// live 0x020070F8 word.  The two draws are at 0x0802EDEB and 0x08033C2B.
fn opponent_slot_entry(g: &mut Round14, w: &mut u16) {
    if g.gauge_opp < 60 { return; }
    let v1 = nxt(*w);                 // 0x0802EDEB
    let v2 = nxt(v1);                 // 0x08033C2B
    *w = v2;
    g.gauge_opp = 0;
    // Observed word classes at 10639 (do not generalize):
    //   1D58, BEEF -> stage 03000501 -> 03000502 (sub3=1, no inserted action)
    //   F585,92D1,1234,7777,1111 -> 03000504 ... success chain
    //   0000,FAA6,AF37,D7D1,FFFF -> no entry (one draw only)
    // The exact predicate is OPEN.  Match the measured table only.
}

// A successful slot-in after the tail (baseline turn 2 record 21, 184 turn 2
// record 22): an extra action, not a replacement.
//   baseline 10242: 03000504, 2 draws, opp gauge 70->0
//              10421: record 21, chip 16, 1 draw, SP 40->0,
//                     damage 10 to player Navi and each selected player record
//   184       9090: 03000504, 2 draws, opp gauge 60->0
//              9243: record 22, chip 1, 2 draws, SP 150->0, damage 60 to player Navi
```

The battle-end sequence (mirror route) is stage 04000301 at 12660, then
04010301, 04010000, 04020603, 04020605, 04020606, 04020607, 04020608,
04020609, 04020000, 04030000, 04040000, 00000000 at 13522.  The only HP
change is the KO at 12660: opponent HP 20 -> 0.  No extra random draw is
seen after 12660 except the word changes at 13396 (3 draws), 13775 (1 draw);
these are post-battle state updates.
