# EXEGP (A89J / A89E): the JP/US comparison

Both releases are at hand: the Japanese `A89J` and the US `A89E` (header title
`BATTLECHIPGP`, header code `A89E`, 8 MiB, header checksum valid). The two images share
1,867,045 of 8,388,608 bytes (22.3%).

## The same anchors

| Item | Address | A89J bytes | A89E bytes |
|---|---|---|---|
| ROM start | `0x08000000` | `2e0000ea24ffae51` | same |
| ARM boot | `0x080000C0` | `1200a0e300f029e1` | same |
| IRQ handler | `0x080000FC` | `0133a0e3023c83e2` | same |
| frame loop | `0x0800033C` | `10b500f07df900f0` | same |

## The differences seen so far

- `0x08002910` (the random source) differs: A89J starts `f0b5ff248e460168`, A89E starts
  `d218120efff7dcff`.
- `0x080309B0` (the chip effect dispatcher) differs.
- The JP data table addresses `0x082A3FC4` and `0x082A1AE0` are `0xFF` in the US image,
  so the US tables are at other addresses.

The JP side addresses are in [rom-map.md](rom-map.md) and [chips.md](chips.md).
