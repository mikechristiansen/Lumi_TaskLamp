# Hand-assembly plan (control board + NeoPixel strip)

Prices are Digikey US, qty 1, from the live Digikey search pages on 2026-11-17 (stock figures from the same pages). Shipping and tax are not included. Several Digikey search pages only gave product IDs, not full `-ND` numbers, so search by manufacturer part number.

## Order from JLCPCB: bare PCBs only
- `hardware/kicad/jlcpcb/control/lumi-control-gerbers.zip` and `hardware/kicad/jlcpcb/strip/lumi-neopixel-strip-gerbers.zip`, no assembly (the 5-board PCB price was 4.00 with the special offer).
- Optional: a stencil (about 8.27) if you will use solder paste; the paste layer is in the Gerbers.

## Control board: from inventory (no purchase)
| Ref | BOM part | Use from inventory | Notes |
|---|---|---|---|
| R2, R7 | 1k 0603 | `0603 1K` (box 1/14) | |
| R4, R5, R6 | 10k 0603 | `0603 10K` (1/14) | |
| R8 | 100k 0603 | `0603 100K` (1/14) | |
| R9 | 12k 0603 | `0603 10K` (1/14) | **No 12k in stock.** 100k/10k divider = x11 (24 V -> 2.18 V). Set `multiply: 11.0` in the ESPHome adc block instead of 9.33. |
| R3 | 330R 0603 | `0805 330R` (1/12) | 0805 on 0603 pads, hand-solder only |
| C4, C9, C12, C15, C17, C18, C19 | 100nF 0603 | `C0805C104K4RACTU` 100nF 16V 0805 (1/9) | 16 V is fine: all are on 3V3/5V/signal nodes |
| C5, C6, C13 (5 V) | 22uF 25V 0805 | `22µF` 16V X5R 0805 (1/11) | 16 V is fine on 5 V |
| C8, C16 (3.3 V) | 10uF 0805 | `22µF` 16V X5R 0805 (1/11) | larger value is fine on the LDO output |
| C7, C14 | 1uF 0603 | `1µF` 25V X7R 0805 (1/11) | |
| D3 | status LED | `Red LED` 0805 (1/1) | 0805 on 0603 pads |
| U2 | AP2112K-3.3 | `XC6220B331MR-G` SOT-25 (1/7) | 1 A, Vin max 6 V, enable control. **Same SOT-25 pin order assumed (1 VIN, 2 GND, 3 CE, 4 NC, 5 VOUT): confirm on the XC6220 datasheet before soldering.** |
| SW1-SW3 | TS-1088 footprint | see below | |

Switches: none of the stock switches matches the 4.36 mm TS-1088 pad pitch. Candidates: `HX 3x6x2.5A-2.5N` (SMD, 6 x 3 mm side tabs, 2.5 mm high, 8 in 2/3) may reach both pads (pads span 5.6 mm) - test-fit one first. `PTS647SM50SMTR2LFS` (4.5 x 4.5 gull wing) will not fit. BOOT/EN (SW1, SW2) can be left off: J4 has EN and BOOT pads, so short them with a jumper wire when flashing. Only SW3 (K1) is needed.

## Control board: order from Digikey
| Ref | Part | Digikey / MPN | Qty | Price | Notes |
|---|---|---|---|---|---|
| U5 | ESP32-C6-WROOM-1-N4 | 1965-ESP32-C6-WROOM-1-N4CT-ND | 1 | 5.10 | stock 3,084 |
| U1 | AP63205WU-7 | AP63205WU-7DICT-ND | 1 | 0.89 | stock 2,458 |
| U3 | PT4115 (UMW), SOT-89-5 | product 24889682 | 1 | 0.29 | marketplace-style listing; confirm SOT-89-5 and stock. EVVO PT4115 (22482069) is 0.54. |
| U4 | SN74AHCT1G125DBVR (TI) | product 376028 | 1 | 0.14 | stock not shown on the search page |
| D1 | SMBJ26A (Littelfuse) | product 285998 | 1 | 0.50 | check against AP63205 abs-max (clamp 42.1 V) |
| D2 | SS34 SMA | Slkormicro SS34, product 21853055 | 1 | 0.16 | stock 36,512 |
| F1 | MF-MSMF110/33X-2 (Bourns, 1812, 1.1 A, 33 V) | 118-MF-MSMF110/33X-2CT-ND | 1 | 0.92 | stock 2,134 |
| L1 | SRN4018-4R7M (Bourns) | SRN4018-4R7M (CT) | 1 | 0.40 | exact footprint match, 1.9 A, 1.8 mm high |
| L2 | SRN6045TA-470M (Bourns) | SRN6045TA-470MCT-ND | 1 | 0.47 | 47 uH, 1.6 A rated, 2 A Isat, 4.5 mm high |
| R1 | RL1206FR-070R18L (Yageo) | 311-0.18LWCT-ND | 1 | 0.34 | 0.18 ohm 1 %, 1/4 W |
| C1, C2, C10 | UMK316BBJ106ML-T (Taiyo Yuden, 10uF 50V 1206) | product 3660083 | 3 | 1.08 | stock 251,621 |
| C3 | EEE-FT1V101AP (Panasonic, 100uF 35V) | PCE5016CT-ND | 1 | 0.80 | 6.3 x 6.1 mm, 0.7 mm taller than the footprint's 5.4 mm |
| TH1 | NT06104F3950B1F (Eaton NTC 10k, B 3950) | product 16295410 | 1 | 0.22 | |
| J1-J5, strip header | 1x40 breakaway male header | Pololu 965, product 26906582 | 1 | 0.95 | |
| **Subtotal** | | | | **12.26** | before shipping/tax |

Not on Digikey: the 8 pixels for the strip, now **WS2812B** (swapped from SK6812 RGBW; same 5050 pinout, RGB only). Original suggestion was: Order from LCSC (OPSCO SKC6812RGBW-WS-B, C5380879) or Adafruit 2757/2758/2759 at 5.95 each on Digikey (check the pack size). WS2812B pinout (1 VDD, 2 DOUT, 3 VSS, 4 DIN) matches the layout.

## NeoPixel strip: from inventory
- 8 x 100nF 0805: `C0805C104K4RACTU` (1/9)
- 2 x 22uF 0805: `22µF` 16V X5R (1/11)
- 1x5 header: break from the 1x40 above

## Assembly notes
- Start with the power section, check 5 V and 3.3 V before fitting the ESP32 module.
- Hand-fit order: SMD passives and ICs (hot plate/hot air with paste), then L1/L2/C3/F1, then the module (GND pad underneath, use paste), then headers.
- U5 is marked DNP in the project; it is on the PCB footprint, so no layout change is needed.
