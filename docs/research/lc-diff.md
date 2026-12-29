# GBA and Legacy Collection differences

Use [lc_diff.py](../../scripts/lc_diff.py) from the repository root with Python 3.10+. Queries read the [findings](../context/lc-diff.json), [image fingerprints](../context/lc-roms.tsv) and existing symbol tables offline. Each output line is a JSON object.

```sh
python3 scripts/lc_diff.py stats
python3 scripts/lc_diff.py list --layer rom --status located
python3 scripts/lc_diff.py list exe6 --kind bugfix
python3 scripts/lc_diff.py search exe6 龙卷风
python3 scripts/lc_diff.py lookup exe6 rva:0x01E96BC3 --code BR5J --check
python3 scripts/lc_diff.py lookup exe6 0x080F5292 --check
python3 scripts/lc_diff.py list exe6 --layer host --verified
python3 scripts/lc_diff.py lookup exe2 BattleModeMain
python3 scripts/lc_diff.py lookup exe2 0x08005822 --code AE2J
python3 scripts/lc_diff.py lookup exe4 ApplyCard068_MegEnBom --verified
```

Search ignores case. Lookup accepts a symbol, a hexadecimal GBA address or a name like `sub_80C9F98`. For a native function entry or an instruction inside a recorded arithmetic block, prefix the module-relative address with `rva:`. The field `native` maps a Japanese GBA reference to a Steam variant. Always match the module and build before using RVAs. Lookup returns the entire matching finding. Sites are half-open byte ranges in the packaged GBA image. A two-byte entry marks just the first Thumb instruction. No result means the index has no match. Use `--code` to restrict findings to sites for one variant. This excludes unlocated reports and shared resources.

## Native version checks

An RVA is relative to the loaded module. A different load base leaves the RVA unchanged. A new executable can move the function or reuse that address for unrelated code. Use `lookup --check` to compare the installed executable's SHA-256 with the recorded build. Only native findings are considered. A mismatch suppresses the native addresses and emits a warning. A mismatch or no matching native finding exits 1. An unreadable file exits 2. Without this flag the query returns historical records offline. Use `--steam` to select another steamapps/common directory.

A matching EXE confirms the program file only. For an updated executable, recheck the GBA counterpart, the surrounding branches and edition-specific tables before adding a new build. Keep old build records intact.

## Image checks

```sh
python3 scripts/lc_diff.py roms
python3 scripts/lc_diff.py roms --check
python3 scripts/lc_diff.py roms exe6 --code BR6J --rom /path/to/your.gba
```

The first command compares stored fingerprints. The second reads the installed .srl members directly from the Steam .dat archives. Use `--steam` to override the steamapps/common directory. A different installed hash exits 1, missing or invalid inputs exit 2. The build column identifies the recorded snapshot. The check tests image content only.

The third command also compares a local 8 MiB file of the same game code with Steam. It reports the number of differing bytes and the first 16 contiguous runs at equal offsets. A shifted block can cause many differences. Check `local_matches_retail` before interpreting the result. Two copies extracted from the same package can give zero differences even for AE2J.

### Reference images

