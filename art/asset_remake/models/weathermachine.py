"""The Weather Machine (Pioneer Courthouse Square) - post-war state.
Stainless column with a vertical bulb-thermometer, crown of lamps, a mist ring, and the globe that
used to raise a sun / dragon / heron. Here it's jammed half-out with the dragon showing, the sun
disc snapped and hanging, heron bent.  Brick square + amphitheatre steps are render-only.
Args: -- OUT day|night"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/wm'
MODE = args[1] if len(args) > 1 else 'day'
NIGHT = MODE == 'night'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(11)
reset()

def lamp(name, col, lit, k=30):
    return node_mat(name, tuple(c * 0.5 + 0.3 for c in col), rough=0.2, noise_scale=8, dirt=0.3, bump=0,
                    emit=col, emit_strength=(k if lit else 0.0))
M = dict(
    steel=node_mat('Stainless', (0.55, 0.55, 0.56), rough=0.35, metal=1.0, noise_scale=3, dirt=0.45, rust=0.0),
    brass=node_mat('Brass', (0.62, 0.45, 0.18), rough=0.35, metal=1.0, noise_scale=4, dirt=0.5),
    verd=node_mat('Verdigris', (0.22, 0.42, 0.36), rough=0.6, metal=0.4, noise_scale=6, dirt=0.4),
    gold=node_mat('Gilt', (0.80, 0.58, 0.18), rough=0.25, metal=1.0, noise_scale=5, dirt=0.45),
    red=node_mat('DragonRed', (0.45, 0.06, 0.04), rough=0.5, metal=0.6, noise_scale=5, dirt=0.5),
    granite=node_mat('Granite', (0.33, 0.31, 0.30), rough=0.8, noise_scale=20, dirt=0.4, bump=0.2),
    brick=node_mat('PavBrick', (0.36, 0.17, 0.11), rough=0.9, noise_scale=30, dirt=0.5, bump=0.3),
    dark=node_mat('Dark', (0.03, 0.03, 0.03), rough=0.8, dirt=0.1),
    glass=node_mat('TubeGlass', (0.6, 0.6, 0.6), rough=0.05, dirt=0.2, transmission=0.85),
    merc=lamp('ThermoRed', (1.0, 0.12, 0.06), True, 12 if NIGHT else 3),
    bulb=lamp('Bulb', (1.0, 0.82, 0.55), NIGHT, 35), bulbDead=lamp('BulbDead', (1.0, 0.82, 0.55), False),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def lathe(bm, prof, segs, mat, z0=0.0, cx=0.0, cy=0.0):
    rings = []
    for (r, z) in prof:
        ring = [bm.verts.new((cx + r * math.cos(2 * math.pi * k / segs), cy + r * math.sin(2 * math.pi * k / segs), z0 + z)) for k in range(segs)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for k in range(segs):
            f = bm.faces.new((a[k], a[(k + 1) % segs], b[(k + 1) % segs], b[k])); f.material_index = mat; f.smooth = True

# ---------------- column
bm = bmesh.new()
lathe(bm, [(0.0, 0.0), (1.1, 0.0), (1.1, 0.45), (0.85, 0.5), (0.85, 0.9), (0.55, 1.0)], 24, MI['granite'])
lathe(bm, [(0.42, 1.0), (0.42, 6.2), (0.36, 6.4)], 16, MI['steel'])
# fluting ribs
for k in range(8):
    a = 2 * math.pi * k / 8
    bar(bm, (0.44 * math.cos(a), 0.44 * math.sin(a), 1.1), (0.44 * math.cos(a), 0.44 * math.sin(a), 6.1), 0.05, MI['steel'])
# thermometer: glass tube on south face with mercury that stopped at a "radiation" mark
bar(bm, (0, -0.52, 1.4), (0, -0.52, 5.8), 0.09, MI['brass'])
cyl(bm, (0, -0.6, 3.6), 0.05, 4.2, 10, MI['glass'])
cyl(bm, (0, -0.6, 2.35), 0.035, 1.7, 8, MI['merc'])
cyl(bm, (0, -0.6, 1.45), 0.09, 0.14, 12, MI['merc'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
for k in range(17):
    box(bm, (0.1 if k % 4 else 0.13, -0.6, 1.7 + k * 0.24), (0.08 if k % 4 else 0.14, 0.02, 0.02), MI['dark'])
# lamp crown + mist ring
lathe(bm, [(0.36, 6.4), (0.9, 6.55), (0.95, 6.7), (0.9, 6.8), (0.4, 6.85)], 24, MI['brass'])
for k in range(20):
    a = 2 * math.pi * k / 20
    m = MI['bulbDead'] if k in (3, 4, 11, 17) else MI['bulb']
    if k == 12: continue          # missing bulb
    cyl(bm, (0.98 * math.cos(a), 0.98 * math.sin(a), 6.68), 0.07, 0.12, 8, m)
lathe(bm, [(0.65, 7.2), (1.05, 7.25), (1.05, 7.32), (0.65, 7.35)], 24, MI['verd'])
for k in range(6):
    a = 2 * math.pi * k / 6
    bar(bm, (0.38 * math.cos(a), 0.38 * math.sin(a), 6.85), (0.8 * math.cos(a), 0.8 * math.sin(a), 7.22), 0.04, MI['verd'])
# globe housing (open top, petals)
lathe(bm, [(0.3, 6.85), (0.55, 7.3), (0.85, 7.9), (0.95, 8.4), (0.9, 8.75), (0.82, 8.9)], 24, MI['steel'])
for k in range(8):   # petal doors stuck open at different angles
    a = 2 * math.pi * (k + 0.5) / 8
    tilt = random.uniform(0.25, 0.9) if k != 5 else 1.6    # one torn back
    base = Vector((0.85 * math.cos(a), 0.85 * math.sin(a), 8.9))
    out = Vector((math.cos(a), math.sin(a), 0))
    tip = base + out * math.sin(tilt) * 0.5 + Vector((0, 0, math.cos(tilt) * 0.5))
    side = Vector((-math.sin(a), math.cos(a), 0)) * 0.32
    vs = [bm.verts.new(base - side), bm.verts.new(base + side), bm.verts.new(tip + side * 0.4), bm.verts.new(tip - side * 0.4)]
    bm.faces.new(vs).material_index = MI['steel']
col = new_obj('WeatherMachine_Column', bm, ML)

# ---------------- dragon (raised, jammed) on the lift mast
bm = bmesh.new()
cyl(bm, (0, 0, 9.7), 0.08, 2.0, 8, MI['brass'])
# body: chain of tapering segments along an S-curve
pts = [Vector((1.5 * math.sin(t * 3.4) * (1 - t * 0.4), 0.45 * math.sin(t * 5), 10.6 + 1.2 * t - 0.5 * t * t)) for t in [i / 20 for i in range(21)]]
pts = [p + Vector((-0.45, 0, 0)) for p in pts]
# smooth swept body: rings perpendicular to the path, tapering to the tail; head is a swollen front section
dense = []
for i in range(len(pts) - 1):
    for k in range(4):
        dense.append(pts[i].lerp(pts[i + 1], k / 4))
dense.append(pts[-1])
snout = [dense[0] + (dense[0] - dense[1]).normalized() * d for d in (0.75, 0.5, 0.25)]
path = snout + dense
def rad(i):
    n = len(path)
    if i < 3: return (0.08, 0.14, 0.19)[i]           # snout taper
    t = (i - 3) / (n - 4)
    return 0.17 * (1 - t) ** 1.1 + 0.025 + (0.07 if 3 <= i < 7 else 0)
SEG = 10
rings = []
for i, p in enumerate(path):
    tan = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
    up = Vector((0, 0, 1)); side = tan.cross(up)
    if side.length < 1e-3: side = Vector((0, 1, 0))
    side.normalize(); up2 = side.cross(tan).normalized()
    r = rad(i)
    rings.append([bm.verts.new(p + (side * math.cos(2 * math.pi * k / SEG) + up2 * math.sin(2 * math.pi * k / SEG) * 0.85) * r) for k in range(SEG)])
for a, b in zip(rings, rings[1:]):
    for k in range(SEG):
        f = bm.faces.new((a[k], a[(k + 1) % SEG], b[(k + 1) % SEG], b[k])); f.material_index = MI['red']; f.smooth = True
bm.faces.new(rings[0][::-1]).material_index = MI['gold']
for i in range(6, len(path) - 4, 3):   # gold dorsal spines
    p = path[i]; r = rad(i)
    bar(bm, p + Vector((0, 0, r * 0.7)), p + Vector((0, 0, r * 0.7 + 0.07 + r * 0.4)), 0.02, MI['gold'])
head = path[3]
fw = (path[0] - path[3]).normalized()
for sgn in (-1, 1):
    side = fw.cross(Vector((0, 0, 1))).normalized() * sgn
    bar(bm, head + side * 0.15 + Vector((0, 0, 0.2)), head + side * 0.3 - fw * 0.35 + Vector((0, 0, 0.6)), 0.03, MI['gold'])   # horns
    cyl(bm, head + side * 0.24 + fw * 0.12 + Vector((0, 0, 0.1)), 0.05, 0.04, 8, MI['gold'])                                # eyes
bar(bm, path[0] - Vector((0, 0, 0.1)), path[0] + fw * 0.1 - Vector((0, 0, 0.25)), 0.05, MI['gold'])                       # open jaw
# wings: two fans
for sgn in (-1, 1):
    root = pts[5] + Vector((0, 0, 0.15))
    for j in range(4):
        tip = root + Vector((0.15 * j - 0.2, sgn * (0.7 + 0.12 * j), 0.5 - 0.15 * j))
        bar(bm, root, tip, 0.025, MI['gold'])
    vs = [bm.verts.new(root), bm.verts.new(root + Vector((-0.2, sgn * 0.7, 0.5))), bm.verts.new(root + Vector((0.25, sgn * 1.05, 0.05)))]
    bm.faces.new(vs).material_index = MI['red']
dragon = new_obj('WM_Dragon', bm, ML)

# ---------------- sun disc snapped, hanging off the rim by one arm
bm = bmesh.new()
sc = Vector((0.0, 0.0, 0.0))
lathe(bm, [(0.0, -0.04), (0.42, -0.04), (0.42, 0.04), (0.0, 0.04)], 20, MI['gold'])
for k in range(12):
    a = 2 * math.pi * k / 12
    L = 0.8 if k % 2 == 0 else 0.62
    if k in (2, 7): L = 0.5     # broken rays
    v = [bm.verts.new((0.42 * math.cos(a - 0.12), 0.42 * math.sin(a - 0.12), 0)), bm.verts.new((L * math.cos(a), L * math.sin(a), 0)),
         bm.verts.new((0.42 * math.cos(a + 0.12), 0.42 * math.sin(a + 0.12), 0))]
    bm.faces.new(v).material_index = MI['gold']
sun_ob = new_obj('WM_SunDisc', bm, ML)
sun_ob.location = (0.95, -0.55, 8.05); sun_ob.rotation_euler = (1.25, 0.3, -0.4)
bm = bmesh.new(); bar(bm, (0.78, -0.4, 8.95), (0.95, -0.55, 8.45), 0.035, MI['brass']); new_obj('WM_SunArm', bm, ML)

# ---------------- heron bent over, still half inside
bm = bmesh.new()
hb = Vector((0.35, 0.45, 8.85))
bar(bm, hb, hb + Vector((0.05, 0.1, 0.55)), 0.13, MI['verd'])              # body
neck = [hb + Vector((0.05, 0.1, 0.55)), hb + Vector((0.2, 0.3, 0.85)), hb + Vector((0.5, 0.5, 0.8)), hb + Vector((0.75, 0.6, 0.55))]
for a, b in zip(neck, neck[1:]): bar(bm, a, b, 0.045, MI['verd'])
bar(bm, neck[-1], neck[-1] + Vector((0.3, 0.12, -0.12)), 0.02, MI['gold'])  # beak
new_obj('WM_Heron', bm, ML)

# ---------------- render-only square
bm = bmesh.new()
box(bm, (0, 0, -0.1), (60, 60, 0.2), MI['brick'])
for i in range(7):   # amphitheatre steps toward +Y
    box(bm, (0, 9 + i * 0.9, 0.2 * i + 0.1), (26, 0.9, 0.2 * (i + 1)), MI['granite'])
for _ in range(40):
    s = random.uniform(0.1, 0.5)
    box(bm, (random.uniform(-10, 10), random.uniform(-10, 8), s / 3), (s, s * 0.7, s * 0.5),
        random.choice([MI['brick'], MI['granite']]), rot=Matrix.Rotation(random.uniform(0, 3), 4, 'Z'))
box(bm, (0, 9 + 6 * 0.9 + 4, 0.7), (26, 7, 1.4), MI['granite'])
new_obj('Square_RENDERONLY', bm, ML)

if NIGHT:
    L = bpy.data.lights.new('Crown', 'POINT'); L.energy = 400; L.color = (1.0, 0.85, 0.6)
    lo = bpy.data.objects.new('Crown', L); lo.location = (0, 0, 7.0); bpy.context.scene.collection.objects.link(lo)

objs = [o for o in bpy.data.objects if o.type == 'MESH' and 'RENDERONLY' not in o.name]
print('TRIS machine', tri_count(objs))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 48)
if NIGHT:
    world_sky(0.03, sun_elev=-4, sun_rot=215, dusk=True)
else:
    world_sky(0.30, sun_elev=28, sun_rot=150); sun(28, 150, energy=3.0)
cams = {'hero': camera((0.5, -17, 2.8), (0, 0, 5.8), 28),
        'top': camera((4.0, -5.0, 11.0), (0.0, 0, 9.6), 30)}
for k in ((os.environ.get('CAMS') or 'hero').split(',') if QUICK else cams):
    render(cams[k], f'{OUT}/weathermachine_{MODE}_{k}.png')
if not QUICK and not NIGHT:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_WeatherMachine_v1.blend')
