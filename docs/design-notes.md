# Design notes

Why the board looks the way it does.

## Goals
- Drop into the original lamp head: same mounting holes, 24 V in, two wires to the LED board, the original button position.
- Keep the stock behaviour (button toggles the lamp) and add smooth dimming, restore-on-boot, an auto-off timer, Home Assistant control and OTA updates.
- Add a small WS2812B ambient strip.
- Single-sided assembly, 2 layers, easy to hand solder.

## Power
Stock lamp at full brightness: 19.55 V x 0.574 A = 11.2 W at the LEDs, about 12.5 W (0.52 A) from the 24 V supply. The ESP32-C6 and regulators take about 0.5 W, leaving roughly 8 W of headroom on a 24 W supply. A WS2812B pixel draws up to about 60 mA at full white, so the 8-pixel strip is about 0.5 A at 5 V (2.4 W). Limit brightness in ESPHome if you lengthen the strip.

## Blocks
| Block | Part | Notes |
|---|---|---|
| MCU | ESP32-C6-WROOM-1-N4 | Wi-Fi 6, BLE 5, pre-certified antenna. ESPHome needs the ESP-IDF framework. Zigbee is not in mainline ESPHome. |
| 24 V to 5 V | AP63205 | 2 A buck, feeds the strip and the 3.3 V LDO. D1 (SMBJ26A TVS) and F1 (PTC) protect the input. |
| 5 V to 3.3 V | AP2112K-3.3 class LDO | Tested with XC6220B331MR-G (same SOT-23-5 pinout). |
| LED driver | PT4115, R1 0.18 ohm | About 0.55 A, close to the stock 0.574 A at high. Dimmed by PWM on its DIM pin. |
| Dimming | ESP32 LEDC, 20 kHz | 5 kHz gave an audible whine from the inductor and ceramic capacitor, so keep the PWM above hearing range. |
| Strip data | SN74AHCT1G125 plus 330 ohm | Level shifts 3.3 V to 5 V, since WS2812B needs about 3.5 V logic high. |
| Button | K1 (SW3), tact switch | Click toggles the lamp, a long press toggles the strip. |
| Temperature | 10 kohm NTC (TH1) with a 10 kohm pull-up | Reads board temperature; the firmware turns the lamp off above 70 C. |
| Supply monitor | R8 100k / R9 10k divider on GPIO0 | Scale x11, reads the 24 V rail. |
| Status LED | D3 on GPIO3 | ESPHome `status_led`: blinks when Wi-Fi or the API is down. |

## GPIO map
| Function | GPIO |
|---|---|
| Supply monitor (ADC) | 0 |
| NTC (ADC) | 1 |
| Button K1 | 2 |
| Status LED | 3 |
| LED dim PWM | 6 |
| Pixel data | 7 |
| Expansion header J5 (not fitted): IO10, IO11, SDA 22, SCL 23 | 10, 11, 22, 23 |
| Flashing header J4: TX 16, RX 17, BOOT 9, EN | 16, 17, 9 |
| USB D- / D+ test pads | 12 / 13 |

Strapping pins (GPIO4, 5, 8, 9, 15) are not driven at boot. GPIO8 has a pull-up.

## Choices worth knowing
- **Stock LED board is reused.** About 19 V string, two wires. A new tunable-white LED board (warm plus cool, three wires) would need a second driver, which the board does not have.
- **Addressable LEDs are not the main light.** They flicker under PWM, have lower colour quality and 8-bit dim steps, so they stay as the ambient strip.
- **No USB connector.** Flash over the UART header J4, then update over Wi-Fi.
- **Flashing power:** never connect the adapter's 3.3 V and the 24 V supply together.

## Firmware
[`esphome/lumi-tasklamp.yaml`](../esphome/lumi-tasklamp.yaml): dimmable lamp light, ambient strip, button, auto-off timer, supply voltage and board temperature sensors, Bluetooth proxy, status LED and Wi-Fi diagnostics.
