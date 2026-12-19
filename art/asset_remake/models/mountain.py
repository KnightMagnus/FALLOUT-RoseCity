import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:]
SRC, NAME, OUT, MODE = args[0], args[1], args[2], (args[3] if len(args) > 3 else 'steam')
HEIGHT = float(os.environ.get('MTN_HEIGHT', '101.8'))   # game height, same as current mesh
EXAG = float(os.environ.get('MTN_EXAG', '1.5'))
VIEW_AZ = float(os.environ.get('MTN_VIEW_AZ', '290'))    # compass bearing from mountain to the viewer (Portland)
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
reset()

grid = np.load(f'{SRC}/{NAME}_grid.npy')
width_m, relief = np.load(f'{SRC}/{NAME}_meta.npy')
vs = HEIGHT / relief
hs = vs / EXAG
W = width_m * hs
N = grid.shape[0]

# ---------------- terrain mesh ----------------
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UVMap')
verts = []
for j in range(N):
    row = []
    for i in range(N):
        x = (i / (N - 1) - 0.5) * W
        y = (0.5 - j / (N - 1)) * W          # row 0 is north
        row.append(bm.verts.new((x, y, float(grid[j, i]) * vs)))
    verts.append(row)
for j in range(N - 1):
    for i in range(N - 1):
        cxn, cyn = (i + 0.5) / (N - 1) * 2 - 1, (j + 0.5) / (N - 1) * 2 - 1
        if cxn * cxn + cyn * cyn > 1.0:
            continue          # trim the square corners: the edge ring is already at z 0
        f = bm.faces.new((verts[j + 1][i], verts[j + 1][i + 1], verts[j][i + 1], verts[j][i]))
        for lp in f.loops:
            v = lp.vert.co
            lp[uv].uv = (v.x / W + 0.5, v.y / W + 0.5)
        f.smooth = True
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
terrain = new_obj(NAME, bm)

