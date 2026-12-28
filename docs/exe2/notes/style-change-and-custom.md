# EXE2 Style Change, Buster/Charge Shots, Folder Rules & Custom `ADD`

Verified by disassembly of both `AE2E` (US) and `AE2J` (JP).

## 1. Style Change Encoding, Storage & Switching

### Active Style Byte (`[0x02000DC1]`)

Unpacked in `NaviStatsInit` (`0x0801114C` US / `0x08010FF0` JP) and `BattlePostVictoryStyleCheck` (`0x0801142A` US / `0x080112B6` JP):

```text
bit 7..6 : style_level (0 = Lv.1 / V1, 1 = Lv.2 / V2, 2 = Lv.3 / V3)
bit 5..3 : style_type  (0..5)
bit 2..0 : element     (0..4)

style_byte = (style_level << 6) | (style_type << 3) | element
```

| `style_type` (`bits 5..3`) | Style Name | `element` (`bits 2..0`) | Element Name | Weakness (`2×` Damage Taken) |
| :---: | :--- | :---: | :--- | :--- |
| `0` | **Normal** (`0x00`) | `0` | **Null** | None |
| `1` | **Guts** | `1` | **Elec** | Wood (`4`) |
| `2` | **Custom** | `2` | **Heat** | Aqua (`3`) |
| `3` | **Team** | `3` | **Aqua** | Elec (`1`) |
| `4` | **Shield** | `4` | **Wood** | Heat (`2`) |
| `5` | **HubStyle (`サイトスタイル`, `0x28`)** | — | *(HubStyle is always `element = 0` Null)* | — |

- **Normal (`0x00`)** and **HubStyle (`0x28` = `(0 << 6) | (5 << 3) | 0`)** always have `element = 0` (Null) and `style_level = 0`, and **never level up** (`0x08011456`: skips Style EXP/leveling when `style_type == 0` or `style_type == 5`).

### Inventory Storage & 2-Style Ownership Cap

- Owned Styles are stored in `KeyItemInventory` (`0x02000E80`) at item ID:
  $$\text{item\_id} = \text{0x80} + 5 \times \text{style\_type} + \text{element}$$
  where the byte value (`0..3`) is `0` if unowned or `1..3` for `Lv.1..Lv.3`:
  - `0x80`: Normal (`1`, initialized at New Game `0x08024722` — **always owned and selectable**).
  - `0x86..0x89`: Elec/Heat/Aqua/Wood Guts.
  - `0x8B..0x8E`: Elec/Heat/Aqua/Wood Custom.
  - `0x90..0x93`: Elec/Heat/Aqua/Wood Team.
  - `0x95..0x98`: Elec/Heat/Aqua/Wood Shield.
  - **`0x99` (`153`)**: **HubStyle** (`0x80 + 5*5 + 0 = 0x99`, stored with value `1`).
- **Ownership Limit (`CountOwnedStyles` `0x080247A8` US / `0x080246A4` JP)**: Counts non-zero entries across `0x81..=0x99`. MegaMan can hold **at most `2` non-Normal Styles total** (`0x08012408: cmp r0, #2`). Because the active non-Normal Style occupies one of those `0x81..=0x99` slots, MegaMan has **Normal + up to 2 non-Normal Styles** (1 active + 1 alternate non-Normal Style; earning a 3rd prompts trading/replacing one of the 2 owned Styles).
- **Pre-Battle Switching Only (`0x080297D0..0x0802989A`, `0x08029E5C` US / `0x08029D1C` JP)**:
  - Style switching is **strictly pre-battle** via the PET `MegaMan` status menu. There is **no** Style/Form switch UI in the Custom Screen.
  - Reverting to `Normal` (`0x80`) is always available unless blocked by folder Navi count: when switching **from** `Team` (`3`) or `HubStyle` (`5`) **to** `Normal`/`Guts`/`Custom`/`Shield`, `PetCheckCanSwitchStyle` (`0x08029E5C`) counts Navi chips in the equipped folder and **rejects the switch** if the folder contains `> 5` Navi chips.

