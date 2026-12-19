"""The Vigilant: Brotherhood rigid airship. Envelope with exposed frame, armoured gondola deck, engine pods, cruciform tail, mooring gear."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/vig'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(8)
reset()
LEN, R = 104.0, 13.5
ZC = 30.0

M = dict(
    cloth=node_mat('EnvelopeCloth', (0.20, 0.20, 0.19), rough=0.8, noise_scale=0.25, dirt=0.5, dirt_col=(0.2, 0.19, 0.17), bump=0.15),
    cloth_dark=node_mat('PatchCloth', (0.13, 0.12, 0.11), rough=0.85, noise_scale=0.5, dirt=0.4, bump=0.15),
    frame=node_mat('Frame', (0.16, 0.16, 0.16), rough=0.5, metal=0.9, noise_scale=1, dirt=0.4, rust=0.25),
    hull=node_mat('HullPlate', (0.22, 0.22, 0.21), rough=0.55, metal=0.8, noise_scale=0.3, dirt=0.45, rust=0.0),
    bos=node_mat('BoSRed', (0.45, 0.07, 0.05), rough=0.5, noise_scale=1, dirt=0.4),
    glass=node_mat('Glass', (0.10, 0.12, 0.12), rough=0.05, noise_scale=1, dirt=0.3, emit=(1, 0.8, 0.5), emit_strength=0.0, bump=0),
    concrete=node_mat('Concrete', (0.45, 0.42, 0.40), rough=0.9, noise_scale=0.2, dirt=0.6),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def radius(t):
    # streamlined envelope: blunt nose, long taper to the tail
    if t < 0.18: return R * math.sin(t / 0.18 * math.pi / 2) ** 0.7
    if t < 0.62: return R
    return R * max(0.06, math.cos((t - 0.62) / 0.38 * math.pi / 2) ** 0.9)

bm = bmesh.new()
NR, NS = 60, 28
rings = []
for i in range(NR + 1):
    t = i / NR
    x = LEN / 2 - LEN * t
    r = radius(t)
    ring = []
    for k in range(NS):
        a = 2 * math.pi * k / NS
        # polygonal (girder-faceted) section
        ring.append(bm.verts.new((x, r * math.cos(a), ZC + r * math.sin(a))))
    rings.append(ring)
for i in range(NR):
    for k in range(NS):
        j = (k + 1) % NS
        f = bm.faces.new((rings[i][k], rings[i + 1][k], rings[i + 1][j], rings[i][j]))
        f.material_index = MI['cloth_dark'] if random.random() < 0.06 else MI['cloth']
bm.faces.new(list(reversed(rings[0]))).material_index = MI['cloth']
bm.faces.new(rings[-1]).material_index = MI['cloth']
env = new_obj('Envelope', bm, ML)
for f in env.data.polygons: f.use_smooth = False

# exposed frame: longitudinal girders + ring frames standing proud of the cloth
bm = bmesh.new()
for k in range(0, NS, 2):
    a = 2 * math.pi * k / NS
    pts = []
    for i in range(NR + 1):
        t = i / NR; x = LEN / 2 - LEN * t; r = radius(t) + 0.25
        pts.append(Vector((x, r * math.cos(a), ZC + r * math.sin(a))))
    for p, q in zip(pts[:-1], pts[1:]): bar(bm, p, q, 0.28, MI['frame'])
for i in range(3, NR, 4):
    t = i / NR; x = LEN / 2 - LEN * t; r = radius(t) + 0.3
    prev = None
    for k in range(NS + 1):
        a = 2 * math.pi * k / NS
        p = Vector((x, r * math.cos(a), ZC + r * math.sin(a)))
        if prev: bar(bm, prev, p, 0.4, MI['frame'])
        prev = p
# a torn section of cloth with the frame showing (top, aft)
frame = new_obj('Frame', bm, ML)

# gondola / command deck under the envelope: armoured keel with decks and bridge
bm = bmesh.new()
KZ = ZC - R - 1.0
box(bm, (6, 0, KZ - 2.5), (58, 11, 5), MI['hull'])
box(bm, (8, 0, KZ - 6.5), (40, 9, 3), MI['hull'])
box(bm, (28, 0, KZ - 6.0), (8, 8, 4), MI['hull'], Matrix.Rotation(math.radians(-25), 4, 'Y'))   # sloped bow plating
for k in range(14):
    x = -18 + k * 3.4
    box(bm, (x, -5.55, KZ - 2.0), (2.2, 0.1, 1.0), MI['glass']); box(bm, (x, 5.55, KZ - 2.0), (2.2, 0.1, 1.0), MI['glass'])
# bridge with wraparound windows at the bow
box(bm, (32, 0, KZ - 2.2), (6, 9, 3.6), MI['hull'])
box(bm, (35.05, 0, KZ - 1.8), (0.1, 7.5, 1.4), MI['glass'])
# red BoS bands on the keel
for x in (-20, 30):
    box(bm, (x, 0, KZ - 2.5), (1.2, 11.1, 5.05), MI['bos'])
# struts from keel to frame
for x in range(-18, 34, 8):
    for sy in (-1, 1):
        bar(bm, (x, sy * 5.2, KZ), (x, sy * 8.5, ZC - R * 0.66), 0.35, MI['frame'])
# vertibird landing deck aft of the gondola
box(bm, (-30, 0, KZ - 1.0), (16, 14, 0.6), MI['hull'])
for sx in (-1, 1):
    for sy in (-1, 1):
        bar(bm, (-30 + sx * 7, sy * 6.5, KZ - 0.8), (-30 + sx * 7, sy * 6.5, KZ + 0.4), 0.08, MI['frame'])
# engine pods on pylons (4)
for x in (14, -12):
    for sy in (-1, 1):
        py = sy * (R + 6)
        bar(bm, (x, sy * R * 0.8, ZC - R * 0.4), (x, py, ZC - R * 0.4), 0.8, MI['frame'])
        cyl(bm, (x, py, ZC - R * 0.4), 2.2, 9, 16, MI['hull'], Matrix.Rotation(math.radians(90), 4, 'Y'))
        cyl(bm, (x - 4.7, py, ZC - R * 0.4), 1.6, 0.5, 16, MI['frame'], Matrix.Rotation(math.radians(90), 4, 'Y'))
        for b in range(3):   # prop blades
            a = 2 * math.pi * b / 3
            box(bm, (x - 5.1, py + 2.4 * math.cos(a), ZC - R * 0.4 + 2.4 * math.sin(a)), (0.2, 0.6, 4.6), MI['frame'],
                Matrix.Rotation(a + math.pi / 2, 4, 'X'))
# cruciform tail fins
tx = -LEN / 2 + 12
for ang in (0, 90, 180, 270):
    a = math.radians(ang)
    d = Vector((0, math.cos(a), math.sin(a)))
    r0 = radius(0.86)
    root = Vector((tx, 0, ZC)) + d * r0
    tip = root + d * 15
    nrm = Vector((0, -d.z, d.y)) * 0.3
    outline = (root + Vector((8, 0, 0)), root + Vector((-8, 0, 0)), tip + Vector((-9, 0, 0)), tip + Vector((-2, 0, 0)))
    va = [bm.verts.new(p + nrm) for p in outline]; vb = [bm.verts.new(p - nrm) for p in outline]
    bm.faces.new(va).material_index = MI['hull']; bm.faces.new(list(reversed(vb))).material_index = MI['hull']
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((va[j], va[i], vb[i], vb[j])).material_index = MI['hull']
# mooring gear at the nose
cyl(bm, (LEN / 2 + 0.8, 0, ZC), 1.2, 2.0, 12, MI['frame'], Matrix.Rotation(math.radians(90), 4, 'Y'))
gond = new_obj('Gondola', bm, ML)

# name on the flanks and red bands round the envelope
bm = bmesh.new()
for x in (34, -30):
    for k in range(NS):
        a0, a1 = 2 * math.pi * k / NS, 2 * math.pi * (k + 1) / NS
        r = R + 0.08
        p0 = Vector((x, r * math.cos(a0), ZC + r * math.sin(a0))); p1 = Vector((x, r * math.cos(a1), ZC + r * math.sin(a1)))
        d = p1 - p0
        box(bm, (p0 + p1) / 2, (2.0, d.length + 0.05, 0.06), MI['bos'], Matrix.Rotation(math.atan2(d.z, d.y), 4, 'X'))
mark = new_obj('Bands', bm, ML)
names = []
for sy in (-1, 1):
    cu = bpy.data.curves.new('Name', 'FONT'); cu.body = 'VIGILANT'; cu.size = 5.5; cu.extrude = 0.05; cu.align_x = 'CENTER'
    try: cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
    except Exception: pass
    ob = bpy.data.objects.new('Name', cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = (2, sy * (R + 0.15), ZC - 1.5); ob.rotation_euler = (math.radians(90), 0, 0 if sy < 0 else math.pi)
    cu.materials.append(M['bos']); names.append(ob)
# render-only: Big Pink-ish mooring roof
bm = bmesh.new()
box(bm, (LEN / 2 + 14, 0, 0), (28, 28, 2), MI['concrete'])
bar(bm, (LEN / 2 + 6, 0, 1), (LEN / 2 + 2, 0, ZC), 1.0, MI['frame'])
box(bm, (0, 0, -60), (1600, 1600, 2), MI['concrete'])
new_obj('Roof_RENDERONLY', bm, ML)
asset = [env, frame, gond, mark]
print('TRIS', tri_count(asset))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.33, sun_elev=30, sun_rot=210)
sun(30, 210, energy=3.0)
cams = {'side': camera((30, -150, 20), (0, 0, 24), 35), 'below': camera((60, -60, -10), (0, 0, 22), 28)}
for k in (['side'] if QUICK else cams):
    render(cams[k], f'{OUT}/vigilant_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_Vigilant_v2.blend')
