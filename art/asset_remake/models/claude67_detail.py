"""CLAUDE 6.7, detail pass: runs the approved claude67.py step by step with finer versions of its shapes (bevels, rounder turnings),
then adds seams, hatches, rivets, cables, ribs, stencils and worn edges on top. Same parts, places, colours and pose. claude67.py is only read.
usage: blender -b --python claude67_detail.py -- OUTDIR      (SAMPLES, VIEWS as in claude67.py)"""
import sys, os, math, bpy, bmesh, random as rnd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix
SRC = open(os.path.join(HERE, 'claude67.py'), encoding='utf8').read(); ns = {'__file__': os.path.join(HERE, 'claude67.py'), '__name__': 'c67'}
i0, i1 = SRC.index('bm = bmesh.new()\n\n# ---------- legs'), SRC.index("robot = new_obj('Claude67'")
exec(compile(SRC[:i0], 'claude67_a', 'exec'), ns)
ex = open(os.path.join(HERE, 'work', 'export_pipe', 'claude67_export.py'), encoding='utf8').read(); t = {}; import numpy as np; t['np'] = np
exec(ex[ex.index('PARTS = []'):ex.index('def main')], t); NAMES, tag = t['NAMES'], t['tag']
C, CR, B, S, D, G, T, GL = range(8); bm = bmesh.new(); ly = bm.faces.layers.int.new('part'); CUR = ['Torso']; R = rnd.Random(670)
def F(vs, mat, smooth=True):
    f = bm.faces.new(vs); f.material_index = mat; f.smooth = smooth; f[ly] = NAMES.index(CUR[0]); return f
def at(tagname): CUR[0] = tagname
# ---------------------------------------------------------------- finer shapes
def turn(M, prof, segs, mat):                                     # closed turning about local Z; r = 0 ends close on one point
    rings = [[bm.verts.new(M @ Vector((0, 0, z)))] if r < 1e-6 else [bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z))) for i in range(segs)] for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            if len(a) == 1: F((a[0], b[j], b[i]), mat)
            elif len(b) == 1: F((a[i], a[j], b[0]), mat)
            else: F((a[i], a[j], b[j], b[i]), mat)
def can(M, r, h, segs, mat, c=None, hole=False):                   # cylinder with chamfered rims
    c = min(.005, h * .25, r * .25) if c is None else c
    if r < .025: turn(M, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], min(segs, 10), mat); return
    turn(M, [(0, -h / 2), (r - c, -h / 2), (r, -h / 2 + c), (r, h / 2 - c), (r - c, h / 2), (0, h / 2)], segs, mat)
def hoop(M, r, w, segs, mat):                                      # thin half-round band, inner edge sunk in what it sits on
    turn(M, [(r - w, -w), (r, -w * .45), (r, w * .45), (r - w, w)], segs, mat)
def brick(M, size, mat, c=None):                                   # box with chamfered edges
    h = [x / 2 for x in size]
    if sorted(size)[1] < .018 or min(size) < .0065:                # too small for a visible bevel
        q = [[[bm.verts.new(M @ Vector((x, y, z))) for z in (-h[2], h[2])] for y in (-h[1], h[1])] for x in (-h[0], h[0])]; w = lambda i: q[i >> 2][i >> 1 & 1][i & 1]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): F([w(i) for i in f], mat, False)
        return
    c = min(.006, min(size) * .22) if c is None else c; v = {}
    for sx in (0, 1):
        for sy in (0, 1):
            for sz in (0, 1):
                s = (sx, sy, sz)
                for a in range(3): v[s, a] = bm.verts.new(M @ Vector([(2 * s[k] - 1) * (h[k] - (0 if k == a else c)) for k in range(3)]))
    def cor(a, sa, b, sb, k, sk): q = [0, 0, 0]; q[a], q[b], q[k] = sa, sb, sk; return tuple(q)
    for a in range(3):
        b, k = (a + 1) % 3, (a + 2) % 3
        for s in (0, 1): F([v[cor(a, s, b, x, k, y), a] for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))], mat, False)
        for s in (0, 1):
            for u in (0, 1): F([v[cor(a, s, b, u, k, 0), a], v[cor(a, s, b, u, k, 1), a], v[cor(a, s, b, u, k, 1), b], v[cor(a, s, b, u, k, 0), b]], mat, False)
    for s in {q for q, _ in v}: F([v[s, a] for a in range(3)], mat, False)
