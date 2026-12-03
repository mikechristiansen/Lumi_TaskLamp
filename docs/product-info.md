# Daylight Lumi Task Lamp – Published Product Information

Compiled from public sources (not from the physical unit). **Owned unit: the OLD version.**
Anything about internals (driver, PSU, MCU, wiring) is NOT published and must come from the teardown.

## Old vs new (Daylight Company comparison)
Source: https://daylightcompany.com/en-us/pages/lumi

| Feature | Old (owned) | New |
|---|---|---|
| Controls | 1 switch | 3 switches (On/Off + 2 dimmers) |
| Brightness levels | 2 | 4 |
| Light output | 4,000 lux | 4,500 lux |
| Colour temperature | 1 (Daylight) | 3 (Daylight, Warm, Cool) |
| Auto-shut | No | Yes |
| Colours | Black, White | Black, White |

## Old version specs (A35500 AU fact sheet, from the manufacturer)
| Item | Value |
|---|---|
| Model | A35500 (AU) / D35500 (UK) / U35500 (US) – white; x35501 = satin black |
| Light source | LED |
| Lumens | 1,320 lm |
| Illuminance | 4,000 lux at 30 cm |
| Colour temperature | 6,000 K (single, daylight) |
| CRI | 95+ (AU sheet; other sheets list 80+ for the white model – conflicting) |
| Power consumption | 15 W |
| Brightness levels | 2 |
| Reach | 100 cm |
| Head | Wide shade, adjustable vertically/horizontally/laterally |
| Weight | 2 kg |
| Cable length | 2.1 m (lamp lead) |
| Warranty | 2 years |
| Origin of design | London |

Dimension diagram on the sheet shows approx. 42 cm x 42 cm shade/arm envelope and 51 cm height.

## Implications for the replacement
- Old version = **a single switch cycling 2 brightness levels** (presumably Off → Low → High → Off, to be verified) and **one 6000 K channel** → a single monochromatic dimmable output is enough for feature parity.
- **Confirmed (owner): external 24 V, 1 A DC adapter**; the lamp PCB itself is low-voltage only, so no isolated mains supply is needed on the replacement. 15 W ≈ 0.63 A of the 1 A available.
- New-version features (dimming, colour temperature, auto-shut) can be added in ESPHome (timer-based auto-off) if the LED board is dimmable; warm/cool needs a second LED channel, which the old board almost certainly lacks.

## Conflicts / to verify on the actual lamp
- CRI 80+ vs 95+ (varies by sheet/variant)
- Lux 3,800 vs 4,000 (varies by sheet)
- Nameplate/label on the unit: input voltage/current, model number, date code

## Sources
- https://daylightcompany.com/en-us/pages/lumi
- https://daylightcompany.com/cdn/shop/files/A35500_Lumi_Task_Lamp_-_Fact_Sheet_-_AU.pdf
- https://www.posturite.co.uk/media/amasty/amfile/attach/d35500-lumi-fact-sheet.pdf (search snippet only; fetch blocked)
- https://daylightcompany.com/wp-content/uploads/2024/11/D35501-Lumi-Satin-Black-Fact-Sheet-UK.pdf (search snippet only)
