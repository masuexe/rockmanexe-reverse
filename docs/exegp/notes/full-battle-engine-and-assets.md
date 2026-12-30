# Battle Chip GP — Complete Battle Engine, AI Slot-In, Navi Sprites & Stage Floors

- **Verified ROMs**: `A89J` (Japan, SHA-256 `6c3ac853...ef025`), `A89E` (US)
- **Catalog parity**: All 190 Program Chips (`1..=190`) and 49 Navis (`200..=248`) share byte-identical 16-byte stat records between `A89J` (`0x082A1AE0`) and `A89E` (`0x0822740C`).

## 1. Battle Engine & Subtle ROM Mechanics (`A89J`)

| Address | Function / Role | Verified Behavior |
| :--- | :--- | :--- |
| `0x08028864` | Turn-Start Selection & AI Hook | Runs 3 selection draws per side with `(aux[0] & 0x80) == 0`; MindControl (`0x0003`) sets `aux[0] |= 0x80` to skip next turn's path selection and clears `0x80`. Calls `0x0802E978(stage, 1)` afterward. |
| `0x080292C8` | Initiative Compare | Compares availability (`hp > 0 && sp > 0`, except Slot-6 active defense entries which have live `sp = 0`), then `effective_element` (`0x0803FA88`), then live `sp`, then `BattleRandom16() & 1` tie-break. |
| `0x08029654` | `ExecuteBattleAction` | Full dispatch across all 84 low-12-bit chip/Navi effect codes (`0x000..0x821`), buffs (`Atk+`, `Elem+40`, `Navi+`), `SlowGauge`/`FastGauge`, `PanelGrab`/`AreaGrab`, `AirShoes`, `Undershirt`, `Wind`/`Fan`, `BadMed`, `Candle`, `Delete`, `Jealousy`, `MindControl`, `Poltergeist`, `Collect`, multi-hit (`gScaleProgramDamage` scales per-hit AP first, then multiplies by hit count), `Meteors`, `GaiaSword`, `Break`, `Pierce`, obstacles, barriers, auras, counters, and traps. |
| `0x0802BF94` | `PanelGrab` (`0x00D5`) / `AreaGrab` (`0x00D6`) | Adds `+10` / `+20` directly to `state[+0x08 + def_side]` (clamped `0..=200`). |
| `0x0802BEEE` | `Candle` (`0x00D9`, chips `126..=128`) | Heals Navi and clears paralysis (`aux &= ~0x20`). Does **not** trigger `BadMed` (`0x0060`); only `0x00D0` Recover triggers `BadMed`. |
| `0x0802C118` / `0x0802C218` | `Wind` (`0x00DA`, 132) / `Fan` (`0x00DB`, 133) | Clears defender's active defense slot, adjusts attacker's sword slots (`2..5` matching `0x0803F7EC`) accuracy by `+10` / `-10`, and adjusts attacker's evasion byte by `-10` / `+10` (clamped `0..=200`). |
| `0x0802C534` | Damage Commit & `Undershirt` / `Prism` / `Balloons` | `Undershirt` (`0x00D3`) preserves Navi at `10` HP on lethal hits without consuming the flag; `Prism` (`0x0271`) accumulates attacker's dealt damage; `Balloons` (`0x1200`/`0x2201`/`0x4201`) accumulate absorbed/non-break damage into `+0x0A` and retain it across `RestoreTurnRecords`. |
| `0x0802D8DC` | `ResolveDefenseAndHit` | Resolves `StoneBody` (forces 10 dmg), `Invis`/`DropDown`/`PopUp`, `Barrier`/`Barrier100`/`Barrier200`, elemental & `LifeAura` (threshold pierce + elemental weakness shatter), `Break` (`0x0800..0x0821` shatters defense and pierces to Navi), `Pierce` (`0x0040..0x4040` pierces non-`StoneBody` defenses), `RockCube`/`Prism`/`Balloons`/`TimeBomb`/`Remobit`/`Anubis`. |
| `0x0802DF9C` | `ResolveCounterOrTrap` | Handles all counter/trap codes (`0x3A0..0x43C0`). **ROM quirk**: accuracy check reads `counter_side`'s own evasion byte (`stage[+0x08 + counter_side]`), not `orig_atk_side`'s. `Sensor`/`Guardian` self-destruct (`hp = 0`) on trigger; traps consume their active slot without zeroing chip HP. |
| `0x0802E978` | Turn-Start AI Slot-In Hook | Draws 1 RNG for R socket; if R does not trigger, draws 1 RNG for L socket (total 2 draws normally). Eligible for defensive/counter Slot-In chips; bypassed when `stage[+0x06] & 0x10 != 0` (Link / PvP mode). |
| `0x0802EC7C` | Regular AI Slot-In Hook | Runs after action steps (skipped when `stage[+0x06] & 0x04 != 0` after separate `Field` or `stage[+0x06] & 0x10 != 0` in Link/PvP). Checks Recovery when Navi HP <= 20%, Field setters, and eligible attack sockets (skipping Hole-blocked chips on field 5). |
| `0x0802F0BC` | Pre-Navi AI Slot-In Hook | Runs immediately before Slot 2 (Navi) resolution: draws 1 RNG for R socket (**only** matches `0x0226` `TimeBomb`), then 1 RNG for L socket (matches `0x0803FB64` defensive/barrier/aura/invis/obstacle/ball/trap chips). Explains the +2 base draws before Navi actions. |
| `0x0803FA88` | `effective_element` | Overrides elemental table for `0x0025` (TurboMan `204` / BassGS `206` -> `1` Fire), `0x0012` (Ring `205`) & `0x2004` (ToadMan `224`) -> `4` Elec, `0x0043` -> `5` (`+3` vs Fire/Wood); otherwise `effect_word >> 12`. |

