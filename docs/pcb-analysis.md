# Original PCB Analysis – old Lumi (board `LH-35500-24U-R V B2`, dated 20240315)

Photos: `photos/original-pcb/IMG_5051.jpg` (control PCB top), `IMG_5054.jpg` (control PCB bottom), `IMG_5053.jpg` (lamp head with LED board).
Items marked **(?)** are read from a photo and need confirmation with a multimeter / better macro shots.

## Architecture (as seen)

```
 24V DC in (red / black wires; silkscreen reads +12V but supply is 24V, 1A per owner)
   |
   +--> 100uF/35V electrolytic (input) 
   +--> 78L05 (Q1, UMW, SOT-89) --> 5V --> U2 (8-pin MCU?) + K1 button
   +--> U1 XL4301 buck CC driver --> L2 (47uH) --> LED+ / LED- (2 wires to aluminium LED PCB)
              ^ D1 SS54F (Schottky), 100uF/35V output cap, R "R160" sense (?)
   U2 ---> drives U1 dimming / enable (?)   K1 tact switch --> U2
```

## Components

| Ref | Marking | Part (probable) | Role |
|---|---|---|---|
| U1 | `XLSEMI XL4301ET` (date 45245) | XL4301 – 180 kHz, 3 A buck, constant-current capable, Vin 8–40 V | LED current driver |
| U2 | `LY0201` + lot code | Unidentified 8-pin SOP (likely small MCU or dimming controller) **(?)** | Reads K1, sets 2 brightness levels |
| Q1 | `78L05` / UMW 502 | 78L05, 5 V LDO, SOT-89 | Logic supply for U2 |
| D1 | `SS54F` | 5 A / 40 V Schottky | Buck catch diode |
| L2 | `470` | 47 µH power inductor | Buck inductor |
| C (x2) | `100 35V` | 100 µF 35 V electrolytics | Input / output bulk |
| K1 | tact switch | Brightness/on-off button (mounted at board centre) | User control |
| R "R160" | 0.16 Ω **(?)** | Current sense | Sets LED current (XL4301: I = ~0.11 V / Rcs, so ~0.69 A for 0.16 Ω — if the only sense R) |
| L+ / L- | solder pads left edge | 2 wires to LED board | single LED channel |
| +12V (silkscreen) / GND | solder pads right edge | red / black wires | 24 V DC input (silkscreen label looks wrong/inherited) |

## Key findings
- **Input is 24 V DC, 1 A** (owner-confirmed adapter rating; the silkscreen says `+12V` but the board name `...-24U-R` and the 35 V caps fit 24 V). The adapter is external; **no mains on this board**, which makes the ESP replacement much easier and safer.
- 24 V is within the XL4301 (8–40 V), the 35 V caps and the 78L05 (max ~30 V in) ratings, but leaves only ~11 V headroom on the caps – keep the replacement's input stage rated ≥35 V.
- **One LED channel**, driven by a buck constant-current converter, not simple PWM on a MOSFET. The LED string voltage must be below the 24 V input – measure it.
- **One momentary button** (K1) is on the PCB itself, so the lamp's 2 brightness levels are produced by a small controller (U2) toggling the driver.
- 15 W published ÷ 24 V ≈ 0.63 A input. That agrees with the 0.16 Ω sense resistor (≈0.69 A LED current via 0.11 V / R), so the LED string is probably ~18–21 V (≈15 W). Still to measure.
- Because Vin is 24 V, the buck output can be up to ~22 V, so a series LED string at ~20 V is plausible (previous 12 V assumption was wrong).

## To verify (before designing)
1. Photograph the **bottom side** of the PCB and the polarity of the 24 V adapter plug (rating already known: 24 V, 1 A).
2. Identify **U2 `LY0201`** and trace which pin connects to U1 (EN? CS? a dimming network on R5/R9/R10?).
3. Measure LED string voltage and current at low and high settings; scope the node U2→U1 for PWM frequency/duty.
4. Read the XL4301 datasheet's typical circuit for the dimming/enable method.
5. Measure board outline and the two mounting holes (visible near U2/Q1 corner and near L+ corner) – the outline is roughly 2:1 rectangle; get mm dimensions.

