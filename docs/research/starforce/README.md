# Star Force Research & Extraction

ROM extraction tools, reverse engineering notes, touch interaction audits, and asset layout specifications for **Mega Man Star Force 1, 2, and 3**.
This directory documents asset provenance, ROM resources, touch hardware/overlay call-graph audits, tile decoding, layout reconstruction, and original-game reference captures. ROMs remain local and are never bundled in this repository.

- [Star Force 1 / 2 / 3 (NDS) Touch Interaction Audit & Legacy Collection Cross-Map](starforce-touch-audit.md)
- [Star Force 2 (SF2) Tile Layout and Flow Reconstruction](starforce2-custom-gauge.md)
- [Star Force 3 (SF3) Sprite Extraction and Animation Specification](starforce3-custom-gauge.md)
- Scripts:
  - `scripts/starforce/audit_nds_touch.py` (SF1/SF2/SF3 ARM9 + full Overlay Table touch XREF auditor)
  - `scripts/starforce/extract_starforce2_gauge.py` (SF2 loose tile decoder & frame assembler)
  - `scripts/starforce/extract_starforce3_gauge.py` (SF3 Nitro container decoder & animation extractor)
- Reference captures: [frame 0](images/original-frame0.png), [frame 1](images/original-frame1.png).

## Usage

Run the tools from the repository root using standard Python 3 (no third-party dependencies required):

```bash
# Star Force 1 / 2 / 3 Touch Interaction Audit (ARM9 + all overlays)
python3 scripts/starforce/audit_nds_touch.py /path/to/ssr1d.nds /path/to/ssr2d.nds /path/to/ssr3b.nds

# Star Force 2 extraction
python3 scripts/starforce/extract_starforce2_gauge.py \
  '/path/to/1722 - Ryuusei no RockMan 2 - Berserk x Shinobi (J)(Caravan).nds'

# Star Force 3 extraction
python3 scripts/starforce/extract_starforce3_gauge.py \
  '/path/to/Ryuusei no Rockman 3 - Red Joker (Japan) (Rev 1).nds'
```

Default exports are written to `exports/starforce/sf2/` and `exports/starforce/sf3/` respectively (ignored by git). Optional arguments `--output`, `--preview`, and `--raw-output` can be used to customize output paths.
