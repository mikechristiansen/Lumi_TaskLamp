# The original lamp and case fit

Notes on the stock Daylight Lumi Task Lamp (old, one-button version, model A35500 family) and the space available for a replacement board. Dimensions come from photos and calipers on one lamp, so treat them as a starting point and check against your own unit.

## The lamp
| Item | Value |
|---|---|
| Models | A35500 (AU), D35500 (UK), U35500 (US); x35501 is satin black |
| Published output | 1,320 lm, about 4,000 lux at 30 cm, 6,000 K, 15 W |
| Controls | one switch cycling 2 brightness levels |
| Power | external 24 V DC, 1 A adapter. The lamp has no mains wiring |
| Manufacturer pages | https://daylightcompany.com/en-us/pages/lumi |

Specs vary between published sheets (CRI 80+ versus 95+, lux 3,800 versus 4,000), so check the label on your own lamp.

## The stock control board
Board marking `LH-35500-24U-R V B2` (dated 20240315), all components on the top side, bare copper on the bottom.

| Ref | Part | Role |
|---|---|---|
| U1 | XL4301 buck, constant-current | LED driver |
| U2 | `LY0201`, 8-pin, unidentified | reads the button and sets the brightness level |
| Q1 | 78L05 | 5 V for U2 |
| D1 | SS54F Schottky | buck diode |
| L2 | 47 uH inductor | buck inductor |
| two 100 uF 35 V electrolytics | input and output bulk | |
| K1 | tact switch | the button, at the centre of the board |

The LED board is a single aluminium strip (silkscreen reads roughly `LH-35500-2835-24V-REV1.3 2024.07.26`) with about 90 to 100 2835 LEDs, fed through two wires (L+ and L-).

### Measured on one lamp
| Setting | LED voltage | LED current | LED power |
|---|---|---|---|
| High | 19.55 V | 0.574 A | 11.2 W |
| Low | 19.0 V | 0.306 A | 5.8 W |

Voltage barely moves while current halves, so the stock lamp dims by lowering the regulated current (analog dimming), not by PWM. The replacement board uses a PT4115 driver with a PWM dim input at 20 kHz instead (see [design-notes.md](design-notes.md)).

## Stock board geometry
Outline 48 x 32 mm with two mounting holes 32 mm apart. Using a frame with the origin at the bottom-left corner (u along the 48 mm length, v along the 32 mm width, viewed from the component side):

| Feature | u (mm) | v (mm) |
|---|---|---|
| Mounting hole A | 8.2 | 14.9 |
| Mounting hole B | 40.2 | 14.5 |
| K1 button centre | 24.2 | about 11.7 (3 mm off the hole line) |

The 24 V wires enter at the left edge (u = 0) and the LED wires leave at the right edge (u = 48). Hole and outline positions are good to about 0.5 mm. Component positions are rougher (1.5 to 2 mm).

## Space in the lamp head
Measured from the line through the two mounting holes, looking into the head (photo `photos/teardown/IMG_5057.jpg`, scale from the 32 mm hole spacing, accuracy about 1.5 to 2 mm):

| Direction | Free space from the hole axis |
|---|---|
| Up, towards the screw-boss rail | about 24.6 mm |
| Down, outside the central window | about 11.8 mm |
| Down, inside the central window (about 48 mm wide) | about 19 to 21 mm |
| Left / right | about 48 to 50 mm each way from the hole midpoint |

The usable pocket is about 97 mm wide and 36 mm tall, with the stock board sitting in a 48 mm wide notch in the lower rib. The design limit used for this board is **95 x 35 mm**, placed 24 mm above and 11 mm below the hole axis and centred between the holes. That leaves under 1 mm to each rib, so check fit with a printed or cardboard template before ordering. STL models of both boards are in [`mechanical/`](../mechanical/).

Height is the main unknown: the bottom (cable-channel) long edge has the most vertical room, so tall parts (L2, C3) go there, and the top edge near the button is low-profile. Measure the clearance above the board plane on your own lamp.
