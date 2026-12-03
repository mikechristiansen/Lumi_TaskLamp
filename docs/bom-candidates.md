# Component selection – candidates (2026-11-13)

Status key: **V** = LCSC/JLC number found in a search this session (stock/price/class NOT reliably confirmed – check the live JLCPCB page, and note PCBA parts bought at JLC are not shippable separately); **?** = chosen by spec/knowledge, LCSC number still to look up; **M** = needs a measurement or decision first.

## Core
| Block | Part | Pkg | LCSC/JLC # | Status | Notes |
|---|---|---|---|---|---|
| MCU module | Espressif **ESP32-C6-WROOM-1-N4** | SMD module | **C6034714** | V | JLC extended. Stock figures conflict (JLC ~329, LCSC ~52 seen) → confirm. 4 MB flash is fine for ESPHome w/ OTA. |
| 3.3 V LDO | Diodes **AP2112K-3.3TRG1** | SOT-23-5 | **C51118** | V | Extended. Cheaper clones exist (e.g. C23380830, C22365427); prefer the Diodes part. 600 mA, fed from 5 V. |
| 24 V → 5 V buck | Diodes **AP63205WU-7** | TSOT-26 | **C2071056** | V | Extended. 3.8–32 V in, 2 A, fixed 5 V, 1.1 MHz. **Check absolute-max Vin and TVS clamp**: a 28 V TVS clamps ~45 V, which may exceed the IC's abs max – if so use a 40 V-class buck instead. Datasheet gives inductor (≈4.7 µH) and caps (≥35 V) – use those. |
| LED driver (**chosen**) | **PT4115** (UMW) constant-current buck | SOT-89-5 | **C347356** (UMW); others: C84512 (PowTech B89E), C15425 | V | Extended. 6–30 V in, 300 kHz, I = 0.1 V / Rs (high-side Rs between VIN and CSN). DIM pin: PWM (up to ~20 kHz per datasheet text) or 0.5–2.5 V analog – conflicting web sources on analog mode, so **prototype on a PT4115 module first**. Many different vendors use the PT4115 name → fix one vendor and use its datasheet. |
| LED sense resistor Rs | 0.18 Ω 1 % → I ≈ 0.556 A (target 0.574 A high) | 1206/2512 | ? | M | 0.1/0.174 = 0.574 A exactly; 0.18 Ω is close (−3 %). Pick 0.17–0.18 Ω from JLC stock; verify power rating. |
| LED inductor | 47 µH, Isat ≥ 1 A, shielded ~6 x 6 mm | SMD power inductor | ? | M | Tall → bottom edge (more height). Final value per PT4115 datasheet for 24 V in / 19.5 V out. |
| LED catch diode | SS34 or SS54 (40 V Schottky) | SMA | ? | ? | Same family as the stock SS54F. |
| LED out cap | 1–2.2 µF 50 V ceramic (optional) across LED+ / LED- | 1206 | ? | ? | Reduces ripple; keep small if using PWM on DIM. |

## Dimming interface (needs your decision)
- **Footprint-ready for both:** ESP32 GPIO (LEDC, 5–20 kHz) → DIM through a series resistor, with an optional **RC filter** (e.g. 10 kΩ + 1 µF, DNP/0 Ω options) for analog-style dimming like the stock lamp. Start with PWM at ≥ 10 kHz.
- Stock behaviour to copy: low ≈ 0.306 A (≈ 53 %), high ≈ 0.574 A.

## NeoPixel ambient
| Part | Value / candidate | LCSC | Status | Notes |
|---|---|---|---|---|
| Pixels | OPSCO **SKC6812RGBW-WS-B** (5050) | **C5380879** | V (verify RGBW pinout) | other OPSCO RGBW listings: C5380878, C5378724; or SK6812MINI-E (C5149201) for small strips |
| Level shifter | TI **SN74AHCT1G125DBVR** | **C7484** | V | UMW second source C20617903 (wave-solder only listing) |
| Data series resistor | 330 Ω | 0603 | ? | |
| Strip bulk cap | 470–1000 µF 10 V electrolytic or 2 x 100 µF polymer on the strip board | | ? | tall part → strip board, not control board |
| Header | 1x4 2.54 mm (5 V, DIN, GND, spare) male pins on control board, female on strip (stack height > LED-PCB thickness + tallest part) | | M | height TBD |

