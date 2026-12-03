#!/usr/bin/env python3
"""Generate lumi-neopixel-strip.kicad_sch (8 x WS2812B 5050 on a 100 x 8 mm board).

Run: python3 gen_strip_sch.py   (re-running overwrites the schematic; hand-edit in KiCad only afterwards)
Pixel pinout assumed WS2812B-style (1 VDD, 2 DOUT, 3 VSS, 4 DIN) - verify against the part you buy.
"""
import os
import gen_sch as G

PRJ = os.path.join(G.HERE, '..', 'lumi-neopixel-strip')
G.ROOT_UUID = '66bb0ad0-c4aa-4250-8561-abba163a195f'
N = 8
PX = 'LED_SMD:LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm'
C0805 = G.C0805


def build():
    G.add_text('NEOPIXEL AMBIENT STRIP - WS2812B, 5 V', 25, 25, 3.0)
    G.add_text('Header: 5V - GND - DIN - GND - 5V (matches control board J3). Pixel chain DIN -> DOUT.', 25, 33, 1.8)
    G.add_text('1. INPUT / BULK', 25, 50)
    G.part('J', 'Connector_Generic:Conn_01x05', 'NEOPIXEL 1x5', 50, 80,
           {1: '+5V', 2: 'GND', 3: 'NP_DIN', 4: 'GND', 5: '+5V'}, G.HDR % 5,
           extra={'Note': '5V-GND-DIN-GND-5V, matches control board J3'}, ref_pos=(52, 66), val_pos=(52, 96))
    for k in range(2):
        G.part('C', 'Device:C', '22uF 10V', 90 + k * 20, 80, {1: '+5V', 2: 'GND'}, C0805,
               extra={'Note': 'bulk cap at the strip input (back side, beside the header)'})
    G.add_text('2. PIXELS (8 x WS2812B)', 25, 115)
    for i in range(N):
        row, col = divmod(i, 4)
        x = 60 + col * 70
        y = 150 + row * 70
        din = 'NP_DIN' if i == 0 else 'NP_%d' % i
        dout = None if i == N - 1 else 'NP_%d' % (i + 1)
        G.part('D', 'LED:WS2812B', 'WS2812B', x, y, {1: '+5V', 2: dout, 3: 'GND', 4: din}, PX,
               extra={'Note': 'WS2812B-style pinout; verify'}, ref_pos=(x + 6, y - 14), val_pos=(x + 6, y - 11))
        G.part('C', 'Device:C', '100nF', x + 25, y, {1: '+5V', 2: 'GND'}, C0805)


def write():
    libs = '\n'.join(G.used_libs.values())
    out = '(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "9.0")\n\t(uuid "%s")\n\t(paper "A3")\n' % G.ROOT_UUID
    out += '\t(title_block\n\t\t(title "Lumi Task Lamp - NeoPixel ambient strip")\n\t\t(date "2026-11-15")\n\t\t(rev "0.1")\n\t\t(company "")\n\t)\n'
    out += '\t(lib_symbols\n%s\n\t)\n' % libs
    out += ''.join(G.wires) + ''.join(G.labels) + ''.join(G.ncs) + ''.join(G.texts) + ''.join(G.syms)
    out += '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
    out = out.replace('(project "lumi-control"', '(project "lumi-neopixel-strip"')
    open(os.path.join(PRJ, 'lumi-neopixel-strip.kicad_sch'), 'w').write(out)
    print('parts %d wires %d labels %d' % (len(G.syms), len(G.wires), len(G.labels)))


if __name__ == '__main__':
    build()
    write()