## 2. All 40 Navi OBJ Sprite Tables (`200..=248`)

All 49 playable Navis map to 40 sprite slots via `slot = min(navi_id - 200, 39)` (`240..=248` share slot `39` with NormalNavi `239`).

| Table | `A89J` | `A89E` | Layout |
| :--- | :--- | :--- | :--- |
| Animation Scripts (`40 × u32`) | `0x08440644` | `0x0842EFCC` | Absolute ROM pointers to `23 × u32` per-Navi script pointer tables. Each script is `(token: u8, duration: u8)` pairs terminated by `(0, 0xFF)` or `(_, 0xFE)`. ProtoMan (`203`, slot 3) script 6 holds `(19, 0)` as an unused zero-duration sentinel. |
| Pose Tokens (`40 × u32`) | `0x08443644` | `0x08431BFC` | Absolute ROM pointers to `token_count × 8B` entries (`parts_ptr: u32`, `part_count: u8`, `record_idx: u8`, `u16`). Exact `token_count = (first_parts_ptr - tokens_base) / 8` (up to 44 tokens; max `part_count = 21` on KnightMan `220`). |
| Tile/Palette Records (`40 × u32`) | `0x08457644` | `0x08444B70` | **Slot-relative** `u32` offsets (`records_tbl + slot * 4 + rel`) to arrays of 20-byte `0x21` OBJ graphics+palette descriptors. |

## 3. All 7 Battle Stage Floor Strips (`field = 0..=6`)

Fields `0..=6` (Normal, Lava, Ice, Grass, Aluminum, Hole, Poison) each supply a `240 × 32` px (30×4 tiles, 4bpp, palette index 0 transparent) floor strip:

| Table | `A89J` | `A89E` | Layout |
| :--- | :--- | :--- | :--- |
| Floor Graphics Descriptors (`7 × 20B`) | `0x0832BB80` | `0x08329430` | `[tile_rel_to_desc, tile_bytes (0x300 or 0x4C0), 0x00200100, pal_rel_to_desc_plus_12, 0x20]`. 16 RGB555 colors. |
| Floor Tilemaps (`7 × u32`) | `0x08333B80` | `0x0832AFDC` | Slot-relative `u32` offsets to `u16[4] = (1, 1, 30, 4)` header followed by `120 × u16` GBA tilemap entries (10-bit tile index, bit 10 hflip, bit 11 vflip). |

## 4. Battle Ribbon Banners, Card CRT Static & Dialogue Inks

| Asset | `A89J` | `A89E` | Verified Layout |
| :--- | :--- | :--- | :--- |
| Battle Ribbon Banners (`11 × 20B`) | `0x08431548` | `0x0841FED0` | 11 contiguous 20-byte `0x21` OBJ descriptors (`[tile_rel, tile_bytes, 0x0021xxxx, pal_rel, 0x20]`): `0` `BATTLE START!` (`136×16`), `1` `NETNAVI CHANGE` (`144×16`), `2` `NETNAVI LOGOUT` (`144×16`), `3` `TURN START!` (`120×16`), `4` `HIT DAMAGE JUDGE` (`160×16`), `5` `FINAL TURN` (`128×16`), `6` `TIME UP` (`88×16`), `7` `WIN` (`56×16`), `8` `LOSE` (`64×16`), `9` `DRAW` (`64×16`), `10` `SLOT-IN` (`56×16`). Rendered at OAM `y = 53` sliding right-to-left with 2 semi-transparent (`mode=1`) trailing echoes and a brief center hold. |
| Card CRT TV Static (`16 × 32B` + pal) | `0x08373CF8` | `0x0836B038` | 16 contiguous 4bpp grayscale CRT noise tiles (`0x200` bytes) immediately followed by their 16-color RGB555 palette at `+0x200` (`0x08373EF8` JP / `0x0836B238` US). Shown in the `64×56` card window on chip deletion and `NETNAVI LOGOUT`. |
| Battle Dialogue Palettes (`BG_PAL[11..14]`) | `0x0805C664` | `0x0805C95C` | Four contiguous 32-byte RGB555 palettes: `+0x00` box frame + green 24-tick Chip HP bar (`#52F721`/`#21AD10`), `+0x20` yellow highlight, `+0x40` P1 (red side) / critical text ink (`color[3] = 0x14B6` `#B52929`), `+0x60` P2 (blue side) text ink (`color[3] = 0x58A5` `#2929B5`). |
| Mirrored Card & Dialogue Box Layout | Both | Both | When P1 (Left) acts or is targeted, the `64×56` card + 24-tick HP bar occupy cols `0..8` (`x = 0..64`) and the 22-column dialogue box occupies cols `8..30` (`x = 64..240`); for P2 (Right), the dialogue box occupies cols `0..22` (`x = 0..176`) and the card occupies cols `22..30` (`x = 176..240`). BG2 spans the full `y = 0..152` height behind the floor so hiding or sliding the dialogue box reveals seamless scrolling BG2. |

## 5. Program Deck Selection Mini-Boards, Row-19 Slot-In Strip & Operator Cut-Ins

