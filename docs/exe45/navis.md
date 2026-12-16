# EXE4.5 (BR4J): the navis and their commands

Generated from the EXE4.5 ROM by `scripts/exe45_navis.py`. Do not edit by hand. The command names are
docs/exe4/navis.md's for the same action numbers; the navis' are the ROM's own strings.

## 1. The 23 navis

A navi is a number, NaviStats +0x23, 0 to 22. Each table below has one entry a navi, in that order.
The names are a list inside the dialogue text; no word in the ROM points at it, and its reader was not found.
That the list is the roster is by what it agrees with: navis 1 to 12 are docs/exe4/navis.md's twelve, in its
order; navis 13 and 14 are named XXXX and have no sprite, as the two that ROM left out; and every table of
navis here ends at 22. Navis 15 to 22 are known by their place in the list alone.

| Navi | Name | Sprite (category-index) | Command wait, kinds 0 / 1 / 2 | Pause after a command | Sounds |
|---|---|---|---|---|---|
| 0 | ロックマン | 00-00 | 3 / 3 / 3 | 12 | 0x38, 0x08 |
| 1 | ロール | 08-01 | 3 / 3 / 3 | 5 | 0x3C, 0x74 |
| 2 | ガッツマン | 08-02 | 3 / 3 / 3 | 30 | 0x40, 0x78 |
| 3 | ウインドマン | 08-03 | 3 / 3 / 3 | 10 | 0x44, 0x7C |
| 4 | サーチマン | 08-04 | 3 / 3 / 3 | 5 | 0x48, 0x80 |
| 5 | ファイアマン | 08-05 | 3 / 3 / 5 | 15 | 0x4C, 0x84 |
| 6 | サンダーマン | 08-06 | 3 / 3 / 3 | 20 | 0x50, 0x88 |
| 7 | ブルース | 08-07 | 3 / 3 / 3 | 3 | 0x54, 0x8C |
| 8 | ナンバーマン | 08-08 | 3 / 3 / 3 | 20 | 0x58, 0x90 |
| 9 | メタルマン | 08-09 | 3 / 3 / 3 | 30 | 0x5C, 0x94 |
| 10 | ジャンクマン | 08-0A | 3 / 3 / 3 | 30 | 0x60, 0x98 |
| 11 | アクアマン | 08-0B | 3 / 3 / 3 | 10 | 0x64, 0x9C |
| 12 | ウッドマン | 08-0C | 3 / 3 / 3 | 40 | 0x68, 0xA0 |
| 13 | XXXX | 00-00 | 3 / 3 / 3 | 40 | 0x6C, 0x08 |
| 14 | XXXX | 00-00 | 3 / 3 / 3 | 40 | 0x70, 0x08 |
| 15 | スターマン | 08-1A | 3 / 3 / 3 | 4 | 0xA4, 0xC4 |
| 16 | シャドーマン | 08-1B | 3 / 3 / 3 | 8 | 0xA8, 0xC8 |
| 17 | ナイトマン | 08-1C | 3 / 3 / 3 | 30 | 0xAC, 0xCC |
| 18 | ナパームマン | 08-1D | 3 / 3 / 3 | 16 | 0xB0, 0xD0 |
| 19 | アイスマン | 08-1E | 3 / 3 / 3 | 4 | 0xB4, 0xD4 |
| 20 | エレキマン | 08-1F | 3 / 3 / 3 | 16 | 0xB8, 0xD8 |
| 21 | プラントマン | 08-20 | 3 / 3 / 3 | 16 | 0xBC, 0xDC |
| 22 | フォルテ | 08-21 | 3 / 3 / 3 | 8 | 0xC0, 0xE0 |

- **Sprite.** The pair is read by 0x0800C318; for navi 0 the soul (+0x24) is added to the index unless
 it is 0xF, so 00-00 stands for MegaMan's own sprites. Navis 13 and 14 have none.
