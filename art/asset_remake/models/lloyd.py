"""Lloyd Center mall, ruined. Envelope 5000 x 2700 game units (71.4 x 38.6 m), origin at the footprint centre, z 0 = ground."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/lloyd'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(5)
reset()
U = 70.0
HX, HY = 5000 / U / 2, 2700 / U / 2       # 35.71, 19.29
F1, ROOF = 5.0, 10.5
SX, SY = 22.0, 9.0                         # shop line (atrium edge)
GW = 2.5                                   # upper gallery width
DOOR_X = (9900 - 8100) / U                 # Vault 971 exterior door, on the south face

M = dict(
    concrete=node_mat('Concrete', (0.45, 0.43, 0.40), rough=0.9, noise_scale=0.8, dirt=0.6),
    brick=node_mat('BrickTan', (0.42, 0.30, 0.20), rough=0.9, noise_scale=1.2, dirt=0.5),
    glass=node_mat('GlassDirty', (0.30, 0.36, 0.36), rough=0.1, transmission=0.8, noise_scale=1.5, dirt=0.5, bump=0),
    steel=node_mat('SteelRust', (0.20, 0.20, 0.21), rough=0.55, metal=0.8, noise_scale=1.5, dirt=0.4, rust=0.5),
    dark=node_mat('ShopDark', (0.03, 0.03, 0.03), rough=0.9, noise_scale=1, dirt=0.2),
    tile=node_mat('FloorTile', (0.55, 0.50, 0.42), rough=0.6, noise_scale=0.5, dirt=0.6),
    ice=node_mat('IceDirty', (0.62, 0.70, 0.74), rough=0.15, noise_scale=0.4, dirt=0.5, dirt_col=(0.25, 0.25, 0.22)),
    rinkwall=node_mat('RinkBoards', (0.80, 0.78, 0.72), rough=0.5, noise_scale=1, dirt=0.5),
    sign_red=node_mat('SignRed', (0.50, 0.07, 0.05), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_teal=node_mat('SignTeal', (0.08, 0.35, 0.33), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_cream=node_mat('SignCream', (0.80, 0.73, 0.55), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_orange=node_mat('SignOrange', (0.70, 0.32, 0.06), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    shutter=node_mat('Shutter', (0.35, 0.33, 0.30), rough=0.5, metal=0.7, noise_scale=1, dirt=0.5, rust=0.5),
    rubble=node_mat('Rubble', (0.38, 0.35, 0.31), rough=1.0, noise_scale=1.5, dirt=0.6),
    marquee=node_mat('Marquee', (0.85, 0.80, 0.65), rough=0.5, noise_scale=1, dirt=0.35, rust=0.2,
                     emit=(1.0, 0.85, 0.55), emit_strength=0.0),
    asphalt=node_mat('Asphalt', (0.12, 0.12, 0.12), rough=0.95, noise_scale=0.2, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
SIGNS = [MI['sign_red'], MI['sign_teal'], MI['sign_cream'], MI['sign_orange']]

bm = bmesh.new()
# ---------- slabs ----------
box(bm, (0, 0, -0.15), (2 * HX, 2 * HY, 0.3), MI['tile'])                       # ground floor
def ring_slab(z, t, ix, iy, mat, hole_skip=None):
    # rectangle frame between the outer walls and an inner opening (ix, iy); kept inside the walls
    hx, hy = HX - 0.45, HY - 0.45
    box(bm, (0, (hy + iy) / 2, z), (2 * hx, hy - iy, t), mat)
    box(bm, (0, -(hy + iy) / 2, z), (2 * hx, hy - iy, t), mat)
    box(bm, ((hx + ix) / 2, 0, z), (hx - ix, 2 * iy, t), mat)
    box(bm, (-(hx + ix) / 2, 0, z), (hx - ix, 2 * iy, t), mat)
ring_slab(F1, 0.4, SX - GW, SY - GW, MI['concrete'])
# roof: inside the walls, NE corner collapsed
hx, hy = HX - 0.45, HY - 0.45
box(bm, (0, -(hy + SY) / 2, ROOF), (2 * hx, hy - SY, 0.5), MI['concrete'])           # south strip
box(bm, (-(hx + SX) / 2, 0, ROOF), (hx - SX, 2 * SY, 0.5), MI['concrete'])           # west end
box(bm, ((hx + SX) / 2, -SY / 2, ROOF), (hx - SX, SY, 0.5), MI['concrete'])          # east end, south half
box(bm, (-(hx - SX) / 2 + 0.0 - SX / 2 + SX / 2, (hy + SY) / 2, ROOF), (hx + SX, hy - SY, 0.5), MI['concrete'])  # north strip, west of the hole
# NE: one fallen roof slab leaning into the shops
box(bm, (SX + 6, SY + 5, 6.0), (11, 9, 0.5), MI['concrete'], Matrix.Rotation(math.radians(28), 4, 'Y') @ Matrix.Rotation(math.radians(-8), 4, 'X'))
for k in range(26):
    x = random.uniform(SX + 1, HX - 1); y = random.uniform(SY + 1, HY - 1)
    s = random.uniform(0.6, 2.2)
    box(bm, (x, y, s * 0.3), (s, s * random.uniform(0.6, 1.2), s * 0.6), MI['rubble'],
        Matrix.Rotation(random.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(random.uniform(-0.4, 0.4), 4, 'X'))

# ---------- outer walls ----------
T = 0.5
def wall_x(y, x0, x1, z0, z1, mat):
    box(bm, ((x0 + x1) / 2, y, (z0 + z1) / 2), (x1 - x0, T, z1 - z0), mat)
def wall_y(x, y0, y1, z0, z1, mat):
    box(bm, (x, (y0 + y1) / 2, (z0 + z1) / 2), (T, y1 - y0, z1 - z0), mat)
# north + east + west: brick lower, concrete band, brick upper, parapet
for z0, z1, mat in [(0, 4.2, MI['brick']), (4.2, 5.6, MI['concrete']), (5.6, ROOF, MI['brick']), (ROOF, ROOF + 1.2, MI['concrete'])]:
    wall_x(HY - T / 2, -HX, HX if z1 <= F1 + 1 else SX + 2, z0, z1, mat)   # NE upper wall has fallen
    wall_y(HX - T / 2, -HY, HY if z1 <= F1 + 1 else SY, z0, z1, mat)
    wall_y(-HX + T / 2, -HY, HY, z0, z1, mat)
# south face: entrance portal at x 0, Vault 971 service door at DOOR_X, display windows between
PORTAL = 5.0
segs = []
xcur = -HX
for (a, b) in [(-PORTAL, PORTAL), (DOOR_X - 1.6, DOOR_X + 1.6)]:
    segs.append((xcur, a)); xcur = b
segs.append((xcur, HX))
for (a, b) in segs:
    wall_x(-HY + T / 2, a, b, 3.6, 5.6, MI['concrete'])
    wall_x(-HY + T / 2, a, b, 5.6, ROOF, MI['brick'])
    wall_x(-HY + T / 2, a, b, ROOF, ROOF + 1.2, MI['concrete'])
    # ground floor display windows with piers
    n = max(1, int((b - a) / 4.5))
    for i in range(n + 1):
        x = a + (b - a) * i / n
        box(bm, (x, -HY + T / 2, 1.8), (0.7, T + 0.1, 3.6), MI['concrete'])
    for i in range(n):
        x0 = a + (b - a) * i / n; x1 = a + (b - a) * (i + 1) / n
        if random.random() < 0.45:
            box(bm, ((x0 + x1) / 2, -HY + 0.4, 1.9), (x1 - x0 - 0.8, 0.06, 3.0), MI['shutter'] if random.random() < 0.4 else MI['glass'])
        box(bm, ((x0 + x1) / 2, -HY + 3.0, 1.8), (x1 - x0, 0.2, 3.6), MI['dark'])
# entrance portal: tall glass, canopy, columns
box(bm, (0, -HY + 0.3, ROOF / 2), (2 * PORTAL, 0.1, ROOF - 0.6), MI['glass'])
for x in (-PORTAL, -PORTAL / 2, 0, PORTAL / 2, PORTAL):
    box(bm, (x, -HY + 0.3, ROOF / 2), (0.25, 0.3, ROOF), MI['steel'])
for z in (3.2, 6.6):
    box(bm, (0, -HY + 0.3, z), (2 * PORTAL, 0.3, 0.2), MI['steel'])
box(bm, (0, -HY - 3.0, 4.0), (2 * PORTAL + 4, 6.0, 0.35), MI['concrete'])       # canopy
for x in (-PORTAL - 1.5, PORTAL + 1.5):
    box(bm, (x, -HY - 5.6, 2.0), (0.4, 0.4, 4.0), MI['steel'])
# Vault 971 service doorway (recessed portal, door ref sits inside it)
box(bm, (DOOR_X, -HY + T / 2, 4.3), (3.6, T + 0.4, 1.4), MI['concrete'])
for sx_ in (-1, 1):
    box(bm, (DOOR_X + sx_ * 1.75, -HY + T / 2, 1.8), (0.5, T + 0.4, 3.6), MI['concrete'])
box(bm, (DOOR_X, -HY + 2.5, 1.8), (3.2, 0.2, 3.6), MI['dark'])
box(bm, (DOOR_X, -HY + 1.4, 0.05), (3.2, 2.6, 0.1), MI['concrete'])

# ---------- shopfronts round the atrium, two floors ----------
def shopfronts(axis, sgn, length, z0):
    n = int(length / 5.0)
    for i in range(n):
        t0 = -length / 2 + length * i / n; t1 = -length / 2 + length * (i + 1) / n; tc = (t0 + t1) / 2
        if axis == 'x':
            line = sgn * SY
            P = lambda t, d, z: (t, line + sgn * d, z); S = lambda a, b, c: (a, b, c)
        else:
            line = sgn * SX
            P = lambda t, d, z: (line + sgn * d, t, z); S = lambda a, b, c: (b, a, c)
        box(bm, P(t0, 0, z0 + 2.4), S(0.5, 0.6, 4.8), MI['concrete'])                 # pier
        box(bm, P(tc, 0, z0 + 4.2), S(t1 - t0, 0.5, 1.2), random.choice(SIGNS))       # sign band
        box(bm, P(tc, 3.5, z0 + 2.4), S(t1 - t0, 0.2, 4.8), MI['dark'])               # dark interior
        box(bm, P(t0, 1.75, z0 + 2.4), S(0.2, 3.5, 4.8), MI['concrete'])              # partition
        r = random.random()
        if r < 0.35:
            box(bm, P(tc, 0.1, z0 + 1.8), S(t1 - t0 - 0.5, 0.08, 3.6), MI['shutter'])
        elif r < 0.55:
            box(bm, P(tc, 0.1, z0 + 1.8), S(t1 - t0 - 0.5, 0.04, 3.6), MI['glass'])
        if r > 0.85:   # spilled stock / debris in front
            box(bm, P(tc + random.uniform(-1, 1), -0.8, z0 + 0.3), S(1.4, 1.0, 0.6), MI['rubble'])
for z0 in (0.0, F1 + 0.2):
    shopfronts('x', 1, 2 * SX, z0); shopfronts('x', -1, 2 * SX, z0)
    shopfronts('y', 1, 2 * SY, z0); shopfronts('y', -1, 2 * SY, z0)
# south mall entrance passage through the south shops
box(bm, (0, -(HY + SY) / 2, 0.02), (2 * PORTAL, HY - SY, 0.04), MI['tile'])

# gallery railings
def rail(p0, p1):
    bar(bm, (p0[0], p0[1], F1 + 1.2), (p1[0], p1[1], F1 + 1.2), 0.08, MI['steel'])
    L = (Vector(p1) - Vector(p0)).length; n = int(L / 1.5)
    for i in range(n + 1):
        q = Vector(p0).lerp(Vector(p1), i / max(n, 1))
        bar(bm, (q.x, q.y, F1 + 0.2), (q.x, q.y, F1 + 1.2), 0.05, MI['steel'])
ix, iy = SX - GW, SY - GW
corners = [(-ix, -iy), (ix, -iy), (ix, iy), (-ix, iy)]
for k in range(4):
    a, b = corners[k], corners[(k + 1) % 4]
    if k == 2:   # a broken gap in the north rail
        mid = ((a[0] + b[0]) / 2 + 3, a[1])
        rail(a, mid)
        continue
    rail(a, b)
# escalators (one dead, one broken off)
for sx_ in (-1, 1):
    x = sx_ * (ix - 4)
    box(bm, (x, 0, F1 / 2), (1.4, 9.0, 0.5), MI['steel'], Matrix.Rotation(math.radians(-sx_ * 0) + math.atan2(F1, 9.0) * (1 if sx_ > 0 else -1), 4, 'X'))
    box(bm, (x - 0.8, 0, F1 / 2 + 0.6), (0.15, 9.0, 1.0), MI['steel'], Matrix.Rotation(math.atan2(F1, 9.0) * (1 if sx_ > 0 else -1), 4, 'X'))

# ---------- ice rink ----------
RX, RY = 9.5, 4.6
seg = 40
rv = []
for i in range(seg):
    a = 2 * math.pi * i / seg
    x = RX * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)); y = RY * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))
    rv.append((x, y))
f = bm.faces.new([bm.verts.new((x, y, 0.05)) for x, y in rv]); f.material_index = MI['ice']
for i in range(seg):
    if i in (9, 10, 11): continue          # boards smashed through on one side
    a, b = Vector(rv[i]), Vector(rv[(i + 1) % seg])
    c = (a + b) / 2; d = b - a
    box(bm, (c.x, c.y, 0.55), (d.length + 0.05, 0.15, 1.1), MI['rinkwall'], Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'))

# ---------- barrel-vault skylight over the atrium (broken glass) ----------
R = SY
narch = 13
for i in range(narch):
    x = -SX + 2 * SX * i / (narch - 1)
    prev = None
    for k in range(13):
        a = math.pi * k / 12
        p = (x, -R * math.cos(a), ROOF + 0.3 + R * 0.55 * math.sin(a))
        if prev: bar(bm, prev, p, 0.22, MI['steel'])
        prev = p
for k in range(13):
    a = math.pi * k / 12
    bar(bm, (-SX, -R * math.cos(a), ROOF + 0.3 + R * 0.55 * math.sin(a)), (SX, -R * math.cos(a), ROOF + 0.3 + R * 0.55 * math.sin(a)), 0.12, MI['steel'])
for i in range(narch - 1):
    x0 = -SX + 2 * SX * i / (narch - 1); x1 = -SX + 2 * SX * (i + 1) / (narch - 1)
    for k in range(12):
        if random.random() < 0.45: continue
        a0, a1 = math.pi * k / 12, math.pi * (k + 1) / 12
        p0 = Vector((0, -R * math.cos(a0), ROOF + 0.3 + R * 0.55 * math.sin(a0)))
        p1 = Vector((0, -R * math.cos(a1), ROOF + 0.3 + R * 0.55 * math.sin(a1)))
        c = (p0 + p1) / 2; d = p1 - p0
        box(bm, ((x0 + x1) / 2, c.y, c.z), (x1 - x0 - 0.2, d.length - 0.1, 0.03), MI['glass'],
            Matrix.Rotation(math.atan2(d.z, d.y), 4, 'X'))
# glass shards on the floor
for k in range(30):
    box(bm, (random.uniform(-ix, ix), random.uniform(-iy, iy), 0.03), (random.uniform(0.3, 1.0), random.uniform(0.3, 0.8), 0.02), MI['glass'],
        Matrix.Rotation(random.uniform(0, 3), 4, 'Z'))

mall = new_obj('LloydCenter', bm, ML)

# ---------- rooftop sign over the entrance ----------
bm = bmesh.new()
box(bm, (0, -HY + 1.5, ROOF + 4.5), (22, 0.5, 4.2), MI['sign_teal'])
box(bm, (0, -HY + 1.6, ROOF + 4.5), (22.8, 0.4, 5.0), MI['steel'])
for x in (-8, -3, 3, 8):
    bar(bm, (x, -HY + 2.2, ROOF + 0.25), (x, -HY + 2.2, ROOF + 2.4), 0.25, MI['steel'])
    bar(bm, (x, -HY + 6.0, ROOF + 0.25), (x, -HY + 2.2, ROOF + 4.0), 0.15, MI['steel'])
# starburst
for k in range(10):
    a = math.pi * 2 * k / 10
    bar(bm, (12.5, -HY + 1.2, ROOF + 6.0), (12.5 + 2.4 * math.cos(a), -HY + 1.2, ROOF + 6.0 + 2.4 * math.sin(a)), 0.18, MI['marquee'])
sign = new_obj('RoofSign', bm, ML)
cu = bpy.data.curves.new('LCText', 'FONT'); cu.body = 'LLOYD CENTER'; cu.size = 3.0; cu.extrude = 0.12; cu.align_x = 'CENTER'
try:
    cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
except Exception:
    pass
txt = bpy.data.objects.new('LCText', cu); bpy.context.scene.collection.objects.link(txt)
txt.location = (-0.5, -HY + 1.15, ROOF + 3.4); txt.rotation_euler = (math.radians(90), 0, 0)
cu.materials.append(M['marquee'])

# render-only parking lot
bm = bmesh.new(); box(bm, (0, -HY - 30, -0.06), (160, 120, 0.1), MI['asphalt']); box(bm, (0, 40, -0.06), (160, 60, 0.1), MI['asphalt'])
lot = new_obj('Lot_RENDERONLY', bm, ML)

print('TRIS', tri_count([mall, sign]))
with open(f'{OUT}/lloyd_report.txt', 'w') as fh:
    fh.write(f'Envelope {2*HX:.1f} x {2*HY:.1f} m (5000 x 2700 units), origin footprint centre, z0 ground\n')
    fh.write(f'Vault 971 doorway: local ({DOOR_X*U:.0f}, {(-HY+1.4)*U:.0f}, 0) units, facing south (door ref inside the recess)\n')
    fh.write('Main entrance: south face, centre, 10 m glass portal with canopy\n')
    fh.write('Ice rink: atrium centre, 19 x 9.2 m\n')
    fh.write(f'Triangles: {tri_count([mall, sign])}\n')

setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.35, sun_elev=34, sun_rot=200)
sun(34, 200, energy=3.2)
cams = {
    'aerial': camera((52, -62, 42), (0, 0, 4), 32),
    'entrance': camera((-9, -48, 1.8), (0, -HY, 7), 32),
    'atrium': camera((-17, -6.5, 6.8), (6, 2, 2.0), 20),
    'plan': camera((0, 0, 150), (0, 0.001, 0), 30),
}
for k in (['aerial'] if QUICK else cams):
    render(cams[k], f'{OUT}/lloyd_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_LloydCenter_v1.blend')
