# EXE5DS `sound_data.sdat` — Regional `STRM[0] OPdemo` Layout

- **Audit date**: 2026-12-23
- **Verified ROMs**:
  - `A5TJ` — *Rockman EXE 5DS Twin Leaders* (Japan)
  - `A5TE` — *Mega Man Battle Network 5: Double Team DS* (USA)
  - `A5TP` — *Mega Man Battle Network 5: Double Team DS* (Europe)

## NitroFS & SDAT Location

- **NitroFS path**: `data/rom/ds/sound_data.sdat`
- **SDAT `INFO[0]` (`SEQ`)**: 42 entries (`0..=41`, identical across regions; `SEQ 00` is silent `BGM_NO`, `SEQ 10` duplicates `SEQ 01`, `SEQ 37..=41` are EXE1–EXE4.5 battle arrangements).
- **SDAT `INFO[7]` (`STRM`)**: 1 entry (`STRM[0]`, symbol `OPdemo`).

## Regional Differences

| ROM | Region | `STRM[0]` Symbol | FAT File ID | Volume (`INFO[7]+4`) | Encoding | Loop | Channels | Sample Rate | Samples | Duration | Content |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `A5TJ` | JP | `OPdemo` | `210` | `100` | IMA-ADPCM (`2`) | `0` | `2` | `32728 Hz` | `1,055,057` | `32.24s` | Vocal opening theme (*Be Somewhere* by Buzy) |
| `A5TE` | US | `OPdemo` | `208` | `45` | IMA-ADPCM (`2`) | `0` | `2` | `32728 Hz` | `872,421` | `26.66s` | Regional instrumental rock opening theme |
| `A5TP` | EU | `OPdemo` | `208` | `45` | IMA-ADPCM (`2`) | `0` | `2` | `32728 Hz` | `872,421` | `26.66s` | Identical to `A5TE` (`OPdemo`) |
