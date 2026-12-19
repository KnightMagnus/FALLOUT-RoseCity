import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/col'
MODE = args[1] if len(args) > 1 else 'all'
os.makedirs(OUT, exist_ok=True)
random.seed(7)
reset()

# ---------------- materials ----------------
M = dict(
    concrete=node_mat('Concrete', (0.42, 0.40, 0.37), rough=0.9, noise_scale=1.5, dirt=0.6),
    seat=node_mat('SeatsFadedGreen', (0.10, 0.22, 0.14), rough=0.6, noise_scale=0.8, dirt=0.5, rust=0.05),
    wallgreen=node_mat('WallGreen', (0.07, 0.19, 0.11), rough=0.75, noise_scale=0.35, dirt=0.45, rust=0.12),
    steel=node_mat('SteelRust', (0.20, 0.20, 0.21), rough=0.55, metal=0.8, noise_scale=2, dirt=0.4, rust=0.6),
    mullion=node_mat('Mullion', (0.12, 0.13, 0.14), rough=0.5, metal=0.9, noise_scale=3, rust=0.4),
    glass=node_mat('GlassDirty', (0.35, 0.42, 0.40), rough=0.08, transmission=0.85, noise_scale=2, dirt=0.5, bump=0),
    grass=node_mat('FieldGrass', (0.17, 0.20, 0.07), rough=0.95, noise_scale=0.25, dirt=0.7, dirt_col=(0.18, 0.13, 0.08)),
    dirt=node_mat('Infield', (0.30, 0.20, 0.12), rough=1.0, noise_scale=0.6, dirt=0.4),
    lamp=node_mat('LampLens', (0.9, 0.9, 0.85), rough=0.2, emit=(1.0, 0.92, 0.75), emit_strength=0.0, bump=0),
    sheet=node_mat('ScrapSheet', (0.35, 0.30, 0.24), rough=0.6, metal=0.6, noise_scale=0.8, dirt=0.5, rust=0.45),
    plank=node_mat('Planks', (0.32, 0.22, 0.13), rough=0.9, noise_scale=4, dirt=0.5),
    board=node_mat('BoardFace', (0.03, 0.05, 0.04), rough=0.8, noise_scale=3, dirt=0.3),
    paint=node_mat('PaintCream', (0.75, 0.68, 0.52), rough=0.7, noise_scale=3, dirt=0.4, rust=0.3),
    asphalt=node_mat('Plaza', (0.16, 0.145, 0.13), rough=0.95, noise_scale=0.3, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
NIGHT = MODE == 'night'
if NIGHT:
    M['lamp'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 60

HALF = 21.35        # footprint half-size (42.7 m, same as current model)
FIELD_Z = 0.6
FHX, FHY, FR = 9.0, 7.6, 5.5     # field rounded-rect
STEP_D, STEP_H, NSTEP = 0.8, 0.58, 13
WALL_H = 1.6        # field wall (the "green monster" lip)

def rr(hx, hy, r, n=7):
    """Rounded rectangle, CCW, fixed point count."""
    pts = []
    corners = [(hx - r, hy - r, 0), (-(hx - r), hy - r, 90), (-(hx - r), -(hy - r), 180), (hx - r, -(hy - r), 270)]
    for cx, cy, a0 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def ring(o, z):
    return [(x, y, z) for x, y in rr(FHX + o, FHY + o, FR + o)]

def loft(bm, rings, mats):
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(rings[0])
    for k in range(len(vs) - 1):
        a, b = vs[k], vs[k + 1]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index = mats[k]

# ---------------- bowl ----------------
bm = bmesh.new()
rings, mats = [ring(0, FIELD_Z), ring(0, FIELD_Z + WALL_H)], [MI['wallgreen']]
z = FIELD_Z + WALL_H
o = 0
rings.append(ring(1.2, z)); mats.append(MI['concrete'])      # front walkway
o = 1.2
for i in range(NSTEP):
    o1 = o + STEP_D
    rings += [ring(o1 - 0.42, z), ring(o1 - 0.42, z + 0.44), ring(o1, z + 0.44), ring(o1, z + STEP_H)]
    mats += [MI['concrete'], MI['seat'], MI['seat'], MI['concrete']]
    o = o1; z += STEP_H
TOP_Z = z
TOP_O = o
loft(bm, rings, mats)

# concourse deck: from the bowl's top ring out to the square outer wall
top = ring(TOP_O, TOP_Z)
def to_square(p, s):
    x, y, zz = p
    k = s / max(abs(x), abs(y))
    return (x * k, y * k, zz)
sq = [to_square(p, HALF - 0.6) for p in top]
loft(bm, [top, sq], [MI['concrete']])
bowl = new_obj('Bowl', bm, ML)

# field
bm = bmesh.new()
pts = rr(FHX, FHY, FR)
vs = [bm.verts.new((x, y, FIELD_Z)) for x, y in pts]
f = bm.faces.new(vs); f.material_index = MI['grass']
# infield diamond (dirt)
d = 5.0
cx, cy = 0, -2.5
dv = [bm.verts.new((cx + x, cy + y, FIELD_Z + 0.02)) for x, y in [(0, -d * 0.4), (d * 0.8, d * 0.45), (0, d * 1.3), (-d * 0.8, d * 0.45)]]
f = bm.faces.new(dv); f.material_index = MI['dirt']
box(bm, (0, 0, FIELD_Z / 2 - 0.02), (2 * (FHX + TOP_O), 2 * (FHY + TOP_O), FIELD_Z - 0.04), MI['concrete'])
field = new_obj('Field', bm, ML)

# ---------------- outer wall: Glass Box facade below, solid parapet above ----------------
bm = bmesh.new()
GLASS_TOP = TOP_Z + 0.4
PARA_TOP = TOP_Z + 4.2
T = 0.6
for sx, sy, L in [(0, 1, 0), (0, -1, 0), (1, 0, 1), (-1, 0, 1)]:
    # plinth and parapet
    c = (sx * (HALF - T / 2), sy * (HALF - T / 2))
    size_xy = (T, 2 * HALF) if L else (2 * HALF, T)
    box(bm, (c[0], c[1], 0.3), (size_xy[0], size_xy[1], 0.6), MI['concrete'])
    box(bm, (c[0], c[1], (GLASS_TOP + PARA_TOP) / 2), (size_xy[0], size_xy[1], PARA_TOP - GLASS_TOP), MI['wallgreen'])
    box(bm, (c[0], c[1], PARA_TOP + 0.15), (size_xy[0] + 0.3, size_xy[1] + 0.3, 0.3), MI['concrete'])
    # columns + mullions
    ncol = 12
    for i in range(ncol + 1):
        t = -HALF + 2 * HALF * i / ncol
        p = (t, sy * (HALF - 0.1)) if not L else (sx * (HALF - 0.1), t)
        box(bm, (p[0], p[1], GLASS_TOP / 2), (0.35, 0.35, GLASS_TOP), MI['mullion'])
    for zz in (0.6, 2.9, 5.2, 7.5):
        if zz > GLASS_TOP: continue
        if not L:
            box(bm, (0, sy * (HALF - 0.1), zz), (2 * HALF, 0.25, 0.18), MI['mullion'])
        else:
            box(bm, (sx * (HALF - 0.1), 0, zz), (0.25, 2 * HALF, 0.18), MI['mullion'])
wall = new_obj('OuterWall', bm, ML)

# glass panes (some broken out, a few boarded with scrap)
bm = bmesh.new()
bmb = bmesh.new()
ncol = 12; bands = [(0.6, 2.9), (2.9, 5.2), (5.2, GLASS_TOP)]
pw = 2 * HALF / ncol
for side in range(4):
    for i in range(ncol):
        for (z0, z1) in bands:
            t = -HALF + pw * (i + 0.5)
            # main gate gap on the south side
            if side == 1 and i in (5, 6) and z0 < 3: continue
            r = random.random()
            if r < 0.28: continue          # broken out
            target = bmb if r < 0.40 else bm
            mat = MI['sheet'] if target is bmb else MI['glass']
            th = 0.08 if target is bmb else 0.03
            jitter = random.uniform(-0.04, 0.04)
            if side == 0: box(target, (t, HALF - 0.12 + jitter, (z0 + z1) / 2), (pw - 0.3, th, z1 - z0 - 0.2), mat)
            if side == 1: box(target, (t, -HALF + 0.12 + jitter, (z0 + z1) / 2), (pw - 0.3, th, z1 - z0 - 0.2), mat)
            if side == 2: box(target, (HALF - 0.12 + jitter, t, (z0 + z1) / 2), (th, pw - 0.3, z1 - z0 - 0.2), mat)
            if side == 3: box(target, (-HALF + 0.12 + jitter, t, (z0 + z1) / 2), (th, pw - 0.3, z1 - z0 - 0.2), mat)
glass = new_obj('Glass', bm, ML)
scrap = new_obj('ScrapPanels', bmb, ML)

# main gate: Diamond City style scrap gate under a sign
bm = bmesh.new()
gx0 = -pw; gy = -HALF - 0.4
for k in range(9):
    x = gx0 + k * (2 * pw / 9) + pw / 9
    h = random.uniform(3.6, 4.4)
    box(bm, (x, gy, h / 2 + 0.6), (2 * pw / 9 - 0.05, 0.12, h), MI['sheet'] if k % 3 else MI['plank'],
        Matrix.Rotation(random.uniform(-0.03, 0.03), 4, 'Y'))
box(bm, (0, gy - 0.1, 5.3), (2 * pw + 1, 0.4, 0.4), MI['steel'])
for x in (-pw - 0.4, pw + 0.4):
    box(bm, (x, gy - 0.1, 2.9), (0.4, 0.4, 5.0), MI['steel'])
box(bm, (0, gy - 0.25, 6.4), (7.5, 0.2, 1.6), MI['paint'])
gate = new_obj('Gate', bm, ML)

# ---------------- floodlight towers (aimed inward at the field) ----------------
TARGET = Vector((0, -1.0, FIELD_Z))
towers = [((HALF - 1.6) * sx, (HALF - 1.6) * sy, 40.0) for sx in (-1, 1) for sy in (-1, 1)]
towers += [(0, HALF - 1.6, 33.0), (0, -(HALF - 1.6), 33.0), (HALF - 1.6, 0, 33.0), (-(HALF - 1.6), 0, 33.0)]
bm = bmesh.new()
bml = bmesh.new()
heads = []
for (x, y, H) in towers:
    base_z = PARA_TOP + 0.3
    w0, w1 = 1.3, 0.55
    legs = []
    for lx, ly in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
        legs.append((Vector((x + lx * w0, y + ly * w0, base_z)), Vector((x + lx * w1, y + ly * w1, H - 3.0))))
    for a, b in legs:
        bar(bm, a, b, 0.16, MI['steel'])
    nseg = int((H - 3 - base_z) / 2.6)
    for s in range(nseg + 1):
        t0 = s / nseg
        ring_pts = [a.lerp(b, t0) for a, b in legs]
        for k in range(4):
            bar(bm, ring_pts[k], ring_pts[(k + 1) % 4], 0.08, MI['steel'])
        if s < nseg:
            t1 = (s + 1) / nseg
            nxt = [a.lerp(b, t1) for a, b in legs]
            for k in range(4):
                if (s + k) % 2: bar(bm, ring_pts[k], nxt[(k + 1) % 4], 0.06, MI['steel'])
                else: bar(bm, ring_pts[(k + 1) % 4], nxt[k], 0.06, MI['steel'])
    # base plinth on the parapet
    box(bm, (x, y, base_z - 0.1), (3.2, 3.2, 0.5), MI['concrete'])
    # lamp head
    hp = Vector((x, y, H - 1.2))
    # pull the head slightly inward so it overhangs the stands
    inward = (Vector((TARGET.x, TARGET.y, hp.z)) - hp).normalized()
    hp = hp + inward * 1.4
    dvec = (TARGET - hp).normalized()
    rot = dvec.to_track_quat('Y', 'Z').to_matrix().to_4x4()
    cols, rows = (6, 3) if H > 35 else (5, 2)
    W, Hh = cols * 0.95, rows * 0.95
    def L(px, py, pz):
        return hp + (rot @ Vector((px, py, pz)))
    # frame
    box(bm, hp, (W + 0.3, 0.25, Hh + 0.3), MI['steel'], rot)
    box(bm, L(0, -0.6, 0), (W * 0.6, 0.9, 0.3), MI['steel'], rot)      # back spine
    bar(bm, Vector((x, y, H - 3.0)), L(0, -0.6, 0), 0.3, MI['steel'])  # arm to mast
    bar(bm, Vector((x, y, H - 6.0)), L(0, -0.6, -Hh / 2), 0.18, MI['steel'])
    for c in range(cols):
        for r_ in range(rows):
            px = -W / 2 + 0.95 * (c + 0.5)
            pz = -Hh / 2 + 0.95 * (r_ + 0.5)
            cylrot = rot @ Matrix.Rotation(math.radians(90), 4, 'X')
            cyl(bm, L(px, 0.25, pz), 0.38, 0.5, 10, MI['steel'], cylrot)
            dead = random.random() < 0.15
            cyl(bml, L(px, 0.52, pz), 0.32, 0.04, 10, MI['steel'] if dead else MI['lamp'], cylrot)
    # small catwalk under the head
    box(bm, L(0, 0.6, -Hh / 2 - 0.35), (W, 1.0, 0.08), MI['steel'], rot)
    heads.append((hp, dvec))
towers_ob = new_obj('FloodTowers', bm, ML)
lenses = new_obj('FloodLenses', bml, ML)

# ---------------- scoreboard on the north stands ----------------
bm = bmesh.new()
sbz = PARA_TOP + 1.2
box(bm, (0, HALF - 4.0, sbz + 3.5), (13, 0.6, 6.0), MI['board'])
box(bm, (0, HALF - 3.6, sbz + 3.5), (13.6, 0.4, 6.6), MI['steel'])
for x in (-4.5, 4.5):
    bar(bm, (x, HALF - 3.0, PARA_TOP), (x, HALF - 3.5, sbz + 0.5), 0.35, MI['steel'])
    bar(bm, (x, HALF - 1.0, PARA_TOP), (x, HALF - 3.5, sbz + 2.0), 0.2, MI['steel'])
# dead bulb grid
for c in range(18):
    for r_ in range(3):
        cyl(bm, (-5.4 + c * 0.64, HALF - 4.33, sbz + 1.6 + r_ * 0.6), 0.16, 0.08, 6, MI['paint'],
            Matrix.Rotation(math.radians(90), 4, 'X'))
board = new_obj('Scoreboard', bm, ML)

def text(body, loc, size, rot_z, mat, extrude=0.05, name='Txt', align='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = extrude
    cu.align_x = align
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90), 0, rot_z)
    cu.materials.append(mat)
    return ob
t1 = text('ROSE QUARTER', (0, HALF - 4.35, sbz + 4.7), 1.3, 0, M['paint'], name='SBText')
t2 = text('ANCHORAGE', (0, -HALF - 0.8, 6.0), 0.9, 0, M['wallgreen'], name='GateText')
t3 = text('ANCHORAGE RECLAMATION COLISEUM', (0, -HALF - 0.05, GLASS_TOP + 1.2), 1.35, 0, M['paint'], extrude=0.02, name='ParapetText')

# ---------------- field dressing: sandbag lines, plank walks ----------------
bm = bmesh.new()
for k in range(26):
    a = k / 26 * 2 * math.pi
    if 0.5 < (a % (math.pi / 2)) < 1.0: continue
    x, y = 6.2 * math.cos(a), 4.8 * math.sin(a)
    box(bm, (x, y, FIELD_Z + 0.35), (1.1, 0.6, 0.7), MI['plank'] if k % 5 == 0 else MI['sheet'],
        Matrix.Rotation(a + math.pi / 2, 4, 'Z'))
for k in range(7):
    box(bm, (-1.5 + k * 0.5, 2.5, FIELD_Z + 0.05), (0.45, 6.5, 0.1), MI['plank'])
dress = new_obj('FieldDressing', bm, ML)

# plaza ground (not part of the asset, render only)
bm = bmesh.new(); box(bm, (0, 0, -0.05), (400, 400, 0.1), MI['asphalt'])
ground = new_obj('Ground_RENDERONLY', bm, ML)

asset = [bowl, field, wall, glass, scrap, gate, towers_ob, lenses, board, dress]
for o in (t1, t2, t3):
    bpy.context.view_layer.objects.active = o
asset_tris = tri_count(asset)
print('TRIS', asset_tris)

# ---------------- lighting & cameras ----------------
RES = (640, 360) if os.environ.get('QUICK') else (1600, 900)
setup_render(RES, (8 if os.environ.get('QUICK') else 40) if not NIGHT else (8 if os.environ.get('QUICK') else 64))
if NIGHT:
    world_sky(0.04, sun_elev=-2, sun_rot=250)
    sun(4, 250, energy=0.15, color=(0.6, 0.65, 1.0))
    for hp, dvec in heads:
        ld = bpy.data.lights.new('Flood', 'SPOT'); ld.energy = 60000; ld.spot_size = math.radians(55)
        ld.spot_blend = 0.4; ld.color = (1.0, 0.9, 0.72); ld.shadow_soft_size = 1.5
        ob = bpy.data.objects.new('Flood', ld); bpy.context.scene.collection.objects.link(ob)
        ob.location = hp + dvec * 0.8
        ob.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
else:
    world_sky(0.35, sun_elev=32, sun_rot=210)
    sun(32, 210, energy=3.2)

cams = {
    'aerial': camera((62, -70, 52), (0, 0, 6), 32),
    'field': camera((2, -6, 2.3), (6, 8, 16), 18),
    'gate': camera((-14, -58, 3.0), (0, 0, 11), 30),
    'plan': camera((0, 0, 140), (0, 0.001, 0), 70),
}
if NIGHT:
    render(cams['aerial'], f'{OUT}/coliseum_night_aerial.png')
    render(cams['field'], f'{OUT}/coliseum_night_field.png')
else:
    for k in ('aerial', 'field', 'gate', 'plan'):
        render(cams[k], f'{OUT}/coliseum_{k}.png')
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_MemorialColiseum_v2.blend')
with open(f'{OUT}/coliseum_stats.txt', 'w') as fh:
    fh.write(f'triangles (asset, excl. text): {asset_tris}\nfootprint 42.7 x 42.7, tower top 40 m\n')
