"""Elephant skeletons for the zoo (Asian elephant, adult about 2.7 m at the shoulder): an adult on its side, a calf on its side and a lone
skull with loose bones. Own models, shaped from measured proportions as blended bone segments. Metres, Z up, ground at 0.
Run through _cache/work/tunnels/export_ele.py as  adult | calf | skull."""
import math, random
import numpy as np, bpy, bmesh
from c67props import mat, MAT
from batchb import fbm, nets
from common import reset

V3 = lambda *a: np.array(a, float)


class Field:
    """signed distance on a grid, bone by bone (each bone only touches its own box)"""
    def __init__(s, lo, hi, h): s.h = h; s.lo = np.array(lo, float); s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1; s.D = np.full(s.n, 9., np.float32)
    def box(s, lo, hi):
        a = np.clip(np.floor((lo - s.lo) / s.h).astype(int), 0, s.n); b = np.clip(np.ceil((hi - s.lo) / s.h).astype(int) + 1, 0, s.n)
        if (b <= a).any(): return None, None
        ax = [s.lo[i] + s.h * np.arange(a[i], b[i]) for i in range(3)]; return tuple(slice(x, y) for x, y in zip(a, b)), np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    def put(s, sl, d, k, cut=False):
        o = s.D[sl]
        if cut: o = -o
        t = np.clip(.5 + .5 * (o - d) / k, 0, 1); r = o * (1 - t) + d * t - k * t * (1 - t); s.D[sl] = -r if cut else r
    def seg(s, a, b, ra, rb, k=.02, flat=None, cut=False):
        """tapered segment; flat = (normal, factor) makes it thinner along the normal"""
        a, b = np.array(a, float), np.array(b, float); m = max(ra, rb) + k + .03; sl, P = s.box(np.minimum(a, b) - m, np.maximum(a, b) + m)
        if sl is None: return
        ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-9), 0, 1); q = P - a - t[..., None] * ab
        if flat is not None: n = np.array(flat[0], float); n /= np.linalg.norm(n); q = q + (q @ n)[..., None] * n * (flat[1] - 1)
        s.put(sl, (np.linalg.norm(q, axis=-1) - (ra + (rb - ra) * t)).astype(np.float32), k, cut)
    def ell(s, c, r, R=np.eye(3), k=.03, cut=False):
        c, r = np.array(c, float), np.array(r, float); m = r.max() + k + .03; sl, P = s.box(c - m, c + m)
        if sl is None: return
        q = ((P - c) @ R) / r; l = np.linalg.norm(q, axis=-1); s.put(sl, ((l - 1) * l / np.maximum(np.linalg.norm(q / r, axis=-1), 1e-6)).astype(np.float32), k, cut)
    def path(s, pts, rs, k=.02, flat=None):
        for a, b, p, q in zip(pts[:-1], pts[1:], rs[:-1], rs[1:]): s.seg(a, b, p, q, k, flat)


def spline(pts, n):
    P = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); o = []
    for u in np.linspace(0, len(pts) - 1 - 1e-9, n):
        i = int(u); t = u - i; a, b, c, d = P[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)


def rot(ax, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[ax])


