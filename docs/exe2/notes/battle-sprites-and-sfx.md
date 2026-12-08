# EXE2 Battle Sprites, Visual Flags & SFX Ground Truth (`AE2E`)

Verified directly from `AE2E` (`Mega Man Battle Network 2`, US) Thumb disassembly and archive headers.

## 1. Sprite Category Boundaries

All battle actors, attacks, and effects load exclusively from categories `00`, `04`, `08`, `0c`, `10`, and `14`:

- `00-*`: Battle MegaMan (`00-00`).
- `04-*`: Viruses and virus-based chip summons (e.g. `04-11` Quake kettle, `04-13` Remobit, `04-16` LineOut, `04-19` Satellite, `04-23` WindBox, `04-24` Catcher UFO, `04-27` LavaDrag).
- `08-*`: Navis and Gospel (`08-00` AirMan .. `08-12` Bass; `08-07` Gospel).
- `0c-*`: Weapon attachments, barriers, traps, and chip objects (`0c-00` Sword, `0c-01` Cannon, `0c-02` Bomb, `0c-03` Guard shield, `0c-04` Barrier, `0c-06` Mettaur pickaxe, `0c-09` Sword slash arc, `0c-1f` Mine, `0c-21` GtsShoot trail, `0c-22` Invis flash, `0c-2c` MagBomb field, `0c-33` Sensor pulse, `0c-39` GodStone, `0c-3c` OldWood).
- `10-*`: Projectiles, Navi attacks, and obstacles (`10-0b` Spice bloom, `10-45` Bass charge, `10-52` BigHeart, `10-60` Gospel breath).
- `14-*`: Shared battle effects (`14-00` Explosion, `14-01` Small puff, `14-02` Hit sparks, `14-04` Cannon spark, `14-06` Napalm explosion, `14-08` Charge glow, `14-09` AntiDmg decoy doll, `14-0a` Weakness/cut-in marker, `14-0e` Warp beam, `14-0f` Navi deletion burst, `14-14` Thunder bolt, `14-16` Mine blast).
- `18-*` and `1c-*`: Overworld characters, cutscenes, and map props (handlers call map-priority setup `0x0801E4A8`). No battle chip or Navi uses `1c-*`.

## 2. Embedded Sprite Visual Rules (`0x08002048..0x080025FE`)

- **Part-0 Palette Nibble (`SpriteStep` `0x080020A4`, specifically `0x0800212C`)**: When loading a frame, the sprite engine reads `part0[+4] >> 4` and applies it as the palette offset. Across EXE2's 406 battle archives, 41 sprites rely on non-zero frame-0 part-0 palette nibbles (including `0c-03` Guard shield, `10-0e` Cube, `10-4c` PlanetMan planets, `14-02` Hit sparks, and `14-08` Charge glow).
- **Shadow Bits (`sprite[+0x03]`)**:
  - `SpriteHasShadow` (`0x08002378`): `+0x03 |= 0x04; &= ~0x08`. Draws Part 0 on the ground plane (`z = 0`) as a shadow oval while drawing Parts `1..N` at `(x, y, z)`.
  - `SpriteNoShadow` (`0x0800259C`): `+0x03 |= 0x08; &= ~0x04`. Draws ALL parts `0..N` together at `(x, y, z)`. Mandatory for 1-part sprites and shadowless actors (`Act2A` SnakeMan, `Act57` Gospel, `Act58` LavaDrag, `Atk03` Bomb, `Atk0A` Meteor, `Atk1D` BoxingGlove, `Atk24` Needle, `Atk27` TreeBom seed, `Atk2A` AirGust, `Atk2D` WindBox, `Atk32` LineOut, `Atk33` Satellite, `Atk3C` AirMan tornado, `Atk3D` ShadowMan shuriken, `Atk48` SnakeMan snake, `Atk5C` Vortex, `Atk68` Bass explosion, `Atk76` FireRat, `Atk78` Mine, `Atk84` GateMan portal, `Atk86/87` Prism, `Atk8E` Napalm shell, `Eff1E` Roll/BigHeart).
  - `SpriteHideShadow` (`0x08002390`): `+0x03 &= ~0x0C`. Suppresses Part 0 entirely; only valid when Part 0 is a ground shadow oval that should be hidden temporarily.
