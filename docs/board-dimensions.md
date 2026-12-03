# Stock control PCB – dimensions (estimated from photos)

Method: perspective-corrected measurements from `IMG_5054.jpg` (bottom, whole board visible) and `IMG_5051.jpg` (top, partly cropped), scaled using the owner's figures: board **48 x 32 mm**, mounting holes **32 mm** apart, K1 button centred between holes and **3 mm off** the hole centre line.
Cross-check: the bottom photo independently gave a hole spacing of **32.0 mm** (matches the owner's measurement), so those numbers are good. Top-side component positions are rougher.

**Confidence:** holes / outline / wire edge **±0.5 mm**; components **±1.5–2 mm** (oblique photo, tall parts shifted). Confirm anything critical with calipers.

## Frame (top view, components facing you)
- Origin = bottom-left corner of the board; **u** runs right along the 48 mm length (0–48), **v** runs up along the 32 mm width (0–32).
- Left edge (u = 0) = the **24 V wire edge**. Right edge (u = 48) = the **LED output edge** (L+/L-).
- Bottom long edge (v = 0) = the **U2 / Q1 side**. Top long edge (v = 32) = the **U1 / D1 / L2 side**.

## Reliable features
| Feature | u (mm) | v (mm) | Notes |
|---|---|---|---|
| Mounting hole A | 8.2 | 14.9 | ring Ø ≈ 3.8 mm outer (drill probably ~3.2 mm; measure) |
| Mounting hole B | 40.2 | 14.5 | 32.0 mm from hole A |
| Hole centre line | – | ≈ 14.7 | ≈ 1.3 mm below the board's centre line (v = 16) |
| K1 button centre | 24.2 | ≈ 11.7 | owner: centred between holes, 3 mm off their line (toward U2 side) |
| 24 V pad (red) | 0–1 | ≈ 22–24 | wire enters at the left edge |
| GND pad (black) | 0–1 | ≈ 29 | |
| LED output pads L+ / L- | ≈ 44–48 | ≈ 5–12 | cropped in top photo – measure |

## Approximate component centres (±2 mm)
| Part | u | v | Notes |
|---|---|---|---|
| Q1 78L05 (SOT-89) | 2 | 17 | next to wire edge |
| U2 `LY0201` (SOP-8) | 8 | 6.5 | near bottom edge, close to hole A |
| C8 / C9 (small SMD caps) | 6–10 | 9–12 | beside U2 |
| Input cap 100 µF/35 V (Ø ≈ 6.3 mm) | ≈ 5 | ≈ 28 | tallest item near the wire edge |
| U1 XL4301 (SOP-8) | 19 | ≈ 29 | top edge |
| D1 SS54F | ≈ 32 | ≈ 29 | top edge |
| L2 47 µH inductor (≈ 7–8 mm square) | ≈ 41 | ≈ 28 | tallest/bulkiest part, right end |
| Output cap 100 µF/35 V | ≈ 44 | ≈ 27 | right end |
| Sense resistor "R160" | ≈ 43 | ≈ 21 | |

Large circular silkscreen ring around K1 (Ø ≈ 30 mm) is just a graphic.

## Implications for the new board
- Keep the **hole pattern** (32 mm centres, 8.2 mm from the wire edge, ~14.7 mm from the U2-side edge) so it drops onto the existing bosses; board can grow beyond 48 x 32 mm wherever the case allows.
- Put K1 at **(24.2, 11.7)** and keep ≥ 8 mm free above it for the plunger/cap if the case has an actuator — measure the case.
- 24 V wires arrive at the left edge; LED wires leave at the right edge – keep those two edges' pads, ideally with strain relief.
- Antenna end of the C6 module should point toward a free edge (e.g. the U2/bottom edge or beyond the board outline).