def skull(F, I, R, o, z=1., tusks=True, jaw=None):
    """head: x forwards, z up, o = centre of the braincase. F bone field, I ivory field. jaw = (R, o) of the lower jaw, None: in place"""
    W = lambda *p: np.array(o) + z * (R @ V3(*p)); E = lambda c, r, k=.05, cut=False: F.ell(W(*c), np.array(r) * z, R, k * z, cut); G = lambda a, b, p, q, k=.04, cut=False, fl=None: F.seg(W(*a), W(*b), p * z, q * z, k * z, (R @ V3(*fl[0]), fl[1]) if fl else None, cut)
    E((-.06, 0, .20), (.30, .27, .27))
    for y in (-1, 1): E((-.03, .14 * y, .37), (.23, .17, .20), .05)                                         # the twin domes
    E((.17, 0, .07), (.20, .21, .24)); E((.27, 0, -.16), (.17, .17, .22)); E((-.28, 0, .06), (.12, .22, .20))
    for y in (-1, 1):
        G((.24, .10 * y, .02), (.50, .135 * y, -.46), .125, .098); G((.10, .30 * y, -.12), (-.22, .31 * y, -.10), .032, .038); G((.10, .30 * y, -.12), (.22, .22 * y, -.16), .032, .06)
        G((.17, .24 * y, .16), (.05, .31 * y, .06), .05, .035); G((-.22, .31 * y, -.10), (-.26, .20 * y, .02), .04, .07); G((.08, .10 * y, -.28), (.22, .10 * y, -.36), .075, .06)
    E((.36, 0, .16), (.17, .155, .062), .03, True); E((.30, 0, .13), (.10, .07, .10), .03, True)          # nose opening, high on the brow
    for y in (-1, 1): E((.15, .30 * y, .04), (.085, .10, .085), .025, True); E((-.06, .275 * y, -.02), (.13, .055, .09), .03, True); E((.54, .14 * y, -.53), (.062, .062, .075), .01, True)
    G((.34, 0, -.10), (.60, 0, -.55), .028, .045, .03, True)                                               # furrow between the sockets
    E((-.40, 0, .06), (.07, .06, .06), .02, True)
    if tusks:
        for y in (-1, 1):
            q = [W(*p) for p in spline([(.43, .125 * y, -.33), (.56, .15 * y, -.57), (.80, .205 * y, -.80), (1.08, .21 * y, -.86), (1.34, .15 * y, -.74)], 18)]; r = np.linspace(1, 0, 18) ** .6 * .050 * z + .008 * z; I.path(q, r, .004)
    JR, jo = jaw or (R @ rot('y', 6), W(0, 0, 0)); J = lambda *p: np.array(jo) + z * (JR @ V3(*p)); n = JR @ V3(0, 1, 0)
    for y in (-1, 1):
        F.path([J(-.14, .27 * y, -.14), J(-.17, .25 * y, -.36), J(-.08, .21 * y, -.56), J(.12, .15 * y, -.64), J(.32, .07 * y, -.62), J(.46, .012 * y, -.66)], np.array([.045, .075, .095, .085, .06, .035]) * z, .03 * z, (n, 1.5))
        F.ell(J(-.14, .27 * y, -.13), np.array([.05, .07, .04]) * z, JR, .02 * z); F.seg(J(.0, .165 * y, -.52), J(.22, .105 * y, -.55), .035 * z, .03 * z, .012 * z)


def vertebra(F, p, t, up, r, spine, wing):
    """body + upright spine + two side processes; t along the back, up away from the belly"""
    t = t / np.linalg.norm(t); up = up - (up @ t) * t; up /= np.linalg.norm(up); s = np.cross(up, t); F.seg(p - t * r * .42, p + t * r * .42, r, r, .012)
    F.seg(p + up * r * .6, p + up * (r + spine) - t * spine * .35, r * .42, r * .24, .015, (s, 2.0))
    for q in (-1, 1): F.seg(p + up * r * .4, p + up * r * .65 + s * q * wing, r * .34, r * .20, .012, (up, 1.5))


