# EXEGP (A89J): the text groups

Generated from the ROM by `scripts/exegp_groups.py`. Do not edit by hand.

The master table `0x081CC844` has 201 entries, and they are **three identical 67-group bands**. This
document records that structure. `docs/exegp/notes/text-tables.md` records the three levels each entry
leads through.

## 1. Three bands

Each band of 67 groups has the same seven shared lists at the same relative positions, shared by the same
numbers of groups:

| Share | Band 0 (0–66) | Band 1 (67–133) | Band 2 (134–200) |
|---|---|---|---|
| 2 | `0x08440644` | `0x08443644` | `0x08457644` |
| 2 | `0x083B9364` | `0x083BA020` | `0x083C2808` |
| 2 | `0x08408770` | `0x08408AA0` | `0x0840B908` |
| 9 | `0x08433C44` | `0x08433E44` | `0x08434444` |
| 8 | `0x08572BB8` | `0x08576408` | `0x08599098` |
| 29 | `0x08723F80` | `0x08720F80` | `0x08709F80` |
| 11 | `0x08754490` | `0x08753A28` | `0x0873AB98` |

So the master table is one 67-group structure repeated three times, not 201 independent groups. The bands
differ only in which list addresses they name.

### The bands do not hold the same kind of entry

The bands are parallel in shape but **not in entry kind**:

| Band | Entry kind | Example |
|---|---|---|
| 0 | absolute pointers | group 0 starts `0x084406E4` |
| 1 | absolute pointers | group 67 starts `0x084436E4` |
| 2 | u32 offsets from the list own base | group 134 starts `0xA0`, so its target is `0x08457644 + 0xA0 = 0x084576E4` |

Band 2 offsets ascend and stay below `0x400000`. So the three bands are three parallel tables of the
same shape that use different addressing: two absolute and one relative. A reader must know which
band it is in before it can resolve an entry.

## 2. The size families

The group sizes cluster rather than spread:

| Strings in the list | Groups |
|---|---|
| 2 | 1 |
| 3 | 1 |
| 6 | 9 |
| 8 | 2 |
| 9 | 9 |
| 12 | 1 |
| 13 | 11 |
| 14 | 11 |
| 18 | 1 |
| 20 | 1 |
| 21 | 3 |
| 23 | 2 |
| 31 | 29 |
| 38 | 29 |
| 41 | 2 |
| 63 | 2 |
| 93 | 4 |
| 148 | 8 |
| 156 | 8 |

The clusters are the shared lists: a list of 29 strings serves 29 groups, a list of 11 serves 11, and so
on. That is why the families come in the same numbers as the shares.

## 3. What the bands are

Three bands with the same shape suggest three parallel sets. The most likely reading is one band per
language or per version, but that was not confirmed, and band 2 using relative addressing rather than
pointers means the three are not interchangeable.

| Band | Groups | Shared lists |
|---|---|---|
| 0 | 0–66 | 7 |
| 1 | 67–133 | 7 |
| 2 | 134–200 | 7 |

## 4. What this does not read

- **Which band is which.** The three bands have the same shape; which one a battle uses was not found.
- **The strings themselves.** The codes were not decoded to characters, so no group is named.
- **The 67 empty groups I first reported.** There are none: my first walk stopped at the first list whose
  address was not ascending, and that cut bands 1 and 2 short. The corrected walk reads all 201.