---

## 2. Exact Per-Style Mechanics

Verified in `RecalcEffectivePlayerStats` (`0x080248D0` US / `0x080247CC` JP), `BattleInit` (`0x08004D9E` US / `0x08004D9A` JP), `BattleMegaManInit` (`0x08085004` US / `0x08084DAC` JP), `BattleMegaManHitReaction` (`0x08085BA4` US / `0x08085932` JP), and `CheckShieldStyleGuardInput` (`0x08089230` US / `0x08088FA4` JP):

| Style (`style_type`) | MaxHP | Buster Attack (Uncharged) | Buster Rapid | Charge Shot | Starting Custom Hand | Folder Navi Limit | SuperArmor | FirstBarrier | `B + Back` Guard |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Normal (`0`)** | `100%` | `1×` (`1..5`) | Lv.1..5 | `MegaBstr` (`5×`: `5..25`; **no charge at Charge Lv.1**) | **5** | **5** | No | No | No |
| **Guts (`1`)** | `100%` | **`2×` (`2,4,6,8,10`)** | **Forced Lv.1** | Elemental (`V1/V2/V3`) | **5** | **5** | **Yes** | No | No |
| **Custom (`2`)** | `100%` | `1×` (`1..5`) | Lv.1..5 | Elemental (`V1/V2/V3`) | **7** | **5** | No | No | No |
| **Team (`3`)** | `100%` | `1×` (`1..5`) | Lv.1..5 | Elemental (`V1/V2/V3`) | **5** | **8** | No | No | No |
| **Shield (`4`)** | `100%` | `1×` (`1..5`) | Lv.1..5 | Elemental (`V1/V2/V3`) | **5** | **5** | No | **1-hit Barrier** | **Yes (26f block)** |
| **HubStyle (`5`)** | **`50%` (`>> 1`)** | **`2×` (`2,4,6,8,10`)** | **Forced Lv.1** | `MegaBstr` (`5×`: **`10,20,30,40,50`**; **no charge at Charge Lv.1**) | **10** | **8** | **Yes** | **1-hit Barrier** | **Yes (26f block)** |

### Key Implementation Details Verified from ROM

