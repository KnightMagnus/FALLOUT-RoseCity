import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/stag'
MODE = args[1] if len(args) > 1 else 'day'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(11)
reset()
NIGHT = MODE == 'night'

def font(*names):
    for n in names:
        for d in ('/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/liberation', 'C:/Windows/Fonts'):
            p = os.path.join(d, n)
            if os.path.exists(p):
                return bpy.data.fonts.load(p)
    return None
F_BOLD = font('DejaVuSans-Bold.ttf', 'arialbd.ttf', 'LiberationSans-Bold.ttf')
F_BRUSH = bpy.data.fonts.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Yellowtail-Regular.ttf'))
F_SCRIPT = font('LiberationSerif-BoldItalic.ttf', 'DejaVuSerif-BoldItalic.ttf', 'georgiaz.ttf', 'DejaVuSerif-Bold.ttf')

def neon(name, col, lit):
    m = node_mat(name, tuple(c * 0.6 + 0.25 for c in col), rough=0.15, noise_scale=8, dirt=0.25, bump=0,
                 emit=col, emit_strength=(25 if lit else 0.0))
    return m

M = dict(
    rim=node_mat('RimRed', (0.30, 0.05, 0.04), rough=0.6, metal=0.3, noise_scale=0.6, dirt=0.5, rust=0.12, stretch=0.25),
    face=node_mat('FaceCream', (0.72, 0.64, 0.46), rough=0.65, noise_scale=0.5, dirt=0.6, dirt_col=(0.30,0.20,0.12), rust=0.04, stretch=0.2),
    letter=node_mat('LetterRed', (0.45, 0.06, 0.04), rough=0.5, metal=0.2, noise_scale=1.2, dirt=0.4, rust=0.25, stretch=0.2),
    stagpaint=node_mat('StagWhite', (0.80, 0.78, 0.70), rough=0.6, noise_scale=0.8, dirt=0.45, rust=0.0, stretch=0.3),
    steel=node_mat('SteelRust', (0.18, 0.18, 0.19), rough=0.55, metal=0.8, noise_scale=1.5, dirt=0.4, rust=0.6),
    socket=node_mat('Socket', (0.25, 0.22, 0.18), rough=0.4, metal=0.9, noise_scale=4, rust=0.4),
    bulb_on=node_mat('BulbOn', (0.95, 0.85, 0.55), rough=0.1, emit=(1.0, 0.78, 0.40), emit_strength=(30 if NIGHT else 0), bump=0),
    bulb_dead=node_mat('BulbDead', (0.35, 0.32, 0.28), rough=0.2, noise_scale=6, dirt=0.5, bump=0),
    neon_red=neon('NeonRed', (1.0, 0.12, 0.06), NIGHT),
    neon_red_dead=neon('NeonRedDead', (1.0, 0.12, 0.06), False),
    neon_white=neon('NeonWhite', (0.85, 0.9, 1.0), NIGHT),
    neon_green=neon('NeonGreen', (0.15, 1.0, 0.25), NIGHT),
    neon_green_dead=neon('NeonGreenDead', (0.15, 1.0, 0.25), False),
    neon_yellow=neon('NeonYellow', (1.0, 0.75, 0.10), NIGHT),
    neon_dead_white=neon('NeonDeadWhite', (0.85, 0.9, 1.0), False),
    letter_green=node_mat('LetterGreen', (0.07, 0.25, 0.10), rough=0.5, metal=0.2, noise_scale=1.2, dirt=0.4, rust=0.03, stretch=0.2),
    cabinet=node_mat('CabinetRed', (0.42, 0.04, 0.03), rough=0.5, metal=0.3, noise_scale=0.8, dirt=0.45, rust=0.2, stretch=0.2),
    oldtown_face=node_mat('OldTownFace', (0.85, 0.82, 0.76), rough=0.5, noise_scale=1.5, dirt=0.35, rust=0.1),
    ghost=node_mat('GhostPaint', (0.62, 0.06, 0.04), rough=0.4, noise_scale=2, dirt=0.1, bump=0),
    roof=node_mat('RoofTar', (0.10, 0.10, 0.10), rough=0.9, noise_scale=0.5, dirt=0.4),
    brick=node_mat('Brick', (0.30, 0.13, 0.08), rough=0.9, noise_scale=0.4, dirt=0.5),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}

