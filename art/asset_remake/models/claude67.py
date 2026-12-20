import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import bpy, bmesh
from mathutils import Vector, Matrix

OUT = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else '/tmp/claude_bot/out'
os.makedirs(OUT, exist_ok=True)
reset()
random.seed(67)

# --- materials (index order) ---
coral  = node_mat('Coral',  (0.62, 0.17, 0.08), rough=0.5, metal=0.3, noise_scale=4, dirt=0.25, rust=0.08)
cream  = node_mat('Cream',  (0.78, 0.68, 0.50), rough=0.5,  metal=0.2,  noise_scale=8, dirt=0.35)
brass  = node_mat('Brass',  (0.70, 0.45, 0.16), rough=0.3,  metal=1.0,  noise_scale=12, dirt=0.25)
steel  = node_mat('Steel',  (0.32, 0.31, 0.30), rough=0.45, metal=1.0,  noise_scale=10, dirt=0.4, rust=0.08)
dark   = node_mat('Dark',   (0.03, 0.03, 0.03), rough=0.6,  metal=0.3,  dirt=0.1)
glow   = node_mat('Glow',   (1.0, 0.45, 0.2),   rough=0.4, dirt=0.0, bump=0, emit=(1.0, 0.38, 0.14), emit_strength=5)
tube   = node_mat('Tube',   (1.0, 0.6, 0.3),    rough=0.2, dirt=0.0, bump=0, emit=(1.0, 0.5, 0.2), emit_strength=2.5)
glass  = node_mat('Glass',  (0.9, 0.95, 0.9),   rough=0.05, dirt=0.05, bump=0, transmission=1.0)
MATS = [coral, cream, brass, steel, dark, glow, tube, glass]
C, CR, B, S, D, G, T, GL = range(8)

