# Star Force 1 / 2 / 3 (NDS) Touch Interaction Audit & Legacy Collection Cross-Map

Complete clean-room binary audit of Nintendo DS touchscreen usage across **Mega Man Star Force 1** (*Ryuusei no Rockman*), **Star Force 2**, and **Star Force 3**, produced by unpacking `arm9.bin` and every **ARM9 Overlay Table (OVT)** module, locating Nitro SDK `PXI_FIFO_TAG_TOUCHPANEL` (`6`) `TP_*` routines, and running full backward XREF & singleton-literal sweeps.

All addresses below were verified against uncompressed JP ROMs and cross-checked against sibling versions (`ssr1l`/`ssr1p`, `ssr2s`, `ssr3r`) as well as *Mega Man Star Force Legacy Collection* (MMSFLC) RE Engine IL2CPP metadata.

> **Reproducibility**: Run `python3 scripts/starforce/audit_nds_touch.py /path/to/rom.nds` (pure Python 3 stdlib, no third-party dependencies).

---

## 1. Audited ROM Baselines & ARM9 Overlay Inventory

| Game | Primary Audited ROM | Game Code | Nitro SDK | ARM9 Size | ARM9 Overlays (OVT) | Touch-Active Overlays (excl. DWC Wi-Fi) | Sibling Version Delta |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **SF1** | *Dragon* (JP) | `A6CJ` | `0x03027530` | `0x1111D8` (uncomp) | **645** (0 comp) | **11 direct / 16 Depth-3** (`+ ov_0010` DWC) | `A6BJ` (Leo): 4/11 direct touch ovs differ in constants only (identical byte sizes). `A6AJ` (Pegasus): 11/11 differ with identical byte sizes. |
| **SF2** | *Zerker × Saurian* (JP) | `YRWJ` | `0x04017531` | `0x0EE0A4` (uncomp) | **955** (0 comp) | **31 direct / 33 Depth-3** (`+ ov_0178` DWC) | `YRVJ` (Shinobi): 6/31 direct touch ovs differ (`173, 174, 175, 181, 187, 874`), all identical byte sizes. |
| **SF3** | *Black Ace* (JP) | `CRBJ` | `0x04027531` | `0x0E5044` (uncomp) | **158** (0 comp) | **27 Depth-3** (`+ ov_0013` DWC) | `CRRJ` (Red Joker): 26/27 identical byte sizes; `ov_0008` (Battle) +32 bytes. |

---

## 2. Low-Level Touch Architecture (Nitro SDK `PXI`/`TP` → Game Touch Engine)

On Nintendo DS, the analog resistive touchscreen controller (TSC) is polled on **ARM7** over SPI and transferred to **ARM9** via **IPC FIFO** (`0x04000180–0x04000188`) on Nitro SDK channel **`PXI_FIFO_TAG_TOUCHPANEL = 6`** (note: tag `5` is `PXI_FIFO_TAG_RTC`, not touch).