def ball(M, r, segs, rings, mat, half=False):
    n = rings; a0 = 0 if half else -math.pi / 2; pr = [(r * math.cos(a), r * math.sin(a)) for a in [a0 + (math.pi / 2 - a0) * i / n for i in range(n + 1)]]; pr[-1] = (0, pr[-1][1])
    if not half: pr[0] = (0, pr[0][1])
    else: pr = [(0, -r * .1)] + [(pr[0][0], -r * .1)] + pr[1:]
    turn(M, pr, segs, mat)
def cut(prof):                                                     # knock the corner off each profile point: rounder, never outside the approved outline
    o = [prof[0]]
    for a, b, c in zip(prof, prof[1:], prof[2:]): o += [tuple(y + (x - y) * .28 for x, y in zip(a, b)), tuple(y + (x - y) * .28 for x, y in zip(c, b))]
    return o + [prof[-1]]
def TR(p): return Matrix.Translation(Vector(p))
def aim(p, d, up='Y'): return TR(p) @ Vector(d).normalized().to_track_quat('Z', up).to_matrix().to_4x4()
# the approved script's own helpers, redirected
def n_lathe(b, prof, c, segs=40, mat=0):
    at(tag((c[0], c[1], c[2] + (.1 if c[2] > 1.5 else .3)), 500)); turn(TR(c), cut(prof), 48 if mat != GL else 32, mat)
def n_sphere(b, c, r, mat, segs=24, scale=(1, 1, 1)): at(tag(c, 528 if segs == 24 else 48)); ball(TR(c), r, *((20, 10) if segs == 24 else (6, 4) if r < .014 else (8, 5) if r < .02 else (12, 8)), mat)
def n_ring(b, c, ri, ro, d, mat, segs=40):
    at(tag(c, 320)); k = .007; turn(TR(c) @ Matrix.Rotation(math.radians(90), 4, 'X'), [(ri, -d / 2), (ro - k, -d / 2), (ro, -d / 2 + k), (ro, d / 2 - k), (ro - k, d / 2), (ri + k, d / 2), (ri, d / 2 - k), (ri, -d / 2)], 44, mat)