# ---------------- Oregon outline (lon, lat) -> metres in the XZ plane ----------------
OR = [(-124.05, 46.25), (-123.70, 46.24), (-123.20, 46.17), (-122.90, 46.05), (-122.78, 45.75), (-122.75, 45.62),
      (-122.30, 45.55), (-121.80, 45.70), (-121.20, 45.62), (-120.60, 45.75), (-119.90, 45.85), (-119.20, 45.93),
      (-118.98, 46.00), (-116.92, 46.00), (-116.70, 45.80), (-116.47, 45.57), (-116.68, 45.25), (-116.85, 44.95),
      (-117.20, 44.45), (-117.05, 44.25), (-116.93, 44.05), (-117.03, 43.80), (-117.03, 42.00), (-124.22, 42.00),
      (-124.40, 42.40), (-124.52, 42.85), (-124.38, 43.30), (-124.20, 43.75), (-124.10, 44.40), (-124.03, 45.00),
      (-123.97, 45.55), (-123.95, 45.95)]
W_OUT = 16.4
lon0, lat0, lon1, lat1 = -124.52, 42.0, -116.47, 46.25
k = W_OUT / ((lon1 - lon0) * math.cos(math.radians(44)))
Z0 = 1.2                       # bottom of the outline above the roof
pts = [((lon - lon0) * math.cos(math.radians(44)) * k - W_OUT / 2, (lat - lat0) * k + Z0) for lon, lat in OR]
H_OUT = (lat1 - lat0) * k
pts.reverse()                  # CCW seen from the front (-Y)

def inset(poly, d):
    n = len(poly); out = []
    # signed area to know orientation
    A = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n)) / 2
    s = 1 if A > 0 else -1
    for i in range(n):
        p0, p1, p2 = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        e1 = (p1 - p0).normalized(); e2 = (p2 - p1).normalized()
        n1 = Vector((-e1.y, e1.x)) * s; n2 = Vector((-e2.y, e2.x)) * s
        b = (n1 + n2);
        b = b.normalized() if b.length > 1e-6 else n1
        cosang = max(0.35, b.dot(n1))
        q = p1 + b * (d / cosang)
        out.append((q.x, q.y))
    return out

def slab(bm, poly, y0, y1, mat):
    """Extrude a polygon in XZ between depths y0 (front) and y1 (back)."""
    f = [bm.verts.new((x, y0, z)) for x, z in poly]
    b = [bm.verts.new((x, y1, z)) for x, z in poly]
    ff = bm.faces.new(f); ff.material_index = mat
    fb = bm.faces.new(list(reversed(b))); fb.material_index = mat
    n = len(poly)
    for i in range(n):
        j = (i + 1) % n
        fs = bm.faces.new((f[i], b[i], b[j], f[j])); fs.material_index = mat
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])

bm = bmesh.new()
slab(bm, pts, 0.0, 0.55, MI['rim'])
face_poly = inset(pts, 0.55)
slab(bm, face_poly, -0.06, 0.0, MI['face'])
panel = new_obj('OregonPanel', bm, ML)