## Replacement implications
- **Easiest drop-in:** keep XL4301 stage (or a modern CC buck) and replace U2 with an ESP32 that sets brightness by PWM into the driver's control node, or by adding a MOSFET shunting/adjusting the sense network. Final method depends on how U2 currently dims.
- **Power:** 24 V → 3.3 V should use a small buck (e.g. a 36 V-rated part such as AP63203/MP2315-class), not a linear regulator – an LDO from 24 V would dissipate too much. Replace Q1.
- Keep K1 footprint (or use GPIO + touch) so the lamp retains its button.
- Parts to keep or replace: replace U2 + Q1; reuse inductor/diode/caps unless redesigning the driver.

## Measurements and findings added from photos 5053 / 5054

### Measured LED voltage (owner)
| Setting | Voltage across LEDs |
|---|---|
| High | 19.55 V |
| Low | 19.0 V |

**Interpretation:** a DMM across the LEDs reads only 0.55 V lower on "low". If dimming were PWM, the average would fall roughly in proportion to duty (about half at 50 %). A small drop like this is what an LED string does when its **current is reduced** (forward voltage falls slowly with current), so the lamp most likely dims by **lowering the XL4301's regulated current (analog dimming)**, not by PWM. This should be confirmed with a scope on the LED node (look for ripple only at ~180 kHz buck frequency, no low-frequency PWM) and by measuring LED current in both states.

### Measured LED current (owner)
| Setting | LED voltage | LED current | LED power |
|---|---|---|---|
| High | 19.55 V | 0.574 A | 11.2 W |
| Low | 19.0 V | 0.306 A | 5.8 W |

- **Analog dimming confirmed (very likely):** current drops to 53 % while voltage only moves 0.55 V, so the stock lamp reduces regulated current rather than PWM-ing.
- High current 0.574 A is lower than my 0.69 A estimate from the "R160" marking; equivalent sense resistance is ~0.19 Ω (if XL4301 V_CS = 0.11 V). Low = ~0.36 Ω equivalent, i.e. U2 switches/changes something in the sense or feedback network for the low level. Check R5/R9/R10/R11 and U2 pins to see which.
- Input power estimate at high: 11.2 W / ~0.9 efficiency ≈ 12.5 W ≈ 0.52 A at 24 V (published "15 W" is a rating, not measured draw).

### LED board (`IMG_5053.jpg`)
- Single long aluminium-core strip, silkscreen roughly `LH-35500-2835-24V-REV1.3 2024.07.26` (read from photo; confirm). 2835 LED package, warm-looking phosphor (6000 K per spec).
- Roughly 90–100 LEDs in two staggered columns; four unplated holes along the board. Count exactly and note the string layout.
- Total string voltage ≈ 19–19.5 V at 0.69 A. With 2835 LEDs at ~3.0–3.3 V that suggests **6 in series, many strings in parallel** (≈16 parallel strings of 6 ≈ 36 mA each at 0.574 A for ~96 LEDs) – inference only; verify by tracing or counting.
- The control PCB sits in the head beside/behind the LED strip and feeds it through two pads (the two solder points visible mid-board). 

### Control PCB bottom (`IMG_5054.jpg`)
- **No components on the bottom**, only ground-plane/copper pour and a few traces; all parts are on the top, which makes the replacement layout straightforward (single-sided assembly).
- Two mounting holes, diagonal across the board; red/black input wires leave from the top edge.
- Thin red and bare copper enamelled wires visible at lower left are probe/jumper wires, not part of the original design.
- Board outline: **48 x 32 mm** (owner-measured). The case has more room than this; available envelope and mounting hole positions still to be measured.

## Updated replacement implications
- Because the stock dimming is analog current reduction through the XL4301, a replacement should either (a) keep the XL4301 and adjust its sense/feedback node with a PWM-filtered or switched resistor from the ESP, or (b) swap in a driver with a proper dimming pin. The XL4301 datasheet does not give an obvious dim pin, so (a) is the likely route; this needs the bottom side/top side trace-out of U2's outputs.
- Verify with a continuity check which U2 pins go to the sense resistor network (R5/R9/R10/R11 area).
