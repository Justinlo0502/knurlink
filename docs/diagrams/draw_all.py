"""Draws every Knurlink diagram. Run: python3 docs/diagrams/draw_all.py   (needs Pillow)
It also reports overlapping text, lines through blocks and labels that do not fit."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blockdraw import *
OUT = os.path.dirname(os.path.abspath(__file__))
D = []


def new(*a):
    d = Diagram(*a); D.append(d); return d


# 0 ---------------------------------------------------------------- key
d = new('00_how_to_read', 1120, 570, 'Key to the diagrams: line styles, block colours and symbols')
rows = [('wire', 'One wire', 'One signal: high or low', None), ('bus', 'Bus', 'Wires that work together. The number counts wires, or bits', 4),
        ('control', 'Control', 'Tells a block what to do, carries no data', None), ('power', 'Power', 'Supplies energy, not information', None),
        ('radio', 'Radio', 'Bluetooth, no wire at all', None), ('world', 'Physical', 'A force, or something a person does', None)]
d.text(24, 26, 'Lines', 18, True)
for i, (k, t, m, n) in enumerate(rows):
    y = 72 + i * 80
    a = d.block(24, y - 20, 44, 40, 'A', '', 'world'); b = d.block(196, y - 20, 44, 40, 'B', '', 'world')
    d.link([a.r(), b.l()], k, n=n)
    d.text(262, y - 10, t, 17, True); d.text(262, y + 12, m, 14, color='#3a424e')
d.text(700, 26, 'Block colours', 18, True)
for i, (k, t) in enumerate([('sensor', 'Sensor'), ('compute', 'Processing'), ('memory', 'Memory'), ('power', 'Power'), ('radio', 'Radio'), ('app', 'Phone app'), ('io', 'Connector\nor button'), ('world', 'Outside\nworld')]):
    d.block(700 + (i % 4) * 102, 50 + (i // 4) * 72, 94, 58, t, '', k, tsize=14)
d.text(700, 218, 'Symbols', 18, True)
c = d.block(700, 242, 94, 58, 'Block', '', 'compute', clock=True, tsize=14)
d.text(818, 262, 'Triangle: runs on a clock', 15, True); d.text(818, 282, 'It acts at each tick', 14, color='#3a424e')
m = d.mux(716, 326, 62, 75, 'Multiplexer', ['0', '1'], show=False); d.link([(690, 351), m.l(1 / 3)], 'wire', end=False); d.link([(690, 376), m.l(2 / 3)], 'wire', end=False)
d.link([(747, 424), (747, 393)], 'control', into=True); d.link([m.r(), (800, 363.5)], 'wire', end=False)
d.text(818, 354, 'Multiplexer: picks one input', 15, True); d.text(818, 374, 'The blue control line chooses which', 14, color='#3a424e')
d.link([(700, 462), (794, 462)], 'wire', end=False); d.link([(747, 438), (747, 486)], 'wire', end=False); d.dot(747, 462)
d.text(818, 462, 'Dot: the lines are joined', 15, True)
d.link([(700, 520), (794, 520)], 'wire', end=False); d.link([(747, 500), (747, 540)], 'wire', end=False)
d.text(818, 520, 'No dot: they only cross', 15, True)

# 1 ---------------------------------------------------------------- system
d = new('01_system', 1120, 500, 'The bar moves the pod, the pod measures and sends over Bluetooth, the phone app shows speed and effort to the lifter')
d.group(236, 40, 400, 350, 'Pod', 'strapped to the bar')
d.group(800, 40, 296, 350, 'Phone app')
bar = d.block(24, 86, 140, 84, 'Barbell', 'loaded', 'world'); lif = d.block(24, 270, 140, 84, 'Lifter', '', 'world')
sen = d.block(262, 86, 140, 84, 'Motion\nsensor', '', 'sensor', clock=.12); cpu = d.block(490, 86, 120, 84, 'Processor', 'with radio', 'compute', clock=.12)
bat = d.block(262, 270, 140, 84, 'Battery', '150 mAh', 'power'); mem = d.block(490, 270, 120, 84, 'Memory', 'keeps the set', 'memory')
a1 = d.block(826, 76, 244, 76, 'Clean up each rep', 'final speed', 'app'); a2 = d.block(826, 186, 244, 76, 'Estimate effort', 'reps in reserve, RPE', 'app'); a3 = d.block(826, 296, 244, 76, 'Screen', 'one result per rep', 'app')
d.link([lif.t(), bar.b()], 'world', 'lifts', at=(104, 220), anchor='start')
d.link([bar.r(), sen.l()], 'world', 'moves', at=(200, 113))
d.link([sen.r(), cpu.l()], 'bus', 'motion', at=(436, 98), n=2, slash=(436, 128))
d.link([cpu.b(), mem.t()], 'bus', 'store and\nread back', at=(536, 196), anchor='end', n=6, start=True, slash=(550, 220))
d.link([bat.t(), (332, 220), (452, 220), (452, 156), cpu.l(70 / 84)], 'power', '', None)
d.dot(332, 220, 'power'); d.link([(332, 220), sen.b()], 'power', 'power', at=(264, 220), anchor='start')
d.link([cpu.r(.35), (826, 115.4)], 'radio', 'Bluetooth', at=(718, 100), start=False)
d.link([a1.b(), a2.t()], 'bus'); d.link([a2.b(), a3.t()], 'bus')
d.link([a3.b(.7), (996.8, 470), (74, 470), lif.b(50 / 140)], 'world', 'sees speed, reps in reserve and RPE', at=(560, 486))
d.link([lif.b(.72), (124.8, 426), (909, 426), a3.b(83 / 244)], 'world', 'enters the load and their own call', at=(560, 410))

# 2 ---------------------------------------------------------------- first pod hardware
d = new('02_first_pod', 1120, 520, 'First pod: a XIAO nRF52840 board and an Adafruit 4692 sensor board joined by an I2C bus and one interrupt wire')
d.group(24, 24, 246, 260, 'Adafruit 4692 board'); d.group(440, 24, 656, 350, 'Seeed XIAO nRF52840 board')
s1 = d.block(50, 74, 194, 170, 'Motion sensor', 'LSM6DSO32\n32 g, 2000 deg/s\n833 samples/s', 'sensor', clock=.12)
u = d.block(480, 74, 210, 170, 'Processor', 'nRF52840\nARM Cortex-M4F\n64 MHz', 'compute', clock=.12)
f = d.block(860, 74, 190, 62, 'Flash memory', 'P25Q16H, 2 MB', 'memory'); ra = d.block(860, 176, 190, 62, 'Bluetooth radio', 'inside the nRF52840', 'radio')
usb = d.block(860, 288, 190, 62, 'USB-C socket', 'charge and program', 'io'); led = d.block(480, 306, 100, 46, 'LEDs', '', 'io', tsize=15)
btn = d.block(50, 420, 194, 66, 'Push button', 'start and stop', 'io'); ph = d.block(860, 422, 190, 62, 'Phone app', '', 'app')
d.link([s1.r(.25), u.l(.25)], 'bus', 'I²C: SDA, SCL', at=(355, 92), n=2, start=True, slash=(355, 116.5))
d.link([s1.r(.6), u.l(.6)], 'wire', 'INT1: data is ready', at=(355, 160))
d.link([(690, 105), f.l()], 'bus', 'quad SPI', at=(775, 82), n=6, start=True, slash=(775, 105))
d.link([(690, 207), ra.l()], 'bus', 'on-chip bus', at=(775, 188), start=True)
d.link([(650, 244), (650, 319), usb.l()], 'bus', 'USB: D+, D−', at=(760, 296), n=2, start=True, slash=(760, 319))
d.link([(530, 244), led.t()], 'bus', '', n=3, slash=(530, 268))
d.link([btn.r(), (400, 453), (400, 218), (480, 218)], 'wire', 'low when pressed', at=(322, 438))
d.link([ra.r(), (1078, 207), (1078, 453), ph.r()], 'radio', 'Bluetooth LE', at=(1066, 398), start=True, anchor='end')

# 3 ---------------------------------------------------------------- every wire in each bus
d = new('03_inside_the_buses', 1120, 640, 'I2C uses two shared wires, SPI uses four wires, quad SPI uses six wires')


def panel(y, h, name, use, left, right, wires, rk):
    d.text(24, y + 16, name, 18, True); d.text(24, y + 40, use[0], 14, color='#3a424e'); d.text(24, y + 59, use[1], 14, color='#3a424e')
    a = d.block(330, y, 170, h, left, 'controller', 'compute'); b = d.block(900, y, 190, h, right[0], right[1], rk)
    for i, (w, m, mode) in enumerate(wires):
        yy = y + h * (i + .5) / len(wires)
        k = 'control' if mode[0] == 'c' else 'wire'
        d.link([(500, yy), (900, yy)], k, start='<' in mode, end='>' in mode)
        d.text(516, yy - 11, w, 14, True); d.text(884, yy - 11, m, 14, color='#3a424e', anchor='end')
    return a, b


panel(20, 110, 'I²C, 2 wires', ('First pod: processor to sensor', '400 kbit/s, several chips can share it'), 'Processor', ('Motion sensor', 'address 0x6A'),
      [('SCL', 'clock, one tick per bit', 'w>'), ('SDA', 'data, both directions', 'w<>')], 'sensor')
panel(180, 176, 'SPI, 4 wires', ('Custom board: processor to sensor', '8 Mbit/s planned, a data wire each way'), 'Processor', ('Motion sensor', 'BMI270'),
      [('CS', 'chip select, “I mean you”', 'c>'), ('SCK', 'clock', 'w>'), ('MOSI', 'data, processor to sensor', 'w>'), ('MISO', 'data, sensor to processor', 'w<')], 'sensor')
panel(406, 216, 'Quad SPI, 6 wires', ('Both boards: processor to memory', 'Four data wires, so 4 bits per tick'), 'Processor', ('Flash memory', ''),
      [('CS', 'chip select', 'c>'), ('SCK', 'clock', 'w>'), ('IO0', 'data bit 0', 'w<>'), ('IO1', 'data bit 1', 'w<>'), ('IO2', 'data bit 2', 'w<>'), ('IO3', 'data bit 3', 'w<>')], 'memory')

# 4 ---------------------------------------------------------------- I2C waveform
d = new('04_i2c_on_the_wires', 1120, 360, 'The two I2C wires while the processor calls sensor address 0x6A: start, seven address bits, write bit, acknowledge')
bits = [1, 1, 0, 1, 0, 1, 0, 0, 0]; names = ['1', '1', '0', '1', '0', '1', '0', '0', '0']
x0, dx, sh, sl, dh, dl = 200, 88, 80, 130, 180, 230
d.text(24, 105, 'SCL', 18, True); d.text(68, 105, 'clock', 14, color='#3a424e'); d.text(24, 205, 'SDA', 18, True); d.text(68, 205, 'data', 14, color='#3a424e')
clk = f'M130 {sh}H{x0-6}V{sl}'; dat = f'M130 {dh}H{x0-36}V{dl}H{x0}'; lev = 0
for i, b in enumerate(bits):
    x = x0 + i * dx
    clk += f'H{x+dx*.32:g}V{sh}H{x+dx*.76:g}V{sl}'
    if b != lev: dat += f'H{x+2}V{dh if b else dl}'; lev = b
    d.raw(f'<rect x="{x+dx*.32:g}" y="60" width="{dx*.44:g}" height="186" fill="{"#d3e2ff" if i<7 else "#ffefb8" if i==7 else "#c9f2e6"}" opacity=".75"/>')
    d.text(x + dx * .54, 262, names[i], 18, True, anchor='middle')
xe = x0 + 9 * dx
clk += f'H{xe+20}'; dat += f'H{xe+20}'
d.raw(f'<path d="{clk}" fill="none" stroke="{INK}" stroke-width="3"/><path d="{dat}" fill="none" stroke="{INK}" stroke-width="3"/>')
d.text(xe + 32, 130, '…', 18, True); d.text(xe + 32, 226, '…', 18, True)
d.text(x0 - 36, 36, 'Start', 15, True, anchor='middle'); d.raw(f'<path d="M{x0-36} 50V240" stroke="#c23b1c" stroke-width="2" stroke-dasharray="4 4"/>')
d.text(x0 - 36, 262, 'SDA falls', 14, color='#3a424e', anchor='middle')
for a, b, t, u_ in ((0, 7, 'Address 1101010 = 0x6A', 'calls the motion sensor'), (7, 8, 'Write', ''), (8, 9, 'ACK', '')):
    xa, xb = x0 + a * dx + 14, x0 + b * dx - 2
    d.raw(f'<path d="M{xa} 282V292H{xb}V282" fill="none" stroke="#6b7380" stroke-width="2"/>')
    d.text((xa + xb) / 2, 310, t, 15, True, anchor='middle')
    if u_: d.text((xa + xb) / 2, 332, u_, 14, color='#3a424e', anchor='middle')
d.text(x0 + 8 * dx + 42, 332, 'sensor says “here”', 14, color='#3a424e', anchor='middle')
d.text((x0 + 4.5 * dx), 36, 'The sensor reads SDA while SCL is high (shaded)', 15, color='#3a424e', anchor='middle')

# 5 ---------------------------------------------------------------- power, first pod
d = new('05_first_pod_power', 1120, 460, 'First pod power: USB charges the cell through the board, the switch isolates the cell, and a 3.3 V rail feeds the parts')
d.group(300, 20, 550, 420, 'Seeed XIAO nRF52840 board')
us = d.block(24, 100, 170, 76, 'USB-C', '5 V from a charger', 'io'); ce = d.block(24, 270, 156, 90, 'Battery cell', '3.0 to 4.2 V,\nprotected', 'power')
ch = d.block(340, 100, 170, 76, 'Charger', '50 mA', 'power'); rg = d.block(620, 100, 190, 76, '3.3 V regulator', '', 'power')
sw = d.block(222, 285, 50, 60, 'S1', '', 'io', tsize=15)
dv = d.block(420, 380, 170, 46, 'Voltage divider', '', 'io', tsize=15); pr = d.block(650, 256, 160, 170, 'Processor', 'nRF52840', 'compute')
se = d.block(930, 100, 166, 76, 'Sensor board', '', 'sensor')
d.link([us.r(), ch.l()], 'power', '5 V', at=(268, 120)); d.dot(236, 138, 'power')
d.link([(236, 138), (236, 74), (715, 74), rg.t()], 'power', 'USB also runs the pod', at=(690, 56))
d.link([ce.r(), sw.l()], 'power', start=True); d.text(247, 362, 'slide switch', 14, color='#3a424e', anchor='middle')
d.link([ch.b(80 / 170), (420, 307)], 'power', 'charging', at=(408, 220), anchor='end')
d.link([sw.r(), (565, 315), (565, 138), rg.l()], 'power', 'cell voltage', at=(352, 298), start=True); d.dot(420, 315, 'power')
d.dot(505, 315, 'power'); d.link([(505, 315), (505, 380)], 'power')
d.link([rg.r(), se.l()], 'power', '3.3 V', at=(882, 120)); d.link([rg.b(105 / 190), pr.t(75 / 160)], 'power', '3.3 V', at=(738, 216), anchor='start')
d.link([(590, 392), (650, 392)], 'wire', 'P0.31', at=(618, 376)); d.link([(650, 414), (590, 414)], 'control', 'P0.14', at=(618, 431))
d.text(876, 268, 'P0.14 must stay low,', 15, True, '#1550e0'); d.text(876, 289, 'from the first line of code.', 15, True, '#1550e0')
for i, q in enumerate(('If it floats or goes high,', 'the divider can push P0.31', 'to its 3.6 V limit and', 'damage the processor.')): d.text(876, 318 + i * 19, q, 14, color='#3a424e')

# 6 ---------------------------------------------------------------- sample path
d = new('06_sample_path', 1120, 480, 'Samples enter at 833 per second, are checked for clipping, averaged to 208 per second, then stored, sent and used for live speed')
sn = d.block(24, 70, 150, 90, 'Motion sensor', '6 axes, 16 bits', 'sensor', clock=.12); ff = d.block(260, 70, 150, 90, 'Sample buffer', 'inside the\nsensor chip', 'memory', clock=.12)
cl = d.block(496, 70, 160, 90, 'Clip check', 'close to 32 g?', 'compute'); av = d.block(742, 70, 150, 90, 'Average', 'every 4 samples', 'compute', clock=.12)
up = d.block(24, 270, 180, 80, 'Upload', 'between sets', 'compute'); fl = d.block(310, 270, 150, 80, 'Flash log', '12 minutes', 'memory')
pk = d.block(560, 270, 150, 80, 'Packer', '16 samples\nper block', 'compute'); lv = d.block(860, 270, 200, 80, 'Live speed filter', 'finds reps', 'compute')
ra = d.block(740, 400, 160, 60, 'Bluetooth radio', '', 'radio', tsize=16)
d.link([sn.r(), ff.l()], 'bus', '833/s', at=(212, 88), n=96, slash=(210, 115)); d.link([ff.r(), cl.l()], 'bus', 'I²C', at=(448, 88), n=2, slash=(446, 115))
d.link([cl.r(), av.l()], 'bus', '833/s', at=(694, 88), n=96, slash=(692, 115))
d.link([av.r(), (960, 115), lv.t()], 'bus', '208/s', at=(930, 95), n=96, slash=(960, 160)); d.dot(960, 215, 'bus')
d.link([(960, 215), (385, 215), fl.t()], 'bus', '2.5 kB/s', at=(800, 197)); d.dot(635, 215, 'bus'); d.link([(635, 215), pk.t()], 'bus')
d.link([pk.b(), (635, 420), (740, 420)], 'bus', 'motion stream', at=(622, 396), anchor='end')
d.link([lv.b(.5), (960, 430), ra.r()], 'bus', 'rep result, 32 bytes', at=(972, 390), anchor='start')
d.link([fl.l(), up.r()], 'bus', 'full set', at=(257, 290)); d.link([up.b(), (114, 444), (740, 444)], 'bus', 'stored set', at=(300, 426))
d.link([cl.t(.5), (576, 34), (1090, 34), (1090, 310), lv.r()], 'control', 'clipped: mark this rep', at=(830, 18))

# 7 ---------------------------------------------------------------- state machine
d = new('07_pod_states', 1120, 590, 'Pod state machine with five states: Sleep, Idle, Armed, In set and Charging')
sl = d.bubble(130, 170, 100, 62, 'Sleep', 'sensor watches\nfor movement', 'world'); idl = d.bubble(480, 170, 100, 62, 'Idle', 'Bluetooth on', 'compute')
ar = d.bubble(870, 170, 126, 72, 'Armed', 'zero the gyro,\nupload the last set', 'sensor'); ins = d.bubble(870, 460, 122, 70, 'In set', 'log, stream,\ncount reps', 'app'); cg = d.bubble(480, 460, 110, 66, 'Charging', 'pod off the bar', 'power')
d.link([sl.right(150), idl.left(150)], 'control', 'button or movement', at=(305, 132)); d.link([idl.left(190), sl.right(190)], 'control', 'still for 10 min', at=(305, 208))
d.text(305, 226, 'or long press', 14, color='#1550e0', anchor='middle')
d.link([idl.right(170), ar.left(170)], 'control', 'bar still for 2 s,\nor button', at=(662, 134))
d.link([ar.top(870), (870, 44), (130, 44), sl.top(130)], 'control', 'still for 10 min or long press', at=(640, 28))
d.link([ar.bottom(835), ins.top(835)], 'control', 'bar moves and height\nchanges by 3 cm', at=(822, 306), anchor='end')
d.link([ins.top(905), ar.bottom(905)], 'control', 'still for 8 s after a rep,\nor button', at=(918, 306), anchor='start')
d.link([idl.bottom(445), cg.top(445)], 'control', 'USB plugged in', at=(434, 316), anchor='end'); d.link([cg.top(515), idl.bottom(515)], 'control', 'USB removed', at=(526, 316), anchor='start')
d.link([(480, 72), idl.top(480)], 'wire', 'power on', at=(468, 82), anchor='end')
d.text(24, 562, 'Each circle is a state, and the words inside it are what the pod does there. Each arrow is the event that moves it on.', 15, color='#3a424e')

# 8 ---------------------------------------------------------------- speed
d = new('08_speed_from_motion', 1120, 640, 'Gyro and accelerometer become bar speed and height by two integrations. A rest detector and a hit detector correct them')
ac = d.block(40, 30, 150, 80, 'Accelerometer', 'motion + gravity', 'sensor', clock=.12); gy = d.block(40, 180, 150, 80, 'Gyroscope', 'turning rate', 'sensor', clock=.12)
up = d.block(260, 30, 150, 80, 'Turn upright', 'find true up', 'compute'); ti = d.block(260, 180, 150, 80, 'Track tilt', 'adds up the turns', 'compute', clock=.12)
gr = d.block(470, 30, 120, 80, 'Subtract\ngravity', '', 'compute'); i1 = d.block(670, 30, 130, 80, 'Integrate', 'gives speed', 'compute', clock=.12); i2 = d.block(890, 30, 150, 80, 'Integrate', 'gives height', 'compute', clock=.12)
lv = d.block(670, 180, 130, 80, 'Move to\nbar centre', '', 'compute'); dc = d.block(890, 180, 150, 80, 'Undo drift', 'over the whole rep', 'compute')
rp = d.block(890, 320, 170, 86, 'Rep detector', 'mean, lowest speed,\nrange of motion', 'compute')
ht = d.block(220, 480, 150, 80, 'Hit detector', 'a knock over 0.8 g?', 'compute'); rs = d.block(490, 480, 370, 80, 'Rest detector', 'is the bar quiet, and really not moving?', 'compute')
d.link([ac.r(), up.l()], 'bus', '', n=48, slash=(218, 70)); d.link([gy.r(), ti.l()], 'bus', '', n=48, slash=(218, 220)); d.link([ti.t(), up.b()], 'bus', 'tilt', at=(320, 145), anchor='end')
d.link([up.r(), gr.l()], 'bus'); d.link([gr.r(), i1.l()], 'bus', 'accel.', at=(628, 50)); d.link([i1.r(), i2.l()], 'bus', 'speed', at=(842, 50)); d.link([i1.b(), lv.t()], 'bus', 'speed', at=(748, 140), anchor='start')
d.link([lv.r(), dc.l()], 'bus', 'speed', at=(842, 200)); d.link([i2.b(), dc.t()], 'bus', 'height', at=(978, 145), anchor='start'); d.link([(965, 260), (965, 320)], 'bus', 'corrected', at=(978, 286), anchor='start')
d.link([ti.r(), (510, 220), (510, 310), (735, 310), lv.b()], 'bus', 'turn rate, tilt', at=(638, 328), anchor='start')
d.dot(832, 220, 'bus'); d.link([(832, 220), (832, 480)], 'bus', 'speed', at=(820, 380), anchor='end')
d.link([i2.r(), (1098, 70), (1098, 520), rs.r()], 'bus', 'height', at=(980, 502))
d.link([ac.l(), (18, 70), (18, 520), ht.l()], 'bus', 'motion', at=(66, 502)); d.dot(180, 520, 'bus'); d.link([(180, 520), (180, 440), (510, 440), (510, 480)], 'bus', 'motion', at=(280, 422))
d.link([gy.b(), (115, 596), (600, 596), rs.b(110 / 370)], 'bus', 'turning rate', at=(300, 614))
d.link([ht.r(), rs.l()], 'control', 'just hit', at=(430, 504))
d.link([(560, 480), (560, 380), (335, 380), ti.b()], 'control', 'at rest: level the tilt', at=(430, 362)); d.link([(620, 480), (620, 92), (670, 92)], 'control', 'at rest: speed = 0', at=(632, 440), anchor='start')
d.link([(790, 480), (790, 408), (862, 408), (862, 244), (890, 244)], 'control', 'at rest: correct the rep', at=(874, 428), anchor='start')

# 9 ---------------------------------------------------------------- timing
d = new('09_one_set_in_time', 1120, 540, 'Timing diagram of one three-rep set: height, rest signal, pod state, logging, rep results and upload')
import math
X0, X1 = 190, 1096; lab = lambda y, t, u='': (d.text(24, y - (9 if u else 0), t, 16, True), u and d.text(24, y + 11, u, 14, color='#3a424e'))
ev = [330, 470, 610, 750]
for x in (300, 860): d.raw(f'<path d="M{x} 34V510" stroke="#9aa2ad" stroke-width="1.5" stroke-dasharray="4 5"/>')
d.text(300, 20, 'set starts', 14, color='#3a424e', anchor='middle'); d.text(860, 20, 'still for 8 s: set ends', 14, color='#3a424e', anchor='middle')
lab(82, 'Bar height')
p = f'M{X0} 55H300'
for i in range(3):
    a = 300 + i * 130; p += f'C{a+25} 55 {a+25} 110 {a+45} 110C{a+70+i*8} 110 {a+72+i*8} 55 {a+100} 55H{a+130}'
p += f'H{X1}'
d.raw(f'<path d="{p}" fill="none" stroke="#0b7a5e" stroke-width="3.5"/>')


def dig(y, spans, t, u='', col='#1550e0'):
    lab(y, t, u); p = f'M{X0} {y+18}'
    for a, b in spans: p += f'H{a}V{y-18}H{b}V{y+18}'
    d.raw(f'<path d="{p}H{X1}" fill="none" stroke="{col}" stroke-width="2.6"/>')


rest = [(X0, 300), (402, 430), (532, 560), (662, X1)]
lab(162, 'At rest', 'control wire'); p = f'M{X0} 144'
for i, (a, b) in enumerate(rest): p += (f'V144H{b}V180' if i == 0 else f'H{a}V144H{b}' + ('V180' if b != X1 else ''))
d.raw(f'<path d="{p}" fill="none" stroke="#1550e0" stroke-width="2.6"/>')


def busrow(y, cells, t, u=''):
    lab(y, t, u)
    for a, b, tx, k in cells:
        f_, e_ = KINDS[k] if k else ('none', '#9aa2ad')
        if tx is None: d.raw(f'<path d="M{a} {y}H{b}" stroke="#9aa2ad" stroke-width="2.4"/>'); continue
        d.raw(f'<path d="M{a} {y}L{a+8} {y-19}H{b-8}L{b} {y}L{b-8} {y+19}H{a+8}Z" fill="{f_}" stroke="{e_}" stroke-width="2.2"/>')
        if tw(tx, 14, True) > b - a - 12: d.warn.append('cell too narrow: ' + tx)
        d.text((a + b) / 2, y, tx, 14, True, anchor='middle', check=False)


busrow(240, [(X0, 300, 'Armed', 'sensor'), (300, 860, 'In set', 'app'), (860, X1, 'Armed', 'sensor')], 'Pod state', 'state value')
busrow(312, [(X0, 300, None, None), (300, 860, 'every sample at 208 per second', 'memory'), (860, X1, None, None)], 'Flash log')
busrow(384, [(X0, 440, None, None), (440, 520, 'Rep 1', 'app'), (520, 570, None, None), (570, 650, 'Rep 2', 'app'), (650, 700, None, None), (700, 780, 'Rep 3', 'app'), (780, X1, None, None)], 'Result to phone', 'by Bluetooth')
busrow(456, [(X0, 880, None, None), (880, 1060, 'send stored set', 'radio'), (1060, X1, None, None)], 'Upload', 'by Bluetooth')
d.text(X0, 516, 'Time runs left to right. Not to scale.', 14, color='#3a424e')

# 10 --------------------------------------------------------------- app
d = new('10_phone_app', 1120, 580, 'In the app a quality check decides whether a rep shows its speed or is marked with no number, and three inputs feed the effort estimate')
ra = d.block(24, 70, 140, 76, 'Bluetooth', 'motion stream', 'radio'); as_ = d.block(230, 70, 150, 76, 'Collect rep', 'ask again for gaps', 'app'); sm = d.block(446, 70, 170, 76, 'Clean up speed', 'uses both rests', 'app')
q = d.block(446, 230, 170, 76, 'Quality check', 'clipped? no rest?', 'app'); mx = d.mux(700, 70, 78, 111, 'Multiplexer', ['1', '0'], 'app', show=False)
db = d.block(24, 440, 200, 76, 'Lifter history', 'load, reps, past speeds', 'memory'); own = d.block(286, 440, 200, 76, 'Lifter’s own call', 'asked first', 'world')
ef = d.block(700, 320, 170, 90, 'Estimate effort', 'as a range', 'app'); sc = d.block(930, 95.5, 166, 60, 'Speed', 'this rep', 'app'); s2 = d.block(930, 320, 166, 90, 'Effort', 'reps in reserve,\nRPE, today’s 1RM', 'app')
d.link([ra.r(), as_.l()], 'bus', '208/s', at=(196, 88)); d.link([as_.r(), sm.l()], 'bus', '', None)
d.link([(616, 107), mx.l(1 / 3)], 'bus', 'speed', at=(654, 88))
d.link([(640, 144), mx.l(2 / 3)], 'wire'); d.text(692, 163, 'no number', 14, anchor='end')
d.link([sm.b(), q.t()], 'bus'); d.link([q.r(), (739, 268), (739, 171)], 'control', 'pass = 1', at=(664, 252), into=True)
d.link([mx.r(), sc.l()], 'bus', 'speed or no number', at=(854, 106)); d.dot(850, 125.5, 'bus'); d.link([(850, 125.5), (850, 320)], 'bus')
d.text(838, 230, 'only reps', 14, anchor='end'); d.text(838, 248, 'that pass', 14, anchor='end')
d.link([db.b(), (124, 556), (820, 556), ef.b(120 / 170)], 'bus', 'reps usually made at this load', at=(470, 538)); d.link([own.r(), (740, 478), (740, 410)], 'bus', 'reps left, by feel', at=(610, 460))
d.link([ef.r(), s2.l()], 'bus')

# 11 --------------------------------------------------------------- custom board
d = new('11_custom_board', 1120, 600, 'Custom board: BMI270 sensor on SPI, flash on its own quad SPI bus, nRF52840 module in the middle, USB-C charger and 3.0 V supply below')
d.group(20, 20, 1080, 480, 'Custom board', '20 × 33 mm, 4 layers')
s1 = d.block(50, 70, 200, 130, 'Motion sensor', 'Bosch BMI270\n16 g, 2000 deg/s', 'sensor', clock=.12); u = d.block(440, 70, 240, 250, 'Processor module', 'Raytac MDBT50Q-1MV2\nnRF52840, Bluetooth,\nantenna on board', 'compute', clock=.12)
f = d.block(870, 70, 200, 90, 'Flash memory', 'W25Q128, 16 MB', 'memory'); y1 = d.block(870, 190, 200, 52, 'Crystal', '32.768 kHz', 'io', tsize=15)
bt = d.block(870, 268, 200, 52, 'Button and LED', '', 'io', tsize=15)
usb = d.block(50, 396, 150, 74, 'USB-C', 'socket', 'io'); chg = d.block(440, 396, 150, 74, 'Charger', 'BQ24074', 'power'); ldo = d.block(690, 396, 160, 74, '3.0 V regulator', 'TLV75530', 'power')
ce = d.block(440, 528, 150, 56, 'Battery cell', '', 'power'); rail = d.block(930, 396, 140, 74, '3.0 V rail', 'feeds every chip', 'power', tsize=16)
d.link([s1.r(.3), (440, 109)], 'bus', 'SPI', at=(345, 88), n=4, start=True, slash=(345, 109)); d.link([s1.r(.75), (440, 167.5)], 'bus', 'INT1, INT2', at=(345, 148), n=2, slash=(345, 167.5))
d.link([(680, 115), f.l()], 'bus', 'quad SPI', at=(775, 94), n=6, start=True, slash=(775, 115)); d.link([y1.l(), (680, 216)], 'bus', 'slow clock', at=(775, 196), n=2, slash=(775, 216)); d.link([bt.l(), (680, 294)], 'bus', 'press, light', at=(775, 274), n=2, slash=(775, 294), start=True)
d.link([usb.t(), (125, 296), (440, 296)], 'bus', 'USB data: D+, D−', at=(290, 276), n=2, start=True, slash=(290, 296))
pg = d.block(50, 214, 150, 46, 'Program pads', '', 'io', tsize=15); d.link([pg.r(), (440, 237)], 'bus', 'SWD', at=(345, 217), n=2, start=True, slash=(345, 237))
d.link([usb.r(), chg.l()], 'power', '5 V', at=(320, 416)); d.link([chg.r(), ldo.l()], 'power', 'VSYS', at=(640, 416)); d.link([ldo.r(), rail.l()], 'power', '3.0 V', at=(888, 416))
d.link([chg.b(), ce.t()], 'power', 'charge and supply', at=(530, 512), start=True, anchor='start')
d.link([(490, 396), (490, 320)], 'bus', 'charging? USB in?', at=(472, 372), anchor='end', n=2, slash=(490, 362)); d.link([(550, 320), (550, 396)], 'control', 'stop charging if hot', at=(561, 358), anchor='start')

# 12 --------------------------------------------------------------- custom power
d = new('12_custom_board_power', 1120, 500, 'Custom board power: a power-path charger, reversed-battery protection, one 3.0 V rail, and firmware control of charging')
us = d.block(24, 70, 150, 84, 'USB-C', '5 V', 'io'); ch = d.block(310, 70, 200, 84, 'Charger and\npower path', 'BQ24074, 109 mA', 'power'); rg = d.block(640, 70, 170, 84, '3.0 V regulator', 'TLV75530', 'power')
ld = d.block(910, 70, 186, 84, 'All chips', 'processor, sensor,\nmemory', 'compute')
q1 = d.block(320, 240, 180, 76, 'Reverse guard', 'Q1, AO3401A', 'power'); ce = d.block(320, 396, 180, 80, 'Battery cell', '3.0 to 4.2 V,\nprotected', 'power')
th = d.block(24, 396, 180, 80, 'Temperature', '10k sensor under\nthe cell', 'sensor'); dv = d.block(600, 240, 170, 76, 'Voltage divider', 'halves the voltage', 'io'); pr = d.block(910, 240, 186, 236, 'Processor', 'checks the cell and\ncan stop charging', 'compute')
d.link([us.r(), ch.l()], 'power', '5 V (VBUS)', at=(242, 95)); d.link([ch.r(), rg.l()], 'power', 'VSYS', at=(575, 95)); d.link([rg.r(), ld.l()], 'power', '3.0 V', at=(860, 95))
d.link([q1.t(), ch.b()], 'power', 'VBAT', at=(422, 176), start=True, anchor='start'); d.dot(410, 197, 'power'); d.link([(410, 197), (685, 197), dv.t()], 'power')
d.link([ce.t(), q1.b()], 'power', 'cell +', at=(422, 356), start=True, anchor='start')
d.link([dv.r(), (910, 278)], 'wire', 'cell voltage', at=(838, 262)); d.link([th.r(.5), (262, 436), (262, 340), (910, 340)], 'wire', 'cell temperature', at=(700, 356)); 
d.dot(262, 340); d.link([(262, 340), (262, 135), (310, 135)], 'wire', 'too hot: charger stops', at=(252, 250), anchor='end')
d.link([(910, 440), (560, 440), (560, 135), (510, 135)], 'control', 'stop above 45 °C (CHG_nEN)', at=(730, 424))

bad = 0
os.makedirs(OUT, exist_ok=True)
for d in D:
    for w in d.save(OUT): print(d.name, '|', w); bad += 1
print(len(D), 'diagrams,', bad, 'layout warnings')