# ---------------- marquee bulbs on the rim ----------------
bm = bmesh.new(); bmb = bmesh.new()
bulb_line = inset(pts, 0.27)
n = len(bulb_line); spacing = 0.55; carry = 0.0
rx = Matrix.Rotation(math.radians(90), 4, 'X')
for i in range(n):
    a, b = Vector(bulb_line[i]), Vector(bulb_line[(i + 1) % n])
    L = (b - a).length; t = carry
    while t < L:
        p = a.lerp(b, t / L)
        cyl(bm, (p.x, -0.05, p.y), 0.09, 0.1, 8, MI['socket'], rx)
        r = random.random()
        if r > 0.12:   # 12% missing
            mat = MI['bulb_dead'] if r < 0.40 else MI['bulb_on']
            bmesh.ops.create_icosphere(bmb, subdivisions=1, radius=0.1,
                                       matrix=Matrix.Translation((p.x, -0.15, p.y)))
            for f in bmb.faces:
                if not f.tag:
                    f.material_index = mat; f.tag = True
        t += spacing
    carry = t - L
sockets = new_obj('BulbSockets', bm, ML)
bulbs = new_obj('Bulbs', bmb, ML)

# ---------------- layout taken from the reference photo (pixel coords -> metres) ----------------
import json
PH_X0, PH_X1, PH_Y0 = 35.0, 440.0, 92.0          # Oregon outline left/right/top in the photo
PS = W_OUT / (PH_X1 - PH_X0)
ZTOP = Z0 + H_OUT
def P(px, py):
    return (-W_OUT / 2 + (px - PH_X0) * PS, ZTOP - (py - PH_Y0) * PS)