1. **Guts & HubStyle Rapid Penalty (`0x080248EC..0x080248FA`)**: Both `Guts` (`1`) and `HubStyle` (`5`) double effective uncharged Buster Attack (`(raw_atk + 1) * 2 - 1` → `2, 4, 6, 8, 10`) **and overwrite effective Rapid to `0` (Lv.1)** regardless of installed `PowerUP`s (no `B`-mashing Guts MachineGun exists in EXE2).
2. **SuperArmor (`0x08085C88` US / `0x08085A14` JP)**: `u8[6] = {0, 1, 0, 0, 0, 1}`. Suppresses hit-flinch and knockback (`0x08085C1E..0x08085C28`), preventing chip interruption; paralysis (`hit_reaction == 3` at `0x08085C08`) still stuns.
3. **Shield & HubStyle FirstBarrier (`0x080850F0..0x08085100`, `0x0808353E`)**: Sets `[Collision + 0x06] = 4` (`Barrier` visual). In `BarrierDamageCheck` (`0x080834FE` US / `0x08083332` JP), state `4` is a **1-hit Barrier** (not a 10 HP barrier): it absorbs a single hit of **any** nonzero damage and immediately breaks (`[col + 0x06] = 0`).
4. **Shield & HubStyle `B + Back` Guard (`0x08085A9C`, `0x08089230`, `0x08089254`, `0x080873CA`)**:
   - Pressing `B` sets an `8`-frame buffer `[NaviStats + 0x11] = 8` (`0x08085AD8`, persists even after `B` is released: frames `1..=8` inclusive); **newly pressing** `Back` (`Left` = `0x20` for Side 0, `Right` = `0x10` for Side 1; checked against `pressed` `[+0x22]`, NOT held `[+0x20]`, at `0x08085AB8`) sets `[NaviStats + 0x10] = 1`.
   - When both are non-zero in `Shield` (`4`) or `HubStyle` (`5`), `CheckShieldStyleGuardInput` raises request bit `0x08` and clears `[+0x10..+0x11]`. In `MegaManFireWeaponDispatch` (`0x08089254`), dispatch priority is **`Charge Shot (0x04) > Chip (0x02) > Shield Guard (0x08) > Uncharged Buster (0x01)`** — so releasing `B` and pressing `Back` on the same frame triggers **Guard**, not Buster.
   - MegaMan executes `Chip 111` (`Guard`) with `sub = 2` (`0x080873FA`): spawns `0c-03` **anim `3`** pal `0` (`gGuardShieldAttachTable[2] = 0x0C030380` vs `Guard` battle chip `sub = 0` `[0] = 0x0C030080` anim `0`), sets guard flag `[col + 0x05] |= 0x04` for **`26` frames** (`0x1A`), then clears guard, spawns the **`8`-frame fade effect** `Effect00[0x36]` (`gGuardShieldFadeEffectTable[2] = 0x36` → `0c-03` **anim `5`**, vs `Guard` chip `0x29` → `0c-03` anim `2`, `7`f), and **immediately unlocks movement/action/charge (`action_gate |= 0x07` at `0x08087520`)** while the `6`-frame fade wait counts down.
   - Unlike the `Guard` battle chip (`sub = 0`, which spawns a `40`-damage ShockWave on block), `sub = 2` performs a **pure block** (deals **no** reflected attack and restores **no** HP).
5. **HubStyle MaxHP Halving (`0x0802490A..0x08024918`)**: Applied directly in `RecalcEffectivePlayerStats` (`effective_max_hp = raw_max_hp >> 1`, clamping `cur_hp <= effective_max_hp`), so MegaMan's MaxHP is already halved (`50..=500`) on the PET menu, overworld, Link Battle init packet, and battle start.
6. **Elemental Terrain Interactions (`0x0808311C`, `0x08084250`)**:
   - **Aqua Style (`element == 3`) still slides on Ice panels**: `ActorConveyorIceAndWindPushUpdate` (`0x0808311C` US / `0x08082F54` JP) checks only `0x0800` Ice flag and panel occupancy — there is no Aqua element exemption in EXE2 (Aqua Ice-slide immunity was introduced in EXE3).
   - **Heat Style (`element == 2`)**: Immune to Lava (`0x1000`) step hazard and does **not** extinguish the Lava panel (`0x08084278`).
   - **Wood Style (`element == 4`)**: Standing on Grass (`0x0400`) heals `+1` HP every `11` frames when `[gBattleState + 0x19] == 0` (`0x080842CE`, `0x08005AA6`).

---

## 3. HP Memories, PowerUPs, Buster & Elemental Charge Shots

### HP & PowerUPs (`0x080247F2`, `0x080298D4` US / `0x08029794` JP)

- **HP**: Base `100` HP + `20 × HPMemory` (`KeyItem 0x60`, max `45` → **`1000` MaxHP**; **`500` MaxHP** in HubStyle).
- **PowerUP (`KeyItem 0x61`)**: Upgrades `Attack` (`1..=5`), `Rapid` (`1..=5`), or `Charge` (`1..=5`), stored `0`-based (`0..=4`) at `0x02001128..0x0200112A`.
  - **Flat Cost**: `PetUpgradeBusterStat` (`0x0802994E`) calls `SubKeyItemCount(0x61, 1)` for every upgrade regardless of current level. Each stat takes `4` `PowerUP`s to reach Lv.5, so **only `12` `PowerUP`s total** max all three stats to **`5 / 5 / 5`**.