def lathe(bm, prof, center, segs=40, mat=0):
    cx, cy, cz = center
    ring_prev = None; rings = []
    for (r, z) in prof:
        ring = [bm.verts.new((cx + r*math.cos(2*math.pi*i/segs), cy + r*math.sin(2*math.pi*i/segs), cz + z)) for i in range(segs)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            f = bm.faces.new((a[i], a[(i+1)%segs], b[(i+1)%segs], b[i])); f.material_index = mat; f.smooth = True
    return rings

def sphere(bm, c, r, mat, segs=24, scale=(1,1,1)):
    m = Matrix.Translation(Vector(c)) @ Matrix.Diagonal((*scale, 1))
    res = bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs//2, radius=r, matrix=m)
    for f in {f for v in res['verts'] for f in v.link_faces}:
        f.material_index = mat; f.smooth = True

def ring(bm, c, r_in, r_out, depth, mat, segs=40):
    c = Vector(c); rs = []
    for (r, y) in ((r_out, depth/2), (r_out, -depth/2), (r_in, -depth/2), (r_in, depth/2)):
        rs.append([bm.verts.new(c + Vector((r*math.cos(2*math.pi*i/segs), y, r*math.sin(2*math.pi*i/segs)))) for i in range(segs)])
    for a, b in zip(rs, rs[1:] + rs[:1]):
        for i in range(segs):
            f = bm.faces.new((a[i], a[(i+1)%segs], b[(i+1)%segs], b[i])); f.material_index = mat; f.smooth = True

def rot_x(a): return Matrix.Rotation(math.radians(a), 4, 'X')
def rot_y(a): return Matrix.Rotation(math.radians(a), 4, 'Y')

bm = bmesh.new()

# ---------- legs (Protectron-style stance, ~1.9 m total) ----------
for sx in (-1, 1):
    x = 0.20 * sx
    box(bm, (x, 0.04, 0.06), (0.26, 0.40, 0.12), S)             # foot
    box(bm, (x, -0.10, 0.13), (0.22, 0.10, 0.05), B)            # toe plate
    cyl(bm, (x, 0.0, 0.30), 0.075, 0.36, 16, S)                 # shin
    for k in range(5):                                          # shin bellows
        cyl(bm, (x, 0.0, 0.17 + k*0.06), 0.09, 0.03, 16, D)
    sphere(bm, (x, 0.0, 0.52), 0.10, B)                         # knee
    cyl(bm, (x, 0.0, 0.70), 0.085, 0.30, 16, C)                 # thigh
    sphere(bm, (x, 0.0, 0.86), 0.09, S)                         # hip ball

# pelvis / waist ring
cyl(bm, (0, 0, 0.92), 0.30, 0.10, 32, S)
cyl(bm, (0, 0, 0.98), 0.33, 0.04, 32, B)

# ---------- torso: rounded barrel ----------
lathe(bm, [(0.0,0.0),(0.30,0.0),(0.38,0.06),(0.42,0.18),(0.43,0.36),(0.41,0.50),(0.35,0.58),(0.22,0.62),(0.0,0.63)],
      (0, 0, 1.0), 40, C)
cyl(bm, (0, 0, 1.30), 0.437, 0.06, 40, CR)                      # cream belly band
for i in range(20):                                             # rivets on band
    a = 2*math.pi*i/20
    sphere(bm, (0.445*math.cos(a), 0.445*math.sin(a), 1.30), 0.012, B, 8)

# chest porthole (front is -Y)
por = Vector((0, -0.405, 1.40))
ring(bm, por + Vector((0, -0.02, 0)), 0.145, 0.175, 0.05, B)
cyl(bm, por + Vector((0, 0.0, 0)), 0.15, 0.03, 40, D, rot_x(90))
for sx in (-1, 1):                                              # tape reels (its memory)
    rc = por + Vector((0.07*sx, -0.022, 0.03))
    cyl(bm, rc, 0.055, 0.012, 24, CR, rot_x(90))
    cyl(bm, rc + Vector((0, -0.008, 0)), 0.014, 0.01, 12, B, rot_x(90))
    cyl(bm, rc + Vector((0, 0.002, 0)), 0.04, 0.012, 24, D, rot_x(90))
box(bm, por + Vector((0, -0.02, -0.025)), (0.14, 0.004, 0.012), D)  # tape span
for k in range(3):                                              # glowing valve tubes
    tc = por + Vector((-0.06 + k*0.06, -0.02, -0.085))
    cyl(bm, tc, 0.014, 0.045, 10, T)
cyl(bm, por + Vector((0, -0.038, 0)), 0.147, 0.006, 40, GL, rot_x(90))  # glass

# side vents
for sx in (-1, 1):
    for k in range(4):
        box(bm, (0.42*sx, 0.0, 1.10 + k*0.045), (0.03, 0.22, 0.018), D)

# ---------- shoulders + bellows arms ----------
for sx in (-1, 1):
    sh = Vector((0.47*sx, 0, 1.50))
    sphere(bm, sh, 0.11, S)
    cyl(bm, sh + Vector((0.04*sx,0,0)), 0.125, 0.05, 24, B, rot_y(90))
    # upper arm angled down/out, forearm forward (friendly pose)
    elbow = sh + Vector((0.10*sx, -0.06, -0.36))
    hand  = elbow + Vector((0.02*sx, -0.30, -0.06)) if sx > 0 else elbow + Vector((0.04*sx, -0.12, -0.30))
    for (p, q) in ((sh, elbow), (elbow, hand)):
        d = (q - p); L = d.length; n = 7
        qrot = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for k in range(n):
            c = p + d * ((k + 0.5) / n)
            cyl(bm, c, 0.065 if k % 2 == 0 else 0.055, L/n*0.95, 16, D if k % 2 else S, qrot)
    sphere(bm, elbow, 0.075, B)
    # hand: wrist cuff + three fingers
    d = (hand - elbow).normalized()
    qrot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    cyl(bm, hand, 0.07, 0.06, 16, C, qrot)
    side = d.cross(Vector((0,0,1))).normalized() if abs(d.z) < 0.9 else Vector((1,0,0))
    up = side.cross(d).normalized()
    for k, off in enumerate((side*0.035, -side*0.035, up*0.04)):
        base = hand + d*0.04 + off
        mid = base + d*0.06 + off*0.6
        tip = mid + d*0.05 - off*0.5
        bar(bm, base, mid, 0.022, S); bar(bm, mid, tip, 0.02, S)
        sphere(bm, mid, 0.016, B, 8)

# ---------- neck + head ----------
cyl(bm, (0, 0, 1.66), 0.08, 0.08, 16, S)
for k in range(3):
    cyl(bm, (0, 0, 1.64 + k*0.025), 0.10, 0.012, 20, B)
lathe(bm, [(0.0,0.0),(0.18,0.0),(0.22,0.03),(0.23,0.12),(0.22,0.20),(0.19,0.22),(0.0,0.22)], (0,0,1.70), 40, CR)
hc = Vector((0, -0.245, 1.81))                                   # face lens
ring(bm, hc + Vector((0, -0.015, 0)), 0.092, 0.115, 0.05, B)
cyl(bm, hc + Vector((0, 0.01, 0)), 0.095, 0.03, 40, D, rot_x(90))
# Spark starburst inside lens
rays = [0.088,0.06,0.08,0.065,0.088,0.055,0.078,0.062,0.084,0.058,0.075,0.066]
for i, L in enumerate(rays):
    a = 2*math.pi*i/len(rays) + 0.13
    p1 = hc + Vector((0.0*math.cos(a), -0.008, 0.0*math.sin(a)))
    p2 = hc + Vector((L*math.cos(a), -0.008, L*math.sin(a)))
    v = [bm.verts.new(p1 + Vector((-math.sin(a), 0, math.cos(a)))*0.02),
         bm.verts.new(p2),
         bm.verts.new(p1 - Vector((-math.sin(a), 0, math.cos(a)))*0.02)]
    f = bm.faces.new(v); f.material_index = G
sphere(bm, hc + Vector((0,-0.004,0)), 0.012, G, 12)
# speaker grille under the lens
for k in range(4):
    box(bm, (0, -0.226, 1.725 + k*0.012), (0.12, 0.01, 0.005), D)
# ear knobs
for sx in (-1, 1):
    cyl(bm, (0.235*sx, 0, 1.81), 0.045, 0.03, 20, B, rot_y(90))
    cyl(bm, (0.255*sx, 0, 1.81), 0.02, 0.03, 12, C, rot_y(90))
# glass dome cap with valves inside
lathe(bm, [(0.17,0.0),(0.16,0.06),(0.13,0.11),(0.08,0.14),(0.0,0.15)], (0,0,1.92), 40, GL)
for k in range(5):
    a = 2*math.pi*k/5
    cyl(bm, (0.07*math.cos(a), 0.07*math.sin(a), 1.97), 0.016, 0.07, 10, T)
cyl(bm, (0, 0, 1.97), 0.02, 0.09, 10, G)
# DJ antenna
bar(bm, (0.12, 0.06, 1.90), (0.18, 0.10, 2.22), 0.012, S)
sphere(bm, (0.18, 0.10, 2.23), 0.022, G, 12)

robot = new_obj('Claude67', bm, MATS)

# stencil text on the back plate + chest
def label(txt, loc, rot, size, mat):
    cu = bpy.data.curves.new(txt, 'FONT'); cu.body = txt; cu.size = size; cu.extrude = 0.002
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    ob = bpy.data.objects.new(txt, cu); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot; cu.materials.append(mat)
    return ob
label('CLAUDE', (0, -0.437, 1.205), (math.radians(90), 0, 0), 0.075, cream)
label('MODEL 6.7', (0, -0.425, 1.12), (math.radians(90)+0.12, 0, 0), 0.045, cream)

# ---------- set ----------
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=30)
dirt = node_mat('Dirt', (0.075, 0.06, 0.04), rough=0.95, noise_scale=2.5, dirt=0.6, bump=0.6)
new_obj('Ground', bm, [dirt])
bm = bmesh.new()
for i in range(40):
    a = random.uniform(0, 2*math.pi); r = random.uniform(1.2, 6)
    s = random.uniform(0.05, 0.3)
    box(bm, (r*math.cos(a), r*math.sin(a)+2, s/3), (s, s*random.uniform(0.6,1.4), s*0.6), 0,
        Matrix.Rotation(random.uniform(0,3), 4, 'Z'))
