# Open control board for the Daylight Lumi Task Lamp

[![KiCad checks](https://github.com/mikechristiansen/Lumi_TaskLamp/actions/workflows/kicad-checks.yml/badge.svg)](https://github.com/mikechristiansen/Lumi_TaskLamp/actions/workflows/kicad-checks.yml)

An open-source, ESPHome-powered replacement for the control electronics of the Daylight Company **Lumi Task Lamp** (old, one-switch version, model A35500). It adds Home Assistant control, smooth dimming, an addressable ambient light strip, a Bluetooth proxy and over-temperature protection, on a hand-solderable board that fits the original case.

> Unofficial and independent. This project is not made by, endorsed by or affiliated with The Daylight Company. Product names belong to their owners. You open and modify your lamp at your own risk, and mains and 24 V wiring should only be handled by someone who knows what they are doing.

[![The Daylight Lumi Task Lamp (image: The Daylight Company, linked from their site)](https://daylightcompany.com/cdn/shop/files/ZCLS7900.jpg?v=1791275684&width=1600)](https://daylightcompany.com/en-us/pages/lumi)

*The lamp this board is designed for. Image from [The Daylight Company](https://daylightcompany.com/en-us/pages/lumi), linked rather than copied; it belongs to them and is not covered by this project's licences.*

![Control board, 3D render](docs/images/control-iso.png)

## What you get

- **Wi-Fi and Home Assistant:** native ESPHome API, OTA updates, no cloud.
- **Smooth, silent dimming** of the stock LED board with the PT4115 constant-current driver. PWM runs at 20 kHz, above hearing range.
- **Ambient light strip:** a 150 x 8 mm strip of 8 x WS2812B pixels that plugs onto the control board.
- **Bluetooth proxy** for Home Assistant (ESP32-C6, Wi-Fi 6 and BLE).
- **Temperature sensor and protection:** an NTC on the board reports temperature, and the lamp turns itself off above 70 C.
- **24 V supply monitor,** status LED, uptime, Wi-Fi signal and reset-reason diagnostics.
- **Keeps the original button (K1):** click toggles the lamp, long press toggles the ambient strip.

## How it works

24 V in, then a PTC fuse and TVS, then an AP63205 buck to 5 V, then an XC6220 LDO to 3.3 V for the ESP32-C6-WROOM-1. The lamp LEDs run from the 24 V rail through a PT4115 driver (about 0.55 A) dimmed by PWM on GPIO6. The pixel strip data goes through a 74AHCT1G125 level shifter from GPIO7.

| Function | GPIO |
|---|---|
| LED dim PWM | 6 |
| Pixel data (via level shifter) | 7 |
| Button K1 | 2 |
| NTC thermistor | 1 |
| Status LED | 3 |
| 24 V monitor (divider) | 0 |
| Flashing header J4 | UART 16/17, BOOT = 9, EN |

The full schematic is in [docs/schematic-lumi-control-v0.2.pdf](docs/schematic-lumi-control-v0.2.pdf).

## Repository layout

| Path | Contents |
|---|---|
| `hardware/kicad/lumi-control/` | Control board (KiCad) |
| `hardware/kicad/lumi-neopixel-strip/` | LED strip board (KiCad) |
| `hardware/kicad/jlcpcb/` | Ready-to-order gerbers, BOM and placement files |
| `hardware/bom/` | Bill of materials as CSV (also in `docs/bom.md`) |
| `esphome/` | Firmware: `lumi-tasklamp.yaml` plus a secrets template |
| `docs/` | Assembly guide, bill of materials, design notes, original-lamp and case-fit notes, renders |
| `photos/` | Teardown photos of the original lamp (location data removed) |
| `mechanical/` | STL models of the boards for case fit checks |

## Build it

1. **Order the boards:** upload `hardware/kicad/jlcpcb/control/lumi-control-gerbers.zip` and the strip zip to a PCB fab, bare boards, 2 layers, 1.6 mm.
2. **Order the parts:** see the [bill of materials](docs/bom.md). It lists specifications with suggested parts, so you can use whatever you can source.
3. **Assemble:** follow the interactive **assembly guide**: open it at https://mikechristiansen.github.io/Lumi_TaskLamp/ , or open `docs/assembly-guide.html` in a browser. It builds the board in seven staged steps with a test after each. Solder paste and a hot plate work well. A pixel strip section covers the LED bar.
4. **Flash:** connect a 3.3 V USB-serial adapter to header J4 (pin 1 = GND, then TX, RX, EN, BOOT, 3V3). Hold BOOT to GND and tap EN to enter download mode, then flash the firmware. Updates after that are over Wi-Fi.
5. **Firmware:** copy `esphome/secrets.yaml.example` to `secrets.yaml`, fill in your Wi-Fi details and keys, then install `lumi-tasklamp.yaml` with ESPHome (the Home Assistant ESPHome Device Builder works fine).

Never connect the adapter's 3.3 V and the 24 V supply at the same time.

## Status and known issues

Tested on a hand-built board: 24 V input, 5 V and 3.3 V rails, Wi-Fi, OTA, Bluetooth proxy, LED driver and dimming, and the WS2812B ambient strip.

- **v0.1 and v0.2:** the first boards ordered are v0.1. This repository is v0.2, which moves the EN switch (SW1) clear of the rubber case button. The board silkscreen still reads v0.1.
- **Board temperature reads high:** the thermistor sits near the ESP32, so it reads several degrees above room temperature. Treat it as board temperature.
- **J3 (NeoPixel header) is on the back layer,** so test-fit the strip before soldering it.
- **SW1 and SW2 (EN and BOOT)** are not needed after flashing and are normally left off.

## Licences

| Content | Licence |
|---|---|
| Hardware design | CERN-OHL-S-2.0 ([LICENSE-HARDWARE](LICENSE-HARDWARE)) |
| Firmware and scripts | MIT ([LICENSE](LICENSE)) |
| Documentation and photos | CC BY-SA 4.0 ([LICENSE-DOCS](LICENSE-DOCS)) |

Details in [LICENSING.md](LICENSING.md). The original lamp firmware and vendor documents are not included.

## Credits

Designed and built by Mike Christiansen, with the help of Claude (Anthropic) for design, firmware and documentation. Uses Espressif's ESP32-C6-WROOM-1 KiCad library (CC BY-SA 4.0).