| Asset | `A89J` | `A89E` | Verified Layout |
| :--- | :--- | :--- | :--- |
| Program Deck Tiles (`48 × 32B`) | `0x0830D0C0` | `0x0830D0C0` | 48 contiguous 4bpp tiles (`0x13D..=0x16C`, byte-identical across JP/US) forming the `14×10` tile (`112×80` px, `y = 72..152`) metallic `PROGRAM DECK` mini-board (`0x140..=0x147` 8-tile header, `0x14A` `R` badge, `0x163` `L` badge, circuit connectors, mirrored for P2). Displays all 12 `16×16` chip icons (Navi slot 0, grid slots `1..=9`, `R`, `L`). |
| Program Deck Palettes (`5 × 32B`) | `0x0806AFC4` | `0x0806B2BC` | Metallic board frame palettes (`+0x00` orange, `+0x20` blue, `+0x40` pink, `+0x60` green, `+0x80` silver). |
| Row-19 Slot-In Entry & Chip-OK Tiles | `0x0831D140` | `0x0831CFC0` | Inside `BattleGaugeBarTiles`: `[L]` badge (`+4`), `スロットインエントリー!!` (8 tiles JP) / `SLOT IN!` (6 tiles US), `[R]` badge (`+13` JP / `+11` US), `チップ再せんたくOK!!` (8 tiles JP) / `CHIP OK!` (6 tiles US). |
| Operator Cut-In Portraits (`7 × 0x1834B`) | `0x08435C60` | `0x084245E8` | 7 contiguous `64×160` full-height anime portraits at fixed stride `0x1834` (`0` Lan, `1` Mayl, `2` Dex, `3` Chaud, `4` Kai, `5` Mary, `6` Bass). Each entry is a 20-byte `0x21` descriptor (`t_len = 0x1800`, `copy = 0x00210200`, `p_len = 0x20`) packed as three 2D OBJ regions (`64×64` top at cols `0..8` rows `0..8`, `64×64` mid at cols `8..16` rows `0..8`, `64×32` bottom at cols `0..8` rows `8..12`), rendered at `y = 0` with white flash (see [measured OAM trajectories](slot-in-presentation.md) for side and timing). |

## 6. Battle Damage Digits, 23 Navi Script Roles & Verified Battle SFX IDs

| Asset / Mechanic | `A89J` | `A89E` | Verified Layout / Behavior |
| :--- | :--- | :--- | :--- |
| Floating Battle Damage Digits (`10 × 32B` + pal) | `0x08434A40` | `0x084233C8` | 20-byte `0x21` OBJ descriptor (`t_len = 0x140`, `copy = 0x002100A0`, `p_len = 0x20`) decoding 10 white-outlined `8×8` pixel digits `0..=9` (5×2 grid; palette at `0x08434B94` JP / `0x0842351C` US). Adjacent UI/VFX OBJ descriptors in the same bank (`-0x11678` in `A89E`): `0x0842D7B4` smoke/explosion rings, `0x0842E748` yellow lightning, `0x0842EC7C` magenta shockwaves, `0x084301B0` green bursts, `0x0843460C` target lock-on corners & barrier arc. |
| Navi 23 Animation Script Slots (`0..=22`) | `0x08440644` | `0x0842EFCC` | `0` idle, `1` appear/step-in, `2` vanish/step-back, `3` hurt/recoil, `4` guard/brace, `5` buff/recover/victory, `6` vanish/shadow sentinel, `7` paralyzed twitch loop, `8..=10` Navi signature attack, `11..=13` buster/shot, `15..=16` throw/bomb/summon, `18..=19` sword/melee, `21..=22` heavy/charge/area attack. |
| Verified Battle M4A SFX IDs (`gPlaySound` `0x0804A080` / `m4aPlay` `0x08003030`) | `0x08160658` | — | `108` Slot-In miss (`0x08033C5E`), `110` [Slot-In portrait entry](slot-in-presentation.md) (`0x0801CC46`), `114` Program Deck route lock tick (`0x0800EE96..0x0800EF20`, 24-frame cadence), `118` card 24-tick HP bar drain/refill tick (`0x0800F8E4`/`0x0800F8F0`, US `0x0800FB32`/`0x0800FB3E`, once per segment every 3 frames), `127` shot/buster (`0x08015A42..`), `131` electric (`0x080121A8..`), `132` barrier/guard (`0x0801971E..`), `135` sword slash (`0x080149F6..`), `148` throw (`0x08013AC6`), `149` flame/meteor (`0x080144DC..`), `152` standard impact (`0x08012304..`), `159` heavy/break hit (`0x08017FD0..`), `160` heal/buff (`0x0801A634..`), `163` deck/Slot-In confirm (`0x0800EF72`, `0x08033D80`), `167` 0-HP card CRT static noise (`0x0800F96E`, US `0x0800FBBC`, played when switching card to `0xC7 = 199`), `169` KO/logout (`0x08011D84`, `0x0801E38C`). |

### Card 24-Tick HP Bar Drain, Flash & CRT Static State Machine (`UpdateCardHpBarState`, Verified 2026-12-28)