m = bpy.data.materials.new(NAME + '_mat'); m.use_nodes = True
nt = m.node_tree; p = nt.nodes['Principled BSDF']
td = nt.nodes.new('ShaderNodeTexImage'); td.image = bpy.data.images.load(f'{SRC}/{NAME}_d.png')
tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(f'{SRC}/{NAME}_n.png'); tn.image.colorspace_settings.name = 'Non-Color'
nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = 1.0
nt.links.new(td.outputs['Color'], p.inputs['Base Color'])
nt.links.new(tn.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
p.inputs['Roughness'].default_value = 0.85
terrain.data.materials.append(m)

# summit + vent
jj, ii = np.unravel_index(grid.argmax(), grid.shape)
sx, sy = (ii / (N - 1) - 0.5) * W, (0.5 - jj / (N - 1)) * W
vent_off = Vector((0, -float(os.environ.get('MTN_VENT_S', '700')) * hs, 0))   # metres south of the summit
vx, vy = sx + vent_off.x, sy + vent_off.y
vi = int(round((vx / W + 0.5) * (N - 1))); vj = int(round((0.5 - vy / W) * (N - 1)))
vz = float(grid[vj, vi]) * vs

# ---------------- plume: crossed alpha cards (game-ready approach) ----------------
def smoke_tex(name, w=256, h=1024, seed=1):
    rng = np.random.default_rng(seed)
    def up(a, ww, hh):
        from numpy import interp
        ys = np.linspace(0, a.shape[0] - 1, hh); xs = np.linspace(0, a.shape[1] - 1, ww)
        a1 = np.array([np.interp(xs, np.arange(a.shape[1]), r) for r in a])
        return np.array([np.interp(ys, np.arange(a.shape[0]), c) for c in a1.T]).T
    n = np.zeros((h, w))
    amp = 1; tot = 0
    for o in range(6):
        res = 3 * 2 ** o
        n += amp * up(rng.standard_normal((res * 4 + 1, res + 1)), w, h); tot += amp; amp *= 0.55
    n /= tot
    yy, xx = np.mgrid[0:h, 0:w]
    t = 1 - yy / (h - 1)              # 0 bottom .. 1 top (image rows go top-down)
    t = t[::-1] if False else t
    halfw = 0.18 + 0.30 * t ** 0.6
    prof = np.exp(-((xx / (w - 1) - 0.5) / halfw) ** 2 * 2.2)
    edge = np.clip((0.5 - np.abs(xx / (w - 1) - 0.5)) / 0.15, 0, 1)
    a = np.clip(prof * (0.85 + n * 0.9) - 0.05, 0, 1) * edge * np.clip((1 - t) / 0.45, 0, 1) ** 1.5 * np.clip(t / 0.03, 0, 1)
    img = bpy.data.images.new(name, w, h, alpha=True)
    px = np.zeros((h, w, 4), np.float32)
    shade = np.clip(0.75 + n * 0.6, 0.4, 1.1)
    px[..., 0] = px[..., 1] = px[..., 2] = shade
    px[..., 3] = a
    img.pixels.foreach_set(px[::-1].ravel())   # blender stores bottom row first
    img.pack()
    return img

def plume(kind):
    if kind == 'ash':
        col, height, width, lean, dens = (0.30, 0.27, 0.25), HEIGHT * 3.2, HEIGHT * 2.0, HEIGHT * 1.4, 1.0
    else:
        col, height, width, lean, dens = (0.97, 0.97, 0.95), HEIGHT * 1.7, HEIGHT * 0.75, HEIGHT * 1.1, 0.95
    img = smoke_tex('Smoke_' + kind, seed=4 if kind == 'ash' else 2)
    mat = bpy.data.materials.new('Plume_' + kind); mat.use_nodes = True
    mat.blend_method = 'BLEND' if hasattr(mat, 'blend_method') else None
    nt = mat.node_tree; p = nt.nodes['Principled BSDF']
    ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1.0
    nt.links.new(ti.outputs['Color'], mix.inputs[6]); mix.inputs[7].default_value = (*col, 1)
    nt.links.new(mix.outputs[2], p.inputs['Base Color'])
    am = nt.nodes.new('ShaderNodeMath'); am.operation = 'MULTIPLY'; am.inputs[1].default_value = dens
    nt.links.new(ti.outputs['Alpha'], am.inputs[0]); nt.links.new(am.outputs[0], p.inputs['Alpha'])
    p.inputs['Roughness'].default_value = 1.0
    p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = 1.1 if kind != 'ash' else 0.1
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    rows = 8
    for k in range(4):
        a = math.radians(45 * k)
        d = Vector((math.cos(a), math.sin(a), 0))
        ring = []
        for r in range(rows + 1):
            t = r / rows
            c = Vector((vx, vy, vz - 2)) + Vector((lean * t ** 1.6, lean * 0.15 * t ** 2, height * t))
            w = width * (0.12 + 0.88 * t ** 0.7) / 2
            ring.append((bm.verts.new(c - d * w), bm.verts.new(c + d * w), t))
        for r in range(rows):
            (a0, b0, t0), (a1, b1, t1) = ring[r], ring[r + 1]
            f = bm.faces.new((a0, b0, b1, a1))
            for lp, uvv in zip(f.loops, [(0, t0), (1, t0), (1, t1), (0, t1)]):
                lp[uvl].uv = uvv
    ob = new_obj('Plume_' + kind, bm, [mat])
    ob.visible_shadow = False
    return ob

pl = plume('ash' if MODE == 'ash' else 'steam')

# render-only ground haze plane far around
bm = bmesh.new(); box(bm, (0, 0, -1.5), (W * 12, W * 12, 1))
g = new_obj('Ground_RENDERONLY', bm, [node_mat('Lowland', (0.035, 0.05, 0.03), rough=1.0, noise_scale=0.004, dirt=0.5)])

print('TRIS', tri_count([terrain]), 'W', W, 'H', HEIGHT)

setup_render((1280, 720) if QUICK else (1920, 1080), 12 if QUICK else 48)
world_sky(0.35 if MODE != 'ash' else 0.18, sun_elev=26, sun_rot=230)
sun(26, 230, energy=3.0 if MODE != 'ash' else 1.6, color=(1, 0.9, 0.78) if MODE != 'ash' else (1, 0.75, 0.55))
az = math.radians(VIEW_AZ)
dirv = Vector((math.sin(az), math.cos(az), 0))
cams = {
    'portland': camera(tuple(dirv * W * 2.3 + Vector((0, 0, 2.0)) + Vector((sx, sy, 0))), (sx, sy, HEIGHT * 0.95), 60),
    'aerial': camera(tuple(dirv * W * 1.4 + Vector((0, 0, HEIGHT * 2.2)) + Vector((sx, sy, 0))), (sx, sy, HEIGHT * 0.3), 35),
}
if QUICK:
    render(cams['portland'], f'{OUT}/{NAME}_{MODE}_portland.png')
else:
    for kk in cams:
        render(cams[kk], f'{OUT}/{NAME}_{MODE}_{kk}.png')
    if MODE != 'ash':
        bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_{NAME}_v2.blend')