### Charge Timer Table (`0x08089380` US / `0x080890F4` JP)

Holding `B` first counts a **`10`-frame** startup (`[NaviStats + 0x2C] == 10` at `0x08085A0A`), then adds `inc = ChargeSpeedTable[element][charge_idx]` per frame to `u16` `[NaviStats + 0x28]` until it saturates at `0xFFFF` (`ceil(65535 / inc)` charge frames; releasing early fires a `1×` uncharged shot):

| Style Element (`element`) | Charge Lv.1 (`0`) | Charge Lv.2 (`1`) | Charge Lv.3 (`2`) | Charge Lv.4 (`3`) | Charge Lv.5 (`4`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`0` Null (Normal & HubStyle)** | **Cannot charge (`inc=0`)** | `161f` (`171f` total, `inc=409`) | `131f` (`141f` total, `inc=504`) | `101f` (`111f` total, `inc=655`) | `61f` (`71f` total, `inc=1092`) |
| **`1` Elec** | `171f` (`181f`, `inc=385`) | `141f` (`151f`, `inc=468`) | `121f` (`131f`, `inc=546`) | `101f` (`111f`, `inc=655`) | `81f` (`91f`, `inc=819`) |
| **`2` Heat** | `131f` (`141f`, `inc=504`) | `111f` (`121f`, `inc=595`) | `91f` (`101f`, `inc=728`) | `71f` (`81f`, `inc=936`) | `51f` (`61f`, `inc=1310`) |
| **`3` Aqua** | `111f` (`121f`, `inc=595`) | `91f` (`101f`, `inc=728`) | `71f` (`81f`, `inc=936`) | `51f` (`61f`, `inc=1310`) | `31f` (`41f`, `inc=2184`) |
| **`4` Wood** | `161f` (`171f`, `inc=409`) | `131f` (`141f`, `inc=504`) | `101f` (`111f`, `inc=655`) | `71f` (`81f`, `inc=936`) | `51f` (`61f`, `inc=1310`) |

*(Normal and HubStyle explicitly branch past charging when `charge_idx == 0` at `0x080859EC..0x080859F8`, whereas Elemental Styles can charge even at Charge Lv.1.)*

### Charge Shot Attacks & Damage Formulas (`0x08089254` US / `0x08088FC8` JP)

- **`Shadow` Chip Override (`0x08089266`)**: While `Shadow` body status (`0x80`) is active, **every** Style's Charge Shot overrides to `Chip 32` (`StepSwrd`) for **`80` Null** damage.
- **Normal & HubStyle (`element == 0`)**: Fires `MegaBstr` (`Chip 0`, `0x080864CE`, SFX **`0x6E`** for both uncharged and charged shots) with fixed-point multiplier **`5×`** (`0x00050000` at `0x08085A98`):
  - **Open-panel recovery scan (`BusterScanOpenPanels` `0x08085988`)**: Scans ahead using side-specific `gBusterOpenPanelMasks` (`0x080859C8`: `[0] = 0x1A000000`, `[1] = 0x2C000000` — stopping on opposing Navis/obstacles and neutral obstacles while ignoring own-side obstacles) and indexes `BusterRapidDelayTable` (`0x080893D4`) by `[rapid_lv][open_panels]` while movement (`action_gate |= 0x01`) is unlocked and attack requests (`0x0F`) are cleared every frame.
  - **`10`-frame arm-raised `HOLD` (`0x0C`, `0x080865B0..0x080865D2`)**: When recovery finishes naturally, `0x080865B4` applies `MegaManSetMinChipLockout(10)`, sets `action_gate |= 0x02` (`0x080865B8`), and holds the buster arm up for `10` frames (`[r5 + 0x22] = 10`, chaining rapid Buster presses in-place or preserving B-charge) before exiting via `0x080891D2`.
  - **Normal Style**: `5 × Attack` = **`5, 10, 15, 20, 25`** Null damage (Charge Lv.2..5).
  - **HubStyle**: `5 × (2 × Attack)` = **`10, 20, 30, 40, 50`** Null damage (Charge Lv.2..5).
- **Elemental Styles (`element == 1..4`)**: **Ignore Buster `Attack` level completely** and look up damage strictly by **`style_level` (`0 = V1, 1 = V2, 2 = V3`)**:

| Element | Chip Dispatched | Damage (`V1 / V2 / V3`) | Range / Coverage / Status Effects |
| :--- | :--- | :---: | :--- |
| **`1` Elec** | `Chip 65` (`ZapRing1`, `sub=0`, `0x08087244`) | **`10 / 20 / 30`** (`0x080872B4`) | `1`f startup, `20`f hold, `0`f A-lockout; arm `0c-2b`, ring `10-06` (`Atk16`, `sub=0` speed **`8` px/f** at `0x080A7D0C[0]`, `hit_mod=0`); inflicts **`90`-frame paralyze** (`0x5A` via `0x0808309C`); `2×` on Ice panels or vs Aqua |
| **`2` Heat** | `Chip 266` (Flamethrower, `0x08087058`) | **`50 / 70 / 100`** (`0x080870BC`) | Arm `0c-24` (`anim 0→1`), flame `0c-25` (`Atk0C`, `r4 = 0x1E03`, `hit_mod=3`): each of **`3` panels ahead** starts with `CollisionDisableActive` (`0x080A6D96`) for its `6`f spawn anim before enabling hitbox & chaining; `30`f lock + **`30`f A-lockout** (`0x08087130`); `2×` on Grass or vs Wood |
| **`3` Aqua** | `Chip 8` (`Bubbler`, `sub=4`, `0x080866C0`) | **`30 / 40 / 50`** (`0x08086734`) | Straight-row shot (`Atk02`, `hit_mod=0` at `0x080A5CF2`, unchanged by burst `0x080A5DA8..0x080A5DEC` — no flinch / no mercy flash) that splashes **`1` panel behind** the hit target (`0c-08` burst, `sub & 3 == 0` at `0x080A5DB6`); **does not crack panels**; `15`f recovery + **`15`f A-lockout** (`0x0808677A`); `2×` vs Heat |
| **`4` Wood** | `Chip 62` (`Twister`, `sub=1`, `0x08087D1A`) | **`10 / 15 / 20` × `8` hits** (`80 / 120 / 160`, `0x08087D8C`) | Arm `0c-18` (`anim 0→1→2→3`), spawns `Atk49` (`0x080AE8D8`, `0c-2e` `anim 0 pal 3`) **`2` panels ahead** (`x + 2*dir`) for `32`f, re-arming hitbox every `4`f (`8` hits with **`hit_mod = 1` = flinch without mercy invincibility**, `0x080AE956` → `0x0808438E[1] = 0x01`); **`8`f A-lockout** (`0x08087E54`); **no** Grass/Sand bonus in EXE2; `2×` per hit vs Elec |

---

## 4. Folder Legality, `*` Wildcard Selection & Custom `ADD`

### Folder Legality (`0x08025644`, `0x08027BA8`, `0x08028040` US)

1. **Folder Size**: Exactly **`30`** chips (`3` folders stored at `0x02000AB0`).
2. **Same-Chip Copy Limit (`0x080280B2..0x080280CE`)**: At most **`5` copies of the same `chip_id`** (regardless of code) for **all** chips — **including Navi chips** (e.g., `5× GutsMan V3` is legal in EXE2; there is no 1-per-Navi-ID restriction).
3. **Total Navi Chip Limit (`0x08025644`, `0x08028090`)**: Counts chips with `ChipData[+0x0B] & 0x04 != 0` (`62` Navi chips: `194..=250` and `261..=265`):
   - **Normal / Guts / Custom / Shield**: max **`5`** Navi chips total.
   - **Team (`3`) / HubStyle (`5`)**: max **`8`** Navi chips total.
4. **Regular Chip (`0x08027BA8`)**: `RegMB` = `4..=50` MB (`[0x02000DD7]`). Any folder slot (`0..29`) with `ChipData[+0x0A] (MB) <= RegMB` can be set as the Regular chip (guaranteed in slot `0` of the shuffled battle deck `0x02005EC0`), **including Navi chips** if their MB fits.

### Custom Screen Chip Selection & `*` Code Rules (`0x0800BA2E` US / `0x0800B8EE` JP)

- **Turn Queue Cap**: Up to **`5`** chips may be selected per turn (`[0x0200EEF6] <= 5`), regardless of whether the Custom hand holds `5`, `7`, or `10` chips.
- **2-Bit Mode Mask (`mode_mask` in `[0x0200EF4C + i]`, `eff_code` in `[0x0200EF51 + i]`)**:
  - The 1st selected chip sets `mode_mask = 0b11` (both `bit 0` = Same-ID and `bit 1` = Same-Code modes open) and `eff_code = chip.code` (`0..25` = `A..Z`, `26` = `*`).
  - Each subsequent candidate `(cand_id, cand_code)` computes `m = 0`:
    - If `cand_id == prev_id`: `m |= 0b01`.
    - If `cand_code == 26 ('*')`: `cand_eff_code = prev_eff_code`, `m |= 0b10`.
    - Else if `prev_eff_code == 26 ('*')` or `cand_code == prev_eff_code`: `cand_eff_code = cand_code`, `m |= 0b10`.
    - New mask = `m & prev_mode_mask`. The chip is selectable iff `(m & prev_mode_mask) != 0`.
  - **Consequences**:
    - `*` matches any single code (`Cannon A + HiCannon * + M-Cannon A` keeps `bit 1` open).
    - Selecting `Cannon A + Cannon *` keeps **both** bits (`0b11`) open (`eff_code = A`), so either `Cannon B` (`0b01`) **or** `HiCannon A` (`0b10`) may follow.
    - Once two different concrete codes of the same chip are selected (`Cannon A + Cannon B` → `mode_mask = 0b01`), `*` of a **different** chip ID (`HiCannon *` → `m = 0b10`) is **rejected** (`0b01 & 0b10 == 0`).

### Custom Screen `ADD` Button Mechanics (`0x0800BB3C`, `0x0800B09C` US / `0x0800B9FC`, `0x0800AF5C` JP)

1. **Enable Condition (`CustomIsAddEnabled` `0x0800BB3C`)**:
   - **`selected_count >= 1`** (`1..=5` chips currently selected; `ADD` is **greyed out / disabled** when `selected_count == 0`) **AND**
   - **`hand_size <= 9`** (`[0x0200EEF9] <= 9`; `ADD` is **disabled** at `10` slots, so **HubStyle can never use `ADD`**).
2. **Execution (`CustomExecuteAdd` `0x0800B09C`)**:
   - Calls `0x0800C3D4`: marks **only the `K` (`1..=5`) selected chips** as `0xFF` in `gBattleDeck` (`0x02005EC0`) and compacts `gBattleDeck` leftwards. **Unselected chips in the hand are NOT discarded** — they remain at the front of `gBattleDeck` and reappear in next turn's hand.
   - Updates `[gBattleState + 0x0E]` (`[0x02004EEE]`):
     $$\text{hand\_size} = \min(10,\ \text{hand\_size} + K)$$
   - Clears the turn chip queue (`selected_count = 0`, MegaMan fights the turn with `0` chips).
3. **Permanent Duration**: `[0x02004EEE]` is initialized **only once at battle start** (`0x08004DB2`: `5` base, `7` Custom Style, `10` HubStyle) and is **never reset between turns**. Every `ADD` **permanently** expands MegaMan's Custom Screen hand size (up to `10` slots) for the **entire remainder of the battle**.