- **Entry**: `ShowCardHpChangeAndText` (`A89J 0x0800EA2C`) → `StartCardHpBarState` (`A89J 0x0800FEE8`, dialogue state 3 on `0x02005160`) → `UpdateCardHpBarState` (`A89J 0x0800F74C` / `A89E 0x0800F99C`). Used uniformly for Navi damage, chip damage, recovery, and 0-HP deletion.
- **24-tick bar conversion (`0x0800FF8E..0x0800FFE2`)**: `ticks = (hp * 24) / max_hp`, clamped to `1` whenever `hp > 0 && ticks == 0` (`0` iff `hp == 0`).
- **Drain / refill loop (`0x0800F81C..0x0800F940`)**:
  - If `current_ticks == target_ticks`, skips directly to damage/heal text with no flash and no SFX.
  - While `current_ticks > target_ticks` (damage): applies RGB555 crimson flash `0x109F` to the card with blend `15` when `(frame >> 1) & 3 == 0` (2 frames on, 6 frames off) and `0` otherwise.
  - While `current_ticks < target_ticks` (recovery): applies RGB555 pale cyan/white pulse `0x7F9C` with blend `min(abs((frame & 7) - 4) << 2, 15)`.
  - Every **3 frames** (`[ctx+3]` counts `2 → 1 → 0 → -1`, reloads `2`), steps `current_ticks` by `-1` or `+1` and calls `m4aPlay(118)` (`0x0800F8E4` / `0x0800F8F0` in `A89J`; `0x0800FB32` / `0x0800FB3E` in `A89E`). SFX `107` is never called by battle card damage.
- **0-HP CRT static transition (`0x0800F944..0x0800F982`)**: after printing the damage text, if `current_ticks == 0` and the currently displayed card (`[0x02004E40 + 0x6]`) is not already `0xC7` (`199`), calls `m4aPlay(167)` (`A89J 0x0800F96E`, `A89E 0x0800FBBC`) and switches the card to `199` (CRT TV static) via `0x0800B220(199)`.

## 7. Special Battle Speedline BGs & Combat VFX OBJ Descriptors (Verified 2026-12-25)

### Special BG2 Takeover Table (`0x08322B80` in both `A89J` and `A89E`)

Loaded by `0x0800C1CC` (`A89J`, pointer pool at `0x0800C22C`; `A89E` pointer pool at `0x0800C47C`), which indexes six contiguous 20-byte `0x20` BG descriptors starting at `0x08322B80` and populates a procedural 32×28 linear BG2 tilemap (`0x0800C160`) scrolled per scanline:

| Index | `A89J` / `A89E` (identical) | Tile Bytes | Copy Word | Palette | Content |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 0 | `0x08322B80` | `0x0400` | `0x00200020` | `0x08322FF8` | Gray/steel horizontal speedline strip (`256×8`) |
| 1 | `0x08322B94` | `0x0400` | `0x00200100` | `0x08323418` | Cobalt-blue horizontal speedline strip (`256×8`, BG ID `0x3D` — Left/P1 Slot-In BG takeover, `0x0801CC88` / `0x0801CD3C`) |
| 2 | `0x08322BA8` | `0x0400` | `0x00200100` | `0x08323838` | Orange-gold horizontal speedline strip (`256×8`, BG ID `0x3E` — Right/P2 Slot-In BG takeover, `0x0801CC88` / `0x0801CD3C`) |
| 3–5 | `0x08322BBC..0x08322BE4` | `0x1380..0x2440` | `0x00200100` | `0x08324BD8..0x08328658` | Full dramatic battle BG takeovers |

> Slot-In speedline lifecycle (`A89J` `0x0801CC88`, `0x0801CD3C`, `0x0803420E → 0x0800E9A0`): speedlines are exclusive to Slot-In (normal Program/Navi attacks never switch BG2); P1 (`side == 0`) loads `0x3D` (blue) and P2 (`side == 1`) loads `0x3E` (orange), persisting through the remainder of the turn until `0x0803420E` restores the saved stage BG2 (`[0x02005130 + 0x2]`).

### Verified Combat VFX OBJ Sheets (`0x21` 20-byte Descriptors)

All descriptors below have byte-identical 4bpp tile and 16-color palette payloads across `A89J` and `A89E` (regional delta `-0x109B8` in `0x3C0000..0x405000`, `-0x11678` in `0x410000..0x436000`):

