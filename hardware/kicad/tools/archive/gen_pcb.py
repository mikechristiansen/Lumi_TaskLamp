#!/usr/bin/env python3
"""Populate lumi-control.kicad_pcb from the schematic: footprints, nets, schematic links and a first-pass placement.

Run with KiCad's bundled python (needs `pcbnew`):
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py

Builds from tools/board_template.kicad_pcb (outline, mounting holes, reference drawings), so it is safe to re-run
until you start hand-editing the PCB in KiCad. After that use Tools > Update PCB from Schematic (F8) instead.
Placement is only a starting point (no routing).

NOTE (2026-12-03): the PCB has since been hand-laid-out and routed in KiCad (board is now ~86 x 40 mm, not W x H below),
so this script no longer reproduces it and must NOT be re-run over lumi-control.kicad_pcb. The hand layout is the source
of truth. Hand edits include SW1 (EN) moved to (134.9, 59.6) mm in PCB coordinates, below SW2 (134.95, 57.1), so it
clears the case's rubber button. Use the script only as a record of the original netlist/footprint assignment.
"""
import os, subprocess, xml.etree.ElementTree as ET
import pcbnew
from pcbnew import FromMM, ToMM, VECTOR2I

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, '..', 'lumi-control')
SCH = os.path.join(PRJ, 'lumi-control.kicad_sch')
OUT = os.path.join(PRJ, 'lumi-control.kicad_pcb')
TEMPLATE = os.path.join(HERE, 'board_template.kicad_pcb')
KICAD_CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
FP_ROOT = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
LOCAL_FP = {'Espressif': os.path.join(HERE, '..', 'libs', 'Espressif.pretty')}
NETXML = '/tmp/lumi_control_net.xml'

W, H = 95.0, 35.0
HOLES = [(31.5, 24.0), (63.5, 24.0)]
HOLE_R = 3.4
K1_POS = (47.5, 21.0)

# fixed placements: ref -> (x, y, rot)  (x,y = centre of the footprint's courtyard/pad bbox)
FIXED = {
    'U5': ('bbox_min_x', 0.0, 17.5, 90),     # ESP32 module: antenna end flush with the left board edge
    'SW3': ('centre', K1_POS[0], K1_POS[1], 0),
    'J4': ('centre', 40.0, 2.6, 90),          # UART header along the top (low-profile) edge, unfitted by default
    'J5': ('centre', 55.0, 2.6, 90),          # optional I2C header
    'J3': ('centre', 91.5, 17.5, 0),          # NeoPixel 1x5 header, vertical, right edge
    'J1': ('centre', 69.0, 32.8, 90),         # 24 V in
    'J2': ('centre', 78.0, 32.8, 90),         # LED out
}
# packing zones: (x1, y1, x2, y2) and ordered refs
ZONES = [
    ((7.0, 0.7, 27.5, 7.4), ['C16', 'C17', 'R4', 'C14', 'R5']),                                   # ESP decoupling / EN (top = low profile)
    ((7.0, 27.8, 27.5, 34.5), ['SW1', 'SW2', 'R6', 'TH1', 'C18', 'R7', 'D3']),                    # reset/boot/NTC/status
    ((28.0, 4.6, 61.0, 17.8), ['U2', 'C7', 'C8', 'C9', 'U4', 'C12', 'R3', 'R2', 'C11', 'C15']),   # 3V3 LDO, level shifter, DIM, K1 cap
    ((28.0, 27.2, 62.0, 34.5), ['L1', 'U1', 'C4', 'C5', 'C6', 'C13']),                            # 5 V buck (tall inductor on the bottom edge)
    ((65.0, 0.7, 89.5, 31.3), ['C3', 'L2', 'D1', 'F1', 'C1', 'C2', 'U3', 'D2', 'R1', 'C10'], 'bottom'),  # LED driver + input; tall parts fill from the bottom edge up
]