- **ColorShader (`SpriteSetColorShader` `0x08002468`)**: `Act57_Gospel` (`0x080A4BBC`) tints `08-07` via additive RGB555 words at `0x080A4C60`:
  - Fire: `0x0008`, Aqua: `0x2000`, Elec: `0x0108`, Wood: `0x0100`, Darkness: `0x0000`.
- **Gospel Breath (`Atk96` `0x080B9564`)**: Loads `10-60` with `SpriteNoShadow`, selects palette via `0x080B9618` (`pal 0` Fire orange, `pal 1` Aqua ice-blue, `pal 2` Elec yellow, `pal 3` Wood green, `pal 4` Darkness purple). Cascading `1-3-3` cone (`3`f per column): `col 0` (`1×1`, `z=0`) plays `anim 0` (`6E`) -> `anim 1` (`8L`, `180`f) -> `anim 2` (`8E`); `col 1..2` (`1×3`, `z=-10`) play `anim 3` (`8L`, `180`f) -> `anim 4` (`8E`). `Act57` cycles head/body palettes `0..5` every `8`f (`0x080A4EDC`), opens mouth `anim 3` (`40E`), plays `SFX 0x82` every `15`f (`0x080A4B94`), closes `anim 5` (`30`f), and mosaic-vanishes `15`f.
- **Barrier vs Aura Depth Ordering (`Effect2A_BarrierVisual` `0x080BD72C`, `gBarrierVisualTable` `0x080BD64C`)**:
  - Battle draw order (`0x08003F6C..0x08003F78`) queues Pool 1 (`0x08002F38`) before Pool 4 (`0x080036A0`), and OAM bucket insertion (`0x0801C9FC..0x0801CA2A`) pushes parts LIFO to the bucket head (lower OAM index = in front).
  - Rows `0..3` (`0c-04` Barrier, `0c-1c` BblWrap, `0c-1d` LeafShld): `+0x03 = 0`, `+0x06 = 0` -> `y = owner.y`, `z = owner.z` (drawn **in front of** MegaMan).
  - Rows `4..10` (`0c-1a` Elemental Auras & `LifeAur1..3`): `+0x03 = -4`, `+0x06 = 1` -> `0x080BD7C8..0x080BD7D2` executes `y -= 1; z += 1`, giving `y = owner.y - 1`, `z = owner.z - 3` (drawn **behind** MegaMan).
  - `0x080BD7FC..0x080BD80E` mirrors bit `0x02` (`VISIBLE`) from `owner` to the barrier effect.
- **Horizontal Flip Polarity (`SpriteSetFlip` `0x0800252A`)**:
  - `08-*` boss Navis face left in their archives and pass `alliance ^ 1` (`eor r0, #1`). Left-facing virus/object/projectile archives that also pass `alliance ^ 1` (`eor r0, #1` or `1 - alliance`) include: `04-11` Quake kettle (`0x080A61D6`), `04-13` Remobit (`0x080B4250`), `04-19` Satellite (`0x080ABE10`), `04-27` LavaDrag (`0x080A4F5E`), `0c-31` Lance (`0x080B57B2`), `0c-39` GodStone (`0x080A5698`), `0c-3c` OldWood (`0x080A5884`), `10-00` Shockwave (`0x080ACDAA`), `10-02` RainCloud (`0x080AF688`), `10-07` Meteor (`0x080A6A02`), `10-18` HeatMan pillar (`0x080AFA7A`), `10-32` PharaohRatton (`0x080B0192`), `10-3d` PharaohCoffin (`0x080B18E2`), `10-40` PharaohLaser, `10-43` Kunai (`0x080B482E`), `10-45` BassCharge, `10-47` BassExplosion (`0x080B36BC`), `10-49` FreezeIcicle, `10-55` GateSoldier (`0x080B6B66`), `10-57` GateCannon (`0x080B7346`), `10-5d` NapalmShell (`0x080B8602`), and `10-60` GospelBreath.
  - Right-facing archives pass `alliance` directly (no XOR): `00-00` MegaMan (`0x08085024`, `0x080A1F3A`, `0x080B833C`), `10-2d` Roll (`0x080AC97E`), `0c-13` Punch PA rocket fist (`0x080B84E0`), `0c-15` bow & Needles/Trident/Arrows PA (`0x080A9C18` rows `3..7`, `0x080A9CC4`: `0..2` bow draw/fire/retract, `3..6` projectiles), `0c-2f` CrsShld (`0x080AF220`), `0c-30` FireRat (`0x080B54BE`), `0c-32` Sensor (`0x080B6244`), `10-24` virus Needler (`gAtk24LinearShotTable[0..2]`), and `Atk1D` BoxingGlove (`0x080A8EE2`).
  - **Unmirrored Countdown Digits (`SpriteNoMirrorFlip` `0x080AA7C2`)**: `Atk29_TimeBomb` (`10-05` TimeBom1..3, `0c-29` TimeBom+) disables horizontal mirroring on Console 1 so digits `3, 2, 1` never mirror, and never calls `SpriteSetPalette` (`pal 0` for all tiers; `10-05` only has `2` palettes `0..1`).
  - **Ratton Palette Bank (`Atk55` `0x080AFE50`, `0x080AFED4`)**: `10-0d` has only `1` animation (`anim 0`) and `3` palette banks (`pal 0..2`) for Ratton1..3 / Z-Raton1..3 / O-Raton1..3.
