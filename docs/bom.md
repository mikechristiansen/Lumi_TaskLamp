# Bill of materials

Every value below is a specification, not a stock list: use whatever you can buy that meets it. The "suggested part" column is what the prototype used. Digi-Key and LCSC numbers are given where known; search by manufacturer part number if one has changed. Prices and availability are yours to check with your supplier.

CSV versions: [`hardware/bom/lumi-control-bom.csv`](../hardware/bom/lumi-control-bom.csv) and [`hardware/bom/lumi-neopixel-strip-bom.csv`](../hardware/bom/lumi-neopixel-strip-bom.csv). The fab-ready assembly files for JLCPCB are in `hardware/kicad/jlcpcb/`.

## Control board

| Qty | Ref | Description | Package | Suggested part | Digi-Key | LCSC | Notes |
|---|---|---|---|---|---|---|---|
| 1 | U5 | ESP32-C6 module, 4 MB flash | ESP32-C6-WROOM-1-N4 | ESP32-C6-WROOM-1-N4 | 1965-ESP32-C6-WROOM-1-N4CT-ND |  | Antenna end must overhang the board edge. Needs a stencil/paste or careful drag soldering for the ground pad. |
| 1 | U1 | 24 V to 5 V buck, 0.6 A (AP63205) | TSOT-23-6 | AP63205WU-7 | AP63205WU-7DICT-ND | C2071056 |  |
| 1 | U2 | 3.3 V LDO, 600 mA, pinout 1 VIN, 2 GND, 3 EN, 4 NC, 5 VOUT | SOT-23-5 | AP2112K-3.3 (tested alternative: XC6220B331MR-G) |  | C51118 | Any LDO with this pinout works; check pin 1 against the datasheet. |
| 1 | U3 | LED driver (PT4115) | SOT-89-5 | PT4115 | 4518-PT4115CT-ND | C347356 |  |
| 1 | U4 | Level shifter (single buffer, 5 V tolerant, TTL input) | SOT-23-5 | SN74AHCT1G125DBVR | 296-4708-1-ND | C7484 |  |
| 1 | D1 | TVS, 26 V standoff | SMB (DO-214AA) | SMBJ26A | SMBJ26ALFCT-ND | C49238220 | Cathode (banded) on the +24 V side. |
| 1 | D2 | Schottky 3 A, 40 V | SMA (DO-214AC) | SS34 | 5399-SS34CT-ND | C8678 | Cathode (banded) towards VIN. |
| 1 | D3 | Red LED (status) | 0603 | Any red 0603 LED |  | C2286 | 0805 also fits on the pads. Cathode on the right pad (GND). |
| 1 | F1 | PTC resettable fuse, 1.1 A hold, 33 V | 1812 | MF-MSMF110/33X-2 | 118-MF-MSMF110/33X-2CT-ND | C7542972 |  |
| 1 | L1 | Inductor 4.7 uH, 2.5 A or better | 4 x 4 mm | SRN4018-4R7M | SRN4018-4R7MCT-ND | C167828 |  |
| 1 | L2 | Inductor 47 uH, 1.2 A or better, shielded | 6 x 6 mm (SRN6045 class) | SRN6045TA-470M | SRN6045TA-470MCT-ND | C135307 |  |
| 1 | R1 | 0.18 ohm 1 %, 0.5 W (LED current sense, about 0.55 A) | 1206 | RL1206FR-070R18L | 311-0.18LWCT-ND | C912784 | Sets the LED current; other values change brightness and heat. |
| 2 | R2, R7 | 1 kohm | 0603 | Any 0603 1 kohm |  | C21190 |  |
| 1 | R3 | 330 ohm | 0603 | Any 0603 330 ohm |  | C23138 | 0805 also fits for hand soldering. |
| 4 | R4, R5, R6, R9 | 10 kohm | 0603 | Any 0603 10 kohm |  | C25804 | R9 with R8 forms the 24 V monitor divider (x11). |
| 1 | R8 | 100 kohm | 0603 | Any 0603 100 kohm |  | C25803 |  |
| 3 | C1, C2, C10 | 10 uF, 50 V | 1206 | UMK316BBJ106ML-T | 587-3248-1-ND | C13585 |  |
| 1 | C3 | 100 uF, 35 V electrolytic, SMD | 6.3 x 5.4 mm | EEE-FT1V101AP | PCE5016CT-ND | C5138965 | Polarised: the + mark faces the marked pad. |
| 7 | C4, C9, C12, C15, C17, C18, C19 | 100 nF, 16 V or more | 0603 | Any X7R 0603 |  | C14663 | 0805 also fits for hand soldering. |
| 3 | C5, C6, C13 | 22 uF, 10 V or more, X5R/X7R | 0805 | Any |  | C45783 | Design value 22 uF 25 V; 10 V or more is fine on the 5 V rail. |
| 2 | C8, C16 | 10 uF or more, 6.3 V or more | 0805 | Any |  | C15850 | 22 uF is fine too. |
| 2 | C7, C14 | 1 uF, 10 V or more | 0603 | Any |  | C15849 | 0805 also fits. |
| 1 | TH1 | NTC thermistor 10 kohm, B 3950 | 0603 | NT06104F3950B1F | 283-NT06104F3950B1FCT-ND | C279936 | Keep it away from R4 to R6, which also read 10 kohm. |
| 1 | SW3 | Tact switch (button K1) | about 3.9 x 3 mm SMD | TS-1088-AR02016 |  | C720477 | Must meet the case button plunger. Test-fit before soldering. |
| 0 | SW1, SW2 | Tact switch (EN, BOOT), optional | as SW3 | TS-1088-AR02016 |  | C720477 | Not needed after flashing; short EN or BOOT to GND on J4 instead. |
| 1 | J1 | 1x2 pin header, 2.54 mm (24 V in) | through hole | Any |  |  | Long pins up. |
| 1 | J2 | 1x2 pin header, 2.54 mm (LED out) | through hole | Any |  |  |  |
| 1 | J3 | 1x5 pin header, 2.54 mm (NeoPixel strip) | through hole, back layer | Any |  |  | Solder from the front. Test-fit the strip first. |
| 1 | J4 | 1x6 pin header, 2.54 mm (flashing) | through hole | Any |  |  |  |

**Also needed:** 1x40 2.54 mm breakaway male header (about 20 pins for both boards, for example Pololu 965), a 3.3 V USB-serial adapter for flashing, and solder paste or flux for the SMD parts.

**Substitutions that are safe:** 0805 for the 0603 resistors and capacitors (more room for hand soldering); higher voltage ratings on the capacitors; larger capacitance on the 3.3 V and 5 V rails. Do not change R1 (LED current), the inductor ratings, or the divider ratio (R8 100k, R9 10k).

## LED strip

| Qty | Ref | Description | Package | Suggested part | Digi-Key | LCSC | Notes |
|---|---|---|---|---|---|---|---|
| 8 | D1 to D8 | WS2812B RGB LED, 5 x 5 mm, 5 V | PLCC4 5050 | WS2812B |  |  | Pin 1 (VDD) at the chamfered corner. RGB only, GRB order. |
| 8 | C3 to C10 | 100 nF, 16 V or more | 0805 | Any |  |  | One next to each pixel. |
| 2 | C1, C2 | 22 uF, 10 V or more | 0805 | Any |  |  |  |
| 1 | J1 | 1x5 pin header, 2.54 mm | through hole | Any |  |  | 5V, GND, DIN, GND, 5V. |

## Not fitted

SW1 and SW2 (optional), C11, J5 (7-pin expansion header), and the USB test pads.