- **Command wait.** 0x080B8168 returns the byte for the navi and the kind. In the idle's command routines the
 counter at op-state +0x30 is compared with it (0x080B80C8, 0x080B8460): the command runs once the counter has
 reached it, and is added 1 to while it has not.
- **Pause.** After a command the navi waits (0x08001392() & 7) plus its byte (0x08024B78); 0x08001392 is a
 random number getter, its state at 0x02003F6C.
- **Sounds.** Ids passed to 0x08017112 at a battle's start (0x080076D4).

## 2. The commands

The command system 0x080232A4 takes the kind in its first argument, runs the routine the kind's table names
for the navi, then reads the kind's damage halfword and flag byte for the navi. The idle's routines call it
at 0x080B80D0, 0x080B83A6, 0x080B8468 and 0x080B85EA when their test of the enemy's position and the wait at
op-state +0x30 let them. Kind 0 below is with flag 0x1E30 set; with it clear it is nothing for every navi.

| Navi | Name | Kind 0 | Kind 1, "B" | Kind 2, special | Damage 0 / 1 / 2 | Flags 0 / 1 / 2 |
|---|---|---|---|---|---|---|
| 0 | ロックマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 1 | ロール | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | arrow (0x080235C0, returns 1; +0x0C 0x6) | 0 / 1 / 5 | 0x00 / 0x02 / 0x0A |
| 2 | ガッツマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | quake (0x08023630, returns 1; +0x0C 0x0, +0x0D 0x1) | 0 / 3 / 30 | 0x00 / 0x02 / 0x0A |
| 3 | ウインドマン | the wind on (0x08023670, returns 1; effect kind 1) | the buster (0x080235A0, returns 2) | the wind on (0x08023652, returns 1; effect kind 0) | 0 / 2 / 0 | 0x00 / 0x02 / 0x00 |
| 4 | サーチマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | shots (0x08023712, returns 1) | 0 / 1 / 2 | 0x00 / 0x02 / 0x0A |
| 5 | ファイアマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | flamethrower (0x0802368E, returns 1; +0x02 0x1, +0x10 0xA) | 0 / 2 / 10 | 0x00 / 0x02 / 0x0A |
| 6 | サンダーマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | balls (0x080236B0, returns 1; +0x02 0x3, +0x10 0xA) | 0 / 2 / 10 | 0x00 / 0x02 / 0x0A |
| 7 | ブルース | nothing (0x0802359C, returns 0) | guard (0x08023608, returns 1; +0x03 0x3, +0x0C 0x13C) | sword (0x080236D2, returns 1; +0x03 0x2) | 0 / 0 / 10 | 0x00 / 0x85 / 0x05 |
| 8 | ナンバーマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 9 | メタルマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | blade (0x08023730, returns 1) | 0 / 3 / 10 | 0x00 / 0x02 / 0x0A |
| 10 | ジャンクマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | press (0x0802374E, returns 1) | 0 / 2 / 10 | 0x00 / 0x02 / 0x0A |
| 11 | アクアマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | water (0x080236F2, returns 1; +0x02 0x2, +0x03 0x2) | 0 / 1 / 5 | 0x00 / 0x02 / 0x0A |
| 12 | ウッドマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | tower (0x0802376C, returns 1; +0x02 0x4, +0x0C 0x3, +0x18 0xA, +0x1C 0x80B9C79) | 0 / 3 / 10 | 0x00 / 0x02 / 0x0A |
| 13 | XXXX | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 14 | XXXX | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 15 | スターマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 16 | シャドーマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 17 | ナイトマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 18 | ナパームマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 19 | アイスマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 20 | エレキマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 21 | プラントマン | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |
| 22 | フォルテ | nothing (0x0802359C, returns 0) | the buster (0x080235A0, returns 2) | guard (0x080235E0, returns 1; +0x03 0x3, +0x0C 0x23C) | 0 / 1 / 0 | 0x00 / 0x02 / 0x85 |

- **Kind 0** is nothing to every navi but WindMan with flag 0x1E30 set: its routine switches the wind on.
 EXE4's kind 0 (its 0x08022350) is the buster for every navi but WindMan.
