#!/usr/bin/env python3
"""Populate lumi-neopixel-strip.kicad_pcb from the schematic: footprints + nets + placement (no routing).
Run with KiCad's bundled python:  .../Python.framework/Versions/Current/bin/python3 gen_strip_pcb.py
Pixels on top, 100 nF caps on the back directly under each pixel, header + bulk cap at the left end.
"""
import os, subprocess, xml.etree.ElementTree as ET
import pcbnew
from pcbnew import FromMM, VECTOR2I

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, '..', 'lumi-neopixel-strip')
SCH = os.path.join(PRJ, 'lumi-neopixel-strip.kicad_sch')
PCB = os.path.join(PRJ, 'lumi-neopixel-strip.kicad_pcb')
CLI = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'
FP_ROOT = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
NETXML = '/tmp/lumi_strip_net.xml'
Y = 4.0

subprocess.run([CLI, 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', NETXML, SCH], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
root = ET.parse(NETXML).getroot()
comps = {c.get('ref'): dict(value=c.findtext('value') or '', fp=c.findtext('footprint'),
                            uuid=(c.findtext('tstamps') or '').strip()) for c in root.find('components')}
nets = {n.get('name'): [(x.get('ref'), x.get('pin')) for x in n] for n in root.find('nets')}

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
# 150 x 8 mm outline with 2 mm rounded corners (Edge.Cuts: 4 lines + 4 arcs)
import math
W, H, R = 150.0, 8.0, 2.0
XC = W / 2.0   # header / bulk caps at the centre
def _edge(shape):
    shape.SetLayer(pcbnew.Edge_Cuts)
    shape.SetWidth(FromMM(0.1))
    b.Add(shape)
def _v(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))
for (x1, y1, x2, y2) in [(R, 0, W - R, 0), (W, R, W, H - R), (W - R, H, R, H), (0, H - R, 0, R)]:
    ln = pcbnew.PCB_SHAPE(b)
    ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
    ln.SetStart(_v(x1, y1))
    ln.SetEnd(_v(x2, y2))
    _edge(ln)
for (cx, cy, a0) in [(W - R, R, -90), (W - R, H - R, 0), (R, H - R, 90), (R, R, 180)]:
    arc = pcbnew.PCB_SHAPE(b)
    arc.SetShape(pcbnew.SHAPE_T_ARC)
    pt = lambda deg: _v(cx + R * math.cos(math.radians(deg)), cy + R * math.sin(math.radians(deg)))
    arc.SetArcGeometry(pt(a0), pt(a0 + 45), pt(a0 + 90))
    _edge(arc)
netobjs = {}
for name in nets:
    if name.startswith('unconnected-'):
        continue
    n = pcbnew.NETINFO_ITEM(b, name)
    b.Add(n)
    netobjs[name] = n
pin2net = {(r, p): netobjs[n] for n, nodes in nets.items() if n in netobjs for r, p in nodes}


def make(ref, x, y, rot=0, back=False):
    c = comps[ref]
    lib, name = c['fp'].split(':')
    fp = pcbnew.FootprintLoad(os.path.join(FP_ROOT, lib + '.pretty'), name)
    fp.SetReference(ref)
    fp.SetValue(c['value'])
    if c['uuid']:
        fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid'].lstrip('/')))
    for pad in fp.Pads():
        n = pin2net.get((ref, pad.GetNumber()))
        if n is not None:
            pad.SetNet(n)
    fp.SetPosition(VECTOR2I(FromMM(x), FromMM(y)))
    fp.SetOrientationDegrees(rot)
    b.Add(fp)
    if back:
        fp.Flip(VECTOR2I(FromMM(x), FromMM(y)), True)


# ---- placement -------------------------------------------------------------------------------------------
# Header off-centre in y (y = 2) so the two 22 uF bulk caps fit under it on the front side.
make('J1', XC, 2.0, 90)
_j = b.FindFootprintByReference('J1')
_pads = [pd.GetPosition() for pd in _j.Pads()]
_cx = sum(q.x for q in _pads) / len(_pads)
_cy = sum(q.y for q in _pads) / len(_pads)
_j.SetPosition(VECTOR2I(int(_j.GetPosition().x + FromMM(XC) - _cx), int(_j.GetPosition().y + FromMM(2.0) - _cy)))   # origin is pin 1
bulk = sorted([r for r in comps if comps[r]['value'] == '22uF 10V'], key=lambda r: int(r[1:]))
make(bulk[0], XC - 4.95, 6.0, 0)
make(bulk[1], XC + 4.95, 6.0, 180)
px = sorted([r for r in comps if r.startswith('D')], key=lambda r: int(r[1:]))
caps = sorted([r for r in comps if r.startswith('C') and comps[r]['value'] == '100nF'], key=lambda r: int(r[1:]))
# 8 pixels, 4 each side of the header; outermost at the edges, even pitch. Data flows right -> left:
# D1..D4 on the right (96.3 -> 60.5), hop across the middle, D5..D8 on the left (39.5 -> 3.7).
# 8 pixels + the header form 9 evenly spaced slots across the board; the header takes the centre slot.
X_OUT = 3.2 + 0.5
PITCH = (W - 2 * X_OUT) / 8.0
SLOT = [X_OUT + PITCH * i for i in range(9)]        # slot 4 = header
XD = [SLOT[8], SLOT[7], SLOT[6], SLOT[5], SLOT[3], SLOT[2], SLOT[1], SLOT[0]]
CAP_DX = 4.5   # decoupling cap offset from its pixel
# decoupling cap sits in the gap beside its pixel: 'B' = gap to the left (top-right quadrant), 'A' = gap to the right
ROLE = ['B', 'B', 'B', 'A', 'B', 'B', 'B', 'A']
for d, c, x, role in zip(px, caps, XD, ROLE):
    make(d, x, Y, 0)
    if role == 'B':
        make(c, x - CAP_DX, 2.5, 270)
    else:
        make(c, x + CAP_DX, 4.7, 270)

# ---- routing ---------------------------------------------------------------------------------------------
DATA_W, PWR_W = 0.25, 0.4
VIA_D, VIA_DRILL = 0.6, 0.3


def pad_of(ref, num):
    for pd in b.FindFootprintByReference(ref).Pads():
        if pd.GetNumber() == str(num):
            return pd
    raise KeyError((ref, num))


def pxy(pd):
    q = pd.GetPosition()
    return (pcbnew.ToMM(q.x), pcbnew.ToMM(q.y))


def track(net, layer, pts, w=DATA_W):
    for p0, p1 in zip(pts[:-1], pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(_v(*p0))
        t.SetEnd(_v(*p1))
        t.SetWidth(FromMM(w))
        t.SetLayer(layer)
        t.SetNet(net)
        b.Add(t)


def via(net, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(_v(x, y))
    v.SetWidth(FromMM(VIA_D))
    v.SetDrill(FromMM(VIA_DRILL))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetNet(net)
    b.Add(v)


F, B = pcbnew.F_Cu, pcbnew.B_Cu
gnd = netobjs['GND']
# data chain inside each group of four: D(k) DOUT (pad 2, bottom-left) -> D(k+1) DIN (pad 4, top-right)
for k in (0, 1, 2, 4, 5, 6):
    pb, pa = pxy(pad_of(px[k], 2)), pxy(pad_of(px[k + 1], 4))
    xc = (pb[0] + pa[0]) / 2.0
    track(pad_of(px[k], 2).GetNet(), F, [pb, (xc, pb[1]), (xc, pa[1]), pa])
# hop across the middle on the back (D4 DOUT -> D5 DIN)
n_hop = pad_of(px[3], 2).GetNet()
p2, p4 = pxy(pad_of(px[3], 2)), pxy(pad_of(px[4], 4))
v1, v2 = (p2[0] - 1.05, 4.3), (p4[0] + 1.35, p4[1])
track(n_hop, F, [p2, v1]); via(n_hop, *v1)
track(n_hop, B, [v1, (v1[0], 4.0), (v2[0], 4.0), v2])
via(n_hop, *v2); track(n_hop, F, [v2, p4])
# header DIN -> D1 DIN along the top edge on the back
n_in = pad_of('J1', 3).GetNet()
h3, d1 = pxy(pad_of('J1', 3)), pxy(pad_of(px[0], 4))
vi = (d1[0] - 1.15, 1.0)
track(n_in, B, [h3, (h3[0], 0.7), (vi[0], 0.7), vi])
via(n_in, *vi); track(n_in, F, [vi, d1])
# ground: every pixel GND pad, cap GND pad and bulk-cap GND pad drops to the back pour
for d in px:
    g = pxy(pad_of(d, 3))
    track(gnd, F, [g, (g[0], 6.7)], PWR_W); via(gnd, g[0], 6.7)
for c, role in zip(caps, ROLE):
    g = pxy(pad_of(c, 2))
    vy = 4.6 if role == 'B' else 6.75
    track(gnd, F, [g, (g[0], vy)], PWR_W); via(gnd, g[0], vy)
for c, dx in zip(bulk, (1.1, -1.1)):
    g = pxy(pad_of(c, 2))
    track(gnd, F, [g, (g[0] + dx + (0.0), g[1])], PWR_W); via(gnd, g[0] + dx + 0.0, g[1])

# ---- pours: +5V on the front, GND on the back --------------------------------------------------------------
for netname, layer, prio in (('+5V', F, 0), ('GND', B, 1)):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(netobjs[netname])
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(FromMM(0.25))
    z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(FromMM(0.25))
    z.SetThermalReliefSpokeWidth(FromMM(0.4))
    ol = z.Outline()
    ol.NewOutline()
    for (x, y) in [(-1, -1), (W + 1, -1), (W + 1, 9), (-1, 9)]:
        ol.Append(FromMM(x), FromMM(y))
    b.Add(z)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
print('saved', len(comps), 'footprints; pixels', px[0], '..', px[-1], 'caps', caps[0], '..', caps[-1])