| Asset | `A89J` | `A89E` | Dimensions | Palettes | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Slash Wave (3-frame anime slash) | `0x083C6E70` | `0x083B64B8` | `112×64` | 1 | `32×32` frames at `(0,0)`, `(0,32)`, `(32,0)` |
| Shot / Buster Muzzle Blast | `0x083C7CCC` | `0x083B7314` | `32×16` | 1 | Paired with Shot descriptor `0x083C7CE0` |
| Sword Crescent Arc | `0x083CB840` | `0x083BAE88` | `64×64` | 9 | 9 elemental/chip sword palettes |
| Falling Meteors | `0x083D6844` | `0x083C5E8C` | `64×64` | 1 | 4 `32×32` diagonal flaming meteor frames |
| Yo-Yo Sawblade | `0x083D78AC` | `0x083C6EF4` | `72×64` | 3 | Red / Green / Blue palettes, 3 `32×32` spinning frames |
| Aqua Wave & Water Orbs | `0x083E1924` | `0x083D0F6C` | `80×56` | 3 | `16×16` glossy bubbles at `(32..80, 0)` |
| FireBreath / Flame Burst | `0x083EF550` | `0x083DEB98` | `64×64` | 1 | 4 `32×32` animated flame bursts |
| ChargeSpark Electric Rings | `0x083F166C` | `0x083E0CB4` | `128×64` | 1 | 4 `32×32` crackling yellow rings at `(64,0)`, `(96,0)`, `(32,32)`, `(64,32)` |
| RockCube & Calm Guardian | `0x083F2854` | `0x083E1E9C` | `56×56` | 2 | `32×32` RockCube at `(0,0)`; `24×32` calm stone Guardian/Ojizousan at `(32,0)` |
| Prism Crystal | `0x083F3DE4` | `0x083E342C` | `104×64` | 1 | 4 `32×32` shimmering diamond frames |
| Electrified Angry Guardian | `0x083F4B18` | `0x083E4160` | `88×64` | 1 | 2 `32×32` counterattack Guardian frames at `(0,0)` & `(0,32)` |
| Barrier / Aura Sphere | `0x0842B6B8` | `0x0841A040` | `80×112` | 1 | `32×32` patterned sphere at `(32,0)` + expanding rings & sparkles |
| Smoke / Explosion Cloud Rings | `0x0842D7B4` | `0x0841C13C` | `64×120` | 4 | Gray, Purple, Cyan, Pink; 4 `32×32` expanding cloud rings |
| Jagged Yellow Lightning Bolts | `0x0842E748` | `0x0841D0D0` | `40×64` | 1 | `16×64` bolts at `x=0, 16` + `8×64` fork at `x=32` |
| Magenta Shockwave & Plasma Orb | `0x0842EC7C` | `0x0841D604` | `96×112` | 1 | 3 `64×32` shockwave rings at `y=0, 32, 64` + `16×16` orb at `(80,64)` |
| Elemental Hit-Splash / Recovery | `0x084301B0` | `0x0841EB38` | `64×128` | 4 | Wood Green, Elec Yellow, Aqua Blue, Fire Red palettes |
| Target Reticle, Orbs & Quarter-Rings | `0x0843460C` | `0x08422F94` | `64×32` | 1 | 4+4 `8×8` orbs (`y=0`), `8×8` lock-on corner at `(56,8)`, 4 `16×16` quarter-rings (`y=16`) |

## 8. Battle Animation Dispatch, Stage Alignment & Verified M4A SFX Map (Verified 2026-12-26)

### Stage Floor Vertical Alignment & OAM Mirror Pivot

- **BG1 Stage Floor (`240×32` px)**: Rendered at screen **`y = 68..100`** (`y = 68..=99`; top border `68..70`, cyan panel interior `71..88`, lower front wall `89..99`). The bottom battle dialogue box opens at `y = 88`, sitting flush against the bottom of the cyan panel interior.
- **Navi OAM Anchors**: Left Navi at `(60, 80)` (`x_rel = -60` from screen center `120`, `0xFFFFC400` in signed 8.8), Right Navi at `(180, 80)` with OAM HFLIP pivoting around `180` (`screen_x = 180 - dx`).

### Master Chip/Navi Battle Animation Table (`gChipBattleAnimTable`)

- **`A89J`**: `0x081CCD04` (`249 × 4B` = `996` bytes, read at `0x0800E2F8`)
- **`A89E`**: `0x08173A08` (`249 × 4B` = `996` bytes, **100% byte-identical** to `A89J`)
- Layout per `chip_id (0..=248)`: `[atk_action (0..=14), atk_sub, def_action, def_sub]`.
- `0x0800E354` calls `StartNaviAction(0x08016C34)` with `(atk_action, atk_sub)` and `0x0800E368` calls `StartNaviReaction(0x08016CAC)` with `(def_action, def_sub)`. `SetObjAnimScript(0x0800D79C)` starts a Navi script (`0..=22`) and `0x08011D00` polls completion.

### All 15 Attacker Action Handlers (`gNaviActionHandlers` at `A89J 0x0829E3C8`)

