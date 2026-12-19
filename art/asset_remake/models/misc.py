"""Tram cabin, Rose Garden arena, PDX hangar. usage: -- OUT tram|arena|hangar"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:]
OUT, WHICH = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
random.seed(31)
reset()
M = dict(
    paint=node_mat('PaintCream', (0.75, 0.70, 0.58), rough=0.45, noise_scale=0.8, dirt=0.45, stretch=0.3),
    paint2=node_mat('PaintRed', (0.50, 0.09, 0.06), rough=0.45, noise_scale=0.8, dirt=0.45, stretch=0.3),
    chrome=node_mat('Chrome', (0.75, 0.75, 0.75), rough=0.15, metal=1.0, noise_scale=2, dirt=0.3),
    glass=node_mat('Glass', (0.08, 0.10, 0.11), rough=0.05, noise_scale=1, dirt=0.3, bump=0),
    steel=node_mat('Steel', (0.16, 0.16, 0.16), rough=0.5, metal=0.9, noise_scale=1.5, dirt=0.4),
    panel=node_mat('MetalPanel', (0.48, 0.50, 0.52), rough=0.45, metal=0.7, noise_scale=0.3, dirt=0.5, dirt_col=(0.25, 0.18, 0.12), stretch=0.3),
    darkpanel=node_mat('DarkPanel', (0.12, 0.13, 0.15), rough=0.4, metal=0.7, noise_scale=0.5, dirt=0.4),
    concrete=node_mat('Concrete', (0.45, 0.43, 0.40), rough=0.9, noise_scale=0.3, dirt=0.6),
    rib=node_mat('RibbedCladding', (0.40, 0.42, 0.40), rough=0.5, metal=0.7, noise_scale=0.3, dirt=0.55, dirt_col=(0.30, 0.16, 0.08), stretch=0.2),
    ground=node_mat('Ground', (0.14, 0.14, 0.13), rough=0.95, noise_scale=0.1, dirt=0.4),
    dark=node_mat('Interior', (0.03, 0.03, 0.03), rough=0.9, noise_scale=1, dirt=0.2),
    plank=node_mat('Planks', (0.32, 0.22, 0.13), rough=0.9, noise_scale=3, dirt=0.5),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
bm = bmesh.new()
gb = bmesh.new()

if WHICH == 'tram':
    # streamlined capsule cabin hung from a carriage on the track ropes (Marquam Hill)
    L, W, H = 11.0, 5.6, 4.2
    NR, NS = 24, 28
    rings = []
    for i in range(NR + 1):
        t = i / NR; x = -L / 2 + L * t
        s = math.sin(math.pi * t) ** 0.35
        ring = []
        for k in range(NS):
            a = 2 * math.pi * k / NS
            c, sn = math.cos(a), math.sin(a)
            y = W / 2 * s * math.copysign(abs(c) ** 0.6, c)
            z = H / 2 + H / 2 * s * math.copysign(abs(sn) ** 0.6, sn)
            ring.append(bm.verts.new((x, y, z)))
        rings.append(ring)
    for i in range(NR):
        for k in range(NS):
            j = (k + 1) % NS
            f = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]))
            cz = f.calc_center_median().z; cx = f.calc_center_median().x
            if 1.9 < cz < 3.3 and abs(cx) < L * 0.46:
                f.material_index = MI['glass'] if (cx + L) % 1.4 > 0.18 else MI['paint']
            elif 1.55 < cz < 1.85: f.material_index = MI['chrome']
            elif cz < 1.55: f.material_index = MI['paint2']
            else: f.material_index = MI['paint']
    # door, skid, roof hanger arm and carriage
    box(bm, (0, -W / 2 * 0.98, 1.7), (1.4, 0.06, 2.8), MI['paint2'])
    box(bm, (0, 0, 4.4), (3.0, 1.2, 0.5), MI['steel'])
    bar(bm, (0, 0, 4.6), (0, 0, 9.6), 0.45, MI['steel'])
    bar(bm, (-1.5, 0, 4.6), (0, 0, 8.0), 0.2, MI['steel']); bar(bm, (1.5, 0, 4.6), (0, 0, 8.0), 0.2, MI['steel'])
    box(bm, (0, 0, 10.2), (5.5, 1.4, 1.2), MI['paint2'])
    for sx in (-1.8, -0.6, 0.6, 1.8):
        for sy in (-0.45, 0.45):
            cyl(bm, (sx, sy, 11.0), 0.42, 0.18, 16, MI['chrome'], Matrix.Rotation(math.radians(90), 4, 'X'))
    # track ropes (render only)
    for sy in (-0.45, 0.45):
        bar(gb, (-60, sy, 11.4 - 8), (60, sy, 11.4 + 8), 0.06, MI['steel'])
    box(gb, (0, 0, -40), (400, 400, 1), MI['ground'])
    cams = {'side': camera((14, -16, 5), (0, 0, 5.2), 35), 'front': camera((-15, -6, 3), (0, 0, 4), 35)}
    tilt = Matrix.Rotation(math.radians(4), 4, 'Y')
elif WHICH == 'arena':
    # Rose Garden: round drum of metal panels, dark glass band, shallow truss roof, entrance portal, quake-damaged corner
    R, Hh = 20.0, 18.0
    NS = 64
    gap = range(48, 54)        # collapsed panels on the NE side
    for k in range(NS):
        a0, a1 = 2 * math.pi * k / NS, 2 * math.pi * (k + 1) / NS
        p0 = Vector((R * math.cos(a0), R * math.sin(a0), 0)); p1 = Vector((R * math.cos(a1), R * math.sin(a1), 0))
        top = Hh if k not in gap else Hh * random.uniform(0.35, 0.6)
        for z0, z1, mat in ((0, 1.2, MI['concrete']), (1.2, 7.5, MI['panel']), (7.5, 10.5, MI['glass']), (10.5, top, MI['panel'])):
            if z0 >= top: continue
            z1 = min(z1, top)
            v = [bm.verts.new(p0 + Vector((0, 0, z0))), bm.verts.new(p1 + Vector((0, 0, z0))),
                 bm.verts.new(p1 + Vector((0, 0, z1))), bm.verts.new(p0 + Vector((0, 0, z1)))]
            bm.faces.new(v).material_index = mat
        bar(bm, p0, p0 + Vector((0, 0, top + 0.3)), 0.3, MI['darkpanel'])
    # roof: shallow dome of trusses + panels, broken over the gap
    for k in range(0, NS, 2):
        a = 2 * math.pi * k / NS
        if k in gap: continue
        prev = None
        for i in range(9):
            r = R * (1 - i / 8)
            p = Vector((r * math.cos(a), r * math.sin(a), Hh + 5.5 * math.sin(math.pi / 2 * i / 8)))
            if prev: bar(bm, prev, p, 0.35, MI['steel'])
            prev = p
    for i in range(1, 8):
        r = R * (1 - i / 8); z = Hh + 5.5 * math.sin(math.pi / 2 * i / 8)
        for k in range(NS):
            if k in gap and i < 5: continue
            a0, a1 = 2 * math.pi * k / NS, 2 * math.pi * (k + 1) / NS
            r2 = R * (1 - (i - 1) / 8); z2 = Hh + 5.5 * math.sin(math.pi / 2 * (i - 1) / 8)
            v = [bm.verts.new((r2 * math.cos(a0), r2 * math.sin(a0), z2)), bm.verts.new((r2 * math.cos(a1), r2 * math.sin(a1), z2)),
                 bm.verts.new((r * math.cos(a1), r * math.sin(a1), z)), bm.verts.new((r * math.cos(a0), r * math.sin(a0), z))]
            bm.faces.new(v).material_index = MI['panel']
    # south entrance portal and plank barricades (Bridgeburner HQ)
    box(bm, (0, -R - 2.0, 4.0), (12, 4.0, 8.0), MI['darkpanel'])
    box(bm, (0, -R - 4.05, 3.0), (8, 0.1, 5.5), MI['glass'])
    box(bm, (0, -R - 4.0, 8.6), (14, 5.0, 0.4), MI['concrete'])
    for k in range(14):
        a = math.radians(200 + k * 10)
        box(bm, (26 * math.cos(a), 26 * math.sin(a), 1.4), (4.2, 0.25, 2.8), MI['plank'], Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
    # rubble pile at the collapse
    for k in range(20):
        a = 2 * math.pi * random.uniform(48, 54) / NS
        r = R + random.uniform(-3, 3)
        s = random.uniform(0.8, 2.4)
        box(bm, (r * math.cos(a), r * math.sin(a), s * 0.3), (s, s * 0.8, s * 0.6), MI['panel'],
            Matrix.Rotation(random.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(random.uniform(-0.6, 0.6), 4, 'X'))
    box(gb, (0, 0, -0.05), (300, 300, 0.1), MI['ground'])
    cams = {'south': camera((30, -60, 14), (0, 0, 10), 32), 'damage': camera((45, 40, 22), (6, 10, 10), 32)}
    tilt = None
else:
    # PDX hangar: barrel-roof hangar with ribbed cladding, big sliding doors half open, truss interior
    L, W, Hw = 26.0, 21.7, 9.0
    RR = W / 2
    NS = 18
    for i in range(14):
        x = -L / 2 + L * i / 13
        prev = None
        for k in range(NS + 1):
            a = math.pi * k / NS
            p = Vector((x, -RR * math.cos(a), Hw + 7.0 * math.sin(a)))
            if prev: bar(bm, prev, p, 0.3, MI['steel'])
            prev = p
        bar(bm, (x, -RR, 0), (x, -RR, Hw), 0.35, MI['steel']); bar(bm, (x, RR, 0), (x, RR, Hw), 0.35, MI['steel'])
    # cladding: roof + side walls; a few panels torn away
    for k in range(NS):
        a0, a1 = math.pi * k / NS, math.pi * (k + 1) / NS
        for i in range(6):
            x0 = -L / 2 + L * i / 6; x1 = -L / 2 + L * (i + 1) / 6
            if random.random() < 0.08: continue
            v = [bm.verts.new((x0, -RR * math.cos(a0), Hw + 7 * math.sin(a0))), bm.verts.new((x1, -RR * math.cos(a0), Hw + 7 * math.sin(a0))),
                 bm.verts.new((x1, -RR * math.cos(a1), Hw + 7 * math.sin(a1))), bm.verts.new((x0, -RR * math.cos(a1), Hw + 7 * math.sin(a1)))]
            bm.faces.new(v).material_index = MI['rib']
    for sy in (-1, 1):
        box(bm, (0, sy * (RR + 0.1), Hw / 2), (L, 0.15, Hw), MI['rib'])
    # back gable wall
    v = [bm.verts.new((-L / 2, -RR * math.cos(math.pi * k / NS), Hw + 7 * math.sin(math.pi * k / NS))) for k in range(NS + 1)]
    v += [bm.verts.new((-L / 2, RR, 0)), bm.verts.new((-L / 2, -RR, 0))]
    bm.faces.new(v).material_index = MI['rib']
    # front gable above the doors
    v = [bm.verts.new((L / 2, -RR * math.cos(math.pi * k / NS), Hw + 7 * math.sin(math.pi * k / NS))) for k in range(NS + 1)]
    bm.faces.new(list(reversed(v))).material_index = MI['rib']
    # front: sliding doors (one open), header, lettering band
    box(bm, (L / 2, -RR * 0.5, Hw / 2), (0.3, RR * 0.98, Hw), MI['rib'])
    box(bm, (L / 2 + 0.4, RR * 0.85, Hw / 2), (0.3, RR * 0.6, Hw), MI['rib'])   # slid aside
    box(bm, (L / 2, 0, Hw + 0.6), (0.4, W, 1.2), MI['paint2'])
    for sy in (-1, 1):
        box(bm, (L / 2, sy * (RR - 0.3), Hw / 2), (0.6, 0.6, Hw), MI['steel'])
    box(bm, (-L / 2 + 0.5, 0, 0.02), (L - 1, W - 1, 0.04), MI['concrete'])
    box(bm, (0, 0, Hw * 0.4), (L * 0.95, 0.15, 0.1), MI['dark'])
    box(gb, (0, 0, -0.05), (300, 300, 0.1), MI['ground'])
    cams = {'front': camera((50, -32, 8), (0, 0, 7), 32), 'inside': camera((14, 6, 2.0), (-10, -3, 7), 24)}
    tilt = None

ob = new_obj(WHICH, bm, ML)
if tilt is not None:
    ob.matrix_world = tilt
new_obj('Ground_RENDERONLY', gb, ML)
print('TRIS', tri_count([ob]))
setup_render((1600, 900), 40)
world_sky(0.33, sun_elev=30, sun_rot=210)
sun(30, 210, energy=3.0)
for k in cams:
    render(cams[k], f'{OUT}/{WHICH}_{k}.png')
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_{WHICH}_v2.blend')
