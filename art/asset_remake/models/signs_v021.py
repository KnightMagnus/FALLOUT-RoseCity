"""New v0.2.1 neon signs for places that have no custom sign: Hollywood Theatre marquee, Stark's Vacuums, OMSI.
Same approach as whitestag.py / signs.py: metres, Z up, front towards -Y, tube lettering over sheet metal, some tubes and bulbs dead.
Used by work/v021/export_v021.py: build(name) leaves the lit scene in memory and returns its export settings."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import reset, new_obj, node_mat, box, bar, cyl
PI = math.pi; M = {}; MI = {}; F = {}
T = lambda x, y, z: Matrix.Translation((x, y, z))
RZ = lambda d: Matrix.Rotation(math.radians(d), 4, 'Z')
UP = Matrix.Rotation(PI / 2, 4, 'X')                             # text plane -> upright, facing -Y


def palette():
    M.clear()
    def neon(k, col): M[k] = node_mat('N21' + k, tuple(c * .6 + .25 for c in col), rough=.15, noise_scale=8, dirt=.25, bump=0, emit=col, emit_strength=25)
    def dead(k, col): M[k] = node_mat('N21' + k, col, rough=.3, noise_scale=6, dirt=.5, bump=0)
    neon('NeonRed', (1., .10, .05)); neon('NeonTeal', (.10, .85, .80)); neon('NeonGold', (1., .62, .16)); neon('NeonWhite', (.85, .90, 1.)); neon('Bulb', (1., .74, .36))
    dead('DeadRed', (.30, .16, .14)); dead('DeadTeal', (.17, .25, .25)); dead('DeadWhite', (.30, .30, .30)); dead('DeadBulb', (.33, .30, .26))
    def pm(k, *a, **kw): M[k] = node_mat('N21' + k, *a, **kw)
    pm('Steel', (.15, .15, .15), rough=.5, metal=.8, noise_scale=1.5, dirt=.4, rust=.3)
    pm('RedEnamel', (.36, .045, .035), rough=.5, metal=.2, noise_scale=1.2, dirt=.5, rust=.06, stretch=.3)
    pm('Cream', (.70, .62, .44), rough=.6, noise_scale=.9, dirt=.55, dirt_col=(.30, .20, .12), rust=.0, stretch=.25)
    pm('Teal', (.045, .20, .20), rough=.5, metal=.2, noise_scale=1.0, dirt=.5, rust=.04, stretch=.3)
    pm('Navy', (.030, .040, .075), rough=.55, metal=.2, noise_scale=1.0, dirt=.5, rust=.04, stretch=.3)
    pm('Gold', (.50, .33, .11), rough=.4, metal=.7, noise_scale=2.0, dirt=.5)
    pm('Letter', (.035, .030, .028), rough=.6, noise_scale=3, dirt=.3, bump=0)
    pm('Concrete', (.38, .36, .32), rough=.9, noise_scale=1.2, dirt=.5)
    MI.clear(); MI.update({k: i for i, k in enumerate(M)}); F.clear()


def obj(name, bm): bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); return new_obj(name, bm, list(M.values()))


def font(n):
    if n not in F: F[n] = bpy.data.fonts.load('C:/Windows/Fonts/' + n if not os.path.isabs(n) else n)
    return F[n]


def letters(body, fnt, X, width=None, height=None, body_mat=None, depth=.05, tube=None, r=.02, gap=.05, dead=(), dead_mat=None, skip=(), spacing=1., sink=0.):
    """Sheet-metal letters with a neon outline standing off in front. X places the centre; width or height sets the size.
    dead: letters whose tube is out; skip: letters that have dropped off."""
    out = []; txt = ''.join(body)
    def make(mat, kind):
        cu = bpy.data.curves.new(txt, 'FONT'); cu.body = txt; cu.font = font(fnt); cu.align_x = cu.align_y = 'CENTER'; cu.size = 1; cu.space_character = spacing
        ob = bpy.data.objects.new(txt + kind, cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
        c = [Vector(v) for v in ob.bound_box]; lo = [min(v[i] for v in c) for i in (0, 1)]; hi = [max(v[i] for v in c) for i in (0, 1)]
        f = width / (hi[0] - lo[0]) if width else height / (hi[1] - lo[1]); cu.materials.append(M[mat])
        ob.matrix_world = X @ UP @ Matrix.Scale(f, 4) @ T(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0); out.append(ob); return cu, f, ob
    if body_mat:
        cu, f, ob = make(body_mat, '_body'); cu.extrude = depth / 2 / f
        if skip: cu.materials.append(M['Hidden'])
    if tube:
        cu, f, ob = make(tube, '_tube'); cu.fill_mode = 'NONE'; cu.bevel_depth = r / f; cu.bevel_resolution = 0; ob.matrix_world = X @ T(0, -gap - depth / 2, 0) @ X.inverted() @ ob.matrix_world
        if dead:
            cu.materials.append(M[dead_mat or 'DeadRed'])
            for i in dead: cu.body_format[i].material_index = 1
    return out


def tube(name, pts, mat, r=.022, closed=False, X=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 0; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_cyclic_u = closed; cu.materials.append(M[mat]); ob = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(ob)
    if X is not None: ob.matrix_world = X
    return ob


def slab(bm, pts, y0, y1, mat, face=None):
    """Outline in x,z pushed from y0 (front) to y1."""
    f = [bm.verts.new((x, y0, z)) for x, z in pts]; b = [bm.verts.new((x, y1, z)) for x, z in pts]; n = len(pts)
    bm.faces.new(f).material_index = MI[face or mat]; bm.faces.new(b[::-1]).material_index = MI[mat]
    for i in range(n): bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n])).material_index = MI[mat]


def plan(bm, pts, z0, z1, mat):
    """Outline in x,y pushed from z0 to z1."""
    f = [bm.verts.new((x, y, z0)) for x, y in pts]; b = [bm.verts.new((x, y, z1)) for x, y in pts]; n = len(pts)
    bm.faces.new(f[::-1]).material_index = MI[mat]; bm.faces.new(b).material_index = MI[mat]
    for i in range(n): bm.faces.new((f[i], f[(i + 1) % n], b[(i + 1) % n], b[i])).material_index = MI[mat]


def bulb(bm, p, r=.05, lit=.68):
    """Small bulb; some are dead, some gone."""
    q = random.random()
    if q > .93: return
    k = MI['Bulb' if q < lit else 'DeadBulb']
    for v in bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r, matrix=T(*p))['verts']:
        for f in v.link_faces: f.material_index = k


def offset(pts, d):
    """Grow an x,y outline whose first and last points sit on the wall (y = 0)."""
    n = len(pts); out = []
    for i, p in enumerate(pts):
        p = Vector(p)
        def nrm(a, b): e = (Vector(b) - Vector(a)).normalized(); return Vector((e.y, -e.x))
        ns = ([nrm(pts[i - 1], pts[i])] if i else []) + ([nrm(pts[i], pts[i + 1])] if i < n - 1 else []); s = sum(ns, Vector((0, 0))).normalized(); q = p + s * d / max(.4, s.dot(ns[0]))
        if i in (0, n - 1): q = Vector((p.x + (d if p.x > 0 else -d) * 1.1, 0))
        out.append((q.x, q.y))
    return out


# ------------------------------------------------------------------ Hollywood Theatre
def hollywood():
    """Origin: on the wall, centred, at the underside of the canopy."""
    random.seed(1926); P = [(-3.5, 0), (-2.45, -1.75), (2.45, -1.75), (3.5, 0)]; H = 1.50; bm = bmesh.new()
    plan(bm, P, 0, H, 'RedEnamel'); plan(bm, offset(P, .10), -.09, .10, 'Gold'); plan(bm, offset(P, .10), H - .10, H + .06, 'Gold'); plan(bm, offset(P, .16), H + .06, H + .13, 'RedEnamel')
    sides = []
    for a, b in zip(P, P[1:]):                                    # letter boards: one wide, two slanted
        a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; ang = math.atan2(b.y - a.y, b.x - a.x); X = Matrix.Translation((a + b) / 2) @ Matrix.Rotation(ang, 4, 'Z'); sides.append((X, L))
        bx = bmesh.new(); w = L - .34; slab(bx, [(-w / 2, .22), (w / 2, .22), (w / 2, H - .22), (-w / 2, H - .22)], -.035, .02, 'Gold', 'Cream')
        for z in (.575, .925): box(bx, (0, -.045, z - .155), (w - .06, .02, .018), MI['Steel'])
        n = round((L - .1) / .29)
        for i in range(n + 1):
            x = -L / 2 + .05 + (L - .1) * i / n
            for z in (.165, H - .165): bulb(bx, (x, -.045, z), .042)
        bx.transform(X); me = bpy.data.meshes.new('t'); bx.to_mesh(me); bx.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    for ix in range(9):                                           # bulbs under the canopy
        for iy in range(4):
            x, y = -2.4 + .6 * ix, -.30 - .40 * iy
            if abs(x) < 3.2 + y * .62: bulb(bm, (x, y, -.10), .05, .6)
    for x in (-2.5, 2.5):                                         # tie rods back to the facade
        bar(bm, (x, -1.45, H + .10), (x, -.10, 3.85), .045, MI['Steel']); box(bm, (x, -.06, 3.85), (.22, .12, .22), MI['Steel'])
    for x in [-2.05 + .5125 * i for i in range(9)]: bar(bm, (x, -1.45, H + .10), (x, -1.45, H + 1.02), .035, MI['Steel'])
    for z in (H + .30, H + .92): bar(bm, (-2.15, -1.43, z), (2.15, -1.43, z), .035, MI['Steel'])
    for x in (-2.05, 2.05): bar(bm, (x, -1.43, H + .92), (x, -.75, H + .10), .03, MI['Steel'])
    obj('Canopy', bm)
    letters('HOLLYWOOD', 'ariblk.ttf', T(0, -1.53, H + .60), width=4.25, body_mat='RedEnamel', depth=.07, tube='NeonRed', r=.019, gap=.045, dead=(5, 8), spacing=1.06)
    E = offset(P, .10)
    for z, k, r in ((0.005, 'NeonTeal', .020), (H - .02, 'NeonGold', .020)): tube('edge%g' % z, [(x * (1 + .012), y - .035 if y else -.02, z) for x, y in E], k, r)
    X, L = sides[1]
    def line(X, z, body, gap_=.125, h=.215, seed=0):              # hung black letters, some lost, some slipped
        rnd = random.Random(seed); n = len(body); x = -n * gap_ * 1.42 / 2
        for c in body:
            x += gap_ * 1.42
            if c == ' ' or (c.isalnum() and rnd.random() < .10): continue
            tilt = rnd.choice((0, 0, 0, 0, 0, 0, -9, 7)); letters(c, 'arialbd.ttf', X @ T(x - gap_ * .7, -.047, z - (.012 if tilt else 0)) @ Matrix.Rotation(math.radians(tilt), 4, 'Y'), height=h if c not in '.' else .04, body_mat='Letter', depth=.016)
    line(X, .925, 'THE LONG RIDE HOME', seed=4); line(X, .575, 'SATURDAYS 2 PM', seed=11)
    line(sides[0][0], .925, '5 REELS', seed=2); line(sides[0][0], .575, 'OF 6', seed=3); line(sides[2][0], .925, 'COOPER', seed=9); line(sides[2][0], .575, 'HOWARD', seed=6)
    return dict(rel='HollywoodMarquee', ckw=dict(mind=.30, minlen=1.2, maxtri=1500), ref='the real theatre\'s canopy marquee (wide front, slanted ends, HOLLYWOOD above the boards); bulb-edged theatre marquees of the base game')


# ------------------------------------------------------------------ Stark's Vacuums
def arc(cx, cz, rx, rz, a0, a1, n, tilt=0.):
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)); o = []
    for i in range(n + 1): a = math.radians(a0 + (a1 - a0) * i / n); x, z = rx * math.cos(a), rz * math.sin(a); o.append((cx + x * c - z * s, cz + x * s + z * c))
    return o


def starks():
    """Origin: on the roof edge of the low street wing, centred. The roof behind rises 1 in 5."""
    random.seed(1932); bm = bmesh.new(); Y = -.05
    for x in (-3.9, -2.3, -.7, .9, 2.5, 4.1):
        bar(bm, (x, .16, -.02), (x, .16, 2.45), .09, MI['Steel']); bar(bm, (x, .16, 2.0), (x, 1.75, .34), .06, MI['Steel']); box(bm, (x, .16, .03), (.26, .26, .06), MI['Steel']); box(bm, (x, 1.75, .35), (.22, .22, .05), MI['Steel'])
    for z in (.34, 1.22, 2.10): bar(bm, (-4.0, .10, z), (4.2, .10, z), .06, MI['Steel'])
    slab(bm, [(-4.1, .38), (2.05, .38), (2.05, 1.12), (-4.1, 1.12)], Y - .10, Y + .10, 'RedEnamel'); slab(bm, [(-4.0, .46), (1.95, .46), (1.95, 1.04), (-4.0, 1.04)], Y - .125, Y - .10, 'Gold', 'Cream')
    # the vacuum cleaner: floor head, bag and handle in sheet metal
    cx = 2.65; tilt = -24; head = [(cx - .55, .34), (cx + .70, .34), (cx + .70, .56), (cx + .40, .86), (cx - .05, .86), (cx - .55, .60)]
    bag = arc(cx + .74, 1.72, .36, .92, -90, 270, 22, tilt)[:-1]
    slab(bm, head, Y - .16, Y + .06, 'Teal'); slab(bm, bag, Y - .12, Y + .06, 'RedEnamel')
    for x in (cx - .25, cx + .45): cyl(bm, (x, Y - .14, .33), .12, .10, 12, MI['Steel'], Matrix.Rotation(PI / 2, 4, 'X'))
    top = Vector((cx + .74 + .92 * math.sin(math.radians(-tilt)), 0, 1.72 + .92 * math.cos(math.radians(tilt)))); dr = Vector((math.sin(math.radians(-tilt)), 0, math.cos(math.radians(tilt)))); bar(bm, tuple(top + Vector((0, Y, 0)) - dr * .1), tuple(top + dr * .62 + Vector((0, Y, 0))), .07, MI['Steel']); obj('Frame', bm)
    letters("STARK'S", 'ariblk.ttf', T(-1.03, Y - .02, 1.80), width=5.9, body_mat='RedEnamel', depth=.12, tube='NeonRed', r=.024, gap=.055, spacing=1.03)
    letters('VACUUM CLEANERS', 'arialbd.ttf', T(-1.03, Y - .135, .75), width=5.45, body_mat='Navy', depth=.03, tube='NeonTeal', r=.015, gap=.035, dead=(5, 11, 12), dead_mat='DeadTeal', spacing=1.05)
    y = Y - .20; shrink = lambda P, f: [((x - sum(p[0] for p in P) / len(P)) * f + sum(p[0] for p in P) / len(P), y, (z - sum(p[1] for p in P) / len(P)) * f + sum(p[1] for p in P) / len(P)) for x, z in P]
    tube('head', shrink(head, .88), 'NeonTeal', .022, True); tube('bag', shrink(bag, .86), 'NeonGold', .022, True)
    tube('seam', [(x, y, z) for x, z in (lambda c, s: [(cx + .74 + t * s, 1.72 + t * c) for t in (-.62, .62)])(math.cos(math.radians(tilt)), math.sin(math.radians(-tilt)))], 'DeadRed', .018)
    e = top + dr * .62; tube('handle', [(top.x, y, top.z), (e.x, y, e.z), (e.x + .16, y, e.z + .10), (e.x + .30, y, e.z - .02), (e.x + .24, y, e.z - .16)], 'NeonTeal', .022)
    return dict(rel='StarksVacuumsSign', ckw=dict(mind=.16, minlen=.9, maxtri=1200), ref='the real shop\'s red neon STARK\'S Vacuum Cleaners sign for the wording and colour; the upright cleaner is our own drawing')


# ------------------------------------------------------------------ OMSI
def omsi():
    """Freestanding, readable from both sides. Origin: ground, centred."""
    random.seed(1949); bm = bmesh.new(); box(bm, (0, 0, .10), (1.9, 1.15, 1.2), MI['Concrete']); box(bm, (0, 0, .74), (1.6, .85, .10), MI['Concrete'])
    slab(bm, [(-.62, .75), (.34, .75), (.16, 5.15), (-.34, 5.15)], -.16, .16, 'Teal')                     # tapering fin
    for s in (-1, 1): slab(bm, [(-.50, .95), (-.42, .95), (-.23, 4.95), (-.29, 4.95)], s * .174, s * .15, 'Gold')
    slab(bm, [(-1.75, 3.0), (1.95, 3.0), (1.75, 4.25), (-1.95, 4.25)], -.26, .26, 'Navy'); slab(bm, [(-1.35, 2.48), (1.55, 2.48), (1.55, 2.86), (-1.35, 2.86)], -.18, .18, 'Gold')
    for s in (-1, 1): slab(bm, [(-1.30, 2.52), (1.50, 2.52), (1.50, 2.82), (-1.30, 2.82)], s * .20, s * .17, 'Cream')
    c = Vector((-.09, 0, 6.02)); bar(bm, (-.09, 0, 5.1), tuple(c), .10, MI['Steel'])
    for a in (90, 210, 330): p = Vector((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))) * .80; bar(bm, tuple(c), tuple(c + p * .42), .03, MI['Steel'])
    for p in ((0, 0, 0), (.13, .05, .06), (-.11, -.06, .08), (.02, -.09, -.12)):
        for v in bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.15, matrix=Matrix.Translation(c + Vector(p)))['verts']:
            for f in v.link_faces: f.material_index = MI['RedEnamel']
    obj('Pylon', bm)
    for i, (a, k) in enumerate(((0, 'NeonTeal'), (60, 'DeadTeal'), (120, 'NeonTeal'))):                   # electron orbits, one out
        o = [(x, 0, z) for x, z in arc(0, 0, .95, .30, 0, 360, 26, a)[:-1]]; tube('orbit%d' % i, o, k, .024, True, Matrix.Translation(c) @ T(0, (-.02, 0, .02)[i], 0))
        q = math.radians((200, 75, 310)[i]); x, z = .95 * math.cos(q), .30 * math.sin(q); t = math.radians(a); e = c + Vector((x * math.cos(t) - z * math.sin(t), 0, x * math.sin(t) + z * math.cos(t)))
        b2 = bmesh.new()
        for v in bmesh.ops.create_icosphere(b2, subdivisions=1, radius=.085, matrix=Matrix.Translation(e))['verts']:
            for f in v.link_faces: f.material_index = MI['Bulb' if i != 1 else 'DeadBulb']
        obj('electron%d' % i, b2)
    for s, R_ in ((1, Matrix()), (-1, RZ(180))):
        X = R_ @ T(0, -.285, 3.625); letters('OMSI', 'ariblk.ttf', X, width=2.95, body_mat='Cream', depth=.05, tube='NeonRed', r=.024, gap=.05, dead=(2,) if s > 0 else (0,), spacing=1.05)
        letters('SCIENCE & INDUSTRY', 'arialbd.ttf', R_ @ T(.10 * s, -.205, 2.67), width=2.45, body_mat='Letter', depth=.02)
        tube('frame%d' % s, [(x, -.29, z) for x, z in ((-1.62, 3.10), (1.81, 3.10), (1.64, 4.15), (-1.80, 4.15))] if s > 0 else [(-x, .29, z) for x, z in ((-1.81, 3.10), (1.62, 3.10), (1.80, 4.15), (-1.64, 4.15))], 'NeonGold', .018, True)
    return dict(rel='OMSISign', ckw=dict(mind=.25, minlen=.9, maxtri=900), ref='1950s roadside pylon signs and the atom-age look of the base game; founded 1949, so period-correct')


def build(name):
    reset(); palette(); return dict(hollywood=hollywood, starks=starks, omsi=omsi)[name]()