The Steam snapshots are Vol. 1 build 12489466 and Vol. 2 build 21550575. The [No-Intro GBA catalog in libretro-database](https://github.com/libretro/libretro-database/blob/master/metadat/no-intro/Nintendo%20-%20Game%20Boy%20Advance.dat) supplied the retail SHA-1 values. The catalog version was 2026.11.14, SHA-256 `6b54ff4f66f3ffdca0dd0dd4fc2bb855e016faf2dd58a5017db20c7b30171b06`. Use the Japanese and US cartridge entries by region and edition. Japanese EXE3 and EXE4 match Rev 1. The other matches are initial releases.

19 of 20 packaged images match a retail fingerprint. Japanese EXE2 has header revision 0 but matches the catalog's LC entry. It differs from both retail Rev 0 (`6ed31ea56328673ba9d87186a7d506c701508e28`) and Rev 1. The index uses Rev 1 for this comparison because the available version map starts there.

[Capcom describes the port](https://news.capcomusa.com/2022/12/13/mega-man-battle-network-legacy-collection-transmits-to-modern-platforms-on-april-14-2023/) as based on the Japanese releases with rewritten code. Finding a US image in a package does not establish which logic runs in English. Static matches leave host code and runtime behavior open.

## EXE2 Japanese battle dispatcher

Three calls in [BattleModeMain](../exe2/rom-map.md) have different destinations relative to Japanese retail Rev 1. These are GBA addresses in two images. No native PC function is identified here.

| Thumb call | Rev 1 destination | Steam AE2J destination |
| --- | --- | --- |
| 0x08005822 | 0x08006620 | 0x0800661C |
| 0x08005830 | 0x080111B0 | 0x08011074 |
| 0x08005852 | 0x08007D58 | 0x08007C24 |

Evidence comes from the installed AE2J image and the [Tango version patches](https://github.com/tangobattle/rom-patches). This is an indirect Rev 1 comparison. No retail Rev 1 dump was available. To reproduce it, check the BPS patch CRCs and the source and target CRC32 chain `98E4F096 → 41576087 → 046EED8D`. The two files share the prefix `ROCKMAN_EXE2AE2J-`.

| Suffix | SHA-256 |
| --- | --- |
| rev0-to-rev1.bps | c10d392b5e2ba13cc8aa900351ec1dbc427b1383ad804cb7693af9de46375c29 |
| rev1-to-adcolle.bps | fbabd5e69dc24b37f80219bfac462f0c92b7dbe0d8b149bb98de3a26c71ac7ef |

For each four-byte instruction, the first patch supplies Rev 1 target literals at file offsets `0x5824` (1 byte), `0x5832` (1 byte) and `0x5854` (2 bytes). The second patch copies the remaining bytes of those instructions from the same source offsets and supplies LC literals at these positions. Check the latter against the installed image. Decode the paired Thumb BL halfwords at each call site. A changed target can reflect ordinary relocation. The result establishes no change to the rules of battle.

## EXE4 and EXE6

The [EXE4 reader study](../exe4/notes/reader-039-068.md) separates the Chinese description discrepancy from the handlers. For [EXE6 Tornado](../exe6/engine/jp-differences.md), inspect the load, shift and store at BR6J 0x080CD8B4 or BR5J 0x080CF114. BR6E 0x080C9FB4 and BR5E 0x080CB824 include instructions to preserve the upper flags. Each packaged image retains its region's original sequence.

```sh
python3 scripts/rom_re.py disasm exe6 0x080CD8B4 --code BR6J --count 3
python3 scripts/rom_re.py disasm exe6 0x080C9FB4 --code BR6E --count 8
```

[Tornado in the Steam executable](lc-exe6-tornado.md) uses a third doubling rule. Both variants preserve the three highest bits. The host finding covers this calculation. The runtime report covers the untested battle outcome.

[ElecPulse2 in the Steam executable](lc-exe6-elecpulse.md) extends the hold from 5 to 60 updates. The first actionable frame remains untested.

The Tornado, ElecPulse2 and DeltaRay reports are leads from the local EXE6 behavior checklist (`rockmanexe-adcolle-patch/docs/battle-parity.md`), which cites [TREZ changes](https://www.therockmanexezone.com/wiki/Changes_in_Mega_Man_Battle_Network_Legacy_Collection) and [EXE6 glitches](https://www.therockmanexezone.com/wiki/Glitches_in_Mega_Man_Battle_Network_6). Live battle tests are pending for all three reports.

## Adding evidence

Keep each finding scoped to one layer (rom, resource, runtime or host) and one claim. Give the source path, recorded build or null if unknown, and sites keyed by game code. Each site is an address, byte count and detail. Leave sites empty where no GBA location is established. Keep game files and patches outside the repository.

| Status | Evidence |
| --- | --- |
| reported | A lead awaiting independent verification |
| observed | Reproduced behavior with the build and conditions recorded |
| located | Code or data identified, gameplay effect unresolved |
| verified | Claim established in its stated scope, with a causal link for behavior claims |
| unchanged | Match established within the specified scope |

`--verified` includes verified and unchanged. Run `python3 scripts/test_lc_diff.py` and `python3 scripts/verify_kb.py` after editing.
