"""Retro-futurist MAX light-rail car (two sections, articulated) and catenary pole. Real scale (cars are not scaled down)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/max'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(9)
reset()

M = dict(
    lower=node_mat('PaintTeal', (0.10, 0.30, 0.33), rough=0.45, metal=0.2, noise_scale=0.8, dirt=0.45, rust=0.0, stretch=0.3),
    cream=node_mat('PaintCream', (0.78, 0.72, 0.58), rough=0.45, metal=0.1, noise_scale=0.8, dirt=0.45, rust=0.0, stretch=0.3),
    stripe=node_mat('Chrome', (0.75, 0.75, 0.75), rough=0.15, metal=1.0, noise_scale=2, dirt=0.3, rust=0.05),
    glass=node_mat('GlassDark', (0.06, 0.08, 0.08), rough=0.05, metal=0.0, noise_scale=1.5, dirt=0.4, bump=0),
    roof=node_mat('RoofGrey', (0.35, 0.35, 0.34), rough=0.7, metal=0.4, noise_scale=0.8, dirt=0.5, rust=0.15),
    steel=node_mat('SteelRust', (0.12, 0.12, 0.12), rough=0.55, metal=0.8, noise_scale=1.5, dirt=0.4, rust=0.25),
    rubber=node_mat('Bellows', (0.05, 0.05, 0.05), rough=0.9, noise_scale=2, dirt=0.3),
    light=node_mat('Headlamp', (0.9, 0.85, 0.7), rough=0.1, emit=(1, 0.9, 0.7), emit_strength=0.0, bump=0),
    insul=node_mat('Insulator', (0.45, 0.25, 0.15), rough=0.3, noise_scale=3, dirt=0.3),
    concrete=node_mat('Concrete', (0.42, 0.40, 0.37), rough=0.9, noise_scale=0.5, dirt=0.6),
    asphalt=node_mat('Asphalt', (0.12, 0.12, 0.12), rough=0.95, noise_scale=0.2, dirt=0.5),
    railm=node_mat('Rail', (0.25, 0.22, 0.20), rough=0.4, metal=0.9, noise_scale=3, rust=0.6),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

A, B, ZC, NEXP = 1.32, 1.45, 2.40, 4.0
NP = 36
def section(sx, sz):
    pts = []
    for k in range(NP):
        t = 2 * math.pi * k / NP
        c, s = math.cos(t), math.sin(t)
        y = A * sx * math.copysign(abs(c) ** (2 / NEXP), c)
        z = ZC + B * sz * math.copysign(abs(s) ** (2 / NEXP), s)
        pts.append((y, z))
    return pts

DOORS = []
def face_mat(cx, cz, x_local, nose):
    for (d0, d1) in DOORS:
        if d0 <= cx <= d1 and 1.0 < cz < 3.1:
            if 2.15 < cz < 2.95 and not (d0 + (d1 - d0) / 2 - 0.05 <= cx <= d0 + (d1 - d0) / 2 + 0.05):
                return MI['glass']
            return MI['stripe'] if abs(cx - (d0 + d1) / 2) < 0.05 else MI['lower']
    if cz < 1.55: return MI['lower']
    if cz < 1.72: return MI['stripe']
    if cz < 2.05: return MI['cream']
    if cz < 3.05:
        if nose: return MI['glass']
        return MI['cream'] if (x_local % 1.6) < 0.3 else MI['glass']
    return MI['roof'] if cz > 3.55 else MI['cream']

def car_section(bm, x0, L, nose_front, nose_back, broken=0.0):
    NL = 2.6
    doors = [(x0 + L * f - 0.7, x0 + L * f + 0.7) for f in (0.3, 0.7)]
    DOORS.extend(doors)
    br = {x0, x0 + L}
    xx = x0
    while xx < x0 + L:
        br.add(round(xx, 4)); br.add(round(xx + 0.3, 4)); xx += 1.6
    for d0, d1 in doors:
        br.update((d0, d1, (d0 + d1) / 2 - 0.05, (d0 + d1) / 2 + 0.05))
    for i in range(14):
        br.add(x0 + NL * i / 13); br.add(x0 + L - NL * i / 13)
    xs = sorted(x for x in br if x0 <= x <= x0 + L)
    xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 0.02]
    rings = []
    for x in xs:
        u_f = max(0.0, (x - (x0 + L - NL)) / NL) if nose_front else 0.0
        u_b = max(0.0, ((x0 + NL) - x) / NL) if nose_back else 0.0
        u = max(u_f, u_b)
        s = (1 - u ** 3) ** (1 / 3) if u < 1 else 0.0
        s = max(s, 0.18)
        sx, sz = 0.55 + 0.45 * s, 0.75 + 0.25 * s
        pts = section(sx, sz)
        # rake the windscreen: pull upper points back near the nose tip
        ring = []
        for (y, z) in pts:
            dx = 0.0
            if u > 0:
                rake = u * u * 1.2 * max(0.0, (z - 2.0)) / 1.8
                dx = -rake if u_f > 0 else rake
            ring.append(bm.verts.new((x + dx, y, z - (1 - sz) * 1.0)))
        rings.append((ring, u > 0))
    for i in range(len(rings) - 1):
        a, na = rings[i]; b, nb = rings[i + 1]
        for k in range(NP):
            j = (k + 1) % NP
            f = bm.faces.new((a[k], b[k], b[j], a[j]))
            c = f.calc_center_median()
            mat = face_mat(c.x, c.z, c.x - x0, na or nb)
            if mat == MI['glass'] and random.random() < broken:
                mat = MI['rubber']   # empty window frame reads as a dark hole
            f.material_index = mat
    for ring, _ in (rings[0], rings[-1]):
        f = bm.faces.new(ring if ring is rings[-1][0] else list(reversed(ring)))
        f.material_index = MI['cream']
    # doors (two per side), skirts, bogies
    for dx in (L * 0.3, L * 0.7):
        pass
    for bx in (x0 + 2.8, x0 + L - 2.8):
        box(bm, (bx, 0, 0.62), (2.4, 1.7, 0.35), MI['steel'])
        for wx in (-0.85, 0.85):
            for sy in (-1, 1):
                cyl(bm, (bx + wx, sy * 0.72, 0.34), 0.33, 0.12, 14, MI['steel'], Matrix.Rotation(math.radians(90), 4, 'X'))
        for sy in (-1, 1):   # side skirt hiding the bogie
            box(bm, (bx, sy * 1.05, 0.78), (3.0, 0.05, 0.4), MI['lower'])
    # headlamps on the nose
    for (xe, sg, on) in ((x0 + L, 1, nose_front), (x0, -1, nose_back)):
        if not on: continue
        # retro chrome grille bars and a destination board
        for k in range(5):
            z = 1.05 + k * 0.1
            box(bm, (xe - sg * 0.2, 0, z), (0.04, 1.0 - k * 0.05, 0.04), MI['stripe'])
        box(bm, (xe - sg * 0.95, 0, 3.32), (0.06, 1.3, 0.32), MI['glass'])
    if nose_front:
        for sy in (-0.7, 0.7):
            cyl(bm, (x0 + L - 0.12, sy, 1.45), 0.13, 0.08, 12, MI['light'], Matrix.Rotation(math.radians(90), 4, 'Y'))
    if nose_back:
        for sy in (-0.7, 0.7):
            cyl(bm, (x0 + 0.12, sy, 1.45), 0.13, 0.08, 12, MI['light'], Matrix.Rotation(math.radians(90), 4, 'Y'))
    # roof equipment pods
    box(bm, (x0 + L * 0.5, 0, 3.95), (3.2, 1.4, 0.35), MI['roof'])

def pantograph(bm, x, z):
    box(bm, (x, 0, z + 0.1), (1.4, 1.2, 0.2), MI['steel'])
    for sy in (-0.45, 0.45):
        bar(bm, (x - 0.6, sy, z + 0.2), (x + 0.2, sy * 0.3, z + 1.0), 0.05, MI['steel'])
        bar(bm, (x + 0.2, sy * 0.3, z + 1.0), (x - 0.3, sy * 0.3, z + 1.7), 0.05, MI['steel'])
    bar(bm, (x - 0.3, -0.85, z + 1.72), (x - 0.3, 0.85, z + 1.72), 0.06, MI['stripe'])
    for sy in (-0.5, 0.5):
        cyl(bm, (x + 0.5, sy, z + 0.3), 0.08, 0.3, 8, MI['insul'])

def build_car(name, broken=0.0):
    bm = bmesh.new()
    L = 13.2
    car_section(bm, -L - 0.35, L, False, True, broken)
    car_section(bm, 0.35, L, True, False, broken)
    # articulation bellows
    for k in range(6):
        x = -0.35 + 0.7 * k / 5
        box(bm, (x, 0, 2.4), (0.08, 2.3, 2.8), MI['rubber'])
    box(bm, (0, 0, 0.62), (2.0, 1.8, 0.45), MI['steel'])
    pantograph(bm, -4.0, 4.1)
    return new_obj(name, bm, ML)

intact = build_car('MAXCar_Intact', 0.15)

def build_pole(name, x, y, side=1):
    bm = bmesh.new()
    box(bm, (x, y, 0.15), (0.9, 0.9, 0.3), MI['concrete'])
    box(bm, (x, y, 3.9), (0.28, 0.28, 7.5), MI['steel'])
    box(bm, (x, y, 7.75), (0.36, 0.36, 0.2), MI['steel'])
    # cantilever arm and stay
    bar(bm, (x, y, 6.9), (x, y - side * 3.6, 6.9), 0.12, MI['steel'])
    bar(bm, (x, y, 7.6), (x, y - side * 3.2, 6.95), 0.07, MI['steel'])
    cyl(bm, (x, y - side * 0.4, 6.9), 0.12, 0.35, 10, MI['insul'], Matrix.Rotation(math.radians(90), 4, 'X'))
    bar(bm, (x, y - side * 2.4, 6.9), (x, y - side * 2.4, 6.15), 0.04, MI['steel'])
    # retro finial and a dead lamp
    cyl(bm, (x, y, 8.05), 0.12, 0.4, 10, MI['stripe'])
    box(bm, (x, y - side * 0.5, 6.2), (0.5, 0.8, 0.25), MI['steel'])
    return new_obj(name, bm, ML)
pole = build_pole('MAXCatenaryPole', 0, 0)

print('TRIS car', tri_count([intact]), 'pole', tri_count([pole]))

# ---------- render scenes ----------
# street + rails + more poles + wire (render only)
bm = bmesh.new()
box(bm, (0, 0, -0.1), (200, 40, 0.2), MI['asphalt'])
for y in (-0.72, 0.72):
    box(bm, (0, y, 0.04), (200, 0.1, 0.1), MI['railm'])
for x in range(-90, 91, 30):
    pass
street = new_obj('Street_RENDERONLY', bm, ML)
pole.location = (6, 3.0, 0)
others = []
for x in (-24, 36):
    others.append(build_pole('PoleR', x, 3.0))
cu = bpy.data.curves.new('Wire', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.012
sp = cu.splines.new('POLY'); sp.points.add(1)
sp.points[0].co = (-60, 0.6, 6.15, 1); sp.points[1].co = (60, 0.6, 6.15, 1)
wire = bpy.data.objects.new('Wire', cu); bpy.context.scene.collection.objects.link(wire); cu.materials.append(M['steel'])

# derailed, broken copy beside it
derailed = build_car('MAXCar_Derailed', 0.7)
derailed.location = (8, -10.0, 0.9)
derailed.rotation_euler = (math.radians(-24), math.radians(5), math.radians(28))

setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 48)
world_sky(0.35, sun_elev=30, sun_rot=215)
sun(30, 215, energy=3.2)
cams = {
    'three_quarter': camera((30, -17, 3.5), (0, 0, 2.0), 32),
    'nose': camera((19, 3.5, 1.7), (12, 0, 2.2), 28),
    'derailed': camera((30, -30, 8), (6, -9, 1.5), 30),
}
for k in (['three_quarter'] if QUICK else cams):
    render(cams[k], f'{OUT}/max_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_MAXCar_v1.blend')
