# EXE1 Battle Chips — Verified ROM Reference (Standard / Navi / Program Advance / Unused)

> **Reference ROMs**: `AREE` (*Mega Man Battle Network* US, rev 0, primary baseline) and `AREJ` (*Rockman EXE* JP, rev 0). Every static field (`codes`, `element`, `attack`, `family`, `sub`, `rarity`, `library_num`), dispatch target (`gMegaManChipActionJumpTable`, `gDimmingChipJumpTable`, Pool 1/2/3 jump tables), frame count, `ColAttr` mask, sprite index, and M4A SFX ID below was verified via Thumb-1 disassembly and binary table inspection of `ChipTable` (`0x08007D70` US / `0x08007D3C` JP).
> **Scope**: All **240** `ChipTable` entries (`0..=239` / `0x00..0xEF`): `0` (`Buster`), **176** playable chips (`127` Standard + `49` `V1..V3`/Bass Navi chips matching Library `1..=176`), **36** Program Advances (`202..=237`), and **27** unused `XX` slots (`26` with `family_idx == 63` plus `144: XX` in `family_idx == 8`).

---

## 1. Weapon & Offense Families (Batch 3A: `59` Chips — `family_idx` `1..5, 8..9, 17..19, 23, 25..26, 28..29`)

### 1. Core Dispatch Anchors, Engine Rules & Shared Pools

| Table / Routine | `AREE` (US) | `AREJ` (JP) | Structure / Role |
| :--- | :--- | :--- | :--- |
| `ChipTable` | `0x08007D70` | `0x08007D3C` | `0x1C`-byte entries: `+0x00..04` codes (`0..25`=`A..Z`, `255`=`-`), `+0x05` element (`0`=Null, `1`=Elec, `2`=Fire, `3`=Aqua, `4`=Wood), `+0x06` `family_idx << 2`, `+0x07` `subfamily`, `+0x08` rarity, `+0x09` library #, `+0x0A` `u16` sort key, `+0x0C` `u16` attack, `+0x0E` `u16` pad, `+0x10..0x18` icon/art/pal pointers |
| `em00atkJumpTable` | `0x08057698` | `0x08057440` | `Act00_MegaMan` attack state handlers indexed by `family_idx * 4` (`Act00_Chip01_Buster`..`Act00_Chip29_Gaia`) |
| `gAttackJumpTable` | `0x08003504` | `0x080034F4` | Pool 2 Attack object jump table (`Atk00`..`Atk50` projectiles, hitboxes, overlays, and destructible summons) |
| `gEffectJumpTable` | `0x0800382C` | `0x0800381C` | Pool 3 Effect object jump table (`Fx00`, `Eff04`, `Eff05`, `Eff07`) |
| `ColAttr` | `0x080010F4` | `0x080010E4` | `(u32 side0, u32 side1)` collision mask pairs (`0x00..0x33`) |
| `SpritePointersList` | `0x08012690` | `0x08012614` | Flat `345`-entry sprite table; `LoadSprite(1, id)` (`0x08002420`) sets `spr[+0x04]=1`, selecting `0x14`-byte frame descriptors (`+0x10` delay, `+0x12` flags: `0x01`/`0x02` cues, `0x40` loop, `0x80` end) |
| `PanelCrackOrBreak` | `0x08001520` | `0x08001510` | Cracks solid panel (`gPanelGrid |= 0x04`); if already cracked and unobstructed (`!(flags & 0x02000C30)`), breaks panel to hole (`flags &= ~0x01`) |
| `PlaySFX` | `0x08000668` | `0x08000658` | Calls `m4aSongNumStart` while preserving `r10` |

#### Key EXE1 Batch 3A System Mechanics

1. **Sprite Frame Timing & Cue Bits (`0x08002344..0x08002604`)**:
   - `Sprite_GetAnimFlags` (`0x080025EC`) masks off `0xC0` whenever `delay > 0` (`spr[+0x02] != 0`) and returns raw `flags` only on the last tick of a frame (`delay == 0`). When `Act00` does not call `Sprite_Tick` in init, frame `0` with `delay=D` hits `delay==0` on tick `D-1` and advances on tick `D` (cues `0x01`/`0x02` therefore trigger on the last tick of their tagged frame).
   - `Sprite_SetHFlip` (`0x0800272A`) receives `obj[+0x16]` (`0` = right-facing `side=0`, `1` = left-facing `side=1`) for MegaMan overlays (`Atk00`) or `1 ^ side` / `side` per projectile sprite's native orientation. MegaMan (`Spr 0`) uses palette `0` on `side=0` and palette `4` on `side=1` (`0x08057554`).
