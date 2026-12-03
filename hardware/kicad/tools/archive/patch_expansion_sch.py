"""One-off in-place patch of lumi-control.kicad_sch (keeps existing symbol UUIDs so PCB links survive):
 - J5 4-pin -> 7-pin expansion header (same symbol UUID)
 - U5 pins 8/11/12/13/14 get nets VIN_MON/IO10/IO11/USB_DM/USB_DP
 - new R8, R9, C19 (24 V monitor), TP1, TP2 (USB pads)
usage: python3 patch_expansion_sch.py   (KiCad must be closed)"""
import os, re, sys
import gen_sch as G

path = os.path.join(G.PRJ, 'lumi-control.kicad_sch')
t = open(path).read()
assert 'VIN_MON' not in t, 'already patched'

def remove_block(t, start_pat):
    i = t.index(start_pat)
    j = t.index('\n\t)\n', i) + 4
    return t[:i] + t[j:]

# ---- old J5
blocks = t.split('\n\t(symbol\n')
oldj5 = [b for b in blocks[1:] if '(property "Reference" "J5"' in b][0]
old_uuid = re.search(r'\(dnp [a-z]+\)\n\t\t\(uuid "([^"]+)"', oldj5).group(1)
ox, oy, orot = re.search(r'\(at ([\d.\-]+) ([\d.\-]+) (\d+)\)', oldj5).groups()
ox, oy, orot = float(ox), float(oy), int(orot)
t = t.replace('\n\t(symbol\n' + oldj5, '\n', 1) if False else t
i = t.index('\n\t(symbol\n' + oldj5)
t = t[:i] + t[i + len('\n\t(symbol\n' + oldj5):]
# the block text ended with the symbol's closing "\t)" handled by the split; fix leftover paren
# (split keeps the closing ')' of the symbol as the end of oldj5, so nothing else to remove)
_, pins = G.sym_text('Connector_Generic:Conn_01x04')
for p in pins:
    px, py, out = G.pin_pos(ox, oy, p[2], p[3], p[4], orot)
    vx, vy = G.out_vec(out)
    ex, ey = round(px + vx * 5.08, 2), round(py + vy * 5.08, 2)
    t = remove_block(t, '\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n' % (G.fmt(px), G.fmt(py), G.fmt(ex), G.fmt(ey)))
    name = {'2': 'I2C_SDA', '3': 'I2C_SCL'}.get(p[0])
    if name:
        t = remove_block(t, '\t(label "%s"\n\t\t(at %s %s ' % (name, G.fmt(ex), G.fmt(ey)))
    else:   # +3V3 / GND power symbol at the wire end
        lib = 'power:+3V3' if p[0] == '1' else 'power:GND'
        pat = '\n\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s ' % (lib, G.fmt(ex), G.fmt(ey))
        i = t.index(pat)
        j = t.index('\n\t)', i + 5) + 3
        t = t[:i] + t[j:]

# ---- U5 pins
ublk = [b for b in blocks[1:] if '(property "Reference" "U5"' in b][0]
ux, uy, urot = re.search(r'\(at ([\d.\-]+) ([\d.\-]+) (\d+)\)', ublk).groups()
ux, uy, urot = float(ux), float(uy), int(urot)
_, upins = G.sym_text('Espressif:ESP32-C6-WROOM-1')
new_pin_nets = {8: 'VIN_MON', 11: 'IO10', 12: 'IO11', 13: 'USB_DM', 14: 'USB_DP'}
for num, net in new_pin_nets.items():
    p = [q for q in upins if q[0] == str(num)][0]
    px, py, out = G.pin_pos(ux, uy, p[2], p[3], p[4], urot)
    t = remove_block(t, '\t(no_connect\n\t\t(at %s %s)\n' % (G.fmt(px), G.fmt(py)))
    vx, vy = G.out_vec(out)
    ex, ey = round(px + vx * 7.62, 2), round(py + vy * 7.62, 2)
    G.add_wire(px, py, ex, ey)
    G.add_label(net, ex, ey, out)

# ---- new parts
G.flag_done.update(['GND', '+5V', '+3V3', 'VIN24'])
G.pwr_n[0] = 300
G.build3()
syms = []
for s in G.syms:
    if '(property "Reference" "J5"' in s:
        s = re.sub(r'(\(dnp [a-z]+\)\n\t\t\(uuid ")[^"]+', lambda m: m.group(1) + old_uuid, s, count=1)
    syms.append(s)

# ---- lib symbols
add = ''
for libid, txt in G.used_libs.items():
    if '(symbol "%s"' % libid not in t:
        add += txt + '\n'
k = t.index('\t(lib_symbols\n')
# find end of lib_symbols: the first '\n\t)\n' after k at depth 1
end = t.index('\n\t)\n', t.rindex('\n\t\t)\n', 0, t.index('\n\t(wire\n')) ) + 0
t = t[:end] + '\n' + add.rstrip('\n') + t[end:]

# ---- assemble
tail = t.index('\t(sheet_instances')
body = ''.join(G.wires) + ''.join(G.labels) + ''.join(G.ncs) + ''.join(G.texts) + ''.join(syms)
t = t[:tail] + body + t[tail:]
import bom_overrides
t, n = bom_overrides.patch_text(t)
open(path, 'w').write(t)
print('patched; bom overrides applied', n)