def load_netlist():
    subprocess.run([KICAD_CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', NETXML, SCH],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    root = ET.parse(NETXML).getroot()
    comps = {}
    for c in root.find('components'):
        comps[c.get('ref')] = dict(value=c.findtext('value') or '', fp=c.findtext('footprint') or '',
                                   uuid=(c.findtext('tstamps') or '').strip())
    nets = {}
    for n in root.find('nets'):
        name = n.get('name')
        nets[name] = [(x.get('ref'), x.get('pin')) for x in n]
    return comps, nets


def load_fp(fpid):
    lib, name = fpid.split(':')
    d = LOCAL_FP.get(lib, os.path.join(FP_ROOT, lib + '.pretty'))
    fp = pcbnew.FootprintLoad(d, name)
    if fp is None:
        raise RuntimeError('cannot load footprint ' + fpid)
    return fp


def local_bbox(fp):
    """bbox (minx, miny, maxx, maxy) mm in the footprint's own frame (unrotated, at origin)."""
    fp.SetPosition(VECTOR2I(0, 0))
    fp.SetOrientationDegrees(0)
    bb = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
    if bb.GetWidth() == 0:
        bb = fp.GetBoundingBox(False)
    return ToMM(bb.GetLeft()), ToMM(bb.GetTop()), ToMM(bb.GetRight()), ToMM(bb.GetBottom())


def rot_bbox(b, rot):
    pts = [(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])]
    out = []
    for px, py in pts:
        if rot % 360 == 90:
            out.append((py, -px))
        elif rot % 360 == 180:
            out.append((-px, -py))
        elif rot % 360 == 270:
            out.append((-py, px))
        else:
            out.append((px, py))
    xs = [p[0] for p in out]
    ys = [p[1] for p in out]
    return min(xs), min(ys), max(xs), max(ys)


def overlap(a, b, gap=0.25):
    return not (a[2] + gap <= b[0] or b[2] + gap <= a[0] or a[3] + gap <= b[1] or b[3] + gap <= a[1])


def main():
    comps, nets = load_netlist()
    board = pcbnew.LoadBoard(TEMPLATE)
    # nets
    netobjs = {}
    for name in nets:
        if name.startswith('unconnected-'):
            continue
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        netobjs[name] = n
    pin2net = {}
    for name, nodes in nets.items():
        if name in netobjs:
            for ref, pin in nodes:
                pin2net[(ref, pin)] = netobjs[name]

    placed = []                     # world bboxes already used
    for hx, hy in HOLES:
        placed.append((hx - HOLE_R, hy - HOLE_R, hx + HOLE_R, hy + HOLE_R))
    fps = {}
    lbox = {}
    for ref, c in comps.items():
        fp = load_fp(c['fp'])
        fp.SetReference(ref)
        fp.SetValue(c['value'])
        if c['uuid']:
            fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid'].lstrip('/')))
        for pad in fp.Pads():
            n = pin2net.get((ref, pad.GetNumber()))
            if n is not None:
                pad.SetNet(n)
        fps[ref] = fp
        lbox[ref] = local_bbox(fp)

    def put(ref, cx, cy, rot, mode='centre'):
        fp = fps[ref]
        b = rot_bbox(lbox[ref], rot)
        if mode == 'bbox_min_x':
            ox, oy = cx - b[0], cy - (b[1] + b[3]) / 2.0
            world = (cx, cy - (b[3] - b[1]) / 2.0, cx + (b[2] - b[0]), cy + (b[3] - b[1]) / 2.0)
        else:
            ox, oy = cx - (b[0] + b[2]) / 2.0, cy - (b[1] + b[3]) / 2.0
            world = (cx - (b[2] - b[0]) / 2.0, cy - (b[3] - b[1]) / 2.0, cx + (b[2] - b[0]) / 2.0, cy + (b[3] - b[1]) / 2.0)
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(VECTOR2I(FromMM(ox), FromMM(oy)))
        placed.append(world)
        board.Add(fp)
        return world

    for ref, spec in FIXED.items():
        mode, x, y, rot = spec
        put(ref, x, y, rot, mode)

    report = []
    for zone in ZONES:
        (zx1, zy1, zx2, zy2), refs = zone[0], zone[1]
        from_bottom = len(zone) > 2 and zone[2] == 'bottom'
        for ref in refs:
            b = rot_bbox(lbox[ref], 0)
            w, h = b[2] - b[0], b[3] - b[1]
            done = False
            y = (zy2 - h) if from_bottom else zy1
            while (y >= zy1 - 1e-6 if from_bottom else y + h <= zy2 + 1e-6) and not done:
                x = zx1
                while x + w <= zx2 + 1e-6:
                    cand = (x, y, x + w, y + h)
                    if not any(overlap(cand, p) for p in placed):
                        put(ref, x + w / 2.0, y + h / 2.0, 0)
                        done = True
                        break
                    x += 0.5
                y += -0.5 if from_bottom else 0.5
            if not done:
                report.append(ref)
    unplaced = [r for r in comps if r not in FIXED and not any(r in z[1] for z in ZONES)]
    if report or unplaced:
        print('NOT PLACED (no room in zone):', report, 'not in any zone:', unplaced)
        # drop them below the board so nothing silently overlaps
        yy = H + 5
        xx = 0.0
        for ref in report + unplaced:
            b = rot_bbox(lbox[ref], 0)
            fp = fps[ref]
            fp.SetPosition(VECTOR2I(FromMM(xx - b[0]), FromMM(yy - b[1])))
            board.Add(fp)
            xx += (b[2] - b[0]) + 1.5
    board.Save(OUT)
    print('saved', OUT, 'footprints:', len(comps))


main()
