#!/usr/bin/env python3
"""Generate lumi-control.kicad_sch (label-based schematic) from the part/net tables below.

Run:  python3 gen_sch.py          (from hardware/kicad/tools)
Re-running overwrites lumi-control.kicad_sch, so make hand edits in KiCad only after you stop using this script.
"""
import os, re, uuid, math
import symlib as S

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.join(HERE, '..', 'lumi-control')
ESP_SYM = os.path.join(HERE, '..', 'libs', 'Espressif.kicad_sym')
LUMI_SYM = os.path.join(HERE, '..', 'libs', 'Lumi.kicad_sym')
FP_ROOT = '/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints'
ROOT_UUID = '7c1b7c3e-5d5e-4a62-9d0a-4c1f6e2b0a11'


def uid():
    return str(uuid.uuid4())


# ------------------------------------------------------------------ library handling
def lib_path(lib):
    if lib == 'Espressif':
        return ESP_SYM
    if lib == 'Lumi':
        return LUMI_SYM
    return os.path.join(S.KSYM, lib + '.kicad_sym')


_sym_cache = {}


def sym_text(libid):
    if libid in _sym_cache:
        return _sym_cache[libid]
    lib, name = libid.split(':')
    t = S.flatten(lib_path(lib), name)
    t = re.sub(r'^\(symbol "%s"' % re.escape(name), '(symbol "%s"' % libid, t)
    # re-indent: lib_symbols children are indented one tab level in sch
    t = '\n'.join('\t' + l if l else l for l in t.split('\n'))
    pins = S.pins(S.flatten(lib_path(lib), name))
    _sym_cache[libid] = (t, pins)
    return _sym_cache[libid]


# ------------------------------------------------------------------ geometry
def rot_pin(px, py, rot):
    r = math.radians(rot)
    return (px * math.cos(r) - py * math.sin(r), px * math.sin(r) + py * math.cos(r))


def pin_pos(sx, sy, px, py, a, rot):
    rx, ry = rot_pin(px, py, rot)
    x, y = round(sx + rx, 2), round(sy - ry, 2)
    out = (a + rot + 180) % 360          # outward direction (math angle, y up)
    return x, y, out


def out_vec(out):
    o = int(round(out)) % 360
    return {0: (1, 0), 90: (0, -1), 180: (-1, 0), 270: (0, 1)}[o]


# ------------------------------------------------------------------ output buffers
wires, labels, syms, texts, ncs = [], [], [], [], []
refcount = {}
pwr_n = [0]
used_libs = {}
flag_done = set()


