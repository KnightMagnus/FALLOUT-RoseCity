"""Faction kit: hanging banner on a pipe pole (one mesh, six textures), scrap checkpoint barricade with the
faction colour stripe, and a wall-hung tattered flag.  Lineup render of all six factions.
Args: -- OUT EMBLEM_DIR"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/fkit'
EMB = args[1] if len(args) > 1 else '/home/user/out/emblems'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(5)
reset()

FACTIONS = [('RoseAccord', (0.60, 0.08, 0.12)), ('FreeCoop', (0.55, 0.38, 0.08)), ('Bridgeburners', (0.85, 0.30, 0.04)),
            ('Loowit', (0.10, 0.22, 0.10)), ('Compact', (0.10, 0.16, 0.30)), ('FortVancouver', (0.50, 0.04, 0.04))]

def cloth_mat(key):
    m = bpy.data.materials.new('Banner_' + key); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(f'{EMB}/banner_{key}.png')
    nt.links.new(tex.outputs['Color'], b.inputs['Base Color']); nt.links.new(tex.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.95
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.3
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    return m

M = dict(
    pipe=node_mat('Pipe', (0.20, 0.19, 0.18), rough=0.6, metal=0.9, noise_scale=3, dirt=0.5, rust=0.0),
    sheet=node_mat('SheetMetal', (0.30, 0.30, 0.29), rough=0.55, metal=0.8, noise_scale=2, dirt=0.5, rust=0.0),
    sandbag=node_mat('Sandbag', (0.40, 0.35, 0.25), rough=0.95, noise_scale=12, dirt=0.4, bump=0.4),
    tire=node_mat('Tire', (0.03, 0.03, 0.03), rough=0.8, dirt=0.2),
    wood=node_mat('Plank', (0.35, 0.25, 0.15), rough=0.85, noise_scale=10, dirt=0.5),
    ground=node_mat('Ground', (0.22, 0.21, 0.19), rough=0.95, noise_scale=3, dirt=0.4),
)
PAINT = {k: node_mat('Paint_' + k, c, rough=0.7, noise_scale=5, dirt=0.55) for k, c in FACTIONS}

def banner_pole(key, x):
    mats = list(M.values()) + [PAINT[key], cloth_mat(key)]
    MI = {k: i for i, k in enumerate(M)}; PI = len(M); CI = len(M) + 1
    bm = bmesh.new()
    cyl(bm, (x, 0, 2.3), 0.05, 4.6, 10, MI['pipe'])
    bar(bm, (x - 0.05, 0, 4.4), (x + 0.95, 0, 4.4), 0.035, MI['pipe'])
    bar(bm, (x, 0, 3.9), (x + 0.5, 0, 4.4), 0.025, MI['pipe'])
    cyl(bm, (x, 0, 0.12), 0.32, 0.24, 6, MI['tire'])                       # tire base
    cyl(bm, (x, 0, 0.12), 0.18, 0.26, 6, MI['sandbag'])
    # banner: 0.9 x 1.8 grid with gentle sag and wave, hangs from crossbar
    nx, nz = 8, 16; Wd, Hh = 0.86, 1.72
    vs = []
    for j in range(nz + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / nz
            px = x + 0.06 + u * Wd
            pz = 4.36 - v * Hh
            py = 0.06 * math.sin(u * 4.0 + v * 2.5 + x) * v + 0.04 * v * v
            row.append(bm.verts.new((px, py, pz)))
        vs.append(row)
    uv = bm.loops.layers.uv.new()
    for j in range(nz):
        for i in range(nx):
            f = bm.faces.new((vs[j][i], vs[j + 1][i], vs[j + 1][i + 1], vs[j][i + 1])); f.material_index = CI; f.smooth = True
            for l, (a, b) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                l[uv].uv = (a / nx, 1 - b / nz)
    return new_obj('BannerPole_' + key, bm, mats)

def barricade(key, x, y):
    mats = list(M.values()) + [PAINT[key]]
    MI = {k: i for i, k in enumerate(M)}; PI = len(M)
    bm = bmesh.new()
    # sandbag courses
    for row in range(3):
        for k in range(7):
            bx = x - 1.7 + k * 0.55 + (0.27 if row % 2 else 0)
            box(bm, (bx, y, 0.13 + row * 0.24), (0.52, 0.34, 0.24), MI['sandbag'], rot=Matrix.Rotation(random.uniform(-0.08, 0.08), 4, 'Z'))
    # sheet-metal shield panels on posts, one painted with the faction stripe
    for k, ox in enumerate((-1.2, 0.0, 1.2)):
        tilt = Matrix.Rotation(random.uniform(-0.06, 0.06), 4, 'Y')
        box(bm, (x + ox, y - 0.25, 1.15), (1.15, 0.04, 1.2), MI['sheet'], rot=tilt)
        box(bm, (x + ox, y - 0.28, 1.15), (1.15, 0.01, 0.26), PI, rot=tilt)
        bar(bm, (x + ox - 0.5, y - 0.2, 0), (x + ox - 0.5, y - 0.2, 1.8), 0.04, MI['pipe'])
        bar(bm, (x + ox + 0.5, y - 0.2, 0), (x + ox + 0.5, y - 0.2, 1.8), 0.04, MI['pipe'])
    # firing slit plank + tire stack
    box(bm, (x, y - 0.3, 1.82), (3.6, 0.1, 0.12), MI['wood'])
    for t in range(3):
        cyl(bm, (x + 2.3, y, 0.15 + t * 0.26), 0.36, 0.25, 12, MI['tire'])
    return new_obj('Barricade_' + key, bm, mats)

objs = []
for i, (key, col) in enumerate(FACTIONS):
    x = (i - 2.5) * 5.2
    objs.append(banner_pole(key, x + 1.6))
    objs.append(barricade(key, x, -1.2))
bm = bmesh.new(); box(bm, (0, 0, -0.1), (80, 40, 0.2), 6); new_obj('Ground_RENDERONLY', bm, list(M.values()))
print('TRIS pole', tri_count([objs[0]]), 'barricade', tri_count([objs[1]]))

setup_render((1280, 720) if QUICK else (1800, 760), 10 if QUICK else 40)
world_sky(0.30, sun_elev=25, sun_rot=160); sun(25, 160, energy=3.0)
cams = {'lineup': camera((-17, -13, 2.6), (-2, 0, 2.2), 26), 'close': camera((-11.5, -6.2, 2.4), (-10.2, 0, 3.0), 30)}
for k in (['lineup'] if QUICK else cams):
    render(cams[k], f'{OUT}/factionkit_{k}.png')
if not QUICK: bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_FactionKit_v1.blend')
