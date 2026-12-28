# Legacy Collection gallery

Run [lc_gallery.py](../../scripts/lc_gallery.py) from the knowledge base with Python 3.10 or newer. It opens the Steam installation read-only. The default patch lookup also needs the local [message index](lc-text.md). Pass `--steam` with your Steam library's `steamapps/common` directory if needed. `EXE_REVERSE_LOCAL_DIR` selects the same private data root as the text tools.

## Find a card

```sh
python3 scripts/lc_gallery.py --game exe4 --number 021
python3 scripts/lc_gallery.py --printed 137-B018
python3 scripts/lc_gallery.py 加农 --export --size all
python3 scripts/lc_gallery.py --kind art --volume 1 --position 367 --export
python3 scripts/lc_gallery.py --kind card --position 181 --size preview --export
```

The default output is JSON Lines. Without `--export` or `--browse`, the tool only reads headers and metadata. `--export` copies the selected PNGs unchanged to `private/lc/gallery`. It defaults to full resolution and also accepts `--size preview`, `icon` or `all`. Keep these files private. Export writes a temporary copy and uses a hard link to publish the complete PNG, so the private directory must support hard links. A second export reuses identical files and stops if a file differs.

## Browse offline

```sh
python3 scripts/lc_gallery.py --browse --export
python3 scripts/lc_gallery.py --kind card --browse
python3 scripts/lc_gallery.py --kind art --browse
```

Open the printed HTML path locally. The three commands build separate catalogs for mapped patch cards, the entire card image group, and artwork. Each HTML file uses relative image links. With `--browse` alone, clicking opens the preview. Adding `--export` copies all three sizes and links to the 1080p image. Rebuilding replaces that catalog. CLI filters apply to JSON lookups. Use the search box and dropdown for a built catalog.

## Numbering and coverage

| Field | Meaning |
| --- | --- |
| `game`, `number` | Game and three-digit Simplified Chinese reader number, checked against the first line of the corresponding `kaizouNNNa.msg`. |
| `name` | Second line of EXE4's reader message or EXE5/6 patch name in the game text table. Search accepts any indexed language. |
| `printed` | ID on the pictured card, mapped by series and position. This can repeat across games. |
| `position` | One-based position within the volume's card or art group in the archive. The launcher menu may order items differently. |
| `entries` | Zero-based full, icon and preview directory indices. These are local to the volume. |

The card group contains 511 positions. The patch join maps 363 positions to 361 distinct game/number pairs (133 EXE4, 111 EXE5, 117 EXE6). Other cards remain available via `--kind card`. The art group contains 534 positions in Vol. 1 and 578 in Vol. 2. No separate card backs, artwork captions or menu order have been identified. The tool does not infer a ROM ID from a card's printed number.

- EXE4 021 maps to position 21, ID 134-A021. The series changes at 031, 061 and 091. The Soul cards 121–132 are at positions 183–194. Position 181 shows 000 and ID 134-B001. The Simplified Chinese reader calls it 133, while the other reader languages show 000. Keep the original headings in `reader_heading`.
- EXE5 094 maps to position 288, ID 136-B044. EXE6 071 maps to position 420, ID 137-B018.
- EXE5 111 and EXE6 117 each have two Bass Cross positions with different icons. All four images carry 136-D001. A lookup by printed ID returns all four.

## Archive checks

In each `launcher/data/volN.dat`, the little-endian 32-bit count precedes 12-byte records of key, absolute payload offset and byte length. The tested directories contain 3,033 and 4,729 entries. The tool checks the directory digest and total file length before positional lookup. After a layout change, inspect the runs and recheck the joins before updating the constants.

Full images, square icons and previews are stored in separate runs. Match each by the same relative index within its run. For both art groups the preview run used here starts after four extra landscape images. Header checks cover every selected image. Full images are 1920×1080, icons 128×128 and previews 800×450 except Vol. 1 artwork 367 and 369, whose previews are 1920×1080. The mapping was checked by comparing full and preview images at reduced resolution, inspecting the printed series on the cards and checking reader labels. The repeated Bass Cross artwork requires retaining the individual positions even when the previews look alike.
