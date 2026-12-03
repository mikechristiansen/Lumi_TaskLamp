# Teardown Notes

## Lamp overview
- Model / SKU: Old-version Daylight Lumi (A/D/U35500 family) – see [product-info.md](product-info.md)
- Purchase source / year:
- Power input (adapter ratings, connector type): published: 15 W, 2.1 m cable – verify from label
- Features: 1 switch, 2 brightness levels, single 6000 K daylight colour, no auto-shut

## Disassembly
Step-by-step with photo references (`photos/teardown/`).

1.

## Stock PCB(s)
| Board | Dimensions (mm) | Mounting holes | Photos |
|---|---|---|---|
| Main | | | |
| LED board | | | |
| Control/touch board | | | |

> First board photo analysed – see [pcb-analysis.md](pcb-analysis.md). Board: `LH-35500-24U-R V B2` (2024-03-15), 12 V DC input, XL4301 buck LED driver, single LED channel (2 wires to aluminium LED PCB), tact switch K1.

## Components identified
| Ref | Marking | Part | Function | Datasheet |
|---|---|---|---|---|
| U1 | | | MCU? | |
| U2 | | | LED driver? | |
| U3 | | | Regulator? | |
| Q? | | | | |

## Connectors / pinouts
| Connector | Pin | Signal | Notes |
|---|---|---|---|
| J1 | 1 | | |

## LEDs
- Count / arrangement: ~90–100 x 2835 LEDs on one aluminium strip, two columns (LH-35500-2835-24V REV1.3, 2024.07.26)
- Channels (single, warm/cool white, RGB): single channel, 2 wires
- Forward voltage / string voltage: 19.55 V high, 19.0 V low (measured across LEDs)
- Current per channel: 0.574 A high, 0.306 A low (measured); 11.2 W / 5.8 W
- Driver topology: XL4301 buck constant-current; dimming looks analog (current reduction), not PWM

## Controls
- Touch / buttons / dial / switch – how each is wired to the MCU:

## Behaviour observed
- Brightness steps, colour temp steps, memory on power-off, timers, PWM frequency, flicker:

## Open questions
-