def fmt(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def add_wire(x1, y1, x2, y2):
    wires.append('\t(wire\n\t\t(pts\n\t\t\t(xy %s %s) (xy %s %s)\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                 % (fmt(x1), fmt(y1), fmt(x2), fmt(y2), uid()))


def add_label(name, x, y, out):
    ang = {0: 0, 90: 90, 180: 180, 270: 270}[int(round(out)) % 360]
    just = 'left' if ang in (0, 90) else 'right'
    labels.append('\t(label "%s"\n\t\t(at %s %s %d)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify %s bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                  % (name, fmt(x), fmt(y), ang, just, uid()))


def add_text(s, x, y, size=2.0):
    texts.append('\t(text "%s"\n\t\t(exclude_from_sim no)\n\t\t(at %s %s 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size %s %s)\n\t\t\t\t(bold yes)\n\t\t\t)\n\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "%s")\n\t)\n'
                 % (s, fmt(x), fmt(y), size, size, uid()))


def add_nc(x, y):
    ncs.append('\t(no_connect\n\t\t(at %s %s)\n\t\t(uuid "%s")\n\t)\n' % (fmt(x), fmt(y), uid()))


POWER = {'GND': 'power:GND', '+5V': 'power:+5V', '+3V3': 'power:+3V3', 'VIN24': 'power:+24V'}
PWR_LABEL = {'GND': 'GND', '+5V': '+5V', '+3V3': '+3V3', 'VIN24': '+24V'}


def power_symbol(net, x, y):
    libid = POWER[net]
    t, pins = sym_text(libid)
    used_libs[libid] = t
    pwr_n[0] += 1
    ref = '#PWR%03d' % pwr_n[0]
    yoff = 3.5 if net == 'GND' else -3.5
    syms.append(inst(libid, ref, PWR_LABEL[net], x, y, 0, '', {}, hide_ref=True, ref_pos=(x + 1.5, y + (yoff))))
    # PWR_FLAG once per power net
    if net not in flag_done and net != '+3V3':   # +3V3 is already driven by the LDO power-out pin
        flag_done.add(net)
        libid = 'power:PWR_FLAG'
        t, pins = sym_text(libid)
        used_libs[libid] = t
        pwr_n[0] += 1
        fx, fy = x + 5.08, y   # stub to a flag next to it
        # place the flag on the same net via its own wire
        add_wire(x, y, fx, fy)
        syms.append(inst(libid, '#FLG%03d' % pwr_n[0], 'PWR_FLAG', fx, fy, 0, '', {}, hide_ref=True,
                         ref_pos=(fx + 1.5, fy - 4)))


def prop(name, val, x, y, hide=False, just='left'):
    h = '\n\t\t\t(hide yes)' if hide else ''
    return ('\t\t(property "%s" "%s"\n\t\t\t(at %s %s 0)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t\t(justify %s)%s\n\t\t\t)\n\t\t)\n'
            % (name, val, fmt(x), fmt(y), just, h))


def inst(libid, ref, value, x, y, rot, footprint, extra, hide_ref=False, ref_pos=None, val_pos=None, dnp=False):
    t, pins = sym_text(libid)
    used_libs[libid] = t
    s = '\t(symbol\n\t\t(lib_id "%s")\n\t\t(at %s %s %d)\n\t\t(unit 1)\n\t\t(exclude_from_sim no)\n\t\t(in_bom %s)\n\t\t(on_board %s)\n\t\t(dnp %s)\n\t\t(uuid "%s")\n' % (
        libid, fmt(x), fmt(y), rot, 'no' if ref.startswith('#') else 'yes', 'no' if ref.startswith('#') else 'yes',
        'yes' if dnp else 'no', uid())
    if ref.startswith('TP'):
        s = s.replace('(in_bom yes)', '(in_bom no)', 1)
    rp = ref_pos or (x + 4, y - 2)
    vp = val_pos or (x + 4, y + 1)
    s += prop('Reference', ref, rp[0], rp[1], hide=hide_ref)
    s += prop('Value', value, vp[0], vp[1], hide=hide_ref)
    s += prop('Footprint', footprint, x, y, hide=True)
    s += prop('Datasheet', '~', x, y, hide=True)
    s += prop('Description', '', x, y, hide=True)
    for k, v in extra.items():
        s += prop(k, v, x, y, hide=True)
    for p in pins:
        s += '\t\t(pin "%s"\n\t\t\t(uuid "%s")\n\t\t)\n' % (p[0], uid())
    s += '\t\t(instances\n\t\t\t(project "lumi-control"\n\t\t\t\t(path "/%s"\n\t\t\t\t\t(reference "%s")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n' % (ROOT_UUID, ref)
    return s


def part(prefix, libid, value, x, y, nets, fp, rot=0, extra=None, ref=None, dnp=False, ref_pos=None, val_pos=None, stub=5.08):
    """nets: {pin_number: net_name | None(no connect)}"""
    x = round(round(x / 2.54) * 2.54, 2)
    y = round(round(y / 2.54) * 2.54, 2)
    if ref is None:
        refcount[prefix] = refcount.get(prefix, 0) + 1
        ref = '%s%d' % (prefix, refcount[prefix])
    if fp and fp.split(':')[0] not in ('Espressif', 'Lumi'):
        lib, name = fp.split(':')
        path = os.path.join(FP_ROOT, lib + '.pretty', name + '.kicad_mod')
        if not os.path.exists(path):
            print('WARNING: footprint missing:', fp)
    t, pins = sym_text(libid)
    syms.append(inst(libid, ref, value, x, y, rot, fp, extra or {}, dnp=dnp, ref_pos=ref_pos, val_pos=val_pos))
    done = set()
    for num, net in nets.items():
        pl = [p for p in pins if p[0] == str(num)]
        if not pl:
            raise KeyError('%s has no pin %s' % (libid, num))
        p = pl[0]
        px, py, out = pin_pos(x, y, p[2], p[3], p[4], rot)
        key = (px, py, net)
        if key in done:
            continue
        done.add(key)
        if net is None:
            add_nc(px, py)
            continue
        vx, vy = out_vec(out)
        ex, ey = round(px + vx * stub, 2), round(py + vy * stub, 2)
        add_wire(px, py, ex, ey)
        if net in POWER:
            power_symbol(net, ex, ey)
        else:
            add_label(net, ex, ey, out)
    return ref


# ------------------------------------------------------------------ the design
C0603 = 'Capacitor_SMD:C_0603_1608Metric'
C0805 = 'Capacitor_SMD:C_0805_2012Metric'
C1206 = 'Capacitor_SMD:C_1206_3216Metric'
R0603 = 'Resistor_SMD:R_0603_1608Metric'
R1206 = 'Resistor_SMD:R_1206_3216Metric'
HDR = 'Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical'
SWFP = 'Lumi:SW_SPST_TS-1088-AR02016'


def build():
    # ---------- Block 1: 24 V input / protection
    add_text('1. 24 V INPUT & PROTECTION (adapter 24 V / 1 A)', 20, 28)
    part('J', 'Connector_Generic:Conn_01x02', '24V IN', 35, 55, {1: 'VIN_RAW', 2: 'GND'}, HDR % 2,
         extra={'Note': 'Solder wires: pin1 = +24 V (red), pin2 = GND (black)'}, ref_pos=(37, 50), val_pos=(37, 58))
    part('F', 'Device:Polyfuse', 'PTC 1.1A', 70, 55, {1: 'VIN_RAW', 2: 'VIN24'}, 'Fuse:Fuse_1812_4532Metric')
    part('D', 'Device:D_TVS', 'SMBJ26A (TBC)', 105, 55, {1: 'VIN24', 2: 'GND'}, 'Diode_SMD:D_SMB', rot=90,
         extra={'Note': 'Check vs AP63205 abs-max; prefer unidirectional TVS'})
    part('C', 'Device:C', '10uF 35V', 135, 55, {1: 'VIN24', 2: 'GND'}, C1206)
    part('C', 'Device:C', '10uF 35V', 165, 55, {1: 'VIN24', 2: 'GND'}, C1206)
    part('C', 'Device:C_Polarized', '100uF 35V', 195, 55, {1: 'VIN24', 2: 'GND'}, 'Capacitor_SMD:CP_Elec_6.3x5.4')

    # ---------- Block 2: 5 V buck
    add_text('2. 24 V -> 5 V BUCK (AP63205WU)', 20, 90)
    part('U', 'Regulator_Switching:AP63205WU', 'AP63205WU-7', 60, 115,
         {1: '+5V', 2: 'VIN24', 3: 'VIN24', 4: 'GND', 5: 'SW5', 6: 'BST5'}, 'Package_TO_SOT_SMD:TSOT-23-6',
         extra={'LCSC': 'C2071056'}, stub=7.62, ref_pos=(52, 102), val_pos=(52, 130))
    part('L', 'Device:L', '4.7uH 2.5A', 112, 108, {1: 'SW5', 2: '+5V'}, 'Inductor_SMD:L_Bourns-SRN4018', rot=90,
         extra={'Note': 'Value per AP63205 datasheet typical application'}, ref_pos=(110, 102), val_pos=(110, 114))
    part('C', 'Device:C', '100nF', 112, 130, {1: 'BST5', 2: 'SW5'}, C0603, rot=90, ref_pos=(110, 126), val_pos=(110, 136))
    part('C', 'Device:C', '22uF 10V', 150, 118, {1: '+5V', 2: 'GND'}, C0805)
    part('C', 'Device:C', '22uF 10V', 180, 118, {1: '+5V', 2: 'GND'}, C0805)

    # ---------- Block 3: 3.3 V LDO
    add_text('3. 5 V -> 3.3 V LDO (AP2112K-3.3)', 20, 160)
    part('U', 'Regulator_Linear:AP2112K-3.3', 'AP2112K-3.3', 65, 185,
         {1: '+5V', 2: 'GND', 3: '+5V', 4: None, 5: '+3V3'}, 'Package_TO_SOT_SMD:SOT-23-5', extra={'LCSC': 'C51118'}, stub=7.62, ref_pos=(57, 172), val_pos=(57, 200))
    part('C', 'Device:C', '1uF', 35, 185, {1: '+5V', 2: 'GND'}, C0603)
    part('C', 'Device:C', '10uF', 105, 185, {1: '+3V3', 2: 'GND'}, C0805)
    part('C', 'Device:C', '100nF', 135, 185, {1: '+3V3', 2: 'GND'}, C0603)

    # ---------- Block 4: LED driver
    add_text('4. LED DRIVER: PT4115 (0.574 A high / ~0.306 A low via DIM)', 20, 222)
    part('U', 'Lumi:PT4115', 'PT4115 (UMW)', 70, 255,
         {5: 'VIN24', 2: 'GND', 3: 'DIM', 4: 'LED_PLUS', 1: 'SW_LED'}, 'Package_TO_SOT_SMD:SOT-89-5',
         extra={'LCSC': 'C347356'}, stub=7.62, ref_pos=(58, 238), val_pos=(58, 270))
    part('R', 'Device:R', '0.18R 1% (Rs)', 112, 238, {1: 'VIN24', 2: 'LED_PLUS'}, R1206, rot=90,
         extra={'Note': 'I = 0.1V / Rs ; 0.17-0.18 ohm for ~0.57 A'}, ref_pos=(108, 232), val_pos=(108, 244))
    part('D', 'Device:D_Schottky', 'SS34', 112, 262, {2: 'SW_LED', 1: 'VIN24'}, 'Diode_SMD:D_SMA', rot=0,
         extra={'Note': 'Anode at SW, cathode at VIN (freewheel to input)'}, ref_pos=(116, 258), val_pos=(116, 268))
    part('L', 'Device:L', '47uH >=1A', 150, 262, {1: 'SW_LED', 2: 'LED_MINUS'}, 'Inductor_SMD:L_6.3x6.3_H3', rot=90,
         ref_pos=(148, 256), val_pos=(148, 268))
    part('C', 'Device:C', '2.2uF 50V', 185, 250, {1: 'LED_PLUS', 2: 'LED_MINUS'}, C1206, rot=0)
    part('J', 'Connector_Generic:Conn_01x02', 'LED OUT', 215, 250, {1: 'LED_PLUS', 2: 'LED_MINUS'}, HDR % 2,
         extra={'Note': 'To stock aluminium LED PCB: pin1 = L+ (anode), pin2 = L-'}, ref_pos=(217, 245), val_pos=(217, 253))
    part('R', 'Device:R', '1k', 52, 285, {1: 'DIM_PWM', 2: 'DIM'}, R0603, rot=90, ref_pos=(50, 280), val_pos=(50, 290))
    part('C', 'Device:C', '100nF (DNP, RC filter)', 85, 285, {1: 'DIM', 2: 'GND'}, C0603, dnp=True, val_pos=(89, 288))

    # ---------- Block 5: NeoPixel output
    add_text('5. NEOPIXEL OUTPUT (strip: 5V-GND-DIN-GND-5V)', 245, 28)
    part('U', '74xGxx:74AHCT1G125', 'SN74AHCT1G125', 285, 62,
         {1: 'GND', 2: 'NEOPIX_3V3', 3: 'GND', 4: 'NEOPIX_Y', 5: '+5V'}, 'Package_TO_SOT_SMD:SOT-23-5', extra={'LCSC': 'C7484'}, stub=7.62, ref_pos=(277, 44), val_pos=(277, 78))
    part('R', 'Device:R', '330R', 322, 62, {1: 'NEOPIX_Y', 2: 'NEOPIX_DIN'}, R0603, rot=90, ref_pos=(322, 57), val_pos=(322, 68))
    part('C', 'Device:C', '100nF', 310, 40, {1: '+5V', 2: 'GND'}, C0603)
    part('C', 'Device:C', '22uF 10V', 340, 40, {1: '+5V', 2: 'GND'}, C0805)
    part('J', 'Connector_Generic:Conn_01x05', 'NEOPIXEL 1x5', 375, 62,
         {1: '+5V', 2: 'GND', 3: 'NEOPIX_DIN', 4: 'GND', 5: '+5V'}, HDR % 5,
         extra={'Note': '5V-GND-DIN-GND-5V (symmetric)'}, ref_pos=(377, 52), val_pos=(377, 74))

    # ---------- Block 6: ESP32-C6
    add_text('6. ESP32-C6-WROOM-1-N4', 245, 95)
    part('U', 'Espressif:ESP32-C6-WROOM-1', 'ESP32-C6-WROOM-1-N4', 320, 190,
         {1: 'GND', 28: 'GND', 29: 'GND', 2: '+3V3', 3: 'EN', 4: None, 5: None, 6: 'DIM_PWM', 7: 'NEOPIX_3V3', 8: 'VIN_MON',
          9: 'NTC_ADC', 10: 'IO8', 11: 'IO10', 12: 'IO11', 13: 'USB_DM', 14: 'USB_DP', 15: 'BOOT', 16: None, 17: None, 18: None,
          19: None, 20: 'I2C_SDA', 21: 'I2C_SCL', 22: None, 23: None, 24: 'UART_RX', 25: 'UART_TX', 26: 'LED_STATUS',
          27: 'K1_BTN'}, 'Espressif:ESP32-C6-WROOM-1', extra={'LCSC': 'C6034714'}, stub=7.62,
         ref_pos=(336, 150), val_pos=(336, 154))

    # ---------- Block 7: ESP support / IO


def build2():
    # support circuits placed right of the ESP block (x 400+ would overflow A3), so use column x 245-300 below block 5
    add_text('7. SUPPORT', 245, 130)
    # EN
    part('R', 'Device:R', '10k', 255, 150, {1: '+3V3', 2: 'EN'}, R0603)
    part('C', 'Device:C', '1uF', 275, 150, {1: 'EN', 2: 'GND'}, C0603)
    part('SW', 'Switch:SW_Push', 'RESET', 255, 180, {1: 'EN', 2: 'GND'}, SWFP, extra={'Note': 'optional, DNP ok'})
    part('R', 'Device:R', '10k', 255, 205, {1: '+3V3', 2: 'IO8'}, R0603, extra={'Note': 'GPIO8=1 for UART download mode'})
    part('SW', 'Switch:SW_Push', 'BOOT', 255, 235, {1: 'BOOT', 2: 'GND'}, SWFP, extra={'Note': 'GPIO9 low at reset = download mode'})
    # K1
    part('SW', 'Switch:SW_Push', 'K1 (3 mm high tact)', 255, 265, {1: 'K1_BTN', 2: 'GND'}, SWFP,
         extra={'Note': 'FOOTPRINT PLACEHOLDER - match stock K1 / 3 mm height'})
    part('C', 'Device:C', '100nF', 280, 265, {1: 'K1_BTN', 2: 'GND'}, C0603)
    # decoupling ESP
    part('C', 'Device:C', '10uF', 345, 120, {1: '+3V3', 2: 'GND'}, C0805)
    part('C', 'Device:C', '100nF', 370, 120, {1: '+3V3', 2: 'GND'}, C0603)
    # NTC
    part('R', 'Device:R', '10k 1%', 345, 235, {1: '+3V3', 2: 'NTC_ADC'}, R0603)
    part('TH', 'Device:Thermistor_NTC', 'NTC 10k B3950', 370, 235, {1: 'NTC_ADC', 2: 'GND'}, 'Resistor_SMD:R_0603_1608Metric')
    part('C', 'Device:C', '100nF', 395, 235, {1: 'NTC_ADC', 2: 'GND'}, C0603)
    # status LED
    part('R', 'Device:R', '1k', 300, 245, {1: 'LED_STATUS', 2: 'LED_A'}, R0603)
    part('D', 'Device:LED', 'STATUS', 325, 245, {2: 'LED_A', 1: 'GND'}, 'LED_SMD:LED_0603_1608Metric', rot=90)
    # headers
    part('J', 'Connector_Generic:Conn_01x06', 'UART PROG', 395, 150,
         {1: 'GND', 2: 'UART_TX', 3: 'UART_RX', 4: 'EN', 5: 'BOOT', 6: '+3V3'}, HDR % 6,
         extra={'Note': 'No USB: flash over UART; leave unpopulated/pads if preferred'}, ref_pos=(397, 135), val_pos=(397, 165))
    build3()


def build3():
    """Expansion: 7-pin sensor header (J5), 24 V monitor divider on GPIO0, USB test pads."""
    part('J', 'Connector_Generic:Conn_01x07', 'EXPANSION (I2C/UART)', 395, 205,
         {1: '+3V3', 2: 'I2C_SDA', 3: 'I2C_SCL', 4: 'GND', 5: '+5V', 6: 'IO10', 7: 'IO11'}, HDR % 7, ref='J5',
         extra={'Note': '3V3,SDA,SCL,GND,5V,IO10,IO11 - e.g. VEML7700/BH1750/SHT4x on I2C, LD2410C on 5V + IO10/IO11 as UART1'},
         dnp=True, ref_pos=(397, 190), val_pos=(397, 222))
    add_text('8. 24 V INPUT MONITOR (GPIO0 ADC, 24 V -> 2.57 V)', 150, 165)
    part('R', 'Device:R', '100k', 160, 185, {1: 'VIN24', 2: 'VIN_MON'}, R0603, ref='R8', extra={'LCSC': 'C25803'})
    part('R', 'Device:R', '10k', 185, 185, {1: 'VIN_MON', 2: 'GND'}, R0603, ref='R9')
    part('C', 'Device:C', '100nF', 210, 185, {1: 'VIN_MON', 2: 'GND'}, C0603, ref='C19')
    add_text('9. USB TEST PADS (native USB flash/recovery)', 150, 208)
    part('TP', 'Connector:TestPoint', 'USB_DM', 160, 222, {1: 'USB_DM'}, 'TestPoint:TestPoint_Pad_D1.5mm', ref='TP1')
    part('TP', 'Connector:TestPoint', 'USB_DP', 185, 222, {1: 'USB_DP'}, 'TestPoint:TestPoint_Pad_D1.5mm', ref='TP2')


def write():
    # lib_symbols
    libs = '\n'.join(v for v in used_libs.values())
    out = '(kicad_sch\n\t(version 20250114)\n\t(generator "eeschema")\n\t(generator_version "9.0")\n\t(uuid "%s")\n\t(paper "A3")\n' % ROOT_UUID
    out += '\t(title_block\n\t\t(title "Lumi Task Lamp - ESP32-C6 control board")\n\t\t(date "2026-11-13")\n\t\t(rev "0.1")\n\t\t(company "")\n\t\t(comment 1 "24 V in, PT4115 LED driver, 5 V NeoPixel output, ESP32-C6-WROOM-1-N4")\n\t)\n'
    out += '\t(lib_symbols\n%s\n\t)\n' % libs
    out += ''.join(wires) + ''.join(labels) + ''.join(ncs) + ''.join(texts) + ''.join(syms)
    out += '\t(sheet_instances\n\t\t(path "/"\n\t\t\t(page "1")\n\t\t)\n\t)\n\t(embedded_fonts no)\n)\n'
    import bom_overrides
    out, _n = bom_overrides.patch_text(out)
    open(os.path.join(PRJ, 'lumi-control.kicad_sch'), 'w').write(out)
    print('parts: %d  wires: %d  labels: %d' % (len(syms), len(wires), len(labels)))


if __name__ == '__main__':
    build()
    build2()
    write()
