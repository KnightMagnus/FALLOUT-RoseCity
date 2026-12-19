"""Benson Bubbler, four-bowl. Lathe-built bronze with verdigris; running-water variant."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/bub'
os.makedirs(OUT, exist_ok=True)
reset()

def verdigris(name):
    m = node_mat(name, (0.30, 0.20, 0.10), rough=0.35, metal=1.0, noise_scale=18, dirt=0.75, dirt_col=(0.18, 0.42, 0.36), bump=0.3)
    return m
M = dict(bronze=verdigris('BronzeVerdigris'),
         water=node_mat('Water', (0.8, 0.9, 1.0), rough=0.02, transmission=1.0, bump=0),
         granite=node_mat('Granite', (0.40, 0.39, 0.37), rough=0.8, noise_scale=40, dirt=0.4),
         brick=node_mat('Pavers', (0.36, 0.20, 0.14), rough=0.9, noise_scale=2, dirt=0.5))
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def lathe(bm, profile, center=(0, 0, 0), segs=32, mat=0, flutes=0, flute_depth=0.0):
    """profile: list of (r, z), bottom to top."""
    cx, cy, cz = center
    rings = []
    for (r, z) in profile:
        ring = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            rr = r * (1 - flute_depth * (0.5 + 0.5 * math.cos(a * flutes))) if flutes else r
            ring.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + z)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            j = (k + 1) % segs
            f = bm.faces.new((rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k])); f.material_index = mat; f.smooth = True
    for ring, rev in ((rings[0], True), (rings[-1], False)):
        if ring and (profile[0][0] > 0 if rev else profile[-1][0] > 0):
            f = bm.faces.new(list(reversed(ring)) if rev else ring); f.material_index = mat; f.smooth = True

bm = bmesh.new()
B = MI['bronze']
# flared base, fluted shaft, collar
lathe(bm, [(0.30, 0.0), (0.30, 0.04), (0.26, 0.06), (0.22, 0.10), (0.17, 0.16), (0.14, 0.22), (0.13, 0.26)], segs=40, mat=B)
lathe(bm, [(0.115, 0.26), (0.105, 0.45), (0.10, 0.70), (0.10, 0.74)], segs=48, mat=B, flutes=12, flute_depth=0.08)
lathe(bm, [(0.12, 0.74), (0.14, 0.76), (0.14, 0.79), (0.11, 0.81)], segs=40, mat=B)
# four bowls on curved arms
for q in range(4):
    a = math.pi / 4 + q * math.pi / 2
    d = Vector((math.cos(a), math.sin(a), 0))
    c = d * 0.30 + Vector((0, 0, 0.80))
    lathe(bm, [(0.0, -0.08), (0.05, -0.075), (0.10, -0.045), (0.13, 0.0), (0.145, 0.03), (0.15, 0.045), (0.135, 0.045),
               (0.125, 0.025), (0.09, -0.02), (0.0, -0.035)], center=tuple(c), segs=32, mat=B)
    # arm from the collar to under the bowl
    p0 = d * 0.09 + Vector((0, 0, 0.77)); p1 = d * 0.22 + Vector((0, 0, 0.73)); p2 = d * 0.30 + Vector((0, 0, 0.72))
    for pa, pb in ((p0, p1), (p1, p2)):
        L = (pb - pa).length; mid = (pa + pb) / 2
        rot = (pb - pa).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        cyl(bm, mid, 0.022, L, 12, B, rot)
    # bubbler nozzle in the bowl
    lathe(bm, [(0.022, 0.0), (0.02, 0.05), (0.014, 0.075), (0.008, 0.08)], center=tuple(c + Vector((0, 0, -0.03))), segs=12, mat=B)
# top cap and finial
lathe(bm, [(0.11, 0.81), (0.13, 0.84), (0.13, 0.87), (0.10, 0.90), (0.06, 0.94), (0.05, 0.98), (0.07, 1.00), (0.075, 1.03),
           (0.05, 1.06), (0.03, 1.08), (0.035, 1.10), (0.0, 1.12)], segs=32, mat=B)
bub = new_obj('BensonBubbler', bm, ML)

# water jets (variant)
jets = []
for q in range(4):
    a = math.pi / 4 + q * math.pi / 2
    d = Vector((math.cos(a), math.sin(a), 0))
    c = d * 0.30 + Vector((0, 0, 0.85))
    cu = bpy.data.curves.new('Jet', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.006; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); n = 10; sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1)
        p = c + Vector((0, 0, 0.07 * math.sin(t * math.pi))) + d * (-0.06 * t)
        sp.points[i].co = (p.x, p.y, p.z, 1)
    ob = bpy.data.objects.new('Jet', cu); bpy.context.scene.collection.objects.link(ob); cu.materials.append(M['water'])
    jets.append(ob)

bm = bmesh.new(); box(bm, (0, 0, -0.05), (8, 8, 0.1), MI['brick'])
lathe(bm, [(0.34, -0.02), (0.34, 0.02), (0.0, 0.02)], segs=32, mat=MI['granite'])
new_obj('Ground_RENDERONLY', bm, ML)
print('TRIS', tri_count([bub]))
setup_render((1400, 1400), 48)
world_sky(0.35, sun_elev=40, sun_rot=210)
sun(40, 210, energy=3.0)
for k, (loc, tgt, lens) in {'three_quarter': ((1.6, -1.9, 1.35), (0, 0, 0.62), 50),
                            'close': ((0.75, -0.75, 1.15), (0.1, -0.1, 0.84), 50)}.items():
    render(camera(loc, tgt, lens), f'{OUT}/bubbler_{k}.png')
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_BensonBubbler_v2.blend')