def n_cyl(b, c, r, depth, segs=10, mat=0, rot=None): at(tag(c, 92 if mat == B and abs(r - .125) < 1e-6 else 60)); can(TR(c) @ (rot or Matrix()), r, depth, {10: 10, 16: 18, 20: 20, 24: 24, 32: 36, 40: 44}.get(segs, segs), mat)
def n_box(b, c, size, mat=0, rot=None): at(tag(c, 12)); brick(TR(c) @ (rot or Matrix()), size, mat)
def n_bar(b, p, q, w, mat=0): p, q = Vector(p), Vector(q); at(tag((p + q) / 2, 12)); brick(aim((p + q) / 2, q - p), (w, w, (q - p).length), mat)
ns.update(bm=bm, lathe=n_lathe, sphere=n_sphere, ring=n_ring, cyl=n_cyl, box=n_box, bar=n_bar)
exec(compile(SRC[i0:i1].replace('bm = bmesh.new()\n', '', 1), 'claude67_b', 'exec'), ns)
def tris(): return sum(len(f.verts) - 2 for f in bm.faces)
base = tris()
# ---------------------------------------------------------------- added detail
def rivet(M, r, mat=B): turn(M, [(r, -r * .1), (r * .72, r * .55), (0, r * .8)], 6, mat)
def bolt(M, r, mat=S, h=None): h = h or r * .7; turn(M, [(r, -h * .3), (r, h), (0, h)], 6, mat)
def screw(M, r, mat=B): turn(M, [(r, -r * .2), (r * .85, r * .5), (0, r * .5)], 8, mat); m = M @ Matrix.Rotation(R.uniform(0, 3), 4, 'Z') @ TR((0, 0, r * .56)); F([bm.verts.new(m @ Vector((x * r * .75, y * r * .16, 0))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], D, False)
def cable(pts, r, mat=D, segs=6, k=3):
    segs, k = min(segs, 6 if r > .004 else 4), min(k, 5 if r > .006 else 3)                             # rubber cable through points (Catmull-Rom), closed ends
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; L = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for i in range(k): u = i / k; L.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    L.append(P[-2]); n = None; rings = []
    for i, p in enumerate(L):
        d = (L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]).normalized(); n = (Vector((1, 0, 0)) if abs(d.x) < .8 else Vector((0, 1, 0))) if n is None else n; n = (n - d * n.dot(d)).normalized(); q = d.cross(n)
        rings.append([bm.verts.new(p + (n * math.cos(2 * math.pi * j / segs) + q * math.sin(2 * math.pi * j / segs)) * r) for j in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for j in range(segs): F((a[j], a[(j + 1) % segs], b[(j + 1) % segs], b[j]), mat)
def prof_r(prof, z0): pr = cut(prof); return lambda z: next(a[0] + (b[0] - a[0]) * (z - z0 - a[1]) / (b[1] - a[1]) for a, b in zip(pr, pr[1:]) if a[1] <= z - z0 <= b[1] and b[1] > a[1])
TO = prof_r([(0, 0), (.30, 0), (.38, .06), (.42, .18), (.43, .36), (.41, .50), (.35, .58), (.22, .62), (0, .63)], 1.0); HE = prof_r([(0, 0), (.18, 0), (.22, .03), (.23, .12), (.22, .20), (.19, .22), (0, .22)], 1.70)
def on(rf, a, z, off=0.):                                          # frame on a turned body: local Z out, local Y up. a in degrees, -90 = front
    q = math.radians(a); e = .004; r = rf(z); sl = (rf(z + e) - rf(z - e)) / (2 * e); o = Vector((math.cos(q), math.sin(q), -sl)).normalized(); u = Vector((math.cos(q) * sl, math.sin(q) * sl, 1)).normalized(); x = u.cross(o)
    m = Matrix((x, u, o)).transposed().to_4x4(); m.translation = Vector((r * math.cos(q), r * math.sin(q), z)) + o * off; return m
def patch(rf, a0, a1, z0, z1, off, mat, rim=0.):                    # plate that follows the body, standing off by off
    na = max(1, int(abs(a1 - a0) / 7.5 + .99)); nz = max(1, int((z1 - z0) / (.02 if abs(a1 - a0) < 2 else .07) + .99)); g = []
    for o in (off, -.004): g.append([[bm.verts.new(on(rf, a0 + (a1 - a0) * i / na, z0 + (z1 - z0) * j / nz, o).translation) for i in range(na + 1)] for j in range(nz + 1)])
    for k, q in enumerate(g[:1]):
        for j in range(nz):
            for i in range(na): c = [q[j][i], q[j][i + 1], q[j + 1][i + 1], q[j + 1][i]]; F(c if k == 0 else c[::-1], mat)
    e = [(j, i) for j, i in [(0, i) for i in range(na)] + [(j, na) for j in range(nz)] + [(nz, i) for i in range(na, 0, -1)] + [(j, 0) for j in range(nz, 0, -1)]]
    for (j, i), (l, m) in zip(e, e[1:] + e[:1]): F((g[1][j][i], g[1][l][m], g[0][l][m], g[0][j][i]), mat, False)
def hatch(rf, a0, a1, z0, z1, mat, sr=.0065, hinge=True):          # dark gap, raised plate, screws, hinges
    w = .006; d = math.degrees(w / rf((z0 + z1) / 2)); patch(rf, a0 - d, a1 + d, z0 - w, z1 + w, .0022, D); patch(rf, a0, a1, z0, z1, .006, mat); k = math.degrees(.016 / rf((z0 + z1) / 2))
    for a in (a0 + k, a1 - k):
        for z in (z0 + .016, z1 - .016): screw(on(rf, a, z, .006), sr)
    if hinge:
        for z in (z0 + (z1 - z0) * .3, z0 + (z1 - z0) * .7): can(on(rf, a0 - d * .4, z, .007) @ Matrix.Rotation(math.radians(90), 4, 'X'), .0065, .026, 8, S)
LAB = []
def stencil(txt, rf, a, z, size, mat, off=.0008, part='Torso'): LAB.append((txt, on(rf, a, z, off), size, mat, part))
# torso
at('Torso')
for z in (1.075, 1.505): patch(TO, -270, 90, z - .0025, z + .0025, .0018, D)
for a in (-38, -142, 42, 138): patch(TO, a - .4, a + .4, 1.078, 1.268, .0022, D); patch(TO, a - .4, a + .4, 1.332, 1.502, .0022, D)
for i in range(32): rivet(on(TO, i * 11.25 + 5, 1.52), .0062)
for i in range(32): rivet(on(TO, i * 11.25 + 5, 1.06), .0055, S)
for a in (-38, -142, 42, 138):
    for z in (1.10, 1.17, 1.24, 1.36, 1.42, 1.48): rivet(on(TO, a + 2.4, z), .005, S)
hatch(TO, 62, 118, 1.352, 1.485, C); hatch(TO, 72, 108, 1.10, 1.25, C)                        # back: service door, vent door
at('Torso'); M = on(TO, 112, 1.42, .008); can(M @ TR((0, 0, .004)), .012, .012, 14, B); brick(M @ TR((0, 0, .012)), (.018, .005, .006), S)     # latch
for k in range(5): brick(on(TO, 90, 1.13 + k * .022, .009) @ Matrix.Rotation(math.radians(28), 4, 'X'), (.17, .016, .004), S)
hatch(TO, -158, -146, 1.375, 1.46, C, .005); patch(TO, -33, -17, 1.36, 1.395, .003, B)         # side hatch, serial plate
for a in (-31.6, -18.4): rivet(on(TO, a, 1.3775, .003), .003, S)
for a0 in (-60, 178 - 180 + 20):                                                                # small round filler caps
    M = on(TO, a0, 1.545); can(M, .02, .012, 16, S); can(M @ TR((0, 0, .007)), .013, .008, 12, B)
for i in range(12): bolt(TR((.19 * math.cos(i * math.pi / 6), .19 * math.sin(i * math.pi / 6), 1.6185)), .011, S)
hoop(TR((0, 0, 1.6255)), .155, .012, 40, B); hoop(TR((0, 0, 1.008)), .312, .008, 56, S)
por = Vector((0, -.405, 1.40)); FR = Matrix.Rotation(math.radians(90), 4, 'X')                   # porthole: screws, reels, valve sockets, wiring
for i in range(12): a = math.radians(i * 30 + 15); screw(TR(por + Vector((.16 * math.cos(a), -.045, .16 * math.sin(a)))) @ FR, .0075, S)
for sx in (-1, 1):
    rc = por + Vector((.07 * sx, -.022, .03))
    for i in range(3): a = math.radians(i * 120 + 90 + 20 * sx); can(TR(rc + Vector((.031 * math.cos(a), -.0063, .031 * math.sin(a)))) @ FR, .0095, .0016, 10, D)
    hoop(TR(rc + Vector((0, -.004, 0))) @ FR, .0555, .003, 28, B); can(TR(por + Vector((.028 * sx, -.02, -.03))) @ FR, .007, .02, 10, S)
for k in range(3):
    tc = por + Vector((-.06 + k * .06, -.02, -.085)); can(TR(tc - Vector((0, 0, .027))), .017, .012, 12, D); can(TR(tc + Vector((0, 0, .024))), .009, .005, 10, B)
    cable([tc + Vector((.0, .0, -.03)), tc + Vector((.012, -.004, -.038)), tc + Vector((.03, 0, -.034))], .0024, C if k % 2 else B, 5, 4)
for sx in (-1, 1):                                                                               # side vents: frame and finer slats between the approved ones
    for k in range(3): brick(TR((.418 * sx, 0, 1.1225 + k * .045)), (.02, .20, .007), S)
    for y in (-.114, .114): brick(TR((.415 * sx, y, 1.168)), (.036, .012, .17), S)
    for y in (-.114, .114):
        for z in (1.092, 1.244): bolt(TR((.433 * sx, y, z)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y'), .005, B)
stencil('CAUTION', TO, 90, 1.455, .022, CR, .0066); stencil('NO USER SERVICEABLE', TO, 90, 1.41, .0125, CR, .0066); stencil('PARTS INSIDE', TO, 90, 1.393, .0125, CR, .0066)
stencil('SER. 0067-C', TO, -25, 1.3775, .0125, D, .0036); stencil('HIGH VOLTAGE', TO, 160, 1.22, .017, CR); stencil('OIL', TO, -18, 1.235, .016, CR); stencil('PROPERTY OF', TO, 160, 1.45, .012, CR); stencil('ROSE CITY', TO, 160, 1.43, .018, CR)
# pelvis
at('Pelvis')
for i in range(16): a = math.radians(i * 22.5); bolt(aim((.30 * math.cos(a), .30 * math.sin(a), .925), (math.cos(a), math.sin(a), 0)), .011, B if i % 2 else S)
for i in range(28): a = math.radians(i * 360 / 28); rivet(aim((.33 * math.cos(a), .33 * math.sin(a), .98), (math.cos(a), math.sin(a), 0)), .006, S)
hoop(TR((0, 0, .885)), .302, .006, 48, D); can(TR((0, 0, .865)), .20, .02, 32, D)
# neck: cables tucked into collar and head, they ride with the neck bone
at('Neck')
for k, a in enumerate((35, 75, 140, 215, 265, 320)):
    q, w = math.radians(a), math.radians(a + 22); cable([(.115 * math.cos(q), .115 * math.sin(q), 1.625), (.142 * math.cos((q + w) / 2), .142 * math.sin((q + w) / 2), 1.664), (.12 * math.cos(w), .12 * math.sin(w), 1.712)], .0095 if k % 2 else .0075, D if k % 3 else C, 8, 4)
# head cabinet
at('Head'); hoop(TR((0, 0, 1.732)), .2265, .008, 64, B); hoop(TR((0, 0, 1.922)), .178, .009, 48, B); hoop(TR((0, 0, 1.893)), .2255, .004, 56, S)
for i in range(10): rivet(on(HE, 36 * i + 18 - 90, 1.755), .0048)
for a in (-30, -150): patch(HE, a - .7, a + .7, 1.745, 1.885, .0022, D)
hatch(HE, 58, 122, 1.765, 1.86, CR, .0055)
for k in range(4): brick(on(HE, 90, 1.785 + k * .015, .008) @ Matrix.Rotation(math.radians(28), 4, 'X'), (.13, .011, .003), D)
stencil('6.7', HE, 45, 1.80, .04, C, .0008, 'Head'); hc = Vector((0, -.245, 1.81))
for i in range(8): a = math.radians(i * 45 + 22.5); screw(TR(hc + Vector((.1035 * math.cos(a), -.04, .1035 * math.sin(a)))) @ FR, .0062, S)
hoop(TR(hc + Vector((0, -.012, 0))) @ FR, .096, .004, 48, D)
for k in range(3): brick(TR((0, -.2255, 1.731 + k * .012)), (.115, .006, .002), S)
for sx in (-1, 1):
    for i in range(14): a = 2 * math.pi * i / 14; brick(TR((.235 * sx, .045 * math.cos(a), 1.81 + .045 * math.sin(a))) @ Matrix.Rotation(a, 4, 'X'), (.024, .004, .006), B)
    screw(TR((.27 * sx, 0, 1.81)) @ Matrix.Rotation(math.radians(90 * sx), 4, 'Y'), .009, B); hoop(TR((.222 * sx, 0, 1.81)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), .056, .006, 28, S)
can(TR((0, 0, 1.924)), .15, .008, 40, D)                                                         # dome floor, valve sockets and pins
for k in range(5):
    a = 2 * math.pi * k / 5; p = Vector((.07 * math.cos(a), .07 * math.sin(a), 0)); can(TR(p + Vector((0, 0, 1.935))), .0205, .016, 14, B); can(TR(p + Vector((0, 0, 2.007))), .009, .006, 10, S)
    b = 2 * math.pi * (k + 1) / 5; cable([p * 1.3 + Vector((0, 0, 1.928)), Vector((.105 * math.cos((a + b) / 2), .105 * math.sin((a + b) / 2), 1.945)), Vector((.091 * math.cos(b), .091 * math.sin(b), 1.928))], .003, C if k % 2 else D, 5, 4)
can(TR((0, 0, 1.932)), .03, .014, 16, S)
for i in range(16): a = 2 * math.pi * i / 16; rivet(TR((.1665 * math.cos(a) * 1.0, .1665 * math.sin(a), 1.9295)), .0042, S)
P0, P1 = Vector((.12, .06, 1.90)), Vector((.18, .10, 2.22)); dr = (P1 - P0).normalized(); b0 = Vector((.1235, .0623, 1.919))      # antenna: socket, spring, joints
can(aim(b0, dr), .02, .022, 16, B); can(aim(b0 + dr * .016, dr), .013, .014, 12, S)
cable([b0 + dr * (.022 + .0028 * i) + aim((0, 0, 0), dr).to_3x3() @ Vector((.0105 * math.cos(i * 1.2566), .0105 * math.sin(i * 1.2566), 0)) for i in range(18)], .0024, S, 5, 1)
for u in (.45, .75): can(aim(P0 + (P1 - P0) * u, dr), .0095, .012, 10, B)
# arms
for sx, s in ((-1, 'R'), (1, 'L')):
    sh = Vector((.47 * sx, 0, 1.5)); elbow = sh + Vector((.10 * sx, -.06, -.36)); hand = elbow + (Vector((.02, -.30, -.06)) if sx > 0 else Vector((-.04, -.12, -.30)))
    at(s + 'Shoulder'); X = Matrix.Rotation(math.radians(90 * sx), 4, 'Y'); fc = sh + Vector((.065 * sx, 0, 0))
    for i in range(8): a = math.radians(i * 45 + 22.5); bolt(TR(fc + Vector((0, .114 * math.cos(a), .114 * math.sin(a)))) @ X, .0075, S)
    for k, (y, z) in enumerate(((.05, .062), (-.05, .062), (0, .078))): cable([(sh.x - .13 * sx, y * .8, 1.535 + z * .35), (sh.x - .075 * sx, y, 1.5 + z + .035), (sh.x + .02 * sx, y * 1.02, 1.5 + z * 1.02 + .025)], .0095, D if k < 2 else C, 8, 4)
    for q, (p0, p1), nm in ((0, (sh, elbow), 'Upper'), (1, (elbow, hand), 'Fore')):
        at(s + nm); d = p1 - p0; L = d.length; u = d.normalized(); Q = u.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        for k in range(7):
            c = p0 + d * ((k + .5) / 7); h = L / 7 * .95
            if k % 2:
                for o in (-.24, .24): hoop(TR(c + u * h * o) @ Q, .0625, h * .115, 16, D)
            elif 0 < k < 6 or q == 1:
                for i in range(4): a = math.radians(i * 90 + 45); o = Q.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)); bolt(aim(c + o * .0645, o), .0058, B)
                hoop(TR(c) @ Q, .0665, .004, 16, S)
        for a in ((200, 235) if sx < 0 else (-20, -55)):                                       # two cables clipped along the arm
            o = Q.to_3x3() @ Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); cable([p0 + u * .07 + o * .045, p0 + u * .10 + o * .0735, p0 + d * .5 + o * .0745, p1 - u * .10 + o * .0735, p1 - u * .065 + o * .045], .0075, D if a % 2 else C, 7, 4)
            for f in (.36, .64): brick(aim(p0 + d * f + o * .0735, o), (.022, .022, .019), S, .002) if a % 2 else None
    at(s + 'Elbow'); ax = (elbow - sh).normalized().cross((hand - elbow).normalized()).normalized()
    hoop(aim(elbow, ax), .0765, .006, 36, S)
    for e in (-1, 1): can(aim(elbow + ax * e * .072, ax * e), .034, .016, 20, S); bolt(aim(elbow + ax * e * .08, ax * e), .016, B)
    at(s + 'Hand'); d = (hand - elbow).normalized(); Q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    for o in (-.024, .024): hoop(TR(hand + d * o) @ Q, .0725, .005, 28, B)
    can(TR(hand + d * .032) @ Q, .056, .012, 24, S)
    for i in range(6): a = math.radians(i * 60 + 10); o = Q.to_3x3() @ Vector((math.cos(a), math.sin(a), 0)); screw(aim(hand + o * .0695, o), .006, S)
    side = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < .9 else Vector((1, 0, 0)); up = side.cross(d).normalized()
    for off in (side * .035, -side * .035, up * .04):
        bs = hand + d * .04 + off; mid = bs + d * .06 + off * .6; tip = mid + d * .05 - off * .5; w = off.normalized(); y = d.cross(w).normalized()
        for e in (-1, 1): bolt(aim(mid + y * e * .0135, y * e), .0075, S); bolt(aim(bs + d * .008 + y * e * .010, y * e), .006, B)
        brick(aim(tip - (tip - mid) * .22 - w * .0095, tip - mid), (.016, .006, .022) if abs(y.dot(aim(tip, tip - mid).to_3x3() @ Vector((1, 0, 0)))) > .7 else (.006, .016, .022), D, .0015); can(aim(bs, mid - bs), .0165, .012, 12, B)
        cable([bs + w * .012, bs + (mid - bs) * .5 + w * .0185, mid + w * .012], .0032, D, 5, 4)
# legs
for sx, s in ((-1, 'R'), (1, 'L')):
    x = .20 * sx; at(s + 'Foot'); brick(TR((x, .04, .010)), (.264, .404, .020), D, .003)
    for y in (-.13, -.05, .03, .11, .19):
        for e in (-1, 1): brick(TR((x + e * .13, y, .022)), (.008, .03, .02), D, .002)
    for e in (-1, 1):
        for y in (-.115, .195): screw(TR((x + e * .13, y, .085)) @ Matrix.Rotation(math.radians(90 * e), 4, 'Y'), .009, B)
        brick(TR((x + e * .1305, .04, .075)), (.004, .22, .055), S, .0012)
        for y in (-.135, -.065): bolt(TR((x + e * .095, y, .155)), .0085, S)
    for y in (.14, .18, .21): brick(TR((x, y, .1215)), (.19, .012, .006), D, .0015)                  # heel grip
    brick(TR((x, -.1615, .06)), (.18, .006, .05), S, .0015); can(TR((x, 0, .128)), .104, .02, 28, B)
    for i in range(8): a = math.radians(i * 45 + 22.5); bolt(TR((x + .097 * math.cos(a), .097 * math.sin(a), .137)), .006, S)
    at(s + 'Shin')
    for k in range(4): hoop(TR((x, 0, .20 + k * .06)), .0835, .008, 24, D)
    for k in range(5): hoop(TR((x, 0, .17 + k * .06)), .0915, .0045, 24, S if k in (0, 4) else D) if k in (0, 4) else None
    hoop(TR((x, 0, .437)), .083, .012, 28, B)
    for a in (70, 110): o = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); p = Vector((x, 0, 0)); cable([p + o * .06 + Vector((0, 0, .145)), p + o * .098 + Vector((0, 0, .19)), p + o * .099 + Vector((0, 0, .30)), p + o * .098 + Vector((0, 0, .41)), p + o * .07 + Vector((0, 0, .47))], .0085, C if a == 70 else D, 8, 4)
    hoop(TR((x, 0, .52)) @ Matrix.Rotation(math.radians(90), 4, 'Y'), .1015, .006, 40, S)
    for e in (-1, 1):
        X = Matrix.Rotation(math.radians(90 * e), 4, 'Y'); can(TR((x + e * .097, 0, .52)) @ X, .045, .018, 24, S); bolt(TR((x + e * .106, 0, .52)) @ X, .020, B)
        for i in range(5): a = math.radians(i * 72); rivet(TR((x + e * .106, .035 * math.cos(a), .52 + .035 * math.sin(a))) @ X, .005, S)
    at(s + 'Thigh'); hoop(TR((x, 0, .60)), .0885, .009, 28, B); hoop(TR((x, 0, .805)), .0885, .009, 28, B); TH = lambda z: .085
    def onl(a, z, off): m = on(TH, a, z, off); m.translation.x += x; return m
    for z in (.665, .745): hoop(TR((x, 0, z)), .0862, .0025, 24, D)
    for i in range(8):
        for z in (.622, .785): rivet(onl(i * 45 + 22, z, 0), .0048, S)
    a = 0 if sx > 0 else 180; M = onl(a, .705, .0); brick(M, (.05, .062, .012), C, .003)
    for e in (-1, 1):
        for f in (-1, 1): screw(M @ TR((.018 * e, .024 * f, .006)), .0042, B)
    LAB.append((s, M @ TR((0, 0, .0066)), .032, CR, s + 'Thigh'))
    at(s + 'Hip')
    for e in (-1, 1): can(TR((x + e * .086, 0, .86)) @ Matrix.Rotation(math.radians(90 * e), 4, 'Y'), .035, .016, 18, B); bolt(TR((x + e * .094, 0, .86)) @ Matrix.Rotation(math.radians(90 * e), 4, 'Y'), .015, S)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(40))
