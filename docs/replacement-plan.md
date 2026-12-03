# Replacement PCB Plan (draft – based on old Lumi, 24 V / 1 A supply)

## Requirements
- Drop into the original head: same outline, 2 diagonal mounting holes, 24 V in (red/black), 2 wires out to the LED strip, K1 button position.
- Keep stock behaviour (2 brightness levels from one button) **plus** full dimming, restore-on-boot, auto-off timer, Home Assistant control, OTA.
- Add a small NeoPixel ambient light.
- Single-sided assembly (original bottom is bare).

## Power budget (24 V, 1 A = 24 W available)
Measured on the stock lamp: high = 19.55 V x 0.574 A = 11.2 W at the LEDs; low = 19.0 V x 0.306 A = 5.8 W (53 % of high current).
| Load | Power from 24 V |
|---|---|
| Main LEDs, high (incl. ~90 % driver efficiency) | ≈ 12.5 W (≈ 0.52 A) |
| ESP32-C6 + regulators | ≈ 0.5 W |
| Spare capacity (keep 15–20 % margin) | ≈ 8–9 W |
| NeoPixel rule of thumb | ~60 mA at 5 V (0.3 W) per full-white pixel |

NeoPixel allowance: **≈ 6 W** → about 20 pixels full white, or more at reduced brightness. Cap brightness in ESPHome; use a 1.5–2 A adapter for larger strips.

**Driver sizing target:** ~0.575 A at 100 % and ~0.30 A for the "low" preset (≈ 53 %). For a PT4115-style driver (0.1 V sense, verify) Rsense ≈ 0.17–0.18 Ω.

## Recommended hardware
| Block | Part | Why |
|---|---|---|
| MCU module | **ESP32-C3-MINI-1** (4 MB) – prototyping on ESP32-C3-DevKitM-1 | Cheap, certified module, great ESPHome support, native USB (flash without a USB-UART chip), RMT for NeoPixels, LEDC for dimming. Use the **-1U** only if you add an external antenna (not needed in plastic head). |
| 24 V → 5 V buck | **AP63205** (fixed 5 V, 2 A, 32 V max) or a 36–40 V part (e.g. LMR33630) for more surge margin | 5 V rail feeds NeoPixels; also source for 3.3 V. Add TVS (SMBJ28A) + 35 V input caps (reuse the stock 100 µF/35 V). |
| 5 V → 3.3 V | **AP2112K-3.3** (600 mA LDO) | Low noise, tiny, plenty for ESP32-C3 |
| Main LED driver | Option A: **keep XL4301 stage** and inject ESP-controlled offset into its CS node. Option B: swap to a dimmable CC buck such as **PT4115** (6–30 V in, DIM pin takes PWM or analog, 0.1 V sense) | Stock lamp appears to use analog dimming; B is cleaner for ESPHome but needs a new inductor/diode/sense resistor sized for ≈0.69 A. **Confirm each datasheet before committing.** |
| Dim signal | ESP32 LEDC PWM (≥ 5 kHz) → PWM into DIM pin (B) or RC filter (≈1 kHz corner) → analog offset (A) | Gives flicker-free dimming; keep a hardware minimum brightness |
| NeoPixels | **SK6812 RGBW** (or WS2812B), 5 V, ~8–12 pixels on a flex strip or small PCB behind the head | RGBW gives a proper warm white at lower current than RGB |
| NeoPixel data | **74AHCT1G125** (3.3 V→5 V level shift) + 330 Ω series R, 470–1000 µF cap across 5 V at the strip | Reliable data and protects the first pixel |
| Button | Keep **K1** (tact switch) → GPIO with internal pull-up, 30 ms debounce | Single click = on/off, double = level, long = ambient |
| Thermal sense (recommended) | 10 k NTC on LED aluminium board → ADC | Lets ESPHome derate brightness if overheated |
| Optional | VEML7700 ambient light sensor (I²C), status LED | Auto-brightness |
| Programming | Pads for USB D+/D−, GND, 3V3, BOOT (GPIO9), EN; or Tag-Connect TC2030 | First flash over native USB, then OTA |