All three games funnel 100% of gameplay touch hardware access through a **single central game-side Touch Engine** in static `arm9.bin` (the only other callers of Nitro SDK `TP_*` are Nintendo's DWC Wi-Fi Setup overlays: SF1 `ov_0010`, SF2 `ov_0178`, SF3 `ov_0013`).

### 2.1 Verified ARM9 Symbol Table

| Role | SF1 (`A6CJ`) | SF2 (`YRWJ`) | SF3 (`CRBJ`) | Notes |
| --- | --- | --- | --- | --- |
| `PXI_SetFifoRecvCallback` | `0x02096568` | `0x02090974` | `0x020929BC` | Callback table at `0x021500A8` / `0x02129E28` / `0x0211DF08` |
| `PXI_SendWordByFifo` | `0x0209648C` | `0x020909E4` | `0x02092A2C` | Writes `0x04000188` (`IPCFIFOSEND`) |
| `TP_Init` (PXI tag 6) | `0x0209A5EC` | `0x020940F4` | `0x0209613C` | Registers PXI tag 6 callback |
| `TP_GetUserInfo` | `0x0209A540` | `0x0209416C` | `0x020961B4` | Reads NDS firmware calibration |
| `TP_SetCalibrateParam` | `0x0209A3F8` | `0x02094200` | `0x02096248` | Applies ADC → `256×192` calibration |
| `TP_RequestSamplingAsync` | `0x0209A358` | `0x02094328` | `0x02096370` | Sends tag-6 command `0x03000000` |
| `TP_WaitRawResult` | `0x0209A2D8` | `0x02094408` | `0x02096450` | Polls completion & returns raw `TPData` |
| **`g_cTouch` / `g_cTouchCtrl` instance** | **`0x0212C1BC`** | **`0x02100CD8`** | **`0x02102194`** | SF1/SF2: `0x50`-byte `cTouch`; SF3: `0x9B8`-byte `cTouchCtrl` (80 areas × `0x1C`) |
| **`g_cTouchObj` singleton ptr** | **`0x0212C20C`** | **`0x020ECFB8`** | `0x02102180` / `0x02102184` | SF1/SF2: static+dynamic rect manager; SF3: `cTouchBase`/`cTouchCtrl` ptrs |
| `cTouch::init` | `0x0202DB50` | `0x0201F468` | `0x0201B448` (`cTouchCtrl::init`: `0x0201B74C`) | Called once at boot (`0x02000C30` / `0x02000C60` / `0x020136B4`) |
| `cTouch::update` | `0x0202DBB8` | `0x0201F4D0` | `0x0201B4BC` (`cTouchCtrl::update`: `0x0201B7FC`) | Called once per frame in main loop |
| `cTouch::getTouchInfo` (raw XY + 7 flags) | `0x0202DF54` | `0x0201F88C` | *(inlined on `0x02102194`)* | Packs `x`, `y`, `prev_x`, `prev_y`, ON/TRG/REL/REP/DRAG/FAST bitmask |
| `cTouch::checkRectOn` (hold in rect) | `0x0202DF94` | `0x0201F8CC` | — | Checks `[r0+0x0c]` (ON) & bounds |
| `cTouch::checkRectTrg` (tap in rect) | `0x0202DFD0` | `0x0201F908` | — | Checks `[r0+0x14]` (TRG) & bounds |
| `cDynamicTouch` drag anchor / delta check | `0x0202DABC` / `0x0202DAD8` | `0x0201F3D0` / `0x0201F3EC` | — | Computes `dx = x - anchor_x`, `dy = y - anchor_y`, `abs(dx/dy)` |
| `TouchMgr::registerStatic` / `clearStatic` | `0x0202E040` / `0x0202E074` | `0x0200619C` / `0x020061D0` | `0x0201BDB4` / `0x0201BE0C` | SF3 uses Z-ordered area pool (`max = 0x50` = 80, `setZOrder = 0x0201BF64`) |
| `TouchMgr::registerDynamic` | `0x0202E1D8` | `0x02006334` | `0x0201BDB4` | Dynamic/moving touch boxes (`cDynamicTouch`) |
| `TouchMgr::evalHitTest` / `getResult` | `0x0202E20C` / `0x0202E348` | `0x0200636C` / `0x020064A4` | `0x0202E4A4` / `0x0202E594` | SF3 `0x0202E4A4` is the shared SubScreen hit-result dispatcher (22 ovs) |
| `TouchMgr::getRawXY` | `0x0202E2DC` | `0x02006438` | *(via `0x02102194`)* | Returns live `(x, y)` while pen is down |

### 2.2 Structural Evolution Across the Trilogy
- **SF1 & SF2** share the exact same `0x50`-byte `cTouch` driver + `absTOUCHWORK` / `cDynamicTouch` / `cTouchObj` manager (confirmed by surviving C++ RTTI in SF1 `arm9.bin`: `12absTOUCHWORK`, `13cDynamicTouch`, `9cTouchObj`).
- **SF3** replaced that layer with an object-oriented, Z-ordered 80-slot `cTouchCtrl` (`vtable = 0x020DC380`) + `cSubscrnPrmTouch` parameter units, eliminating per-screen custom drag helpers in favor of unified Z-sorted area hit-testing (`0x0202E4A4`).

---

## 3. Exhaustive Touch Interaction Inventory (By Game & Interaction Primitive)

Interaction primitives used below:
- **Tap**: Discrete contact trigger (`TRG`) inside a static or dynamic hitbox.
- **Hold**: Sustained press (`ON`) on a region for a frame count or continuous action.
- **Drag**: Continuous press-and-move tracking (`x - anchor_x, y - anchor_y`, scrollbars, sliders, card drag, field stylus movement).
- **Trace / Multi-Point**: Connecting points or sequential target strokes on the touch panel.
- **Scrub / Rapid Tap**: Repeated rapid taps or back-and-forth strokes over a target zone.

### 3.1 Star Force 1 (`ssr1d.nds` — 11 Touch Overlays + ARM9 Core)

| Overlay / Module | RAM Slot | Size | Game Feature / Screen | Verified Touch APIs | Interaction Primitives |
| --- | --- | --- | --- | --- | --- |
| `arm9.bin` (`0x020120E4`, `0x02013CC8–0x0201505C`, `0x02016984–0x0201888C`, `0x0201E918–0x0201EB60`, `0x0202BB0C–0x0202D2D8`, `0x02034550–0x020346E8`, `0x0203BF98`) | `0x02000000` | Static | Core **Dialogue/Choice** advance & selection, **Transer SubScreen** root shell (`SUBSCRN_ICON_ID`, `SUBSCRN_ICON_ID2`), **Field Touch** (`cFieldTouch`), common UI hit-test | `getTouchInfo`, `checkRectOn/Trg`, `registerStatic/Dynamic`, `evalHitTest`, `getResult`, `DragAnchorSet/Delta` | Tap, Hold, Drag |
| `ov_0001` | `0x021522E0` | 7 KB | **Title Screen** (`cTitle`: New Game, Continue, Fullscreen, Clear/Complete Stars `TitleTouchId`) | `registerStatic`, `registerDynamic`, `evalHitTest`, `getResult` | Tap |
| `ov_0002` | `0x021522E0` | 360 KB | **Field Exploration + Field Touch Objects + Field Minigames** (RTTI: `cFieldObjCommon`, `cMan`, `cAhiruOtosiGame`, `cSetCommon`...):<br>• **Field Touch-Drag Movement** (`SYS_TOUCH_MOVE_FLAG`, `cPlayer.mTouchPos`)<br>• **Field Interactive Objects** (`SET26_TOUCH_PARAM`: Wave Hole, Antenna, Comp, Hokora; `SET00_TOUCH_WARP_PARAM`: Touch Warp; `cMan.mFieldTouchType`: NPC/Transer tap)<br>• **Minigame — `cStarGame`** (Constellation connecting: `TOUCH_ID_STAR_00..0C`, `PANEL_ALL`, `OK/RESET/END`, `mTouchPos`)<br>• **Minigame — `cRodioMiniGame`** (Taurus Rodeo: `RODIO_TOUCH_POS_WORK` weak-point tapping, `addTouchNum`)<br>• **Minigame — `cAhiruOtosiGame`** (Duck Drop / Rocket: `AHIRUOTOSI_TOUCH_*` target/launch)<br>• **Minigame — `cCardForce`** (Aircon / Picchi / Radicon / Shovel Comp controls: `CARDFORCE_*_TOUCH_*`)<br>• **Minigame — `cRescueDenpaGame`** (Wave Rescue sonar/dig: `mTouchPos`)<br>• **Touch-prompt icon (`cGameIcon01`)** (`GAMEICON01_TOUCH_INFO`, `chkTouch`) | `DragAnchorSet` (×6), `DragDeltaCheck` (×5), `SetDragThreshold` (×1), `checkRectOn` (×2), `registerStatic` (×1), `registerDynamic` (×5), `getRawXY` (×1) | **Tap, Hold, Drag, Trace, Rapid Tap** |
| `ov_0006` | `0x021522E0` | 374 KB | **Battle + Custom Screen** (RTTI: `cBattle*`, `cIconCustom`): 6 Battle Cards, `OK`, `CANCEL`, card info, battle prompts | `DragAnchorSet`, `registerStatic`, `clearStatic`, `registerDynamic`, `getResult` | Tap, Hold |
| `ov_0012`, `ov_0013` | `0x021522E0` | <1 KB | **GameOver / Ending Save / Modal Choice** overlays | `registerStatic`, `clearStatic`, `evalHitTest`, `getResult` | Tap |
| `ov_0017` | `0x021B3CE0` | 6 KB | **SubScreen / Text Input (`cInputscrn` / Transer sub-panel)** (`touchMenuExitIconCheck`, `touchMenuOkIconCheck`) | `DragAnchorSet`, `DragDeltaCheck`, `registerDynamic`, `getRawXY` | Tap, Drag |
| `ov_0024`, `ov_0025` | `0x021B6CC0` | 3 KB / 0.2 KB | **SubScreen Shell / Brother / Mail / Item / Library / Save / Record** controllers | `registerStatic`, `clearStatic`, `registerDynamic` | Tap |
| `ov_0026` | `0x021B6CC0` | 5 KB | **Shop (`cShop`)** (verified RTTI `5cShop`) | `DragAnchorSet`, `DragDeltaCheck`, `registerStatic`, `registerDynamic` | Tap, Drag (list scroll) |
| `ov_0027` | `0x021B6CC0` | 18 KB | **Folder / Deck Edit & Card Trader (`cSubdeck` / `cSubdeck_trader`)** | `DragAnchorSet`, `DragDeltaCheck`, `registerStatic`, `registerDynamic`, `getRawXY` (×2) | Tap, Drag (card drag & scrollbar) |
| `ov_0028` | `0x021B6CC0` | 4 KB | **BrotherBand / Transer Profile / WarRock / Mail Write** subscreen | `DragAnchorSet`, `DragDeltaCheck`, `registerStatic`, `registerDynamic` (×2), `getRawXY` (×2) | Tap, Drag |

> **Non-touch SF1 minigames (confirmed button/D-pad only in ROM)**: `cSnakeChaseGame`, `cStarFallMiniGame`, `cQuizGame` (answers via choice box/buttons), `cMusicGame` (`setButtonDownRight` rhythm icons). Overlays `ov_0029..ov_0644` (616 stage/enemy/script overlays) have **zero** direct `cTouch` calls.

---

### 3.2 Star Force 2 (`ssr2d.nds` — 31 Touch Overlays + ARM9 Core)

| Overlay / Module | RAM Slot | Size | Game Feature / Screen | Verified Touch APIs | Interaction Primitives |
| --- | --- | --- | --- | --- | --- |
| `arm9.bin` (31 fns incl. `0x02005AC8–0x02005FC8`, `0x0200F634–0x02010454`, `0x02013EFC–0x020171A0`, `0x0201DFA8` [called by 20 ovs]) | `0x02000000` | Static | Core **Dialogue/Choice**, **Field Touch** (`cFieldTouch`), **SubScreen Touch Manager** (`SUBSCRN_PLT_TOUCH_MGR`, `cSubscrnExitBtn`), shared dynamic-touch registration (`0x0201DFA8`) | `registerStatic/Dynamic`, `evalHitTest`, `getResult`, `DragAnchorSet/Delta` | Tap, Hold, Drag |
| `ov_0169`, `ov_0170` | `0x02131E60` | 2 KB / 32 KB | **SubControl / Star Carrier Core (`cSubControl`, `cSubscrn`)** | `registerStatic`, `clearStatic`, `evalHitTest`, `getResult` | Tap |
| `ov_0173` | `0x02139EE0` | 25 KB | **Title Screen / Opening (`cTitle`: New Game, Continue, Stars, Auto-Brother)** | `registerStatic` (×10), `clearStatic` (×7), `registerDynamic` (×3), `evalHitTest`, `getResult`, `DragDeltaCheck` | Tap, Drag |
| `ov_0174` | `0x02139EE0` | 208 KB | **Field Exploration + Field Touch (`cFieldTouch`, `SYS_TOUCH_MOVE_FLAG`, `SEQ_DEMO_00_AIR_DISPLAY_TOUCH`, `SET01_FLAG_TOUCH_OK`, Star Carrier cockpit / Sky Wave access)** | `registerStatic` (×2), `clearStatic` (×4), `registerDynamic` (×2), `DragAnchorSet` (×2), `DragDeltaCheck` (×2), `checkRectOn` (×2) | **Tap, Hold, Drag** |
| `ov_0175`, `ov_0177`, `ov_0180`, `ov_0181` | `0x02139EE0` | 1–10 KB | **Main Phase / GameOver / Ending Save / Wave-In** overlays | `registerStatic`, `clearStatic`, `registerDynamic`, `evalHitTest`, `getResult` | Tap |
| `ov_0875` | `0x02139EE0` | 363 KB | **Battle + Battle Custom Screen (`cCustom`: 6 Cards, OK, CANCEL, Tribe/Brother prompts)** | `registerStatic`, `clearStatic`, `registerDynamic`, `getResult`, `DragAnchorSet` | Tap, Hold |
| `ov_0182`–`ov_0203` (21 touch overlays; only `ov_0185` [32B stub] unused) | `0x0217A740` | 0.7–35 KB each | **All Star Carrier SubScreens**:<br>• `ov_0184` (35 KB): **Folder / Deck Edit & Card Trader (`cSubdeck`)** — 44 touch IDs (`SUBDECK_EDIT_TOUCH_IDX_*`), card drag, sort buttons, scrollbar drag (`SetDragThreshold` `0x0201F45C`, `DragDeltaCheck` ×4)<br>• `ov_0191` (33 KB): **BrotherBand / Star Carrier Main Menu (`cSubMenu`, `cSubBrother`)** (`registerStatic` ×10)<br>• `ov_0188` / `ov_0189` / `ov_0195` (14–15 KB): **On-screen Keyboard (`cSubInput`), Profile Edit (`cSubProfileEdit` w/ 4 scrollbars `SCRLBAR00..03`), Shop (`cShop`)** (`DragDeltaCheck` ×5–8)<br>• `ov_0193` / `ov_0198` (7–15 KB): **SubScreen modules using `getRawXY` + `DragAnchorSet/Delta`** (incl. **`cSubWarrock`** poking/petting Omega-Xis `mWarrockTouchCtr`, `cSubSky`, `cSubPersonal`, `cSubMail`, `cSubItem`, `cSubLibrary`, `cSubRecord2`, `cSubSave`, `cSubAbility`, `cSubBlankCardSet`, `cSubMyIconSelect`, `cSubWaveIn`) | `registerStatic/clearStatic` (all 21), `DragDeltaCheck` (15 ovs), `DragAnchorSet` (4 ovs), `getRawXY` (`ov_0193`, `ov_0198`), `SetDragThreshold` (`ov_0184`) | **Tap, Hold, Drag (scrollbars/cards), Rapid Tap (Omega-Xis poke)** |
| `ov_0874` | `0x0218B500` | 32 KB | **Wi-Fi / BrotherBand Network (`cSubNetwork` / `cSubNetBattle`)** (verified strings: `update_mail_work`, `update_brother_work`) | `getRawXY` (×2), `DragDeltaCheck` (×2) | Tap, Drag |

> **Key SF2 Audit Finding**: Unlike SF1, **none** of SF2's 6 field minigames (`cErandGame`, `cGhostGame`, `cKaichoGame`, `cMazeGame`, `cMissingGame`, `cSkiGame`) live in touch-calling overlays — overlays `ov_0204..0873` and `ov_0876..0954` (749 stage/enemy/script overlays) have **zero** `cTouch` calls. SF2 shifted touch heavily onto the **21 Star Carrier SubScreens** (scrollbars, folder editing, profile editing, keyboard, Omega-Xis poking) plus Field Touch-Move/Access and Battle Custom.

---

### 3.3 Star Force 3 (`ssr3b.nds` — 27 Touch Overlays + ARM9 Core)

| Overlay / Module | RAM Slot | Size | Game Feature / Screen | Verified Touch APIs | Interaction Primitives |
| --- | --- | --- | --- | --- | --- |
| `arm9.bin` (`0x02010934–0x020109F8`, `0x0201330C–0x0201345C`, `0x0202E4A4`, `0x0202E594`) | `0x02000000` | Static | **`cTouchCtrl` (`0x02102194`, 80 Z-ordered slots)**, **`cSubscrnPrmTouch`** lifecycle, **`cSubscrn::getTouchResult` (`0x0202E4A4`)**, **Dialogue & Choice (`cMsgTalk.MSG_CONST.TOUCH_*`, `cMsgSelect`)** | `addArea` (`0x0201BDB4`), `remArea` (`0x0201BE0C`), `setZOrder` (`0x0201BF64`), `0x0202E4A4` | Tap, Hold, Z-Ordered Hit-Test |
| `ov_0008` | `0x02126580` | 371 KB | **Battle + Battle Custom Screen (`cBattleCustom`: Z-ordered overlapping Cards, OK, Meteor Server, Support/Noise `cMsgSelect`)** | Direct refs to `0x02102194` (×2) | Tap (Z-ordered) |
| `ov_0009`, `ov_0011`, `ov_0012` | `0x02126580` | 2.6 / 3.5 / 8 KB | **Title Screen & Save Data Select (`cPhaseTitle.TOUCH_NO_*`: Press Start, New Game, Continue, Data 01/02, Clear/Complete/Sirius Stars)** | Direct refs to `0x02102194`, `addArea`, `remArea`, `setZOrder` | Tap |
| `ov_0038` | `0x02145B20` | 36 KB | **Field Core (`cPhaseField` + `cFieldPopup.mTouch` + `cMsgTalk`)** — bottom screen hosts Hunter-VG Field Popups (no stylus-drag field movement in SF3) | Reaches `0x02102194` via `0x0201225C` | Tap |
| `ov_0137` | `0x0216A460` | 28 KB | **Hunter-VG Popup System (`cSubscrnPopup` + all Field/Event Touch Gimmicks)**:<br>• **`cSubscrnPopFinger`** — Fingerprint authentication (**Hold** until `mTouchCnt >= TOUCH_MAX_CNT`, `isTouchArea()`)<br>• **`cSubscrnPopNumkey`** — 10-key Passcode keypad (`TOUCH_AREA_0..9 / BS / OK`, `getTouchArea()`)<br>• **`cSubscrnPopPhone`** — Incoming Hunter-VG call answer<br>• **`cSubscrnPopWiz`** — Wizard popup interaction<br>• **`cSubscrnPopBtn` / `PopLabBtn` / `PopPerBtn` / `PopPersonal` / `PopFolder` / `PopReason` / `PopRuna` / `PopSecret` / `PopWord`** | Direct refs to `0x02102194` (×3), `addArea`, `remArea` (×2), `setZOrder`, `0x0202E4A4` | **Tap, Hold (Fingerprint)** |
| `ov_0107`, `ov_0111`–`ov_0114`, `ov_0116`–`ov_0128`, `ov_0130`, `ov_0132`, `ov_0133` (22 overlays) | `0x0215DEC0` | 1–49 KB each | **All Hunter-VG SubScreens** (all routed via `0x0202E4A4` `cSubscrn::getTouchResult` + `cSubscrnPrmTouch`):<br>• `cSubFolder` (Folder Edit/Select/Card Trader, type filter tabs All/Std/Mega/Giga/Star, card list touch)<br>• `cSubBrother` (BrotherBand 6 slots + Myne + Rival Noise + Secret Satellite Server)<br>• `cSubWarrock` (Omega-Xis poke `mWarrockTouchCtr` + Weapon Equip)<br>• `cSubShop` (`checkTouch`, `CTRL_ID_CARD_TOUCH`)<br>• `cSubItem`, `cSubKeyword`, `cSubLogMail`, `cSubLibrary`, `cSubMyIconSel`, `cSubRecord`, `cSubRezonCard`, `cSubLagNoise`, `cSubAbility`, `cSubAppendCard`, `cSubInput` (Keyboard), `cSubMap`, `cSubProfileEdit`, `cSubRockman`, `cSubSave`, `cSubSecretSatelliteServer`, `cSubWBFile` | `0x0202E4A4` (all 22 ovs), `0x0202E594` (`ov_0107`, `ov_0112`), direct `0x02102194` (`ov_0118`) | **Tap, Hold, Rapid Tap (Omega-Xis poke), List/Page Scroll** |

> **Key SF3 Audit Finding**: None of SF3's 68 stage/field-event overlays (`ov_0039..0106`, including `WIZ_GAME_00..06` / `GAME06_TRUMP`) directly poll `cTouchCtrl` — all field-side touch puzzles (Fingerprint, 10-key Passcode, Wizard/Phone/Noise popups) are centralized in `ov_0137` (`cSubscrnPopup`).

---

## 4. MMSFLC (RE Engine IL2CPP) Cross-Mapping & Restoration Strategy

Auditing *Mega Man Star Force Legacy Collection* `il2cpp_dump.json` reveals how Capcom ported each touch subsystem:

1. **No ported `TP_*` / `cTouch` driver**: `app.originalSDKClass` only ports `GX`/`NNSG3d`/`VecFx` graphics & math types. `ace.TouchInputManager` and `via.hid.TouchScreen` exist as stock RE Engine middleware, but **zero** `app.*` classes reference them on PC (`app.cTouchIngameInput` does not exist).
2. **Two intact Capcom touch-rect registries still exist inside `app.*`** (high-leverage hook targets):
   - **SF1 & SF2 Field Access**: `app.RR12GameSystemManager.touchAccessManager` (`app.cTouchAccessManager`) still receives exact NDS rectangles via `openTouch(x, y, w, h, id, ACCESS_TYPE, ...)` (`PLUG_IN`, `TRANSER`, `WARP`) and checks activation via `IsTouchCheck(id, type)`.
   - **SF3 SubScreens & Popups**: `app.rr3.cSubscrnPrmTouch` preserves `getGlobalTouchLeft/Top/Right/Bottom()`, `zOrder`, `mEnable`, and `isHitTouch()`, paired with `app.rr3.cSubscrn.getTouchResult()`, `app.rr3.cSubscrnPopup.mTouch`, `app.rr3.cFieldPopup.mTouch`, `app.rr3.cSubscrnPopFinger.isTouchArea()`, and `app.rr3.cSubscrnPopNumkey.getTouchArea()`.
3. **Switch-era touch remnants**: `app.rr1.cGameIcon01` still holds `touchPosTbl` + `touchPosTblNSW` + `chkTouch()`.
4. **Console-rewritten features requiring Semantic Input Bridging**:
   - **Battle Custom Screens** (`app.rr1/2.cCustom`, `app.rr3.cBattleCustom`) & **Choice/Dialogue** (`app.MessageDataPlayer`, `app.rr3.cMsgSelect`) — cursor index + `KEY_A/B/Y` bridging.
   - **Title Screens** (`app.rr1/2.cTitle`, `app.rr3.cPhaseTitle`) — menu/save/star hitboxes.
   - **SF1 Field Touch Minigames** (`app.rr1.cStarGame` / `ConstellationMiniGame`, `cRodioMiniGame` / `RodioIcon`, `cAhiruOtosiGame`, `cCardForce`, `cRescueDenpaGame`) — rewritten around console cursor/button GUIs; require per-minigame semantic hooks (with Drag/Trace support for `ConstellationMiniGame` and `cCardForce`).
   - **SF1 & SF2 SubScreens** (`cSubscrn`, `cSubMenu`, `cSubdeck`, `cSubBrother`, `cSubWarrock`, `cSubProfileEdit`, `cShop`, `cInputscrn` / `cSubInput`) — cursor/list/scrollbar semantic bridging (and continuous touch-drag for SF1/SF2 Field touch-to-move if desired).
   - **PC Touchscreen + Mouse Coexistence**: Read native touch from `via.hid.TouchScreen` / `ace.TouchInputManager` alongside `via.hid.Mouse` / `ace.cMouseKeyboardInfo` into a unified `{x, y, phase, pointerType}` pipeline, applying Buxton's Three-State Model (`mouse` keeps hover + M2/M3; `touch` uses zero-hover direct contact + touch slop + Mouse Promotion suppression).