from collections import Counter
kc = Counter()
for f in bm.faces: kc[NAMES[f[ly]]] += len(f.verts) - 2
print('PARTS', dict(kc)); print('DETAIL tris', tris(), 'of them approved shapes', base, flush=True)
# ---------------------------------------------------------------- worn edges, chips, dents and rust runs on the approved materials
def wear(m, chip, under, dent, um=.9, ur=.45):
    nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; tc = next(n for n in nt.nodes if n.type == 'TEX_COORD'); ob = tc.outputs['Object']
    def mth(op, a, b=0., cl=False):
        x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = cl
        for i, v in enumerate((a, b)): L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v)
        return x.outputs[0]
    def noise(sc, det=6): x = N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = sc; x.inputs['Detail'].default_value = det; L(ob, x.inputs['Vector']); return x.outputs['Fac']
    bv = N('ShaderNodeBevel'); bv.samples = 6; bv.inputs['Radius'].default_value = .007; ge = N('ShaderNodeNewGeometry'); dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(ge.outputs['True Normal'], dt.inputs[1])
    edge = mth('MULTIPLY', mth('SUBTRACT', 1., dt.outputs['Value']), 5., True); worn = mth('MULTIPLY', mth('SUBTRACT', mth('ADD', mth('MULTIPLY', edge, chip), noise(38)), .86), 14., True)
    spots = mth('MULTIPLY', mth('SUBTRACT', noise(23, 9), .70), 30., True); mask = mth('MAXIMUM', worn, spots)
    old = p.inputs['Base Color'].links[0].from_socket; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(old, mx.inputs[6]); mx.inputs[7].default_value = (*under, 1); L(mask, mx.inputs['Factor']); L(mx.outputs[2], p.inputs['Base Color'])
    for k, v in (('Metallic', um), ('Roughness', ur)): b = p.inputs[k].default_value; L(mth('ADD', mth('MULTIPLY', mask, v - b), b), p.inputs[k])
    bp = next(n for n in nt.nodes if n.type == 'BUMP'); bp.inputs['Distance'].default_value = .004
    d2 = N('ShaderNodeBump'); d2.inputs['Strength'].default_value = 1; d2.inputs['Distance'].default_value = dent; vo = N('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = 7; vo.inputs['Smoothness'].default_value = .6; L(ob, vo.inputs['Vector'])
    L(mth('ADD', mth('MULTIPLY', vo.outputs['Distance'], 1.), mth('MULTIPLY', mask, -.12)), d2.inputs['Height']); L(d2.outputs[0], bp.inputs['Normal'])
MA = ns['MATS']; wear(MA[C], .50, (.30, .28, .26), .012); wear(MA[CR], .46, (.33, .29, .25), .009); wear(MA[B], .34, (.82, .60, .28), .004, 1., .22); wear(MA[S], .34, (.50, .49, .47), .005, 1., .3)
# ---------------------------------------------------------------- the rest of the approved script: object, stencils, set, lights, the same three cameras
rest = SRC[i1:]; k = rest.index('# ---------- set ----------'); exec(compile(rest[:k], 'claude67_c', 'exec'), ns)
for txt, M, size, mat, part in LAB:
    o = ns['label'](txt, (0, 0, 0), (0, 0, 0), size, MA[mat]); o.data.extrude = 0; o.data.resolution_u = 2; o.matrix_world = M; o['part'] = part
import common
for q in ('box', 'cyl', 'bar'): ns[q] = getattr(common, q)
exec(compile(rest[k:], 'claude67_d', 'exec'), ns)