## Proposed GPIO map (ESP32-C6-WROOM-1-N4, to finalise at layout)
Avoid strapping pins GPIO4/5/8/9/15 for anything that is driven at boot; GPIO9 = BOOT; GPIO12/13 = USB (leave unused/free); UART0 flashing on GPIO16 (TX) / GPIO17 (RX). Confirm the exposed pins on the module datasheet.
| Function | GPIO |
|---|---|
| Main LED dim (LEDC) | GPIO6 |
| NeoPixel data (RMT, through level shifter) | GPIO7 |
| Button K1 | GPIO2 |
| NTC (ADC) | GPIO1 |
| I2C SDA / SCL (optional) | GPIO22 / GPIO23 |
| 24 V monitor (ADC, R8/R9/C19 divider) | GPIO0 |
| Expansion header J5 spare IO | GPIO10 / GPIO11 |
| USB D- / D+ test pads (TP1/TP2) | GPIO12 / GPIO13 |
| Programming UART | GPIO16 / GPIO17, EN, GPIO9 (BOOT) |

## Open decisions
- [ ] Option A (keep XL4301) vs B (PT4115) – needs U2→U1 trace and LED current at both levels
- [ ] Number of NeoPixels and where they mount
- [ ] Whether to keep the 100 µF caps / inductor / Schottky (depends on option)
- [x] Stock board outline: 48 x 32 mm (case has extra room)
- [ ] Maximum usable envelope in the case (L x W x component height) and the 2 mounting hole positions/diameters

## ESPHome notes
See `esphome/lumi-tasklamp.yaml` (monochromatic main light + RGBW strip + button + auto-off).

## Decisions / direction (2026-11-13)
- **MCU chosen: ESP32-C6-WROOM-1-N4** (Wi-Fi 6, BLE 5, 802.15.4 for Zigbee/Thread). No capacitive touch needed – physical button K1 only.
- ESPHome on C6 requires the **ESP-IDF** framework. Wi-Fi/API works natively; Thread is supported; **Zigbee is not in mainline ESPHome** (community external component only, verify maturity and whether it can run alongside Wi-Fi) – start with Wi-Fi and treat Zigbee as a later option.
- **Fresh control board, built by JLCPCB (SMT assembly, single-sided, 2-layer).** No external USB; program over UART pads (TX/RX/EN/BOOT) then OTA.
- **Use an ESP32 module (WROOM/MINI style) for the pre-certified antenna.** Candidates: ESP32-C3-MINI-1 / ESP32-C3-WROOM-02 (smallest, RISC-V), or ESP32-WROOM-32E (most widely stocked). Keep the antenna end overhanging the board edge or over a copper-free keep-out; keep it away from the aluminium arm. Check JLC/LCSC stock before locking.
- **LED board: Phase 1 reuse the stock aluminium LED board** (95+ CRI 2835 string, 19 V, 2 wires). 
- **Do not use addressable (NeoPixel) LEDs as the main light** – see reasons in chat summary: PWM flicker, lower CRI/efficacy, 8-bit dim steps, data-chain and power issues. NeoPixels stay as the separate ambient strip only.
- **Phase 2 (optional): new tunable-white LED board** (warm + cool 2835 on JLC aluminium PCB, 3 wires: common +, two cathodes) – matches the new Lumi's 3 colour temperatures. Design the control board with a second CC driver footprint (DNP until needed).

## Chosen (2026-11-13)
- LED driver: **PT4115** (not XL4301). Dim input from ESP32 GPIO (PWM, optional RC filter for analog-style dimming).
- NeoPixel connector: **1x5 2.54 mm header, 5V-GND-DIN-GND-5V**.
- K1: SMD tact switch, **3 mm high**.
- See `docs/bom-candidates.md` for part numbers and open points.
