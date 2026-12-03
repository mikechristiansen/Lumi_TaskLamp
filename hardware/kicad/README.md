# KiCad projects

KiCad 10 (files saved in the 9.0 format). Both boards are 2-layer and designed for hand assembly with solder paste and a hot plate.

| Project | Purpose |
|---|---|
| `lumi-control/` | ESP32-C6 control board: 24 V in, 5 V and 3.3 V rails, PT4115 LED driver, WS2812B data output, button, NTC, status LED. |
| `lumi-neopixel-strip/` | 150 x 8 mm strip of 8 WS2812B pixels that plugs onto the control board's J3 header. |

Order files are in [`jlcpcb/`](jlcpcb/), the bill of materials in [`../bom/`](../bom/) and [`../../docs/bom.md`](../../docs/bom.md), and a PDF of the schematic in [`../../docs/`](../../docs/). Design background is in [`../../docs/design-notes.md`](../../docs/design-notes.md).

## Control board (`lumi-control`)
- **Blocks:** 24 V input (F1 PTC, D1 TVS, C1/C2) to an AP63205 5 V buck to a 3.3 V LDO. A PT4115 drives the stock LED board (R1 0.18 ohm, about 0.55 A) with PWM dimming on GPIO6. A 74AHCT1G125 level-shifts the pixel data (GPIO7) to the 5 V strip header J3. The ESP32-C6-WROOM-1-N4 has the button K1 (SW3), an NTC (TH1), a status LED (D3), a 24 V monitor divider and a UART header J4 for flashing.
- **Headers:** J1 24 V in (pin 1 = +24 V), J2 LED out (pin 1 = LED+), J3 pixel strip (5V, GND, DIN, GND, 5V; on the back layer), J4 flashing (GND, TX, RX, EN, BOOT, 3V3). J5 (7-pin expansion: 3V3, SDA, SCL, GND, 5V, IO10, IO11) is not fitted. SW1 (EN) and SW2 (BOOT) are optional.
- **Layout:** the antenna end of the module overhangs the left board edge. Tall parts (L1, L2, C3) sit on the bottom (high) edge, and the top edge near the button is low-profile. The board fits a 95 x 35 mm envelope plus the J3 tab. See [`../../docs/original-lamp.md`](../../docs/original-lamp.md) for the case measurements.
- **Checks:** ERC is clean and DRC has no errors. The remaining DRC items are silkscreen warnings.
- **3D models:** the ESP32 module model is in `libs/3rdparty/`. U5 and the unfitted headers are marked do-not-populate, so they don't show in 3D renders unless you turn that off.

### GPIO map
DIM_PWM = GPIO6, pixel data = GPIO7, NTC = GPIO1, K1 = GPIO2, status LED = GPIO3, 24 V monitor = GPIO0, UART = GPIO16/17, BOOT = GPIO9, GPIO8 pulled up, I2C = GPIO22/23, expansion IO10/IO11, USB D-/D+ test pads = GPIO12/13 (back side).

### Libraries
`libs/Espressif.kicad_sym` and `libs/Espressif.pretty` are Espressif's ESP32-C6-WROOM-1 symbol and footprint (CC BY-SA 4.0, see `libs/Espressif-LICENSE.md`). `libs/Lumi.kicad_sym` holds a hand-made PT4115 symbol (SOT-89-5: 1 SW, 2 GND, 3 DIM, 4 CSN, 5 VIN). `libs/3rdparty/stand-in/` has simple 3D stand-ins for the fuse, inductor and tact switch.

### Design rules
Minimum track and clearance 0.127 mm, via 0.6 mm with a 0.3 mm drill, copper-to-edge 0.3 mm (typical 2-layer fab limits).

## LED strip (`lumi-neopixel-strip`)
- 150 x 8 mm, 2 mm rounded corners. 8 x WS2812B (5050), 4 each side of a centre header, at an even 17.8 mm pitch with the outermost pixels at the board edges.
- Header J1 (5V, GND, DIN, GND, 5V) at the centre. Two 22 uF 0805 bulk caps (C1, C2) beneath it, and one 100 nF 0805 (C3 to C10) beside each pixel.
- +5V pour on the front, GND pour on the back, with GND pads dropping through vias.
- Data runs from the header DIN to D1 (right end) along the back, D1 to D4, across the middle, then D5 to D8 on the left. D8 DOUT is unused.
- Power: 8 pixels at up to about 60 mA is about 0.5 A at 5 V.
- WS2812B pinout: 1 VDD, 2 DOUT, 3 VSS, 4 DIN. The chamfered corner is pin 1.

## Other folders
- `tools/`: scripts for the STL exports (`regen_control_stl.sh`, `stl_union.py`).
- `tools/archive/`: the generator scripts that made the first draft. Do not run them over the current boards, see the note in that folder.