- **GateMan (`Act4C` `0x080A173C`, `Atk82` `0x080B6B14`) & Gater PA (`Act4E` `0x080A1BC4`, `Act4F` `0x080A1EC0`, `Atk88` `0x080B7A8C`)**:
  - `Act4C_GateMan` (`08-0e`): warps in with `anim 4` (5f) -> `anim 0`, opens chest with `anim 5` (8f, `SFX 0x113`), waits 6f + 1f, dispatches 3/4/5 `Atk82` soldiers every `20`f, waits `30`f, closes chest with `anim 7` (8f), waits `30`f, and leaves.
  - `Atk82_GateManSoldier` (`10-55`, `flip = 1 - alliance`): Phase 0 plays `anim 0` (`32`f jump-out, `SpriteNoShadow`, `SFX 0x81` at tick `16`) stationary on GateMan's panel; Phase 1 switches to `anim 1` (`SpriteHasShadow`) and marches at `4.0 px/f` (`0x04_0000`, `0x080B6CF8 + sub*4` for chip `sub = 3..5`).
  - `Act4E_GaterGateMan` + `Act4F_GaterMegaMan`: `3` synced waves (`3 × 3 = 9` creatures). Each wave, MegaMan (`00-00`) plays `anim 40` (`0x28`, `30`f push pose) and signals GateMan at tick `5`; GateMan opens chest (`anim 5`, `8`f, `SFX 0x113`), spawns `3` `Atk88` creatures `4`f apart, holds `10`f, closes chest (`anim 7`, `8`f), and returns to `anim 0`.
  - `Atk88_GaterCreature` (`0x080B7A6C` table): entry `0` (`0c-09:0`) has `flip_xor = 0`, entries `1..7` (`10-55:1`, `10-39:0`, `10-15:0`, `10-38:13`, `14-09:0`, `10-33:0`, `10-4f:0`) have `flip_xor = 1`. Velocity is normalized 2D Euclidean `10.0 px/f` (`0x000A0000`) via `atan2` (`0x08000DA0`) + `(cos, sin)` (`0x08000DE4`).
- **Wind / Fan Box (`Atk2D_WindBox` `0x080AAE64` + `Eff 0x1C` `0x080BC64E` + `Atk2A_AirGust` `0x080AAA38`)**:
  - `Atk2D_WindBox` (`04-23`, pal `0` Wind / `1` Fan, `flip = alliance ^ 1`) starts on `anim 0`, plays `SFX 0xEF`, spawns `Eff 0x1C` (`sub = 1`, `0x080BC648[1]` = `10-2c` airflow cone, `anim 0` 18f loop, `SpriteNoShadow`, `flip = alliance ^ 1`) attached to the box, then switches to `anim 1` and cycles rows `3 -> 2 -> 1` every `12`f.
  - `0x080AB068` (`0x080AB0C4` mask table `[0x20, 0x00, 0x00, 0x20]`) spawns `Atk2A_AirGust` (`10-31`, `anim 0`, `SpriteNoShadow`, `flip = alliance`, `z = 0`, `10.0 px/f`) **only** on the opponent's area (front-most enemy panel for `Wind`; farthest unobstructed enemy panel for `Fan`).
