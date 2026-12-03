"""BOM part swaps applied to the schematic: ref -> (value, LCSC number).
Used by gen_sch.py (post-process) and runnable directly to patch an existing .kicad_sch IN PLACE
(keeps symbol UUIDs, so the PCB links survive; then use Update PCB from Schematic in KiCad):

    python3 bom_overrides.py ../lumi-control/lumi-control.kicad_sch
"""
import re, sys

BASIC_100N = ('100nF', 'C14663')   # YAGEO CC0603KRX7R9BB104, JLC Basic
OV = {}
for r in ('C4', 'C9', 'C12', 'C15', 'C17', 'C18'):
    OV[r] = BASIC_100N
for r in ('C7', 'C14'):
    OV[r] = ('1uF', 'C15849')      # CL10A105KB8NNNC 0603
for r in ('C8', 'C16'):
    OV[r] = ('10uF', 'C15850')     # CL21A106KAYNNNE 0805 25V
for r in ('R4', 'R5', 'R6'):
    OV[r] = ('10k', 'C25804')
for r in ('R2', 'R7'):
    OV[r] = ('1k', 'C21190')
OV['R3'] = ('330R', 'C23138')
OV['D2'] = ('SS34', 'C8678')       # NOT confirmed in search - verify
for r in ('SW1', 'SW2', 'SW3'):    # one tact switch part for BOOT / RESET / K1 - JLC *basic*, 3.9x3.0x2.0 mm
    OV[r] = ('TS-1088-AR02016', 'C720477')
for r in ('C1', 'C2', 'C10'):      # 24 V rail ceramics - JLC *basic* part (no extended fee)
    OV[r] = ('10uF 50V', 'C13585')    # CL31A106KBHNNNE X5R 1206
OV['R9'] = ('10k', 'C25804')       # 100k/10k divider = x11 (matches esphome multiply: 11.0)
OV['C19'] = BASIC_100N
OV['C3'] = ('100uF 35V', 'C5138965')   # RVT100UF35V167RV0082 6.3x5.4
for r in ('C5', 'C6', 'C13'):
    OV[r] = ('22uF 25V', 'C45783')    # CL21A226MAQNNNE 0805, JLC basic
OV['D1'] = ('SMBJ26A', 'C49238220')
OV['D3'] = ('STATUS LED red', 'C2286')   # KT-0603R, JLC basic (1.8-2.4 V)
OV['F1'] = ('PTC 1.1A 33V', 'C7542972')            # 1812L110/33GR
OV['L1'] = ('4.7uH 2.5A', 'C167828')               # FNR4020S4R7MT 4x4
OV['L2'] = ('47uH 1.2A', 'C135307')                # SMNR6045-470MT 6x6x4.5 - check height
OV['R1'] = ('0.18R 1% (Rs)', 'C912784')            # RL12FTNR180 1206
OV['TH1'] = ('NTC 10k B3950 1%', 'C279936')        # SDNT1608X103F3950FTF
OV['C11'] = ('100nF (DNP, RC filter)', 'C14663')


def patch_text(text):
    parts = text.split('\n\t(symbol\n')
    out = [parts[0]]
    n = 0
    for blk in parts[1:]:
        m = re.search(r'\(property "Reference" "([^"]+)"', blk)
        ref = m.group(1) if m else None
        if ref in OV:
            value, lcsc = OV[ref]
            blk = re.sub(r'(\(property "Value" ")[^"]*(")', lambda mm: mm.group(1) + value + mm.group(2), blk, count=1)
            if re.search(r'\(property "LCSC" "', blk):
                blk = re.sub(r'(\(property "LCSC" ")[^"]*(")', lambda mm: mm.group(1) + lcsc + mm.group(2), blk, count=1)
            else:
                fp = re.search(r'\t\t\(property "Footprint".*?\n\t\t\)\n', blk, re.S)
                new = fp.group(0).replace('"Footprint"', '"LCSC"').replace(re.search(r'"Footprint" "([^"]*)"', fp.group(0)).group(1), lcsc, 1)
                blk = blk.replace(fp.group(0), fp.group(0) + new, 1)
            n += 1
        out.append(blk)
    return '\n\t(symbol\n'.join(out), n


if __name__ == '__main__':
    p = sys.argv[1]
    t, n = patch_text(open(p).read())
    open(p, 'w').write(t)
    print('patched', n, 'symbols')
