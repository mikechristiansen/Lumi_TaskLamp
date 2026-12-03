# Case envelope for the replacement PCB

Source: `photos/teardown/IMG_5057.jpg` (looking straight into the lamp head at the floor, flat-ish view). Scale: the two PCB mounting bosses either side of the button housing are **32 mm** apart = ~360 px (display) → **≈ 11.25 px/mm**. Accuracy ≈ ±1.5–2 mm (slightly oblique photo, no depth information).

## Datum
- **Hole axis** = line through the two PCB mounting bosses; **M** = midpoint between them (the button plunger/housing centre is ~2–3 mm off this line, as with the stock K1).
- In the photo (landscape view): u runs left-right along the hole axis, v runs up-down. **Up** = toward the screw-boss rail (the side the button is offset toward, i.e. the stock board's v = 0 / U2 side). **Down** = toward the cable channel/clip.
- Stock board relative to M: spans **u = ±24 mm**; top (v = 0) edge ≈ **14.7 mm above** the axis; bottom (v = 32) edge ≈ **17.3 mm below** it.

## Free space measured from the hole axis (to the ribs)
| Direction | Limit | Distance from hole axis / M |
|---|---|---|
| Up (toward screw-boss rail rib) | thin horizontal rib joining the screw bosses | **≈ 24.6 mm** |
| Down, outside the central window | thin horizontal rib below the bosses (has a gap over the middle) | **≈ 11.8 mm** |
| Down, inside the central window (u ≈ ±24 mm of M) | gap in that rib toward the cable channel; ends at the white cable clip / wall | **≈ 19–21 mm** (clip intrudes at ~19 mm near the centre) |
| Left | vertical rib | **≈ 47.6 mm** from M |
| Right | vertical rib | **≈ 49.9 mm** from M |

Interpretation: the "section with the button and screw holes" is a pocket about **97 mm wide x 36 mm tall** (24.6 up + 11.8 down), with a **48 mm wide notch** in the lower rib (the stock board's width) letting the board poke down ~5–9 mm further. Stock 48 x 32 mm board sits centred on M in that notch.

## Usable board outlines (hole axis fixed at 32 mm centres)
| Option | Size | Position relative to hole axis | Notes |
|---|---|---|---|
| A – stock outline | 48 x 32 mm | 14.7 up / 17.3 down, u ±24 | known to fit |
| B – wider, same height | up to ~90 x 36 mm | 24.6 up / 11.8 down (outside the notch) | gives lots of room left/right for ESP32 module + antenna |
| C – recommended starting point | ≈ 70 x 38 mm | up ≈ 20 / down ≈ 18 mm; only the central 48 mm may extend below 11.8 mm | keeps 3–4 mm clearance to each rib; antenna end overhanging the left or right free space |

Keep **≥ 2 mm clearance** from rib faces and don't assume rib faces are square (draft); verify with a 3D-printed or cardboard template before ordering.

## Things still unknown
1. **Height (depth) of the cavity** across the section. (Owner correction: **the BOTTOM long edge – the lower-rib / cable-channel side, opposite the side the button is offset toward – has the most height**, consistent with where the stock board put its tall parts. The top/button-offset edge is low-profile.) Still need actual mm clearances. You said the button edge has more height — please measure the clearance above the board mounting plane at: the button-side (up) edge, the opposite (down) edge, and the left/right ends.
   - Note: the stock tall parts (L2 inductor, 100 µF caps) sat on the **opposite** long edge to the one the button is offset toward (stock v ≈ 28–31 mm vs button side v = 0). Confirm which long edge really has more room before placing tall parts.
2. Which **short edge (left/right)** the 24 V wires should enter, and where the LED wires go – I can't tell from this photo which end of the old board faced which side.
3. Rib heights (can the board overlap any rib?) and the screw-boss diameters/heights (bosses at the far left/right ribs are not the PCB mounts).

## Owner constraint (2026-11-13, corrected)
**Maximum overall board envelope: 95 x 35 mm** (leaves clearance to the ribs). This corrects an earlier 95 x 45 mm figure, which did not fit.

Check against the measurements above: outside the central notch the pocket is ~36 mm tall (about 24.6 mm above the hole axis + 11.8 mm below), so **95 x 35 mm fits as a plain rectangle** with ~1 mm spare in height and ~1–2 mm per side in length (~97 mm wide pocket). Verify with a template.

Placement relative to the hole axis: **24 mm above / 11 mm below**, centred horizontally on the hole midpoint (±47.5 mm). That is 0.6 mm inside the upper rib and 0.8 mm inside the lower rib, so it is tight: if the template shows interference, shrink the height to 34 mm or let the central ~48 mm of the lower edge extend into the notch instead.