| Action | Handler (`A89J`) | Chip Coverage | Navi Script Sequence & Warp Offset (from home `x_rel = -60`) | Primary SFX IDs |
| :--- | :--- | :--- | :--- | :--- |
| `0` | `0x08011EB9` | `38` (`VarSwrd`, dynamic), `115` | `0` (idle at home) | — |
| `1` | `0x08011F41` | `1..=3` (`Cannon`), `116`, `155` | `11 → 12 → 13 → 0` at home | `128` (`obj6[22]` `0x080199FE`) |
| `2` | `0x08012025` | `4..=15` (`ShotGun..HeatShot`), `239` | `11 → 12 → 13 → 0` at home | `164` (`0x080120C8`) |
| `3` | `0x0801213D` | `22` throw/bomb/elec/raton chips | `15 → 16 → 0` at home | `131` (`0x080121A8`), `146` (`0x080121FA`) |
| `4` | `0x080122B5` | `20..=22` (`JungleBomb1..3`) | `2` → warp `-40px` (`x_rel = -100`) → `15 → 16` → `2` → home `1 → 0` | `152` (warp), `131` (throw) |
| `5` | `0x080123FD` | `21` Sword chips (`23..=32, 36..=37, 39, 141..=143, 160, 175, 177..=179`) | `2` → warp `+54px` (`x_rel = -6`) → `1 → 18 → 19` → `2` → home `1 → 0` | `152` (warp), `129` (sword slash in `gBattleImpactScripts[30..=40,115..=118]`) |
| `6` | `0x08012571` | `67` Support/Barrier/Recover/Field/Buff chips | `0` (idle at home while VFX plays) | `132` (barrier), `160` (heal/buff), `159`/`150` |
| `7` | `0x08012631` | `7` Heavy melee chips (`46..=47, 81..=82, 84..=86`) | `2` → warp `+54px` (`x_rel = -6`) → `1 → 21 → 22` → `2` → home `1 → 0` | `152` (warp), `159` |
| `8` | `0x080127A9` | All 49 Navis (`200..=248`) | Dispatches `gNaviAttackHandlers` (`0x0829E42C`): standard `8 → 9 → 10 → 0`; warpers: `201` Roll `+64px` (`+4.0`, `152`), `202` GutsMan `+54px` (`152`/`123`), `206` BassGS `+40px` (`-20.0`), `220` KnightMan `+54px` (`152`), `232` MetalMan `+54px` (`152`/`135`), `233` KingMan (`162`/`135`/`152`); special scripts: `208` `15→16`, `223` `8→9`, `230/236/247` `11→9→10`, `237/246` `11→12`, `238/245` `11→12→13` (`164`); `200/248` charge `166` + buster `122` | Per-Navi (`122`/`123`/`135`/`144`/`148`/`149`/`152`/`162`/`163`/`164`/`165`/`166`) |
| `9` | `0x08015231` | `17` chips (`0x0829E4F0` → `obj6`) | `0` (idle at home) | `159`, `141` (aqua), `132` |
| `10` | `0x080152E9` | `7` chips (`75..=77` Yo-Yo, `107..=109`, `159`; `0x0829E512` → `obj6`) | `11 → 12 → 13 → 0` at home | `163`, `159` |
| `11` | `0x080153F5` | `48` (`DashAtk`; `0x0829E520` → `obj6[9]`) | `2` (vanish) → hidden during dash sweep → `1 → 0` | `150` |
| `12` | `0x080154DD` | `10` chips (`51..=54`, `59..=61`, `63..=65`; `0x0829E522` → `obj10`) | `11 → 12 → 0` at home | `159`, `146` |
| `13` | `0x080155C9` | `15` chips (`91..=94`, `98..=100`, `104..=106`, `112`, `132..=133`, `180..=181`; `0x0829E536` → `obj10`) | `0` (idle at home) | `159`, `138` (wind), `132`/`135` |
| `14` | `0x0801568D` | `62` (`FlameCrash`) | `2` → warp `+80px` (`+20.0`) → `1 → 15 → 16` → `2` → home `1 → 0` | `149` |

### Hit/Impact Timeline Scripts (`gBattleImpactScripts` at `A89J 0x082A0808`)

`0x08017420` reads 139 impact timeline scripts (`12B` per step, `u16` M4A SFX ID at `+0xA` played at `0x080175C4`). Primary hit impact SFX IDs are **`155`** (532 references), **`123`** (411 references), and **`130`** (160 references), while **`152`** is exclusively the Navi warp/teleport sound (not a hit impact). Per-Navi VFX spawn anchors live at `0x0829E598` (`49 × 4B` signed 8.8 `dx, dy`) paired with head/muzzle anchors at `0x0829E65C`.

## 9. Unified Battle OBJ Meta-Sprite Categories, `gBattleImpactScripts` Runtime & Active Defenses (Verified 2026-12-26)

### Master OBJ Sprite Category Tables (`A89J` / `A89E`)

`0x0800D5B0` loads every battle OBJ sprite from three parallel 67-category pointer tables (`scripts` / `tokens` / `records`, all sharing the exact Navi meta-sprite format):

| Category | Count | `A89J` (`scripts / tokens / records`) | `A89E` (`scripts / tokens / records`) | Role |
| :--- | :--- | :--- | :--- | :--- |
| `0 / 1` | `40` | `0x08440644 / 0x08443644 / 0x08457644` | `0x0842EFCC / 0x08431BFC / 0x08444B70` | All 49 Navis (`200..=248`) |
| `2 / 8` | `92` | `0x083B9364 / 0x083BA020 / 0x083C2808` | `0x083A8A04 / 0x083A96C0 / 0x083B1E50` | Attack / projectile / weapon / `obj[15]` VFX |
| `3 / 9` | `20` | `0x08408770 / 0x08408AA0 / 0x0840B908` | `0x083F70F8 / 0x083F7428 / 0x083FA290` | Active defense / barrier / aura / `obj[5]` VFX |
| `4` | `19` | `0x08417E94 / 0x08418134 / 0x0841B124` | `0x0840681C / 0x08406ABC / 0x08409AAC` | Hit / impact / explosion / `obj[14]` VFX |
| `5 / 10 / 11` | `5` | `0x08433C44 / 0x08433E44 / 0x08434444` | `0x084225CC / 0x084227CC / 0x08422DCC` | Battle UI / reticles / damage digits |
| `6` | `1` | `0x08431244 / 0x084312C4 / 0x08431544` | `0x0841FBCC / 0x0841FC4C / 0x0841FECC` | Battle ribbon banners |
| `7` | `7` | `0x08435444 / 0x08435544 / 0x08435C44` | `0x08423DCC / 0x08423ECC / 0x084245CC` | Operator cut-in portraits |

- Master category bases: `A89J` `0x081CC844 / 0x081CC950 / 0x081CCA5C`, `A89E` `0x08173548 / 0x08173654 / 0x08173760`.
- **OAM part record (`12B`, read by `0x08003370`)**: `dx_fp: i16`, `dy_fp: i16`, `shape: u8`, `size: u8`, `tile_idx: u16`, **`p[8]: u8` per-part HFLIP** (OAM Attr1 bit 12), **`p[9]: u8` per-part VFLIP** (OAM Attr1 bit 13), `p[10..12]`.
- **Blank/blink frame tokens**: 6 `cat 2` tokens (`(2,0,11)`, `(2,5,0)`, `(2,22,10)`, `(2,38,5)`, `(2,55,15)`, `(2,56,8)`) encode empty frames via `t_len == 0, chunk == 0` (`copy == 0x00210000`).
- **Multi-palette records**: Each 20-byte `0x21` record carries `p_len / 32` palettes (`1..=9`), selected by `[obj+0x1F] >> 4`.