def tube_from_poly(name, poly, y, r, mat, closed=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 2
    sp = cu.splines.new('POLY'); sp.points.add(len(poly) - 1)
    for i, (x, z) in enumerate(poly):
        sp.points[i].co = (x, y, z, 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob

# ---------------- leaping stag, traced from the photo ----------------
raw = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stag_poly.json')))
stag = [P(x, y) for x, y in raw]
A = sum(stag[i][0] * stag[(i + 1) % len(stag)][1] - stag[(i + 1) % len(stag)][0] * stag[i][1] for i in range(len(stag)))
if A < 0: stag.reverse()
SY0, SY1 = -0.55, -0.40                          # stag sheet sits in front of the panel
bm = bmesh.new()
slab(bm, stag, SY0, SY1, MI['stagpaint'])
# supports: posts behind the stag, down into the frame (no floating)
sxs = [P(240, 0)[0], P(300, 0)[0], P(345, 0)[0]]
for x, ztop in zip(sxs, (P(0, 125)[1], P(0, 100)[1], P(0, 132)[1])):
    bar(bm, (x, 0.85, Z0 + H_OUT * 0.55), (x, 0.85, ztop), 0.16, MI['steel'])
    bar(bm, (x, SY1, ztop), (x, 0.85, ztop), 0.10, MI['steel'])
    bar(bm, (x, SY1, ztop - 1.2), (x, 0.85, ztop - 1.2), 0.08, MI['steel'])
stag_ob = new_obj('Stag', bm, ML)
stag_tube = tube_from_poly('StagNeon', stag, SY0 - 0.06, 0.05, M['neon_white'])
# diagonal stripe tubes clipped to the silhouette, like the real sign
from shapely.geometry import Polygon, LineString
sp_ = Polygon(stag).buffer(-0.12)
ang = math.radians(62); d = Vector((math.cos(ang), math.sin(ang))); nrm = Vector((-d.y, d.x))
cxs = sum(p[0] for p in stag) / len(stag); czs = sum(p[1] for p in stag) / len(stag)
k = -40
while k <= 40:
    c = Vector((cxs, czs)) + nrm * (k * 0.34)
    ln = LineString([tuple(c - d * 20), tuple(c + d * 20)])
    seg = sp_.intersection(ln)
    for g in getattr(seg, 'geoms', [seg]):
        if g.is_empty or g.length < 0.2: continue
        tube_from_poly('StagStripe', list(g.coords), SY0 - 0.05, 0.03, M['neon_white'], closed=False)
    k += 1
# speed lines (unlit white tubes behind the stag)
for (x0, y0, x1, y1) in [(150, 100, 222, 98), (118, 113, 216, 111), (296, 144, 350, 143), (330, 88, 425, 86)]:
    a0, a1 = P(x0, y0), P(x1, y1)
    tube_from_poly('SpeedLine', [a0, a1], -0.12, 0.04, M['neon_dead_white'], closed=False)

outline_tube = tube_from_poly('OutlineNeon', inset(pts, 0.75), -0.14, 0.06, M['neon_yellow'])

def text(body, fnt, size, loc, mat, extrude=0.0, bevel=0.0, fill='BOTH', name='T', spacing=1.0, rot=0.0):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size
    if fnt: cu.font = fnt
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.extrude = extrude; cu.bevel_depth = bevel; cu.fill_mode = fill; cu.space_character = spacing
    ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = (math.radians(90), math.radians(-rot), 0)
    cu.materials.append(mat)
    return ob
def fit(objs, width):
    bpy.context.view_layer.update()
    w = objs[0].dimensions.x
    for o in objs:
        o.scale = (width / w,) * 3

def pair(body, fnt, xz, width, back_mat, neon_mat, depth=0.09, tube=0.05, rot=0.0):
    x, z = xz
    a = text(body, fnt, 2.0, (x, -0.16, z), back_mat, extrude=depth, name=body + 'Letters', rot=rot)
    b = text(body, fnt, 2.0, (x, -0.16 - depth - 0.05, z), neon_mat, bevel=tube, fill='NONE', name=body + 'Neon', rot=rot)
    fit([a, b], width)
    b.data.bevel_depth = tube / b.scale.x
    return a, b

def kill_letters(ob, idxs):
    if not NIGHT:
        return
    ob.data.materials.append(M['neon_green_dead'])
    for i in idxs:
        ob.data.body_format[i].material_index = 1

t_port, t_port_n = pair('Portland', F_BRUSH, P(240, 205), 13.6, M['letter_green'], M['neon_green'], rot=11)
t_or, t_or_n = pair('Oregon', F_BRUSH, P(252, 292), 10.8, M['letter_green'], M['neon_green'], rot=7)
kill_letters(t_port_n, [3])
kill_letters(t_or_n, [3])

# ---------------- OLD TOWN cabinet with fallen / hanging letters ----------------
bm = bmesh.new()
bx, bz = P(222, 387)
BW, BH = 10.7, 1.75
box(bm, (bx, -0.45, bz), (BW, 0.5, BH), MI['cabinet'])
for sx_ in (-1, 1):
    cyl(bm, (bx + sx_ * (BW / 2 - 0.01), -0.45, bz), BH / 2 - 0.01, 0.46, 24, MI['cabinet'], Matrix.Rotation(math.radians(90), 4, 'X'))
bar(bm, (bx - 3.5, -0.2, bz), (bx - 3.5, 0.85, bz), 0.12, MI['steel'])
bar(bm, (bx + 3.5, -0.2, bz), (bx + 3.5, 0.85, bz), 0.12, MI['steel'])
cab = new_obj('OldTownCabinet', bm, ML)
letters = 'OLDTOWN'
gap_after = {2: 0.9}
cw = 1.12
xs_ = []; xx = 0
for i in range(len(letters)):
    xs_.append(xx); xx += cw + gap_after.get(i, 0)
off = bx - (xx - cw) / 2
FALLEN, HANGING = {2}, {5}
fy = -0.72
for i, ch in enumerate(letters):
    x = off + xs_[i]
    if i in FALLEN:
        # clean, unfaded paint where the letter used to be, plus its bolt holes
        g = text(ch, F_BOLD, 1.45, (x, -0.705, bz), M['ghost'], extrude=0.0, name='Ghost_' + ch)
        continue
    a = text(ch, F_BOLD, 1.45, (x, fy + 0.06, bz), M['oldtown_face'], extrude=0.06, name='OT_' + ch)
    n_ = text(ch, F_BOLD, 1.45, (x, fy - 0.03, bz), M['neon_red'], bevel=0.035, fill='NONE', name='OTN_' + ch)
    if i in HANGING:
        # swung down on its last top bolt
        for o in (a, n_):
            o.location = (x + 0.35, fy - 0.05, bz - 0.55)
            o.rotation_euler = (math.radians(90), math.radians(38), 0)
        g = text(ch, F_BOLD, 1.45, (x, -0.705, bz), M['ghost'], extrude=0.0, name='Ghost_' + ch)

# ---------------- steel support frame and catwalk behind ----------------
bm = bmesh.new()
xs = [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5]
top_at = {}
for x in xs:
    # find outline top at x
    zt = max(z for (px, z) in pts if abs(px - x) < 1.2) if any(abs(px - x) < 1.2 for px, _ in pts) else Z0 + H_OUT - 1
    zt = min(zt, Z0 + H_OUT) - 0.3
    top_at[x] = zt
    bar(bm, (x, 0.85, 0), (x, 0.85, zt), 0.22, MI['steel'])
    bar(bm, (x, 2.6, 0), (x, 0.85, zt * 0.7), 0.14, MI['steel'])     # raking strut
    box(bm, (x, 1.7, 0.1), (0.5, 2.4, 0.2), MI['steel'])
for zz in (0.9, Z0 + H_OUT * 0.5, Z0 + H_OUT * 0.85):
    seg = [x for x in xs if top_at[x] > zz]
    if len(seg) > 1:
        bar(bm, (seg[0], 0.75, zz), (seg[-1], 0.75, zz), 0.16, MI['steel'])
for a, b in zip(xs[:-1], xs[1:]):
    bar(bm, (a, 0.95, 0.9), (b, 0.95, min(top_at[a], top_at[b]) * 0.8), 0.09, MI['steel'])
box(bm, (0, 1.4, 0.9), (16.5, 1.0, 0.06), MI['steel'])       # catwalk
for x in range(-8, 9):
    bar(bm, (x, 1.88, 0.9), (x, 1.88, 1.9), 0.05, MI['steel'])
bar(bm, (-8, 1.88, 1.9), (8, 1.88, 1.9), 0.06, MI['steel'])
frame = new_obj('Frame', bm, ML)

# roof (render only)
bm = bmesh.new()
box(bm, (0, 5, -0.25), (40, 24, 0.5), MI['roof'])
box(bm, (0, -7.2, -0.8), (40, 0.6, 1.6), MI['brick'])
box(bm, (0, 5, -11), (40, 24, 21.5), MI['brick'])
box(bm, (0, -40, -21.8), (300, 300, 0.2), MI['roof'])
roof = new_obj('Roof_RENDERONLY', bm, ML)

asset = [panel, sockets, bulbs, stag_ob, frame]
print('TRIS mesh-only', tri_count(asset))

RES = (720, 480) if QUICK else (1600, 1100)
setup_render(RES, 8 if QUICK else (64 if NIGHT else 40))
if NIGHT:
    world_sky(0.03, sun_elev=-3, sun_rot=250)
    sun(3, 250, energy=0.1, color=(0.5, 0.6, 1.0))
else:
    world_sky(0.35, sun_elev=28, sun_rot=200)
    sun(28, 200, energy=3.2)
cams = {'front': camera((1.5, -31, 7.0), (0, 0, 7.9), 40),
        'angle': camera((-20, -24, 3.5), (0, 0, 8.6), 32),
        'street': camera((8, -70, -9), (0, 0, 6), 55)}
if NIGHT:
    render(cams['front'], f'{OUT}/whitestag_night_front.png')
else:
    for kk in ('front', 'angle', 'street'):
        render(cams[kk], f'{OUT}/whitestag_{kk}.png')
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_WhiteStagSign_v2.blend')
