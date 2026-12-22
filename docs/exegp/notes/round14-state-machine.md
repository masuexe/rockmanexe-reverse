# A89J round 14 — Rust-ready battle fragments

These fragments extend the [round-13 state machine](round13-state-machine.md).
They contain only rules that this round measured.  The mirror-route predictor
`scripts/exegp_round14_mirror.py` is the executable form of the same rules.

## 1. Gauges and the Slot-In trigger

```rust
struct Gauges {
    player: u8,   // 0x0200B99A = stage + 0x18A
    opponent: u8, // 0x0200B99B = stage + 0x18B
}

fn after_action_gain(g: &mut Gauges) {
    g.player = g.player.saturating_add(5).min(99);
    g.opponent = g.opponent.saturating_add(5).min(99);
}

// A player L or R press needs player gauge > 4.  One frame is enough; a hold
// of 1, 2, 3, 5 or 10 frames gives the same result.
fn player_press_allowed(g: &Gauges) -> bool { g.player > 4 }

fn player_slot_entry(g: &mut Gauges) {
    g.player = 0;
    // stage goes 03000501 -> 03000502 -> 03000000.
    // No inserted record action in this branch.
}

// Automatic entry checks the OPPONENT gauge only.
fn opponent_auto_allowed(g: &Gauges) -> bool { g.opponent >= 60 }
```

The 12004 example has gauges [90, 25] (player, opponent).  The opponent gauge
25 is below 60, so no entry occurs.  An earlier note read the player gauge by
mistake.

## 2. The automatic Slot-In decision

```rust
// 21-byte table at 0x08150EBC, indexed by gauge // 5, for gauge 60..=109.
const SUB3_CUT: [u8; 21] = [
    0, 10, 20, 22, 25, 30, 38, 48, 59, 67, 73, 77, 81, 84, 88, 91, 93, 95,
    96, 97, 100,
];

enum SlotOutcome { None, Short, Success }

fn slot_check(g: &mut Gauges, w: &mut u16) -> SlotOutcome {
    if g.opponent < 60 { return SlotOutcome::None; }
    let v1 = nxt(*w);                       // 0x0802EDEB
    if v1 % 100 >= 50 { *w = v1; return SlotOutcome::None; }  // one draw
    let v2 = nxt(v1);                       // 0x08033C2B
    *w = v2;
    let cut = SUB3_CUT[(g.opponent / 5).min(20) as usize];  // read before reset
    g.opponent = 0;
    if v2 % 100 < cut { SlotOutcome::Success } else { SlotOutcome::Short }
}
```

- `None`: stage stays 03000301; the normal next action follows.
- `Short` (stage 03000501 -> 03000502): no inserted record action.  The
  turn goes to its settlement draw and the next selection.
- `Success` (stage 03000504 -> 03000505 -> 03000506 -> 03000507 -> 03000301):
  the inserted record acts next.

The cut point is gauge-dependent.  Gauge 60 gives 81.  Gauge 110 and above
turns erratic and is not modelled.  A frozen 228-case blind grid (gauges
60..105, twelve r2 values) matched every case.

## 3. The turn loop

```rust
fn run_turn(state: &mut Battle, slots_p: [u8; 3], slots_o: [u8; 3]) {
    for i in 0..3 {
        let pr = slots_p[i] - 1;
        let oo = slots_o[i] + 11;
        for _ in 0..2 {
            if !can_act(state, pr) && !can_act(state, oo) { break; }
            let (actor, tied) = pick_first(state, pr, oo);  // element, then SP,
                                                            // then adv(word,2)&1
            resolve(state, actor, tied);
            if state.ko() { return; }
            after_action_gain(&mut state.gauges);
            match slot_check(&mut state.gauges, &mut state.word) {
                SlotOutcome::Success => { resolve(state, state.slot_record, false); }
                SlotOutcome::Short => { break; }   // no record action
                SlotOutcome::None => {}
            }
        }
    }
    // Tail pair: record 11 (opponent) and record -1 (player).  Both SP 30 here,
    // so the same element/SP rule picks the first actor and that actor takes
    // the tie draw.
    for (actor, side) in tail_order(state) {
        resolve(state, actor, side_tied);
    }
    if state.field == 0 { state.word = nxt(state.word); }  // settlement draw
    restore_sp(state);
    state.word = select(state.word);   // 8 draws
}
```

## 4. Chip damage and targets (measured this round)

```rust
fn chip_damage(chip: u8, ap: u16, turn: u8) -> u16 {
    match chip {
        36 => ap * turn as u16,   // id 36 only; turn = 0x0200B81C
        38 => 70,                 // fixed; AP does not matter
        _  => ap,
    }
}

fn chip_target(chip: u8, path: [u8; 3]) -> Target {
    match chip {
        1..=3              => Target::NaviOnly,
        4..=8 | 85         => Target::LastPositive,
        16..=19            => Target::AllThree,
        23..=25 | 30..=31  => Target::ByWordMod3,   // one extra draw
        36 | 37            => Target::Index(2),     // one extra draw
        38                 => Target::Index(1),     // two extra draws
        _                  => Target::Unmodelled,
    }
}
```

Measured table for ids 36-38 at frame 2806 (probe):

| id | draws | Navi damage | chip target |
|---:|---:|---:|---|
| 36 | 3 | AP x turn | index 2 if HP > 0 |
| 37 | 3 | AP | index 2 if HP > 0 |
| 38 | 4 | 70 fixed | index 1 if HP > 0 |

Only id 36 scales with the turn.  Ids 37, 38 and every other tested id do
not.

## 5. Opponent Navi 200

The chip-200 action uses 3 + tie draws (4 when it acts first in a tie, 3
otherwise) for either side, 50 damage to the opposing Navi, and the last
positive chip target on the defender path.

## 6. Battle end

```rust
// One extra draw when an action brings a Navi to 0 (call site 0x0802C4AD).
fn on_ko(word: &mut u16) { *word = nxt(*word); }
```

The mirror route reaches stage 04000301 in the same frame as the KO (12660,
opponent HP 20 -> 0, word 163D -> E32D).  The next frame is 04010301.  The
end state words are 04010000, 04020603, 04020605, 04020606, 04020607,
04020608, 04020609, 04020000, 04030000, 04040000 and 00000000 at 13522.
Two later word changes still draw random numbers: 13396 (3 draws) and 13775
(1 draw).

A field-phase hit that brings both Navis to 0 does not end the battle in that
frame.  The end check runs at the next action loop (frame 7085 in the probe),
and the both-zero case takes a defeat-like tail (0402060b ...), not the winner
tail (04020603 ...).  Setting every selected program HP to 0 does not end the
battle.
