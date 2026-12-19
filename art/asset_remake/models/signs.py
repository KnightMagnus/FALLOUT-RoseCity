"""Union Station tower signs (GO BY TRAIN, UNION STATION) and the Powell's corner marquee. Neon tubes on steel frames; day and night."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/signs'
MODE = args[1] if len(args) > 1 else 'day'
NIGHT = MODE == 'night'
os.makedirs(OUT, exist_ok=True)
random.seed(21)
reset()

def font(*names):
    for n in names:
        for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/liberation', 'C:/Windows/Fonts'):
            p = os.path.join(d, n)
            if os.path.exists(p): return bpy.data.fonts.load(p)
F_BOLD = font('DejaVuSans-Bold.ttf', 'arialbd.ttf')
F_SERIF = font('DejaVuSerif-Bold.ttf', 'LiberationSerif-Bold.ttf')

def neon(name, col, lit):
    return node_mat(name, tuple(c * 0.6 + 0.25 for c in col), rough=0.15, noise_scale=8, dirt=0.25, bump=0,
                    emit=col, emit_strength=(25 if lit else 0.0))
M = dict(
    red=neon('NeonRed', (1.0, 0.10, 0.05), NIGHT), red_dead=neon('NeonRedDead', (1.0, 0.10, 0.05), False),
    yellow=neon('NeonYellow', (1.0, 0.75, 0.15), NIGHT),
    steel=node_mat('Steel', (0.15, 0.15, 0.15), rough=0.5, metal=0.9, noise_scale=1.5, dirt=0.4, rust=0.3),
    brick=node_mat('Brick', (0.36, 0.17, 0.11), rough=0.9, noise_scale=0.6, dirt=0.5),
    stone=node_mat('Stone', (0.55, 0.50, 0.42), rough=0.85, noise_scale=0.6, dirt=0.5),
    box_=node_mat('MarqueeBox', (0.55, 0.10, 0.07), rough=0.5, metal=0.3, noise_scale=0.8, dirt=0.45, rust=0.15, stretch=0.3),
    face=node_mat('MarqueeFace', (0.80, 0.74, 0.58), rough=0.55, noise_scale=0.8, dirt=0.5, rust=0.05, stretch=0.3),
    bulb=node_mat('Bulb', (0.95, 0.85, 0.55), rough=0.1, emit=(1.0, 0.78, 0.4), emit_strength=(25 if NIGHT else 0), bump=0),
    bulb_dead=node_mat('BulbDead', (0.35, 0.32, 0.28), rough=0.2, noise_scale=6, dirt=0.5, bump=0),
    letter=node_mat('LetterRed', (0.45, 0.06, 0.04), rough=0.5, metal=0.2, noise_scale=1.2, dirt=0.4),
    asphalt=node_mat('Street', (0.13, 0.13, 0.13), rough=0.95, noise_scale=0.2, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

def text(body, fnt, loc, rotz, mat, size=1.0, extrude=0.0, bevel=0.0, fill='BOTH', align='CENTER'):
    cu = bpy.data.curves.new(body, 'FONT'); cu.body = body; cu.size = size
    if fnt: cu.font = fnt
    cu.align_x = align; cu.align_y = 'CENTER'; cu.extrude = extrude; cu.bevel_depth = bevel; cu.fill_mode = fill
    ob = bpy.data.objects.new(body, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rotz); cu.materials.append(mat)
    return ob
def fit(ob, width):
    bpy.context.view_layer.update(); s = width / ob.dimensions.x; ob.scale = (s, s, s)

def neon_letters(body, center, rotz, width, height_frame, dead_idx=()):
    """Neon tube letters on a ladder frame, facing the direction rotz looks to."""
    rz = Matrix.Rotation(rotz, 4, 'Z')
    bm = bmesh.new()
    c = Vector(center)
    fwd = rz @ Vector((0, -1, 0)); right = rz @ Vector((1, 0, 0))
    for zz in (-height_frame / 2, height_frame / 2):
        bar(bm, c - right * width / 2 + fwd * -0.3 + Vector((0, 0, zz)), c + right * width / 2 + fwd * -0.3 + Vector((0, 0, zz)), 0.08, MI['steel'])
    for k in range(int(width / 0.8) + 1):
        p = c - right * width / 2 + right * k * 0.8 + fwd * -0.3
        bar(bm, p + Vector((0, 0, -height_frame / 2)), p + Vector((0, 0, height_frame / 2)), 0.06, MI['steel'])
    frame = new_obj(body + '_Frame', bm, ML)
    t = text(body, F_BOLD, tuple(c + fwd * 0.05), rotz, M['red'], bevel=0.035, fill='NONE')
    fit(t, width * 0.96)
    t.data.bevel_depth = 0.035 / t.scale.x
    if dead_idx and NIGHT:
        t.data.materials.append(M['red_dead'])
        for i in dead_idx: t.data.body_format[i].material_index = 1
    return [frame, t]

# ---------- Union Station clock tower (render-only stand-in) with its two signs ----------
TW = 8.0
bm = bmesh.new()
box(bm, (0, 0, 20), (TW, TW, 40), MI['brick'])
box(bm, (0, 0, 40.5), (TW + 0.6, TW + 0.6, 1.0), MI['stone'])
for k in range(4):
    a = k * math.pi / 2
    d = Vector((math.sin(a), -math.cos(a), 0))
    cyl(bm, tuple(d * (TW / 2 + 0.05) + Vector((0, 0, 36))), 2.4, 0.2, 32, MI['stone'], Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
bm2 = bmesh.new(); box(bm2, (0, 0, -0.05), (300, 300, 0.1), MI['asphalt'])
new_obj('Tower_RENDERONLY', bm, ML); new_obj('Street_RENDERONLY', bm2, ML)
objs = []
objs += neon_letters('UNION STATION', (0, -TW / 2 - 0.5, 31.5), 0.0, 7.6, 1.8, dead_idx=(2,))
objs += neon_letters('GO BY TRAIN', (TW / 2 + 0.5, 0, 31.5), math.radians(90), 6.2, 1.8, dead_idx=(7,))

# ---------- Powell's marquee (set beside, render only offset) ----------
PX = 30
bm = bmesh.new()
box(bm, (PX, 0, 2.4), (11.0, 1.0, 3.8), MI['box_'])
box(bm, (PX, -0.52, 2.4), (10.4, 0.05, 3.2), MI['face'])
for k in range(36):
    t_ = k / 36
    for zz in (0.62, 4.18):
        x = PX - 5.3 + 10.6 * t_
        r = random.random()
        if r < 0.1: continue
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.09, matrix=Matrix.Translation((x, -0.56, zz)))
        for f in bm.faces:
            if not f.tag: f.material_index = MI['bulb_dead'] if r < 0.35 else MI['bulb']; f.tag = True
for x in (PX - 4.5, PX + 4.5):
    bar(bm, (x, 0.5, 4.3), (x, 2.5, 4.9), 0.12, MI['steel'])
bm2 = bmesh.new(); box(bm2, (PX, 2.6, 4), (16, 0.4, 8), MI['brick'])
new_obj('PowellsWall_RENDERONLY', bm2, ML)
pw = new_obj('PowellsSign', bm, ML)
t1 = text("POWELL'S", F_SERIF, (PX, -0.6, 3.0), 0, M['letter'], extrude=0.06); fit(t1, 8.6)
t1n = text("POWELL'S", F_SERIF, (PX, -0.7, 3.0), 0, M['red'], bevel=0.03, fill='NONE'); fit(t1n, 8.6); t1n.data.bevel_depth = 0.03 / t1n.scale.x
t2 = text('CITY OF BOOKS', F_BOLD, (PX, -0.6, 1.4), 0, M['letter'], extrude=0.04); fit(t2, 6.4)
t2n = text('CITY OF BOOKS', F_BOLD, (PX, -0.66, 1.4), 0, M['yellow'], bevel=0.02, fill='NONE'); fit(t2n, 6.4); t2n.data.bevel_depth = 0.02 / t2n.scale.x
print('TRIS', tri_count([pw] + [o for o in objs if o.type == 'MESH']))

setup_render((1600, 900), 48 if NIGHT else 40)
if NIGHT:
    world_sky(0.03, sun_elev=-3, sun_rot=250); sun(3, 250, energy=0.1, color=(0.5, 0.6, 1.0))
else:
    world_sky(0.35, sun_elev=30, sun_rot=210); sun(30, 210, energy=3.0)
cams = {'union': camera((14, -22, 26), (0, 0, 31), 40), 'powells': camera((PX + 3, -14, 2.2), (PX, 0, 2.6), 40)}
for k in cams:
    render(cams[k], f'{OUT}/signs_{k}_{MODE}.png')
if not NIGHT:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_Signs_v2.blend')
