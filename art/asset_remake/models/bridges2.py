"""Fremont tied arch (war-broken stub) and St Johns suspension bridge towers.
usage: blender -b --python bridges2.py -- OUT fremont|stjohns"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:]
OUT, WHICH = args[0], args[1]
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(4)
reset()

M = dict(
    white=node_mat('PaintGrey', (0.62, 0.62, 0.60), rough=0.55, metal=0.4, noise_scale=0.5, dirt=0.5, rust=0.12, stretch=0.4),
    green=node_mat('PaintGreen', (0.07, 0.24, 0.16), rough=0.55, metal=0.5, noise_scale=0.6, dirt=0.45, rust=0.12, stretch=0.4),
    steel=node_mat('Steel', (0.14, 0.14, 0.14), rough=0.5, metal=0.9, noise_scale=1.0, dirt=0.4, rust=0.3),
    concrete=node_mat('Concrete', (0.45, 0.43, 0.40), rough=0.9, noise_scale=0.4, dirt=0.6),
    asphalt=node_mat('Deck', (0.14, 0.14, 0.14), rough=0.9, noise_scale=0.3, dirt=0.5),
    water=node_mat('River', (0.03, 0.06, 0.06), rough=0.08, noise_scale=0.05, dirt=0.3, bump=0.05),
    rust=node_mat('RustRaw', (0.30, 0.12, 0.05), rough=0.8, metal=0.5, noise_scale=2, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def box_girder(bm, pts, w, h, mat):
    for a, b in zip(pts[:-1], pts[1:]):
        d = (b - a); L = d.length
        if L < 1e-4: continue
        q = d.normalized().to_track_quat('X', 'Z').to_matrix().to_4x4()
        box(bm, (a + b) / 2, (L + 0.05, w, h), mat, q)

objs = []
if WHICH == 'fremont':
    LEN, W, H = 102.8, 35.4, 31.5
    DECK = 4.0
    BREAK = 0.68                     # fraction of the arch still standing from the west end
    bm = bmesh.new()
    def arch_pt(t, y):
        x = -LEN / 2 + LEN * t
        return Vector((x, y, DECK + 3 + (H - DECK - 4) * (1 - (2 * t - 1) ** 2)))
    ribs = (-W * 0.30, W * 0.30)
    n = 40
    for y in ribs:
        pts = [arch_pt(i / n, y) for i in range(n + 1) if i / n <= BREAK]
        box_girder(bm, pts, 1.6, 2.6, MI['white'])
        # torn end: twisted plates
        e = pts[-1]
        for k in range(3):
            box(bm, e + Vector((0.8, random.uniform(-0.6, 0.6), random.uniform(-1, 1))), (1.6, 0.15, 1.4), MI['rust'],
                Matrix.Rotation(random.uniform(-0.8, 0.8), 4, 'Y') @ Matrix.Rotation(random.uniform(-0.5, 0.5), 4, 'Z'))
    # lateral bracing between ribs
    for i in range(0, n, 2):
        t0, t1 = i / n, (i + 2) / n
        if t1 > BREAK: break
        a0, a1 = arch_pt(t0, ribs[0]), arch_pt(t1, ribs[0]); b0, b1 = arch_pt(t0, ribs[1]), arch_pt(t1, ribs[1])
        bar(bm, a0, b0, 0.5, MI['white']); bar(bm, a0, b1, 0.35, MI['white']); bar(bm, b0, a1, 0.35, MI['white'])
    # tie girders + double deck
    for y in ribs:
        box_girder(bm, [Vector((-LEN / 2, y, DECK)), Vector((LEN / 2 * (2 * BREAK - 1) + 6, y, DECK))], 1.4, 2.4, MI['white'])
    xb = -LEN / 2 + LEN * BREAK + 6
    box(bm, ((-LEN / 2 + xb) / 2, 0, DECK + 1.3), (xb + LEN / 2, W * 0.66, 0.6), MI['asphalt'])
    box(bm, ((-LEN / 2 + xb) / 2, 0, DECK - 1.4), (xb + LEN / 2, W * 0.66, 0.6), MI['asphalt'])
    # broken deck edge: dangling slab
    box(bm, (xb + 3.0, 2, DECK - 3.5), (7, W * 0.5, 0.6), MI['asphalt'], Matrix.Rotation(math.radians(-38), 4, 'Y'))
    # hangers: some intact, some snapped and dangling
    for i in range(1, n):
        t = i / n
        if t > BREAK + 0.02: break
        for y in ribs:
            top = arch_pt(t, y)
            bot = Vector((top.x, y, DECK + 1.2))
            if random.random() < 0.15:
                bar(bm, top, top.lerp(bot, random.uniform(0.3, 0.7)) + Vector((random.uniform(-1, 1), 0, 0)), 0.12, MI['steel'])
            else:
                bar(bm, top, bot, 0.14, MI['steel'])
    # west pier
    box(bm, (-LEN / 2 + 2, 0, -1), (6, W * 0.8, 10), MI['concrete'])
    ob = new_obj('FremontArch', bm, ML); objs.append(ob)
    cams = {'river': camera((40, -110, 8), (-5, 0, 16), 30), 'under': camera((30, -22, 2), (-10, 0, 20), 22)}
else:
    LEN, W, H = 115.5, 32.3, 67.2
    TW = 8.0
    DECK = 12.0
    bm = bmesh.new()
    txs = (-LEN / 2 + 14, LEN / 2 - 14)
    def gothic_arch(bm, x, y0, y1, z0, h, mat):
        # pointed arch between two legs, built from short girders
        cx = (y0 + y1) / 2; r = (y1 - y0)
        pts_l, pts_r = [], []
        for k in range(9):
            a = math.radians(90 * k / 8 * 0.66)
            pts_l.append(Vector((x, y0 + r * (1 - math.cos(a)), z0 + r * math.sin(a) * (h / r))))
            pts_r.append(Vector((x, y1 - r * (1 - math.cos(a)), z0 + r * math.sin(a) * (h / r))))
        box_girder(bm, pts_l, 0.9, 0.9, mat); box_girder(bm, pts_r, 0.9, 0.9, mat)
        bar(bm, pts_l[-1], pts_r[-1], 0.9, mat)
    for tx in txs:
        legs = []
        for sy in (-1, 1):
            y = sy * W * 0.38
            # tapered leg (two plates) with vertical ribs
            for sx in (-1, 1):
                bar(bm, (tx + sx * 1.6, y, 0), (tx + sx * 0.9, y * 0.92, H - 5), 1.0, MI['green'])
            # spire
            p0 = Vector((tx, y * 0.92, H - 5))
            bar(bm, p0, p0 + Vector((0, 0, 5)), 0.7, MI['green'])
            cyl(bm, p0 + Vector((0, 0, 5.4)), 0.25, 1.2, 8, MI['green'])
            legs.append(y)
        # stacked gothic arches between the legs
        for z0, h in ((DECK + 4, 14), (DECK + 22, 12), (DECK + 38, 10), (H - 12, 6)):
            for sx in (-1, 1):
                gothic_arch(bm, tx + sx * 1.2, -W * 0.36, W * 0.36, z0, h, MI['green'])
        # lattice in the leg faces
        for sy in (-1, 1):
            y = sy * W * 0.37
            for k in range(14):
                z0 = k * (H - 6) / 14; z1 = (k + 1) * (H - 6) / 14
                bar(bm, (tx - 1.4, y, z0), (tx + 1.4, y, z1), 0.25, MI['green'])
        # saddles
        for sy in (-1, 1):
            box(bm, (tx, sy * W * 0.35, H - 4.2), (3.0, 1.6, 1.2), MI['steel'])
        box(bm, (tx, 0, -1), (TW + 4, W + 2, 4), MI['concrete'])
    # main cables: catenary between towers, back-stays to the ends
    def cable(p0, p1, sag, segs=24):
        pts = []
        for i in range(segs + 1):
            t = i / segs
            p = p0.lerp(p1, t); p.z -= sag * 4 * t * (1 - t)
            pts.append(p)
        return pts
    hangers = []
    for sy in (-1, 1):
        y = sy * W * 0.35
        a = Vector((txs[0], y, H - 3.6)); b = Vector((txs[1], y, H - 3.6))
        main = cable(a, b, H - 3.6 - DECK - 4)
        for p, q in zip(main[:-1], main[1:]): bar(bm, p, q, 0.6, MI['steel'])
        for e, t in ((Vector((-LEN / 2, y, DECK + 1)), a), (Vector((LEN / 2, y, DECK + 1)), b)):
            side = cable(e, t, 3.0, 10)
            for p, q in zip(side[:-1], side[1:]): bar(bm, p, q, 0.6, MI['steel'])
        for p in main[1:-1]:
            bar(bm, p, Vector((p.x, y, DECK + 1.0)), 0.08, MI['steel'])
    # deck and stiffening truss
    box(bm, (0, 0, DECK), (LEN, W * 0.62, 0.7), MI['asphalt'])
    for sy in (-1, 1):
        y = sy * W * 0.33
        a = Vector((-LEN / 2, y, DECK + 0.4)); b = Vector((LEN / 2, y, DECK + 0.4))
        n = 40
        for i in range(n):
            p0, p1 = a.lerp(b, i / n), a.lerp(b, (i + 1) / n)
            bar(bm, p0 + Vector((0, 0, 3)), p1 + Vector((0, 0, 3)), 0.35, MI['green'])
            bar(bm, p0, p1, 0.35, MI['green'])
            bar(bm, p0, p1 + Vector((0, 0, 3)), 0.2, MI['green'])
            bar(bm, p0, p0 + Vector((0, 0, 3)), 0.2, MI['green'])
    ob = new_obj('StJohnsBridge', bm, ML); objs.append(ob)
    cams = {'river': camera((95, -150, 6), (0, 0, 30), 32), 'tower': camera((-30, -50, 14), (-44, 0, 45), 28)}

bm = bmesh.new(); box(bm, (0, 0, -1.0), (900, 900, 0.2), MI['water'])
new_obj('River_RENDERONLY', bm, ML)
print('TRIS', tri_count(objs))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.33, sun_elev=28, sun_rot=225)
sun(28, 225, energy=3.2)
for k in (['river'] if QUICK else cams):
    render(cams[k], f'{OUT}/{WHICH}_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_{WHICH}_v2.blend')