def long_bone(F, a, b, r, e1, e2, k=.04, seed=0):
    """shaft with swollen ends"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.cross(d, V3(.3, .5, .8)); n /= np.linalg.norm(n); F.path([a, a + d * .22, a + d * .5, a + d * .8, b], [e1, r * 1.12, r * .92, r * 1.15, e2], k)
    for c, e in ((a, e1), (b, e2)):
        for q in (-1, 1): F.ell(c + n * q * e * .55, V3(1, 1, 1) * e * .72, k=k)


def foot(F, a, d, r, seed, side=V3(0, 1, 0)):
    """short block of ankle bones, then five toes"""
    R = np.random.default_rng(seed); d = d / np.linalg.norm(d); s = side - (side @ d) * d; s /= np.linalg.norm(s); u = np.cross(d, s)
    for i in range(6): F.ell(a + d * r * (.3 + .55 * (i // 3)) + s * r * .55 * (i % 3 - 1) + u * r * R.uniform(-.15, .15), V3(.40, .36, .33) * r * R.uniform(.9, 1.1), k=.006)
    for i in range(5):
        q = (i - 2) / 2; e = a + d * r * 1.45 + s * r * .75 * q; f = e + (d + s * .28 * q) * r * .85; F.seg(e, f, r * .19, r * .15, .006); F.ell(f + (d + s * .3 * q) * r * .32, V3(.17, .17, .15) * r, k=.006)


def lying(F, I, z=1., tusks=True, curl=0., seed=1, nr=19):
    """whole skeleton on its right side: nose +x, belly towards +y, the upper (left) ribs arch over the ground"""
    R = np.random.default_rng(seed); A = lambda *p: V3(*p) * z
    def back(u):                                                          # u 0 pelvis .. 1 neck, the line of the backbone on the ground
        x = -1.02 + 2.28 * u; return V3(x, -.62 - .20 * math.sin(math.pi * min(u, 1)) + curl * (u - .45) ** 2 * 2.2, .40 - .06 * u)
    up0 = V3(0, -1, .06)
    n = 24
    for i in range(n):                                                    # backbone
        u = i / (n - 1); p = back(u); t = back(min(u + .02, 1.02)) - back(u - .02); h = .20 - .10 * abs(u - .78) / .78 if u < .95 else .07
        vertebra(F, (p + R.normal(0, .008, 3)) * z, t + R.normal(0, .004, 3), up0 + R.normal(0, .05, 3), (.062 + .012 * u) * z, h * .95 * z, (.10 + .05 * (u < .3)) * z)
    tail = spline([back(0) + V3(-.22, .0, -.06), back(0) + V3(-.46, .10, -.20), back(0) + V3(-.72, .30, -.31), back(0) + V3(-.86, .58, -.35)], 15)
    for i, p in enumerate(tail[:-1]): r = .046 * (1 - i / 17); F.seg(p * z, (p + (tail[i + 1] - p) * .55) * z, r * z, r * .9 * z, .006)
    for i in range(nr):                                                   # ribs: side +1 arches up, side -1 lies flat in the dirt
        u = .965 - .70 * i / (nr - 1); p = back(u); L = math.sin(math.pi * (.16 + .74 * (1 - i / (nr - 1)) ** .8)); wide = .43 + .13 * math.sin(math.pi * min(1, i / 11)); deep = (.55 + .52 * L) * (1 if i < 14 else 1 - .11 * (i - 13)); sw = -.10 - .16 * i / nr
        for sd in (1, -1):
            if (sd == 1 and i in (6, 13)) or (sd == -1 and i in (4,)): m = .42                            # broken off short
            else: m = 1.
            e = R.normal(0, .02, 3); top = wide if sd == 1 else .30; q = [p + V3(0, .02, .05 * sd), p + V3(sw * .2, .12, top * .62 * sd), p + V3(sw * .55, .42 * deep + .06, top * sd) + e * .5, p + V3(sw * .9, .80 * deep, top * .82 * sd) + e, p + V3(sw, 1.02 * deep, top * (.42 if i < 7 else .58) * sd) + e * 1.5]
            c = spline(q, 15); c = c[:max(4, int(15 * m))]; c[:, 2] = np.maximum(c[:, 2], .02 + .012 * R.random()); w = (.034 if i < 8 else .028) * np.linspace(.85, 1.12, len(c)); d = c[-1] - c[0]; F.path(c * z, w * z, .006, (np.cross(d, V3(1, 0, 0)), 1.55))
    for y0, x0, x1 in ((.36, .55, .80), (.40, .22, .48), (.40, -.06, .16)): F.seg(A(x0, y0, .10), A(x1, y0 + .02, .09), .055 * z, .05 * z, .02, (V3(0, 0, 1), 1.7))      # breastbone, fallen
    # pelvis: the broad wings stand up across the body
    b = back(0); F.path([(b + V3(.12, .02, 0)) * z, b * z, (b + V3(-.20, .03, -.05)) * z], np.array([.10, .12, .07]) * z, .03)
    for sd in (1, -1):
        h = .60 if sd == 1 else -.34; hip = b + V3(-.02, .46, .27 * sd * (1 if sd == 1 else .8)); wing = b + V3(.12, .10, h); F.seg((b + V3(.0, .03, .06 * sd)) * z, wing * z, .12 * z, .165 * z, .05, (V3(1, .25, 0), 3.2)); F.seg(wing * z, (b + V3(.10, .30, h * .86)) * z, .165 * z, .12 * z, .05, (V3(1, .25, 0), 3.2)); F.seg((b + V3(.06, .16, h * .62)) * z, hip * z, .13 * z, .085 * z, .05, (V3(1, .2, 0), 1.8))
        F.ell(hip * z, V3(.10, .10, .09) * z, k=.03); ish = b + V3(-.28, .62, .16 * sd); pub = b + V3(.02, .78, .03 * sd); F.path([hip * z, ish * z, (b + V3(-.16, .80, .05 * sd)) * z, pub * z, hip * z], np.array([.065, .06, .05, .05, .06]) * z, .03); F.ell((hip + V3(0, 0, .085 * sd)) * z, V3(.07, .07, .05) * z, k=.01, cut=True)
    # limbs: the lower ones flat on the ground, the upper ones slumped across them
    for sd in (1, -1):
        g = sd == 1; s0 = V3(1.02, -.62, .86 if g else .06); gl = V3(1.02, .02, .62 if g else .12); nrm = V3(.12, .45, 1) if g else V3(0, .05, 1)      # shoulder blade
        F.seg((s0 + V3(-.30, .10, -.03)) * z, (s0 + V3(.12, .0, 0)) * z, .085 * z, .10 * z, .04, (nrm, 4.)); F.seg((s0 + V3(-.14, .08, -.01)) * z, gl * z, .19 * z, .07 * z, .05, (nrm, 4.2)); F.seg((s0 + V3(.06, .06, .0)) * z, gl * z, .12 * z, .065 * z, .05, (nrm, 3.))
        F.seg((s0 + V3(.02, .08, .05)) * z, (gl + V3(.0, -.04, .07)) * z, .022 * z, .040 * z, .025); F.ell(gl * z, V3(.085, .075, .075) * z, k=.03)
        pts = ((1.07, .14, .50), (.78, .72, .21), (1.06, 1.24, .12), (1.20, 1.46, .10)) if g else ((1.10, .16, .10), (1.34, .72, .09), (1.74, 1.16, .08), (1.92, 1.34, .08)); a, e, w, f = [np.array(p) for p in pts]
        long_bone(F, a * z, e * z, .062 * z, .115 * z, .105 * z, .04 * z); d = (w - e); sv = np.cross(d, V3(0, 0, 1)); sv /= np.linalg.norm(sv); e2 = e + d * .10
        long_bone(F, (e2 + sv * .05) * z, (w + sv * .03) * z, .046 * z, .085 * z, .075 * z, .03 * z); F.path([(e2 - sv * .055) * z, (e2 + d * .5 - sv * .075) * z, (w - sv * .05) * z], np.array([.048, .034, .055]) * z, .012); F.ell((e - d * .06) * z, V3(.075, .075, .06) * z, k=.03); foot(F, w * z, (f - w), .125 * z, seed + sd, sv)
        pts = ((b[0] - .03, -.12, .52), (-.50, .72, .20), (-.80, 1.24, .12), (-.74, 1.46, .10)) if g else ((b[0] - .04, -.12, .12), (-1.12, .84, .10), (-1.52, 1.26, .08), (-1.56, 1.46, .08)); a, e, w, f = [np.array(p) for p in pts]
        long_bone(F, a * z, e * z, .058 * z, .098 * z, .105 * z, .04 * z); d = w - e; sv = np.cross(d, V3(0, 0, 1)); sv /= np.linalg.norm(sv); e2 = e + d * .16; long_bone(F, e2 * z, w * z, .050 * z, .092 * z, .075 * z, .03 * z); F.path([(e2 + sv * .09) * z, (w + sv * .07) * z], np.array([.026, .030]) * z, .008); F.ell((e + V3(.06, .05, .06)) * z, V3(.05, .05, .035) * z, k=.01); foot(F, w * z, (f - w), .115 * z, seed + 7 + sd, sv)
    c = back(1.); H = rot('z', 24) @ rot('x', 78) @ rot('y', 10)            # skull on its cheek, a little off the neck; jaw slipped out below it
    skull(F, I, H, (c + V3(.52, .10, -.02)) * z, z * (1 if tusks else 1.16), tusks, (rot('z', 40) @ rot('x', 84), (c + V3(.50, .52, -.19)) * z))


def mesh(name, F, m, k, tris=None, rough=.0, seed=3):
    """field -> mesh; pits and grain on the detailed one only"""
    D = F.D.copy()
    if rough:
        near = np.abs(D) < .05; ix = np.argwhere(near); P = ix * F.h + F.lo; D[near] += (rough * (fbm(P, seed, 14, 3) - .5) * 2 + rough * .55 * (fbm(P, seed + 9, 46, 2) - .5) * 2).astype(np.float32)
    for a in range(3): q = [slice(None)] * 3; q[a] = [0, -1]; D[tuple(q)] = 1
    V, Q = nets(D, F.lo, F.h); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], Q.tolist()); me.materials.append(MAT[m]); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    bpy.context.view_layer.objects.active = ob; s = ob.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = 1 if rough else 2; bpy.ops.object.modifier_apply(modifier='s')
    if tris: d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / (2 * len(Q))); bpy.ops.object.modifier_apply(modifier='d')
    print(name, 'quads', len(Q), 'kept', len(me.polygons)); return ob


def build(kind):
    reset(); mat('EleBone', (.60, .53, .41), rough=.82, scale=5, dirt=.62, dirt_col=(.17, .125, .075), bump=.18, edge=(.74, .69, .58), edge_amt=.35); mat('EleIvory', (.66, .57, .40), rough=.48, scale=4, dirt=.5, dirt_col=(.24, .15, .07), bump=.06)
    if kind == 'adult': lo, hi, h = (-2.35, -1.25, -.12), (3.3, 1.95, 1.25), .0125; F, I = Field(lo, hi, h), Field(lo, hi, h); lying(F, I); n = 15000; c = dict(rel='ElephantSkeleton', res=2048, slabs=(.42, .42, .42), note='adult on its right side, head +x, belly +y')
    elif kind == 'calf': lo, hi, h = (-1.15, -.65, -.08), (1.6, 1.0, .62), .0075; F, I = Field(lo, hi, h), Field(lo, hi, h); lying(F, I, .44, False, .34, 5); n = 9000; c = dict(rel='ElephantSkeletonCalf', res=1024, slabs=(.30, .30, .30), note='calf on its right side, head +x')
    else:
        lo, hi, h = (-1.5, -1.3, -.12), (1.75, 1.5, 1.15), .01; F, I = Field(lo, hi, h), Field(lo, hi, h); n = 8500
        def rest(pitch):                                                  # lowest point of the back half and of the tusks at this pitch
            A, B = Field(lo, (1.75, 1.5, 1.9), .03), Field(lo, (1.75, 1.5, 1.9), .03); Q = rot('z', 12) @ rot('x', 9) @ rot('y', pitch); skull(A, B, Q, (-.1, 0, .8), 1., True, (np.eye(3), V3(0, 0, 9))); return [f.lo[2] + .03 * np.argwhere(f.D < 0)[:, 2].min() for f in (A, B)] + [Q]
        a, b, Q = min((rest(q) for q in range(-60, 1, 4)), key=lambda r: abs(r[0] - r[1])); print('skull rests at', a, b)
        skull(F, I, Q, (-.1, 0, .8 - max(a, b) - .02), 1., True, (rot('z', -28) @ rot('x', 90), (-.85, -.72, .24)))
        long_bone(F, (-.55, 1.05, .07), (.42, 1.28, .08), .058, .098, .105); R = np.random.default_rng(2)
        for x, y, a, l in ((.75, .85, 20, 1.0), (.95, 1.02, 44, .85), (-1.15, .55, 100, .8)):
            c_ = [V3(x, y, .03) + rot('z', a) @ p for p in spline([V3(-.5 * l, 0, 0), V3(-.2 * l, .14, .03), V3(.15 * l, .17, .03), V3(.5 * l, 0, 0)], 12)]; F.path(c_, np.linspace(.036, .026, 12), .006, (V3(0, 0, 1), 1.4))
        for x, y in ((.35, -.95), (.62, -.82), (-.25, .72)): vertebra(F, V3(x, y, .075), V3(*R.normal(0, 1, 2), .2), V3(*R.normal(0, 1, 2), .3), .07, .17, .12)
        c = dict(rel='ElephantSkull', res=1024, slabs=(.32, .32, .32), note='skull with tusks, lower jaw and loose bones')
    has = (I.D < 0).any(); mesh('HI_bone', F, 'EleBone', 0, rough=.0035 if kind == 'adult' else .0025); mesh('LOW_bone', F, 'EleBone', 0, n)
    if has: mesh('HI_ivory', I, 'EleIvory', 0); mesh('LOW_ivory', I, 'EleIvory', 0, 900)
    return dict(c, cage=.03, ao=.35, cmat='Wood', hi_only=True, lod=True)