- **Kind 1, "B"**, is the buster (action 8) for every navi but Blues, whose is a guard.
- **Kind 2, the special**, is each of navis 1 to 12's own move, and a guard for the rest.
- **Damage.** The halfword shifted left by NaviStats +0x2B when the routine returned 0 or 1; 10 when it
 returned 2 (the buster) and +0x2B is not 0, else the halfword. No store to +0x2B is in the routines read:
 it may come with a copied NaviStats block, which was not followed.
- **Flags.** The byte is added to the operation state's +0x28 as itself times 0x100 unless it has 0x80,
 when itself less 0x7F is taken from it. +0x28 is capped at 0x4000 and floored at 0.
- **The wind routines** (0x08023652, 0x08023670) request no action: with an effect of the other kind at
 the actor's +0x60 they remove it (0x080AFBE4) first, then create one of theirs (0x080AFB1A) there.
- **Five states or two.** Each command runs a state machine chosen from 0x080B8240 by navi and kind. Kinds
 0 and 1, and the specials of MegaMan, WindMan, NumberMan and navis 13 to 22, have five states; the
 specials of the other ten navis have two.

## 3. The idle and the buster

- **One idle for all.** `[[080B47F0 + controller*4] + navi*4]`, the controller from NaviStats +0x26,
 names 080B7F90 for each of the three controllers and the 23 navis: EXE4.5 has no button idle.
- **The idle.** r7 is the side's operation state. A request word with 0x600 starts the queued weapon
 (0x0800D31C); AIData +0x1C with 0x200 runs 0x080B8678; else it jumps to the state at op-state +0xA of
 0x080B7FEC, two states.
- **The first state** (0x080B7FF4) runs 0x080248E0, which uses a chip waiting at [0x0800C9A8 + 0x4A],
 then jumps by op-state +0xB (+6 when that is 0xFF) into 0x080B8044, seven words: three of this module and
 four of another, 0x08027BBC to 0x08027E98: docs/exe45/notes/mode-behaviours.md.
- **The buster and the charged shot** are weapon routines 0 and 1 of the table at 0800D640, EXE4's:
 damage is NaviStats +5 plus 1, ten times that for the charged shot. Which routine is the charged shot is
 NaviStats +0x0A, copied to AIData +0xF by 0x0800C6BC; the navi init 0x080AF5CE copies +0x0A from the
 NaviStats array at 0x0203A130 to the battle's at 0x0203A330. What fills the first is docs/exe45/notes/souls.md.
- **The buster level.** A byte a navi at 0800C3BC (a 24th byte, 1, follows the 23): 3 for MegaMan,
 1 or 2 for the others, times 3 under controller 1 and times 0 otherwise (0x0800C36C); 0x0800C9BC returns it
 for a navi other than 0.

## 4. Not read

- Who writes the command kind at op-state +7, and what adds to the gauge at +0x28, are
 docs/exe45/notes/gauge-and-kind.md. What spends the gauge is the chip confirm (docs/exe45/notes/folder.md).
- The four routines at 0x08027BBC to 0x08027E98 are docs/exe45/notes/mode-behaviours.md.
- NaviStats +5, +6, +7 and +0x2B are docs/exe45/notes/buster-stats.md. Navi 7's routine writes +0x2B = 1.
- The Controller-3 attack tables, the R and L slots and every attack routine are
 [notes/controller3-navis.md](notes/controller3-navis.md). Its slot bytes come from NaviStats +0x38 and +0x39,
 which a loadout sets; the default block writes +0x38 = 0 and +0x39 = 1.
- What flag 0x1E30 means. It is set at 0x08044796 and cleared at 0x080446E0 and 0x0804472E, three handlers
 of a state machine at 0x080446B0; it also orders the Program Advance lists (docs/exe45/rom-map.md).
- The folder editor's message text. A battle copies an empty folder slot along with the rest
 (docs/exe45/notes/folder.md).
