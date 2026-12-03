# JLCPCB order files (regenerated 2026-12-03 from the v0.2 PCB (SW1/SW2 moved); the original v0.1 boards were ordered from the 2026-11-17 files)

| Board | Upload | Options |
|---|---|---|
| Control (`control/`) | `lumi-control-gerbers.zip` + `lumi-control-bom.csv` + `lumi-control-cpl.csv` | 2 layers, 1.6 mm, **SMT assembly, top side only** |
| NeoPixel strip (`strip/`) | `lumi-neopixel-strip-gerbers.zip` | 2 layers, 1.6 mm, no assembly (hand soldered) |

Not assembled by JLC (hand solder): **U5 ESP32-C6-WROOM-1-N4 (DNF, buy from Digikey)**, J1-J5 headers, TP1/TP2 pads, C11 (DNP), J5 (DNP). Mouse-bite/V-score: none needed.

Check in JLC's DFM/3D viewer before paying:
- **Part rotations** in the CPL are KiCad's own; JLC usually needs corrections for U5 (ESP32 module), U1-U4 (SOT-23/89/TSOT), SW1-SW3, D1-D3.
- **Unconfirmed parts:** L2 SMNR6045-470MT (C135307) is 6x6x4.5 mm (footprint is 6.3x6.3x3 - check height/fit); L1 FNR4020 (C167828, 4x4x2 vs 1.8 footprint); U3 PT4115 UMW C347356; D1 SMBJ26A clamps 42.1 V - check AP63205 abs-max; stock/extended-part fees for all lines.
