# The battle dialogue and attack sequence

Verified on A89J on 2026-12-27 with Thumb inspection and libmgba 0.10.2.

## Where the actors start

The battle presentation dispatcher at `0x0800E81C` uses the byte at
`0x02005144` (scene record +0x14) to index the 18 Thumb pointers at
`0x081CCCB8`. The following byte is the substate.

* State 12 (`0x0800E5B8`) polls `0x0800FFF8` for dialogue completion. It
  keeps the busy halfword at +0x18 set to 1 until the poll returns 1, then
  clears it and calls `0x0800DFA0` with 0 to reset the state and substates.
* State 6 (`0x0800E270`) substate 0 selects the actor by +0x26, allocates
  one animation sync record at +0x20 and reads the attack and reaction
  indices at +0x27 and +0x28. They select separate rows of
  [the animation table](full-battle-engine-and-assets.md#master-chipnavi-battle-animation-table-gchipbattleanimtable).
  The calls at `0x0800E354` and `0x0800E368` start the action and reaction
  in the same update. The first visible sprite frame depends on the script.

## Input-controlled test

Use the [round 17 opening](round17-neutral-navis.md#capture) with disposable
copies, seed `0x3F52`, Navis 200 and 239, grid `145 145 3 3 3 23 23 23 23`
for both players and empty sockets. Pulse A every 31 frames from frame 2420.
The paths were 1/4/8 and 1/3/7. Each row gives the start of the final
state 12 before the action and the first end-of-frame sample of (6,1).

| Action | Side | Dialogue | Dispatch | +0x27 | +0x28 |
| --- | --- | ---: | ---: | ---: | ---: |
| Barrier setup | Right | 2888 | 2981 | 252 | 0 |
| Barrier setup | Left | 3322 | 3415 | 252 | 0 |
| M-Cannon into Barrier | Left | 3756 | 3849 | 3 | 145 |
| M-Cannon miss with Barrier armed | Right | 4376 | 4469 | 3 | 251 |
| Sword into Barrier | Right | 4810 | 4903 | 23 | 145 |
| Sword | Left | 5430 | 5523 | 23 | 252 |
| Normal Navi attack | Right | 5988 | 6081 | 239 | 252 |
| MegaMan attack | Left | 6329 | 6422 | 200 | 252 |

Restore each state 12 entry independently. Release all keys through the
baseline dispatch frame plus 300 ticks. In all eight cases the text
finished, the prompt appeared and the game stayed in (12,0). Resume A
pulses at +301 and +332. Each action reached (6,1) at +335 with the same
actor and indices. The delay varies with input. The 93 ticks in the table
are specific to this key schedule.

On the missed shot, the left Guard Box remained visible and no Barrier
sprite appeared. See also the [LifeAura mirror trace](life-aura.md).
