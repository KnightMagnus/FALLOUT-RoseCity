"""Big Pink (U.S. Bancorp Tower style): parallelogram plan, pink granite piers and pink-tinted glass, shattered windows,
rooftop mooring mast with the Vigilant tied on. Scale: 120 m tall, 46 x 28 m plan (adjustable)."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/bigpink'
VIG = args[1] if len(args) > 1 else ''
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(14)
reset()
H, LX, LY, SKEW = 120.0, 46.0, 28.0, 9.0      # plan: parallelogram, short sides angled
FLOOR = 3.6
M = dict(
    granite=node_mat('PinkGranite', (0.58, 0.33, 0.30), rough=0.5, noise_scale=6, dirt=0.35, dirt_col=(0.22, 0.15, 0.13), stretch=0.3),
    glass=node_mat('PinkGlass', (0.58, 0.30, 0.30), rough=0.08, metal=0.35, noise_scale=0.3, dirt=0.3, dirt_col=(0.2, 0.14, 0.14), bump=0),
    interior=node_mat('DarkInterior', (0.025, 0.022, 0.02), rough=0.9, noise_scale=1, dirt=0.2),
    concrete=node_mat('Concrete', (0.42, 0.40, 0.37), rough=0.9, noise_scale=0.3, dirt=0.6),
    steel=node_mat('Steel', (0.15, 0.15, 0.15), rough=0.5, metal=0.9, noise_scale=1.5, dirt=0.4, rust=0.25),
    bos=node_mat('BoSRed', (0.45, 0.07, 0.05), rough=0.5, noise_scale=1, dirt=0.4),
    street=node_mat('Street', (0.13, 0.13, 0.13), rough=0.95, noise_scale=0.1, dirt=0.4),
    block=node_mat('Neighbours', (0.30, 0.29, 0.27), rough=0.9, noise_scale=0.3, dirt=0.5),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

# plan corners (CCW): parallelogram, long sides along x
C = [Vector((-LX / 2, -LY / 2, 0)), Vector((LX / 2 - SKEW, -LY / 2, 0)), Vector((LX / 2, LY / 2, 0)), Vector((-LX / 2 + SKEW, LY / 2, 0))]
bm = bmesh.new()
# dark core so broken panes show a void
core = [c * 0.94 for c in C]
v0 = [bm.verts.new(c) for c in core]; v1 = [bm.verts.new(c + Vector((0, 0, H))) for c in core]
for i in range(4):
    j = (i + 1) % 4
    bm.faces.new((v0[i], v0[j], v1[j], v1[i])).material_index = MI['interior']
# facades: vertical granite piers + glass strips, floor by floor; shattered clusters
NF = int(H / FLOOR)
holes = []
for k in range(9):   # damage clusters: (face, u, v, radius)
    holes.append((random.randrange(4), random.random(), random.uniform(0.15, 0.95), random.uniform(0.04, 0.12)))
for fi in range(4):
    a, b = C[fi], C[(fi + 1) % 4]
    L = (b - a).length
    d = (b - a).normalized(); n = Vector((d.y, -d.x, 0))
    npier = int(L / 1.6)
    for p in range(npier + 1):
        u = p / npier
        base = a.lerp(b, u)
        q = d.to_track_quat('X', 'Z').to_matrix().to_4x4()
        box(bm, base + n * 0.25 + Vector((0, 0, H / 2 + 3)), (0.55, 0.6, H - 6), MI['granite'], q)
    for p in range(npier):
        u0, u1 = p / npier, (p + 1) / npier
        for f in range(1, NF):
            z0, z1 = f * FLOOR, (f + 1) * FLOOR
            if z1 > H - 2: break
            uc, vc = (u0 + u1) / 2, (z0 + z1) / 2 / H
            broken = any(fi == hf and math.hypot((uc - hu) * L / H, vc - hv) < hr for hf, hu, hv, hr in holes) or random.random() < 0.02
            if broken and random.random() < 0.85:
                continue
            p0 = a.lerp(b, u0) + Vector((0, 0, z0 + 0.15)); p1 = a.lerp(b, u1) + Vector((0, 0, z0 + 0.15))
            p2 = a.lerp(b, u1) + Vector((0, 0, z1 - 0.15)); p3 = a.lerp(b, u0) + Vector((0, 0, z1 - 0.15))
            vv = [bm.verts.new(p) for p in (p0, p1, p2, p3)]
            bm.faces.new(vv).material_index = MI['glass']
# granite crown band and lobby colonnade
for fi in range(4):
    a, b = C[fi], C[(fi + 1) % 4]
    d = (b - a); L = d.length; q = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
    n = Vector((d.normalized().y, -d.normalized().x, 0))
    box(bm, (a + b) / 2 + n * 0.3 + Vector((0, 0, H - 1.5)), (L + 0.6, 0.8, 3.0), MI['granite'], q)
    box(bm, (a + b) / 2 + n * 0.3 + Vector((0, 0, 7.6)), (L + 0.6, 0.8, 1.2), MI['granite'], q)
    for k in range(int(L / 5) + 1):
        pt = a.lerp(b, k / int(L / 5)) + n * 1.2
        box(bm, pt + Vector((0, 0, 3.6)), (1.0, 1.0, 7.2), MI['granite'], q)
# roof slab and mechanical penthouse
rv = [bm.verts.new(c + Vector((0, 0, H))) for c in C]
bm.faces.new(rv).material_index = MI['concrete']
box(bm, (0, 0, H + 3), (16, 10, 6), MI['granite'])
# glass on the pavement under the worst breaks
tower = new_obj('BigPink', bm, ML)

# ---------- rooftop mooring mast ----------
bm = bmesh.new()
MZ = H + 6
mx, my = -LX / 2 + 10, 0.0
legs = [Vector((mx + sx * 3, my + sy * 3, H)) for sx in (-1, 1) for sy in (-1, 1)]
top = Vector((mx, my, MZ + 16))
# Vigilant v2 (Prydwen kitbash) flies bow towards its local -Y. MooringRing centre is (0, -54.83, -0.23), hole radius 0.57;
# nose_local is where the mast pin bears on the inside front of that ring. Yaw 70 trails the ship along 160 deg, square off the west face.
yaw = math.radians(70)
nose_local = Vector((0.0, -55.25, -0.23))
pin = top + Vector((0, 0, 3.7))
R = Matrix.Rotation(yaw, 4, 'Z')
T = Matrix.Translation(pin - (R @ nose_local))
for l in legs:
    bar(bm, l, top, 0.45, MI['steel'])
for k in range(1, 6):
    t = k / 6
    ring = [l.lerp(top, t) for l in legs]
    for i, j in ((0, 1), (1, 3), (3, 2), (2, 0)):
        bar(bm, ring[i], ring[j], 0.2, MI['steel'])
box(bm, top + Vector((0, 0, 0.6)), (2.4, 2.4, 1.2), MI['steel'])
cyl(bm, top + Vector((0, 0, 1.8)), 0.9, 1.2, 16, MI['bos'])
# swivel clevis: two cheeks and a cross pin through the ship's mooring ring
for s in (-1, 1):
    box(bm, pin + R @ Vector((s * 0.33, 0, -0.5)), (0.12, 0.5, 1.7), MI['steel'], R)
cyl(bm, pin, 0.15, 1.0, 12, MI['steel'], R @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
# gangway from the penthouse roof, past the mast, to the prow of the gondola's forward deck (deck floor is local z -18.7)
bar(bm, (-7.5, 4.5, H + 6), T @ R @ Vector((0, -36.9, -19.0)), 0.6, MI['steel'])
# guy cables
for l in legs:
    bar(bm, top, l + (l - Vector((mx, my, H))) * 2.5, 0.05, MI['steel'])
mast = new_obj('MooringMast', bm, ML)

# ---------- the Vigilant tied to the mast (render only, appended from its .blend) ----------
ship = []
if VIG and os.path.exists(VIG):
    with bpy.data.libraries.load(VIG) as (src, dst):
        dst.objects = [n for n in src.objects if n != 'Ground' and not n.endswith('RENDERONLY')]
    for o in dst.objects:
        if o is None or o.type not in ('MESH', 'FONT', 'CURVE'):
            continue
        bpy.context.scene.collection.objects.link(o)
        ship.append(o)
    # world matrices of appended objects are only valid after an update; read them all before moving anything
    bpy.context.view_layer.update()
    world = [o.matrix_world.copy() for o in ship]
    for o, w in zip(ship, world):
        o.parent = None
        o.matrix_world = T @ R @ w
    bpy.context.view_layer.update()

# ---------- city block around it (render only) ----------
bm = bmesh.new()
box(bm, (0, 0, -0.1), (900, 900, 0.2), MI['street'])
for k in range(40):
    x = random.uniform(-300, 300); y = random.uniform(-300, 300)
    if abs(x) < 60 and abs(y) < 45: continue
    if y < 0 and math.hypot(x, y) < 280: continue
    h = random.uniform(10, 55)
    box(bm, (x, y, h / 2), (random.uniform(18, 40), random.uniform(18, 40), h), MI['block'])
new_obj('Block_RENDERONLY', bm, ML)
print('TRIS tower', tri_count([tower]), 'mast', tri_count([mast]))

setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.33, sun_elev=26, sun_rot=215)
sun(26, 215, energy=3.2)
cams = {'street': camera((150, -210, 4), (-5, 0, 85), 30), 'aerial': camera((-150, -190, 210), (-10, 0, 110), 30),
        'facade': camera((30, -40, 30), (0, -12, 60), 28)}
for k in (['street'] if QUICK else cams):
    render(cams[k], f'{OUT}/bigpink_{k}.png')
if not QUICK:
    for o in ship: bpy.context.scene.collection.objects.unlink(o)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_BigPink_v1.blend')
