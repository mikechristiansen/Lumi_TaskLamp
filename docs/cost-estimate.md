# JLCPCB cost estimate – lumi-control board (rough, 2026-11-15)

**Treat as a ±25 % budget figure.** Fee numbers are from JLCPCB's price page and a third-party overview and conflict in places; part prices are typical LCSC reference prices I have not confirmed. The real number comes from uploading Gerbers + BOM + CPL to the JLCPCB quote page.

## Inputs (from the current PCB)
- 95 x 35 mm, 2-layer, SMT on the top side only.
- **40 SMD parts, 128 SMD pads, ~24 unique BOM lines** (after merging identical values), ~15 of them probably "Extended" and ~9 "Basic".
- 5 through-hole headers (19 pins: J1, J2, J3, J4, J5) – assume **left off the JLC order and hand-soldered** (J4/J5 are unfitted anyway).

## Fee assumptions (USD, JLCPCB price page as fetched)
| Item | Economic PCBA | Standard PCBA |
|---|---|---|
| Setup | $8.18 | $25.56 (single side) |
| Stencil | $1.53 | $8.21 |
| Joints (pre-reflow $0.016 + SMT $0.0016) | ≈ $0.0176 per joint per board | same |
| Per unique extended part | $3.07 ("Extend" loading) | $1.53 for every unique line (basic and extended) |
| Fabrication, 5 boards, 2-layer ≤100x100 mm | ≈ $2 | ≈ $2 |

A third-party overview (updated Oct 2026) lists extended parts at **$1.50** instead of $3.07 – the fee seems to have been reduced in late 2025; the live quote will say.
**Risk:** the same overview says ESP32 modules (and WS2812-style LEDs) need **Standard** PCBA, not Economic. Check the "Economic/Standard" tag on the JLC part page for C6034714 before ordering.

## Estimate – 5 boards
| Line | Economic | Standard |
|---|---|---|
| PCB fabrication | $2 | $2 |
| Setup + stencil | $9.7 | $33.8 |
| SMT joints (128 x 5 x $0.0176) | $11.3 | $11.3 |
| Part loading fees (15 extended x $3.07 / 24 lines x $1.53) | $46 | $37 |
| Components (ESP32-C6 module ~ $3.5 each + ~$3–4 of everything else per board, incl. minimum-buy rounding) | ≈ $35 | ≈ $35 |
| **Subtotal** | **≈ $104** | **≈ $119** |
| Shipping to NZ (DHL/express, estimate) | $15–30 | $15–30 |
| **Total** | **≈ $120–135 (~$24–27 per board)** | **≈ $135–150 (~$27–30 per board)** |

NZ import GST/duty may be added on top; check at checkout.
If the extended fee is $1.50, subtract roughly $23 from the Economic total.

## Scaling
Most cost is fixed (setup, stencil, ~24 part-loading fees ≈ $55–70). Adding boards costs about **$8–9 each** (module ~$3.5, other parts ~$3–4, joints ~$2.2).
- 2 boards (assembly minimum): ≈ $95–120 total.
- 10 boards: ≈ $165–190 total (~$17–19 each).

## Ways to cut cost
1. **Cut unique lines**: use JLC *Basic/Preferred* parts wherever possible (100 nF, 1 µF, 10 µF, 10 k, 1 k, 330 Ω, SS34, 22 µF 0805 usually are). Each extended line you remove saves $1.5–3.
2. Use **one** tact switch part for BOOT/RESET/K1 (already the same footprint) – confirm K1's 3 mm height first.
3. Merge the two 35 V 1206 caps with the 2.2 µF 50 V (one value, e.g. 4.7 µF 50 V) and drop one inductor/diode variant if the design allows.
4. Drop optional parts: status LED, NTC, the I2C header, the RC-filter cap (DNP).
5. Skip the PTC fuse at prototype stage (the adapter is already current-limited).
6. Order Economic if the ESP32 module is allowed; otherwise consider buying the module separately and hand-soldering it (an extended fee saved, but ~29 pads incl. thermal pad to hand-solder – not recommended).

## Next steps to a real quote
- Add LCSC part numbers for **every** BOM line (currently known: ESP32-C6 C6034714, AP63205 C2071056, AP2112K C51118, PT4115 C347356, 74AHCT1G125 C7484).
- Export BOM + CPL (pick-and-place) from KiCad for JLC, plus Gerbers.
- Upload to jlcpcb.com to get exact stock/price, and check each part's Basic/Extended/Preferred tag and Economic eligibility.