2. **Collision Attribute Bits Used by Batch 3A (`ColAttr` & `CheckCollision` `0x08002CEC`)**:
   - Alliance targeting bits: `0x0040` (`w0` / `side=0`) hits `side=1` hurtboxes (`ColAttr[10] w1 = 0x00028850`); `0x0080` (`w1` / `side=1`) hits `side=0` hurtboxes (`ColAttr[10] w0 = 0x000288A0`); `0x0010`/`0x0020` hit shared/friendly targets (`ColAttr[25, 27]` `0x50`/`0xA0`/`0xA8`).
   - `bit3` (`0x0008`, `ColAttr[3, 27, 45]`): non-mercy/continuously checkable hit bit in collision pairs; `bit11` (`0x0800`, `ColAttr[2]`): solid obstacle / enemy presence mask tested against `gPanelGrid` (`0x0820` side 0, `0x0810` side 1).
   - `bit12` (`0x1000`, `ColAttr[35]` `0x9040`/`0xA080`): push `+1` column (`0x08001714` returns `4` px/f velocity toward defender's back).
   - `bit14` (`0x4000`, `ColAttr[24, 51]`): **Break / Guard-pierce** flag (`Howitzer`, `Gaia` `Atk19`).
   - `bit15` (`0x8000`, `ColAttr[35, 51]`): hard knockback/flinch trigger (`Act00` `0x0805703E` knocks `-1` col, `vx=-10` px/f, `vz=+1.25` px/f; present on both `ColAttr[10]` sides).
   - `bit23` (`0x00800000`, `ColAttr[45]` `0x00800048`/`0x00800088`): `RingZap`/`Thunder` flag; on `Act00` (`0x08056FCA`), triggers `Act00_SetDrain` (`0x080574E0`, `600`f Drain aura `Spr 263` dealing `10` dmg/step), whereas standard enemies (`0x08059DBE`, `0x0805C74A`, `0x0805D6D2`, `0x0805E8AA`) test `CheckCollisionWrapper(10) != 0`, apply `CalcEnemyElementDamage` (`0x08002E9C`), and branch to hit-flinch when single-hit damage meets threshold (`30` or `60`).
   - `Atk[0x18]` (`0x08071848`): raw-mask `1`-panel box (`r4` written directly to `col[+0x0C]`), dies immediately if panel matches `0x0820`/`0x0810` or timer expires (`RingZap`, `Hammer`).
   - `Atk[0x19]` (`0x0807190C`): `ColAttr`-indexed box (`byte0`=hit `Fx00` ID, `byte2`=`ColAttr` for `col`, `byte3`=`ColAttr` for `CheckCollisionWrapper` break-on-contact, `duration = obj[+0x1C]`); on hit calls `SpawnElementalHitSpark(byte0)` (`0x0800168A`: spawns `Fx00[25 + elem]` if `elem != 0`, else `Fx00[byte0]`, overriding to `Fx00[2]` `Spr 212` if `gPanelGrid & 0x40000`).
3. **Shared Helper Pool Objects**:
   - `Atk[0x00]` (`SpawnAtk00_BusterOverlay`, `0x0806F5A4`): synced chip-weapon visual overlay attached to `Act00`; packs `r4 = (spr_id << 16) | (anim << 8) | flags_pal` (`[+0x04]` low nibble `pal`, bit `0x80` disables auto-free on anim end).
   - `Fx[0x00]` (`0x0807B474` / `SpawnFx00_PanelVisual` `0x0807B5E8`): 4-byte `Fx00_Table` (`0x0807B4E4`) `{u16 spr, u16 anim}` visual sparks/muzzle flashes (`0x0807B4B6` sets palette from `obj[+0x5] & 0x0F`, while `0x0807B4BE` loads `u16` at `+0x02` into `Sprite_SetAnim`). Key Batch 3A entries: `[1]=211 a0`, `[2]=212 a0`, `[3]=109 a1`, `[6]=216 a1`, `[7]=217 a0`, `[8]=217 a1`, `[9]=218 a0`, `[12]=120 a0`, `[13]=127 a0`, `[15]=231 a0`, `[19]=231 a4`, `[24]=245 a0`, `[25]=248 a0`, `[26]=250 a0` (Elec), `[27]=249 a0` (Fire), `[28]=251 a0` (Aqua), `[29]=252 a0` (Wood), `[43]=245 a1`.

---

### 2. Batch 3A Complete 59-Chip Master Table

| ID | EN Name | JP Name | Fam | Sub | Elem | Dmg | Codes | RAR | Lib | Handler / Spawned Objects |
| :---: | :--- | :--- | :---: | :---: | :--- | :---: | :--- | :---: | :---: | :--- |
| `0` | `Buster` | `バスター` | `1` | `0` | `Null` | `9999` | `-` | `0` | `255` | `Act00_Chip01_Buster` → `Atk[0x12]` (`sub=1..3`) |
| `1` | `Cannon` | `キャノン` | `2` | `0` | `Null` | `40` | `ABCDE` | `0` | `1` | `Act00_Chip02_Cannon` → `Atk[0x00]`, `Fx[0x00]`, `Atk[0x12]` (`sub=0`) |
| `2` | `HiCannon` | `ハイキャノン` | `2` | `1` | `Null` | `80` | `FGHIJ` | `1` | `2` | `Act00_Chip02_Cannon` → `Atk[0x00]`, `Fx[0x00]`, `Atk[0x12]` (`sub=1`) |
| `3` | `M-Cannon` | `メガキャノン` | `2` | `2` | `Null` | `120` | `KLMNO` | `2` | `3` | `Act00_Chip02_Cannon` → `Atk[0x00]`, `Fx[0x00]`, `Atk[0x12]` (`sub=2`) |
| `4` | `Sword` | `ソード` | `3` | `0` | `Null` | `80` | `BKLPS` | `0` | `13` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `5` | `WideSwrd` | `ワイドソード` | `3` | `1` | `Null` | `80` | `CKMNS` | `0` | `14` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `6` | `LongSwrd` | `ロングソード` | `3` | `2` | `Null` | `80` | `DENOS` | `1` | `15` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `7` | `LilBomb` | `スモールボム` | `4` | `0` | `Null` | `50` | `BDGOT` | `0` | `10` | `Act00_Chip04_BombQuake` → `Atk[0x0A]` (`sub=0`) → `Eff[0x04]` |
| `8` | `CrosBomb` | `クロスボム` | `4` | `1` | `Null` | `70` | `BDHJL` | `1` | `11` | `Act00_Chip04_BombQuake` → `Atk[0x0A]` (`sub=1`) → `Eff[0x04]` |
| `9` | `BigBomb` | `ビッグボム` | `4` | `2` | `Null` | `90` | `BGOST` | `3` | `12` | `Act00_Chip04_BombQuake` → `Atk[0x0A]` (`sub=2`) → `Eff[0x04]` |
| `10` | `Spreader` | `スプレッドガン` | `5` | `0` | `Null` | `30` | `HIJKL` | `1` | `6` | `Act00_Chip05_Spread` → `Fx[0x00]`, `Atk[0x0C]` → `Atk[0x13]` |
| `11` | `Bubbler` | `バブルスプレッド` | `5` | `1` | `Aqua` | `50` | `AKLPS` | `0` | `7` | `Act00_Chip05_Spread` → `Fx[0x00]`, `Atk[0x0C]` → `Atk[0x13]` |
| `12` | `Heater` | `ヒートスプレッド` | `5` | `2` | `Fire` | `70` | `CFGKO` | `1` | `8` | `Act00_Chip05_Spread` → `Fx[0x00]`, `Atk[0x0C]` → `Atk[0x13]` |
| `13` | `MiniBomb` | `ミニボム` | `4` | `3` | `Null` | `50` | `CEJLP` | `0` | `9` | `Act00_Chip04_BombQuake` → `Atk[0x0A]` (`sub=3`) → `Eff[0x04]` |
| `14` | `Shotgun` | `ショットガン` | `5` | `3` | `Null` | `30` | `KMNQR` | `0` | `4` | `Act00_Chip05_Spread` → `Fx[0x00]`, `Atk[0x0C]` → `Atk[0x13]` |
| `15` | `CrossGun` | `クロスガン` | `5` | `4` | `Null` | `30` | `CEFJK` | `0` | `5` | `Act00_Chip05_Spread` → `Fx[0x00]`, `Atk[0x0C]` → `Atk[0x13]` |
| `16` | `ShokWave` | `ショックウェーブ` | `8` | `0` | `Null` | `60` | `CKLNP` | `0` | `23` | `Act00_Chip08_Wave` → `Atk[0x00]`, `Atk[0x0E]` (`sub=4`) |
| `17` | `SoniWave` | `ソニックウェーブ` | `8` | `1` | `Null` | `80` | `CDJMS` | `1` | `24` | `Act00_Chip08_Wave` → `Atk[0x00]`, `Atk[0x0E]` (`sub=5`) |
| `18` | `DynaWave` | `ダイナウェーブ` | `8` | `2` | `Null` | `100` | `CEMSR` | `2` | `25` | `Act00_Chip08_Wave` → `Atk[0x00]`, `Atk[0x0E]` (`sub=6`) |
| `19` | `FireTowr` | `フレイムタワー` | `9` | `0` | `Fire` | `100` | `EFLMT` | `1` | `26` | `Act00_Chip09_TowerPunch` → `Atk[0x00]`, `Atk[0x10]` (`sub=1`) → `Eff[0x05]` (`3`) |
| `20` | `AquaTowr` | `アクアタワー` | `9` | `1` | `Aqua` | `120` | `ACGHR` | `1` | `27` | `Act00_Chip09_TowerPunch` → `Atk[0x00]`, `Atk[0x10]` (`sub=2`) → `Eff[0x05]` (`4`) |
| `21` | `WoodTowr` | `ウッディタワー` | `9` | `2` | `Wood` | `140` | `BCHKN` | `1` | `28` | `Act00_Chip09_TowerPunch` → `Atk[0x00]`, `Atk[0x10]` (`sub=3`) → `Eff[0x05]` (`5`) |
| `22` | `Quake1` | `アースクェイク1` | `4` | `5` | `Null` | `90` | `AEHKQ` | `0` | `29` | `Act00_Chip04_BombQuake` → `Atk[0x23]` (`sub=0`) → `Atk[0x19]` |
| `23` | `Quake2` | `アースクェイク2` | `4` | `6` | `Null` | `120` | `BCIKQ` | `1` | `30` | `Act00_Chip04_BombQuake` → `Atk[0x23]` (`sub=1`) → `Atk[0x19]`, `Eff[0x04]` |
| `24` | `Quake3` | `アースクェイク3` | `4` | `7` | `Null` | `150` | `CDHMQ` | `2` | `31` | `Act00_Chip04_BombQuake` → `Atk[0x23]` (`sub=2`) → `Atk[0x19]`, `Eff[0x04]` |
| `25` | `FireSwrd` | `フレイムソード` | `3` | `3` | `Fire` | `100` | `BFGNP` | `1` | `19` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `26` | `ElecSwrd` | `エレキソード` | `3` | `4` | `Elec` | `120` | `EGLOS` | `2` | `21` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `27` | `AquaSwrd` | `アクアソード` | `3` | `5` | `Aqua` | `150` | `AMNOP` | `2` | `20` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `28` | `GutsPnch` | `ガッツパンチ` | `9` | `3` | `Null` | `60` | `BHMNT` | `0` | `32` | `Act00_Chip09_TowerPunch` → `Atk[0x00]`, `Atk[0x19]` (`ColAttr[35]`) |
| `29` | `IcePunch` | `コールドパンチ` | `9` | `4` | `Aqua` | `80` | `BHMNT` | `1` | `33` | `Act00_Chip09_TowerPunch` → `Atk[0x00]`, `Atk[0x19]` (`ColAttr[35]`) |
| `30` | `FtrSword` | `ファイターソード` | `3` | `6` | `Null` | `100` | `BKLPS` | `2` | `16` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `31` | `Dash` | `ダッシュアタック` | `19` | `0` | `Null` | `50` | `BDGLO` | `0` | `34` | `Act00_Chip19_Dash` → `Atk[0x00]`, `Atk[0x19]` |
| `32` | `KngtSwrd` | `ナイトソード` | `3` | `7` | `Null` | `150` | `BCEGH` | `3` | `17` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `33` | `HeroSwrd` | `パラディンソード` | `3` | `8` | `Null` | `200` | `BDFIJ` | `4` | `18` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `37` | `TriArrow` | `トリプルアロー` | `17` | `0` | `Null` | `40` | `ABCDE` | `0` | `36` | `Act00_Chip17_TriArrow` → `Atk[0x00]`, `3× Atk[0x22]` (`20`f cadence) |
| `38` | `TriSpear` | `トリプルスピア` | `17` | `1` | `Null` | `50` | `FGHIJ` | `1` | `37` | `Act00_Chip17_TriArrow` → `Atk[0x00]`, `3× Atk[0x22]` (`14`f cadence) |
| `39` | `TriLance` | `トリプルランス` | `17` | `2` | `Null` | `60` | `KLMNO` | `3` | `38` | `Act00_Chip17_TriArrow` → `Atk[0x00]`, `3× Atk[0x22]` (`8`f cadence) |
| `40` | `Typhoon` | `タイフーン` | `28` | `0` | `Null` | `30` | `ABDEG` | `0` | `54` | `Act00_Chip28_Wind` → `Atk[0x00]`, `Atk[0x43]` (`25`f interval, `3` hits) → `Atk[0x19]` |
| `41` | `Huricane` | `ハリケーン` | `28` | `1` | `Null` | `30` | `GIJKL` | `1` | `55` | `Act00_Chip28_Wind` → `Atk[0x00]`, `Atk[0x43]` (`12`f interval, `5` hits) → `Atk[0x19]` |
| `42` | `Cyclone` | `サイクロン` | `28` | `2` | `Null` | `30` | `EFGHI` | `2` | `56` | `Act00_Chip28_Wind` → `Atk[0x00]`, `Atk[0x43]` (`8`f interval, `8` hits) → `Atk[0x19]` |
| `43` | `Howitzer` | `ホウガン` | `4` | `4` | `Null` | `150` | `ACGHO` | `3` | `35` | `Act00_Chip04_BombQuake` → `Atk[0x1B]` |
| `44` | `Thunder1` | `サンダーボール1` | `25` | `0` | `Elec` | `90` | `AEGHS` | `0` | `48` | `Act00_Chip25_Thunder` → `Atk[0x38]` (`sub=2`, `0.667` px/f) |
| `45` | `Thunder2` | `サンダーボール2` | `25` | `1` | `Elec` | `120` | `BCFIL` | `1` | `49` | `Act00_Chip25_Thunder` → `Atk[0x38]` (`sub=3`, `0.80` px/f) |
| `46` | `Thunder3` | `サンダーボール3` | `25` | `2` | `Elec` | `150` | `DFGKN` | `2` | `50` | `Act00_Chip25_Thunder` → `Atk[0x38]` (`sub=4`, `1.0` px/f) |
| `52` | `Hammer` | `ブレイクハンマー` | `18` | `0` | `Null` | `100` | `AFIMQ` | `1` | `66` | `Act00_Chip18_Hammer` → `Atk[0x00]`, `Atk[0x18]` / `Fx[0x00]` |
| `58` | `Ratton1` | `ラットン1` | `23` | `3` | `Null` | `80` | `ABCDE` | `0` | `39` | `Act00_Chip23_RattonWave` → `Atk[0x2D]` (`sub=3`) |
| `59` | `Ratton2` | `ラットン2` | `23` | `4` | `Null` | `100` | `FGHIJ` | `1` | `40` | `Act00_Chip23_RattonWave` → `Atk[0x2D]` (`sub=4`) |
| `60` | `Ratton3` | `ラットン3` | `23` | `5` | `Null` | `120` | `KLMNO` | `2` | `41` | `Act00_Chip23_RattonWave` → `Atk[0x2D]` (`sub=5`) |
| `112` | `RingZap1` | `エレキサークル1` | `26` | `1` | `Elec` | `100` | `GHMNP` | `0` | `51` | `Act00_Chip26_RingZap` → `Atk[0x37]` (`1` loop, `9` tiles) → `Atk[0x18]` |
| `113` | `RingZap2` | `エレキサークル2` | `26` | `2` | `Elec` | `100` | `CEGJL` | `1` | `52` | `Act00_Chip26_RingZap` → `Atk[0x37]` (`2` loops, `17` tiles) → `Atk[0x18]` |
| `114` | `RingZap3` | `エレキサークル3` | `26` | `3` | `Elec` | `100` | `ABORT` | `2` | `53` | `Act00_Chip26_RingZap` → `Atk[0x37]` (`3` loops, `25` tiles) → `Atk[0x18]` |
| `127` | `Gaia1` | `ガイアハンマー1` | `29` | `0` | `Null` | `100` | `CDLOT` | `2` | `45` | `Act00_Chip29_Gaia` → `Atk[0x00]`, `Atk[0x19]`, `3× Atk[0x50]` |
| `128` | `Gaia2` | `ガイアハンマー2` | `29` | `1` | `Null` | `130` | `CFKPS` | `3` | `46` | `Act00_Chip29_Gaia` → `Atk[0x00]`, `Atk[0x19]`, `3× Atk[0x50]` |
| `129` | `Gaia3` | `ガイアハンマー3` | `29` | `2` | `Null` | `160` | `CGMRT` | `4` | `47` | `Act00_Chip29_Gaia` → `Atk[0x00]`, `Atk[0x19]`, `3× Atk[0x50]` |
| `133` | `Wave` | `ツナミ` | `23` | `0` | `Aqua` | `80` | `ADILM` | `2` | `42` | `Act00_Chip23_RattonWave` → `3× Atk[0x2C]` (`pal=0`) |
| `134` | `RedWave` | `アカツナミ` | `23` | `1` | `Fire` | `100` | `BEJNP` | `2` | `43` | `Act00_Chip23_RattonWave` → `3× Atk[0x2C]` (`pal=1`) |
| `135` | `BigWave` | `オオツナミ` | `23` | `2` | `Aqua` | `160` | `CHKLQ` | `3` | `44` | `Act00_Chip23_RattonWave` → `3× Atk[0x2C]` (`pal=2`) |
| `136` | `Muramasa` | `ムラマサ` | `3` | `9` | `Null` | `0` | `CEGJK` | `4` | `22` | `Act00_Chip03_Sword` → `Atk[0x00]`, `Atk[0x03]` → `Eff[0x07]`, `Atk[0x19]` |
| `144` | `XX` | `あき` | `8` | `0` | `Null` | `0` | `-` | `255` | `255` | `Act00_Chip08_Wave` → `Atk[0x00]`, `Atk[0x0E]` (`sub=4`, `0` dmg) |

---

### 3. Family-by-Family & Per-Chip Technical Breakdown

#### Family 1 — MegaBuster (`0: Buster`)

- **Dispatch**: `family_idx=1, sub=0` → `Act00_Chip01_Buster` (`0x08057712` AREE / `0x080574BA` AREJ) → `SpawnAtk12_BusterCannonShot` (`0x0807128E`) → `Atk[0x12]` (`0x08071198` / `0x08070EFC`).
- **Sprites & Flip**: `Spr 0` `a4` (`5f: [1, 1, 1@0x01, 1, 1@0x80]`, held until idle transition); no `Atk[0x00]` overlay. Hit sparks spawned via `Atk[0x12]` + `Fx[0x00]`: `Fx00[25]` (`Spr 248 p0 a0`, `6f`, uncharged tier `0`), `Fx00[7]` (`Spr 217 p0 a0`, `12f`, `8×` semi-charge tier `1`), `Fx00[8]` (`Spr 217 p0 a1`, `12f`, `16×` full-charge tier `2`). Horizontal flip follows `obj[+0x16]` (`side=0` right, `side=1` left; `Spr 0` pal `0`/`4`).
- **SFX**: `110` (`0x6E`) on fire (`0x0805779A`).
- **Frame Timing**:
  - Startup: **`2`f** (`obj[+0x1E]=2`), clears action flags `0x0F`, holds `Spr 0 a4`.
  - Shot speed (`Atk[0x12]` `Atk12_Cfg` `0x08071190` `{step_delay=1, fx}`): spawned at `(x+facing, y, z+24)` (`sub = tier + 1` ∈ `{1, 2, 3}`), advances **`1` panel/frame** starting `1`f after spawn (`init` sets `[+0x1C]=2` and immediately calls `Update` once `2->1`).
  - Recovery: `Act00_CheckBusterLine` (`0x08056BC6`) counts open panels `dist` (`0..7`) along row `y` until hitting `0x0820`/`0x0810` or field edge, then sets state `8` timer (`0x080577B0`) from **`BusterRapidTable[rapid][dist]`** (`0x08058B96`, `rapid = 0..5`):
    - `rapid 0`: `[4, 8, 12, 16, 20, 24, 24, 24]`
    - `rapid 1`: `[3, 7, 10, 14, 17, 20, 20, 20]`
    - `rapid 2`: `[3, 6, 9, 12, 15, 17, 17, 17]`
    - `rapid 3`: `[2, 5, 7, 10, 13, 15, 15, 15]`
    - `rapid 4`: `[2, 4, 6, 8, 10, 12, 12, 12]`
    - `rapid 5`: `[2, 2, 2, 2, 2, 2, 2, 2]`
  - During state `8`: calls `Act00_SetActionFlags(0x09)` (`obj[+0x6E] |= 0x09`, allowing rapid re-fire while waiting `BusterRapidTable` frames) and clears `obj[+0x6C]` bits `0x18` (`0x0805718E`). On expiry, sets `timer=10f`, sets `obj[+0x69] = 10f` via `Act00_SetLockout(10)`, sets movement-unlock flag `0x02` (`Act00_SetActionFlags(2)`), and enters state `12` to return idle (`Act00_ReturnIdle`, `Spr 0 a1`) after `10`f.
- **Hitbox & Combat Rules**:
  - `ColAttr[1]` (`0x00000040`/`0x00000080`), `elem=0` (Null), stops on first contact (`CheckCollisionWrapper(2)` → `CollisionHitStop` + `SpawnElementalHitSpark`), no panel crack/break, no push/stun/pierce.
  - Damage: reads `BusterAtkTable` (`0x08058BC6`, `{u16 base, u16 div=1}`: `atk 0..5` → `base = 1, 2, 3, 4, 5, 6`, calls `swi 6` with `r0=0` so `extra=0`), then multiplies by `Act00_ChargeMultiplier` (`0x08056D1C`): **`1×`** if `navi[+0x12] < 0x8000`, **`8×`** if `0x8000..0xFFFE`, **`16×`** if `0xFFFF`.

#### Family 2 — Cannons (`1: Cannon`, `2: HiCannon`, `3: M-Cannon`)

- **Dispatch**: `family_idx=2, sub=0..2` → `Act00_Chip02_Cannon` (`0x08057804` AREE / `0x080575AC` AREJ) → `SpawnAtk00_BusterOverlay` (`0x0806F5A4`), `SpawnFx00_PanelVisual` (`0x0807B5E8`), `SpawnAtk12_BusterCannonShot` (`0x0807128E`) → `Atk[0x12]` (`0x08071198` / `0x08070EFC`).
- **Sprites & Flip**: `Spr 0` `a8` (`27f: [1, 1, 1, 1, 1, 9, 1, 1, 1, 2, 8@0x80]`) → `a9` (`5f`). Attached `Atk[0x00]` arm (`0x006D0000 | sub`): **`Spr 109`** `a0` (`29f: [5, 1×12, 2×6@0x80]`), **`pal = 0, 1, 2`** (`3` banks present in `Spr 109`), `HFlip = obj[+0x16]`. Muzzle FX `Fx00[3]` (`Spr 109 pal 1 anim 0`). Hit sparks via `Atk12_Cfg[0..2]` (`0x08071190`): `Cannon -> Fx00[9]` (`Spr 218 p0 a0`, `26f`), `HiCannon -> Fx00[25]` (`Spr 248 p0 a0`, `6f`), `M-Cannon -> Fx00[7]` (`Spr 217 p0 a0`, `12f`).
- **SFX**: `116` (`0x74`) when `Atk[0x12]` fires at frame `15`.
- **Frame Timing**: Startup **`15`f** (`obj[+0x1E]=15`) → fires `Atk[0x12]` (`sub=0..2`) at `(x+facing, y, z+24)` stepping **`1` panel/frame** → holds `a8` remainder (`12`f, total `27`f) → `Spr 0 a9` (`5`f) → `Act00_ReturnIdle` (`0`f post-lockout `SetLockout` call). Total MegaMan pose = `32`f.
- **Hitbox & Combat Rules**: `ColAttr[1]` (`0x40`/`0x80`), `elem=0` (Null), damage `40 / 80 / 120`, stops on first target/obstacle hit (`CheckCollisionWrapper(2)`), no panel damage, no push/stun/pierce.

#### Family 3 — Swords (`4: Sword`, `5: WideSwrd`, `6: LongSwrd`, `25: FireSwrd`, `26: ElecSwrd`, `27: AquaSwrd`, `30: FtrSword`, `32: KngtSwrd`, `33: HeroSwrd`, `136: Muramasa`)

- **Dispatch**: `family_idx=3, sub=0..9` → `Act00_Chip03_Sword` (`0x080578CE` AREE / `0x08057676` AREJ) → `SpawnAtk00_BusterOverlay`, `SpawnAtk03_SwordSlash` (`0x0806FBCC`) → `Atk[0x03]` (`0x0806FA88` / `0x0806F804`) → `SpawnEff07_SwordOverlay` (`0x0807BFA0` → `Eff[0x07]` `0x0807BF00`) + `SpawnAtk19_PanelHitbox` (`0x080719AC` → `Atk[0x19]` `0x0807190C`).
- **Sprites & Flip**: `Spr 0` `a6` (`22f: [6, 1@0x01, 1, 2, 2, 10@0x80]`) → `a7` (`7f: [2, 2, 2, 1@0x80]`). Attached `Atk[0x00]` blade hilt from `Atk03_OverlaySprTable` (`0x08057940`):
  - `sub=0..2, 6..9` (`Sword, WideSwrd, LongSwrd, FtrSword, KngtSwrd, HeroSwrd, Muramasa`): **`Spr 108`** `a0` (`22f: [8, 2×5, 4@0x80]`), `pal 0`.
  - `sub=3` (`FireSwrd`): **`Spr 146`** `a0` (`22f`), `sub=4` (`ElecSwrd`): **`Spr 147`** `a0` (`22f`), `sub=5` (`AquaSwrd`): **`Spr 148`** `a0` (`22f`).
  - `Eff[0x07]` slash arc (`Spr 121`, `4` pal banks, `Eff07_OverlayCfg` `0x0807BED8`): `sub=0` (`a2, 12f, p0`); `sub=1,3,4,5` (`a0, 15f, p0`); `sub=2` (`a1, 15f, p0`); `sub=6,7,8` (`Ftr/Kngt/Hero`: `a3, 15f, pal 0, 1, 2`); `sub=9` (`Muramasa`: `a2, 12f, pal 3`). Note `Atk[0x03]` loads `Spr 108` (`a0`, `22f`) and calls `Sprite_Tick` in Init; `Eff[0x07]` aligns with `obj[+0x16]`.
- **SFX**: `117` (`0x75`) at `Act00_Chip03_Sword` init (`0x0805792E`).
- **Frame Timing**: Cue `0x01` fires on tick **`6`** of `Spr 0 a6` → spawns `Atk[0x03]` → on tick **`1`** of `Atk[0x03]` (`0x0806FAFC`), spawns `Eff[0x07]` visual and `Atk[0x19]` hitbox(es) (`duration = 1`f, `z=+16`), `a6` finishes (`22`f) → `a7` (`7`f) → `Act00_ReturnIdle` (`0`f extra `SetLockout`). Total MegaMan pose = `29`f.
- **Hitbox & Combat Rules**:
  - `Atk[0x19]` uses `r4 = 0x02010019` (`ColAttr[1]` `0x40`/`0x80`, check `ColAttr[2]`, hit spark `Fx00[25 + elem]` → `Spr 248/250/249/251`).
  - Reach (`Atk03_PatternPtrs` `0x0806FB88`, centered at `(x+facing, y)` with `dx * FacingSign`):
    - `1×1` (`[(0,0)]`): `4 Sword` (`80`), `136 Muramasa` (`maxHP - curHP`, `0x08057924`: `obj[+0x22] - obj[+0x20]` stored to `navi[+0x18]`, uncapped `0..999` Null).
    - `1×3` wide (`[(0,-1),(0,0),(0,1)]`): `5 WideSwrd` (`80` Null), `25 FireSwrd` (`100` Fire), `26 ElecSwrd` (`120` Elec), `27 AquaSwrd` (`150` Aqua).
    - `2×1` long (`[(0,0),(1,0)]`): `6 LongSwrd` (`80` Null).
    - `3×1` long (`[(0,0),(1,0),(2,0)]`): `30 FtrSword` (`100` Null), `32 KngtSwrd` (`150` Null), `33 HeroSwrd` (`200` Null).

#### Family 4 — Bombs, Howitzer & Quakes (`7: LilBomb`, `8: CrosBomb`, `9: BigBomb`, `13: MiniBomb`, `43: Howitzer`, `22: Quake1`, `23: Quake2`, `24: Quake3`)

All `8` chips use `Act00_Chip04_BombQuake` (`0x080579BA` AREE / `0x08057762` AREJ) with `Spr 0 a10` (`22f: [3×7, 1@0x80]`), `timer=7f`, `SFX 119` (`0x77`) at frame `7`, and **`SetLockout(60)`** after `a10` ends (`22f`).

1. **`sub = 0..3` (`LilBomb=0, CrosBomb=1, BigBomb=2, MiniBomb=3`) → `Atk[0x0A]` (`0x08070130` / `0x0806FEAC`) + `Eff[0x04]` (`0x0807BC00` / `0x0807B95C`)**:
   - **Sprites & Flip**: `Spr 110 a0` (`9f: [3, 3, 3@0x80]`) → `Spr 110 a1` (`20f LOOP: [4×5@0xc0]`), `HFlip = obj[+0x16]`. Each frame in both animations contains a single part (sprite data at `0x0831429C` in AREE and AREJ). It follows the projectile height throughout the arc. The call at `0x0807018C` / `0x0806FF08` enables visibility. Explosion uses `Eff[0x04]` `Spr 215 a0` (`29f: [1, 1, 2×9, 3×3@0x80]`, `28`f after Init tick).
   - **Timing**: Spawns at frame `0`, `Spr 110 a0` runs `8`f (Init called `Sprite_Tick`), then snaps `px += 4*dir`, `pz = 48<<16` and arcs **`40`f** (`vx = 0x2E666 * dir`, `grav = -0x2800`, `vz0 = 0x20666`) landing at `(x + 3*dir, y)`.
   - **SFX & Combat**: If target `(x+3*dir, y)` is in-bounds and standable (`gPanelGrid & 1`), spawns `Eff[0x04]` (`ColAttr[3]` `0x48`/`0x88`, Null, no panel crack) across **`Atk0A_ExplodePatPtrs[sub]`** (`0x080702C4`, filtered per panel `bit0`) and plays `SFX 118` (`0x76`):
     - `7 LilBomb` (`50`): `[(0,0), (0,-1), (0,1)]` (`1×3` vertical)
     - `8 CrosBomb` (`70`): `[(0,0), (0,-1), (0,1), (-1,0), (1,0)]` (`+` cross)
     - `9 BigBomb` (`90`): `3×3` square (`(-1..1, -1..1)`)
     - `13 MiniBomb` (`50`): `[(0,0)]` (`1×1` single tile)
   - If target panel is broken/OOB, despawns without exploding (`SFX 118` is not played).
   - **Final tick (AREE / AREJ)**. The flight loop (`0x08070214` / `0x0806FF90`) adds gravity to vertical velocity before updating height. After 40 steps the horizontal displacement including release is `0x77FFF0` in the facing direction and the height above the original panel is still `0xDFF0`. The timer changes the state to 8. The next update (`0x0807023E` / `0x0806FFBA`) resolves the landing panel.
   - **Collision lifetime**. Atk0A calls `SpawnEff04_BombQuakeBlast` directly at `0x080702A8` / `0x08070024`. Eff04 sub 0 uses `0x00D70003` (sprite 215, `ColAttr[3]`). Its two-tick countdown includes the init update, leaving one active collision tick. The next update disables collision at `0x0807BC9C` / `0x0807B9F8` while the blast animation continues.
2. **`sub = 4` (`43: Howitzer`) → `Atk[0x1B]` (`0x08071BC0` / `0x08071924`)**:
   - **Sprites & Flip**: Does not spawn until throw frame `7` (`SFX 119`); spawns `Spr 134 a0` (`1f`, `px -= 4*dir`, `pz = +48 px`) arcing to `(x + 3*dir, y)` (`speed = 0x2C000`, `grav = -0x2800`).
   - **SFX & Hitbox**: On landing (`z <= 0`), enables **`ColAttr[24]` (`0x00004040`/`0x00004080` — `Break` / guard- & cube-piercing, `150` Null)** for **`1`f** (`CollisionHitStop` also sets `0x200` on landing frame; freed in state `8` next frame). On next frame (`state 8`), if `(x+3*dir, y)` has `!(flags & 0x06060C30)` (unoccupied), immediately **breaks panel to a hole** (`flags &= ~1`, even if uncracked!) + `SFX 123` (`0x7B`), and always spawns `Fx00[43]` (`Spr 245 p1 a0`, `16f`).
3. **`sub = 5..7` (`Quake1=5, Quake2=6, Quake3=7`) → `Atk[0x23]` (`0x08072FE8` / `0x08072D44`)**:
   - **Sprites & Flip**: `Spr 107 a2` (`9f: [3, 3, 3@0x80]`) → arc (`speed = 0x40000`, `grav = -0x3C00`, `z0 = +48 px`) to `(x + 3*dir, y)` (`Spr 107 a3` `4f LOOP: [2, 2@0xc0]`) → drops **`Spr 33 a4` (`28f: [3,3,3,1,5,1,12@0x80]`, `pal = sub-5 = 0, 1, 2`)** → falls at `-8` px/f (`6`f from `z=48` to `0`).
   - **SFX, Hitbox & Panel Effects**: On impact (`z <= 0`): `SFX 126` (`0x7E`), camera shake `(2, 35)` (`0x08010E1C`), spawns `Atk[0x19]` at `(tx, ty)` (`ColAttr[3]` `0x48`/`0x88`, `duration=1f`, hit spark `Fx00[25]`), calls **`PanelCrackOrBreak(tx, ty)`** (`0x08001520` — cracks solid / breaks already-cracked center tile), and spawns **`Eff[0x04]`** (`Spr 215 a0`, `ColAttr[3]`, no panel crack) on splash tiles from `0x0807325C`:
     - `22 Quake1` (`90` Null): `0` splash tiles (center `(tx, ty)` only)
     - `23 Quake2` (`120` Null): **`[(0, -1), (0, 1)]`** (three panels in the landing column)
     - `24 Quake3` (`150` Null): **`[(-1, 0), (1, 0), (0, -1), (0, 1)]`** (`5`-tile `+` cross)
   - [The splash table is read backwards in pairs](notes/arrow-and-quake.md#quake-splash). The first pair visited by Quake2 is (0, 1).
   - The [despawn flash](notes/arrow-and-quake.md#quake-splash) starts on the next update after landing (`Fx00[15]`, sprite 231, animation 0, four frames).

#### Family 5 — Spreaders (`10: Spreader`, `11: Bubbler`, `12: Heater`, `14: Shotgun`, `15: CrossGun`)

- **Dispatch**: `family_idx=5, sub=0..4` → `Act00_Chip05_Spread` (`0x08057AA8` AREE / `0x08057850` AREJ) → `Fx00[6]` (`Spr 216 p1 a0`, `7f`), `SpawnAtk0C_SpreadShot` (`0x08070530` → `Atk[0x0C]` `0x080703A8`) → `SpawnAtk13_SpreadSplash` (`0x08071380` → `Atk[0x13]` `0x080712B0`).
- **Sprites, SFX & Timing**:
  - `Spr 0 a4` (`5f`), muzzle `Fx00[6]` (`Spr 216 p1 a0`) + `SFX 125` (`0x7D`) on Init; **`2`f** startup (`obj[+0x1E]=2`) fires invisible `Atk[0x0C]` prober advancing **`1` panel/frame** from `(x+facing, y)`; MegaMan holds `30`f → `SetLockout(30)` → `ReturnIdle`.
  - Hit sparks (`0x08070480`) & hit SFX (`0x08070511`) + splash (`Atk[0x13]` `Atk13_SplashCfg` `0x08071334`):
    - `10 Spreader` (`sub=0`, `30` Null): `Fx00[7]` (`Spr 217 p0`, `12f`), hit SFX `0`, sets **`CollisionSet3x3` (`col[+0x00] |= 8`)** on primary `ColAttr[1]` box (`0x40`/`0x80`) + spawns `8` non-colliding `Atk[0x13]` `Spr 217 p0` visuals around center (`3×3` square).
    - `11 Bubbler` (`sub=1`, `50` Aqua): `Fx00[12]` (`Spr 120 p0`, `46f`), hit SFX **`174` (`0xAE`)**, `CollisionSet3x3` (`3×3` `ColAttr[1]`) + `8` visual `Atk[0x13]` (`Spr 120`, `z=0`).
    - `12 Heater` (`sub=2`, `70` Fire): `Fx00[13]` (`Spr 127 p0`, `36f`), hit SFX **`169` (`0xA9`)**, `CollisionSet3x3` (`3×3` `ColAttr[1]`) + `8` visual `Atk[0x13]` (`Spr 127`, `z=0`).
    - `14 Shotgun` (`sub=3`, `30` Null): `Fx00[7]` (`Spr 217`), hit SFX `0`, spawns **`1`** colliding `Atk[0x13]` (`ColAttr[1]`, `1` active frame) at `(1*dir, 0)` behind impact (`2×1` horizontal burst).
    - `15 CrossGun` (`sub=4`, `30` Null): `Fx00[7]` (`Spr 217`), hit SFX `0`, spawns **`4`** colliding `Atk[0x13]` (`ColAttr[1]`, `1` active frame) at `[(-1,-1), (-1,1), (1,-1), (1,1)]` (`X`-shaped `5`-panel burst).

#### Family 8 — Shockwaves (`16: ShokWave`, `17: SoniWave`, `18: DynaWave`, `144: XX`)

- **Dispatch**: `family_idx=8, sub=0..2` → `Act00_Chip08_Wave` (`0x08057C7E` AREE / `0x08057A26` AREJ) → `Atk[0x00]` (`Spr 116`), `SpawnAtk0E_ShokWave` (`0x08070A16` → `Atk[0x0E]` `0x08070800` / `0x08070568`, called with **`sub_atk = chip_sub + 4` ∈ `{4, 5, 6}`**).
- **Sprites & Flip**: `Spr 0 a12` (`32f: [4, 2, 3, 5, 1, 1@0x01, 1, 15@0x80]`) + `Atk00 Spr 116 a0` (`32f`) → `Spr 0 a13` (`5f`) + `Atk00 Spr 116 a1` (`5f`). Wave projectile **`Spr 115 a0`** (`32f: [2, 3, 4, 3, 3, 3, 4, 1, 1@0x01, 3, 5@0x80]`), `HFlip = 1 ^ obj[+0x16]`.
- **SFX & Timing**: Spawns `Atk[0x0E]` at frame **`20`** (`obj[+0x1E]=20` in `Act00`, NOT `a12` cue `0x01`), then finishes `a12` (`32f`) → `a13` (`5f`) → **`SetLockout(60)`** → `ReturnIdle` (total pose `37`f). Each `Atk[0x0E]` tile plays `SFX 122` (`0x7A`), propagates `1` column forward after **`Atk0E_WaveCfg[4..6]` (`0x0807091C`)** delay:
  - `16 ShokWave` (`sub=0 -> atk_sub=4`, `60` Null): **`15`f/panel** step cadence.
  - `17 SoniWave` (`sub=1 -> atk_sub=5`, `80` Null): **`10`f/panel** step cadence.
  - `18 DynaWave` (`sub=2 -> atk_sub=6`, `100` Null): **`6`f/panel** step cadence.
  - **`144: XX`**: `ChipTable` assigns `family_idx=8, subfamily=0, elem=0, dmg=0`. If forced into execution, dispatches through `Act00_Chip08_Wave` → `Atk[0x0E]` (`atk_sub=4`, `15`f/panel `ShokWave` cadence, `Spr 115`, `SFX 122`), dealing `0` Null damage (`ColAttr[3]`).
- **Hitbox & propagation**. Each panel has its own `ColAttr[3]` collision. The hit helper at `0x080709EA` / `0x08070752` calls `CollisionHitStop` on contact. Its caller at `0x08070946` / `0x080706AE` ignores the return value and still dispatches the step state. The collision is consumed locally while the wave keeps advancing. A hole at entry or during the countdown stops these variants. They never crack the floor. After propagation, the tile exits on animation flags `& 0x81` (cue 1 at frame 24 of sprite 115).

#### Family 9 — Elemental Towers & Punches (`19: FireTowr`, `20: AquaTowr`, `21: WoodTowr`, `28: GutsPnch`, `29: IcePunch`)

Dispatched via `Act00_Chip09_TowerPunch` (`0x08057D44` AREE / `0x08057AEC` AREJ):

1. **`sub = 0..2` (`FireTowr, AquaTowr, WoodTowr`) → `Atk[0x10]` (`0x08070CF4`) + `Eff[0x05]` (`0x0807BD64`)**:
   - **Sprites & Flip**: `Spr 0 a15` (`53f: [23, 1@0x02, 3, 3, 2, 1@0x01, 3, 10, 2, 2, 2, 1@0x80]`) + `Atk00 Spr 124 a0` (`46f`, `pal 0`). Tower heads (`Atk10_TowerCfg` `0x08070D9C`) & trails (`Eff05_TrailCfg` `0x0807BCDC`, `Eff05` `trail_id` from `0x08070EE4[1..3] = [3, 4, 5]`):
     - `19 FireTowr` (`100` Fire): **`Spr 118`** (`a0=3f`, `hold=12f`, `SFX 128` (`0x80`), trail `Eff05[3]` `Spr 118 a1` `[6f LOOP]` for **`120`f** then `a2` `3f` hitbox-off).
     - `20 AquaTowr` (`120` Aqua): **`Spr 123`** (`a0=20f`, `hold=12f`, `SFX 178` (`0xB2`), trail `Eff05[4]` `Spr 123 a1` **`12`f** `[2×6]` single pass then `a2` `20f` hitbox-off).
     - `21 WoodTowr` (`140` Wood): **`Spr 125`** (`a0=11f`, `hold=12f`, `SFX 156` (`0x9C`), trail `Eff05[5]` `Spr 125 a1` **`2`f** single pass then `a2` `10f` hitbox-off).
     - `HFlip = 1 ^ obj[+0x16]`.
   - **SFX & Timing**: `SFX 143` (`0x8F`) on Init → cue `0x02` (`24`f) plays `SFX 180` (`0xB4`) → cue `0x01` (`32`f) spawns `Atk[0x10]` advancing to `(x+facing, y)` → MegaMan finishes `a15` (`53`f) → **`SetLockout(120)`** → `ReturnIdle`.
   - **Homing & Combat**: After `a0` + `12`f hold on `(x+facing, y)`, each step (`0x08070F44`) checks target `py` vs current `y` (`dy = -1, 0, +1` seeking vertically toward enemy/MegaMan `navi[+0x40]`) and advances `x += facing`, leaving `Eff[0x05]` (`ColAttr[4]` `0x40`/`0x88`) behind on the vacated panel. Stops and spawns `Fx00[25+elem]` on `CheckCollisionWrapper(2)` hit or broken/OOB panel.
2. **`sub = 3, 4` (`28: GutsPnch`, `29: IcePunch`) → `Atk[0x19]` (`ColAttr[35]`)**:
   - **Sprites, SFX & Timing**: `Spr 0 a38` (`30f: [1, 3, 1@0x02, 2, 2, 1@0x01, 3, 10, 2, 2, 2, 1@0x80]`) + `Atk00 Spr 149 a0` (`23f: [1,3×4,10@0x80]`, **`pal = 0`** GutsPnch / **`pal = 1`** IcePunch), `SFX 127` (`0x7F`) on Init. On cue `0x02` (`5`f), spawns `Atk[0x19]` at `(x+facing, y, z+32)` with `r4 = 0x02230001`, `duration = 1`f. Finishes `a38` (`30`f) → `ReturnIdle` (`0`f extra lockout).
   - **Hitbox & Combat**: `ColAttr[35]` (`0x00009040`/`0x0000A080`): **`60` Null** (`GutsPnch`) / **`80` Aqua** (`IcePunch`), **pushes hit actors/cubes `+1` column back (`0x1000` + `0x8000` knockback)**, hit spark `Fx00[1]` (`Spr 211`, GutsPnch) / `Fx00[28]` (`Spr 251`, IcePunch).

#### Family 17 — Tri-Projectiles (`37: TriArrow`, `38: TriSpear`, `39: TriLance`)

- **Dispatch**: `family_idx=17, sub=0..2` → `Act00_Chip17_TriArrow` (`0x080581CC` AREE / `0x08057F74` AREJ) → `Atk[0x00]`, `3× SpawnAtk22_TriArrowShot` (`0x08072FAE` → `Atk[0x22]` `0x08072DAC` / `0x08072B08`).
- **Sprites & Flip**: `Spr 0 a17` (`25f: [25@0x80]`) + `Atk00 Spr 152 a0` (`25f`) → `a18` (`10f`) + `Spr 152 a1` (`10f`) × `3` shots → `a19` (`8f`) + `Spr 152 a2` (`8f`). Projectile `Atk[0x22]` (`r4=1`) uses **`Spr 142 a0`** (`2f`), `HFlip = 1 ^ obj[+0x16]`.
- **SFX & Timing**: `24`f windup (`obj[+0x1E]=24`), then fires `3` shots (`SFX 125` `0x7D` per shot) at `(x+facing, y, z+26)` with **`0x08058288` inter-shot cadence = `[20, 14, 8]` frames** (`TriArrow` `20`f, `TriSpear` `14`f, `TriLance` `8`f) — wait another cadence after shot 3 → `a19` (timer `7`f) → `ReturnIdle` (`0`f lockout). Each `Atk[0x22]` steps **`1` panel every `4` frames** (`0x08072EC4`).
- **Hitbox & Combat**: `ColAttr[3]` (`0x48`/`0x88`), `elem=0` (Null), damage `40 / 50 / 60` per hit (total `120 / 150 / 180`), stops on OOB or `0x0820`/`0x0810` obstacle/actor hit (`0x08072F06` hitstop), no panel crack.

- [Atk22 sub 1](notes/arrow-and-quake.md#player-arrows) frees its collision on contact. Sprite 142 only has animation 0.

#### Family 18 — Hammer (`52: Hammer`)

- **Dispatch**: `family_idx=18, sub=0` → `Act00_Chip18_Hammer` (`0x080582D4` AREE / `0x0805807C` AREJ) → `Atk[0x00]`, `SpawnAtk18_QuickBox` (`0x080718E6` → `Atk[0x18]` `0x08071848`) or `SpawnFx00_PanelVisual`.
- **Sprites & Flip**: `Spr 0 a12` (`32f`) + `Atk00 Spr 151 a0` (`32f`) → `Spr 0 a13` (`5f`) + `Atk00 Spr 151 a1` (`5f`). On cue `0x01` (tick `16` of `a12`): checks panel `(x+facing, y)` against **`0x00000830`** (actor/cube/obstacle):
  - **Hit (`flags & 0x0830`)**: spawns `Atk[0x18]` (`ColAttr[24]` `0x00004040`/`0x00004080` **Break**, `duration=1f`, `100` Null) + `Fx00[1]` (`Spr 211 p0`, `9f`, `+-7px, +8z`), plays `SFX 126` (`0x7E`).
  - **Whiff (`!(flags & 0x0830)`)**: spawns `Fx00[24]` (`Spr 245 p0`, `16f`), plays `SFX 205` (`0xCD`).
- **Recovery**: Finishes `a12` (`32f`) → `a13` (`5f`) → `Act00_ReturnIdle` (`0`f lockout; total `37`f). Does **not** crack panels in EXE1.

#### Family 19 — Dash (`31: Dash`)

- **Dispatch**: `family_idx=19, sub=0` → `Act00_Chip19_Dash` (`0x080583EE` AREE / `0x08058196` AREJ) → `Atk[0x00]`, `SpawnAtk19_PanelHitbox` (`0x080719AC` → `Atk[0x19]`).
- **Sprites & Flip**: `Spr 0 a21` (`36f: [23, 1@0x02, 3, 1@0x01, 2, 3, 3@0x80]`) + `Atk00 Spr 153 a0` (`36f`). Returns via `Spr 0 a3` (`4f: [1, 1, 1, 1@0x80]`) → `Spr 0 a2` (`4f: [1, 1, 1, 1@0x80]`), `HFlip = obj[+0x16]`.
- **SFX & Timing**: Cue `0x02` (`24`f) plays `SFX 148` (`0x94`). Cue `0x01` (`28`f) sets **`vx = 10.0 px/f * FacingSign`** (`0x000A0000`), **`obj[+0x17] = 1` (invincible during dash)**, spawns `Atk[0x19]` at `(x+facing, y)` (`r4 = 0x02010019`, `duration = 2`f), then spawns a fresh `Atk[0x19]` (`duration = 4`f) one panel ahead every time MegaMan enters a new column (`4`f/panel) until `(x+facing, y)` goes OOB → frees `Atk[0x00]`, plays `Spr 0 a3` (`4`f), snaps back to start column (`col[+0x02]`), plays `Spr 0 a2` (`4`f), clears invuln (`obj[+0x17]=0`), `ReturnIdle` (`0`f extra lockout).
- **Hitbox & Combat**: Uses `r4 = 0x02010019` → **`ColAttr[1]` (`0x40`/`0x80`)** with break-check `ColAttr[2]`, `50` Null, hit spark `Fx00[25]` (`Spr 248`), no panel crack, does not stop on hitting an enemy (continues through row).

#### Family 23 — Waves & Rattons (`133: Wave`, `134: RedWave`, `135: BigWave`, `58: Ratton1`, `59: Ratton2`, `60: Ratton3`)

Dispatched via `Act00_Chip23_RattonWave` (`0x08058564` AREE / `0x0805830C` AREJ): both use `Spr 0 a35` (`34f: [3×4, 1@0x01, 2, 12, 3, 3, 1@0x80]`), spawn on cue `0x01` (tick `13`), finish `a35` (`34f`) → **`SetLockout(30)`** → `ReturnIdle`.

1. **`sub = 0..2` (`133 Wave, 134 RedWave, 135 BigWave`) → `SpawnAtk2C_WaveProj` (`0x080744B4` → `Atk[0x2C]` `0x0807436C`)**:
   - **Pattern & Sprites**: Spawns **`3` waves simultaneously (`y = 1, 2, 3`)** at column `x + facing`, `SFX 179` (`0xB3`) per tile, **`Spr 163 a0` (`24f: [3×8@0x80]`)** with **`pal = 0` (`Wave`, `80` Aqua), `pal = 1` (`RedWave`, `100` Fire), `pal = 2` (`BigWave`, `160` Aqua)**.
   - **Timing & Hitbox**: `ColAttr[3]` (`0x48`/`0x88`); each panel animates `24`f (or stops early on `CheckCollisionWrapper(2)` hit spawning `Fx00[25+elem]`), then advances `x += facing` if standable (`bit0`) and in-bounds (each wave stops independently on hit/hole/OOB).
2. **`sub = 3..5` (`58 Ratton1, 59 Ratton2, 60 Ratton3`) → `SpawnAtk2D_RattonMissile` (`0x08074788` → `Atk[0x2D]` `0x080744FC`)**:
   - **Sprites, SFX & Config (`Atk2D_RattonCfg` `0x080745A0`)**: `SFX 176` (`0xB0`) on spawn at `(x+facing, y)`; `Spr 158 a0` (`2f`); `HFlip = 1 ^ obj[+0x16]`.
     - `58 Ratton1` (`sub=3`): **`20` HP**, `80` Null, **`pal 0`**, speed **`2.5 px/f`** (`0x28000`)
     - `59 Ratton2` (`sub=4`): **`30` HP**, `100` Null, **`pal 1`**, speed **`2.5 px/f`** (`0x28000`)
     - `60 Ratton3` (`sub=5`): **`40` HP**, `120` Null, **`pal 2`**, speed **`3.5 px/f`** (`0x38000`)
   - **Turning**. Atk2D tests for a turn only after crossing each successive column center. The call at `0x0807470E` / `0x0807446A` goes through `0x080747E0` / `0x0807453C` to `0x08074842` / `0x0807459E`. The live helper `Panel_FindEnemyInColumn` (`0x08001804` / `0x080017F4`) scans **only the current column**, rows 3 down to 1, for the opposing presence mask (`0x00100000` or `0x00080000`). The adjacent routine at `0x0807480A` is not called on this path. On success the projectile snaps to that center and moves vertically once per tick at signed tier speed. There is no second turn.
   - **Collisions and effects**. `ColAttr[27]` projectiles take enemy attacks via masks `0x80` / `0x40`. Actor or obstacle contact (`0x0820` / `0x0810`) and zero HP trigger SFX 118 plus `Fx00[0]` (sprite 206 anim 0, 17f). Leaving the floor instead selects `Fx00[19]` (sprite 231 anim 4, 4f) without SFX 118 at `0x080745F8` / `0x08074354`.

#### Family 25 — Thunder Balls (`44: Thunder1`, `45: Thunder2`, `46: Thunder3`)

- **Dispatch**: `family_idx=25, sub=0..2` → `Act00_Chip25_Thunder` (`0x080586AA` AREE / `0x08058452` AREJ) → `SpawnAtk38_ThunderBall` (`0x08076082` → `Atk[0x38]` `0x08075E20`, passing **`r4 = 0`** at `0x08058702` with `steps = sub + 2`).
- **Sprites, SFX & Timing**: `Spr 0 a4` (`5f`); on tick `2` (cue `0x01`), spawns `Atk[0x38]` at `(x+facing, y)` (`Spr 107 a0` `16f LOOP: [2×8@0xc0]`, `HFlip = 1 ^ obj[+0x16]`), then MegaMan freezes for **`60`f** (`obj[+0x1E]=60`) before `ReturnIdle` (`0`f extra lockout). Plays **`SFX 188` (`0xBC`) every `15` frames**.
- **Speed (`0x08058724`) & Trajectory**: `Thunder1 = 0.667 px/f` (`0x0000AAAA`, `2` panels), `Thunder2 = 0.80 px/f` (`0x0000CCCC`, `3` panels), `Thunder3 = 1.0 px/f` (`0x00010000`, `4` panels). Because `Act00_Chip25_Thunder` passes `r4 = 0`, player Thunder balls travel **straight forward** along their spawn row (`Atk[0x38]` only homes when `r4 != 0`).
- **Hitbox & Combat**: **`ColAttr[45]`** (`0x00800048`/`0x00800088`), `elem=1` (**Elec**), damage `90 / 120 / 150`. Terminates immediately if tile matches `0x0820`/`0x0810` (`CollisionHitStop` + despawn). Note `0x00800000` triggers `Act00_SetDrain` on MegaMan in PvP; enemies treat any nonzero `CheckCollisionWrapper(10)` return as a standard Elec hit.

#### Family 26 — RingZaps (`112: RingZap1`, `113: RingZap2`, `114: RingZap3`)

- **Dispatch**: `family_idx=26, sub=1..3` → `Act00_Chip26_RingZap` (`0x08058740` AREE / `0x080584E8` AREJ) → `SpawnAtk37_RingZapOrbit` (`0x08075DF6` → `Atk[0x37]` `0x08075C84`) → `SpawnAtk18_QuickBox` (`0x080718E6` → `Atk[0x18]`).
- **Sprites, SFX & Timing**: MegaMan holds **`Spr 0 a1`** until `Atk[0x37]` ends (`obj[+0x5C] == 0`), `0`f lockout. Orb uses **`Spr 107 a0`** (`16f LOOP`), `HFlip = 1 ^ obj[+0x16]`. Hops every **`5`f** around the `8` adjacent tiles of MegaMan's `(x, y)` (starting & ending each cycle at `(x+facing, y)` via `9`-entry `Atk37_OrbitOffsets` `0x08075DC4` / `0x08075DD8`), playing **`SFX 188` (`0xBC`)** per hop:
  - `112 RingZap1` (`sub=1`): `1` loop = **`9` positions = `45`f** total.
  - `113 RingZap2` (`sub=2`): `2` loops = **`17` positions = `85`f** total.
  - `114 RingZap3` (`sub=3`): `3` loops = **`25` positions = `125`f** total.
- **Hitbox & Combat**: Each hop spawns `Atk[0x18]` with raw mask **`0x00800048` / `0x00800088` (`ColAttr[45]`)**, `elem=1` (**Elec**), `100` dmg, `duration = 5`f, and ends the entire orbit immediately if landing on a `0x0820`/`0x0810` tile (`0x08075D98`).

#### Family 28 — Wind Vortexes (`40: Typhoon`, `41: Huricane`, `42: Cyclone`)

- **Dispatch**: `family_idx=28, sub=0..2` → `Act00_Chip28_Wind` (`0x0805884C` AREE / `0x080585F4` AREJ) → `Atk[0x00]`, `SpawnAtk43_WindVortex` (`0x08077838` → `Atk[0x43]` `0x08077740`) → `SpawnAtk19_PanelHitbox` (`0x080719AC`). *(Note: existing `0x08077858` is `Atk[0x44]`, separate from `Atk[0x43]` at `0x08077740`.)*
- **Sprites & Flip**: `Spr 0 a23` (`11f`) + `Atk00 Spr 180 a0` (`11f`) → `Spr 0 a25` (`3f LOOP`) + `Atk00 Spr 180 a2` (`3f LOOP`, held `60`f) → `Spr 0 a26` (`5f`) + `Atk00 Spr 180 a3` (`5f`), then **`SetLockout(30)`** → `ReturnIdle` (total MegaMan pose `76`f). Vortex uses **`Spr 172 a0`** (`6f LOOP`), `HFlip = 1 ^ obj[+0x16]`.
- **SFX, Timing & Hitbox**: Spawns `Atk[0x43]` **`2` columns ahead `(x + 2*facing, y)`** (freed immediately if OOB), plays `SFX 201` (`0xC9`) once on init, persists **`60`f**, spawning `Atk[0x19]` (`r4 = 0x02030019` → **`ColAttr[3]`** `0x48`/`0x88`, check `ColAttr[2]`, `duration = interval`, hit spark `Fx00[25]`, `30` Null) at **`Atk43_WindInterval` (`0x0807773C` = `[25, 12, 8]`)**:
  - `40 Typhoon` (`25`f cadence): hits at `t = 0, 25, 50` → **`3` hits** (`90` max Null).
  - `41 Huricane` (`12`f cadence): hits at `t = 0, 12, 24, 36, 48` → **`5` hits** (`150` max Null).
  - `42 Cyclone` (`8`f cadence): hits at `t = 0, 8, 16, 24, 32, 40, 48, 56` → **`8` hits** (`240` max Null).

#### Family 29 — Gaia Hammers (`127: Gaia1`, `128: Gaia2`, `129: Gaia3`)

- **Dispatch**: `family_idx=29, sub=0..2` → `Act00_Chip29_Gaia` (`0x08058920` AREE / `0x080586C8` AREJ) → `Atk[0x00]`, `SpawnAtk19_PanelHitbox` (`0x080719AC`), `3× SpawnAtk50_GaiaWave` (`0x08079CF6` → `Atk[0x50]` `0x08079BC8`).
- **Sprites & Flip**: `Spr 0 a12` (`32f`) + `Atk00 Spr 187 a0` (`32f`, `pal = sub` `0, 1, 2`) → `60`f post-slam hold → `Spr 0 a13` (`5f`) + `Atk00 Spr 187 a1` (`5f`, `pal = sub` `0, 1, 2`), then **`SetLockout(40)`** → `ReturnIdle` (total MegaMan pose `97`f). Wave uses **`Spr 262 a0`** (`22f: [1, 1, 2, 4, 3, 3, 4, 4@0x80]`).
- **SFX, Timing & Combat**:
  - On `a12` cue `0x01` (tick `16`): spawns `1`-frame `0`-dmg `Atk[0x19]` at `(x+facing, y, z=0)` with `r4 = 0x00330019` (`ColAttr[51]` `0x0000C080`/`0x0000C040` **Break + knockback bits**, shared with `StoneMan` `0x0806CA5C`, `CheckCollisionWrapper(0)`).
  - Checks `(x+facing, y)` against `bit0` (solid) and `!(0x0800)` (no blocking obstacle); if clear, plays `SFX 126` (`0x7E`), shakes camera `(2, 60)` (`0x08010E1C`), and spawns **`3` `Atk[0x50]` waves across all `3` rows (`y = 3, 2, 1`)** at column `x + facing`.
  - Each `Atk[0x50]` plays `SFX 118` (`0x76`) per panel, uses `ColAttr[1]` (`0x40`/`0x80`, Null `100 / 130 / 160` by chip `sub`), and after `Spr 262 a0` (`22`f) spawns the next `Atk[0x50]` one column forward if solid (`bit0`), stopping independently on hitting `0x0800` obstacle/actor or broken/OOB panel.

---

---

## 2. Defense, Panel, Recovery, Support, Trap & Summon Families (Batch 3B: `70` Chips — `family_idx` `6, 10..13 (id<=142), 21..22, 24, 27`)

### 1. Core Dispatch & Shared Helper Anchors

| Table / Routine | `AREE` (US) | `AREJ` (JP) | Mechanics Notes |
| :--- | :--- | :--- | :--- |
| `ChipDataTable` | `0x08007D70` | `0x08007D3C` | `0x1C` B stride per chip ID (`+0x05` `element`, `+0x06` `family_idx << 2`, `+0x07` `subfamily`, `+0x0C` `u16 atk`, `+0x0E` `u16 pad`) |
| `em00atk` | `0x08057698` | `0x08057440` | Action handler jump table indexed by `family_idx * 4` inside `Act00_MegaMan` |
| `Fam13SubTable` | `0x080580C0` | `0x08057E68` | `u8[2][]` table mapping `family_idx == 13` `subfamily` to `(dim_id, dim_sub)` pairs |
| `gDimmingChipJumpTable` | `0x080063E0` | `0x080063D0` | Screen-dimming sequencers (`dim[0..51]`) invoked via `SetDimming` (`0x08006A24`) |
| `gActorJumpTable` | `0x08003200` | `0x080031F0` | Pool 1 actor handlers (`0x020066B0`), including `Act 0x00` and `Act 0x38` |
| `gAttackJumpTable` | `0x08003504` | `0x080034F4` | Pool 2 attack/obstacle handlers (`0x02008410`) |
| `gEffectJumpTable` | `0x0800382C` | `0x0800381C` | Pool 3 effect handlers (`0x02004CD0`); `Eff 0x00` reads `gEffect00SpriteTable` (`0x0807B4E4` US / `0x0807B240` JP, `4`-byte stride `{u16 spr, u8 pal, u8 anim}`) |
| `Act00_DamageIntake` | `0x08056E90` | `0x08056C38` | Handles `obj+0x68` guard block (`MetGuard`), `Barrier`/`Aura` absorption, `IronBody` `1/8` scaling, and `Popup` immunity |
| `Act00_BarrierAuraIntake` | `0x08056F22` | `0x08056CCA` | Evaluates `obj+0x63` (`0x00..0x03` Auras, `0x80` `Barrier`, `0x81` `BblWrap`, `0x82` `LeafShld`) against damage buckets `r2..r7` |
| `CheckAuraBreak` | `0x08066E3C` | `0x08066BD0` | Tests `Aura` damage thresholds (`100/10/40/80`) and elemental weakness pierce (`None`/`Elec`/`Aqua`/`Fire`) |
| `Act00_BblWrapTick` | `0x080570E4` | `0x08056E8C` | Counts down `navi_data[+0x2C]` using `BblWrapRegenFrames` (`{1, 240, 180, 120}`) and restores popped `BblWrap` |
| `Act00_IronBodyExpire` | `0x08057120` | `0x08056EC8` | Clears `IronBody` status (`obj+0x62`, `obj+0x6C & 0x40`) and grants `60`f `Invis` on expiry |
| `Act00_InvisTick` | `0x080573D8` | `0x08057180` | Ticks `navi_data[+0x0D]` invisibility timer (`Invis1..3`), playing `SFX 146` on expiry |
| `Act00_InvisBodySet` | `0x080574A4` | `0x0805724C` | Sets `IronBody` (`1800`f, `SFX 208`, `obj+0x6C |= 0x40`, `obj+0x62 = 8`, `pal = 3`/`7`) |
| `Act00_TurnReset` | `0x0805758A` | `0x08057332` | Clears `Bstr*` override (`0x080573C8`), `BblWrap1..3` (`navi[+0x0C] != 0`), and `Dropdown`/`Popup` (`navi_data[+0x0D] != 1`) at turn end while preserving `Barrier`, `LeafShld`, all four Auras, and `Invis1..3` (`== 1`) |
| `gObstacleSlots` | `0x02006ED0` | `0x02006ED0` | `4`-slot obstacle array (`u8 age[4]`, `void* slot_ptr[4]`) managed via `ObstacleSlots_Alloc` (`0x08056248` US / `0x08056008` JP) |
| `Act00_B_Check` | `0x08056C10` | `0x080569D0` | Evaluates `B` button input and activates `Bstr*` override flag (`0x0800`) when `navi_data+0x08 != 0` |
| `Bstr_Check` | `0x08058ACC` | `0x08058874` | Dispatches `navi_data+0x08` chip ID override via `GetChipData` (`0x08007D60`) |

---

### 2. System-Wide EXE1 Findings & Corrections

1. **Element Enum.** `ChipData` uses `0 = Null`, `1 = Elec`, `2 = Fire`, `3 = Aqua`, `4 = Wood`. Damage buckets in `Act00_DamageIntake` (`r2..r7`) place `Elec` in `r3`, `Fire` in `r4`, and `Aqua` in `r6`.
2. **`Bstr*`, `BblWrap1..3`, `Dropdown` and `Popup` Expire at Turn End; `Barrier`, `LeafShld`, Auras, and `Invis1..3` Persist.** `Act00_TurnReset` (`0x0805758A` US / `0x08057332` JP) clears `navi_data[+0x08]` (`Bstr*` override via `0x080573C8`), clears `obj+0x63` only when `navi_data[+0x0C] != 0` (`BblWrap1..3`), and clears stealth when `navi_data[+0x0D] != 1` (`Dropdown`/`Popup`). `Barrier`, `LeafShld`, `LifeAura`/`AquaAura`/`FireAura`/`WoodAura` (`navi_data[+0x0C] == 0`), and `Invis1..3` (`navi_data[+0x0D] == 1`) all carry across turns.
3. **`MetGuard` Has No Counter Shockwave.** Blocking an attack during `MetGuard` sets `navi_data[+0x54][+0x05] = 1` inside `Act00_DamageIntake` (`0x08056EB2`) so `Atk 0x07` plays a white flash (`anim 2`), and never spawns `Atk 0x08` or `Atk 0x09` (`0` callers in ROM).
4. **`LeafShld` Heals Non-Fire Hits; `BblWrap` Does Not Block `Elec`.** `Act00_BarrierAuraIntake` (`0x08056F3E`) sums `r2+r3+r6+r7` (excluding `Fire` `r4`) into `HealActorHP` (`0x08002F50`) before destroying `LeafShld`, leaving `Fire` unblocked. Similarly `BblWrap` (`0x08056F5C`) zeroes `r2,r4,r6,r7` and leaves `Elec` (`r3`) intact while popping; `BblWrapRegenFrames` (`0x08058BEA`) is a `u8[4]` byte table `{1, 240, 180, 120}`.
5. **`IceCube` Spawns 1 Ahead vs `RockCube` Spawning Up to 3 Randomly.** Both run through `Atk 0x25` (`0x080735F5` US), but `dim[10]` (`Dim10_Cube`) spawns **`1` `IceCube`** (`dim_sub=0`, `spr 137`, `elem 3`, slides continuously on Knockback) at `(x+dir, y)`, whereas **`RockCube`** (`dim_sub=1`, `spr 139`, `elem 0`, slides 1 panel per Knockback) shuffles unoccupied intact panels across the arena for up to **3** spawns.
6. **Table and Handler Boundary Corrections.**
   - `TimeBom1..3` use `Atk 0x1E` (`0x080723DD` US / `0x08072141` JP), spawning `3` rows of `Eff 0x11` (`spr 206`), not `Atk 0x1D`.
   - `gEffect00SpriteTable` (`{u16 spr, u8 pal, u8 anim}`) starts at `0x0807B4E4` US / `0x0807B240` JP (`4`-byte stride), and `Eff00_Spawn` is at `0x0807B5E8` US / `0x0807B344` JP.
   - Pool 2 obstacle handlers in Batch 3B are `Atk 0x3C` (`Candle1..3`), `Atk 0x3D` (`IronShld`), `Atk 0x3E` + `Atk 0x39` (`Remobit1..3`), and `Atk 0x3F` (`BodyBurn`).
   - `Candle1..3` (`Atk 0x3C`) despawn with `Eff00(0)` (`spr 206`), never `Eff 0x2B`; `Lockon1..3` turret `Atk 0x59` (`0x0807ADCD` US) spawns at `0x0807B214` US (`SpawnAttack(0x59)`), not `Eff00_Spawn`.
7. **`Recov10..50` Dim Despite Flags.** `Recov10/30/50` have `+0x0E = 0x5000` in `ChipDataTable`, yet `em00atk[12]` ignores `+0x0E` and routes all 8 `Recov` chips through `RecovHelper` (`0x0809843C`) into `dim[0]` (`0x0809832D`).

---

### 3. Family Breakdown & Per-Chip Specifications (`70` Chips)

#### 3.1 Shield & Defense Families (`fam=6`: `1` chip, `fam=10`: `9` chips, `fam=24`: `1` chip)

- **`MetGuard` (`fam=6`).** `em00atk[6]` (`0x08057B59` US / `0x08057901` JP) locks user for `8`f startup, plays `SFX 140` (`0x8C`), spawns `Atk 0x07` (`0x0806FE3F` US / `0x0806FBBB` JP, spawner `0x0806FF1E` US / `0x0806FC9A` JP) loading `spr 111` from `u8[2]{111, 178}` at `0x0806FE3C`, and sets `obj+0x68 = 1` for up to `180`f (`0xB4`) while `A` or `B` is held (`keypad & 3`). Any hit reaching `Act00_DamageIntake` sets `navi_data[+0x54][+0x05] = 1`, triggering `anim 2` flash (`0` dmg, no counter wave).
- **`Barrier` / `BblWrap1..3` / `*Aura` / `LeafShld` (`fam=10`).** `em00atk[10]` (`0x08057EA3` US / `0x08057C4B` JP) clears any existing barrier/stealth/IronBody via `0x080575FC` US and queues `dim[23]` (`0x08099B09` US / `0x0809983D` JP) to apply `obj+0x63` via `BarrierObj63Table`. Only `BblWrap1..3` (`navi+0x0C != 0`) clear on turn reset (`Act00_TurnReset`); `Barrier`, `LeafShld`, and all four Auras persist across turns.
- **`IronShld` (`fam=24`).** `em00atk[24]` (`0x08058601` US / `0x080583A9` JP) waits `8`f and holds while `A` is held (`navi+0x1E & 1`) and `navi+0x54 != 0`. Spawns `Atk 0x3D` (`0x08076DD9` US / `0x08076B35` JP, spawner `0x08076F88` US / `0x08076CE4` JP, `spr 154`, `ColAttr 10`); hits matching `0x830` break the shield (`anim 2`), whereas `0xC0` detaches `navi+0x54` and launches the shield forward at `8 px/f` for `100` Null (`ColAttr 29`).

| Chip | ID | Codes / El / +0x0E | Handler / Spawned IDs | Sprites / Anims / Pal / SFX | Verified Timing & Mechanics |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `MetGuard` | `34` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=6 sub=0`; `em00atk[6]`; `Atk 0x07` | `spr 111`, `anim 0->1->2`, facing match; `SFX 140` | Non-dimming; `8`f startup + `180`f max hold (`A/B`); blocks all hits (`0` dmg, white flash, no wave) |
| `LifeAura` | `84` | `A,H,K,M,P` / Null (`0`) / `0x00CC` | `fam=10 sub=4`; `em00atk[10]` -> `dim[23]` | `spr 182`, `pal 0`, `hidden 0x01C00000`, `-1`px y offset; `SFX 206` | `obj+0x63=0`; blocks `<100` dmg; `>=100` breaks while absorbing breaking hit; persists across turns |
| `AquaAura` | `85` | `D,E,L,R,S` / Aqua (`3`) / `0x5000` | `fam=10 sub=5`; `em00atk[10]` -> `dim[23]` | `spr 182`, `pal 3`, `hidden 0x00E00000`, `-1`px y offset; `SFX 206` | `obj+0x63=1`; blocks `<10` non-Elec; `>=10` absorbs & breaks; **`Elec` pierces & breaks**; persists across turns |
| `FireAura` | `86` | `B,G,I,N,T` / Fire (`2`) / `0x00CC` | `fam=10 sub=6`; `em00atk[10]` -> `dim[23]` | `spr 182`, `pal 1`, `hidden 0x01600000`, `-1`px y offset; `SFX 206` | `obj+0x63=2`; blocks `<40` non-Aqua; `>=40` absorbs & breaks; **`Aqua` pierces & breaks**; persists across turns |
| `WoodAura` | `87` | `C,F,J,O,Q` / Wood (`4`) / `0x00CC` | `fam=10 sub=7`; `em00atk[10]` -> `dim[23]` | `spr 182`, `pal 2`, `hidden 0x01A00000`, `-1`px y offset; `SFX 206` | `obj+0x63=3`; blocks `<80` non-Fire; `>=80` absorbs & breaks; **`Fire` pierces & breaks**; persists across turns |
| `BblWrap1` | `130` | `C,E,G,I,M` / Aqua (`3`) / `0x00CC` | `fam=10 sub=1`; `em00atk[10]` -> `dim[23]` | `spr 185`, `Eff00(39)` (`spr 185 anim 1`); `SFX 171/173` | `obj+0x63=0x81`, `navi+0xC=1`; absorbs 1 non-Elec hit (`Elec` pierces); regenerates in **`240`f** (`0x08058BEA`); resets at turn end |
| `BblWrap2` | `131` | `D,F,H,K,N` / Aqua (`3`) / `0x00CC` | `fam=10 sub=2`; `em00atk[10]` -> `dim[23]` | `spr 185`, `Eff00(39)` (`spr 185 anim 1`); `SFX 171/173` | `obj+0x63=0x81`, `navi+0xC=2`; absorbs 1 non-Elec hit (`Elec` pierces); regenerates in **`180`f** (`0x08058BEA`); resets at turn end |
| `BblWrap3` | `132` | `A,B,L,Q,R` / Aqua (`3`) / `0x00CC` | `fam=10 sub=3`; `em00atk[10]` -> `dim[23]` | `spr 185`, `Eff00(39)` (`spr 185 anim 1`); `SFX 171/173` | `obj+0x63=0x81`, `navi+0xC=3`; absorbs 1 non-Elec hit (`Elec` pierces); regenerates in **`120`f** (`0x08058BEA`); resets at turn end |
| `IronShld` | `145` | `A,B,O,R,T` / Null (`0`) / `0x00CC` | `fam=24 sub=0`; `em00atk[24]`; `Atk 0x3D` | `spr 154`, `anim 0/1/2` | Non-dimming; `8`f startup + `A`-hold; `ColAttr 10`; `0x830` breaks; `0xC0` launches at `8 px/f` (`100` Null, `ColAttr 29`) |
| `LeafShld` | `146` | `C,D,F,K,Q` / Wood (`4`) / `0x00CC` | `fam=10 sub=8`; `em00atk[10]` -> `dim[23]` | `spr 186`; `SFX 206` | `obj+0x63=0x82`; heals caller by `r2+r3+r6+r7` (`HealActorHP`) & clears; **`Fire` (`r4`) unblocked**; persists across turns |
| `Barrier` | `147` | `D,F,M,R,S` / Null (`0`) / `0x00CC` | `fam=10 sub=0`; `em00atk[10]` -> `dim[23]` | `spr 112`; `SFX 206` | `obj+0x63=0x80`; absorbs 1 hit of any element/damage then clears; persists across turns |

---

#### 3.2 Panel-Destruction & Buster-Override Families (`fam=11`: `2` chips, `fam=21`: `4` chips, `fam=22`: `2` chips, `fam=27`: `1` chip)

- **`X-Panel1/3` (`fam=11`).** `em00atk[11]` (`0x08057EF9` US / `0x08057CA1` JP) runs a `20`f non-dimming startup, then checks target panels `(x+dir, y)` (`sub=0`) or `(x+dir, y-1..y+1)` (`sub=1`), breaking (`&~1`) unoccupied panels (`!(state & 0x02000C30)`) with `Eff00(43)` (`spr 245 anim 1`), dealing `10` Null via `Atk 0x18` (`ColAttr 1`) + `Eff00(1)` (`spr 211`) on occupied panels, and playing `SFX 123`.
- **`BstrGard / BstrBomb / BstrSwrd / BstrPnch` (`fam=21`).** `em00atk[21]` (`0x080827E1` US / `0x0808253D` JP) triggers `dim[4]` (`0x08098771` US / `0x080984CD` JP; `12 + 8`f after the banner + `40`f hold with `Eff00(44)` `spr 188 anim 0`) and stores `BstrOverrideTable[sub]` (`0x080827DC` US / `0x08082538` JP = `{34, 13, 4, 28}`) into `navi_data[+0x08]`. `Act00_B_Check` (`0x08056C10`) + `Bstr_Check` (`0x08058ACC`) redirect every `B` press (suppressing Buster charge) to execute the override chip via `GetChipData`.
- **`Geddon1/2` (`fam=22`).** `em00atk[22]` (`0x08082839` US / `0x08082595` JP) -> `dim[18]` (`0x080994B9` US / `0x080991ED` JP). After `48`f pre-wait, `Geddon1` steps `6`f/panel calling `CrackOrBreakPanel` (`0x08001520`) once on all intact uncracked panels; `Geddon2` steps `8`f/panel calling `0x08001520` twice on all unoccupied intact panels (`Eff00(43)`, `SFX 123`).
- **`BodyBurn` (`fam=27`).** `em00atk[27]` (`0x08058793` US / `0x0805853B` JP) stays in place, reads [five panel offsets](notes/bodyburn.md), and spawns `Atk 0x3F` (`0x08077235` US / `0x08076F91` JP, spawner `0x080773A8` US / `0x08077104` JP, `spr 118` anim `0->1->2`, `elem=2` Fire, `ColAttr 3`) on intact panels (`0x08002E80 & 1`) for `30`f active burn (`100` Fire; `CheckCollisionWrapper(2)` triggers `0x0800168A(25)` spawning `Eff00(27)` `spr 249`).

| Chip | ID | Codes / El / +0x0E | Handler / Spawned IDs | Sprites / Anims / Pal / SFX | Verified Timing & Mechanics |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `X-Panel1` | `64` | `B,D,G,L,S` / Null (`0`) / `0x5000` | `fam=11 sub=0`; `em00atk[11]`; `Atk 0x18` | `Eff00(43)` (`spr 245 anim 1`), `Eff00(1)` (`spr 211`); `SFX 123` | `20`f startup; breaks `(x+dir, y)` if unoccupied; occupied takes `10` Null (`ColAttr 1`) |
| `X-Panel3` | `65` | `B,D,G,L,S` / Null (`0`) / `0x5000` | `fam=11 sub=1`; `em00atk[11]`; `Atk 0x18` | `Eff00(43)` (`spr 245 anim 1`), `Eff00(1)` (`spr 211`); `SFX 123` | `20`f startup; breaks `(x+dir, y-1..y+1)` if unoccupied; occupied takes `10` Null (`ColAttr 1`) |
| `Geddon1` | `79` | `F,H,J,L,N` / Null (`0`) / `0x5000` | `fam=22 sub=0`; `em00atk[22]` -> `dim[18]` | `Eff00(43)` (`spr 245 anim 1`); `SFX 123` | `48`f pre-wait; cracks all intact uncracked panels at `6`f/panel via `CrackOrBreakPanel` |
| `Geddon2` | `80` | `A,B,E,I,K` / Null (`0`) / `0x00CC` | `fam=22 sub=1`; `em00atk[22]` -> `dim[18]` | `Eff00(43)` (`spr 245 anim 1`); `SFX 123` | `48`f pre-wait; breaks all unoccupied intact panels (`8`f/panel, `CrackOrBreakPanel` twice) |
| `BstrGard` | `108` | `A,G,K,N,R` / Null (`0`) / `0x00CC` | `fam=21 sub=0`; `em00atk[21]` -> `dim[4]` | `Eff00(44)` (`spr 188 anim 0`); `MetGuard` (`spr 111`) | `12 + 8`f after the banner + `40`f hold; sets `navi_data[+0x08]=34` (`MetGuard`, `0` atk, `em00atk[6]`) on `B` |
| `BstrBomb` | `109` | `D,H,J,O,T` / Null (`0`) / `0x00CC` | `fam=21 sub=1`; `em00atk[21]` -> `dim[4]` | `Eff00(44)` (`spr 188 anim 0`); `MiniBomb` assets | `12 + 8`f after the banner + `40`f hold; sets `navi_data[+0x08]=13` (`MiniBomb`, `50` Null, `em00atk[0] sub=16`) on `B` |
| `BstrSwrd` | `110` | `B,E,L,P,S` / Null (`0`) / `0x00CC` | `fam=21 sub=2`; `em00atk[21]` -> `dim[4]` | `Eff00(44)` (`spr 188 anim 0`); `Sword` assets | `12 + 8`f after the banner + `40`f hold; sets `navi_data[+0x08]=4` (`Sword`, `80` Null, `em00atk[0] sub=12`) on `B` |
| `BstrPnch` | `111` | `C,F,I,M,Q` / Null (`0`) / `0x00CC` | `fam=21 sub=3`; `em00atk[21]` -> `dim[4]` | `Eff00(44)` (`spr 188 anim 0`); `GutsPnch` assets | `12 + 8`f after the banner + `40`f hold; sets `navi_data[+0x08]=28` (`GutsPnch`, `60` Null, `em00atk[0] sub=36`) on `B` |
| `BodyBurn` | `55` | `E,F,K,M,N` / Fire (`2`) / `0x00CC` | `fam=27 sub=0`; `em00atk[27]`; `Atk 0x3F` | `spr 118` (`anim 0->1->2`), `Eff00(27)` (`spr 249`) | `100` Fire on the user’s panel and the four orthogonal neighbors. Spawns `30`f `Atk 0x3F` fire hazards (`ColAttr 3`, hit `ColAttr 2` -> `Eff00(27)`) |

---

#### 3.3 Recovery Family (`fam=12`: `8` chips)

All 8 `Recov` chips route through `em00atk[12]` (`0x0805803B` US / `0x08057DE3` JP) -> `RecovHelper` (`0x0809843C` US / `0x08098198` JP) -> `dim[0]` (`0x0809832D` US / `0x08098089` JP). After a `30`f banner fade-in, `dim[0]` spawns `Eff00(14)` (`spr 230 anim 0`), adds `RecovAmountTable[sub]` (`0x080983F4` US) clamped to max HP (`obj+0x22`) if `HP != 0`, plays `SFX 114` (`0x72`), and holds `60`f.

| Chip | ID | Codes / El / +0x0E | Handler / Spawned IDs | Sprites / Anims / SFX | Heal Amount (`0x080983F4`) & Notes |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `Recov10` | `67` | `A,C,E,G,L` / Null (`0`) / `0x5000` | `fam=12 sub=0`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+10` HP (`30`f banner + `60`f hold; dims despite `0x5000`) |
| `Recov30` | `68` | `A,C,E,G,L` / Null (`0`) / `0x5000` | `fam=12 sub=1`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+30` HP (`30`f banner + `60`f hold; dims despite `0x5000`) |
| `Recov50` | `69` | `A,C,E,G,L` / Null (`0`) / `0x5000` | `fam=12 sub=2`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+50` HP (`30`f banner + `60`f hold; dims despite `0x5000`) |
| `Recov80` | `70` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=12 sub=3`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+80` HP (`30`f banner + `60`f hold) |
| `Recov120` | `71` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=12 sub=4`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+120` HP (`30`f banner + `60`f hold) |
| `Recov150` | `72` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=12 sub=5`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+150` HP (`30`f banner + `60`f hold) |
| `Recov200` | `73` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=12 sub=6`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+200` HP (`30`f banner + `60`f hold) |
| `Recov300` | `74` | `A,C,E,G,L` / Null (`0`) / `0x00CC` | `fam=12 sub=7`; `em00atk[12]` -> `dim[0]` | `Eff00(14)` (`spr 230 anim 0`); `SFX 114` | `+300` HP (`30`f banner + `60`f hold) |

---

#### 3.4 `family_idx = 13` Arena, Buff, Trap, Summon & Turret Chips (`42` chips, `id <= 142`)

All 42 chips enter `em00atk[13]` (`0x08058081` US / `0x08057E29` JP) and read `(dim_id, dim_sub)` from `Fam13SubTable` (`0x080580C0` US / `0x08057E68` JP) before queuing `SetDimming`.

##### A. Field Control, Utility, Invisibility & Gauge Chips (`12` chips)

| Chip | ID | Codes / El / +0x0E | `sub` -> `(dim, dsub)` & Handlers | Sprites / SFX | Exact Timings & Mechanics |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `Steal` | `76` | `A,E,L,P,S` / Null (`0`) / `0x5000` | `0 -> (2, 2)`; `dim[2]`; `Atk 0x17` | `spr 126` (`Atk 0x17`), `Eff00(1)` (`spr 211`); `SFX 120`, `121` | `30`f banner; targets frontmost enemy col; 3 pods drop `32`f (`SFX 121`), permanently flip col unless `ColAttr 52` or `0x02000400` (`10` Null on top pod + `Eff00(1)`); `60`f hold |
| `Escape` | `82` | `F,H,J,L,N` / Null (`0`) / `0x5000` | `1 -> (8, 0)`; `dim[8]`; `Escape_Helper`, `EscapePvECheck` | `Eff00(22/23)` (`spr 0 anim 3/2`); `SFX 124` | `30`f banner; `Eff00(22)` + `SFX 124`; PvE exits battle via `0x08006BC0`; NetBattle waits `60`f then shows `Eff00(23)` fail |
| `Interupt` | `83` | `F,H,J,L,N` / Null (`0`) / `0x00CC` | `29 -> (28, 0)`; `dim[28]` | `Eff00(41)` (`spr 195 anim 0`, `60`f); `SFX 207` | `30`f banner; wipes opponent chip queue (`[+0x6A..6F]=0xFF`, plus `0x78..7D` if `side==1`), sets `gBattleState[+0x68]` bit `(29-side)`; `90`f hold |
| `Repair` | `88` | `A,G,H,K,S` / Null (`0`) / `0x00CC` | `2 -> (9, 0)`; `dim[9]`; `RepairPanels` (`0x0800176C`) | `SFX 121` | `30`f banner; restores intact/uncracked (`|=1, &=~4`) on all caller panels (`x=1..3` or `4..6`); `60`f hold |
| `Invis1` | `100` | `I,J,L,O,Q` / Null (`0`) / `0x00CC` | `8 -> (15, 0)`; `dim[15]`; `Act00_InvisTick` | `SFX 145` (start), `146` (end) | `navi_data[+0x0D]=1` full intangibility for **`360`f** (`6`s); persists across turn end |
| `Invis2` | `101` | `A,C,F,J,M` / Null (`0`) / `0x00CC` | `9 -> (15, 1)`; `dim[15]`; `Act00_InvisTick` | `SFX 145` (start), `146` (end) | `navi_data[+0x0D]=1` full intangibility for **`480`f** (`8`s); persists across turn end |
| `Invis3` | `102` | `B,D,H,K,N` / Null (`0`) / `0x00CC` | `10 -> (15, 2)`; `dim[15]`; `Act00_InvisTick` | `SFX 145` (start), `146` (end) | `navi_data[+0x0D]=1` full intangibility for **`600`f** (`10`s); persists across turn end |
| `IronBody` | `103` | `C,D,L,Q,R` / Null (`0`) / `0x00CC` | `20 -> (24, 0)`; `dim[24]`; `Act00_InvisBodySet`, `Act00_IronBodyExpire` | `pal 3` (side `0`) / `pal 7` (side `1`); `SFX 208` | Clears Stealth/Barriers (`0x080575FC`); **`1800`f** (`30`s), `obj+0x6C|=0x40`, `obj+0x62=8`; blocks movement (`0x08056B5C`); scales dmg to `(dmg+7)>>3` without flinch; grants `60`f `Invis` on expiry |
| `SloGauge` | `118` | `H,K,N,O,Q` / Null (`0`) / `0x00CC` | `24 -> (26, 0)`; `dim[26]`; `SloFstGauge_Banner` (`0x08007250`) | HUD gauge arrows (`VRAM 0x3B4..0x3BD`, OBJ pal 13 `CustomIconPal`); no SFX | `30`f banner; halves `gBattleState[+0x12]` speed (`0x20` -> `0x10`, `1024`f Custom Gauge); `70`f (`0x46`) hold |
| `FstGauge` | `119` | `A,C,E,L,N` / Null (`0`) / `0x00CC` | `25 -> (26, 1)`; `dim[26]`; `SloFstGauge_Banner` (`0x08007250`) | HUD gauge arrows (`VRAM 0x3B4..0x3BD`, OBJ pal 13 `CustomIconPal`); no SFX | `30`f banner; doubles `gBattleState[+0x12]` speed (`0x20` -> `0x40`, `256`f Custom Gauge); `70`f (`0x46`) hold |
| `Dropdown` | `137` | `A,B,O,R,T` / Null (`0`) / `0x00CC` | `11 -> (15, 3)`; `dim[15]`; `SetPopupImm` (`0x08058B0A`) | Caller becomes semi-invisible | `navi_data[+0x0D]=2`; untimed untargetable state until next chip activation (`SetPopupImm` clears) or turn end |
| `Popup` | `138` | `C,D,H,K,N` / Null (`0`) / `0x00CC` | `12 -> (15, 4)`; `dim[15]`; `Act00_DamageIntake` | Caller drops underground | `navi_data[+0x0D]=3`; immune while `obj+0x66 == 0` (vulnerable only while attacking); stripped on turn end (`Act00_TurnReset`) |

##### B. Cubes, Mines, Bombs, Candles, Anubis, Remobits, Clouds, Snakes, Drain, Dynamyt & Lockon (`30` chips)

| Chip | ID | Codes / El / +0x0E | `sub` -> `(dim, dsub)` & Handlers | Sprites / Pal / SFX | Exact Timings, HP, `ColAttr` & Mechanics |
| :--- | :---: | :--- | :--- | :--- | :--- |
| `IceCube` | `94` | `A,C,I,L,M` / Aqua (`3`) / `0x00CC` | `3 -> (10, 0)`; `dim[10]`; `Atk 0x25` (`0x080735F5`) | `spr 137`, `2x Eff 0x17` (`spr 150,139,137`); `SFX 147,111,149` | `100` HP, `900`f timer; spawns **1** cube at `(x+dir, y)`; Knockback slides continuously across panels (`200` Null, `ColAttr 17`); `gObstacleSlots` |
| `RockCube` | `95` | `B,E,G,M,O` / Null (`0`) / `0x00CC` | `4 -> (10, 1)`; `dim[10]`; `Atk 0x25` (`0x080735F5`) | `spr 139`, `2x Eff 0x17` (`spr 150,139,137`); `SFX 147,111,149` | `100` HP, `900`f timer; shuffles unoccupied intact panels and spawns **up to 3** cubes; Knockback slides 1 panel (`10`f at `4 px/f`, `200` Null, `ColAttr 17`); `gObstacleSlots` |
| `TimeBom1` | `97` | `E,G,J,L,Q` / Null (`0`) / `0x00CC` | `5 -> (12, 0)`; `dim[12]`; `Atk 0x1E` (`0x080723DD`), `Eff 0x11` | `spr 132`, `Eff00(11)` (`spr 215`), `Eff 0x11` (`spr 206`); `SFX 138,139,118` | `21`f wait; front enemy column, prefer free panels; `10` HP, `190`f fuse (`60,60,60,10`); slideable 1 tile (`4 px/f` x `10`f, `!0x4830`); blast `3` rows x `Eff 0x11` (on animation end, `80` Null, `ColAttr 21`) |
| `TimeBom2` | `98` | `C,F,J,L,S` / Null (`0`) / `0x00CC` | `6 -> (12, 1)`; `dim[12]`; `Atk 0x1E` (`0x080723DD`), `Eff 0x11` | `spr 132`, `Eff00(11)` (`spr 215`), `Eff 0x11` (`spr 206`); `SFX 138,139,118` | `21`f wait; front enemy column, prefer free panels; `10` HP, `190`f fuse; early kill = single `Eff00(11)`; fuse 0 spawns `3` rows x `Eff 0x11` (`120` Null, `ColAttr 21`) |
| `TimeBom3` | `99` | `A,B,G,O,P` / Null (`0`) / `0x00CC` | `7 -> (12, 2)`; `dim[12]`; `Atk 0x1E` (`0x080723DD`), `Eff 0x11` | `spr 132`, `Eff00(11)` (`spr 215`), `Eff 0x11` (`spr 206`); `SFX 138,139,118` | `21`f wait; front enemy column, prefer free panels; `10` HP, `190`f fuse; early kill = single `Eff00(11)`; fuse 0 spawns `3` rows x `Eff 0x11` (`160` Null, `ColAttr 21`) |
| `Mine1` | `124` | `G,H,M,N,P` / Null (`0`) / `0x00CC` | `13 -> (21, 0)`; `dim[21]`; `Atk 0x35` (`0x08075799`) | `spr 159` (`pal 0`), `Eff00(36)` (`spr 262`); `SFX 177,118` | `60`f spin; shuffles empty opponent panels, hops `15 x 4`f, `30`f settle invisible; triggers on `(panel & 0x830) \|\| !(panel & 1)` -> `2`f reveal -> `160` Null (`ColAttr 43`) |
| `Mine2` | `125` | `C,E,G,J,L` / Null (`0`) / `0x00CC` | `14 -> (21, 1)`; `dim[21]`; `Atk 0x35` (`0x08075799`) | `spr 159` (`pal 1`), `Eff00(37)` (`spr 266`); `SFX 177,118` | Same placement/stealth timings as `Mine1`; triggers for `180` Null (`ColAttr 43`) with `Eff00(37)` |
| `Mine3` | `126` | `A,B,O,R,T` / Null (`0`) / `0x00CC` | `15 -> (21, 2)`; `dim[21]`; `Atk 0x35` (`0x08075799`) | `spr 159` (`pal 2`), `Eff00(37)` (`spr 266`); `SFX 177,118` | Same placement/stealth timings as `Mine1`; triggers for `200` Null (`ColAttr 43`) with `Eff00(37)` |
| `Cloud` | `91` | `B,G,H,O,R` / Aqua (`3`) / `0x00CC` | `16 -> (19, 0)`; `dim[19]`; `Atk 0x24`, `Eff 0x12` | `spr 144`, `Eff 0x12` (`spr 145`), `Eff00(28)` (`spr 251`); `SFX 154,155` | `21`f wait, `48`f hold; `4 px/f` dash + `20`f wait; bounces `z=-12..+36` px at `vy=0x4CCC` (`0.3 px/f`) for `255`f raining `Eff 0x12` q `15`f (`30` Aqua, `ColAttr 3`) |
| `Cloudier` | `92` | `A,D,I,M,P` / Aqua (`3`) / `0x00CC` | `17 -> (19, 1)`; `dim[19]`; `Atk 0x24`, `Eff 0x12` | `spr 144`, `Eff 0x12` (`spr 145`), `Eff00(28)` (`spr 251`); `SFX 154,155` | Same timings as `Cloud`; `vy=0x8000` (`0.5 px/f`), deals `50` Aqua (`ColAttr 3`) |
| `Cloudest` | `93` | `C,F,J,K,O` / Aqua (`3`) / `0x00CC` | `18 -> (19, 2)`; `dim[19]`; `Atk 0x24`, `Eff 0x12` | `spr 144`, `Eff 0x12` (`spr 145`), `Eff00(28)` (`spr 251`); `SFX 154,155` | Same timings as `Cloud`; `vy=0xB333` (`0.7 px/f`), deals `100` Aqua (`ColAttr 3`) |
| `Anubis` | `142` | `C,L,N,Q,T` / Null (`0`) / `0x00CC` | `19 -> (22, 0)`; `dim[22]`; `Atk 0x3B` (`0x080768F5`), `Eff 0x2C` | `spr 177`, `Eff 0x2C` (`spr 245`, `+2 px/f` z rise); `SFX 126` | `21`f wait, `96`f hold; `100` HP, `3000`f; drops `160` px at `8 px/f` (`20`f); odd frames set `gBattleState[+0x68]` bit `(31-side)` (`1` HP/2f poison drain); spawns `Eff 0x2C` q `16`f |
| `Candle1` | `115` | `C,F,I,P,S` / Null (`0`) / `0x00CC` | `21 -> (25, 0)`; `dim[25]`; `Atk 0x3C` (`0x08076B7B`) | `spr 173` (`pal 0`), `Eff00(0)` (`spr 206`); `SFX 111,112,118` | `20` HP, `3000`f timer; heals caller `+1` HP every **`30`f** (`0x08076B74`); break plays `SFX 118` + `Eff00(0)` |
| `Candle2` | `116` | `B,E,G,J,L` / Null (`0`) / `0x00CC` | `22 -> (25, 1)`; `dim[25]`; `Atk 0x3C` (`0x08076B7B`) | `spr 173` (`pal 1`), `Eff00(0)` (`spr 206`); `SFX 111,112,118` | `50` HP, `3000`f timer; heals caller `+1` HP every **`12`f** (`0x08076B74`) |
| `Candle3` | `117` | `A,D,H,K,M` / Null (`0`) / `0x00CC` | `23 -> (25, 2)`; `dim[25]`; `Atk 0x3C` (`0x08076B7B`) | `spr 173` (`pal 2`), `Eff00(0)` (`spr 206`); `SFX 111,112,118` | `10` HP, `3000`f timer; heals caller `+1` HP every **`8`f** (`0x08076B74`) |
| `Remobit1` | `105` | `A,C,F,N,O` / Elec (`1`) / `0x00CC` | `26 -> (27, 0)`; `dim[27]`; `Atk 0x3E` + `0x39`, `Eff 0x2A` | `spr 75` (`anim 4`, `Eff00(40)` `anim 5`), `Eff 0x2A` (`spr 75`); `SFX 126,187,123` | `21`f wait, `96`f hold; tower `10` HP (`3000`f, `20`f drop); drone `z=40` px patrols at `0x4CCC`, [targets solid enemy panels](notes/field-summons.md#remobit-patrol-and-strike) -> `30`f windup -> `80` Elec (`DealTileDamage`) + panel break -> `30`f cooldown |
| `Remobit2` | `106` | `B,D,E,H,I` / Elec (`1`) / `0x00CC` | `27 -> (27, 1)`; `dim[27]`; `Atk 0x3E` + `0x39`, `Eff 0x2A` | `spr 75`, `Eff00(40)`, `Eff 0x2A`; `SFX 126,187,123` | Same tower/timings as `Remobit1`; patrol speed `0x8000` (`0.5 px/f`), `100` Elec + breaks unoccupied intact panel |
| `Remobit3` | `107` | `G,J,K,P,Q` / Elec (`1`) / `0x00CC` | `28 -> (27, 2)`; `dim[27]`; `Atk 0x3E` + `0x39`, `Eff 0x2A` | `spr 75`, `Eff00(40)`, `Eff 0x2A`; `SFX 126,187,123` | Same tower/timings as `Remobit1`; patrol speed `0xB333` (`0.7 px/f`), `120` Elec + breaks unoccupied intact panel |
| `Drain1` | `121` | `A,B,D,K,O` / Null (`0`) / `0x00CC` | `33 -> (34, 0)`; `dim[34]`; `Act 0x38` (`0x08069265`) | `spr 0` (`anim 21->22->3`, `pal 0/4`), `Atk 0x00` (`r4=0x00C00000/180`); `SFX 148` | Hides caller (`obj+0 &= ~2`), flies row at `10 px/f` (`0x000A0000`), hits occupied enemy panels (`&0x18`) for `50` Null (`ColAttr 25`) + heals caller `50` HP (`HealActorHP`), restores caller at edge |
| `Drain2` | `122` | `A,C,H,N,T` / Null (`0`) / `0x00CC` | `34 -> (34, 1)`; `dim[34]`; `Act 0x38` (`0x08069265`) | `spr 0` (`anim 21->22->3`, `pal 0/4`); `SFX 148` | Same flight/heal mechanics as `Drain1`; deals `70` Null and heals `70` HP per hit |
| `Drain3` | `123` | `A,E,F,L,Q` / Null (`0`) / `0x00CC` | `35 -> (34, 2)`; `dim[34]`; `Act 0x38` (`0x08069265`) | `spr 0` (`anim 21->22->3`, `pal 0/4`); `SFX 148` | Same flight/heal mechanics as `Drain1`; deals `90` Null and heals `90` HP per hit |
| `Snakegg1` | `49` | `B,E,G,M,N` / Wood (`4`) / `0x00CC` | `36 -> (40, 0)`; `dim[40]`; `Atk 0x4E` (`0x0807968D`) | `spr 191->190` (`pal 0`), `Eff00(43)` (`spr 245`); `SFX 175` | `30` HP, Wood (`elem 4`), `ColAttr 25`; drops `160` px at `8 px/f` (`20`f), hops `16` times (`25`f/hop) between adjacent solid enemy panels, including occupied targets, for `130` Wood |
| `Snakegg2` | `50` | `C,E,H,N,P` / Elec (`1`) / `0x00CC` | `37 -> (40, 1)`; `dim[40]`; `Atk 0x4E` (`0x0807968D`) | `spr 191->190` (`pal 1`), `Eff00(43)` (`spr 245`); `SFX 175` | `30` HP, Elec (`elem 1`), `ColAttr 48` ([Drain, 10 HP per step for 600f](notes/field-summons.md#snakegg2-and-iceman)); same `20`f drop & `16` x `25`f hops for `140` Elec |
| `Snakegg3` | `51` | `A,C,F,L,S` / Fire (`2`) / `0x00CC` | `38 -> (40, 2)`; `dim[40]`; `Atk 0x4E` (`0x0807968D`), `Eff 0x05` | `spr 191->190` (`pal 2`), `Eff 0x05` (`spr 118`), `Eff00(43)`; `SFX 175` | `30` HP, Fire (`elem 2`), `ColAttr 25`; on landing spawns `Eff 0x05` (`100` Fire) before `16` x `25`f hops for `150` Fire |
| `Dynamyt1` | `139` | `B,G,O,Q,S` / Null (`0`) / `0x00CC` | `39 -> (41, 0)`; `dim[41]`; `Atk 0x4A` (`0x08078D49`), `Eff 0x40`, `0x42` | `spr 193` (`pal 0`), `Eff 0x40` (`spr 194`), `Eff 0x42` (`spr 215`), `Eff00(11)`/`(0)`; `SFX 147,118` | `30` HP, `3000`f; sparks `2x Eff 0x40` q `24`f; scans `(+dir, 0)` -> `8`f countdown -> spawns `2x Eff 0x42` rays along `(+dir, 0)` (`9`f/panel, `100` Null, `ColAttr 1`) + `Eff00(11)`; early kill = `Eff00(0)` + `SFX 112` |
| `Dynamyt2` | `140` | `A,C,K,M,N` / Null (`0`) / `0x00CC` | `40 -> (41, 1)`; `dim[41]`; `Atk 0x4A`, `Eff 0x40`, `0x42` | `spr 193` (`pal 1`), `Eff 0x40` (`spr 194`), `Eff 0x42` (`spr 215`); `SFX 147,118` | Scans forward diagonals `(+dir, -1)` and `(+dir, +1)` -> `8`f countdown -> `2x Eff 0x42` along forward diagonals (`9`f/panel, `120` Null, `ColAttr 1`) |
| `Dynamyt3` | `141` | `G,K,M,O,P` / Null (`0`) / `0x00CC` | `41 -> (41, 2)`; `dim[41]`; `Atk 0x4A`, `Eff 0x40`, `0x42` | `spr 193` (`pal 2`), `Eff 0x40` (`spr 194`), `Eff 0x42` (`spr 215`); `SFX 147,118` | Scans vertical neighbors `(0, -1)` and `(0, +1)` -> `8`f countdown -> `2x Eff 0x42` up and down column (`9`f/panel, `150` Null, `ColAttr 1`) |
| `Lockon1` | `61` | `C,D,H,I,L` / Null (`0`) / `0x00CC` | `42 -> (47, 0)`; `dim[47]`; `Atk 0x59` (`0x0807ADCD`) + `0x53` + `0x19` | `spr 82`, `spr 143` (reticle), `Atk 0x00` (`r4=0x010B0000`), `Eff00(18)` (`spr 231`), `Eff00(45)` (`spr 275`); `SFX 152,226,224` | Turret `10` HP, `3000`f, `ColAttr 28`; reticle hops q `15`f (`SFX 226`); [moving lock](notes/field-summons.md#lockon-moving-target) (`SFX 152`) -> `60`f wait -> `16`f rise -> `30`f hold -> `10` shots q `10`f (`10` Null, `SFX 224`) -> `16`f drop |
| `Lockon2` | `62` | `B,E,G,H,M` / Null (`0`) / `0x00CC` | `43 -> (47, 1)`; `dim[47]`; `Atk 0x59` + `0x53` + `0x19` | `spr 82`, `spr 143`, `Eff00(18)`, `Eff00(45)`; `SFX 152,226,224` | Reticle hops q `12`f (`0x0807A080`); `10` shots q `10`f dealing `15` Null each |
| `Lockon3` | `63` | `A,D,K,N,O` / Null (`0`) / `0x00CC` | `44 -> (47, 2)`; `dim[47]`; `Atk 0x59` + `0x53` + `0x19` | `spr 82`, `spr 143`, `Eff00(18)`, `Eff00(45)`; `SFX 152,226,224` | Reticle hops q `9`f (`0x0807A080`); `10` shots q `10`f dealing `20` Null each |

---

---

## 3. Navi Summon Chips (Batch 3C: `49` Chips across `17` Navis — `family_idx == 16`)

### 1. Shared Dispatch, Dimming Sequences, & Combat Rules

#### 1.1 `em00atk` Entry & `gDimmingChipJumpTable` Architecture
- **Chip Table (`ChipDataTable`)**: `0x08007D70` (`AREE`) / `0x08007D3C` (`AREJ`), stride `0x1C` (`28` B), indexed via `GetChipData` (`0x08007D60` / `0x08007D2C`). Every `family_idx == 16` chip encodes `ChipData[+0x06] = 0x40` (`16 * 4`) and `ChipData[+0x07] = sub_idx` (`0..48`).
- **`em00atk_Fam16_NaviChips`** (`0x08058122` `AREE` / `0x08057ECA` `AREJ`):
  1. Clears MegaMan's auxiliary flags (`0xF`) via `0x080571B0`.
  2. Looks up `(dim_id, dim_sub)` at `fam16_subtable[sub_idx * 2]` (`0x08058166` `AREE` / `0x08057F0E` `AREJ`, `49 × 2` B, `0` byte differences between `AREE` and `AREJ`).
  3. Calls `SetDimming(dim_id, dim_sub, obj[+0x16], NaviStats[+0x18])` (`0x08006A24` / `0x08006A14`), writing `gDimController` (`0x02007DE0`) and setting `[gBattleState + 0x18] = 1` (time-freeze active), `NaviStats[+0x04] = 1`, `obj[+0x67] = 4`.
- **`UpdateDimming` (`0x08006A52` / `0x08006A42`)** dispatches `gDimController[+0x04]` through `gDimmingChipJumpTable` (`0x080063E0` / `0x080063D0`, `52` entries).

#### 1.2 Shared Dimming Cadence & Regional Differences (`AREE` vs `AREJ`)
Two dimming templates govern all `17` Navis:

1. **Standard Pattern (`10` Navis: FireMan, NumbrMan, GutsMan, IceMan, SkullMan, Roll, ColorMan, ProtoMan, SharkMan, ElecMan)**:
   - Banner (`30`f): `ScreenFadeCmd(6, 4)` + `Banner_Display(4 + side, chip_id)` + `DimDarkenBattleHUD` (`0x08015818` / `0x0801579C`). Polls `Banner_Poll` (`0x080178EC`) then calls `Banner_Hide`.
   - Hide (`30`f): `Dim_HideMegaMan` (`0x080982B8` / `0x08098014`) hides caster MegaMan + weapon visibility and spawns `Eff[0x00]` var `0x16` (`Sprite[0]` `anim[3]`, `| 0x480` on side `1`), then waits `30`f.
   - Summon: calls `Act_*_Spawn`, sets `actor[+0x00] |= 4` (freeze-immune during dim), and plays `SFX 0xDE` (`222`).
   - Restore & Fade-out: once `[gDimController+0x03] != 0`, immediately calls `Dim_RestoreMegaMan` (`0x080982F2` / `0x0809804E`, `Eff[0x00]` var `0x17` -> `Sprite[0]` `anim[2]`) + `SFX 0x92` (`146`), then `ScreenFadeCmd(5, 4)` + `SetDimmingEnd` (`0x08006A48` / `0x08006A38`).
   - **US vs JP Diff (`DimRestoreBattleHUD`)**: `AREE` inserts `bl 0x08015800` (`DimRestoreBattleHUD`) before `SetDimmingEnd` in `Dim05`, `Dim06`, `Dim10`, `Dim1D`, `Dim1E`, `Dim23`, `Dim24`, `Dim25`, and `Dim26` (omitted in both regions for `Dim07`), whereas `AREJ` skips `0x08015784` in all `10` Standard-pattern Navis.
2. **Boss / Late Pattern (`7` Navis: WoodMan, StoneMan, PharoMan, ShadoMan, MagicMan, BombMan, Bass)**:
   - Same `30`f banner + `Dim_HideMegaMan`, followed by **`60`f** fade wait (instead of `30`f).
   - `SFX 0xDE` plays on spawn in `StoneMan` (`Dim11`), moves into `Act_Init` for `PharoMan`, `ShadoMan`, `MagicMan`, `BombMan`, and `Bass`, and is **omitted** for `WoodMan` (`Dim01`).
   - Post-action hold before `Dim_RestoreMegaMan`: **`30`f** (`WoodMan`, `StoneMan`, `PharoMan`, `ShadoMan`) or **`10`f** (`MagicMan`, `BombMan`, `Bass`). `MagicMan`, `BombMan`, and `Bass` also **omit `SFX 0x92`** on restore.
   - All `7` call `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) in **both** `AREE` and `AREJ`.

#### 1.3 Collision Flags, Elements, & Sprite Animation Timing
- **Element Enum (`obj[+0x1A]`)**: `0 = Null`, `1 = Elec`, `2 = Fire`, `3 = Aqua`, `4 = Wood`.
- **`ColAttr` (`0x080010F4` `AREE` / `0x080010E4` `AREJ`)**: `[side0, side1]` 32-bit pairs:
  - `ColAttr[0x01]` = `[0x00000040, 0x00000080]` (standard opposing team hurtboxes; no `0x08` obstacle break).
  - `ColAttr[0x03]` = `[0x00000048, 0x00000088]` (opposing team + `0x08` obstacle damage/break — also used directly by `Atk[0x18]` `BurstHit` across WoodMan, StoneMan, PharoMan, ShadoMan, MagicMan, BombMan, Bass).
  - `ColAttr[0x16]` = `[0x00200040, 0x00200080]` (adds `0x00200000` Stun/Freeze flag — used by `Atk[0x2B]` `IceSpikes`).
- **`Battle_SpawnPanelDmg` (`0x080010DA` -> `Atk[0x19]` `0x0807190C`) Endianness**: parameter `r4` unpacks little-endian to `obj[+0x4..+0x7]`: `byte0 = hit_vfx` (`0xFF` skips VFX; otherwise `elem != 0` forces `0x19 + elem`, e.g. `26=Elec, 27=Fire, 28=Aqua, 29=Wood`, while `0` with `Null` skips VFX), `byte2 = col_attr_idx`, `byte3 = check_attr_idx`.
- **Panel Grid Flags (`gPanelGrid`, `GetPanelFlags` `0x08002E80`)**: `0x01` = solid (non-broken), `0x02` = Side 1 owner bit (`(flags >> 1) & 1`), `0x10`/`0x20` = Side 0/1 actor tile masks, `0x00080000`/`0x00100000` = entity present (`[Side 1, Side 0]` targets).
- **Sprite Frame Timing (`0x0800238C` / `0x080025EC`)**: Each `0x14`-byte sprite anim frame holds `+0x10` `u8 delay` and `+0x12` `u8 flags` (`0x80` = end, `0x40` = loop). `anim_timer` counts down `delay -> 0`; on reaching `0` at an entry with `0x80`, `GetAnimStatus` (`0x080025EC`) exposes `0x80`, so `sum(delay)` equals the exact frame count to completion/loop boundary.

---

### 2. Master Dispatch Table (`49` Chips)

| ID | Chip (EN / JP) | Code | Elem | Atk | Rarity | Lib | Sub | Dim ID:Sub | Dim (`AREE` / `AREJ`) | Primary Actor | Attack / Effect | Summary |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| `148` | `PharoMan` (ファラオマン) | `P` | `Null` (`0`) | `100` | `4` | `170` | `36` | `0x2A:0` | `0x0809B084` / `0x0809AD88` | `Act[0x48]` (`0x0806D858` US / `0x0806D5D4` JP) | `Atk[0x54]` (`PharoLaser`) + `Eff[0x49]` (`PharoCoffin`) | Spawns `1..3` coffins on valid panels in the caster’s column |
| `149` | `PharoMn2` (ファラオマンV2) | `P` | `Null` (`0`) | `120` | `4` | `171` | `37` | `0x2A:1` | `0x0809B084` / `0x0809AD88` | `Act[0x48]` (`0x0806D858` US / `0x0806D5D4` JP) | `Atk[0x54]` (`PharoLaser`) + `Eff[0x49]` (`PharoCoffin`) | Spawns `1..3` coffins on valid panels in the caster’s column |
| `150` | `PharoMn3` (ファラオマンV3) | `P` | `Null` (`0`) | `140` | `4` | `172` | `38` | `0x2A:2` | `0x0809B084` / `0x0809AD88` | `Act[0x48]` (`0x0806D858` US / `0x0806D5D4` JP) | `Atk[0x54]` (`PharoLaser`) + `Eff[0x49]` (`PharoCoffin`) | Spawns `1..3` coffins on valid panels in the caster’s column |
| `151` | `ShadoMan` (シャドーマン) | `S` | `Null` (`0`) | `80` | `4` | `173` | `39` | `0x2B:0` | `0x0809B1AC` / `0x0809AEB0` | `Act[0x49]` (`0x0806DAA4` US / `0x0806D820` JP) | `Atk[0x55]` (`ShadoShuriken`), `0x0807A628` | 3 clones target top-HP / distinct enemies at `+20/30/40`f |
| `152` | `ShadoMn2` (シャドーマンV2) | `S` | `Null` (`0`) | `90` | `4` | `174` | `40` | `0x2B:1` | `0x0809B1AC` / `0x0809AEB0` | `Act[0x49]` (`0x0806DAA4` US / `0x0806D820` JP) | `Atk[0x55]` (`ShadoShuriken`), `0x0807A628` | 3 clones target top-HP / distinct enemies at `+20/30/40`f |
| `153` | `ShadoMn3` (シャドーマンV3) | `S` | `Null` (`0`) | `100` | `4` | `175` | `41` | `0x2B:2` | `0x0809B1AC` / `0x0809AEB0` | `Act[0x49]` (`0x0806DAA4` US / `0x0806D820` JP) | `Atk[0x55]` (`ShadoShuriken`), `0x0807A628` | 3 clones target top-HP / distinct enemies at `+20/30/40`f |
| `157` | `MagicMan` (マジックマン) | `M` | `Null` (`0`) | `100` | `2` | `158` | `42` | `0x2C:0` | `0x0809B398` / `0x0809B09C` | `Act[0x4A]` (`0x0806DC38` US / `0x0806D9B4` JP) | `Atk[0x56]` (`MagicCircle`) + `Eff[0x3B]` | Row scan; `25%` `1000` Null in PvE mode `0`, else normal |
| `158` | `MagicMn2` (マジックマンV2) | `M` | `Null` (`0`) | `120` | `3` | `159` | `43` | `0x2C:1` | `0x0809B398` / `0x0809B09C` | `Act[0x4A]` (`0x0806DC38` US / `0x0806D9B4` JP) | `Atk[0x56]` (`MagicCircle`) + `Eff[0x3B]` | Row scan; `25%` `1000` Null in PvE mode `0`, else normal |
| `159` | `MagicMn3` (マジックマンV3) | `M` | `Null` (`0`) | `140` | `4` | `160` | `44` | `0x2C:2` | `0x0809B398` / `0x0809B09C` | `Act[0x4A]` (`0x0806DC38` US / `0x0806D9B4` JP) | `Atk[0x56]` (`MagicCircle`) + `Eff[0x3B]` | Row scan; `25%` `1000` Null in PvE mode `0`, else normal |
| `160` | `Roll` (ロール) | `R` | `Null` (`0`) | `60` | `2` | `128` | `21` | `0x1E:0` | `0x0809A28C` / `0x08099FB8` | `Act[0x30]` (`0x08067BAC` US / `0x0806792C` JP) | `Eff[0x00]` (`0x0E,0x0F,0x10,0x19`) + `Eff[0x32]` (`RollHeart`) | Front-target slap hit + heals `[30, 50, 80]` HP |
| `161` | `Roll2` (ロールV2) | `R` | `Null` (`0`) | `80` | `3` | `129` | `22` | `0x1E:1` | `0x0809A28C` / `0x08099FB8` | `Act[0x30]` (`0x08067BAC` US / `0x0806792C` JP) | `Eff[0x00]` (`0x0E,0x0F,0x10,0x19`) + `Eff[0x32]` (`RollHeart`) | Front-target slap hit + heals `[30, 50, 80]` HP |
| `162` | `Roll3` (ロールV3) | `R` | `Null` (`0`) | `100` | `4` | `130` | `23` | `0x1E:2` | `0x0809A28C` / `0x08099FB8` | `Act[0x30]` (`0x08067BAC` US / `0x0806792C` JP) | `Eff[0x00]` (`0x0E,0x0F,0x10,0x19`) + `Eff[0x32]` (`RollHeart`) | Front-target slap hit + heals `[30, 50, 80]` HP |
| `163` | `GutsMan` (ガッツマン) | `G` | `Null` (`0`) | `40` | `2` | `131` | `9` | `0x07:0` | `0x08098AC0` / `0x0809880C` | `Act[0x19]` (`0x080603B4` US / `0x0806015C` JP) | `Atk[0x0E]` (`GutsWave`), `0x08070800` | Cracks solid enemy panels + 3-row waves ahead |
| `164` | `GutsMan2` (ガッツマンV2) | `G` | `Null` (`0`) | `70` | `3` | `132` | `10` | `0x07:1` | `0x08098AC0` / `0x0809880C` | `Act[0x19]` (`0x080603B4` US / `0x0806015C` JP) | `Atk[0x0E]` (`GutsWave`), `0x08070800` | Cracks solid enemy panels + 3-row waves ahead |
| `165` | `GutsMan3` (ガッツマンV3) | `G` | `Null` (`0`) | `100` | `4` | `133` | `11` | `0x07:2` | `0x08098AC0` / `0x0809880C` | `Act[0x19]` (`0x080603B4` US / `0x0806015C` JP) | `Atk[0x0E]` (`GutsWave`), `0x08070800` | Cracks solid enemy panels + 3-row waves ahead |
| `166` | `ProtoMan` (ブルース) | `B` | `Null` (`0`) | `140` | `2` | `134` | `27` | `0x24:0` | `0x0809A8FC` / `0x0809A618` | `Act[0x3C]` (`0x08069F74` US / `0x08069CF0` JP) | `Eff[0x07]` (`ProtoSlash`) + `Eff[0x00]` (`0x0F,0x10`) | Warps to front enemy, WideSword 3-row slash |
| `167` | `ProtoMn2` (ブルースV2) | `B` | `Null` (`0`) | `160` | `3` | `135` | `28` | `0x24:1` | `0x0809A8FC` / `0x0809A618` | `Act[0x3C]` (`0x08069F74` US / `0x08069CF0` JP) | `Eff[0x07]` (`ProtoSlash`) + `Eff[0x00]` (`0x0F,0x10`) | Warps to front enemy, WideSword 3-row slash |
| `168` | `ProtoMn3` (ブルースV3) | `B` | `Null` (`0`) | `180` | `4` | `136` | `29` | `0x24:2` | `0x0809A8FC` / `0x0809A618` | `Act[0x3C]` (`0x08069F74` US / `0x08069CF0` JP) | `Eff[0x07]` (`ProtoSlash`) + `Eff[0x00]` (`0x0F,0x10`) | Warps to front enemy, WideSword 3-row slash |
| `169` | `WoodMan` (ウッドマン) | `W` | `Wood` (`4`) | `60` | `2` | `161` | `0` | `0x01:0` | `0x08098454` / `0x080981B0` | `Act[0x01]` (`0x08058BF0` US / `0x08058998` JP, `variant=1` -> `0x080595D4` US / `0x0805937C` JP) | `Atk[0x02]` (`WoodTowr`), `0x0806F7F8` | 3-row column sweep across non-ally tiles |
| `170` | `WoodMan2` (ウッドマンV2) | `W` | `Wood` (`4`) | `80` | `3` | `162` | `1` | `0x01:1` | `0x08098454` / `0x080981B0` | `Act[0x01]` (`0x08058BF0` US / `0x08058998` JP, `variant=1` -> `0x080595D4` US / `0x0805937C` JP) | `Atk[0x02]` (`WoodTowr`), `0x0806F7F8` | 3-row column sweep across non-ally tiles |
| `171` | `WoodMan3` (ウッドマンV3) | `W` | `Wood` (`4`) | `100` | `4` | `163` | `2` | `0x01:2` | `0x08098454` / `0x080981B0` | `Act[0x01]` (`0x08058BF0` US / `0x08058998` JP, `variant=1` -> `0x080595D4` US / `0x0805937C` JP) | `Atk[0x02]` (`WoodTowr`), `0x0806F7F8` | 3-row column sweep across non-ally tiles |
| `172` | `FireMan` (ファイアマン) | `F` | `Fire` (`2`) | `100` | `2` | `137` | `3` | `0x05:0` | `0x0809886C` / `0x080985C8` | `Act[0x16]` (`0x0805F998` US / `0x0805F740` JP) | `Atk[0x11]` (`FireBeam`), `0x08070FBC` | Full-row flame chain ahead of MegaMan |
| `173` | `FireMan2` (ファイアマンV2) | `F` | `Fire` (`2`) | `120` | `3` | `138` | `4` | `0x05:1` | `0x0809886C` / `0x080985C8` | `Act[0x16]` (`0x0805F998` US / `0x0805F740` JP) | `Atk[0x11]` (`FireBeam`), `0x08070FBC` | Full-row flame chain ahead of MegaMan |
| `174` | `FireMan3` (ファイアマンV3) | `F` | `Fire` (`2`) | `150` | `4` | `139` | `5` | `0x05:2` | `0x0809886C` / `0x080985C8` | `Act[0x16]` (`0x0805F998` US / `0x0805F740` JP) | `Atk[0x11]` (`FireBeam`), `0x08070FBC` | Full-row flame chain ahead of MegaMan |
| `175` | `NumbrMan` (ナンバーマン) | `N` | `Null` (`0`) | `0` | `2` | `140` | `6` | `0x06:0` | `0x08098990` / `0x080986E4` | `Act[0x17]` (`0x0805FB98` US / `0x0805F940` JP) | `Atk[0x28]` (`NumbrDie`) + `Eff[0x11]` (`DieBomb`) + `Atk[0x00]` | RNG die throw (`roll * 10/20/30`), forward blast on all three rows |
| `176` | `NumbrMn2` (ナンバーマンV2) | `N` | `Null` (`0`) | `0` | `3` | `141` | `7` | `0x06:1` | `0x08098990` / `0x080986E4` | `Act[0x17]` (`0x0805FB98` US / `0x0805F940` JP) | `Atk[0x28]` (`NumbrDie`) + `Eff[0x11]` (`DieBomb`) + `Atk[0x00]` | RNG die throw (`roll * 10/20/30`), forward blast on all three rows |
| `177` | `NumbrMn3` (ナンバーマンV3) | `N` | `Null` (`0`) | `0` | `4` | `142` | `8` | `0x06:2` | `0x08098990` / `0x080986E4` | `Act[0x17]` (`0x0805FB98` US / `0x0805F940` JP) | `Atk[0x28]` (`NumbrDie`) + `Eff[0x11]` (`DieBomb`) + `Atk[0x00]` | RNG die throw (`roll * 10/20/30`), forward blast on all three rows |
| `178` | `StoneMan` (ストーンマン) | `S` | `Null` (`0`) | `100` | `2` | `143` | `15` | `0x11:0` | `0x08099388` / `0x080990BC` | `Act[0x1E]` (`0x08061C70` US / `0x08061A18` JP) | `Atk[0x26]` (`StoneRock`) + `Atk[0x18]` (`BurstHit`) | 3 jumps x `3/4/5` random enemy-panel rocks |
| `179` | `StoneMn2` (ストーンマンV2) | `S` | `Null` (`0`) | `100` | `3` | `144` | `16` | `0x11:1` | `0x08099388` / `0x080990BC` | `Act[0x1E]` (`0x08061C70` US / `0x08061A18` JP) | `Atk[0x26]` (`StoneRock`) + `Atk[0x18]` (`BurstHit`) | 3 jumps x `3/4/5` random enemy-panel rocks |
| `180` | `StoneMn3` (ストーンマンV3) | `S` | `Null` (`0`) | `100` | `4` | `145` | `17` | `0x11:2` | `0x08099388` / `0x080990BC` | `Act[0x1E]` (`0x08061C70` US / `0x08061A18` JP) | `Atk[0x26]` (`StoneRock`) + `Atk[0x18]` (`BurstHit`) | 3 jumps x `3/4/5` random enemy-panel rocks |
| `181` | `IceMan` (アイスマン) | `I` | `Aqua` (`3`) | `60` | `2` | `146` | `12` | `0x10:0` | `0x08099258` / `0x08098F94` | `Act[0x1D]` (`0x08061A64` US / `0x0806180C` JP) | `Atk[0x2B]` (`IceSpikes`) + `Atk[0x00]` | 3-row piercing ice spike wave + stun/freeze |
| `182` | `IceMan2` (アイスマンV2) | `I` | `Aqua` (`3`) | `80` | `3` | `147` | `13` | `0x10:1` | `0x08099258` / `0x08098F94` | `Act[0x1D]` (`0x08061A64` US / `0x0806180C` JP) | `Atk[0x2B]` (`IceSpikes`) + `Atk[0x00]` | 3-row piercing ice spike wave + stun/freeze |
| `183` | `IceMan3` (アイスマンV3) | `I` | `Aqua` (`3`) | `100` | `4` | `148` | `14` | `0x10:2` | `0x08099258` / `0x08098F94` | `Act[0x1D]` (`0x08061A64` US / `0x0806180C` JP) | `Atk[0x2B]` (`IceSpikes`) + `Atk[0x00]` | 3-row piercing ice spike wave + stun/freeze |
| `184` | `SkullMan` (スカルマン) | `S` | `Null` (`0`) | `150` | `2` | `164` | `18` | `0x1D:0` | `0x0809A15C` / `0x08099E90` | `Act[0x2F]` (`0x08067970` US / `0x080676F0` JP) | `Atk[0x30]` (`SkullHead`) + `Eff[0x00]` (`0x0F`) | Targets highest-HP enemy with flying skull |
| `185` | `SkullMn2` (スカルマンV2) | `S` | `Null` (`0`) | `180` | `3` | `165` | `19` | `0x1D:1` | `0x0809A15C` / `0x08099E90` | `Act[0x2F]` (`0x08067970` US / `0x080676F0` JP) | `Atk[0x30]` (`SkullHead`) + `Eff[0x00]` (`0x0F`) | Targets highest-HP enemy with flying skull |
| `186` | `SkullMn3` (スカルマンV3) | `S` | `Null` (`0`) | `210` | `4` | `166` | `20` | `0x1D:2` | `0x0809A15C` / `0x08099E90` | `Act[0x2F]` (`0x08067970` US / `0x080676F0` JP) | `Atk[0x30]` (`SkullHead`) + `Eff[0x00]` (`0x0F`) | Targets highest-HP enemy with flying skull |
| `187` | `ColorMan` (カラードマン) | `C` | `Null` (`0`) | `90` | `2` | `149` | `24` | `0x23:0` | `0x0809A79C` / `0x0809A4C0` | `Act[0x3A]` (`ColorMan`) + `Act[0x3B]` (`ColorBall`) | `Atk[0x10]` (`ColorBallShot`) + `Eff[0x05]` + `Eff[0x00]` | Bottom Aqua (`+121`f) & top Fire (`+1`f) rolling balls |
| `188` | `ColorMn2` (カラードマンV2) | `C` | `Null` (`0`) | `110` | `3` | `150` | `25` | `0x23:1` | `0x0809A79C` / `0x0809A4C0` | `Act[0x3A]` (`ColorMan`) + `Act[0x3B]` (`ColorBall`) | `Atk[0x10]` (`ColorBallShot`) + `Eff[0x05]` + `Eff[0x00]` | Bottom Aqua (`+121`f) & top Fire (`+1`f) rolling balls |
| `189` | `ColorMn3` (カラードマンV3) | `C` | `Null` (`0`) | `130` | `4` | `151` | `26` | `0x23:2` | `0x0809A79C` / `0x0809A4C0` | `Act[0x3A]` (`ColorMan`) + `Act[0x3B]` (`ColorBall`) | `Atk[0x10]` (`ColorBallShot`) + `Eff[0x05]` + `Eff[0x00]` | Bottom Aqua (`+121`f) & top Fire (`+1`f) rolling balls |
| `190` | `BombMan` (ボンバーマン) | `B` | `Fire` (`2`) | `120` | `2` | `155` | `45` | `0x2D:0` | `0x0809B4B8` / `0x0809B1BC` | `Act[0x4B]` (`0x0806DE2C` US / `0x0806DBA8` JP) | `Atk[0x57]` (`Bomb`) + `Eff[0x4A]` (`BombBlast`) + `Atk[0x18]` | Lob `3` cols ahead; `60`f fuse -> `+`-cross Fire blast |
| `191` | `BombMan2` (ボンバーマンV2) | `B` | `Fire` (`2`) | `140` | `3` | `156` | `46` | `0x2D:1` | `0x0809B4B8` / `0x0809B1BC` | `Act[0x4B]` (`0x0806DE2C` US / `0x0806DBA8` JP) | `Atk[0x57]` (`Bomb`) + `Eff[0x4A]` (`BombBlast`) + `Atk[0x18]` | Lob `3` cols ahead; `60`f fuse -> `+`-cross Fire blast |
| `192` | `BombMan3` (ボンバーマンV3) | `B` | `Fire` (`2`) | `160` | `4` | `157` | `47` | `0x2D:2` | `0x0809B4B8` / `0x0809B1BC` | `Act[0x4B]` (`0x0806DE2C` US / `0x0806DBA8` JP) | `Atk[0x57]` (`Bomb`) + `Eff[0x4A]` (`BombBlast`) + `Atk[0x18]` | Lob `3` cols ahead; `60`f fuse -> `+`-cross Fire blast |
| `193` | `SharkMan` (シャークマン) | `S` | `Aqua` (`3`) | `90` | `2` | `167` | `30` | `0x25:0` | `0x0809AA34` / `0x0809A748` | `Act[0x3D]` (`0x0806A324` US / `0x0806A0A0` JP) | `Eff[0x00]` (`0x26` splash) + `Atk[0x19]` | Up to `3` Aqua fins dash at `[5, 7, 9]` px/f |
| `194` | `SharkMn2` (シャークマンV2) | `S` | `Aqua` (`3`) | `110` | `3` | `168` | `31` | `0x25:1` | `0x0809AA34` / `0x0809A748` | `Act[0x3D]` (`0x0806A324` US / `0x0806A0A0` JP) | `Eff[0x00]` (`0x26` splash) + `Atk[0x19]` | Up to `3` Aqua fins dash at `[5, 7, 9]` px/f |
| `195` | `SharkMn3` (シャークマンV3) | `S` | `Aqua` (`3`) | `130` | `4` | `169` | `32` | `0x25:2` | `0x0809AA34` / `0x0809A748` | `Act[0x3D]` (`0x0806A324` US / `0x0806A0A0` JP) | `Eff[0x00]` (`0x26` splash) + `Atk[0x19]` | Up to `3` Aqua fins dash at `[5, 7, 9]` px/f |
| `196` | `ElecMan` (エレキマン) | `E` | `Elec` (`1`) | `90` | `2` | `152` | `33` | `0x26:0` | `0x0809ABCC` / `0x0809A8D8` | `Act[0x3E]` (`0x0806A608` US / `0x0806A384` JP) | `Atk[0x32]` (`ElecBolt`), `0x08075248` | Strikes all active enemies directly |
| `197` | `ElecMan2` (エレキマンV2) | `E` | `Elec` (`1`) | `120` | `3` | `153` | `34` | `0x26:1` | `0x0809ABCC` / `0x0809A8D8` | `Act[0x3E]` (`0x0806A608` US / `0x0806A384` JP) | `Atk[0x32]` (`ElecBolt`), `0x08075248` | Strikes all active enemies directly |
| `198` | `ElecMan3` (エレキマンV3) | `E` | `Elec` (`1`) | `150` | `4` | `154` | `35` | `0x26:2` | `0x0809ABCC` / `0x0809A8D8` | `Act[0x3E]` (`0x0806A608` US / `0x0806A384` JP) | `Atk[0x32]` (`ElecBolt`), `0x08075248` | Strikes all active enemies directly |
| `199` | `Bass` (フォルテ) | `F` | `Null` (`0`) | `200` | `4` | `176` | `48` | `0x2E:0` | `0x0809B5D8` / `0x0809B2DC` | `Act[0x4C]` (`0x0806DFE0` US / `0x0806DD5C` JP) | `Atk[0x58]` (`BassShot`) + `Eff[0x46]` (`BassAura`) + `Atk[0x18]` | 15-wave buster barrage; marked tiles hit once for `200` |

---

### 3. Per-Navi Disassembly & Combat Breakdown (`17` Navis)

#### 1. WoodMan (`169..171` — `dim[0x01]`, `WoodMan` / `WoodMan2` / `WoodMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Target / Scaling |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `WoodMan` | `169` | `W` | `Wood` (`4`) | `60` | `0x08098454` / `0x080981B0` | `0` (`dim_sub=0`) | 60 dmg per `WoodTowr` column sweep hit |
| `WoodMan2` | `170` | `W` | `Wood` (`4`) | `80` | `0x08098454` / `0x080981B0` | `1` (`dim_sub=1`) | 80 dmg per `WoodTowr` column sweep hit |
| `WoodMan3` | `171` | `W` | `Wood` (`4`) | `100` | `0x08098454` / `0x080981B0` | `2` (`dim_sub=2`) | 100 dmg per `WoodTowr` column sweep hit |

- **Dispatch**: `fam16_subtable[0..2] = (0x01, 0..2)` -> `Dim01_WoodMan` -> `Act_WoodMan_Spawn` (`0x080593A6` US / `0x0805914E` JP) -> Pool 1 `Act[0x01]` (`0x08058BF0` US / `0x08058998` JP; `variant=1` routes to `Act01_WoodManSummon` `0x080595D4` US / `0x0805937C` JP) -> `SpawnAtk02_WoodTowr` (`0x0806FA38` US / `0x0806F7B4` JP -> `Atk[0x02]` `0x0806F7F8` US / `0x0806F574` JP).
- **Sprites & Flip**: `Sprite[2]` (`Act01_WoodManSummon`) flipped via `(side ^ 1)`; `WoodTowr` (`Atk[0x02]`) uses `Sprite[113]` (`anim[0]` `2`f summon / `anim[1]` `11`f strike, no flip change).
- **SFX**: No `SFX 0xDE` warp-in chime on summon; `SFX 0x7E` (`126`) on initial drop landing and mid-action stomp (`BattleShakeScreen(2, 30)` both times); `SFX 0x9C` (`156`) per spawned `WoodTowr`; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f screen darken fade (`ScreenFadeCmd(6, 4)`).
  2. Drop-in: spawns at MegaMan's `(col, row)`, `z = 120` px, falls with `vz -= 0xC800`/f -> lands on tick `19` -> `anim[3]` (`30`f hold, `17`f anim) -> `anim[0]` (`48`f idle) -> `anim[1]` (`16`f windup) -> `anim[2]` jump (`vz = +0x100000`, `vz -= 0xC800`/f -> lands on tick `42`) -> `anim[8]` (`5`f crouch) -> `anim[9]`.
  3. Column sweep: sweeps columns `1 -> 6` (when `(side ^ field) == 0`) or `6 -> 1` (when `1`), spawning `Atk[0x02]` (`variant = 1`) on every row `1..3` whose `gPanelGrid` owner != caster (`0x0805982C`) every `15` frames (`75`f across all 6 columns), then holds `70`f -> `anim[1]` (`16`f) -> `anim[2]` exit jump (`vz = +0x100000`, clears `z=124.8` px at tick `10` until offscreen) -> sets `gDimController[+0x03] = 1`.
  4. Dim exit: `30`f hold -> `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` -> `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
  5. `Atk[0x02]` (`variant = 1`): `SpawnAtk02_WoodTowr` (`0x0806FA4E`) sets `atk[+0x00] = 0x0D` and omits a persistent hurtbox; it runs `anim[1]` (`11`f) with `30`f lifetime, and on cleanup (`0x0806F9FE`) spawns 1× `Atk[0x18]` (`1`f) if `panel_flags & [0x00100000, 0x00080000][side]` (`0x0806FA80`).
- **Hitbox & Combat Rules**: `Wood` element (`4`, passed explicitly via `mov r6, #4` at `0x0806FA16` to `SpawnAtk18_BurstHit`), `col_flags = [0x48, 0x88]` (`0x0806F968`), hitting both opposing entities and `0x08` obstacles. Column sweep skips caster-owned panels (`0x0805982C`) and broken panels (`Atk[0x02]` tests `panel_flags & 1` at `0x0806F8D0`).

#### 2. FireMan (`172..174` — `dim[0x05]`, `FireMan` / `FireMan2` / `FireMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Scaling / Notes |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `FireMan` | `172` | `F` | `Fire` (`2`) | `100` | `0x0809886C` / `0x080985C8` | `3` (`dim_sub=0`) | `100` Fire beam damage across row |
| `FireMan2` | `173` | `F` | `Fire` (`2`) | `120` | `0x0809886C` / `0x080985C8` | `4` (`dim_sub=1`) | `120` Fire beam damage across row |
| `FireMan3` | `174` | `F` | `Fire` (`2`) | `150` | `0x0809886C` / `0x080985C8` | `5` (`dim_sub=2`) | `150` Fire beam damage across row |

- **Dispatch**: `fam16_subtable[3..5] = (0x05, 0..2)` -> `Dim05_FireMan` -> `Act_FireMan_Spawn` (`0x0805FB7C` US / `0x0805F924` JP) -> Pool 1 `Act[0x16]` (`0x0805F998` US / `0x0805F740` JP) -> `SpawnAtk11_FireBeam` (`0x08071170` US / `0x08070ED4` JP -> `Atk[0x11]` `0x08070FBC` US / `0x08070D20` JP).
- **Sprites & Flip**: `Sprite[17]` (`Act[0x16]`, flipped via `side ^ 1`); `Sprite[119]` (`FireBeam` `Atk[0x11]`, flipped via `(side ^ 1)` at `0x08071010`, `z = 30` px).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0x82` (`130`) every `15` frames during the `120`-frame stream (`9` plays at countdowns `120, 105, ..., 0`); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken wait -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`10`f) -> `anim[0]` (`45`f) -> `anim[7]` (`30`f) -> `anim[8]` spawns `Atk[0x11]` (`r4=0`, `dmg=gDimController[+0xC]=100/120/150`) at `self.(col, row)` and holds `120`f; at `0`, sets `Atk11[+0x06] = 1` to halt chaining and switches to `anim[10]` (`12`f) -> `anim[1]` (`60`f) -> signals `gDimController[+0x03] = 1`.
  3. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
  4. Beam propagation (`Atk[0x11]`): each segment steps `col += Battle_DirSign` (`0x0807101A`) on spawn; `anim[0]` (`3`f total) triggers next `Atk[0x11]` segment at `1` column per `3` frames until OOB; segment extinguishes (`anim[2]`, `3`f) once parent sets `[+0x06] = 1`.
- **Hitbox & Combat Rules**: `Fire` element (`2`); on initial spawn onto a tile (`0x0807108E`), checks `panel_flags & 0x00180000` (any actor/obstacle present) and calls `Battle_SpawnPanelDmg` (`r4 = 0x00010001`: `col_attr = 1` -> `[0x40, 0x80]`, `check_mask = 0`, `frames = 1`, `hit_vfx = 0x01` overridden to Fire spark `27` via `elem = 2`). Hits enemy targets once per tile entry (`0x40`/`0x80` does **not** pierce `0x08` obstacles directly unless obstacle flags match `[0x40, 0x80]`).

#### 3. NumbrMan (`175..177` — `dim[0x06]`, `NumbrMan` / `NumbrMn2` / `NumbrMn3`)

| Version | ID | Code | Elem | Atk (`ChipData`) | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Die Formula (`mult * (roll + 1)`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `NumbrMan` | `175` | `N` | `Null` (`0`) | `0` | `0x08098990` / `0x080986E4` | `6` (`dim_sub=0`) | `10 * die_face` (`10..60`, avg `40.6`) |
| `NumbrMn2` | `176` | `N` | `Null` (`0`) | `0` | `0x08098990` / `0x080986E4` | `7` (`dim_sub=1`) | `20 * die_face` (`20..120`, avg `81.25`) |
| `NumbrMn3` | `177` | `N` | `Null` (`0`) | `0` | `0x08098990` / `0x080986E4` | `8` (`dim_sub=2`) | `30 * die_face` (`30..180`, avg `121.875`) |

- **Dispatch**: `fam16_subtable[6..8] = (0x06, 0..2)` -> `Dim06_NumbrMan` -> `Act_NumbrMan_Spawn` (`0x0805FD78` US / `0x0805FB20` JP) -> Pool 1 `Act[0x17]` (`0x0805FB98` US / `0x0805F940` JP) -> `SpawnAtk00_LinkedVFX` + `SpawnAtk28_NumbrDie` (`0x08073E78` US / `0x08073BD4` JP -> `Atk[0x28]` `0x08073CE8` US / `0x08073A44` JP) -> `SpawnEff11_DieBombWave` (`0x0807DE5E` US / `0x0807DBBA` JP -> `Eff[0x11]` `0x0807DCE4` US / `0x0807DA40` JP).
- **Sprites & Flip**: `Sprite[36]` (`Act[0x17]`, flipped via `side ^ 1`); linked `Atk[0x00]` uses `Sprite[130]` (`obj+0x06 = 0x82`, `pal = 2`); `Atk[0x28]` uses `Sprite[133]` (`anim[0]` `30`f windup, `anim[7]` `8`f loop spin, `anim[roll+1]` `1`f face, `anim[8]` `12`f post-flash); `Eff[0x11]` uses `Sprite[206]` (`anim[0]` `17`f explosion).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0x8F` (`143`) on `Atk[0x00]` windup; `SFX 0x76` (`118`) per `Eff[0x11]` cross explosion step; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Die-Roll Formula**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`9`f) -> `anim[0]` (`45`f) -> `anim[3]` (`57`f, spawns linked `Atk[0x00]` + `SFX 0x8F`) -> at anim flag `0x81`, [`PickFrontEnemyTile`](notes/navi-attacks.md#numbrman-and-timebom) (`0x08001454`) picks a row in the first solid opposing column (if `target_col != 0`, spawns `Atk[0x28]` with `dmg_mult = NumbrMan_DiceMultTable[sub] = [10, 20, 30]` from `0x08098A74` US / `0x080987C8` JP) -> holds `anim[0]` for **`255`f** (`[+0x1C] = 255` covering die bounce, banner, and blast) -> `anim[1]` (`60`f) -> signals `[+0x03] = 1`.
  3. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
  4. `Atk[0x28]` die roll & bounce: spawns at `(target_x, target_y, z=64)`; waits `anim[0]` (`30`f) -> rolls `GetRNG() & 0xF` into **`NumbrDie_RollTable` (`0x08073CD8` US / `0x08073A34` JP) = `[5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 2, 1, 1, 0]`** (biased upward: `6`: 2/16, `5`: 4/16, `4`: 4/16, `3`: 3/16, `2`: 2/16, `1`: 1/16 -> `EV = 4.0625`).
  5. Falls with `vz -= 0x2800`/f bouncing `3` times (`vz = -vz >> 1` at `z <= 0`), switches to `anim[roll + 1]`, displays `Banner_DieBombDraw` (`6 + side, mult, roll + 1`), stores `dmg = mult * (roll + 1)`, holds banner `90`f, blinks `anim[8]` for `3` loops (`3 × 12 = 36`f), then spawns **`3` chains** of `Eff[0x11]` (`r2 = 1, 2, 3`, `r4 = 0`, stepping one column forward on each animation end, stopping on OOB).
- **Hitbox & Combat Rules**: `Null` element (`0`). Because `Atk[0x28]` passes `r4 = 0` (`variant = 0`) to `Eff[0x11]`, each `Eff[0x11]` tile checks `panel_flags & [0x00100000, 0x00080000][side]` (`0x0807DDE0`) and spawns `Battle_SpawnPanelDmg(r4 = 0x00010019)`: `col_attr = 1` (`[0x40, 0x80]`), `hit_vfx = 0x19` (`25`), `1`f duration. Does **not** break obstacles (`0x08` absent) or crack panels.

#### 4. GutsMan (`163..165` — `dim[0x07]`, `GutsMan` / `GutsMan2` / `GutsMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Area / Damage |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `GutsMan` | `163` | `G` | `Null` (`0`) | `40` | `0x08098AC0` / `0x0809880C` | `9` (`dim_sub=0`) | `Panel_CrackArea` + 3-row `40` Null waves |
| `GutsMan2` | `164` | `G` | `Null` (`0`) | `70` | `0x08098AC0` / `0x0809880C` | `10` (`dim_sub=1`) | `Panel_CrackArea` + 3-row `70` Null waves |
| `GutsMan3` | `165` | `G` | `Null` (`0`) | `100` | `0x08098AC0` / `0x0809880C` | `11` (`dim_sub=2`) | `Panel_CrackArea` + 3-row `100` Null waves |

- **Dispatch**: `fam16_subtable[9..11] = (0x07, 0..2)` -> `Dim07_GutsMan` -> `Act_GutsMan_Spawn` (`0x080605B0` US / `0x08060358` JP) -> Pool 1 `Act[0x19]` (`0x080603B4` US / `0x0806015C` JP) -> `SpawnAtk0E_GutsWave` (`0x08070A16` US / `0x0807077E` JP -> `Atk[0x0E]` `0x08070800` US / `0x08070568` JP).
- **Sprites & Flip**: `Sprite[34]` (`Act[0x19]`, flipped via `side ^ 1`); `Sprite[115]` (`GutsWave` `Atk[0x0E]`, flipped via `(side ^ 1)`, `anim[0]` `32`f total).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0x7E` (`126`) on ground smash (`BattleShakeScreen(2, 100)`); `SFX 0x7A` (`122`) per `GutsWave` column advance; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings**:
  1. After the banner and darkening, `Dim07` calls `Panel_FindRowFront` at `0x08098B8A` / `0x080988D6`. It passes MegaMan's **row** in r4. The four bytes at `0x08098BB4` / `0x08098900` are required masks [1, 3] followed by exclusion masks [2, 0]. The helper scans from the far edge toward the caller (6 to 1 for the left side, 1 to 6 for the right) for a solid panel owned by the caller. GutsMan appears on that panel, normally column 3 or 4. Steal can change the result independently on each row.
  2. After warp-in (8f) and idle (45f), the slam (49f) checks animation flags `& 0x81`. At `0x080604D2` / `0x0806027A`, it tests **one panel ahead of GutsMan** on the same row. A hole or field edge skips the entire impact and sets a 60f hold. Otherwise it shakes the screen, calls `Panel_CrackArea`, plays SFX `0x7E`, spawns three sub-0 waves on that next column, and sets a 120f hold.
  3. `Panel_CrackArea` (`0x08001570` / `0x08001560`) scans all 18 panels at impact. Masks [3, 1, 0, 2] select solid enemy-owned panels, including those behind holes. `PanelCrackOrBreak` sets the crack bit on intact tiles and clears solidity on previously cracked tiles unless `flags & 0x02000C30` protects them. An occupied cracked tile survives.
  4. The three `Atk0E` waves deal one frame of panel damage (`ColAttr[1]`) on enemy presence (masks `0x00100000` / `0x00080000`). They advance every 15f. **Sub 0 crosses holes** after the initial slam check. It bypasses both floor tests at `0x08070842`, `0x08070972` / `0x080705AA`, `0x080706DA`. The field bounds still apply. All variants retire on the same sprite cue.
  5. After the swing ends, anim 4 (9f) precedes the selected hold, then anim 1 (6f), a 60f wait and MegaMan's return (SFX `0x92`).

#### 5. IceMan (`181..183` — `dim[0x10]`, `IceMan` / `IceMan2` / `IceMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Effects |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `IceMan` | `181` | `I` | `Aqua` (`3`) | `60` | `0x08099258` / `0x08098F94` | `12` (`dim_sub=0`) | 3-row `60` Aqua spikes + Stun (`0x200000`) |
| `IceMan2` | `182` | `I` | `Aqua` (`3`) | `80` | `0x08099258` / `0x08098F94` | `13` (`dim_sub=1`) | 3-row `80` Aqua spikes + Stun (`0x200000`) |
| `IceMan3` | `183` | `I` | `Aqua` (`3`) | `100` | `0x08099258` / `0x08098F94` | `14` (`dim_sub=2`) | 3-row `100` Aqua spikes + Stun (`0x200000`) |

- **Dispatch**: `fam16_subtable[12..14] = (0x10, 0..2)` -> `Dim10_IceMan` -> `Act_IceMan_Spawn` (`0x08061C54` US / `0x080619FC` JP) -> Pool 1 `Act[0x1D]` (`0x08061A64` US / `0x0806180C` JP) -> `SpawnAtk00_LinkedVFX` + `SpawnAtk2B_IceSpikes` (`0x0807434A` US / `0x080740A6` JP -> `Atk[0x2B]` `0x08074200` US / `0x08073F5C` JP).
- **Sprites & Flip**: `Sprite[42]` (`Act[0x1D]`, flipped `side ^ 1`); linked `Atk[0x00]` uses `Sprite[137]` (`obj+0x06 = 0x89`, `pal = 4`); `Sprite[157]` (`IceSpikes` `Atk[0x2B]`, `anim[1]` `30`f).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0x9C` (`156`) per `IceSpikes` column spawn (when not ally-blocked); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`6`f) -> `anim[0]` (`45`f) -> `anim[3]` (`7`f) -> on anim end switches to `anim[4]`, holds `120`f while spawning `Atk[0x00]` + **3** `Atk[0x2B]` controllers (`row = 1, 2, 3`, `col = self.col`, `elem = 3`) -> `anim[5]` (`4`f) + clears linked `Atk[0x00]` (`0x08001786`) -> `60`f -> `anim[1]` (`6`f) + `60`f -> `[+0x03] = 1`.
  3. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
  4. Spike march (`Atk[0x2B]`): advances `1` column (`col += Battle_DirSign`) every `anim[1]` completion (`30`f per column!) until OOB (`col < 1` or `col > 6`), notifying parent `[+0x07] = 1` on completion.
- **Hitbox & Combat Rules**: `Aqua` element (`3`). At each column, `Atk[0x2B]` requires the tile to be **solid** (`& 1`) AND **unoccupied by ally / valid enemy target** (`(panel_flags & [0x00100020, 0x00080010][side]) == [0x00100020, 0x00080010]` — note `0x20/0x10` requires panel owner = enemy `[0x10/0x20]` & `0x00100000/0x00080000` enemy actor/entity present; if an enemy/entity is on an enemy panel, spawns `Battle_SpawnPanelDmg` `r4 = 0x02160019` (`col_attr = 0x16` = `[0x00200040, 0x00200080]`, `check_mask = 2`, `hit_vfx = 0x19` -> Aqua spark `28`)). Bit **`0x00200000`** inflicts Freeze/Stun (`hit_state`, verified in `Act00` line 580). Note: skips invisible/hidden frame if `!solid` (`0x080742F8`), continuing forward on the next `30`f cycle!

#### 6. StoneMan (`178..180` — `dim[0x11]`, `StoneMan` / `StoneMn2` / `StoneMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Jumps x Rocks/Jump (Max Hits) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `StoneMan` | `178` | `S` | `Null` (`0`) | `100` | `0x08099388` / `0x080990BC` | `15` (`dim_sub=0`) | `3` jumps x `3` rocks = `9` boulders (`100 * tile_hits`) |
| `StoneMn2` | `179` | `S` | `Null` (`0`) | `100` | `0x08099388` / `0x080990BC` | `16` (`dim_sub=1`) | `3` jumps x `4` rocks = `12` boulders (`100 * tile_hits`) |
| `StoneMn3` | `180` | `S` | `Null` (`0`) | `100` | `0x08099388` / `0x080990BC` | `17` (`dim_sub=2`) | `3` jumps x `5` rocks = `15` boulders (`100 * tile_hits`) |

- **Dispatch**: `fam16_subtable[15..17] = (0x11, 0..2)` -> `Dim11_StoneMan` -> `Act_StoneMan_Spawn` (`0x08061E84` US / `0x08061C2C` JP) -> Pool 1 `Act[0x1E]` (`0x08061C70` US / `0x08061A18` JP) -> `SpawnAtk26_StoneRock` (`0x08073A1C` US / `0x08073778` JP -> `Atk[0x26]` `0x080738F4` US / `0x08073650` JP) + `StoneMan_ApplyHits` (`0x08061E9C` US / `0x08061C44` JP -> `SpawnAtk18_BurstHit`).
- **Sprites & Flip**: `Sprite[58]` (`Act[0x1E]`, flipped `side ^ 1`); `Sprite[138]` (`StoneRock` `Atk[0x26]`, `anim[0]` falling rock -> spawns `4` `Eff[0x13]` `Sprite[138]` rock-shatter debris pieces on impact).
- **SFX**: `SFX 0xDE` (`222`) on spawn (`0x0809944A` US / `0x0809917E` JP); `SFX 0x7E` (`126`) on each of the `3` quake landings (`BattleShakeScreen(2, 30)`); `SFX 0x95` (`149`) when each boulder hits `z <= 18` px; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Multi-Hit Scaling**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Actor timeline ([`obj[+0x1E] = 4` with pre-decrement, three cycles](notes/navi-attacks.md#stoneman)): each cycle runs `anim[0]` (`30`f) -> `anim[1]` (`60`f) -> `anim[3]` (`10`f) -> quake (`BattleShakeScreen(2, 30)`, `SFX 0x7E`, `60`f hold). After the `60`f post-stomp hold (`0x08061DC2..0x08061DDE`), calls `0x08000EE8` using `StoneMan_EnemyMask` (`0x08061E48` US / `0x08061BF0` JP = `{3, 0x0800, 1, 0x0802}` -> collects solid enemy-owned panels `(flags & req) == req` without bit `0x0800`), shuffles via `BattleShuffleDeck_Loop` (`20` swaps), picks up to `min(count, 3 + dim_sub)` (`3 / 4 / 5` tiles), spawns `Atk[0x26]` (`r4 = 1`, `z = 80` -> falls `vz -= 0x2400`/f reaching `z <= 18` px on tick `30` -> shatter), and increments `StoneMan[+0x60 + (row-1)*8 + col]`.
  3. Damage resolution: after all `3` cycles finish (`0x08061E68`), `StoneMan_ApplyHits` (`0x08061E9C`) scans all `6×3` panels; any tile with `panel_flags & [0x100000, 0x080000][side]` AND `hit_count > 0` receives **`1` `Atk[0x18]` hit for `dmg = 100 * hit_count`** (`r4 = [0x48, 0x88]`, `1`f, `Null`), then holds `60`f -> signals `[+0x03] = 1`. Notice **`r4 = 1`** suppresses `Atk[0x26]`'s normal `30`-dmg `Atk[0x18]` burst so all damage lands in one scaled burst at the end!
  4. Dim exit: `30`f hold -> `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` -> `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP, called in both `AREE` and `AREJ`) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_flags = [0x48, 0x88]` (hits enemies & obstacles, single summed hit per occupied tile -> bypasses multi-hit mercy-frame loss!). Rocks can land on empty/enemy solid panels (never broken tiles or obstacle tiles).

#### 7. SkullMan (`184..186` — `dim[0x1D]`, `SkullMan` / `SkullMn2` / `SkullMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Target Rule |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `SkullMan` | `184` | `S` | `Null` (`0`) | `150` | `0x0809A15C` / `0x08099E90` | `18` (`dim_sub=0`) | Highest-HP enemy (`150` Null) |
| `SkullMn2` | `185` | `S` | `Null` (`0`) | `180` | `0x0809A15C` / `0x08099E90` | `19` (`dim_sub=1`) | Highest-HP enemy (`180` Null) |
| `SkullMn3` | `186` | `S` | `Null` (`0`) | `210` | `0x0809A15C` / `0x08099E90` | `20` (`dim_sub=2`) | Highest-HP enemy (`210` Null) |

- **Dispatch**: `fam16_subtable[18..20] = (0x1D, 0..2)` -> `Dim1D_SkullMan` -> `Act_SkullMan_Spawn` (`0x08067B8E` US / `0x0806790E` JP) -> Pool 1 `Act[0x2F]` (`0x08067970` US / `0x080676F0` JP) -> `SpawnAtk30_SkullHead` (`0x08074F92` US / `0x08074CEE` JP -> `Atk[0x30]` `0x08074D44` US / `0x08074AA0` JP).
- **Sprites & Flip**: `Sprite[70]` (`Act[0x2F]`, flipped `side ^ 1`); `Sprite[162]` (`SkullHead` `Atk[0x30]`, flipped `side ^ 1`, `anim[0]` `2`f, `anim[1]` `1`f, `anim[2]` `5`f); impact spawns `Eff[0x00]` var `0x0F` (`Sprite[231]`, `anim[0]`, `z + 16`).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0x81` (`129`) when `SkullHead` launches (`0x08074D68`); `SFX 0x7E` (`126`) on `SkullHead` slam (`BattleShakeScreen(2, 30)`); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Targeting**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`7`f) -> `anim[0]` (`45`f) -> `anim[7]` (`5`f) -> `anim[8]` (`8`f) + `SkullMan_PickTarget` (`0x08067B16` US / `0x08067896` JP: in PvE scans enemy slots `[gBattleState+0x54..0x60]` for **highest current HP** `[+0x20]`, else fallback RNG col/row; in PvP targets enemy MegaMan, or if dead/absent next row `(row % 3) + 1` & RNG col `2..5`) -> spawns `Atk[0x30]` (`r4 = 0x80 + sub | (tx<<16) | (ty<<24)`, so `[+0x04] = 0x80 + sub`, `[+0x06] = tx`, `[+0x07] = ty`, `dmg = 150/180/210`) and waits until `SkullMan[+0x60] == 0` -> `anim[9]` (`5`f) -> `100`f -> `anim[1]` (`3`f) -> `60`f -> `[+0x03] = 1`.
  3. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
  4. `Atk[0x30]` (`r4 & 0x80` Navi-summon branch!): `0x08074DC6` (`lsr r0, #8 -> C = 1`) **skips** `CollisionAlloc` (boss skull's floating hurtbox) AND skips warning `Atk[0x19]` flashes! Ascends from `z = 50` at `+10` px/f to `z = 256` (`21` frames), snaps `(x, y)` to `(tx, ty)`, hovers **`48` (`0x30`) frames** (boss uses `96`f), drops at `-10` px/f to `z <= 0` (`26` frames), then on impact (`0x08074F2A`) triggers `BattleShakeScreen(2, 30)`, `SFX 0x7E`, spawns **`Battle_SpawnPanelDmg(r4 = 0x00010000)`** + `Eff[0x00]` var `0x0F`, and lingers `anim[2]` for `60`f before freeing.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_attr = 0x01` (`[0x40, 0x80]`, `1`f, `hit_vfx = 0` suppressed because `Eff[0x00]` var `0x0F` plays instead). Does **not** break obstacles (`0x08` absent) and hits only the resolved target tile `(tx, ty)` once at drop impact.

#### 8. Roll (`160..162` — `dim[0x1E]`, `Roll` / `Roll2` / `Roll3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Attack / Heal Scaling |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `Roll` | `160` | `R` | `Null` (`0`) | `60` | `0x0809A28C` / `0x08099FB8` | `21` (`dim_sub=0`) | `60` Null melee hit; heals `30` HP |
| `Roll2` | `161` | `R` | `Null` (`0`) | `80` | `0x0809A28C` / `0x08099FB8` | `22` (`dim_sub=1`) | `80` Null melee hit; heals `50` HP |
| `Roll3` | `162` | `R` | `Null` (`0`) | `100` | `0x0809A28C` / `0x08099FB8` | `23` (`dim_sub=2`) | `100` Null melee hit; heals `80` HP |

- **Dispatch**: `fam16_subtable[21..23] = (0x1E, 0..2)` -> `Dim1E_Roll` -> `Act_Roll_Spawn` (`0x08067F36` US / `0x08067CB2` JP) -> Pool 1 `Act[0x30]` (`0x08067BAC` US / `0x0806792C` JP) -> `SpawnEff32_RollHeart` (`0x08080106` US / `0x0807FE62` JP -> `Eff[0x32]` `0x08080094` US / `0x0807FDF0` JP).
- **Sprites & Flip**: `Sprite[99]` (`Act[0x30]`, flipped `side ^ 1`); teleport dust `Eff[0x00]` vars `0x0F` / `0x10` (`Sprite[231]`, `anim[0]`/`anim[1]`); slap spark `Eff[0x00]` var `0x19` (`Sprite[248]`, `anim[0]`); `Eff[0x32]` (`Sprite[199]` `anim[0]` rising/falling heart, `z = 144 -> 0` at `4` px/f); heal chime `Eff[0x00]` var `0x0E` (`Sprite[230]`, `anim[0]`).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0xA8` (`168`) on warp step; `SFX 0x6F` (`111`) on each visual slap (`12` total across `8..96`f); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`; `SFX 0x72` (`114`) when HP heal applies.
- **Exact Frame Timings & Multi-Slap vs Damage**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Approach & attack (`Act[0x30]`): `anim[2]` (`3`f) -> `anim[0]` (`40`f) -> `Roll_FindFrontTarget` (`0x08067F16`, wraps `Panel_GetEnemyFront`, picks `target_col - dir, target_row`) -> warps in 1-col steps via `Eff[0x00]` vars `0x0F`/`0x10` + `SFX 0xA8` (`anim[5]`/`anim[4]`).
  3. Slap barrage (`anim[3]`, `100`f total): every `8` frames (`8, 16, ..., 96` -> `12` ticks), if an enemy occupies `(self.col + dir, self.row)`, spawns visual hit-spark `Eff[0x00]` var `0x19` + `SFX 0x6F`. On the **`100`th frame**, deals **`1` single hit** via `Battle_SpawnPanelDmg` (`dmg = 60/80/100`, `r4 = 0x00010000`, `frames = 1`).
  4. Return & post-restore heal: `anim[6]` (`3`f -> holds `40`f) -> `anim[1]` -> `20`f despawn -> `gDimController[+0x03] = 1` -> **`Dim_RestoreMegaMan` + `SFX 0x92` BEFORE heal!** -> `15`f wait -> spawns `Eff[0x32]` above MegaMan (`z = 144` px, falls `4` px/f -> `36` frames) -> `HealActorHP(mm, Roll_HealTable[sub])` (`Roll_HealTable = [30, 50, 80]` at `0x0809A430` US / `0x0809A15C` JP) + `SFX 0x72` + `Eff[0x00]` var `0x0E` -> `60`f hold -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_attr = 0x01` (`[0x40, 0x80]`, `1`f, `hit_vfx = 0`). Single hit at frame `100` on panel `(self.col + dir, self.row)` (does **not** pierce `0x08` obstacles). Healing still occurs even if Roll found no enemy target in front (`Roll_FindFrontTarget` fallback keeps Roll safe and exits).

#### 9. ColorMan (`187..189` — `dim[0x23]`, `ColorMan` / `ColorMn2` / `ColorMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Scaling / Notes |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `ColorMan` | `187` | `C` | `Null` (`0`) | `90` | `0x0809A79C` / `0x0809A4C0` | `24` (`dim_sub=0`) | `90` Aqua (bottom ball) & `90` Fire (top ball) |
| `ColorMn2` | `188` | `C` | `Null` (`0`) | `110` | `0x0809A79C` / `0x0809A4C0` | `25` (`dim_sub=1`) | `110` Aqua (bottom ball) & `110` Fire (top ball) |
| `ColorMn3` | `189` | `C` | `Null` (`0`) | `130` | `0x0809A79C` / `0x0809A4C0` | `26` (`dim_sub=2`) | `130` Aqua (bottom ball) & `130` Fire (top ball) |

- **Dispatch**: `fam16_subtable[24..26] = (0x23, 0..2)` -> `Dim23_ColorMan` -> spawns `Act[0x3A]` (`Act_ColorMan_Spawn` `0x08069D4E` US / `0x08069ACA` JP -> `0x08069BC8` US / `0x08069944` JP) AND 2× `Act[0x3B]` (`Act_ColorBall_Spawn` `0x08069F56` US / `0x08069CD2` JP -> `0x08069D6C` US / `0x08069AE8` JP) -> `SpawnAtk10_ColorBallShot` (`0x08070F98` US / `0x08070CFA` JP -> `Atk[0x10]` `0x08070CF4` US / `0x08070A5C` JP).
- **Sprites & Flip**: `Sprite[71]` (`Act[0x3A]`, flipped `side ^ 1`); `Sprite[165]` (`Act[0x3B]` `ColorBall`, `anim[0]`); `Atk[0x10]` (`ColorBallShot_Table` `0x08070D9C` US / `0x08070B04` JP, stride 4): top Fire ball (`variant = 0x84`) uses **`Sprite[118]`** (`anim[0]` `3`f / `anim[1]` `6`f loop, `post_delay = 8`f), bottom Aqua ball (`variant = 0x85`) uses **`Sprite[123]`** (`anim[0]` `20`f / `anim[1]` `12`f loop, `post_delay = 8`f). Warp dust `Eff[0x00]` vars `0x10` / `0x0F`.
- **SFX**: `SFX 0xDE` (`222`) on spawn; top Fire `Atk[0x10]` plays `SFX 0x80` (`128`) per tile, bottom Aqua `Atk[0x10]` plays `SFX 0xB2` (`178`) per tile (`0x08070D9C[0]`, `0x08070E12`); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Twin-Ball Sequencing**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns ColorMan at `(edge_col = [1, 6][field^side], 2)`, ColorBall#0 (`r4=0` Aqua) at `(edge_col, 3)`, and ColorBall#1 (`r4=1` Fire) at `(edge_col, 1)`.
  2. `Act[0x3A]` (`ColorMan`): spawns `Eff[0x00]` var `0x10`, runs `anim[1]` (`30`f) -> `242` (`0xF2`)f idle -> `120`f -> `Eff[0x00]` var `0x0F` -> `1`f despawn (`+0x03 = 1`).
  3. `Act[0x3B]` (`ColorBall` `r4 = 0, 1`): spawns `Eff[0x00]` var `0x10`, `30`f -> waits **`ColorBall_PreDelays[r4]`** (`[121, 1]`f at `0x08069E9C` US / `0x08069C18` JP) -> top Fire ball fires after `1`f (`+31`f after spawn), bottom Aqua ball waits `121`f (`+151`f) -> each spawns `Atk[0x10]` with **`ColorBall_Params[r4]`** (`[3(Aqua), 0x85]`, `[2(Fire), 0x84]` at `0x08069EEC`) -> holds **`ColorBall_PostDelays[r4]`** (`[120, 240]`f at `0x08069EE8`) -> `120`f -> `Eff[0x00]` var `0x0F`. (Both total `121+120` vs `1+240` = `241`f!).
  4. `Atk[0x10]` (`variant & 0x80 != 0` Navi path): skips `CollisionAlloc`, initializes `anim[0]`, tracks nearest target's row if `[+0x68]` nonzero (ColorBalls pass `r2 = 0` so no vertical homing: straight row!), steps `col += dir` (`8`f pause from `ColorBallShot_Table[+1]` after `anim[0]` `0x80` completion -> `3 + 8 = 11`f/col for Fire, `20 + 8 = 28`f/col for Aqua).
  5. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: Top ball deals **`Fire` (`2`)** damage; bottom ball deals **`Aqua` (`3`)** damage (chip card element is `Null`, actual attacks carry `elem = 2 / 3`). Because ColorMan spawns `Atk[0x10]` with **bit 7 set** (`0x84` / `0x85`), the branch at `0x08070E86` US / `0x08070BEE` JP (`lsl r0, #25; bcc`) **bypasses** the standard-tower `GetPanelFlags(col, row) & 1` solid-panel check (`0x08070EC0` US / `0x08070C28` JP) and instead calls `IsObjInFieldBounds` (`0x08000E8C` US / `0x08000E7C` JP -> `1 <= col <= 6 && 1 <= row <= 3`). ColorMan's Fire and Aqua towers therefore **cross broken/hole panels all the way to the field edge** (unlike the standard `FireTowr`/`AquaTowr`/`WoodTowr` chips, which have bit 7 clear and stop on holes). If `panel_flags & 0x00180000` (`0x08070E9C` US / `0x08070C04` JP), spawns `Battle_SpawnPanelDmg` (`r4 = 0x02010019`: `col_attr = 0x01` `[0x40, 0x80]`, `check_mask = 2`, `hit_vfx = 0x19` -> Aqua spark `28` or Fire spark `27`, `1`f). `Dim23_ColorMan` also spawns ColorMan at `(edge_col, 2)` and both ColorBalls at `(edge_col, 1/3)` unconditionally without checking panel solidity.

#### 10. ProtoMan (`166..168` — `dim[0x24]`, `ProtoMan` / `ProtoMn2` / `ProtoMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Slash Range / Scaling |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `ProtoMan` | `166` | `B` | `Null` (`0`) | `140` | `0x0809A8FC` / `0x0809A618` | `27` (`dim_sub=0`) | `1×3` WideSword column (`140` Null) |
| `ProtoMn2` | `167` | `B` | `Null` (`0`) | `160` | `0x0809A8FC` / `0x0809A618` | `28` (`dim_sub=1`) | `1×3` WideSword column (`160` Null) |
| `ProtoMn3` | `168` | `B` | `Null` (`0`) | `180` | `0x0809A8FC` / `0x0809A618` | `29` (`dim_sub=2`) | `1×3` WideSword column (`180` Null) |

- **Dispatch**: `fam16_subtable[27..29] = (0x24, 0..2)` -> `Dim24_ProtoMan` -> `Act_ProtoMan_Spawn` (`0x0806A308` US / `0x0806A084` JP) -> Pool 1 `Act[0x3C]` (`0x08069F74` US / `0x08069CF0` JP) -> `SpawnEff07_ProtoSlash` (`0x0807BFA0` US / `0x0807BCFC` JP -> `Eff[0x07]` `0x0807BF00` US / `0x0807BC5C` JP).
- **Sprites & Flip**: `Sprite[72]` (`Act[0x3C]`, flipped `side ^ 1`); `Eff[0x07]` `variant = 1` (`0x0807BED8[1]` = `Sprite[121]`, `anim[0]`, `pal = 1`, `14`f duration, `15`f sprite anim); warp dust `Eff[0x00]` vars `0x0F` / `0x10`.
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0xA8` (`168`) on warp step; `SFX 0x75` (`117`) on sword slash; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Target Rule**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`3`f) -> `anim[0]` (`40`f) -> `ProtoMan_FindFrontTarget` (`0x0806A2E6` US / `0x0806A062` JP, calls `Panel_GetEnemyFront`, steps back `-dir`). The final warp [always sets row 2](notes/navi-attacks.md#other-summon-timings).
  3. Warps to target front `(tx - dir, 2)` via `Eff[0x00]` vars `0x0F`/`0x10` + `SFX 0xA8` -> executes `anim[3]` (`17`f slash anim), immediately (`1`f) playing `SFX 0x75`, spawning `Eff[0x07]` (`r4 = 1`) at `(self.col + dir, self.row)`, and spawning `Battle_SpawnPanelDmg` across **`3` rows (`self.row - 1`, `self.row`, `self.row + 1`)** at `col = self.col + dir` -> holds `60`f -> `anim[4]` (`40`f) -> `anim[1]` (`20`f) -> `[+0x03] = 1`.
  4. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `r4 = 0x02010019` (`col_attr = 0x01` `[0x40, 0x80]`, `check_mask = 2`, `hit_vfx = 0x19`, `1`f). Hits all valid enemy targets in the `1×3` column ahead of ProtoMan (does **not** pierce `0x08` obstacles).

#### 11. SharkMan (`193..195` — `dim[0x25]`, `SharkMan` / `SharkMn2` / `SharkMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Fin Speed (`SharkMan_SpeedTable`) |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `SharkMan` | `193` | `S` | `Aqua` (`3`) | `90` | `0x0809AA34` / `0x0809A748` | `30` (`dim_sub=0`) | `5` px/frame (`90` Aqua per fin) |
| `SharkMn2` | `194` | `S` | `Aqua` (`3`) | `110` | `0x0809AA34` / `0x0809A748` | `31` (`dim_sub=1`) | `7` px/frame (`110` Aqua per fin) |
| `SharkMn3` | `195` | `S` | `Aqua` (`3`) | `130` | `0x0809AA34` / `0x0809A748` | `32` (`dim_sub=2`) | `9` px/frame (`130` Aqua per fin) |

- **Dispatch**: `fam16_subtable[30..32] = (0x25, 0..2)` -> `Dim25_SharkMan` -> `Act_SharkMan_Spawn` (`0x0806A5EC` US / `0x0806A368` JP) & `Dim_SharkSpawnFins` (`0x0809AB6E` US / `0x0809A87A` JP) -> Pool 1 `Act[0x3D]` (`0x0806A324` US / `0x0806A0A0` JP) -> `SpawnEff00` (`0x26`) + `Battle_SpawnPanelDmg`.
- **Sprites & Flip**: `Sprite[89]` (`Act[0x3D]`, flipped `side ^ 1`, `anim[4]` `5`f / `anim[0]` `12`f loop / `anim[9]` `12`f dash / `anim[7]` `8`f sink); `Eff[0x00]` var `0x26` (`Sprite[168]`, `anim[0]` water splash).
- **SFX**: `SFX 0xDE` (`222`) on main fin spawn; `SFX 0x94` (`148`) when fins begin dashing; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Multi-Fin Scaling**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns primary fin (`r4 = dim_sub`, `dmg = 90/110/130`) at MegaMan's `(col, row)`, then `Dim_SharkSpawnFins` spawns up to `2` extra fins (`r4 = dim_sub | 0x80`) on rows `3..1` (`y != mm_row`) whose panel at `mm.col` is **solid** (`& 1`); `gDimController[+0x03]` is initialized to total active fin count (`1..3`).
  2. Synchronized launch: main fin (`!(r4 & 0x80)`) plays `anim[4]` (`5`f) and waits `60`f before setting `gDimController[+0x02] = 1` (extras start hidden via `flags &= ~2` at `0x0806A360` until launch). All fins then become visible, play `anim[9]` + `SFX 0x94`, and glide across columns at `vx = SharkMan_SpeedTable[dim_sub] * dir` = **`[5, 7, 9]` px/frame** (`0x0806A3C4` US / `0x0806A140` JP).
  3. On every column transition (`0x0806A568`): halts into `anim[7]` + `Eff[0x00]` var `0x26` splash if OOB or tile is **broken** (`!(panel_flags & 1)`). When each fin finishes sinking, it decrements `gDimController[+0x03]`; when all reach `0`, dimming exits.
  4. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Aqua` element (`3`). On each solid tile entered containing an enemy (`panel_flags & [0x100000, 0x080000][side]` at `0x0806A5C4`), spawns `Battle_SpawnPanelDmg(r4 = 0x02010019)` (`col_attr = 0x01` `[0x40, 0x80]`, `check_mask = 2`, `hit_vfx = 0x19` -> Aqua spark `28`, `1`f). Passes over already-cracked panels normally, sinks on broken/empty holes, and does **not** pierce `0x08` obstacles.

#### 12. ElecMan (`196..198` — `dim[0x26]`, `ElecMan` / `ElecMan2` / `ElecMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Target / Notes |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `ElecMan` | `196` | `E` | `Elec` (`1`) | `90` | `0x0809ABCC` / `0x0809A8D8` | `33` (`dim_sub=0`) | `90` Elec bolt on all live enemies (hits obstacles too) |
| `ElecMan2` | `197` | `E` | `Elec` (`1`) | `120` | `0x0809ABCC` / `0x0809A8D8` | `34` (`dim_sub=1`) | `120` Elec bolt on all live enemies (hits obstacles too) |
| `ElecMan3` | `198` | `E` | `Elec` (`1`) | `150` | `0x0809ABCC` / `0x0809A8D8` | `35` (`dim_sub=2`) | `150` Elec bolt on all live enemies (hits obstacles too) |

- **Dispatch**: `fam16_subtable[33..35] = (0x26, 0..2)` -> `Dim26_ElecMan` -> `Act_ElecMan_Spawn` (`0x0806A810` US / `0x0806A58C` JP) -> Pool 1 `Act[0x3E]` (`0x0806A608` US / `0x0806A384` JP) -> `ElecMan_SpawnBolts` (`0x0806A7B4` US / `0x0806A530` JP -> `SpawnAtk32_ElecBolt` `0x08075376` US / `0x080750D2` JP -> `Atk[0x32]` `0x08075248` US / `0x08074FA4` JP).
- **Sprites & Flip**: `Sprite[90]` (`Act[0x3E]`, flipped `side ^ 1`); `Sprite[170]` (`ElecBolt` `Atk[0x32]`, `anim[0]` `26`f, `z = 20` px).
- **SFX**: `SFX 0xDE` (`222`) on spawn; `SFX 0xBB` (`187`) when each `ElecBolt` appears (`+30`f); `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Multi-Target Strike**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `30`f darken -> spawns at MegaMan's `(col, row)`.
  2. Actor timeline: `anim[2]` (`4`f) -> `anim[0]` (`30`f) -> `anim[3]` (`16`f) -> switches to `anim[4]` (`60`f hold) and immediately calls `ElecMan_SpawnBolts` (`0x0806A72C`): in PvE iterates all `3` enemy actor slots `[gBattleState+0x54..0x60]` and spawns `Atk[0x32]` (`r4 = 0x80`, `dmg = 90/120/150`) at each live enemy's `(col, row)`; in PvP spawns on opposing MegaMan `[gBattleState+0x40..0x44]`. After the `60`f hold, switches to `anim[6]` (`2`f) -> `60`f -> `anim[1]` (`4`f) -> `30`f -> `[+0x03] = 1`.
  3. `Atk[0x32]` (`r4 = 0x80` Navi path!): note `(0x80 << 25)` shifts bit 7 to carry `C = 1`, skipping `0x080752A2` warning `Atk[0x19]`, waiting `30`f invisible (`z = 20`), then becoming visible (`flags |= 2`, `SFX 0xBB`), waiting `9`f (`timer0 = 9`), dealing `1` `Battle_SpawnPanelDmg` hit (`r4 = 0x02030019`), and finishing the remaining `26 - 9 = 17` frames of `anim[0]`.
  4. Dim exit: immediate `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` (`AREE` calls `DimRestoreBattleHUD`, `AREJ` skips it) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Elec` element (`1`), `r4 = 0x02030019` (`col_attr = 0x03` `[0x48, 0x88]`, `check_mask = 2`, `hit_vfx = 0x19` -> Elec spark `26`, `1`f, `flag |= 4` added to spawned `Atk[0x19]` at `0x08075346`). Hits opposing entities & obstacles (`0x08`) on the struck tile regardless of panel ownership; does **not** crack panels or inflict Stun (`0x200000` absent).

#### 13. PharoMan (`148..150` — `dim[0x2A]`, `PharoMan` / `PharoMn2` / `PharoMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Damage / Notes |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `PharoMan` | `148` | `P` | `Null` (`0`) | `100` | `0x0809B084` / `0x0809AD88` | `36` (`dim_sub=0`) | `1..3` row lasers (`100` Null per beam) |
| `PharoMn2` | `149` | `P` | `Null` (`0`) | `120` | `0x0809B084` / `0x0809AD88` | `37` (`dim_sub=1`) | `1..3` row lasers (`120` Null per beam) |
| `PharoMn3` | `150` | `P` | `Null` (`0`) | `140` | `0x0809B084` / `0x0809AD88` | `38` (`dim_sub=2`) | `1..3` row lasers (`140` Null per beam) |

- **Dispatch**: `fam16_subtable[36..38] = (0x2A, 0..2)` -> `Dim2A_PharoMan` -> `Act_PharoMan_Spawn` (`0x0806DA54` US / `0x0806D7D0` JP) -> Pool 1 `Act[0x48]` (`0x0806D858` US / `0x0806D5D4` JP) -> `SpawnAtk54_PharoLaser` (`0x0807A596` US / `0x0807A2F2` JP -> `Atk[0x54]` `0x0807A3B8` US / `0x0807A114` JP) -> `SpawnEff49_PharoCoffin` (`0x08081AD2` US / `0x0808182E` JP -> `Eff[0x49]` `0x08081A10` US / `0x0808176C` JP) + `SpawnAtk18_BurstHit`.
- **Sprites & Flip**: `Sprite[97]` (`Act[0x48]`, `anim[0]` `54`f loop); `Sprite[176]` (`Atk[0x54]`, flipped `side ^ 1`, `anim[0]` `1`f / `anim[1]` `5`f / `anim[2]` `1`f); `Sprite[140]` (`Eff[0x49]` `PharoCoffin`, `pal = 1`, `anim[10]` `29`f -> holds `50`f -> `anim[12]` `9`f, offset `+96 * dir` px ahead!).
- **SFX**: `SFX 0xDE` (`222`) played inside `Act[0x48]` init; `SFX 0x97` (`151`) played by each `Atk[0x54]` when its laser sweep triggers (`timer0 == 75` of `90`); `SFX 0x7E` (`126`) + `BattleShakeScreen(1, 30)` when `Atk[0x54]` drops; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Coffin Selection**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Actor timeline: `30`f idle (`Sprite[97]` `anim[0]`) -> walks backward `1` px/f until `!0x08001898(15)` -> checks rows `1..3` on `self.col` via `0x0806DA6C` using `PharoMan_PanelMask` (`0x0806DA94` US / `0x0806D810` JP = `{req=0x01, excl=0x0820}` on Side 0, `{req=0x01, excl=0x0810}` on Side 1 -> selects solid rows lacking obstacle/side mask bits, then shuffles valid rows with `10` swaps).
  3. Spawns `1..3` `Atk[0x54]` (`dmg = ChipData[148+sub] = 100/120/140`) spaced **`60` frames** apart (if 0 valid rows, ends immediately!). Waits until all active coffins finish + `30`f -> `[+0x03] = 1`.
  4. `Atk[0x54]` + `Eff[0x49]` (`0x0807A468..0x0807A612`): drops from `z = 160` px at `8` px/f (`20`f) -> `SFX 0x7E`, `BattleShakeScreen(1, 30)`, `60`f hold (`anim[0]`) -> `30`f `anim[1]` -> spawns `Eff[0x49]` (`r2 = 200`, `pal = 1`, `50`f `anim[10]` + `9`f `anim[12]`) AND immediately calls `0x0807A5CC` sweeping `col = self.col + dir` across the row (`1`-frame `Atk[0x18]` hit on every enemy-occupied tile `panel_flags & [0x100000, 0x080000][side]`), holds `90`f (`SFX 0x97` at countdown `75`), plays `anim[2]` (`1`f) + blinks `60`f (`[5, 7]` visibility toggle) before despawning!
  5. Dim exit: `30`f hold -> `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` + `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `Atk[0x18]` uses `col_flags = [0x48, 0x88]` (hits enemies & `0x08` obstacles). Because each row fires its `1`-frame sweep independently, a multi-panel boss or enemy occupying one row gets hit once per coffin placed on that row (`100/120/140`).

#### 14. ShadoMan (`151..153` — `dim[0x2B]`, `ShadoMan` / `ShadoMn2` / `ShadoMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Clone Damage / Stagger |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `ShadoMan` | `151` | `S` | `Null` (`0`) | `80` | `0x0809B1AC` / `0x0809AEB0` | `39` (`dim_sub=0`) | `3` clones x `80` Null (`+20/30/40`f) |
| `ShadoMn2` | `152` | `S` | `Null` (`0`) | `90` | `0x0809B1AC` / `0x0809AEB0` | `40` (`dim_sub=1`) | `3` clones x `90` Null (`+20/30/40`f) |
| `ShadoMn3` | `153` | `S` | `Null` (`0`) | `100` | `0x0809B1AC` / `0x0809AEB0` | `41` (`dim_sub=2`) | `3` clones x `100` Null (`+20/30/40`f) |

- **Dispatch**: `fam16_subtable[39..41] = (0x2B, 0..2)` -> `Dim2B_ShadoMan` -> `Dim_ShadoPickTargets` (`0x0809B30A` US / `0x0809B00E` JP) / `Dim_ShadoPickPvP` (`0x0809B37C` US / `0x0809B080` JP) -> 3× `Act_ShadoMan_Spawn` (`0x0806DBDC` US / `0x0806D958` JP) -> 3× Pool 1 `Act[0x49]` (`0x0806DAA4` US / `0x0806D820` JP) -> `SpawnAtk55_ShadoShuriken` (`0x0807A750` US / `0x0807A4AC` JP -> `Atk[0x55]` `0x0807A628` US / `0x0807A384` JP -> `SpawnAtk18_BurstHit`).
- **Sprites & Flip**: `Sprite[98]` (`Act[0x49]`, flipped `side ^ 1`, `anim[2]` `6`f, `anim[0]` `47`f loop, `anim[3]` `25`f throw, `anim[1]` `6`f); `Sprite[179]` (`Atk[0x55]`, flipped `side ^ 1`, `anim[0]` `15`f).
- **SFX**: `SFX 0xDE` (`222`) on each clone spawn; `SFX 0xB7` (`183`) when each clone throws shuriken; `SFX 0x7B` (`123`) when `Atk[0x55]` strikes target panel at `+15`f; `SFX 0x92` (`146`) on `Dim_RestoreMegaMan`.
- **Exact Frame Timings & Multi-Clone Targeting**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Target assignment:
     - **PvE (`Dim_ShadoPickTargets`)**: collects up to `3` live enemy actors (`hp > 0` in `[gBattleState+0x54..0x60]`). If `count == 2`, swaps so **highest HP `[+0x20]` is index `0`**, then assigns targets cyclically `(0, 1, 2 % count)` so index `0` (highest HP!) takes 2 shurikens when 2 enemies live, or all 3 when 1 lives; 3 enemies take 1 each!
     - **PvP (`Dim_ShadoPickPvP`)**: targets opposing MegaMan's `(col, row)` 3×.
  3. Spawns **3** `Act[0x49]` clones at `ShadoMan_SpawnCoords` (`0x0806DC26` US / `0x0806D9A2` JP: `[(1,1),(1,2),(1,3)]` or `[(6,1),(6,2),(6,3)]`, `z = 24` px) with staggered firing delays `[20, 30, 40]`f! Each clone plays `anim[2]` (`6`f) -> `anim[0]` until its `20/30/40`f timer -> `SpawnAtk55_ShadoShuriken` (`dmg = ChipData[151+sub] = 80/90/100`), `SFX 0xB7`, `anim[3]` (`20`f hold) -> `anim[1]` (`6`f) -> `60`f -> sets `gDimController[+0x03] = 1`.
  4. `Atk[0x55]`: plays `Sprite[179] anim[0]` (`15`f) -> at frame `15`, plays `SFX 0x7B`, spawns `1`-frame `Atk[0x18]` (`r4 = [0x48, 0x88]`) directly on `(tx, ty)`, holds `30`f -> blinks `60`f before freeing.
  5. Dim exit: `30`f hold -> `Dim_RestoreMegaMan` + `SFX 0x92` -> `ScreenFadeCmd(5, 4)` + `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_flags = [0x48, 0x88]` (hits enemies & `0x08` obstacles). The [three hitboxes wait for dimming to end](notes/navi-attacks.md#shadoman). A single target receives one combined hit of 240, 270 or 300 before armor. Mercy starts after the damage is combined.

#### 15. MagicMan (`157..159` — `dim[0x2C]`, `MagicMan` / `MagicMn2` / `MagicMn3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Jackpot vs Normal Scaling |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `MagicMan` | `157` | `M` | `Null` (`0`) | `100` | `0x0809B398` / `0x0809B09C` | `42` (`dim_sub=0`) | `25%` (`battle_mode==0`): `1000` Null; else `100` Null |
| `MagicMn2` | `158` | `M` | `Null` (`0`) | `120` | `0x0809B398` / `0x0809B09C` | `43` (`dim_sub=1`) | `25%` (`battle_mode==0`): `1000` Null; else `120` Null |
| `MagicMn3` | `159` | `M` | `Null` (`0`) | `140` | `0x0809B398` / `0x0809B09C` | `44` (`dim_sub=2`) | `25%` (`battle_mode==0`): `1000` Null; else `140` Null |

- **Dispatch**: `fam16_subtable[42..44] = (0x2C, 0..2)` -> `Dim2C_MagicMan` -> `Act_MagicMan_Spawn` (`0x0806DE14` US / `0x0806DB90` JP) -> Pool 1 `Act[0x4A]` (`0x0806DC38` US / `0x0806D9B4` JP) -> `SpawnAtk56_MagicCircle` (`0x0807A948` US / `0x0807A6A4` JP -> `Atk[0x56]` `0x0807A784` US / `0x0807A4E0` JP) + `SpawnEff3B_MagicOrb` (`0x08080B7A` US / `0x080808D6` JP -> `Eff[0x3B]` `0x08080A70` US / `0x080807CC` JP) + `SpawnAtk18_BurstHit`.
- **Sprites & Flip**: `Sprite[81]` (`Act[0x4A]`, flipped `side ^ 1`, `anim[2]` `6`f, `anim[3]` `6`f, `anim[5]` `5`f, `anim[1]` `6`f); `Sprite[160]` (`Atk[0x56]` floor circle, `anim[1]` `36`f loop, `z = 16` px); `Eff[0x3B]`: MagicMan cast (`r4 = 1`) uses `Sprite[167]` (`anim[0]` `20`f loop); Jackpot summon (`r4 = 2`) uses `Sprite[166]` (`anim[1]` `27`f).
- **SFX**: `SFX 0xDE` (`222`) inside `Act[0x4A]` init; `SFX 0x8F` (`143`) on `Eff[0x3B]` summon (both cast & jackpot); `SFX 0xB6` (`182`) when `Atk[0x56]` launches; **NO `SFX 0x92` on `Dim_RestoreMegaMan`**!
- **Exact Frame Timings & `1000`-Damage Formula**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Actor timeline: `anim[2]` (`10`f) -> `anim[3]` (`20`f) -> spawns `Eff[0x3B]` (`r4 = 1`, `SFX 0x8F`) and holds `30`f -> spawns `Atk[0x56]` (`r4 = dim_sub`) at `(self.col + dir, self.row)` with `SFX 0xB6`, holds `10`f -> `anim[5]` until `MagicMan[+0x05] == 0` -> `10`f -> `anim[1]` -> `60`f -> `[+0x03] = 1`.
  3. Dim exit: **`10`f** hold -> `Dim_RestoreMegaMan` (no `SFX 0x92`) -> `ScreenFadeCmd(5, 4)` + `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
  4. `Atk[0x56]` row scan (`0x0807A818..0x0807A9C6`):
     - On each tile, checks enemy occupancy (`panel_flags & [0x00100000, 0x00080000][side]`).
     - **Empty**: waits `15`f -> spawns next `Atk[0x56]` at `(col + dir, row)` if in-bounds (or sets `[+0x0D]=1` at grid edge), finishes `36`-frame circle anim (`anim[1]`), and clears `MagicMan[+0x05] = 0` at row end.
     - **Hit**: checks `[gPlayerState + 0x0F] == 0` (`0x0807A9AE`, standard PvE battle only; disabled in NetBattle/special modes!) AND `(GetRNG() & 3) == 2` (`25%` chance):
       - **Jackpot (25%, `substate 4`)**: waits circle `anim[1]` (`36`f) -> spawns `Eff[0x3B]` (`r4 = 2`, `Sprite[166]`) + `SFX 0x8F` -> holds `30`f -> deals **`1000` Null damage** (`r3 = 125 << 3`) via `Atk[0x18]` -> clears `MagicMan[+0x05]`.
       - **Standard (75% or `battle_mode != 0`, `substate 8`)**: waits circle `anim[1]` (`36`f) -> deals **`20 * dim_sub + 100` (`100 / 120 / 140`) Null damage** via `Atk[0x18]` -> clears `MagicMan[+0x05]`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_flags = [0x48, 0x88]` (hits enemies & `0x08` obstacles). Stops scanning the row on the **first** enemy-occupied panel encountered (does not continue past the first enemy).

#### 16. BombMan (`190..192` — `dim[0x2D]`, `BombMan` / `BombMan2` / `BombMan3`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Cross Explosion Range / Scaling |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `BombMan` | `190` | `B` | `Fire` (`2`) | `120` | `0x0809B4B8` / `0x0809B1BC` | `45` (`dim_sub=0`) | 4-way `+` cross Fire blast (`120`) |
| `BombMan2` | `191` | `B` | `Fire` (`2`) | `140` | `0x0809B4B8` / `0x0809B1BC` | `46` (`dim_sub=1`) | 4-way `+` cross Fire blast (`140`) |
| `BombMan3` | `192` | `B` | `Fire` (`2`) | `160` | `0x0809B4B8` / `0x0809B1BC` | `47` (`dim_sub=2`) | 4-way `+` cross Fire blast (`160`) |

- **Dispatch**: `fam16_subtable[45..47] = (0x2D, 0..2)` -> `Dim2D_BombMan` -> `Act_BombMan_Spawn` (`0x0806DFC8` US / `0x0806DD44` JP) -> Pool 1 `Act[0x4B]` (`0x0806DE2C` US / `0x0806DBA8` JP) -> `SpawnAtk57_Bomb` (`0x0807AC1A` US / `0x0807A976` JP -> `Atk[0x57]` `0x0807A9F4` US / `0x0807A750` JP) -> `SpawnEff4A_BombBlast` (`0x08081C68` US / `0x080819C4` JP -> `Eff[0x4A]` `0x08081B14` US / `0x08081870` JP) + `SpawnAtk18_BurstHit`.
- **Sprites & Flip**: `Sprite[91]` (`Act[0x4B]`, flipped `side ^ 1`, `anim[3]` `16`f, `anim[5]` `19`f throw, `anim[7]` `3`f); `Sprite[171]` (`Atk[0x57]` `Bomb`, `anim[0]` `11`f, `anim[1]` `1`f, `anim[3]` `11`f fuse loop, offset `+18 * dir` px on hand); `Sprite[204]` (`Eff[0x4A]` `BombBlast`, `anim[0]` `12`f).
- **SFX**: `SFX 0xDE` (`222`) inside `Act[0x4B]` init; `SFX 0x8E` (`142`) on `BombMan_LaunchBomb` (`0x0807AC66`); `SFX 0x76` (`118`) per `Eff[0x4A]` blast tile spawned; **NO `SFX 0x92` on `Dim_RestoreMegaMan`**!
- **Exact Frame Timings & Cross Explosion Rules**:
  1. Dim startup: `30`f banner + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Actor timeline: `anim[3]` (`60`f hold) + `SpawnAtk57_Bomb(r4 = 1, dmg = ChipData[190+sub] = 120/140/160)` -> `anim[5]`; at countdown/frame `15`, calls `BombMan_LaunchBomb(tx = self.col + 3*dir, ty = self.row)` + `SFX 0x8E` -> `anim[7]` (`25`f) -> waits until bomb clears `[+0x68]` -> `30`f -> `[+0x03] = 1`.
  3. Dim exit: **`10`f** hold -> `Dim_RestoreMegaMan` (no `SFX 0x92`) -> `ScreenFadeCmd(5, 4)` + `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
  4. `Atk[0x57]` (`Bomb` parabola + fuse): `ParabolicStep` (`0x08000E4E`, `g = -0x1800`/f, `v0 = +0x028000`) computes `54` ticks of flight to land at `(tx, ty, z = 0)`. On landing:
     - **Broken tile (`!(panel_flags & 1)`)**: **despawns without exploding** (`0x0807AB36`)!
     - **Solid tile**: runs `60`f fuse (`anim[3]`). On expiry (`0x0807AB8E..0x0807ABB8`), requires landing tile to still be **solid (`& 1`) AND owned by opponent** (`(panel_flags & 2) >> 1 != side`), otherwise despawns without exploding; if valid, spawns root `Eff[0x4A]` (`r4 = 0`, `dmg = 120/140/160`).
  5. `Eff[0x4A]` (`BombBlast`): `Fire` (`2`) element, `12`f duration (`Sprite[204] anim[0]`). Checks `panel_flags & [0x100000, 0x080000][side]` continuously and triggers 1× `Atk[0x18]` (`dmg, r4 = [0x48, 0x88], elem = 2, 1f`) if occupied. At frame **`8`**, root (`r4 == 0`) spawns up to `4` directional arms (`r4 = 1..4` via `BombBlast_DirDeltas`: `(-1,0), (+1,0), (0,-1), (0,+1)`) and each arm (`r4 != 0`) continues propagating in its direction (on update 8) ONLY across **solid (`& 1`), non-ally (`owner != side`)** tiles (`0x08081C48`)!
- **Hitbox & Combat Rules**: `Fire` element (`2`), `col_flags = [0x48, 0x88]` (hits enemies & `0x08` obstacles). Note that an AreaGrabbed front row owned by MegaMan blocks `Eff[0x4A]` propagation onto caster-owned panels, and any broken tile blocks the bomb completely!

#### 17. Bass (`199` — `dim[0x2E]`, `Bass`)

| Version | ID | Code | Elem | Atk | Dim (`AREE` / `AREJ`) | Sub (`0x07`) | Multi-Wave / Hit Deduction |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `Bass` | `199` | `F` | `Null` (`0`) | `200` | `0x0809B5D8` / `0x0809B2DC` | `48` (`dim_sub=0`) | `15` waves mark enemy tiles; **1× `200` Null hit** per marked tile |

- **Dispatch**: `fam16_subtable[48] = (0x2E, 0)` -> `Dim2E_Bass` -> `Act_Bass_Spawn` (`0x0806E2F0` US / `0x0806E06C` JP) -> Pool 1 `Act[0x4C]` (`0x0806DFE0` US / `0x0806DD5C` JP) -> `SpawnAtk58_BassShot` (`0x0807ADA0` US / `0x0807AAFC` JP -> `Atk[0x58]` `0x0807AC74` US / `0x0807A9D0` JP) + `SpawnEff46_BassAura` (`0x08081808` US / `0x08081564` JP -> `Eff[0x46]` `0x08081720` US / `0x0808147C` JP) -> `Bass_MarkPanel` (`0x0806E30A` US / `0x0806E086` JP) -> `Bass_SweepAndHit` (`0x0806E326` US / `0x0806E0A2` JP -> `SpawnAtk18_BurstHit`).
- **Sprites & Flip**: `Sprite[106]` (`Act[0x4C]`, flipped `side ^ 1`, `anim[2]` `4`f, `anim[3]` `9`f, `anim[5]` `15`f, `anim[6]` `3`f loop, `anim[1]` `4`f); `Sprite[203]` (`Atk[0x58]` `BassShot`, `anim[0]` `9`f / `anim[1]` `12`f); `Eff[0x46]` (`r4 = 1`, `Sprite[201]` `anim[0]` `20`f loop).
- **SFX**: `SFX 0xDE` (`222`) inside `Act[0x4C]` init; `SFX 0x8F` (`143`) twice during aura charge (`f0` & `f34` of `60`f hold); `SFX 0xE0` (`224`) per `Atk[0x58]` shot segment; **NO `SFX 0x92` on `Dim_RestoreMegaMan`**!
- **Exact Frame Timings & Wave/Damage Mechanics**:
  1. Dim startup: `30`f banner (passes `r1 = 199` directly) + `Dim_HideMegaMan` + `60`f fade wait (`ScreenFadeCmd(6, 4)`).
  2. Charge & barrage (`Act[0x4C]`): `anim[2]` -> `10`f -> `anim[3]` + spawns `Eff[0x46]` (`r4 = 1`) + holds `60`f (`SFX 0x8F` at start and `34`f later) -> `anim[5]` -> `anim[6]`.
  3. [Wave schedule](notes/navi-attacks.md#other-summon-timings). `GetPositiveSignedRNG() & 3` picks one 16-byte record of `Bass_WaveRows` (`0x0806E230` US / `0x0806DFAC` JP). The first 15 bytes each give a single row (1 to 3). `Bass_CadenceTable` supplies the 15 waits (8, 12 and 16 frames repeated five times).
  4. Shot marking vs final sweep: each `Atk[0x58]` (`BassShot_DirDeltas` `[(0,-1),(0,+1),(-1,0),(+1,0)]`: idx `2=(-1,0)` left, `3=(+1,0)` right) advances one column on update 7 from the adjacent tile to the edge; although `Act[0x4C]` passes `r2 = 300`, `Atk[0x58]` does **not** deal damage directly! Instead, any tile matching `panel_flags & [0x100000, 0x080000][side]` calls `Bass_MarkPanel` (`0x0806E30A`), setting bit `0x80 >> col` in `bass[+0x6C + row]`.
  5. Cleanup & `200` hit: after `60`f post-barrage + `anim[1]`, `Bass_SweepAndHit` (`0x0806E326`) scans `row = 1..3`, `col = 1..6` and spawns **`1` `Atk[0x18]` (`dmg = bass[+0x24] = 200` Null, `r4 = [0x48, 0x88]`, `1`f)** per marked panel -> holds `30`f -> `[+0x03] = 1`.
  6. Dim exit: **`10`f** hold -> `Dim_RestoreMegaMan` (no `SFX 0x92`) -> `ScreenFadeCmd(5, 4)` + `DimRestoreBattleHUD` (`0x08015800` US / `0x08015784` JP) + `SetDimmingEnd`.
- **Hitbox & Combat Rules**: `Null` element (`0`), `col_flags = [0x48, 0x88]` (hits enemies & `0x08` obstacles). Because hitmarks deduplicate multiple shots hitting the same panel into a single `200`-dmg `Atk[0x18]` sweep, even wide bosses or multi-wave overlaps receive at most **`1` hit of `200` per occupied tile** (though multi-tile entities or separate enemies on distinct panels each take `200`!).

---

---

## 4. Program Advances (`202..=237`, `36` Chips) & Unused `XX` Slots (`family_idx == 63`, `26` Chips)

### 1. Core ROM Anchors & Data Tables

| Table / Routine | `AREE` (US) | `AREJ` (JP) | Notes |
| :--- | :--- | :--- | :--- |
| `ChipTable` | `0x08007D70` | `0x08007D3C` | `240 × 0x1C` B: `+0x00..04` codes (`0..25`=`A..Z`, `0xFF`=`-`), `+0x05` element (`0` Null/`1` Elec/`2` Heat/`3` Aqua/`4` Wood), `+0x06` `family_idx << 2` (`0xFF`=`63`), `+0x07` `subfamily`, `+0x08` `rarity` (`0xFF`=`XX`), `+0x09` `library_num` (`0xFF`=PA/`XX`), `+0x0A` `u16 sort_key` (US alpha vs JP gojuon), `+0x0C` `u16 attack`, `+0x0E` `u16 unused` (`0xCC` on PA/`XX`), `+0x10` `icon_ptr`, `+0x14` `art_ptr`, `+0x18` `pal_ptr` |
| `GetChipData` | `0x08007D60` | `0x08007D2C` | Returns `&ChipTable[chip_id]` (`chip_id * 0x1C + ChipTable`) |
| `gMegaManChipActionJumpTable` | `0x08057698` | `0x08057440` | `30` entries (`fam=0..29`), indexed by `obj[+0x66]` (`family_idx * 4`) |
| `gDimmingChipJumpTable` | `0x080063E0` | `0x080063D0` | `52` entries (`0..51`) for time-freeze chip sequencers (`Dim00..Dim33`) |
| `PA_Fam13SubTable` | `0x080580C0` | `0x08057E68` | `49 × 2` B `{u8 dim_id, u8 dim_sub}` indexed by `fam=13` `sub` (`30..32, 45..48` = PAs) |
| `PA_ZetaOmegaTimers` | `0x0808263C` | `0x08082398` | `20 × 4` B `{u8 spawn_chip_id, u8 pad, u16 duration}` for `fam=15` (`300`f `Z-*`, `600`f `O-*`) |
| `PA_BetaSigmaQueues` | `0x08082710` | `0x0808246C` | `8 × 10` B `0xFF`-terminated chip ID queues for `fam=20` (`6` uses `B-*`, `9` uses `S-*`) |
| `ProgramAdvanceTable` | `0x0807CBB4` | `0x0807C910` | `[PA_3ChipTable, PA_4ChipTable, PA_5ChipTable]` (`41 + 7 + 34 = 82` entries, identical US/JP) |
| `PA_3ChipTable` / `4` / `5` | `0x0807C828` / `0x0807C974` / `0x0807C9BC` | `0x0807C584` / `0x0807C6D0` / `0x0807C718` | Fixed-stride `8` / `10` / `12` B entries `{ (u8 chip_id, u8 code_idx)[n], u16 result_id }`, `0xFF`-terminated |
| `gActorJumpTable` / `gAttackJumpTable` / `gEffectJumpTable` | `0x08003200` / `0x08003504` / `0x0800382C` | `0x080031F0` / `0x080034F4` / `0x0800381C` | Pool 1 (`Act*`), Pool 2 (`Atk*`), Pool 3 (`Fx*`) state handlers |
| `ChipNames` / `ChipDescriptions` | `0x0869D57C` / `0x0869E310` | `0x0869B6D4` / `0x0869C3D8` | `u16` offset-table string archives (`AREE`/`AREJ`) |

---

### 2. System-Wide PA & Unused-Slot Rules (Verified ROM Truths)

1. **PA Formation Order & Single-PA Cap (`PA_ActivateEffect` `0x0807C330`, `PA_ScanWindow` `0x0807C7B0`, `PA_MatchTable` `0x0807CB58`, `PA_ReplaceSelectedChips` `0x0807CC46`)**:
   - On Custom Screen exit (before NetBattle Packet `0x02` sync), `PA_ScanWindow` scans queued `(chip_id, code)` pairs in **exact selection order**: outer length `5 -> 4 -> 3`, inner start offset `0 -> N - len`. The first exact match stops immediately (**at most 1 PA per turn**). Cut-in plays `90`f dim + step timers with ingredient flash SFX `0xE3` and PA result SFX `0xDF`, replacing only the matched slice in place so non-PA chips before/after the PA remain in the turn queue.
   - Both `PA_3/4/5ChipTable` entries and `ChipTable[0..15]` bytes (aside from alphabetical vs gojuon `sort_key` and asset pointers) are **100% identical** between `AREE` and `AREJ`.
2. **Rapid-Fire Cadence Gate (`Act00_InputMap` `0x08056C0C`, `Act00_BusterHoldLatch` `0x08058B30`, `Act00_ChipLaunch` `0x08058A70`)**:
   - `Z-*`, `O-*`, `B-*`, and `S-*` PAs do **not** auto-fire on held `A`. `Act00_InputMap` tests `navi[+0x20] & 1` (newly pressed **`A` rising edge**) to set `obj[+0x70] |= 0x80`; `Act00_BusterHoldLatch` only converts that latch into chip-ready `obj[+0x6C] |= 0x10` once `obj[+0x69]` (`recovery_lockout`) reaches `0`. Practical maximum rate therefore equals `1` shot per `(sub_chip_anim + recovery_lockout)` frames with rapid `A` tapping.
   - `Act00_BattleTickQueue` (`0x08056D44`) decrements `u16 rem = navi[+0x1A]` (`300`f / `600`f) unconditionally inside `Act00_BattleTick` (HUD bars redraw via `0x080178EC(side+8)` and clear at `0` via `0x08017954(side+8)`). Queue chips (`B-*`/`S-*`) pop `navi[0x60 + navi[+0x07]]` ahead of `Z-*`/`O-*` and deck chips.
   - **ROM Queue-End Check Bug (`AREE 0x08058A94` / `AREJ 0x0805883C`)**: After popping a `B-*`/`S-*` chip into `r0`, `Act00_ChipLaunch` executes `ldrb r1, [r0, r3]` instead of using `navi + 0x60` base, indexing ROM/WRAM near `chip_id + queue_idx` to check `== 0xFF` for clearing `0x08017954(side + 10)` early (`B-*`/`S-*` still terminate accurately when the next `A` press reads `0xFF` at `navi[+0x60 + queue_idx]`, falling through to normal queue).
3. **Type-1 vs Type-2 Invis Persistence (`Act00_CheckInvis` `0x080573D8`, `Act00_ChipLaunch` `0x08058B0A`)**:
   - `Act00_SetInvis` (`0x08057488`) sets `navi[+0x0D] = 1` (`Z-*` `300`f, `O-*` `600`f, `LifeSavr` `1800`f). `Act00_CheckInvis` ticks `navi[+0x1C]`, blinks side `0` on `gFrameCounter & 1`, and clears with `SFX 0x92` at `0`. `Act00_ChipLaunch` only clears `navi[+0x0D] == 2` (`Dropdown`), while `Popup` is `navi[+0x0D] == 3`, so firing weapons during `Z-*`, `O-*`, or `LifeSavr` **never breaks Type-1 Invis**.
   - `LifeSavr` (`236`) **heals MegaMan to `max_hp` and grants `1800`f (`30`s) Type-1 Invis** (`Dim30_LifeSavr` + `Act4D_LifeSavrRoll`); despite its `Barrier` + `AquaAura` + `Roll` recipe, it grants **no Barrier and no Aura**.
4. **`family_idx == 63` (`0xFF`) Dispatch Guard vs `Act00_DispatchChipAction` (`0x08057684`)**:
   - `Act00_DispatchChipAction` indexes `gMegaManChipActionJumpTable` (`0..29`) with **no `fam >= 30` bounds check**. Safety for all `26` `family_idx == 63` (`[+0x06] == 0xFF`) `XX` slots is enforced upstream inside `Act00_ChipLaunch` (`AREE 0x08058AEE` / `AREJ 0x08058896`): after `GetChipData(chip_id)`, `ldrb r1, [r0, #0x6]; cmp r1, #0xFF; beq chip_abort` clears `obj[+0x6C] &= ~0x18` without setting `obj[+0x66]` or calling `Act00_DispatchChipAction`.
   - UI, Library, Collection, and Chip Trader paths separately hide all `26` `XX` slots (plus `144:XX`) via `rarity == 0xFF` (`+0x08`), `library_num == 0xFF` (`+0x09`), empty `codes` (`0xFF*5`), and `unused == 0xCC` (`+0x0E`).
5. **`Atk19_InstantHit` Attribute Packing (`Atk19_SpawnInstantHit` `0x080719AC`)**:
   - Spawners pack `u32 attrs`: byte `0` = `HitEff` (`0x19` / `0x01`), byte `1` = `col_flag` (`0x01` calls `0x08003078`), byte `2` = `CollisionInitWrapper` `ColAttr` (`1` or `3`), byte `3` = `CheckCollisionWrapper` `ColAttr` (`0` skips `CheckCollisionWrapper`, e.g., `0x00010001` `BgStrait`, `0x00010019` `PwrCanon`/`GtsShoot`, vs `2` on `0x02010019` `Sword`/`Storm`/`HvyStamp`/`BloodSuk`/`2xHero` and `0x02030019` `Quake`).

---

### 3. Program Advance Chips (`202..237`) — All `36` Verified Specifications

#### 3.1 Zeta (`202..211`, `300`f / `5`s) & Omega (`212..221`, `600`f / `10`s) Unlimited-Fire PAs (`fam=15`, `ChipPA_Zeta`)

- **Activation (`ChipPA_Zeta` `0x0808268C`)**: Calls `SetDimming(dim=4, sub=202+sub)` (shared `Dim04_BstrOverride`, US `0x08098770` / JP `0x080984CC`), installs `PA_ZetaOmegaTimers[sub]` (`navi[+0x05] = spawn_chip_id`, `navi[+0x1A] = 300` or `600`), calls `Act00_SetInvis(300/600)` (Type-1 Invis), draws HUD bar `0x08017884(side+8)`, plays `SFX 0x91`, and calls `Act00_ChipEnd`. `ChipTable` `rarity=0`, `library_num=255`, `attack=0`, `unused=204`.

**Shared Dim04 sequence** (AREE and AREJ, checked 2026-12-12). The controller waits for `Banner_Poll(4 + side)` to return zero before decrementing the 12-frame timer. It then waits 8 more frames, displays a flash at the user's position and holds for 40 frames. At `0x0809881C` (US) / `0x08098578` (JP) the call is to `SpawnFx00_PanelVisual` with `r1..r3 = user.xyz` and `r4 = (side << 7) | 0x2C`. Here `0x2C` is an index into effect 0's descriptor table. Entry 44 at `0x0807B594` (US) / `0x0807B2F0` (JP) selects sprite 188, animation 0. The rising mist has a separate pool handler, `Eff2C_AnubisMist`.

| ID | US / JP Name | Window | Base Chip (Dmg/Elem) | Sub-Chip Cycle | Max Tapped Shots | Verified Sub-Chip Mechanics (`Atk` / `ColAttr` / Sprites / SFX) | Exact Ordered Recipes (`PA_3` / `PA_5`) |
| :---: | :--- | :---: | :--- | :--- | :---: | :--- | :--- |
| `202` | `Z-Canon1` / `ゼータキャノン1` | Zeta (`300`f / `5`s) | `Cannon` (`1`, 40 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `9` (`300`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[9]` `spr=0xDA`; `SFX 0x74`) | 3× `Cannon[1]` in `ABC`, `BCD`, `CDE` |
| `203` | `Z-Canon2` / `ゼータキャノン2` | Zeta (`300`f / `5`s) | `HiCannon` (`2`, 80 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `9` (`300`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[0x19]` `spr=0xF8`; `SFX 0x74`) | 3× `HiCannon[2]` in `FGH`, `GHI`, `HIJ` |
| `204` | `Z-Canon3` / `ゼータキャノン3` | Zeta (`300`f / `5`s) | `M-Cannon` (`3`, 120 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `9` (`300`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[7]` `spr=0xD9`; `SFX 0x74`) | 3× `M-Cannon[3]` in `KLM`, `LMN`, `MNO` |
| `205` | `Z-Spread` / `ゼータスプレッド` | Zeta (`300`f / `5`s) | `Spreader` (`10`, 30 Null) | `62`f (`anim 4` `32`f + `30`f recov) | `4` (`300`f) | `SFX 0x7D` at startup. `Atk0C` moves one panel per frame, applies one `3×3` hit with `Fx00[7]` (`spr=0xD9`) at the center and spawns eight visual-only `Atk13` effects. | 3× `Spreader[10]` in `HIJ`, `IJK`, `JKL` |
| `206` | `Z-Raton1` / `ゼータラットン1` | Zeta (`300`f / `5`s) | `Ratton1` (`58`, 80 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `4` (`300`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=0`, `2.5` px/f, `20` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 3× `Ratton1[58]` in `ABC`, `BCD`, `CDE` |
| `207` | `Z-Raton2` / `ゼータラットン2` | Zeta (`300`f / `5`s) | `Ratton2` (`59`, 100 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `4` (`300`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=1`, `2.5` px/f, `30` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 3× `Ratton2[59]` in `FGH`, `GHI`, `HIJ` |
| `208` | `Z-Raton3` / `ゼータラットン3` | Zeta (`300`f / `5`s) | `Ratton3` (`60`, 120 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `4` (`300`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=2`, `3.5` px/f, `40` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 3× `Ratton3[60]` in `KLM`, `LMN`, `MNO` |
| `209` | `Z-Arrow` / `ゼータアロー` | Zeta (`300`f / `5`s) | `TriArrow` (`37`, 40 Null) | `91`f (`24`f + `3×20`f shots + `anim 19` `7`f + `0`f recov) | `3` (`300`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 3× `TriArrow[37]` in `ABC`, `BCD`, `CDE` |
| `210` | `Z-Spear` / `ゼータスピア` | Zeta (`300`f / `5`s) | `TriSpear` (`38`, 50 Null) | `73`f (`24`f + `3×14`f shots + `anim 19` `7`f + `0`f recov) | `4` (`300`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 3× `TriSpear[38]` in `FGH`, `GHI`, `HIJ` |
| `211` | `Z-Lance` / `ゼータランス` | Zeta (`300`f / `5`s) | `TriLance` (`39`, 60 Null) | `55`f (`24`f + `3×8`f shots + `anim 19` `7`f + `0`f recov) | `5` (`300`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 3× `TriLance[39]` in `KLM`, `LMN`, `MNO` |
| `212` | `O-Canon1` / `オメガキャノン1` | Omega (`600`f / `10`s) | `Cannon` (`1`, 40 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `18` (`600`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[9]` `spr=0xDA`; `SFX 0x74`) | 5× `Cannon[1]` in `ABCDE` |
| `213` | `O-Canon2` / `オメガキャノン2` | Omega (`600`f / `10`s) | `HiCannon` (`2`, 80 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `18` (`600`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[0x19]` `spr=0xF8`; `SFX 0x74`) | 5× `HiCannon[2]` in `FGHIJ` |
| `214` | `O-Canon3` / `オメガキャノン3` | Omega (`600`f / `10`s) | `M-Cannon` (`3`, 120 Null) | `32`f (`anim 8` `27`f + `anim 9` `5`f + `0`f recov) | `18` (`600`f) | `Atk12` (`1` pan/f, `2`f spawn delay; `ColAttr=1/2`; `Fx00[7]` `spr=0xD9`; `SFX 0x74`) | 5× `M-Cannon[3]` in `KLMNO` |
| `215` | `O-Spread` / `オメガスプレッド` | Omega (`600`f / `10`s) | `Spreader` (`10`, 30 Null) | `62`f (`anim 4` `32`f + `30`f recov) | `9` (`600`f) | `SFX 0x7D` at startup. `Atk0C` moves one panel per frame, applies one `3×3` hit with `Fx00[7]` (`spr=0xD9`) at the center and spawns eight visual-only `Atk13` effects. | 5× `Spreader[10]` in `HIJKL` |
| `216` | `O-Raton1` / `オメガラットン1` | Omega (`600`f / `10`s) | `Ratton1` (`58`, 80 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `9` (`600`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=0`, `2.5` px/f, `20` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 5× `Ratton1[58]` in `ABCDE` |
| `217` | `O-Raton2` / `オメガラットン2` | Omega (`600`f / `10`s) | `Ratton2` (`59`, 100 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `9` (`600`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=1`, `2.5` px/f, `30` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 5× `Ratton2[59]` in `FGHIJ` |
| `218` | `O-Raton3` / `オメガラットン3` | Omega (`600`f / `10`s) | `Ratton3` (`60`, 120 Null) | `64`f (`anim 35` `34`f + `30`f recov) | `9` (`600`f) | `Atk2D` (`spr=0x9E`, `anim=0`, `pal=2`, `3.5` px/f, `40` HP, turns once in target column, `ColAttr=0x1B`; `SFX 0xB0`, `0x76`) | 5× `Ratton3[60]` in `KLMNO` |
| `219` | `O-Arrow` / `オメガアロー` | Omega (`600`f / `10`s) | `TriArrow` (`37`, 40 Null) | `91`f (`24`f + `3×20`f shots + `anim 19` `7`f + `0`f recov) | `6` (`600`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 5× `TriArrow[37]` in `ABCDE` |
| `220` | `O-Spear` / `オメガスピア` | Omega (`600`f / `10`s) | `TriSpear` (`38`, 50 Null) | `73`f (`24`f + `3×14`f shots + `anim 19` `7`f + `0`f recov) | `8` (`600`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 5× `TriSpear[38]` in `FGHIJ` |
| `221` | `O-Lance` / `オメガランス` | Omega (`600`f / `10`s) | `TriLance` (`39`, 60 Null) | `55`f (`24`f + `3×8`f shots + `anim 19` `7`f + `0`f recov) | `10` (`600`f) | `Atk22` (`spr=0x8E`, `1` pan/`4`f, `3` shots along row, `ColAttr=3`, `SFX 0x7D`) | 5× `TriLance[39]` in `KLMNO` |

#### 3.2 Beta (`222..225`, `6`-use Queue) & Sigma (`226..229`, `9`-use Queue) Burst-Queue PAs (`fam=20`, `ChipPA_Omega`)

- **Activation (`ChipPA_Omega` `0x08082760`)**: Calls `SetDimming(dim=4, sub=222+sub)` (shared `Dim04_BstrOverride` banner + `Fx00[44]`), copies `10`-byte queue `PA_BetaSigmaQueues[sub]` into `navi[+0x60..+0x69]` (`6` chips for `B-*`, `9` chips for `S-*`, `0xFF`-terminated), draws HUD queue indicator `0x08017884(side+10)`, and calls `Act00_ChipEnd`. Grants **no Invis**. `ChipTable` `rarity=0`, `library_num=255`, `attack=0`, `unused=204`.

| ID | US / JP Name | Queue Count & Sequence | Tier Damages | Per-Chip Cycle | Min Total Burst | Verified Sub-Chip Mechanics (`Atk` / `ColAttr` / Sprites / SFX) |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| `222` | `B-Bomb` / `ベータボム` | `6` uses: `LilBomb`×2, `CrosBomb`×2, `BigBomb`×2 | `50 / 70 / 90` Null | `82`f/throw (`anim 10` `22`f + `60`f recov; `40`f arc to `x+3`) | `492`f min | `Atk0A` (`spr=0x6E`) -> `Eff04` (`ColAttr[3]`, vertical column / five-panel cross / `3×3` square). Throw SFX `0x77`, impact SFX `0x76`. |
| `223` | `B-Sword` / `ベータソード` | `6` uses: `Sword`×2, `WideSwrd`×2, `LongSwrd`×2 | `80 / 80 / 80` Null | `29`f/swing (`anim 6` `22`f + `anim 7` `7`f + `0`f recov) | `174`f min | `Atk03` (`spr=0x6C`, `Fx07`, `Atk19(0x02010019)` `1×1` / `1×3` / `2×1` at frame `7`; `SFX 0x75`) |
| `224` | `B-Wave` / `ベータウェーブ` | `6` uses: `ShokWave`×2, `SoniWave`×2, `DynaWave`×2 | `60 / 80 / 100` Null | `97`f/wave (`anim 12` `32`f + `anim 13` `5`f + `60`f recov) | `582`f min | `Atk0E` (`spr=0x73`, `15`f / `10`f / `6`f per pan, `ColAttr=3`, stops on holes; `SFX 0x7A`) |
| `225` | `B-Quake` / `ベータクェイク` | `6` uses: `Quake1`×2, `Quake2`×2, `Quake3`×2 | `90 / 120 / 150` Null | `82`f/throw (`anim 10` `22`f + `60`f recov) | `492`f min | `Atk23` (`spr=0x6B`->`0x21`, falls `z=48` at `-8` px/f onto `x+3`, cracks pan + `0` / vert / `+` `Fx04`, `CamShake(2,35)`, `InstantHit(0x02030019)`, next-tick despawn flash; `SFX 0x77`, `0x7E`) |
| `226` | `S-Bomb` / `シグマボム` | `9` uses: `LilBomb`×3, `CrosBomb`×3, `BigBomb`×3 | `50 / 70 / 90` Null | `82`f/throw (`anim 10` `22`f + `60`f recov; `40`f arc to `x+3`) | `738`f min | `Atk0A` (`spr=0x6E`) -> `Eff04` (`ColAttr[3]`, vertical column / five-panel cross / `3×3` square). Throw SFX `0x77`, impact SFX `0x76`. |
| `227` | `S-Sword` / `シグマソード` | `9` uses: `Sword`×3, `WideSwrd`×3, `LongSwrd`×3 | `80 / 80 / 80` Null | `29`f/swing (`anim 6` `22`f + `anim 7` `7`f + `0`f recov) | `261`f min | `Atk03` (`spr=0x6C`, `Fx07`, `Atk19(0x02010019)` `1×1` / `1×3` / `2×1`; `SFX 0x75`) |
| `228` | `S-Wave` / `シグマウェーブ` | `9` uses: `ShokWave`×3, `SoniWave`×3, `DynaWave`×3 | `60 / 80 / 100` Null | `97`f/wave (`anim 12` `32`f + `anim 13` `5`f + `60`f recov) | `873`f min | `Atk0E` (`spr=0x73`, `15`f / `10`f / `6`f per pan, `ColAttr=3`, stops on holes; `SFX 0x7A`) |
| `229` | `S-Quake` / `シグマクェイク` | `9` uses: `Quake1`×3, `Quake2`×3, `Quake3`×3 | `90 / 120 / 150` Null | `82`f/throw (`anim 10` `22`f + `60`f recov) | `738`f min | `Atk23` (drops onto `x+3`, cracks pan + `0` / vert / `+` `Fx04`, `CamShake(2,35)`, `InstantHit(0x02030019)`, next-tick despawn flash; `SFX 0x77`, `0x7E`) |

##### Exact Beta (`4` entries in `PA_3ChipTable`) & Sigma (`24` entries in `PA_5ChipTable`) Recipes

| ID | Name | Code | `PA_3` / `PA_5` Exact Ordered Ingredient Combinations (`Chip[ID]`) |
| :---: | :--- | :---: | :--- |
| `222` | `B-Bomb` | `B` | `LilBomb[7] B` + `CrosBomb[8] B` + `BigBomb[9] B` |
| `223` | `B-Sword` | `S` | `Sword[4] S` + `WideSwrd[5] S` + `LongSwrd[6] S` |
| `224` | `B-Wave` | `C` | `ShokWave[16] C` + `SoniWave[17] C` + `DynaWave[18] C` |
| `225` | `B-Quake` | `Q` | `Quake1[22] Q` + `Quake2[23] Q` + `Quake3[24] Q` |
| `226` | `S-Bomb` | `B` | All `6` ascending-tier 5-chip sequences in `B`: `LilBomb+LilBomb+CrosBomb+CrosBomb+BigBomb`; `LilBomb+LilBomb+CrosBomb+BigBomb+BigBomb`; `LilBomb+CrosBomb+CrosBomb+BigBomb+BigBomb`; `LilBomb+LilBomb+LilBomb+CrosBomb+BigBomb`; `LilBomb+CrosBomb+CrosBomb+CrosBomb+BigBomb`; `LilBomb+CrosBomb+BigBomb+BigBomb+BigBomb` |
| `227` | `S-Sword` | `S` | All `6` ascending-tier 5-chip sequences in `S`: `Sword+Sword+WideSwrd+WideSwrd+LongSwrd`; `Sword+Sword+WideSwrd+LongSwrd+LongSwrd`; `Sword+WideSwrd+WideSwrd+LongSwrd+LongSwrd`; `Sword+Sword+Sword+WideSwrd+LongSwrd`; `Sword+WideSwrd+WideSwrd+WideSwrd+LongSwrd`; `Sword+WideSwrd+LongSwrd+LongSwrd+LongSwrd` |
| `228` | `S-Wave` | `C` | All `6` ascending-tier 5-chip sequences in `C`: `ShokWave+ShokWave+SoniWave+SoniWave+DynaWave`; `ShokWave+ShokWave+SoniWave+DynaWave+DynaWave`; `ShokWave+SoniWave+SoniWave+DynaWave+DynaWave`; `ShokWave+ShokWave+ShokWave+SoniWave+DynaWave`; `ShokWave+SoniWave+SoniWave+SoniWave+DynaWave`; `ShokWave+SoniWave+DynaWave+DynaWave+DynaWave` |
| `229` | `S-Quake` | `Q` | All `6` ascending-tier 5-chip sequences in `Q`: `Quake1+Quake1+Quake2+Quake2+Quake3`; `Quake1+Quake1+Quake2+Quake3+Quake3`; `Quake1+Quake2+Quake2+Quake3+Quake3`; `Quake1+Quake1+Quake1+Quake2+Quake3`; `Quake1+Quake2+Quake2+Quake2+Quake3`; `Quake1+Quake2+Quake3+Quake3+Quake3` |

#### 3.3 `PwrCanon` (`230`, `fam=14`, `ChipPA_PwrCanon`) & Dimming PAs (`231..237`, `fam=13`)

All `8` chips share `codes=-`, `element=Null`, `rarity=0`, `library_num=255`, `unused=204`, and placeholder `ChipDescriptions`. Note `Dim` banner timings (`Dim03`, `Dim1F..Dim21`, `Dim30..Dim33` each hold `30`f banner at start with screen dim + `0x08017884` chip name).

**PwrCanon animation and hit timing (AREE / AREJ).** Count the first frame of sprite 0, animation 16 as frame 1. That pose and the arm overlay (sprite `0x80`, animation 0, packed `0x00800000`) each run for 134 frames. After 25 ticks, Act0B plays the charge cue `0xE4` (`0x0805C03A` / `0x0805BDE2`). It then waits for animation flag `0x01`, which first appears on frame 81. This triggers the shot and cue `0x74` (`0x0805C074` / `0x0805BE1C`). The last frame restores the user while Dim03 continues its 192-tick countdown.

**PwrCanon area damage.** After spawning Atk19, Atk16 writes 1 to the returned object's byte `+0x0B` (`0x08071624` / `0x08071388`). Atk19 tests this byte and calls `CollisionSet3x3` at `0x08071956` / `0x080716BA`. The single 200-damage hit therefore covers the whole square even though the packed initial attributes are `0x00010019`.

| ID | US / JP Name | `fam/sub` | `ChipTable` Atk | Dim / Actor / Atk / Fx Chain | Total Timeline, Hitboxes, `ColAttr`, Sprites & SFX | Exact Ordered Recipe(s) |
| :---: | :--- | :---: | :---: | :--- | :--- | :--- |
| `230` | `PwrCanon` / `パワードキャノン` | `fam=14, sub=0` | `200` | `ChipPA_PwrCanon` -> `Dim03_PwrCanon` -> `Act0B_PwrCanon` -> `Atk16_PwrCanonBeam` -> `Atk19_InstantHit` + `Fx00[1]` | `30`f dim banner; `Act0B` sets `anim 16` + `Atk00(0x00800000)` (`1`f) -> `25`f wait -> `SFX 0xE4` -> fires `Atk16` on animation frame 81 + `SFX 0x74` (`1`f recovery lockout on MegaMan); `Atk16` travels `1` pan/f, calls `CheckCollisionWrapper(2)`, on first solid contact spawns `200`-dmg Null `Atk19_SpawnInstantHit(attrs=0x00010019)` + `col_flag=1` + `3×3` `Fx00[1]` (`spr=0xD3`) sparks; `Dim03` holds `192`f -> `Fade(5,4)`. | 4-chip: `Shotgun[14] K` + `CrossGun[15] K` + `Spreader[10] K` + `M-Cannon[3] K` |
| `231` | `HvyStamp` / `ヘビースタンプ` | `fam=13, sub=47` | `400` | `ChipFam13` -> `Dim32_HvyStamp` (`dim=50`) -> `Act50_HvyStamp` -> `Fx00[0x31]` + `Atk19_InstantHit` | `30`f dim banner + `1`f -> hides MegaMan (`ClearPlayerVisibility`), spawns `Act50`: `30`f crouch (`anim 3`) -> `HvyStamp_SelectTarget` (highest-HP opposing enemy `enemy[+0x20]`, fallback RNG col `2..5`, row `1..3`) -> warps `z=64` px above target (`anim 27`, `Atk00(0x00B50080)`) -> `20`f hover (`anim 28`, `Atk00(0x00B50180)`) -> drops `vz=-8` px/f (`8`f) -> `CamShake(2,45)` + `SFX 0x7E` + `anim 29` + `Fx00[0x31]` (`spr=0x106`) + `Atk00(0x00B50280)` -> `20`f + `80`f hold (`anim 30`, `Atk00(0x00B50380)`) -> single-panel `400`-dmg Null `Atk19_SpawnInstantHit(0x02010019)` -> `RestorePlayerVisibility` (`Dim32` max `240`f). | 4-chip: `Gaia1[127] C` + `Gaia2[128] C` + `Gaia3[129] C` + `Quake3[24] C` |
| `232` | `BgStrait` / `ビッグストレート` | `fam=13, sub=30` | `250` | `ChipFam13` -> `Dim1F_BgStrait` (`dim=31`) -> `Act31_BgStrait` -> `Atk41_BgStraitPunch` + `Atk19_InstantHit` | `30`f dim banner -> `Act31` (`96`f wait): `anim 38` (`30`f, keyframe at `10`f) + `Atk00(0x00950000)`; checks `(x+dir, y)` `PanelFlags & 0x00180000`, fires `250`-dmg Null `Atk19_SpawnInstantHit(0x00010001)` + chained `Atk41` (`SFX 0xBD`, `spr=0x95`, `anim 1`, `ColAttr=1`) advancing `1` pan/`4`f (`18`f per fist) across entire row. | 3-chip: `GutsPnch[28] B` + `IcePunch[29] B` + `Dash[31] B` |
| `233` | `BloodSuk` / `ブラッドレイン` | `fam=13, sub=48` | `200` | `ChipFam13` -> `Dim33_BloodSuk` (`dim=51`) -> `Act51_BloodSuk` -> `3× Atk5A_BloodSukRain` + `Atk19_InstantHit` | `30`f dim banner + `1`f -> hides MegaMan -> `Act51`: `30`f pose (`anim 15`, `Atk00(0x00B80000)`) -> spawns `3` `Atk5A` curtains (`spr=0xB8`, `(x+dir, y=1,2,3)`, `4*dir` px/f) + `SFX 0x94`; each finding an opposing actor sets `gDimController[+0x02]=1`, flickers `30`f, spawns `200`-dmg Null `Atk19_SpawnInstantHit(0x02010019)` (`ColAttr=1`); after `80`f `Act51` restores player and `Dim33` heals caster **`200` HP** (`HealActorHP`) iff `gDimController[+0x02] != 0`. | 4-chip: `Drain1[121] A` + `Drain2[122] A` + `Drain3[123] A` + `Wave[133] A` |
| `234` | `Storm` / `デスストーム` | `fam=13, sub=32` | `200` | `ChipFam13` -> `Dim21_Storm` (`dim=33`) -> `Act36_Storm` -> `Fx00[0x2A]` + `Storm_AllEnemyHit` (`Atk19_InstantHit`) | `30`f dim banner -> `Act36` (`192`f wait): `anim 31/33/34` (`Atk00(0x00B40400/600/700)`), `120`f wind barrage spawning `Fx00[0x2A]` (`spr=0xAC`) every `2`f + `SFX 0xC9` every `20`f -> `Storm_AllEnemyHit` (`0x08068CCC`) scans all opposing actors' panels and spawns `200`-dmg Null `Atk19_SpawnInstantHit(0x02010019)` on each. | 4-chip: `Typhoon[40] G` + `Huricane[41] G` + `Cyclone[42] G` + `Repair[88] G` |
| `235` | `GtsShoot` / `ガッツシュート` | `fam=13, sub=31` | `500` | `ChipFam13` -> `Dim20_GtsShoot` (`dim=32`) -> `Act32` + `Act33` -> `Atk19_InstantHit` + `Fx00[0xD]` | `30`f dim banner -> `SFX 0xDE` + `Act32` GutsMan (`spr=34`) + `Act33` MegaMan (`spr=0`) (`192`f wait): `60`f throw windup -> MegaMan launches across row at `6*dir` px/f (`anim 36/37`, `Atk00(0x00C40020)`, `SFX 0x94`) until hitting opposing-actor panel (`PanelGrid & (0x100000>>side)`), spawning `500`-dmg Null `Atk19_SpawnInstantHit(0x00010019)` + `Fx00[0xD]` (`spr=0x7F`) + `SFX 0x76` -> `RestorePlayerVisibility`. | 3-chip (`GutsMan` V1/V2/V3): `MetGuard[34] G` + `Dash[31] G` + `GutsMan[163] G`; `MetGuard[34] G` + `Dash[31] G` + `GutsMan2[164] G`; `MetGuard[34] G` + `Dash[31] G` + `GutsMan3[165] G` |
| `236` | `LifeSavr` / `ライフセーバー` | `fam=13, sub=45` | `0` | `ChipFam13` -> `Dim30_LifeSavr` (`dim=48`) -> `Act4D_LifeSavrRoll` -> `Fx00[0x2E/0x2F]` + `Fx00[0x10/0xE]` | `30`f dim banner -> `SFX 0xDE` + `Act4D` Roll (`spr=99` at `(-20*dir,-1,-1)` px + `Fx00[0x10]` `spr=0xE7 anim=1`) (`252`f until exit): `40`f + `anim 5` `30`f -> `Fx00[0x2E]` (`spr=183 anim=0`, `14`f heart) -> `Fx00[0x2F]` (`spr=183 anim=1`) + **`HealActorHP(caster, max_hp)` (full heal)** + `Fx00[0xE]` (`spr=0xE6`) + `SFX 0x72` -> `100`f -> `anim 6` `40`f + `20`f -> **`Act00_SetInvis(1800)` (`30`s Type-1 Invis) + `SFX 0x91`** (**no Barrier or Aura**). | 3-chip (`Roll` V1/V2/V3): `Barrier[147] R` + `AquaAura[85] R` + `Roll[160] R`; `Barrier[147] R` + `AquaAura[85] R` + `Roll2[161] R`; `Barrier[147] R` + `AquaAura[85] R` + `Roll3[162] R` |
| `237` | `2xHero` / `ダブルヒーロー` | `fam=13, sub=46` | `400` | `ChipFam13` -> `Dim31_2xHero` (`dim=49`) -> `Act4E` + `Act4F` -> `Atk0B` + `Fx00[0x30]` + `Fx00[1]` + `2xHero_AllEnemyHit` | `30`f dim banner + `ClearPlayerVisibility` + `30`f -> `SFX 0xDE` + `Act4E` (MegaMan `+10*dir,+6`) + `Act4F` (ProtoMan `spr=72`, `-10*dir,-6`): `60`f wait -> `96`f `Atk0B` charge (`SFX 0xD3`, then `0xD4` every `10`f after `40`f) -> [35 shot cycles and ten slash cycles](notes/program-advances.md) (`Fx00[1]` and `Fx00[0x30]`) -> `2xHero_AllEnemyHit` (`0x0806E862`) spawns one `400`-dmg Null `Atk19` per enemy. | 4-chip (`ProtoMan` V1/V2/V3): `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMan[166] B`; `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMn2[167] B`; `FtrSword[30] B` + `KngtSwrd[32] B` + `HeroSwrd[33] B` + `ProtoMn3[168] B` |

#### 3.4 Detailed Dimming PA Mechanics Notes (`230..237`)

See the [measured timelines and effect variants](notes/program-advances.md) for both GBA builds.

- **`LifeSavr` (`236`) vs In-Game Legend**: Even though `LifeSavr` requires `Barrier R + AquaAura R + Roll R`, `Dim30_LifeSavr` (`0x0809B81C`) + `Act4D_LifeSavrRoll` (`0x0806E374`) contain **zero** calls to `Act00_SetBarrierOrAura` (`0x08057448`); instead `Act4D` heals MegaMan to full (`max_hp`) and `Dim30` activates `1800` frames (`30`s) of Type-1 Invis (`0x08057488`), which persists through subsequent weapon/chip attacks.
- **`BloodSuk` (`233`) Conditional Drain**: [Atk5A checks the opposing actor bit](notes/program-advances.md#actor-masks-and-bloodsuk) before damage intake. Contact sets `gDimController[2]`, flickers for `30`f and spawns a `200`-dmg `Atk19`. `Dim33` heals the caster `200` HP once on contact, even with Barrier or Invis. Crossing only empty opposing panels does not heal.
- **`2xHero` (`237`), `Storm` (`234`), `HvyStamp` (`231`) Targeting**: `2xHero` and `Storm` scan enemy slots via enemy-panel helpers (`0x0806E862` / `0x08068CCC`) and spawn single `400`- / `200`-dmg `Atk19` (`ColAttr=1/2`) hits on every occupied opposing panel after their cosmetic barrages (`Fx00[0x30]`+`Fx00[1]` / `Fx00[0x2A]`). `HvyStamp` (`HvyStamp_SelectTarget` `0x0806EDE0`) picks the living enemy with highest HP (`enemy[+0x20]`) — or a random column `2..5`, row `1..3` if none — and slams that single panel for `400` dmg.
- **`BgStrait` (`232`) & `GtsShoot` (`235`) Row Collision**: `BgStrait` punches immediately in front via `PanelFlags & 0x00180000` (`Atk19(0x00010001)` `250` dmg) and chains `Atk41` across every panel in the row at `1` panel/`4`f. `GtsShoot` propels `Act33` at `6*dir` px/f across the caster's row until `PanelGrid & (0x100000 >> side)` detects an opposing actor, dealing `500` dmg once and stopping.

---

### 4. Unused `family_idx == 63` (`XX`) Slots (`26` Chips)

- **Execution & UI Behavior**:
  - **In Battle (`Act00_ChipLaunch` `AREE 0x08058AEE` / `AREJ 0x08058896`)**: If any of these `26` chips is force-injected into a folder/hand and activated, `GetChipData` returns `ChipData[+0x06] == 0xFF` (`family_idx == 63`), `cmp r1, #0xFF` triggers the early abort at `0x08058B1E` (`obj[+0x6C] &= ~0x18`), consuming the slot without dispatching `Act00_DispatchChipAction` (preventing out-of-bounds reads past entry `29` of `gMegaManChipActionJumpTable`).
  - **In Menus / Library / Chip Trader**: All `26` share `codes = -` (`0xFF*5`), `element = 0 (Null)`, `family_raw = 0xFF` (`family_idx = 63`), `subfamily = 0`, `rarity = 255` (`0xFF`), `library_num = 255` (`0xFF`), `sort_key = 0`, `unused = 204` (`0x00CC`), shared blank art (`0x08647AFC` US / `0x08645C54` JP), shared dummy palette (`0x08696DFC` US / `0x08694F54` JP), US `ChipNames` string `76 76 E7` (`"XX"`), JP `ChipNames` string `"あき"` (`93 99 E7` in `AREJ`, distinct per-slot archive offsets), and unique dummy `ChipDescriptions` (`67 62 00 <u16> E7` in both ROMs). Library/Collection/ChipTrader checks (`0x0807D9FE`, `0x0807DA70`, `0x0801B84C`, `0x08020504`) skip any entry with `rarity == 0xFF`.
  - **Notable Residual Data**: Twelve `XX` slots retain non-zero legacy `attack` values (`77` has `10`; `36, 48, 53, 54, 56, 57, 66, 75, 78, 200, 201` have `60`), and every `XX` slot still points to its own unique `icon_ptr` address.

| ID | Hex | US / JP Name | `codes` | `elem` | `fam / sub` | `rar / lib` | `attack` | `unused` | `icon_ptr` (`AREE`) | `ChipNames` Offset (`AREE`/`AREJ`) | `ChipDescriptions` Placeholder (`AREE`) |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :--- |
| `35` | `0x23` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x086397B4` | `0x03B0` / `0x038F` | `0x060D` (`6762000304e7`) |
| `36` | `0x24` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x08639834` | `0x03B7` / `0x0396` | `0x0617` (`6762000305e7`) |
| `47` | `0x2F` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x08639DB4` | `0x043E` / `0x040F` | `0x074A` (`6762000364e7`) |
| `48` | `0x30` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x08639E34` | `0x0445` / `0x0416` | `0x0754` (`6762000401e7`) |
| `53` | `0x35` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863A0B4` | `0x047E` / `0x0451` | `0x07CE` (`6762000406e7`) |
| `54` | `0x36` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863A134` | `0x0485` / `0x0458` | `0x07D8` (`6762000407e7`) |
| `56` | `0x38` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863A234` | `0x0499` / `0x046C` | `0x0808` (`6762000409e7`) |
| `57` | `0x39` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863A2B4` | `0x04A0` / `0x0473` | `0x0812` (`676200040ae7`) |
| `66` | `0x42` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863A734` | `0x0509` / `0x04D1` | `0x0914` (`6762000503e7`) |
| `75` | `0x4B` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863ABB4` | `0x0574` / `0x053C` | `0x09AA` (`6762000560e7`) |
| `77` | `0x4D` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `10` | `204 (0xCC)` | `0x0863ACB4` | `0x0585` / `0x054F` | `0x09D8` (`6762000562e7`) |
| `78` | `0x4E` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863AD34` | `0x058C` / `0x0556` | `0x09E2` (`6762000563e7`) |
| `81` | `0x51` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863AEB4` | `0x05AB` / `0x0573` | `0x0A28` (`6762000602e7`) |
| `89` | `0x59` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863B2B4` | `0x0609` / `0x05CA` | `0x0B1A` (`676200060ae7`) |
| `90` | `0x5A` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863B334` | `0x0610` / `0x05D1` | `0x0B24` (`676200065fe7`) |
| `96` | `0x60` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863B634` | `0x0654` / `0x0611` | `0x0BD4` (`6762000701e7`) |
| `104` | `0x68` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863BA34` | `0x06B0` / `0x066C` | `0x0CAB` (`6762000709e7`) |
| `120` | `0x78` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863C234` | `0x0777` / `0x0728` | `0x0E96` (`6762000809e7`) |
| `143` | `0x8F` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863CDB4` | `0x0879` / `0x082D` | `0x1169` (`6762000964e7`) |
| `154` | `0x9A` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863D334` | `0x08FB` / `0x08A5` | `0x1289` (`6762000a5fe7`) |
| `155` | `0x9B` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863D3B4` | `0x0902` / `0x08AC` | `0x1293` (`6762000a60e7`) |
| `156` | `0x9C` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863D434` | `0x0909` / `0x08B3` | `0x129D` (`6762000a61e7`) |
| `200` | `0xC8` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863EA34` | `0x0B28` / `0x0AAB` | `0x1814` (`6762006109e7`) |
| `201` | `0xC9` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `60` | `204 (0xCC)` | `0x0863EAB4` | `0x0B2F` / `0x0AB2` | `0x181E` (`676200610ae7`) |
| `238` | `0xEE` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863FD34` | `0x0CF3` / `0x0C6C` | `0x1990` (`6762006363e7`) |
| `239` | `0xEF` | `XX` / `あき` | `-` | `Null` | `63 (0xFF) / 0` | `255 / 255` | `0` | `204 (0xCC)` | `0x0863FDB4` | `0x0CFA` / `0x0C73` | `0x199A` (`6762006364e7`) |

---

