"""USS Portland (CA-33) heavy cruiser, grounded in Dry Dock 4. Hull footprint kept at 148.6 x 17.9 m. Aft turret replaced by the laser emitter (Broadside)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/uss'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(12)
reset()
LEN, BEAM, DEPTH = 148.6, 17.9, 11.0

M = dict(
    hull=node_mat('HullGrey', (0.36, 0.38, 0.40), rough=0.6, metal=0.5, noise_scale=0.25, dirt=0.55, dirt_col=(0.25, 0.14, 0.07), rust=0.0, stretch=0.15),
    bottom=node_mat('AntiFoul', (0.30, 0.09, 0.06), rough=0.8, noise_scale=0.3, dirt=0.6, dirt_col=(0.12, 0.10, 0.08), stretch=0.3),
    deck=node_mat('DeckPlanks', (0.32, 0.26, 0.19), rough=0.9, noise_scale=0.6, dirt=0.5),
    steel=node_mat('SuperGrey', (0.40, 0.42, 0.44), rough=0.55, metal=0.5, noise_scale=0.4, dirt=0.5, dirt_col=(0.24, 0.14, 0.08), stretch=0.2),
    dark=node_mat('DarkSteel', (0.10, 0.10, 0.10), rough=0.5, metal=0.8, noise_scale=1, dirt=0.3),
    glass=node_mat('Glass', (0.06, 0.07, 0.08), rough=0.1, noise_scale=1, dirt=0.3, bump=0),
    funnel=node_mat('FunnelTop', (0.04, 0.04, 0.04), rough=0.8, noise_scale=1, dirt=0.3),
    laser=node_mat('LaserCoil', (0.55, 0.45, 0.20), rough=0.25, metal=1.0, noise_scale=2, dirt=0.3),
    lens=node_mat('LaserLens', (0.6, 0.1, 0.05), rough=0.05, emit=(1.0, 0.15, 0.05), emit_strength=3.0, bump=0),
    concrete=node_mat('DockConcrete', (0.42, 0.40, 0.37), rough=0.9, noise_scale=0.15, dirt=0.6),
    water=node_mat('Puddles', (0.04, 0.06, 0.06), rough=0.1, noise_scale=0.05, dirt=0.3, bump=0),
    wood=node_mat('KeelBlocks', (0.25, 0.17, 0.10), rough=0.9, noise_scale=2, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
X0 = -LEN / 2
def sheer(t):            # deck height along the ship (t 0 stern .. 1 bow)
    return DEPTH + 1.8 * max(0, (t - 0.55) / 0.45) ** 1.6 + 0.4 * max(0, (0.12 - t) / 0.12)
def halfbeam(t, z):
    # plan shape: fine bow, full midships, rounded stern; tumble/flare with height
    if t > 0.62: k = math.cos((t - 0.62) / 0.38 * math.pi / 2) ** 0.85
    elif t < 0.10: k = 0.55 + 0.45 * math.sin(t / 0.10 * math.pi / 2)
    else: k = 1.0
    zf = min(1.0, max(0.0, z / DEPTH))
    body = (1 - (1 - zf) ** 3 * 0.85)          # bilge turn
    flare = 1 + 0.12 * zf * max(0, (t - 0.7) / 0.3)
    return BEAM / 2 * k * body * flare

bm = bmesh.new()
NX, NZ = 90, 10
rings = []
for i in range(NX + 1):
    t = i / NX
    x = X0 + LEN * t
    top = sheer(t)
    keel = 0.0 if t < 0.93 else (t - 0.93) / 0.07 * 4.5       # bow forefoot rises
    if t < 0.03: keel = (0.03 - t) / 0.03 * 3.5               # stern cutaway
    col = []
    for j in range(NZ + 1):
        z = keel + (top - keel) * j / NZ
        hb = max(0.05, halfbeam(t, z))
        col.append((hb, z))
    rings.append((x, col))
verts = []
for x, col in rings:
    left = [bm.verts.new((x, -hb, z)) for hb, z in col]
    right = [bm.verts.new((x, hb, z)) for hb, z in col]
    verts.append((left, right))
WL = 4.2
for i in range(NX):
    (l0, r0), (l1, r1) = verts[i], verts[i + 1]
    for j in range(NZ):
        for (a0, a1, flip) in ((l0, l1, False), (r0, r1, True)):
            q = (a0[j], a1[j], a1[j + 1], a0[j + 1])
            f = bm.faces.new(q if flip else tuple(reversed(q)))
            f.material_index = MI['bottom'] if (a0[j].co.z + a0[j + 1].co.z) / 2 < WL else MI['hull']
    # bottom strip and deck
    f = bm.faces.new((l0[0], l1[0], r1[0], r0[0])); f.material_index = MI['bottom']
    f = bm.faces.new((l0[-1], r0[-1], r1[-1], l1[-1])); f.material_index = MI['deck']
for (lv, rv), rev in ((verts[0], False), (verts[-1], True)):
    ring = lv + list(reversed(rv))
    f = bm.faces.new(list(reversed(ring)) if not rev else ring); f.material_index = MI['hull']
hull = new_obj('Hull', bm, ML)

def deck_z(x):
    return sheer((x - X0) / LEN)

bm = bmesh.new()
# ---------- turrets ----------
def turret(x, z, facing=1, laser=False):
    box(bm, (x, 0, z + 0.8), (7.0, 7.4, 1.6), MI['steel'])                 # barbette
    if laser:
        # Broadside's laser emitter: coil-wrapped barrel on a turntable, lens glowing
        cyl(bm, (x, 0, z + 2.0), 3.4, 1.0, 24, MI['steel'])
        box(bm, (x, 0, z + 3.6), (5.0, 4.0, 2.4), MI['dark'])
        rot = Matrix.Rotation(math.radians(90 - 12), 4, 'Y') if facing > 0 else Matrix.Rotation(math.radians(-90 + 12), 4, 'Y')
        for k in range(7):
            cyl(bm, (x + facing * (3.0 + k * 1.3), 0, z + 4.2 + k * 0.28), 1.1 - k * 0.06, 0.6, 16, MI['laser'], rot)
        cyl(bm, (x + facing * 2.8, 0, z + 4.1), 0.7, 14.0, 12, MI['dark'],
            rot @ Matrix.Translation((0, 0, 0)))
        cyl(bm, (x + facing * 12.0, 0, z + 6.2), 0.8, 0.3, 16, MI['lens'], rot)
        for sy in (-1, 1):
            box(bm, (x - facing * 1.5, sy * 2.6, z + 4.4), (2.0, 0.8, 2.4), MI['laser'])
        return
    # gunhouse with sloped face and three 8-inch barrels
    box(bm, (x, 0, z + 2.6), (6.4, 6.2, 2.2), MI['steel'])
    box(bm, (x + facing * 3.6, 0, z + 2.3), (1.2, 5.6, 1.6), MI['steel'], Matrix.Rotation(math.radians(-facing * 25), 4, 'Y'))
    for sy in (-1.6, 0, 1.6):
        cyl(bm, (x + facing * 8.5, sy, z + 2.6), 0.28, 10.0, 10, MI['dark'], Matrix.Rotation(math.radians(90 - facing * 3), 4, 'Y'))
xA, xB, xC = X0 + LEN * 0.78, X0 + LEN * 0.705, X0 + LEN * 0.18
turret(xA, deck_z(xA), 1)
turret(xB, deck_z(xB) + 2.6, 1); box(bm, (xB, 0, deck_z(xB) + 1.3), (7.5, 7.5, 2.6), MI['steel'])
turret(xC, deck_z(xC), -1, laser=True)

# ---------- forward superstructure, bridge, tripod foremast ----------
xs = X0 + LEN * 0.61
dz = deck_z(xs)
for k, (L, W, H) in enumerate(((16, 12, 3.0), (11, 10, 2.8), (8, 8.5, 2.6), (6, 7, 2.4))):
    z = dz + sum(h for _, _, h in ((16, 12, 3.0), (11, 10, 2.8), (8, 8.5, 2.6), (6, 7, 2.4))[:k])
    box(bm, (xs - k * 0.6, 0, z + H / 2), (L, W, H), MI['steel'])
    box(bm, (xs - k * 0.6 + L / 2 + 0.01, 0, z + H * 0.6), (0.05, W * 0.8, H * 0.35), MI['glass'])
zt = dz + 10.8
# tripod foremast with fire-control top
mtop = Vector((xs - 3, 0, zt + 15))
for p in ((xs - 1, 0, zt), (xs - 6, -3, dz + 3), (xs - 6, 3, dz + 3)):
    bar(bm, Vector(p), mtop, 0.55, MI['steel'])
box(bm, mtop + Vector((0, 0, 1.4)), (4.5, 4.5, 2.8), MI['steel'])
bar(bm, mtop + Vector((0, 0, 2.8)), mtop + Vector((0, 0, 10)), 0.3, MI['steel'])
bar(bm, mtop + Vector((0, -4, 6)), mtop + Vector((0, 4, 6)), 0.15, MI['steel'])
# ---------- funnels ----------
for fx in (X0 + LEN * 0.53, X0 + LEN * 0.45):
    z = deck_z(fx)
    box(bm, (fx, 0, z + 2.0), (8, 8, 4.0), MI['steel'])
    lean = Matrix.Rotation(math.radians(-7), 4, 'Y')
    cyl(bm, (fx - 0.8, 0, z + 9.0), 2.2, 10.5, 20, MI['steel'], lean)
    cyl(bm, (fx - 1.45, 0, z + 14.3), 2.3, 0.6, 20, MI['funnel'], lean)
# ---------- catapults and aircraft hangar amidships ----------
xh = X0 + LEN * 0.37
box(bm, (xh, 0, deck_z(xh) + 2.5), (12, 11, 5), MI['steel'])
for sy in (-1, 1):
    c = Vector((X0 + LEN * 0.41, sy * 5.0, deck_z(xh) + 5.6))
    box(bm, c, (16, 0.9, 0.6), MI['dark'], Matrix.Rotation(math.radians(sy * 35), 4, 'Z'))
# crane
bar(bm, (xh - 3, 0, deck_z(xh) + 5), (xh - 3, 0, deck_z(xh) + 13), 0.5, MI['steel'])
bar(bm, (xh - 3, 0, deck_z(xh) + 12), (xh + 7, 3, deck_z(xh) + 9), 0.3, MI['steel'])
# ---------- aft superstructure + mainmast ----------
xa = X0 + LEN * 0.28
box(bm, (xa, 0, deck_z(xa) + 2.5), (12, 10, 5), MI['steel'])
box(bm, (xa, 0, deck_z(xa) + 6.0), (6, 6, 2), MI['steel'])
mt = Vector((xa + 2, 0, deck_z(xa) + 22))
for p in ((xa + 2, 0, deck_z(xa) + 7), (xa - 4, -3, deck_z(xa) + 5), (xa - 4, 3, deck_z(xa) + 5)):
    bar(bm, Vector(p), mt, 0.4, MI['steel'])
bar(bm, mt, mt + Vector((0, 0, 8)), 0.25, MI['steel'])
# ---------- 5-inch open mounts + boats + railings ----------
for fx in (X0 + LEN * 0.58, X0 + LEN * 0.50, X0 + LEN * 0.42, X0 + LEN * 0.33):
    for sy in (-1, 1):
        z = deck_z(fx)
        cyl(bm, (fx, sy * 6.8, z + 0.8), 1.2, 1.6, 12, MI['steel'])
        cyl(bm, (fx + 2.6, sy * 6.8, z + 1.3), 0.12, 4.5, 8, MI['dark'], Matrix.Rotation(math.radians(80), 4, 'Y'))
for fx in (X0 + LEN * 0.49, X0 + LEN * 0.40):
    for sy in (-1, 1):
        box(bm, (fx, sy * 4.6, deck_z(fx) + 5.0), (8, 2.2, 1.4), MI['steel'])
for sy in (-1, 1):
    pts = []
    for i in range(0, NX + 1, 3):
        t = i / NX; x = X0 + LEN * t; z = sheer(t)
        pts.append(Vector((x, sy * (halfbeam(t, z) - 0.15), z + 1.0)))
    for p, q in zip(pts[:-1], pts[1:]):
        bar(bm, p, q, 0.06, MI['steel'])
        bar(bm, p, p - Vector((0, 0, 1.0)), 0.05, MI['steel'])
# a list of hull damage: a torn plate patch and hole near the waterline, port side
box(bm, (X0 + LEN * 0.56, -BEAM / 2 + 0.5, 5.0), (6, 0.4, 3), MI['dark'])
supers = new_obj('Superstructure', bm, ML)

# ---------- dry dock (render only) ----------
bm = bmesh.new()
box(bm, (0, 0, -1.5), (200, 40, 1.0), MI['concrete'])
for sy in (-1, 1):
    for k in range(4):
        box(bm, (0, sy * (16 + k * 1.6), -1 + k * 3.5 + 1.75), (200, 1.6, 3.5 + k * 3.5), MI['concrete'])
for x in range(-70, 71, 5):
    box(bm, (x, 0, -0.6), (1.2, 3.0, 1.2), MI['wood'])
    for sy in (-1, 1): bar(bm, (x, sy * 15, 6), (x, sy * 8.5, 4), 0.3, MI['wood'])   # shores
box(bm, (20, 6, -0.98), (30, 8, 0.02), MI['water'])
for sy in (-1, 1):
    box(bm, (0, sy * 121, 13.0), (400, 200, 0.4), MI['concrete'])
box(bm, (-150, 0, 13.0), (100, 42, 0.4), MI['concrete'])
box(bm, (101, 0, 6.5), (2, 42, 13), MI['concrete'])   # caisson gate
new_obj('DryDock_RENDERONLY', bm, ML)
# lift hull onto the keel blocks
for o in (hull, supers): o.location.z = 0.0

print('TRIS', tri_count([hull, supers]))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.33, sun_elev=30, sun_rot=210)
sun(30, 210, energy=3.2)
cams = {'bow': camera((120, -70, 55), (10, 0, 6), 30), 'laser': camera((-55, -24, 30), (X0 + LEN * 0.18, 0, 14), 30),
        'dock': camera((0, -80, 40), (0, 0, 8), 30)}
for k in (['bow'] if QUICK else cams):
    render(cams[k], f'{OUT}/ussportland_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_USSPortland_v2.blend')