conc = node_mat('Concrete', (0.16, 0.15, 0.13), rough=0.9, noise_scale=5, dirt=0.5)
new_obj('Rubble', bm, [conc])

world_sky(0.25, sun_elev=10, sun_rot=210)
sun(16, 215, energy=4.5, color=(1, 0.82, 0.62))
fill = bpy.data.lights.new('Fill', 'AREA'); fill.energy = 120; fill.size = 3; fill.color = (0.7, 0.8, 1.0)
fo = bpy.data.objects.new('Fill', fill); bpy.context.scene.collection.objects.link(fo)
fo.location = (-2.5, -2.5, 2.5); fo.rotation_euler = (math.radians(55), 0, math.radians(-45))

print('TRIS', tri_count([robot]))
setup_render((1200, 1400), int(os.environ.get('SAMPLES', 40)))
bpy.context.scene.view_settings.exposure = -0.2
views = {
  'three_quarter': ((1.9, -3.2, 1.55), (0, 0, 1.1), 50),
  'face':          ((0.75, -1.75, 1.95), (0, 0, 1.80), 70),
  'side_back':     ((2.8, 2.0, 1.4), (0, 0, 1.1), 50),
}
only = os.environ.get('VIEWS')
for k, (loc, tgt, lens) in views.items():
    if only and k not in only.split(','): continue
    render(camera(loc, tgt, lens), f'{OUT}/claude67_{k}.png')
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/claude67.blend')
