# A89J round 13 — Rust-ready state transition pseudocode

This page is the short form for the Rust model.  The executable reference is
`scripts/exegp_round13_check.py`.  The scope is the round-13 covered route:
setter 188 or 184, blade 31, start word E2EA, standard frame-2419 state and the
measured selected records.  The covered chip ids are 4, 5, 30, 31, 68, 119,
184, 188, 200 and 239.  Do not use this as a general battle engine.

```rust
#[derive(Clone, Copy)]
struct Record { tag: u16, hp: u16, sp: u16, ap: u16, w6: u16, w8: u16 }

#[derive(Clone)]
struct Battle {
    word: u16,             // 0x020070F8
    field: u8,             // 0x0200B82D
    rec: [Record; 23],     // index i+1 is record i for i in -1..=21
    slot_p: [u8; 3],       // 0x0200B953
    slot_o: [u8; 3],       // 0x0200B95B
    initial_sp: [u16; 23], // snapshot at frame 2419, same index
}

fn rec<'a>(b: &'a Battle, i: i8) -> &'a Record { &b.rec[(i + 1) as usize] }
fn rec_mut<'a>(b: &'a mut Battle, i: i8) -> &'a mut Record { &mut b.rec[(i + 1) as usize] }
fn elem(r: &Record) -> u8 { ((r.w6 >> 12) & 0xF) as u8 }
fn navi_hp(b: &Battle, side: u8) -> u16 { rec(b, if side == 0 { -1 } else { 11 }).hp }

fn nxt(x: u16) -> u16 {
    let t = (x as u32).wrapping_add(0x8D94).wrapping_mul(5);
    (((t & 0xFF) << 8) | ((t >> 8) & 0xFF)) as u16
}
fn adv(mut x: u16, n: u32) -> u16 { for _ in 0..n { x = nxt(x); } x }

// R6 selection formula.  base is -1 for the player and 11 for opponent nodes.
fn choose_path(seed: &mut u16, mut base: i8) -> [i8; 3] {
    let mut out = [0; 3];
    for (j, step) in [1i8, 2, 3].iter().enumerate() {
        *seed = nxt(*seed);
        base += *step + (*seed & 1) as i8;
        out[j] = base;
    }
    out
}

fn selection(b: &mut Battle) {
    let mut seed = b.word;
    let p = choose_path(&mut seed, -1);   // record ids: E2EA -> 0,2,5
    let o = choose_path(&mut seed, 11);   // record ids: E2EA -> 12,14,18
    b.word = adv(seed, 2);                // E2EA -> B957
    b.slot_p = [p[0] as u8 + 1, p[1] as u8 + 1, p[2] as u8 + 1];
    b.slot_o = [o[0] as u8 - 11, o[1] as u8 - 11, o[2] as u8 - 11];
}

fn defender_path(b: &Battle, attacker_side: u8) -> [i8; 3] {
    if attacker_side == 0 {
        [b.slot_o[0] as i8 + 11, b.slot_o[1] as i8 + 11, b.slot_o[2] as i8 + 11]
    } else {
        [b.slot_p[0] as i8 - 1, b.slot_p[1] as i8 - 1, b.slot_p[2] as i8 - 1]
    }
}

// Return (draws, word_after, damage, target_record).  Call for one eligible actor.
// "tied" is true only for the first actor of an equal-SP pair; that actor adds one
// draw at 0x08029639.  The tie winner is adv(live, 2) & 1: 0 player, 1 opponent.
fn act(b: &mut Battle, actor: i8, side: u8, tied: bool) -> Event {
    let r = *rec(b, actor);
    let chip = (r.tag & 0xFF) as u16;
    let before = *b;
    rec_mut(b, actor).sp = 0;
    let mut draws = 1 + tied as u32;
    let (dmg, target): (u16, Option<i8>);

    match chip {
        184..=190 => {
            b.word = adv(b.word, draws);
            b.field = match chip { 184=>1,185=>2,186=>3,187=>4,188=>6,189=>5,_=>0 };
            dmg = 0; target = None;
        }
        119 => {
            b.word = adv(b.word, draws);
            let nr = if side == 0 { -1 } else { 11 };
            rec_mut(b, nr).hp = (rec(b, nr).hp + 50).min(500);
            dmg = 0; target = None;
        }
        239 => { // opponent ordinary Navi action
            draws = 4; b.word = adv(b.word, 4);
            let roll = b.word % 99 + 1;
            dmg = if roll <= 81 { 30 } else { 0 };
            if dmg != 0 { rec_mut(b, if side == 0 { 11 } else { -1 }).hp -= dmg; }
            target = None;
        }
        200 => { // player Charge Shot
            draws = 3; b.word = adv(b.word, 3);
            dmg = r.ap;
            rec_mut(b, 11).hp = rec(b, 11).hp.saturating_sub(dmg);
            let path = defender_path(b, side);
            target = path.iter().rev().copied().find(|&id| rec(b, id).hp > 0);
            if let Some(id) = target { rec_mut(b, id).hp = rec(b, id).hp.saturating_sub(dmg); }
        }
        _ => { // program attacks 4, 5, 30, 31, 68
            let accuracy = (r.tag >> 8) as u16;
            let stage = if b.field < 5 { b.field } else { 0 };
            let defense = if side == 0 { 75 } else { 89 };
            let e = elem(&r);
            let source = 0u8; let defender = 0u8; // both Navi elements are neutral on this route
            b.word = adv(b.word, draws);
            let mut limit = 100 + accuracy as i32 - defense as i32;
            if stage == 2 { limit -= 15; }
            let mut hit = true;
            if limit < 100 {
                b.word = nxt(b.word); draws += 1;
                hit = (b.word % 99 + 1) as i32 <= limit;
            }
            if hit {
                let same = e != 0 && e == source;
                let stage_bonus = e == 4 && (stage == 2 || stage == 4);
                let weak = (e == 2 && defender == 1) || (e == 4 && defender == 2);
                let scale = 10 + 6 * (same as u16 + stage_bonus as u16 + weak as u16);
                dmg = ((r.ap / 10) * scale + 9) / 10 * 10;
                rec_mut(b, if side == 0 { 11 } else { -1 }).hp =
                    rec(b, if side == 0 { 11 } else { -1 }).hp.saturating_sub(dmg);
                let path = defender_path(b, side);
                let idx: Option<usize> = if chip == 30 || chip == 31 {
                    b.word = nxt(b.word); draws += 1;
                    Some((b.word % 3) as usize)
                } else {
                    [(2usize), 1, 0].into_iter().find(|&j| rec(b, path[j]).hp > 0)
                };
                if let Some(j) = idx {
                    let id = path[j];
                    if rec(b, id).hp > 0 {
                        rec_mut(b, id).hp = rec(b, id).hp.saturating_sub(dmg);
                    }
                    target = Some(id);
                } else { target = None; }
            } else { dmg = 0; target = None; }
        }
    }
    Event { actor, chip, draws, word_before: before.word, word_after: b.word,
            field_before: before.field, field_after: b.field,
            navi_before: [navi_hp(&before,0), navi_hp(&before,1)],
            navi_after: [navi_hp(b,0), navi_hp(b,1)],
            damage: dmg, target, sp_after: /* dirty-word delta, see checker */,
            chip_hp_after: /* non-Navi record delta, see checker */ }
}
```

