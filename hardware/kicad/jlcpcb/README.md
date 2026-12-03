# JLCPCB order files

Generated from the v0.2 PCBs on 2026-12-03.

| Board | Upload | Options |
|---|---|---|
| Control (`control/`) | `lumi-control-gerbers.zip` for bare boards. Add `lumi-control-bom.csv` and `lumi-control-cpl.csv` only if you want JLCPCB to assemble the SMD parts. | 2 layers, 1.6 mm, SMT on the top side only |
| LED strip (`strip/`) | `lumi-neopixel-strip-gerbers.zip` | 2 layers, 1.6 mm, no assembly (hand soldered) |

The prototype was assembled by hand from bare boards. The BOM and placement files here have not been used for an assembled order, so before paying for assembly:
- Check part rotations in JLCPCB's 3D viewer. The placement file uses KiCad's own rotations, and modules and small ICs usually need corrections.
- Check stock and class (basic or extended) for each LCSC number, and confirm the inductor heights against the footprints.

Not assembled by JLCPCB (hand solder): U5 (ESP32-C6 module), headers J1 to J5, the USB test pads, C11 and J5 (not fitted). No V-score or mouse-bites are needed.