### `gBattleImpactScripts` (`obj[3]`), `obj[14]`, `obj[15]`, `obj[4]`, `obj[5]`, `obj[7]`, `obj[9]`

All tables below are **100% byte-identical** between `A89J` and `A89E` (constant delta `-0x7A6C0` in `A89E` for `0x0829Exxx..0x082A1xxx`):

| Table | `A89J` | `A89E` | Verified Format & Semantics |
| :--- | :--- | :--- | :--- |
| `gBattleImpactScripts` (`139 × ptr`) | `0x082A0808` | `0x08226148` | Sequence of `12B` steps `{ flags, signal, kind, effect_id, z_prio: i8, delay, x_fp: i16, y_fp: i16, sfx: u16 }` terminating when `(flags & 3) != 0`. Sync gating (`flags >> 4`): `bit 4` skips if `missed` (`sync bit 0`), `bit 5` skips if `guarded` (`sync bit 1`), `(flags>>4)&7 == 4` runs **only** if `guarded`. Position mode `(flags >> 2) & 3`: `0` absolute, `1` `base + pos`, `2` `pos - def_anchor.x`, `3` `base + pos - def_anchor.x`. `z_prio > 0` renders behind Navis, `z_prio <= 0` in front. `kind == 0` spawns `obj[14]`, `kind == 1` spawns `obj[15]`. |
| `gObj14ImpactSprites` (`20 × 3B`) | `0x082A11AC` | `0x08226AEC` | `(cat4_sub, script_id, pal)` one-shot `cat 4` impact/explosion/guard-spark sprites. |
| `gObj15VfxSequences` (`65 × ptr`) | `0x082A1344` | `0x08226C84` | Multi-step `4B` `{ flags, cat2_sub, script_id, hold_frames }` sequences (`pal = flags >> 4`; `bit 2` inverts HFLIP on Right side; `bit 1` waits for script end before `hold_frames`; `bit 0` terminal). |
| `gObj7ToImpact` (`50 × u8`) | `0x082A0D98` | `0x082266D8` | Maps `obj[7]` IDs to `gBattleImpactScripts` indices for Action 3 `sub 16..=18` (`0x0829E404`), Action 5 Swords (`0x08146068` / US `0x080E9BE4`, `15B`), Action 6 Support/Waves/Counters (`0x0829E413`, `23B`), Action 7 Heavy (`0x08146077` / US `0x080E9BF3`, `7B`), and Action 14 `FlameCrash` (`obj7 = 48 -> impact 136`). |
| `gObj4ShotImpactIds` (`12 × u8`) | `0x082A0A48` | `0x08226388` | Action 2 ShotGun/Bubbler/HeatShot muzzle (`cat 2 sub 5`) spawns `gBattleImpactScripts[2..=13]` at `(+60.0, -22.0)` 2 frames after launch. |
| `gObj9BombTables` (`16×2B + 16B`) | `0x082A0EF8` | `0x08226838` | Arcing `obj[9]` bombs (`vx = +848/256`, `vy0 = -6.0`, `ay = +0.5` until `y > -15.0`) using `cat 2` sprites at `0x082A0EF8` and landing impact IDs at `0x082A0F18` (or `impact 14` when guarded). |
| `gObj5DefenseVisuals` (`32 × 16B`) | `0x082A0A68` | `0x082263A8` | All 32 `def_action == 2` active defenses (`cat 3`): `{ pal_idle, cat3_sub, scr_idle, scr_hit, scr_break, sfx_init, pal_hit, pal_break, dx_fp, dy_fp, flags }`. Indexed via `gDefSubToObj5Map` (`0x0829E574`, `32B`); mapped value `23` selects size-matched shield `[23, 24, 25]` from `0x0829E594` using `gNaviShieldSizeClass` (`0x0829E720`, `49B`). `flags & 1 != 0` positions absolutely at `(dx_fp, dy_fp)`; otherwise relative to `(-55.0 + navi_vfx_anchor.x, navi_vfx_anchor.y)`. |

### `obj[6]`, `obj[10]`/`obj[8]`, Action `3/9/10/11/12/13` & 49-Navi VFX Dispatch (Verified 2026-12-27)

All dispatch pair tables below are **100% byte-identical** between `A89J` and `A89E` (`delta = -0x7A6C0`):