- **HeatMan (`Act30_HeatMan` `0x08098D34`, `Atk50_HeatManBackFlame` `0x080AF374`, `Atk53_HeatManFlamePillar` `0x080AFA08`)**:
  - `Act30_HeatMan` (`08-09`, `SpriteHasShadow`, `flip = alliance ^ 1`) spawns `Atk50_HeatManBackFlame` (`10-17`, `SpriteNoShadow`, `flip = alliance ^ 1`) in init (`0x08098D84`); `Atk50` mirrors HeatMan's `visible`, `(x, y, z)`, and `anim` every frame (`anim 0` 10t loop idle flame, `anim 3` 86t attack flame).
  - During attack (`0x08098E60`), HeatMan plays `anim 3` (`86`t), spawns `Atk53` at tick `17` (`0x11`) on `(x + dir, y)`, returns to `anim 0` once `anim 3` completes, and holds `50`f (`0x32`).
  - `Atk53_HeatManFlamePillar` (`10-18`, `SpriteHasShadow`, `flip = 1 - alliance`, `SFX 0x80`) cycles `anim 0` (`3`f rise) -> `anim 1` (`50`f burn) -> `anim 2` (`3`f shrink), propagating `1 -> 3 -> 3` every `10`f across solid panels.
- **GutsMan (`Act1C_GutsMan` `0x08093044`, `Atk39_GutsShockwave` `0x080ACD40`)**:
  - `Act1C_GutsMan` (`08-0c`, `SpriteHasShadow`, `flip = alliance ^ 1`) plays `anim 4` (`7`f appear) -> `anim 0` (`30`f) -> `anim 5` (`49`f punch, triggering waves + `SFX 0x7E` + `45`f shake at tick `25` / `0x19`) -> `15`f wait -> `anim 6` (`60`f post-punch flex).
  - `Atk39_GutsShockwave` (`10-00` `anim 1`, `21`t loop, `SpriteNoShadow`) passes **`flip = alliance ^ 1`** (`0x080ACDA4..0x080ACDAA`, `eor r0, r1`).