The pair loop is:

```rust
for i in 0..3 {
    let pr = b.slot_p[i] as i8 - 1;
    let or = b.slot_o[i] as i8 + 11;
    for _ in 0..2 {
        let pe = rec(&b, pr).hp > 0 && rec(&b, pr).sp > 0;
        let oe = rec(&b, or).hp > 0 && rec(&b, or).sp > 0;
        if !pe && !oe { break; }
        let (side, tied) = if pe && !oe { (0, false) }
            else if oe && !pe { (1, false) }
            else { element_compare(/* R8 rules, including the tie draw */) };
        act(&mut b, if side == 0 { pr } else { or }, side, tied);
    }
}
// Tail order on this route: record 11 if eligible, then record -1 if eligible.
for (actor, side) in [(11, 1), (-1, 0)] {
    if rec(&b, actor).hp > 0 && rec(&b, actor).sp > 0 { act(&mut b, actor, side, false); }
}
```

The settlement, SP restore and the next call of `selection` follow.

```rust
match b.field {
    6 => { // gApplyFieldPhase: 1 draw, then both Navi and six selected records lose 20
        b.word = nxt(b.word);
        for side in 0..2 { /* navi hp -= 20, clamp at 0 */ }
        for i in 0..3 { for id in [slot_p[i]-1, slot_o[i]+11] { rec_mut(id).hp -= 20; } }
    }
    1 => { // lava: 1 draw, 50 to non-fire Navi; no program HP change
        b.word = nxt(b.word);
        for side in 0..2 { if navi_element != 1 { navi hp -= 50; } }
    }
    _ => { /* not modelled: field 0 consumes its one settlement draw at the turn-end update in the baseline sample */ }
}
// Restore only the SP fields of the current selection plus records -1 and 11.
for i in 0..3 { rec_mut(slot_p[i]-1).sp = initial_sp[slot_p[i]]; rec_mut(slot_o[i]+11).sp = initial_sp[...]; }
for id in [-1, 11] { rec_mut(id).sp = initial_sp[id]; }
// No draw on this restore frame in field-6 or field-1 routes.
selection(&mut b);   // 8 draws; only here the slot arrays change
```

The exact measured word sequence for the primary route is: E2EA --select 8-->
B957 --1,1,3,1,1,4,3,1--> 387C --select 8--> 2F8F --3,1,4,3,1--> F585
--select 8--> 1DA5.  The next selection path is computed from F585, not read
from the observation.  The first turn-3 action at 10123 is in the scope of
the exploratory capture only; frame 10640 is the first unmodelled branch.