| Table | `A89J` | `A89E` | Entries & Target |
| :--- | :--- | :--- | :--- |
| `gAct3Obj6Table` | `0x0829E407` | `0x08223D47` | `6 × (obj6_id, param)` for Action 3 `sub 19..=24` (`obj6[7..=8]`, `pal = param`). |
| `gAct9Obj6Table` | `0x0829E4F0` | `0x08223E30` | `17 × (obj6_id, param)` for Action 9 (`obj6` `4, 6, 10, 11, 12, 13, 25, 26, 27`). |
| `gAct10Obj6Table` | `0x0829E512` | `0x08223E52` | `7 × (obj6_id, param)` for Action 10 (`obj6` `5` Yo-Yo1..3, `14`, `28`). |
| `gAct11Obj6Entry` | `0x0829E520` | `0x08223E60` | `1 × (9, 0)` for Action 11 (`DashAtk` → `obj6[9]`, `cat 2 sub 34` → `impact 65`). |
| `gAct12Obj10Table` | `0x0829E522` | `0x08223E62` | `10 × (obj10_id, param)` for Action 12 (`obj10` `0` Vulcan `51..=54`, `1` `63..=65`, `2` Tornado `59..=61`). |
| `gAct13Obj10Table` | `0x0829E536` | `0x08223E76` | `15 × (obj10_id, param)` for Action 13 (`obj10` `3..=10`: Meteors `91..=94`, overhead, sky-drop, Wind `132`, Fan `133`). |
| `gObj6InitTable` / `gObj6TickTable` | `0x082A0C84` / `0x082A0D04` | `0x082265C4` / `0x08226644` | `32` `obj[6]` handlers (`0..=31`) using `cat 2/8` sprites (parabolic, horizontal, boomerang, diagonal-drop, and stationary emitters) feeding `gBattleImpactScripts`. Note: `obj6[24]` (HeatGuts) feeds arena-relative `impact 95` (`base = (0, 0)`). |
| `gObj10InitTable` / `gObj10TickTable` | `0x082A103C` / `0x082A106C` | `0x0822697C` / `0x082269AC` | `12` `obj[10]` caster/spawner handlers (`0..=11`) paired with `obj[8]` (`0x082A0E84` init / `0x082A0EB4` tick) projectiles (horizontal volleys, diagonal meteor rain, sky drops, overhead strike). Single-strike impact scripts (`67`, `74`, `75`, `100`, `101`, `120`, `131`) fire once per landed projectile; multi-strike scripts (`71..=73`, `76..=78`, `121`, `122`, `128`) encode all hits internally. |

- **`obj[5]` Active Defense Visibility (`0x08017AB0` / `0x08015AA5`)**: All `def_action == 2` active defenses (including `LifeAura 154`, `Barrier`, `Invis`, `StoneBody`) only spawn `obj[5]` during `StartNaviReaction` when an incoming attack or defense trigger resolves (3-stage appear → absorb hold → dismiss). While idle between attacks, only the corner `GUARD` badge is shown on screen. See the [LifeAura frame trace](life-aura.md) for the miss path, positioning and script transitions.
- **All 49 Navis (`200..=248`)**:
  - Direct `gBattleImpactScripts` Navis: `200`/`248` MegaMan/NormNavX (`obj15[63]` 25t+15t charge + `impact 135`), `201` Roll (`impact 61` + `cat 2 sub 91` heal heart), `202` GutsMan (`138`), `207` Bass (`133`), `209` FireMan (`91`), `210` ElecMan (`94`, hit at tick 33), `211` WoodMan (`85`, hit at tick 35), `214` AirMan (`71`), `217` GateMan (`obj15[33]` + `86`), `218` SharkMan (`126`), `222` FreezeMan (`87`, hit at tick 31), `224` ToadMan (`88`, hit at tick 25), `225` HeatMan (`90`), `227` MagicMan (`129`), `228` FlashMan (`130`), `231` FlameMan (`125`), `232` MetalMan (`132`), `233` KingMan (`127`), `234` HubStyle (`97`).
  - `obj[6]` Navis: `203` ProtoMan (`1`), `204` TurboMan (`0`), `205` Ring (`2` + `3`, impacts `62`/`63`), `206` BassGS (`31`: Gospel head `scr 0 pal 0` 7t → `scr 1 pal 1` loop 50t + `impact 134` → `scr 2 pal 0` 5t, `SFX 160`), `208` IceMan (`15`), `212` SkullMan (`16`), `213` NumberMan (`obj15[36]` + `20`: `scr 0` 30t → `SFX 132` + `scr 7` bounce → face `scr 1..=6` 20t → `scr 8` flash 15t → `impact 89`), `215` QuickMan (`17`), `216` ThunderMan (`18`), `219` ShadowMan (`30`, ×3 kunai `scr 0` drop → `scr 1` 7t stick → `scr 2` 30t blink), `220` KnightMan (`21`: `scr 0` 13t swing → `impact 93` → `scr 1` 18t retract), `221` MagnetMan (`19`), `223` SnakeMan (`23`: `scr 0` 19t sprout → `scr 1` accelerating lunge), `226` ColorMan (`29`: `scr 0` 3t open → `scr 1` hold + 15t → `scr 2` 3t close), `235`/`244` HeatGuts/Navi-F (`24`: `scr 0` 10t → `scr 1` loop across arena-relative `impact 95` → `scr 0` 10t).
  - `obj[10]` / `obj[8]` / `obj[4]` Navis: `229` BeastMan (`obj8[9]` 3× `cat 2 sub 87` using `0x08146084 = [0, 1, 2]` + `impact 131`), `230` PlantMan (`obj10[11]`: `scr 0` 9t → `scr 1` + `obj8[8]` + `impact 128` + 15t → `scr 2` 9t), `236`/`247` ElecTeam/Navi-E (`obj10[1]`), `237`/`246` WoodShield/Navi-W (`obj10[2]` param 1: `scr 0` 11t → `scr 1` loop across 56t impact → `scr 2` 5t), `238`/`245` AquaCustom/Navi-A (`obj4[4]`), `239..=243` NormNav1..5 (ROM anim `[2, 0, 0, 0]` → Action 2 `obj4[0]` muzzle `cat 2 sub 5` + `impact 2`, SFX `164`).
