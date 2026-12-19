"""Vertical-lift bridge towers (Hawthorne, Steel) as riveted lattice trusses with sheaves, counterweights and operator house.
usage: blender -b --python lifttowers.py -- OUT hawthorne|steel [raised|destroyed]"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:]
OUT, WHICH = args[0], args[1]
STATE = args[2] if len(args) > 2 else 'normal'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(3)
reset()

if WHICH == 'hawthorne':
    P = dict(span=43.3, depth=17.4, tw=6.0, H=60.0, roof=5.0, paint=(0.10, 0.28, 0.15), trim=(0.55, 0.08, 0.06), crossgirder=False)
else:
    P = dict(span=37.9, depth=30.0, tw=7.5, H=58.0, roof=0.0, paint=(0.05, 0.05, 0.055), trim=(0.22, 0.22, 0.22), crossgirder=True)

M = dict(
    paint=node_mat('Paint', P['paint'], rough=0.55, metal=0.5, noise_scale=0.6, dirt=0.45, rust=0.18, stretch=0.4),
    trim=node_mat('Trim', P['trim'], rough=0.5, metal=0.4, noise_scale=0.8, dirt=0.4, rust=0.15),
    steel=node_mat('Steel', (0.15, 0.15, 0.15), rough=0.5, metal=0.9, noise_scale=1.0, dirt=0.4, rust=0.35),
    concrete=node_mat('Concrete', (0.45, 0.43, 0.40), rough=0.9, noise_scale=0.4, dirt=0.6),
    glass=node_mat('Glass', (0.08, 0.10, 0.10), rough=0.1, noise_scale=1, dirt=0.4, bump=0),
    water=node_mat('River', (0.03, 0.06, 0.06), rough=0.08, noise_scale=0.05, dirt=0.3, bump=0.05),
    asphalt=node_mat('Deck', (0.14, 0.14, 0.14), rough=0.9, noise_scale=0.3, dirt=0.5),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def lattice_face(bm, a0, a1, b0, b1, nseg, w_leg, w_brace, mat):
    """a0->a1 and b0->b1 are two legs (bottom->top); Warren bracing between them."""
    pa = [a0.lerp(a1, i / nseg) for i in range(nseg + 1)]
    pb = [b0.lerp(b1, i / nseg) for i in range(nseg + 1)]
    for i in range(nseg + 1):
        bar(bm, pa[i], pb[i], w_brace * 1.3, mat)
    for i in range(nseg):
        if i % 2 == 0: bar(bm, pa[i], pb[i + 1], w_brace, mat)
        else: bar(bm, pb[i], pa[i + 1], w_brace, mat)
        # secondary X lacing for a riveted look
        m0 = pa[i].lerp(pb[i], 0.5); m1 = pa[i + 1].lerp(pb[i + 1], 0.5)
        bar(bm, m0, m1, w_brace * 0.6, mat)

def tower(bm, cx, broken=False):
    tw, d, H = P['tw'], P['depth'], P['H']
    legs = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            b = Vector((cx + sx * tw / 2, sy * d / 2, 0))
            t = Vector((cx + sx * tw / 2 * 0.92, sy * d / 2 * 0.96, H))
            legs.append((b, t))
    # legs: built-up box members
    for b, t in legs:
        if broken and b.x > cx and b.y > 0:
            k = b.lerp(t, 0.45)
            bar(bm, b, k, 0.9, MI['paint'])
            bar(bm, k, k + Vector((2.5, 1.0, -6.0)), 0.9, MI['paint'])    # snapped leg folding outward
            continue
        bar(bm, b, t, 0.9, MI['paint'])
        box(bm, (b.x, b.y, 1.0), (2.2, 2.2, 2.0), MI['concrete'])
    nseg = 14
    order = [(0, 1), (2, 3), (0, 2), (1, 3)]   # faces: x- , x+, y-, y+
    for i0, i1 in order:
        a0, a1 = legs[i0]; b0, b1 = legs[i1]
        if broken and (i0, i1) in ((2, 3), (1, 3)):
            # upper half of the river-side faces gone
            lattice_face(bm, a0, a0.lerp(a1, 0.45), b0, b0.lerp(b1, 0.45), 6, 0.9, 0.35, MI['paint'])
            continue
        lattice_face(bm, a0, a1, b0, b1, nseg, 0.9, 0.35, MI['paint'])
    if broken:
        return
    # top: machinery deck, sheaves, operator house, roof
    box(bm, (cx, 0, H + 0.4), (tw * 1.08, d * 1.02, 0.8), MI['trim'])
    for sy in (-1, 1):
        y = sy * (d / 2 - 2.0)
        for sx_ in (-1, 1):
            wheel = Matrix.Rotation(math.radians(90), 4, 'Y')
            cyl(bm, (cx + sx_ * 0.9, y, H + 3.2), 2.4, 0.35, 28, MI['steel'], wheel)
            cyl(bm, (cx + sx_ * 0.9, y, H + 3.2), 0.5, 0.8, 12, MI['trim'], wheel)
        box(bm, (cx, y, H + 1.4), (2.6, 1.0, 1.4), MI['steel'])
        # counterweight hanging inside the tower on cables
        cwz = H * (0.70 if STATE != 'raised' else 0.25)
        box(bm, (cx - 1.6, y, cwz), (1.4, 3.2, 7.0), MI['concrete'])
        for k in (-1, 0, 1):
            bar(bm, (cx - 1.6, y + k * 0.9, cwz + 3.5), (cx - 1.6, y + k * 0.9, H + 3.2), 0.06, MI['steel'])
    # operator house at mid height facing the span
    box(bm, (cx - math.copysign(tw / 2 + 1.4, cx), 0, H * 0.42), (2.8, 6.0, 3.0), MI['trim'])
    box(bm, (cx - math.copysign(tw / 2 + 2.82, cx), 0, H * 0.42 + 0.3), (0.05, 5.0, 1.2), MI['glass'])
    if P['roof'] > 0:
        # pyramidal hip roof with finials (Hawthorne)
        r0 = H + 0.8
        bmesh_pyr(bm, (cx, 0, r0), tw * 1.0, d * 0.98, P['roof'], MI['trim'])
        for sy in (-1, 0, 1):
            cyl(bm, (cx, sy * d * 0.33, r0 + P['roof'] * (1 - abs(sy) * 0.35) + 0.9), 0.15, 1.8, 8, MI['paint'])
    else:
        # flat top with lattice parapet (Steel)
        for sy in (-1, 1):
            box(bm, (cx, sy * d / 2, H + 2.2), (tw, 0.4, 3.6), MI['paint'])

def bmesh_pyr(bm, base, wx, wy, h, mat):
    x, y, z = base
    v = [bm.verts.new((x + sx * wx / 2, y + sy * wy / 2, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    r0 = bm.verts.new((x, y - wy * 0.3, z + h)); r1 = bm.verts.new((x, y + wy * 0.3, z + h))
    for f in ((v[0], v[1], r0), (v[1], v[2], r1, r0), (v[2], v[3], r1), (v[3], v[0], r0, r1), (v[3], v[2], v[1], v[0])):
        bm.faces.new(f).material_index = mat

bm = bmesh.new()
cxs = (-P['span'] / 2 + P['tw'] / 2, P['span'] / 2 - P['tw'] / 2)
tower(bm, cxs[0])
tower(bm, cxs[1], broken=(STATE == 'destroyed'))
if P['crossgirder'] and STATE != 'destroyed':
    for sy in (-1, 1):
        a = Vector((cxs[0], sy * P['depth'] / 2, P['H'] - 2)); b = Vector((cxs[1], sy * P['depth'] / 2, P['H'] - 2))
        lattice_face(bm, a, b, a + Vector((0, 0, -4)), b + Vector((0, 0, -4)), 10, 0.6, 0.3, MI['paint'])
towers = new_obj(WHICH.capitalize() + 'Towers', bm, ML)

# lift span (separate object; shows raised / lowered)
bm = bmesh.new()
L = cxs[1] - cxs[0] - P['tw'] - 0.6
z0 = 9.0 if STATE != 'raised' else P['H'] * 0.62
box(bm, (0, 0, z0), (L, P['depth'] * 0.86, 0.6), MI['asphalt'])
for sy in (-1, 1):
    y = sy * P['depth'] * 0.43
    a = Vector((-L / 2, y, z0 + 0.3)); b = Vector((L / 2, y, z0 + 0.3))
    # Pratt truss with polygonal top chord
    n = 8
    tops = []
    for i in range(n + 1):
        t = i / n
        hh = 2.0 + 5.0 * math.sin(math.pi * t) ** 0.6
        tops.append(a.lerp(b, t) + Vector((0, 0, hh)))
    for i in range(n):
        bar(bm, a.lerp(b, i / n), a.lerp(b, (i + 1) / n), 0.6, MI['paint'])
        bar(bm, tops[i], tops[i + 1], 0.6, MI['paint'])
        bar(bm, a.lerp(b, i / n), tops[i], 0.35, MI['paint'])
        if i < n / 2: bar(bm, tops[i], a.lerp(b, (i + 1) / n), 0.3, MI['paint'])
        else: bar(bm, a.lerp(b, i / n), tops[i + 1], 0.3, MI['paint'])
    bar(bm, a.lerp(b, 1), tops[n], 0.35, MI['paint'])
span = new_obj('LiftSpan', bm, ML)
if STATE == 'destroyed':
    span.rotation_euler = (0, math.radians(14), math.radians(4)); span.location = (4, 0, -6)

# approach decks + river + piers (render only)
bm = bmesh.new()
box(bm, (0, 0, -1.0), (600, 600, 0.2), MI['water'])
for sx in (-1, 1):
    box(bm, (sx * (P['span'] / 2 + 40), 0, 9.0), (80, P['depth'] * 0.86, 0.6), MI['asphalt'])
    box(bm, (sx * (P['span'] / 2 - P['tw'] / 2), 0, -0.5), (P['tw'] + 4, P['depth'] + 4, 1.5), MI['concrete'])
new_obj('Approaches_RENDERONLY', bm, ML)

print('TRIS towers', tri_count([towers]), 'span', tri_count([span]))
setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.33, sun_elev=28, sun_rot=225)
sun(28, 225, energy=3.2)
cams = {'river': camera((80, -110, 12), (0, 0, 33), 30), 'deck': camera((-55, -4, 11), (0, 0, 32), 26)}
for k in (['river'] if QUICK else cams):
    render(cams[k], f'{OUT}/{WHICH}_{STATE}_{k}.png')
if not QUICK and STATE == 'normal':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_{WHICH}Towers_v2.blend')