## Protection & power in
| Part | Candidate | Notes |
|---|---|---|
| Input fuse | PTC resettable ~1.1 A 1206/1812 | adapter is 24 V 1 A |
| TVS | SMBJ26A/SMBJ28A | revisit once AP63205 abs-max is checked (see above) |
| Reverse protection | Series Schottky (SS54) or footprint-only | stock board had none; wires are fixed so optional |
| Input caps | 2 x 10 µF 35 V X7R ceramic + 100 µF 35 V electrolytic (SMD) | electrolytic on tall (bottom) edge |
| Bulk caps | 3.3 V: 10 µF + 100 nF; 5 V: 22 µF + 100 nF | 0603/0805, JLC basic where possible |

## MCU support
| Part | Value | Notes |
|---|---|---|
| EN pull-up + RC | 10 kΩ + 1 µF | reset delay |
| BOOT / EN | small SMD tact switches (DNP optional) or pads | for UART flashing |
| UART header | 1x6 2.54 mm, unpopulated: 3V3, TX (GPIO16), RX (GPIO17), EN, BOOT (GPIO9), GND | no USB connector |
| NTC | 10 kΩ B3950 0603 + 10 kΩ divider to ADC (GPIO1) | on the board, or remote pads for the LED board |
| K1 button | SMD tact switch matching the stock plunger | **M** – measure stock switch footprint/height and plunger travel |
| Status LED | 0603 LED + 1 kΩ | optional |

## Decisions (owner, 2026-11-13)
- **LED driver: PT4115** (replaces the stock XL4301 stage). Still prototype/verify the DIM pin behaviour on a module before the first board order.
- **K1:** stock switch is **3 mm high** – use an SMD tact switch with the same overall height (match footprint/plunger travel; body size still to be measured).
- **NeoPixel header: 1x5, 2.54 mm**, pinout **5V – GND – DIN – GND – 5V** (2x 5 V, 2x GND, 1x data). Symmetric, so the strip can't be plugged in backwards, and the GND pins either side of DIN shield the data line. Tall header stack goes on the bottom (tall) edge.

## Open points before the schematic
1. Buck for 5 V: confirm AP63205 abs-max vs TVS clamp, or pick a 40 V-class part.
2. K1 body footprint (L x W) and exact part (3 mm tall).
3. Header position on the board and stack height (must clear the stock LED PCB).
4. Rs value for the PT4115 (≈0.17–0.18 Ω) and the 47 µH inductor/SS34 diode LCSC numbers.
5. JLC stock and extended-part fees for all "V" parts – check right before ordering.

## Part swaps applied to the schematic (2026-11-15)
Applied in place to `hardware/kicad/lumi-control/lumi-control.kicad_sch` via `hardware/kicad/tools/bom_overrides.py` (symbol UUIDs unchanged). ERC still 0 violations. Run **Update PCB from Schematic (F8)** in KiCad to pull the new values/LCSC fields into the board (PCB file was not touched).

| Ref(s) | Value | LCSC | Status |
|---|---|---|---|
| C4 C9 C12 C15 C17 C18 (+C11 DNP) | 100 nF 0603 | C14663 | Basic, confirmed on JLC page |
| C7 C14 | 1 µF 0603 | C15849 | Basic (JLC page labelled Basic) |
| C8 C16 | 10 µF 0805 25 V | C15850 | Basic, confirmed |
| R4 R5 R6 | 10 k 0603 | C25804 | from a third-party basic list, verify |
| R2 R7 | 1 k 0603 | C21190 | from a third-party basic list, verify |
| R3 | 330 Ω 0603 | C23138 | from a third-party basic list, verify |
| D2 | SS34 SMA | C8678 | **not confirmed** in search, verify |
| SW1 SW2 SW3 (BOOT, RESET, K1) | Omron B3U-1000P (3 x 2.5 mm SMD tact, **1.6 mm high**) | C231329 (JLC listing also C271754) | one part for all three; matches the PCB footprint `SW_SPST_B3U-1000P`. Stock K1 is 3 mm high, so check the plunger/cap height against the case; B3U-1000P-B is a different variant (C231330) |
| C1 C2 C10 | 4.7 µF 50 V X7R 1206 | C51205 | merged from 10 µF 35 V and 2.2 µF 50 V; probably Extended; note DC-bias derating at 24 V |
| R8 | 100 kΩ 0603 | C25803 | 24 V monitor divider top (VIN_MON, GPIO0 ADC); verify |
| R9 | 12 kΩ 0603 | C22790 | divider bottom: 24 V -> 2.57 V; **LCSC number not confirmed**, verify |
| C19 | 100 nF 0603 | C14663 | ADC filter at the divider |
| TP1 TP2 | USB D- / D+ test pads (1.5 mm, back side) | – | native USB flash/recovery; excluded from the BOM |
| J5 (7-pin expansion header), C11 | DNP | – | excluded from the BOM; J5 = 3V3, SDA, SCL, GND, 5V, IO10, IO11 |