- **ShadowMan (`Act20_ShadowManClone` `0x08093964`, `Atk3D_ShadowShuriken` `0x080AD494`) & BodyGrd (`Act4A` `0x080A0BB4`, `Atk23_ShadowShuriken` `0x080A9A84`)**:
  - `Act20_ShadowManClone` (`08-03`, `SpriteHasShadow`, `flip = alliance ^ 1`, `z = 48`) plays `anim 4` (`6`f appear) -> `anim 0` -> `anim 5` (throw) and spawns `Atk3D` `5`f later (`0x08093A8E`) with `SFX 0xB7`.
  - `Atk3D_ShadowShuriken` (`0x080AD5CE`) anchors directly at the **target panel `(tx, ty)` with `z = 0`** (NOT at ShadowMan's `z = 48` back-column panel), loads `10-1c` (`SpriteNoShadow`, `flip = alliance ^ 1`), stays hidden for `3`f (`timer 10 -> 7`), then reveals `anim 0` (whose built-in sprite parts fall diagonally from `(48, -92)` to `(-18, -26)` while Part 0 sits at `(-8, -4)` on ground) before embedding (`anim 1`, `30`f, `SFX 0x7B`). `Atk23` (`BodyGrd`) likewise passes `flip = 1 - alliance` (`0x080A9ACE`).
  - `Act4A_BodyGuardShadowMan` (`08-03`) stands `+20*dir` px ahead of MegaMan (user stays), plays `anim 4` (`6E`, `SFX 0xDE`) -> `anim 0` (`30+60`f) -> `anim 3` (`6E`, `SFX 0x91`) -> `15`f wait, **releases dimming** (`[r5+0x4C] = 0`), then rains `18` real-time `Atk23` shurikens (`run_while_dimmed = false`, `15`f highlight drop -> `2`f active / `30`f stuck / `60`f blink).
  - `Act2D_KnightMan` (`08-04`, `0x08097B38`): spawns `Atk4A_KnightBallIdle` (`10-38`, `SpriteNoShadow`, mirrors `anim`, `dy=dz=-1` while `obj[+0xC]!=0`), drops from `z=100` under `g=0.25 px/f²` (`28`f) -> `anim 12` (`SFX 0x7E`, shake `(1,15)`, `30`f pause) -> `anim 7` (`10E`) + `30`f hold -> `anim 8` (`SFX 0x7F`, `Atk4D` `26`f orbit) -> `anim 9` (`60`f recovery) -> `anim 10` (`6E`) -> `anim 11` upward leap (`z += 8 px/f` to `z > 140`) + `30`f wait.
- **Synced Multi-Part Navi Companions & Attack Animations**:
  - `Act22_ToadMan` (`08-0a`, `0x08093DD4`): spawns `Atk3F` (`10-28` lilypad, `SpriteNoShadow`, `flip = alliance`, `dy = -1, dz = -1`, fixed `anim 0`); plays `anim 4` (`3`f appear) -> `anim 0` -> `anim 7` (`9`f) -> `anim 8` (singing loop) -> `anim 9` (`8`f).
  - `Act38_ThunderMan` (`08-0b`, `0x0809B474`): spawns `Atk9B` (`10-44` cloud, `SpriteNoShadow`, `flip = alliance ^ 1`, `dy = -1, dz = -1`, mirrors `anim`); plays `anim 0` -> `anim 3` (`5`f) -> `anim 4` (lightning cast loop) -> `anim 5` (`5`f).
  - `Act2A_SnakeMan` (`08-08`, `0x080965C8`): spawns `Atk40` (`10-21` pot, `SpriteHasShadow`, `flip = alliance ^ 1`, `dy = -1`, fixed `anim 0`); plays `anim 4` (`6`f appear) -> `anim 0` -> `anim 3` (`6`f duck) -> `anim 8` (`5`f emerge) -> `anim 9` (gatling loop) -> `anim 10` (`5`f retract).
  - `Act54_NapalmMan` (`08-10`, `0x080A343C`): plays `anim 4` (`5`f appear) -> `anim 0` -> `anim 7` (`20`f aim) -> `anim 8` (`15`f shell launch, retriggered per shell).
  - `Act3F_Bass` (`08-12`, `0x0809D984`) & `Act59_DarknessBass` (`0x080A518C`): spawn `Atk9D` (`10-46` cape, `SpriteNoShadow`, `flip = alliance ^ 1`, mirrors `anim`); `Act3F` (`0x0809DABC..0x0809DBBC`) plays `anim 4` (`4`f) -> `anim 0` -> `anim 5` (`9`f) until complete -> spawns `Eff2E_BassCharge` (`0x080BDAD8`, `10-45 anim 0`, `pal = byte4` = `0`, `SpriteNoShadow`, `flip = alliance ^ 1`, tracks owner pos at `z = 0`, `byte5 = 1`, frees when `owner[+0x4C] == 0`) for `60`f charge (`SFX 0x8F` at `t = 0, 34`) -> `anim 7` (`15`f) -> `8`f delay -> `20` `Atk68_BassExplosionWave` shots (`0x080B3658`, `anim 8`, `SFX 0xE0` once/shot; each wave respawns fresh `10-47 anim 1` at `x + dir` every `7`f with `Eff00[0x0D]` / `14-02 anim 8` hit spark); `Act59` plays `anim 4` -> `anim 0` -> `anim 11` (swoop strike).
  - `Act57_GospelSummon` (`08-07`, `0x080A4BBC`): spawns `3` `Atk92` body parts via `0x080B8E48` (`sub = 0 -> 10-59` `SpriteNoShadow`, `sub = 1 -> 10-58` `SpriteHasShadow`, `sub = 2 -> 10-5a` `SpriteNoShadow`), all spawned with `byte5 = 1` so `0x080B8F18` sets `dy = dz = -(1 + byte5) = -2`, `flip = alliance ^ 1`, mirroring `anim`, `palette`, and `color_shader`.
  - `BattleIsOver` (`0x08010F06`): dimming summon attacks spawned with `byte5 != 0` (`Atk92`, `Atk96`, `Atk68`, `Act59` intro/breath) skip the `BattleIsOver` abort check so lethal dimming choreography finishes cleanly; `Act59_DarknessBassFindTarget` (`0x080A54FC`) checks `0x08010F06` after Gospel vanishes and returns `0xFF` so Darkness Bass does not dive into an ended battle.
  - `Act3C_PharaohMan` (`08-11`, `0x0809C78C`) & `Act47_PlanetMan` (`08-0f`, `0x0809FDE8`): use only `anim 0` (`54`t / `68`t looping hover) throughout their summon sequences.

## 3. Selected Verified `gEffect00SpriteTable` (`0x080BA1CC`) Entries

4-byte stride `{group, index, anim, pad}`:

| Index | Sprite | Anim | ROM Steps | Usage |
| :--- | :--- | :---: | :---: | :--- |
| `0x00` | `14-00` | `0` | `29` | Standard explosion |
| `0x01` | `14-01` | `0` | `16` | Small puff (white) |
| `0x02` | `14-01` | `1` | `16` | Small puff (smoke; PanlOut break puff) |
| `0x03` | `14-02` | `0` | `6` | Uncharged Buster / plain hit spark (`Atk01[1]`) |
| `0x04` | `14-03` | `0` | `12` | Spreader / half-charge burst (`Atk01[2]`, `Atk02[0]`) |
| `0x05` | `14-03` | `1` | `12` | 5× Charged MegaBuster hit starburst (`Atk01[3]`, `Act51`) |
| `0x06` / `0x2B` | `14-02` | `1` | `11` | Heavy / AreaGrab / Guard tink spark (`Atk09`, `0x0800122C`) |
| `0x07` | `14-02` | `4` | `13` | Elec elemental hit spark (`0x08001216`: `elem 1 + 6`) |
| `0x08` | `14-02` | `2` | `18` | Fire elemental hit spark (`0x08001216`: `elem 2 + 6`) |
| `0x09` | `14-02` | `3` | `14` | Aqua elemental hit spark (`0x08001216`: `elem 3 + 6`) |
| `0x0A` | `14-02` | `5` | `16` | Wood elemental hit spark (`0x08001216`: `elem 4 + 6`) |
| `0x0B` / `0x40` | `14-02` | `6` | `17` | Paralyze / stun electric spark |
| `0x0C` / `0x41` | `14-02` | `7` | `24` | Curse / trap `!` mark |
| `0x0D` | `14-02` | `8` | `5` | Break / Shockwave / Hammer / PanlOut / Yo-Yo / CutMan impact spark |
| `0x0F` | `14-04` | `0` | `26` | Cannon impact spark (`Atk01[0]`) |
| `0x11` | `0c-01` | `1` | `28` | Cannon muzzle flash |
| `0x12` | `0c-23` | `0` | `7` | Spreader / Bubbler muzzle flash |
| `0x13` | `0c-05` | `0` | `16` | Recovery sparkle |
| `0x14..0x19` | `14-0e` | `0..5` | `4` | Warp beams (`0/1` Navi, `2/3` StepSwrd, `4/5` spawn) |
| `0x1A` | `0c-08` | `0` | `26` | Bubbler water burst |
| `0x1B` | `0c-07` | `0` | `36` | HeatShot / TreeBom pillar |
| `0x1C` | `14-0f` | `0` | `22` | MegaMan / Navi deletion burst |
| `0x20` | `14-06` | `0` | `19` | Napalm / Meteor explosion |
| `0x22` | `14-0a` | `0` | `18` | Weakness / chip-break / cut-in marker |
| `0x25` | `14-00` | `1` | `8` | UltraBmb cascading ring explosion (`Atk3A`) |
| `0x2F` | `0c-22` | `0` | `12` | Invis activation flash |
| `0x37` | `10-0b` | `0` | `15` | Spice spore bloom |
| `0x3A` / `0x3B` | `0c-2c` | `0` / `1` | `9` / `22L` | MagBomb magnetic field |
| `0x3F` | `14-16` | `0` | `22` | Mine blast |
| `0x47..0x49` | `14-08` | `0..2` | `20` (`r4>>16`) | Charge glow / `2xHero` (`z=0`, `r4=(0x14<<16)\|row`; stage waits `20/20/25`f) / `Darkness` (`12`f at `z+16`) |
| `0x4B` | `14-09` | `0` | `51` | AntiDmg MegaMan substitution decoy doll |
| `0x4C` | `10-61` | `0` | `16` | LavaDrag hole emergence lava splash (`Act58`) |

## 4. Selected Verified Battle SFX Corrections (`AE2E`)

- `0x6E`: `MegaBstr` (both uncharged and charged Normal/HubStyle Buster shots, `0x0808651C`).
- `0x6F`: Standard hit damage (`0x80` is `HeatPillar`, not generic damage).
- `0x73`: MegaMan / Navi deletion (`0x08085770`), paired with single `Eff00[0x1C]` (`14-0f:0`).
- `0x75` / `0xD6`: `ChipAct05_Sword` (`0x08086954`) plays `0x75` for standard/elemental/Ftr/Kngt/Hero/Cust/Muramasa swords and `0xD6` for `LifeSrd1..3`. All non-elemental swords (including `FtrSword`, `KngtSwrd`, `HeroSwrd`, `LifeSrd1..3`) attach `0c-00` (`0x08086908`) via `SpawnAtk00_WeaponAttachment` (`0x080A5B68`, `[r5+0x4C]`), never `0c-06` (Mettaur pickaxe), and call `ClearOwnerAttachment` (`0x080861AC`, sets `[r7+0x05]=1` and clears `[r5+0x4C]`) on transition to recover (`anim 8`) so the weapon sprite detaches immediately without lingering during recovery frames.
- `0x82`: `Flamethrower` and `LavaDrag` (`Act58` `0x080A4F24`).
- `0x86`: Overworld chatbox arrow blip (`ChatboxArrowFrameTable`); NOT used in battle (`Invis` uses `0x91`).
- `0x92`: Appear / materialize / Invis-end / FreezeMan aura (`Act00`, `Act43`).
- `0xA9` / `0xBB` / `0xAE`: `Dim3A` AntiFire / AntiElec / AntiWatr punish SFX (`0x080C7A47`).
- `0xB5`: Buster charge start (`BusterChargeAndFireCheck`). EXE2 (`AE2E` and `AE2J`) has **no** separate full-charge completion chime (that chime was introduced in EXE3 as `0x149`).
- `0xCC`: Mystery Data / GetData fanfare (`LoadLibraryMysteryPicture`); **not** Program Advance.
- `0xD0`: `StoneBod` activation (`Dim1B` `0x080C51FC`).
- `0xDF` / `0xE3`: Program Advance formation sequence in the Custom Screen PA handler (`AE2E` `0x0800B5AC` / `AE2J` `0x0800B46A` plays `0xE3` when flashing ingredient chip slots; `AE2E` `0x0800B6A0` / `AE2J` `0x0800B55E` plays `0xDF` when revealing the formed PA name).
- `0x109`: `Slasher` hold and `AntiSwrd` counter chime (`ChipAct08`, `ChipAct36` `0x08089108`).
- `0x10D`: `Spice` spore bloom (`Atk4E` `0x080AF0C8`).
- `0x118`: `AntiElement` sensor trigger (`Atk90` `0x080B8C40`).

## 5. Navi Dimming End & Leave Timing (`AE2E`)

- **`Eff5B_NaviSwapMegaMan` (`0x080C2738` / `0x080C8386`)**: Once a Navi's leave phase ends, `Eff5B` warps MegaMan back at the start of `POST_WAIT` and holds **`15`f** before un-dimming the screen.
- **Leave Patterns**:
  - **Pattern A (`anim 3` + `15`f wait)**: `GutsMan` (`08-0c` `5`f), `ProtoMan` (`08-0d` `3`f), `CutMan` (`08-02` `3`f), `AirMan` (`08-00` `3`f), `QuickMan` (`08-01` `2`f), `ToadMan` (`08-0a` `3`f), `GateMan` / `GateSP` (`08-0e` `3`f), `NapalmMn` (`08-10` `4`f), and `Bass` (`08-12` `4`f) play `anim 3` for the sprite's frame count and wait `15`f hidden before `POST_WAIT`.
  - **Pattern B (warp-out)**: `HeatMan`, `ThunMan`, `PlanetMn`, `PharoMan`, `FreezeMan`, and `MagnetMn` play `anim 3` (`2..4`f) and a `30`f warp beam before `POST_WAIT`.

## 6. Dimming Body-State VFX, MagnetMan Clone Check & Navi Hit-Spark Ground Truth (`AE2E`)

- **Dimming Body-State Chips (`Eff00[0x2F]`, never `Eff00[0x02]`)**: `DimChip1A_Shadow` (`0x080C516E`), `DimChip1B_StoneBody` (`0x080C527E`), `DimChip25_DropDownAndPopUp` (`0x080C5F6A`), and `DimChip31_UnderShirt` (`0x080C6D82`) all spawn `Eff00[0x2F]` (`0c-22 anim 0`, 12 steps) at `user.pos` with `flip = side` — **never** `Eff00[0x02]` (`14-01 anim 1` grey smoke).
- **MagnetMan Clone Mirror Rule (`Act33_MagnetMan` `0x08099BC0`, `Atk57_MagnetClone` `0x080B02C4`, identical in `AE2E` and `AE2J`)**:
  - `Act33_MagnetManFindTargetPvE` (`0x08099EEC`) and `Act33_MagnetManFindTargetPvP` (`0x08099F6C`) compute the symmetric mirror column `mx = my.x + dir * 2 * |opp.x - my.x|` (`= 2*tx - x`).
  - `Act33_MagnetManCanSpawnClone` (`0x08099F9E`) checks `0x08010C68` (`1 <= mx <= 6 && 1 <= y <= 3`) and `PanelFlagCheck(mx, y, req=0, forbid=0x3E100000)` (allows holes and `RESERVED` `0x80` panels, rejects missing/obstacle/actor panels).
  - When valid, `Atk57` spawns at `(mx, y)` with `08-05 pal 1` (blue palette), vanishes cleanly without a warp-out beam after its post-clash shake (`0x080B050E`), and `Act33` clashes on `(tx, y)` via `SpawnAtk07` (`0x32030701`, emitting only `Eff00[0x07]` `14-02:4` Elec spark on hit, no extra paralyze `0x0B` spark).
- **Verified Navi, Navi-PA & Sensor Hit Sparks (`SpawnHitSparkOrGuardTink` `0x0800120E` / `SpawnAtk07` `0x080A663E`)**:
  - `Eff00[0x0D]` (`14-02 anim 8`, break/shockwave spark): `Roll` (`Atk38` `0x080ACB44`), `GutsMan` (`Atk39` `0x080ACE04`), `AirMan` (`Atk3C` `0x080AD39A`), `QuickMan` (`Atk3B` `0x080AD1B6`), `CutMan` (`Act1D` `0x080933EE`), `KnightMn` (`Atk4A`/`Atk4D`), `Bass` (`Atk68`), `Gater` PA (`Atk88` `0x080B7B56`), `Darkness` PA (`Atk96`/`Atk6B`).
  - `0xFE` / No hit spark: `ProtoMan` (`Act23` `0x080942FA`, `0x3435FE04`), `ShadoMan` (`Atk3D` `0x080AD494`), `PharoMan` laser (`Atk61` `0x080B22C2`, `0x0903FE01`), `BodyGrd` PA (`Atk23` `0x080A9A84`), `2xHero` PA (`Act51` `0x080A24F0`, `0x3435FE82/81`), `FrntSnsr`/`DblSnsr` wave (`Atk7F` `0x080B6598`).
  - `Eff00[0x00]` (`14-00 anim 0`, explosion): `GateMan` (`Atk82` `0x080B6C10`), `GateSP` (`Act4D` -> `Atk84` `sub=3` -> `Atk0E` `byte5=1` at `0x080A710C`), `PharoMan` ratton (`Atk55` `0x080AFF84`), `GtsShoot` PA (`Atk8C` `0x080B838A`).
  - Elemental hit sparks (`obj.element + 6`): `MagnetMn` (`0x07`), `HeatMan` / `NapalmMn` (`0x08`), `FreezeMn` (`0x09`), `ToadMan` / `ThunMan` (`0x07`), `SnakeMan` / `PlanetMn` (`0x0A`).
  - `Zeroed` / `Cannon` (`Atk01` `sub=0`, `gAtk01LinearShotTable[0]` = `01 0F 02 01`): `Eff00[0x0F]` (`14-04 anim 0`).
