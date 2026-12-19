"""Voodoo Rad Doughnuts: Old Town corner doughnut shop, Fallout style.
Two-storey brick corner block with pink-painted shopfront, broken display glass, torn awning,
projecting neon blade sign (original stitched-doll mascot holding a doughnut), roof sign, interior
counter, and the lead-lined pink bakery box clutter prop.  Args: -- OUT day|night"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/voodoo'
MODE = args[1] if len(args) > 1 else 'day'
NIGHT = MODE == 'night'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(7)
reset()

def font(*names):
    for n in names:
        for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/liberation', 'C:/Windows/Fonts',
                  os.path.dirname(os.path.abspath(__file__))):
            p = os.path.join(d, n)
            if os.path.exists(p): return bpy.data.fonts.load(p)
F_BOLD = font('DejaVuSans-Bold.ttf', 'arialbd.ttf')
F_SCRIPT = font('Yellowtail-Regular.ttf') or F_BOLD

def neon(name, col, lit, k=22):
    return node_mat(name, tuple(c * 0.55 + 0.25 for c in col), rough=0.15, noise_scale=8, dirt=0.25, bump=0,
                    emit=col, emit_strength=(k if lit else 0.0))
M = dict(
    brick=node_mat('PurplePaintBrick', (0.24, 0.10, 0.36), rough=0.85, noise_scale=14, dirt=0.5, bump=0.4),
    pink=node_mat('PinkPaint', (0.85, 0.22, 0.50), rough=0.7, noise_scale=5, dirt=0.55, bump=0.2),
    trim=node_mat('Trim', (0.13, 0.04, 0.20), rough=0.6, metal=0.3, dirt=0.4),
    glass=node_mat('Glass', (0.25, 0.30, 0.30), rough=0.05, metal=0.0, dirt=0.3, transmission=0.8),
    dark=node_mat('Interior', (0.03, 0.025, 0.025), rough=0.9, dirt=0.1),
    wood=node_mat('Plywood', (0.40, 0.30, 0.18), rough=0.85, noise_scale=10, dirt=0.5),
    awning=node_mat('Awning', (0.30, 0.08, 0.45), rough=0.8, noise_scale=4, dirt=0.6),
    steel=node_mat('Steel', (0.16, 0.16, 0.16), rough=0.5, metal=0.9, noise_scale=1.5, dirt=0.45, rust=0.08),
    cabinet=node_mat('SignCab', (0.12, 0.04, 0.18), rough=0.6, metal=0.5, dirt=0.4),
    concrete=node_mat('Sidewalk', (0.30, 0.29, 0.27), rough=0.95, noise_scale=3, dirt=0.4),
    asphalt=node_mat('Asphalt', (0.07, 0.07, 0.07), rough=0.95, noise_scale=3, dirt=0.3),
    box=node_mat('PinkBox', (0.85, 0.40, 0.55), rough=0.75, noise_scale=6, dirt=0.45),
    lead=node_mat('LeadLining', (0.14, 0.145, 0.15), rough=0.4, metal=0.9, dirt=0.3),
    pinkN=neon('NeonPink', (1.0, 0.15, 0.55), NIGHT), cyanN=neon('NeonPurple', (0.55, 0.15, 1.0), NIGHT),
    yelN=neon('NeonYellow', (1.0, 0.75, 0.15), NIGHT), deadN=neon('NeonDead', (1.0, 0.15, 0.55), False),
    greenN=neon('NeonRadGreen', (0.35, 1.0, 0.2), True, k=6 if NIGHT else 2.5),
    bulb=neon('Bulb', (1.0, 0.8, 0.5), NIGHT, k=40), bulbDead=neon('BulbDead', (1.0, 0.8, 0.5), False),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

# ---------------- building: corner at origin, facades along -Y (front, x 0..W) and -X (side, y 0..D)
W, D, H1, H2 = 14.0, 11.0, 4.6, 8.6
bm = bmesh.new()
T = 0.3
box(bm, (W / 2, D / 2, (H1 + H2) / 2 + 0.2), (W, D, H2 - H1 - 0.4), MI['brick'])   # upper floor massing
box(bm, (W / 2, (5.0 + D) / 2, H1 / 2 + 0.2), (W, D - 5.0, H1 + 0.4), MI['brick'])    # back half of ground floor
box(bm, (W - 0.15, 2.5, H1 / 2 + 0.2), (0.3, 5.0, H1 + 0.4), MI['brick'])            # party wall
box(bm, (W / 2, 2.6, 0.02), (W - 0.4, 4.9, 0.04), MI['wood'])                        # shop floor
box(bm, (W / 2, 2.6, H1 + 0.15), (W, 5.2, 0.3), MI['dark'])                          # ceiling slab
box(bm, (W / 2, 4.95, H1 / 2), (W - 0.4, 0.06, H1), MI['pink'])                       # back wall interior
box(bm, (W / 2, D / 2, H2 + 0.35), (W + 0.3, D + 0.3, 0.7), MI['trim'])  # cornice
ZL = 3.84
for (x0, x1) in ((0, 0.6), (13.4, W)):                                         # front piers
    box(bm, ((x0 + x1) / 2, 0.03, ZL / 2), (x1 - x0, 0.3, ZL), MI['pink'])
box(bm, (W / 2, 0.03, (ZL + H1 + 0.4) / 2), (W, 0.3, H1 + 0.4 - ZL), MI['pink'])    # front fascia
for (y0, y1) in ((0, 1.0), (4.6, D)):                                          # side piers
    box(bm, (0.03, (y0 + y1) / 2, ZL / 2), (0.3, y1 - y0, ZL), MI['pink'])
box(bm, (0.03, D / 2, (ZL + H1 + 0.4) / 2), (0.3, D, H1 + 0.4 - ZL), MI['pink'])
box(bm, (W / 2, -0.15, H1 + 0.25), (W + 0.1, 0.25, 0.25), MI['trim'])    # belt course
box(bm, (-0.15, D / 2, H1 + 0.25), (0.25, D + 0.1, 0.25), MI['trim'])
# upper windows (dark recesses + sills), a few boarded
for i in range(5):
    x = 1.6 + i * 2.7
    box(bm, (x, -0.02, 6.6), (1.3, 0.1, 2.0), MI['wood'] if i in (1, 4) else MI['dark'])
    box(bm, (x, -0.18, 5.55), (1.5, 0.25, 0.12), MI['trim'])
for j in range(4):
    y = 1.6 + j * 2.6
    box(bm, (-0.02, y, 6.6), (0.1, 1.3, 2.0), MI['wood'] if j == 2 else MI['dark'])
    box(bm, (-0.18, y, 5.55), (0.25, 1.5, 0.12), MI['trim'])
# shopfront: display bays, interior void behind
for (x0, x1) in ((0.6, 4.4), (6.4, 13.4)):
    box(bm, ((x0 + x1) / 2, -0.12, 0.35), (x1 - x0, 0.2, 0.7), MI['trim'])      # bulkhead
    box(bm, ((x0 + x1) / 2, -0.12, 3.75), (x1 - x0, 0.2, 0.18), MI['trim'])     # head
    n = int((x1 - x0) / 1.5)
    for k in range(n + 1):
        box(bm, (x0 + k * (x1 - x0) / n, -0.12, 2.05), (0.1, 0.2, 3.3), MI['trim'])
# door at x 4.4-6.4 boarded half
box(bm, (5.0, -0.16, 1.6), (0.9, 0.06, 2.6), MI['wood'], rot=Matrix.Rotation(0.06, 4, 'Y'))
# side display window
box(bm, (-0.12, 2.8, 0.35), (0.2, 3.6, 0.7), MI['trim'])
box(bm, (-0.12, 2.8, 3.75), (0.2, 3.6, 0.18), MI['trim'])
for k in range(4):
    box(bm, (-0.12, 1.0 + k * 3.6 / 3, 2.05), (0.2, 0.1, 3.3), MI['trim'])
# rubble and sidewalk
box(bm, (W / 2 - 3, -3, -0.08), (W + 12, 6, 0.16), MI['concrete'])
box(bm, (-3, D / 2 + 3, -0.08), (6, D + 6, 0.16), MI['concrete'])
box(bm, (W / 2 - 20, D / 2 - 20, -0.2), (W + 80, D + 80, 0.2), MI['asphalt'])
for _ in range(26):
    x, y = random.uniform(-2.5, W), random.uniform(-2.8, -0.4)
    if random.random() < 0.4: x, y = random.uniform(-2.8, -0.4), random.uniform(0, D)
    s = random.uniform(0.15, 0.5)
    box(bm, (x, y, s / 3), (s, s * 0.8, s * 0.6), random.choice([MI['brick'], MI['concrete'], MI['wood']]),
        rot=Matrix.Rotation(random.uniform(0, 3), 4, 'Z'))
bld = new_obj('VoodooShop', bm, ML)

# glass shards left in frames
bm = bmesh.new()
def shard(p, w, h, ry=0.0, axis='Y'):
    v = [Vector((-w / 2, 0, 0)), Vector((w / 2, 0, 0)), Vector((random.uniform(-w / 3, w / 3), 0, h))]
    R = Matrix.Rotation(ry, 4, 'Y')
    if axis == 'X': R = Matrix.Rotation(math.pi / 2, 4, 'Z') @ R
    vs = [bm.verts.new(Vector(p) + R @ q) for q in v]
    bm.faces.new(vs).material_index = MI['glass']
for x in [0.6 + k * 0.76 for k in range(5)] + [6.4 + k * 1.4 for k in range(5)]:
    if random.random() < 0.7: shard((x + 0.35, -0.1, 0.72), random.uniform(0.3, 0.8), random.uniform(0.3, 1.1), random.uniform(-0.3, 0.3))
    if random.random() < 0.6: shard((x + 0.4, -0.1, 3.66), random.uniform(0.3, 0.7), -random.uniform(0.3, 0.9), random.uniform(-0.3, 0.3))
box(bm, (10.2, -0.1, 2.05), (2.8, 0.03, 2.9), MI['glass'])  # one intact pane
for k in range(18):
    s = random.uniform(0.08, 0.25)
    box(bm, (random.uniform(0.6, 13.4), random.uniform(-1.6, -0.3), 0.01), (s, s * 0.6, 0.01), MI['glass'],
        rot=Matrix.Rotation(random.uniform(0, 3), 4, 'Z'))
new_obj('Glass', bm, ML)

# torn awning: frame + ragged strips
bm = bmesh.new()
for x in (0.5, 4.5, 9.0, 13.5):
    bar(bm, (x, -0.1, 4.0), (x, -1.9, 3.3), 0.05, MI['steel'])
bar(bm, (0.5, -1.9, 3.3), (13.5, -1.9, 3.3), 0.05, MI['steel'])
for k in range(28):
    x = 0.5 + k * 0.5
    if 6 < k < 12: continue                      # hole
    L = 1.9 if random.random() < 0.6 else random.uniform(0.7, 1.5)
    sag = random.uniform(0, 0.15)
    a, b = Vector((x, -0.1, 4.0)), Vector((x, -L, 4.0 - 0.7 * L / 1.9 - sag))
    vs = [bm.verts.new(a), bm.verts.new(a + Vector((0.48, 0, 0))), bm.verts.new(b + Vector((0.48, 0, 0))), bm.verts.new(b)]
    bm.faces.new(vs).material_index = MI['awning']
for k in range(3):   # dangling strips in the hole
    x = 3.6 + k * 0.6
    vs = [bm.verts.new(Vector(p)) for p in ((x, -0.1, 4.0), (x + 0.45, -0.1, 4.0), (x + 0.35, -0.5, 2.6 + k * 0.3), (x + 0.05, -0.4, 2.7 + k * 0.3))]
    bm.faces.new(vs).material_index = MI['awning']
aw = new_obj('Awning', bm, ML)
for p in aw.data.polygons: p.use_smooth = False

# ---------------- blade sign at the corner, projecting diagonally
sign_objs = []
C = Vector((1.6, -0.2, 0)); diag = Vector((-1, -1, 0)).normalized()
SR = Matrix.Rotation(math.radians(-45), 4, 'Z')     # local X -> out from corner along diag
def SP(u, z, n=0.0):  # u along the sign (out from wall), z height, n normal offset
    out = Vector((0, -1, 0)); nrm = Vector((-1, 0, 0))
    return C + out * u + nrm * n + Vector((0, 0, z))
bm = bmesh.new()
# cabinet: tall rounded panel 2.8 wide (u 0.6..3.4), z 5..11.5
SH0, SH1 = 4.9, 11.8
for (a, b) in ((0.4, SH0 + 0.5), (0.4, SH1 - 0.5)):
    bar(bm, SP(0, b), SP(1.0, b), 0.08, MI['steel'])
u0, u1 = 0.9, 3.9
box(bm, (SP((u0 + u1) / 2, (SH0 + SH1) / 2)), (u1 - u0, 0.35, SH1 - SH0), MI['cabinet'],
    rot=Matrix.Rotation(math.radians(90), 4, 'Z'))
# bulbs around the cabinet edge (both faces)
bulbs, dead = [], []
per = []
for k in range(14): per.append((u0 + (u1 - u0) * k / 13, SH1))
for k in range(1, 26): per.append((u1, SH1 - (SH1 - SH0) * k / 26))
for k in range(14): per.append((u1 - (u1 - u0) * k / 13, SH0))
for k in range(1, 26): per.append((u0, SH0 + (SH1 - SH0) * k / 26))
for i, (u, z) in enumerate(per):
    for s in (-1, 1):
        m = MI['bulbDead'] if (i * 7 + (s > 0)) % 9 == 0 else MI['bulb']
        cyl(bm, SP(u, z, s * 0.2), 0.06, 0.08, 6, m)
sign_cab = new_obj('BladeSign', bm, ML); sign_objs.append(sign_cab)

# neon mascot: stitched doll silhouette, both faces (tube = curve bevel)
def tube(name, pts, mat, r=0.04, closed=False):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (q[0], q[1], q[2], 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat); return ob
def circle(cu_, cz, r, n=24, a0=0, a1=2 * math.pi):
    return [(cu_ + r * math.cos(a0 + (a1 - a0) * t / n), cz + r * math.sin(a0 + (a1 - a0) * t / n)) for t in range(n + 1)]
def place(pts2, s):
    return [tuple(SP(u, z, s * 0.22)) for (u, z) in pts2]
mu = (u0 + u1) / 2
for s in (-1, 1):
    tube('DollHead', place(circle(mu, 10.25, 0.62, 28), s), M['pinkN'], closed=True)
    # X eyes
    for ex in (-0.24, 0.24):
        tube('EyeA', place([(mu + ex - 0.1, 10.4), (mu + ex + 0.1, 10.2)], s), M['cyanN'], 0.03)
        tube('EyeB', place([(mu + ex - 0.1, 10.2), (mu + ex + 0.1, 10.4)], s), M['cyanN'], 0.03)
    tube('Mouth', place([(mu - 0.28, 9.95)] + [(mu - 0.28 + 0.56 * t / 6, 9.95 - 0.04 * (t % 2)) for t in range(7)], s), M['cyanN'], 0.025)
    body = [(mu - 0.35, 9.6), (mu - 1.05, 9.35), (mu - 1.1, 9.1), (mu - 0.4, 9.15), (mu - 0.45, 8.1), (mu - 0.75, 7.0),
            (mu - 0.35, 6.95), (mu, 7.9), (mu + 0.35, 6.95), (mu + 0.75, 7.0), (mu + 0.45, 8.1), (mu + 0.4, 9.15),
            (mu + 1.1, 9.1), (mu + 1.05, 9.35), (mu + 0.35, 9.6)]
    tube('DollBody', place(body, s), M['pinkN'], closed=False)
    tube('Stitch', place([(mu, 9.55), (mu, 8.0)], s), M['yelN'], 0.025)
    for k in range(5):
        z = 9.4 - k * 0.32
        tube('St', place([(mu - 0.09, z), (mu + 0.09, z)], s), M['yelN'], 0.022)
    # pins
    tube('Pin1', place([(mu - 0.9, 10.85), (mu - 0.35, 10.45)], s), M['cyanN'], 0.02)
    tube('Pin2', place([(mu + 0.15, 8.9), (mu + 0.95, 8.35)], s), M['cyanN'], 0.02)
    # doughnut held in right hand
    tube('Donut', place(circle(mu + 1.05, 9.95 - 0.7, 0.42, 22), s), M['yelN'], closed=True)
    tube('DonutHole', place(circle(mu + 1.05, 9.25, 0.13, 12), s), M['yelN'], 0.03, closed=True)
    for k in range(6):
        a = k * 1.05 + 0.3
        p = (mu + 1.05 + 0.28 * math.cos(a), 9.25 + 0.28 * math.sin(a))
        tube('Spr', place([p, (p[0] + 0.05, p[1] + 0.06)], s), M['greenN'], 0.025)

# vertical VOODOO letters + RAD DOUGHNUTS + slogan
def text(body, fnt, loc, rot, mat, size=1.0, extrude=0.0, bevel=0.0, fill='BOTH', align='CENTER'):
    cu = bpy.data.curves.new(body, 'FONT'); cu.body = body; cu.font = fnt; cu.size = size
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.fill_mode = fill; cu.align_x = align; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(body, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot; ob.data.materials.append(mat); return ob
for i, ch in enumerate('VOODOO'):          # die-cut letters, read from the street (-X) side
    u = u0 + 0.3 + i * (u1 - u0 - 0.6) / 5
    z = SH1 + 0.75 + 0.15 * math.sin(math.pi * i / 5)
    hang = (i == 3)
    mat = M['deadN'] if (hang and NIGHT) else M['pinkN']
    o = text(ch, F_BOLD, SP(u, z - (0.15 if hang else 0), 0), (math.pi / 2, 0, math.radians(-90)), mat, 0.85, extrude=0.04)
    if hang: o.rotation_euler = (math.pi / 2 + 0.3, 0, math.radians(-90))
# roof sign on front parapet
bm = bmesh.new()
for x in (2.5, 7.0, 11.5):
    bar(bm, (x, 1.0, H2 + 0.7), (x, 0.3, H2 + 2.6), 0.07, MI['steel'])
    bar(bm, (x, 1.0, H2 + 0.7), (x, 1.0, H2 + 2.6), 0.07, MI['steel'])
box(bm, (7.0, 0.4, H2 + 1.6), (11, 0.12, 1.7), MI['cabinet'])
new_obj('RoofSignFrame', bm, ML)
t = text('Voodoo Rad Doughnuts', F_SCRIPT, (7.0, 0.3, H2 + 1.75), (math.pi / 2, 0, 0), M['pinkN'], 1.15, bevel=0.035, fill='NONE')
t2 = text('GOOD THINGS COME IN LEAD-LINED BOXES', F_BOLD, (7.0, 0.3, H2 + 0.95), (math.pi / 2, 0, 0), M['cyanN'], 0.32, bevel=0.015, fill='NONE')
# painted wall ad on side (faded)
t3 = text('OPEN 24 HRS  *  RAD-FREE* GLAZE', F_BOLD, (-0.12, D / 2, H1 + 0.9), (math.pi / 2, 0, -math.pi / 2), M['box'], 0.42, extrude=0.005)

# ---------------- interior counter + glowing display + pink boxes
bm = bmesh.new()
box(bm, (W / 2 + 1, 3.0, 0.55), (8, 0.8, 1.1), MI['pink'])
box(bm, (W / 2 + 1, 3.0, 1.15), (8.2, 0.9, 0.08), MI['trim'])
box(bm, (W / 2 + 1, 2.8, 1.5), (5, 0.5, 0.6), MI['glass'])
for k in range(9):
    cyl(bm, (W / 2 - 1 + k * 0.55, 2.8, 1.3), 0.1, 0.05, 10, MI['greenN'] if k % 3 == 0 else MI['box'])
new_obj('Counter', bm, ML)

def pink_box(name, loc, rz, open_lid=False, crushed=0.0):
    bm = bmesh.new()
    L, Wd, Hh = 0.36, 0.30, 0.10
    box(bm, (0, 0, (Hh - 0.012) / 2 - crushed / 2), (L - 0.008, Wd - 0.008, Hh - 0.012 - crushed), MI['box'])
    box(bm, (0, 0, 0.004), (L - 0.02, Wd - 0.02, 0.008), MI['lead'])
    box(bm, (0, -Wd / 2 + 0.001, Hh * 0.45), (L * 0.9, 0.004, 0.012), MI['trim'])        # printed purple band
    if open_lid:   # lid folded flat behind, lining up; doughnuts sit on the lining
        box(bm, (0, Wd + 0.004, 0.006), (L, Wd, 0.012), MI['box'])
        box(bm, (0, Wd + 0.004, 0.0125), (L - 0.02, Wd - 0.02, 0.002), MI['lead'])
        box(bm, (0, 0, Hh - 0.011), (L - 0.02, Wd - 0.02, 0.002), MI['lead'])
        for k in range(3):
            for r_ in (0, 1):
                cx_, cy_ = -0.11 + k * 0.11, -0.06 + r_ * 0.12
                if (k, r_) == (2, 1): continue            # one already eaten
                cyl(bm, (cx_, cy_, Hh - 0.01 + 0.015), 0.045, 0.03, 14, MI['greenN'] if (k, r_) == (1, 0) else MI['pink'])
                cyl(bm, (cx_, cy_, Hh - 0.01 + 0.031), 0.015, 0.003, 8, MI['dark'])
    else:
        box(bm, (0, 0, Hh - 0.006 - crushed), (L, Wd, 0.012), MI['box'],
            rot=Matrix.Rotation(0.06, 4, 'Y') if crushed else None)                         # lid
        box(bm, (0, -Wd / 2 - 0.003, Hh - 0.014 - crushed), (0.06, 0.004, 0.03), MI['box'])  # tuck tab
    ob = new_obj(name, bm, ML); ob.location = loc; ob.rotation_euler = (0, 0, rz)
    if not open_lid:   # lid print: purple disc + doll head + wordmark
        lz = loc[2] + Hh - crushed + 0.001
        bm2 = bmesh.new()
        cyl(bm2, (0, 0.03, 0.001), 0.07, 0.002, 20, MI['trim']); cyl(bm2, (0, 0.03, 0.0025), 0.04, 0.002, 16, MI['pink'])
        lab = new_obj(name + '_Label', bm2, ML); lab.parent = ob; lab.location = (0, 0, Hh - crushed + 0.001)
        t = text('VOODOO RAD', F_BOLD, (0, -0.075, Hh - crushed + 0.003), (0, 0, 0), M['trim'], 0.04)
        t.parent = ob
    return ob
boxes = [pink_box('PinkBox_Open', (7.2, 3.0, 1.19), 0.3, True), pink_box('PinkBox', (8.3, 3.05, 1.19), -0.2),
         pink_box('PinkBox_Street', (3.0, -1.4, 0.0), 1.1, crushed=0.03), pink_box('PinkBox_Street2', (3.4, -1.1, 0.0), 0.2), pink_box('PinkBox_StreetOpen', (2.6, -0.95, 0.0), -0.5, True)]

# interior light when night
if NIGHT:
    L = bpy.data.lights.new('Flicker', 'POINT'); L.energy = 120; L.color = (0.5, 1.0, 0.4)
    lo = bpy.data.objects.new('Flicker', L); lo.location = (8, 3, 2.8); bpy.context.scene.collection.objects.link(lo)

print('TRIS shop', tri_count([bld]))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 48)
if NIGHT:
    world_sky(0.06, sun_elev=-4, sun_rot=215, dusk=True)
    sun(20, 300, energy=0.08, color=(0.6, 0.7, 1.0))
else:
    world_sky(0.33, sun_elev=30, sun_rot=200); sun(30, 200, energy=3.2)
cams = {'corner': camera((-14, -16, 2.0), (4, 2, 6.2), 26),
        'sign': camera((-8.5, -7.5, 4.5), (1.6, -2.6, 8.4), 24),
        'box': camera((1.9, -2.3, 0.55), (3.0, -1.1, 0.04), 38)}
for k in (['corner'] if QUICK else (os.environ.get('CAMS').split(',') if os.environ.get('CAMS') else cams)):
    if NIGHT and k == 'box': continue
    render(cams[k], f'{OUT}/voodoo_{MODE}_{k}.png')
if not QUICK and not NIGHT and not os.environ.get('CAMS'):
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_Voodoo_v1.blend')
