"""Second set of new v0.2.1 pieces. Nothing here replaces an existing custom model.
Metres, Z up, front towards -Y. Run through work/v021/export_v021.py as  b:<name>.
Faction stripes are only referenced: the installed New/Factions/Stripe_* materials are never written."""
import os, math, random, json
import numpy as np, bpy, bmesh
from mathutils import Vector, Matrix
import c67props as C
from c67props import S, mat, text, MAT, T, RX, RZ, FRONT, HERE, PI
from common import reset, new_obj, node_mat
RY = lambda d: Matrix.Rotation(math.radians(d), 4, 'Y')
STRIPE = dict(Bridgeburners='PaintBridgeburners_a3951a', Loowit='PaintLoowit_7281bc', Compact='PaintCompact_4c4582')
HAND = 'Inkfree.ttf'


# ---------------------------------------------------------------- materials
def wood(key, col, axis='z', dirt=.6, dirt_col=(.07, .052, .038), scale=16):
    """Grain runs along the given axis."""
    mat(key, col, .85, scale=scale, dirt=dirt, dirt_col=dirt_col, stretch=.07, bump=.25); m = MAT[key]
    mp = next(n for n in m.node_tree.nodes if n.type == 'MAPPING'); mp.inputs['Scale'].default_value = dict(x=(.07, 1, 1), y=(1, .07, 1), z=(1, 1, .07))[axis]


def palette():
    reset(); C.palette()
    for ax in 'xyz':
        wood('PlankA' + ax, (.27, .215, .155), ax); wood('PlankB' + ax, (.20, .155, .105), ax); wood('PlankC' + ax, (.33, .29, .235), ax)
    wood('Timber', (.175, .125, .080), 'z', dirt_col=(.05, .035, .024)); wood('TimberX', (.175, .125, .080), 'x', dirt_col=(.05, .035, .024)); wood('Bark', (.135, .095, .062), 'z', .7, (.045, .032, .022), 26)
    mat('RustSheet', (.26, .135, .070), .8, .3, scale=7, dirt=.6, dirt_col=(.10, .050, .028), bump=.2); mat('Galv', (.30, .31, .30), .5, .7, scale=8, dirt=.55, dirt_col=(.17, .095, .050))
    mat('SignYellow', (.62, .40, .035), .55, .1, scale=9, dirt=.45, dirt_col=(.20, .11, .05)); mat('SignGreen', (.030, .155, .085), .55, .1, scale=9, dirt=.45, dirt_col=(.09, .07, .045))
    mat('SignRed', (.42, .030, .025), .55, .1, scale=9, dirt=.45, dirt_col=(.13, .05, .03)); mat('SignWhite', (.66, .64, .57), .6, scale=9, dirt=.45, dirt_col=(.27, .19, .12)); mat('SignBlack', (.028, .025, .023), .7, scale=9, dirt=.3)
    mat('Concrete', (.36, .345, .315), .92, scale=12, dirt=.5, dirt_col=(.17, .15, .12), bump=.2); mat('Tyre', (.030, .029, .028), .85, scale=14, dirt=.4, dirt_col=(.10, .085, .065))
    mat('Bronze', (.27, .165, .065), .42, .9, scale=10, dirt=.6, dirt_col=(.075, .135, .100), edge=(.60, .42, .18)); mat('Rope', (.42, .33, .20), .95, scale=70, dirt=.5, bump=.3)
    mat('Stone', (.235, .225, .210), .92, scale=14, dirt=.6, dirt_col=(.10, .105, .075), bump=.3); mat('Ash', (.335, .325, .310), .97, scale=30, dirt=.6, dirt_col=(.16, .15, .145), bump=.35)
    mat('Fungus', (.72, .66, .53), .6, scale=30, dirt=.35, dirt_col=(.46, .35, .22), bump=.08); mat('Gill', (.50, .41, .30), .8, scale=60, dirt=.4); mat('Clay', (.235, .115, .065), .75, scale=24, dirt=.45, dirt_col=(.08, .045, .03), edge=(.40, .24, .15))
    mat('Tea', (.060, .026, .010), .08, scale=12, dirt=.2, bump=0); mat('Seed', (.31, .20, .10), .7, scale=40, dirt=.4)
    mat('Taihu', (.300, .298, .280), .88, scale=7, dirt=.75, dirt_col=(.120, .125, .112), bump=.2); mat('Granite', (.30, .295, .285), .8, scale=45, dirt=.55, dirt_col=(.16, .155, .15), bump=.12, edge=(.46, .45, .43))
    mat('Soil', (.070, .046, .030), .97, scale=35, dirt=.6, dirt_col=(.030, .020, .014), bump=.5); mat('LeafA', (.085, .185, .045), .65, scale=40, dirt=.4, dirt_col=(.14, .15, .04)); mat('LeafB', (.125, .255, .060), .65, scale=40, dirt=.35, dirt_col=(.07, .13, .035))
    mat('Petal', (.62, .060, .105), .6, scale=50, dirt=.3, dirt_col=(.38, .03, .06)); mat('Stem', (.13, .12, .05), .8, scale=40, dirt=.4); mat('Paper', (.74, .66, .48), .95, scale=45, dirt=.35, dirt_col=(.46, .34, .19), bump=.06); mat('WaxGreen', (.030, .200, .070), .3, scale=40, dirt=.2, bump=.02)
    mat('Canvas', (.55, .48, .36), .95, scale=60, dirt=.5, dirt_col=(.30, .22, .14), bump=.3); mat('TinCan', (.36, .35, .33), .5, .8, scale=22, dirt=.6, dirt_col=(.20, .095, .045))
    for k, c in (('OilSienna', (.33, .105, .030)), ('OilWhite', (.74, .71, .63)), ('OilBlue', (.065, .155, .32)), ('OilGreen', (.055, .145, .065)), ('OilGrey', (.19, .18, .18)), ('OilOchre', (.50, .29, .060))): mat(k, c, .35, scale=30, dirt=.25, bump=.15)
    for f in STRIPE: m = node_mat('STRIPE_' + f, (.5, .5, .5)); MAT['S' + f] = m


# ---------------------------------------------------------------- shapes
def bx(s, c, size, k, R=None): return s.box((0, 0, 0), size, k, T(*c) @ (R or Matrix()))


def branch(s, p, q, r0, r1, k, seed=0, seg=7, n=6, bend=.035):
    """A crooked tapering branch."""
    rnd = random.Random(seed); p, q = Vector(p), Vector(q); Q = (q - p).to_track_quat('Z', 'Y').to_matrix(); L = (q - p).length; rings = []
    for i in range(seg + 1):
        t = i / seg; w = bend * L * math.sin(PI * t); off = Q @ Vector((w * math.sin(seed + 2.2 * t) + rnd.uniform(-.004, .004), w * math.cos(1.7 * seed + 3 * t) * .6, 0)); r = (r0 + (r1 - r0) * t) * rnd.uniform(.88, 1.14)
        rings.append([s.bm.verts.new(p + (q - p) * t + off + Q @ Vector((r * math.cos(2 * PI * j / n), r * math.sin(2 * PI * j / n), 0))) for j in range(n)])
    for a, b in zip(rings, rings[1:]):
        for j in range(n): s.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])).material_index = s.i(k)
    for e in (rings[0][::-1], rings[-1]): s.bm.faces.new(e).material_index = s.i(k)
    return s


def lash(s, c, r, k='Rope', turns=4, axis='z', seed=0):
    """Rope wound round a joint."""
    M = T(*c) @ dict(z=Matrix(), x=RY(90), y=RX(90))[axis] @ RX(8 + seed % 5); n = turns * 7
    return s.path([M @ Vector((r * math.cos(2 * PI * i / 7), r * math.sin(2 * PI * i / 7), .020 * (i / 7 - turns / 2))) for i in range(n + 1)], .010, k, 4)


def tin(s, c, r, h, paint, R=None, brush=0):
    M = T(*c) @ (R or Matrix()); s.lathe([(0, 0, 'TinCan'), (r, 0, 'TinCan'), (r * 1.03, h * .03, 'TinCan'), (r, h * .07, 'TinCan'), (r, h * .72, paint), (r * 1.02, h * .93, paint), (r * 1.06, h * .95, 'TinCan'), (r * 1.06, h, 'TinCan'), (r * .90, h, 'TinCan'), (r * .88, h * .86, paint), (0, h * .87, paint)], 12, M)
    if brush: q = M @ Vector((r * 1.2, r * .5, h * 2.3)); p = M @ Vector((-r * .3, 0, h * .8)); branch(s, p, q, .010, .013, 'Bark', brush, 4, 5, .02)
    return s


def octo(r): return [(r * math.cos(math.radians(22.5 + 45 * i)), r * math.sin(math.radians(22.5 + 45 * i))) for i in range(8)]


def plate(s, pts, M, k, th=.006, back='Galv'):
    """Flat sheet metal sign; outline in local x,y, facing local +Z."""
    f = [s.bm.verts.new(M @ Vector((x, y, th))) for x, y in pts]; b = [s.bm.verts.new(M @ Vector((x, y, 0))) for x, y in pts]; n = len(pts)
    s.bm.faces.new(f).material_index = s.i(k); s.bm.faces.new(b[::-1]).material_index = s.i(back)
    for i in range(n): s.bm.faces.new((b[i], b[(i + 1) % n], f[(i + 1) % n], f[i])).material_index = s.i(back)
    return s


def rect(w, h): return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def sign_text(body, M, width, k='SignBlack', font='impact.ttf', z=.010): return text(body, font, k, M @ T(0, 0, z), width=width, depth=.002)


def vn(P, seed, f):
    """Smooth lattice noise 0..1 at points P (n,3)."""
    G = np.random.default_rng(seed).random((32, 32, 32)).astype(np.float32); Q = np.asarray(P, np.float32) * f + 64; i = np.floor(Q).astype(np.int32); w = Q - i; w = w * w * (3 - 2 * w); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + G[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32] * (w[:, 0] if a else 1 - w[:, 0]) * (w[:, 1] if b else 1 - w[:, 1]) * (w[:, 2] if c else 1 - w[:, 2])
    return o


def fbm(P, seed, f, o=4): return sum(vn(P, seed + i, f * 2 ** i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def fbm2(x, y, seed, f, o=4): return fbm(np.stack([x.ravel(), y.ravel(), np.full(x.size, .37)], 1), seed, f, o).reshape(x.shape)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def boulder(s, c, size, k, seed, sub=2, rot=0., amt=.5):
    r = bmesh.ops.create_icosphere(s.bm, subdivisions=sub, radius=1.); P = np.array([v.co[:] for v in r['verts']]); d = 1 + amt * (fbm(P, seed, 1.1, 3) - .5) * 1.6; M = T(*c) @ RZ(rot) @ Matrix.Diagonal((*[q / 2 for q in size], 1))
    for v, p, q in zip(r['verts'], P, d):
        p = p * q; p[2] = max(p[2], -.72); v.co = M @ Vector(p)
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = s.i(k)
    return s


def nets(D, lo, h):
    """Surface nets: closed mesh of D = 0 (inside negative)."""
    n = np.array(D.shape) - 1; sm = np.zeros((*n, 3), np.float32); ct = np.zeros(n, np.int16); cs = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; at = lambda q: D[q[0]:q[0] + n[0], q[1]:q[1] + n[1], q[2]:q[2] + n[2]]
    for p in cs:
        for ax in range(3):
            if p[ax]: continue
            q = list(p); q[ax] = 1; a, b = at(p), at(q); m = (a < 0) != (b < 0); t = np.where(m, a / np.where(m, a - b, 1), 0); ct += m
            for d in range(3): sm[..., d] += m * (p[d] + (t if d == ax else 0))
    on = ct > 0; idx = -np.ones(n, np.int64); idx[on] = np.arange(on.sum()); V = (np.argwhere(on) + sm[on] / ct[on][:, None]) * h + lo; F = []; sg = D < 0
    for ax in range(3):
        u, v = [d for d in range(3) if d != ax]; a = np.moveaxis(sg, ax, 0); e = np.argwhere(a[:-1] != a[1:]); g = np.zeros((len(e), 3), int); g[:, ax], g[:, u], g[:, v] = e.T; g = g[(g[:, u] > 0) & (g[:, v] > 0) & (g[:, u] < n[u]) & (g[:, v] < n[v])]
        def cell(du, dv): q = g.copy(); q[:, u] -= du; q[:, v] -= dv; return idx[q[:, 0], q[:, 1], q[:, 2]]
        F.append(np.stack([cell(1, 1), cell(0, 1), cell(0, 0), cell(1, 0)], 1))
    return V, np.concatenate(F)


# ---------------------------------------------------------------- Umber's easel, canvases, palette
TILT = math.degrees(math.atan2(.50, 2.75)); CW, CH = 1.30, 1.08
CANVAS = T(0, -.25 + .50 / 2.75 * 1.55 - .170, .985 + CH / 2) @ RX(-TILT)      # where a canvas sits on the easel (shared origin)


def easel():
    s = S('LOW_easel')
    branch(s, (-.64, -.27, -.04), (-.15, .25, 2.80), .062, .045, 'Bark', 3, bend=.018); branch(s, (.66, -.25, -.04), (.17, .25, 2.72), .066, .043, 'Bark', 8, bend=.018)
    branch(s, (.04, 1.22, -.04), (0, .20, 2.68), .064, .040, 'Bark', 5, bend=.03); lash(s, (0, .235, 2.50), .150, turns=5, seed=2); lash(s, (0, .230, 2.40), .155, turns=3, seed=4)
    branch(s, (-.62, .02, 1.98), (.64, .06, 1.90), .036, .030, 'Bark', 11, bend=.02); lash(s, (-.30, .09, 1.96), .075, turns=3); lash(s, (.32, .09, 1.92), .075, turns=3, seed=3)
    branch(s, (-.02, 1.02, .52), (-.52, -.16, .50), .030, .034, 'Bark', 14); branch(s, (.10, 1.02, .50), (.54, -.14, .46), .030, .034, 'Bark', 17)
    bx(s, (.02, -.235, .955), (1.66, .20, .045), 'PlankAx', RY(1.0)); bx(s, (0, -.325, .985), (1.62, .030, .085), 'PlankBx', RY(1.4)); lash(s, (-.49, -.13, .93), .105, turns=3, seed=1); lash(s, (.49, -.12, .93), .105, turns=3, seed=2)
    for x in (-.50, .50): bx(s, (x, -.16, .915), (.05, .20, .04), 'RustSheet')
    plate(s, octo(.30), T(.02, .175, 2.17) @ RX(-TILT) @ FRONT @ RZ(9), 'SignRed', .006)                      # an old stop sign holds the top together
    tin(s, (-.72, -.20, .965), .062, .135, 'OilSienna', RZ(20), 4); tin(s, (.70, -.215, .990), .055, .115, 'OilWhite', RZ(70)); tin(s, (.585, -.225, .988), .045, .095, 'OilBlue', RZ(10), 9)
    s.done(); h = S('HI_detail')
    for i in range(16):
        r = random.Random(i); k = ('OilSienna', 'OilWhite', 'OilBlue', 'OilGreen')[i % 4]; x = r.uniform(-.62, .62); L = r.uniform(.02, .07); h.box((x, -.3410, .985 + r.uniform(-.005, .02) - L / 2), (r.uniform(.008, .022), .0020, L), k, RY(1.4))
    h.done(); sign_text('STOP', T(.02, .175, 2.17) @ RX(-TILT) @ FRONT @ RZ(9), .42, 'SignWhite', z=.0065)
    return dict(rel='UmberEasel', res=1024, cage=.004, ao=.4, ckw=dict(mind=.045, minlen=.6), note='a canvas goes at the same position and rotation as the easel')


def palette_tray():
    s = S('LOW_tray'); s.outline(C.rrect(.88, .56, .05, 2), -.006, .006, 'RustSheet'); bmesh.ops.transform(s.bm, matrix=T(0, 0, .016) @ RX(-90), verts=s.bm.verts)
    for a, b in (((-.44, -.28), (.44, -.28)), ((.44, -.28), (.44, .28)), ((.44, .28), (-.44, .28)), ((-.44, .28), (-.44, -.28))): s.rod((*a, .028), (*b, .028), .014, 'RustSheet', 5)
    D = T(-.16, -.02, .030) @ RY(4); s.lathe([(0, 0, 'Galv'), (.165, 0, 'Galv'), (.215, .030, 'Galv'), (.222, .032, 'Galv'), (.215, .022, 'Galv'), (.165, .010, 'Galv'), (.060, .010, 'Galv'), (.045, .020, 'Galv'), (0, .022, 'Galv')], 24, D)
    for i, k in enumerate(('OilSienna', 'OilWhite', 'OilBlue', 'OilGreen', 'OilGrey', 'OilOchre', 'OilSienna')):
        a = 2 * PI * i / 7 + .3; boulder(s, D @ Vector((.115 * math.cos(a), .115 * math.sin(a), .016)), (.066, .054, .022), k, 30 + i, 2, i * 40, .5)
    for i, (x, y, r, h, k) in enumerate(((.17, .14, .062, .130, 'OilSienna'), (.31, .12, .055, .105, 'OilWhite'), (.19, -.01, .048, .090, 'OilOchre'), (.32, -.03, .058, .120, 'OilGrey'), (.22, -.16, .055, .110, 'OilGreen'))): tin(s, (x, y, .022), r, h, k, RZ(i * 50), 20 + i if i in (0, 3) else 0)
    branch(s, (-.36, -.20, .045), (.06, -.215, .052), .012, .016, 'Bark', 33, 5, 6, .02); s.lathe([(0, 0, 'OilSienna'), (.020, .005, 'OilSienna'), (.026, .045, 'OilSienna'), (.010, .080, 'OilSienna'), (0, .082, 'OilSienna')], 8, T(-.355, -.200, .045) @ RY(-90))
    s.done(); h = S('HI_detail')
    for i in range(26): r = random.Random(i + 50); a = r.uniform(.012, .035); h.lathe([(a, .0005, 'OilSienna'), (a * .6, .0016, ('OilSienna', 'OilWhite', 'OilBlue', 'OilOchre')[i % 4]), (0, .0018, ('OilSienna', 'OilWhite', 'OilBlue', 'OilOchre')[i % 4])], 9, T(r.uniform(-.40, .40), r.uniform(-.25, .25), .0215) @ RZ(i * 31) @ Matrix.Diagonal((1.7, .8, 1, 1)))
    h.done(); return dict(rel='UmberPalette', res=1024, cage=.003, ao=.15, ckw=dict(mind=.05, minlen=.08), note='')


def canvas_frame():
    s = S('LOW_frame'); w, h = CW / 2, CH / 2; s.box((0, 0, 0), (CW - .02, .016, CH - .02), 'Canvas')
    for i, (a, b) in enumerate((((-w - .05, -h), (w + .07, -h + .01)), ((-w - .03, h), (w + .04, h - .015)), ((-w, -h - .04), (-w + .01, h + .07)), ((w, -h - .05), (w - .012, h + .04)))): branch(s, (a[0], .002, a[1]), (b[0], .002, b[1]), .024, .019, 'Bark', 40 + i, 6, 6, .006)
    for i, (x, z) in enumerate(((-w, -h), (w, -h), (-w, h), (w, h))): lash(s, (x, .002, z), .036, turns=2, axis='y', seed=i)
    branch(s, (-w, .024, -h), (w, .024, h), .015, .013, 'Bark', 47, 6, 5, .006); bmesh.ops.transform(s.bm, matrix=CANVAS, verts=s.bm.verts); s.done()
    return dict(rel='UmberCanvas', res=512, cage=0, ao=.15)


def painting(state, N=1024):
    """Umber's view of the mountain, built from thick brush strokes. Returns sRGB (row 0 = top) and paint height."""
    rng = np.random.default_rng(dict(calm=1, steam=2, ash=3, unfinished=4)[state]); y, x = np.mgrid[0:N, 0:N] / N
    L = lambda a, b, t: np.asarray(a) * (1 - t[..., None]) + np.asarray(b) * t[..., None]
    top, low = dict(calm=((.30, .46, .62), (.90, .74, .52)), steam=((.44, .50, .55), (.84, .70, .55)), ash=((.22, .17, .15), (.72, .38, .17)), unfinished=((.34, .48, .60), (.88, .74, .54)))[state]
    n1 = fbm2(x, y * 2.5, 5, 5); I = L(top, low, ss(0, .66, y + .12 * (n1 - .5))); I = L(I, np.ones(3) * (.93 if state != 'ash' else .34), np.clip(ss(.56, .74, n1) * .5, 0, 1)[..., None][..., 0] * 1.)
    px, py = .55, .205; d = x - px; prof = py + np.where(d < 0, .50 * (1 - np.exp(d / .23)), .52 * (1 - np.exp(-d / .175))) + .030 * (fbm2(x, x * 0, 9, 14, 3) - .5) * ss(0, .06, np.abs(d)) + .018 * np.exp(-((d - .045) / .014) ** 2)
    mt = y > prof; dep = y - prof; ridge = fbm2(x * 1.0 - d * y * 1.3, y * .35, 12, 16, 4); lit = np.clip(.5 - np.sign(d) * .28 + (ridge - .5) * 2.0, 0, 1); snow = ss(.50, .30, y + .42 * (ridge - .5) + .04)
    if state == 'ash': snow = snow * .25
    rock = L((.27, .25, .33), (.56, .36, .27), lit); sn = L((.48, .56, .72), (.98, .95, .88), lit); M = rock * (1 - snow[..., None]) + sn * snow[..., None]
    haze = ss(.42, .70, y)[..., None] * .55; M = M * (1 - haze) + np.array([.60, .58, .60] if state != 'ash' else [.46, .30, .20]) * haze; I = np.where(mt[..., None], M, I)
    if state in ('steam', 'ash'):                                # the plume leaves the summit and leans east
        dark, light = ((.66, .67, .70), (.98, .96, .92)) if state == 'steam' else ((.045, .040, .045), (.30, .25, .23)); k = 1.15 if state == 'ash' else .52
        for i in range(52 if state == 'ash' else 26):
            t = i / (51 if state == 'ash' else 25); cx = px + (.03 + .55 * t ** 1.5) * (1.0 if state == 'ash' else .62) + rng.normal(0, .035 * k * (1 + 2 * t)); cy = py + .02 - (.27 * t ** .75) * (1 if state == 'ash' else .70) + rng.normal(0, .030 * k * (1 + t)); r = k * (.035 + .125 * t)
            q = np.hypot(x - cx, (y - cy) * 1.15) / r; a = ss(1.0, .62, q) * .9; sh = np.clip(.55 - (x - cx) / r * .32 - (y - cy) / r * .45, 0, 1); I = L(I, 0, a) + L(dark, light, sh) * a[..., None]
        if state == 'ash': g = np.exp(-(np.hypot(x - px, (y - py) * 1.2) / .034) ** 2); I = L(I, (1., .45, .10), g * .9)
    h1 = .640 + .035 * np.sin(x * 7 + 1) + .03 * (fbm2(x, x * 0, 21, 6) - .5); h2 = .735 + .04 * np.sin(x * 5 + 3.3) + .05 * (fbm2(x, x * 0, 22, 8) - .5)
    I = np.where((y > h1)[..., None], L((.28, .38, .44), (.40, .42, .36), fbm2(x, y, 23, 12)) * (.72 if state == 'ash' else 1), I); I = np.where((y > h2)[..., None], L((.46, .20, .085), (.22, .26, .12), ss(.4, .6, fbm2(x, y, 24, 9))) * (.75 if state == 'ash' else 1), I)
    for i in range(17): cx = rng.random(); hh = rng.uniform(.16, .34); w = hh * .20; t = (y - (1.02 - hh)) / hh; I = np.where(((t > 0) & (np.abs(x - cx) < w * t * (.75 + .25 * np.abs(np.sin(t * 24)))))[..., None], np.array([.075, .125, .085]) * rng.uniform(.8, 1.5), I)
    # --- strokes
    under = L((.62, .54, .41), (.54, .45, .33), fbm2(x, y, 31, 30)); cover = np.ones((N, N)); wash = fbm2(x, y, 33, 4, 3); A = under * .55 + np.array([.46, .19, .08]) * .45 * (.8 + .4 * wash[..., None])
    if state == 'unfinished':
        cover = ss(.64, .42, x + .34 * (wash - .5) + .30 * np.clip(y - .40, 0, 1)); A = under.copy(); sk = np.abs(y - prof - .004 * np.sin(x * 60)) < .0045; sk |= (np.abs(y - h1) < .0035) | (np.abs(y - h2 - .004 * np.sin(x * 33)) < .0035); A[sk] = (.36, .13, .05)
    H = np.zeros((N, N))
    for size, cnt in ((58, 800), (30, 3600), (15, 9000), (8, 9000)):
        Px = rng.integers(0, N, (cnt, 2)); Px = Px[np.argsort(rng.random(cnt))]
        if size == 8: e = np.abs(A - I).sum(2); keep = e[Px[:, 0], Px[:, 1]] > .13; Px = Px[keep]
        for (cy, cx) in Px:
            if cover[cy, cx] < rng.random(): continue
            col = np.clip(I[cy, cx] * rng.uniform(.88, 1.13) + rng.normal(0, .022, 3), 0, 1); u, v = cx / N, cy / N
            if v > h2[0, cx]: an = PI / 2 + rng.normal(0, .5)
            elif v > prof[0, cx]: an = (-.95 if u < px else .95) + rng.normal(0, .35)
            else: an = rng.normal(0, .35) + .5 * math.sin(u * 6 + v * 5)
            l = size * rng.uniform(1.5, 2.6); w = size * .5; R = int(math.hypot(l, w)) + 1; y0, y1, x0, x1 = max(cy - R, 0), min(cy + R, N), max(cx - R, 0), min(cx + R, N); yy, xx = np.mgrid[y0 - cy:y1 - cy, x0 - cx:x1 - cx]
            p = xx * math.cos(an) + yy * math.sin(an); q = -xx * math.sin(an) + yy * math.cos(an) + p * p / l * .12; br = .5 + .5 * np.sin(q * (2.2 + rng.random()) + rng.random() * 6) * np.cos(q * .9 + rng.random() * 6); e = np.clip((1 - np.abs(q) / w) * 3, 0, 1) * np.clip((1 - np.abs(p) / l) * 2.5 - .5 * br, 0, 1)
            a = (e * (.72 + .28 * br))[..., None]; A[y0:y1, x0:x1] = A[y0:y1, x0:x1] * (1 - a) + col * (1 + .10 * (br[..., None] - .5)) * a; H[y0:y1, x0:x1] = H[y0:y1, x0:x1] * (1 - a[..., 0] * .7) + a[..., 0] * (.5 + .5 * br)
    return np.clip(A * (.94 + .06 * fbm2(x, y, 40, 60)[..., None]), 0, 1), H


# ---------------------------------------------------------------- Sasquatch prints
def footprint(kind, N=1024, W=.72):
    """Height (m), colour, smoothness and alpha of one print. The foot points to +Y; row 0 = bottom."""
    y, x = np.mgrid[0:N, 0:N] / (N - 1) * W - W / 2; x = x.astype(np.float32); y = y.astype(np.float32); wx = x + .012 * (fbm2(x, y, 3, 14) - .5); wy = y + .012 * (fbm2(x, y, 4, 14) - .5)
    def ell(cx, cy, rx, ry, a=0.): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); u, v = wx - cx, wy - cy; p, q = u * c + v * s, -u * s + v * c; return (np.hypot(p / rx, q / ry) - 1) * min(rx, ry)
    def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
    heel, mid, ball = ell(.002, -.150, .066, .078), ell(.016, -.045, .066, .120), ell(.000, .070, .108, .078, -10); toes = [ell(-.083, .176, .036, .048, 6), ell(-.030, .192, .025, .034, 2), ell(.014, .186, .023, .031, -4), ell(.054, .170, .022, .029, -10), ell(.089, .145, .021, .027, -18)]   # 46 cm long, 23 cm wide
    sole = smin(smin(heel, mid, .05), ball, .05)
    if kind == 'Partial': sole = np.maximum(smin(ball, ell(.010, .020, .075, .05), .05), .012 - y + .03 * (fbm2(x, y, 8, 12) - .5))
    d = sole
    for t in toes: d = np.minimum(d, t)
    press = ss(.011, -.005, d); rim = np.exp(-((d - .020) / .019) ** 2) * (.65 + .7 * fbm2(x, y, 5, 9)); lump = fbm2(x, y, 6, 22, 5) - .5; R = np.hypot(x, y * .92) + .05 * (fbm2(x, y, 7, 8, 4) - .5) * 2; edge = ss(.335, .235, R)
    snow = kind == 'Snow'; base = .026 + .010 * lump; h = (base + .022 * rim) * (1 - press) + (.006 + .003 * lump + .004 * ss(-.02, -.07, d)) * press; h = h * edge + (-.004) * (1 - edge)
    scuff = 0
    if kind == 'Partial': scuff = ss(.05, -.02, np.abs(x + .012 * np.sin(y * 60)) - .045) * ss(.02, -.05, y) * ss(-.22, -.12, y); h -= .012 * scuff * edge
    n2, n3 = fbm2(x, y, 14, 30, 5)[..., None], fbm2(x, y, 15, 90, 3)[..., None]; mud = np.array([.095, .064, .042]) * (.65 + .7 * n2) * (.85 + .3 * n3); wet = np.clip(press * 1.1 + .25 * (n2[..., 0] - .4), 0, 1); col = mud * (1 - .45 * wet[..., None])
    if snow: cov = np.clip(ss(.36, .50, fbm2(x, y, 16, 16, 4) + .34 * (1 - press) - .10 * ss(.0, .03, d) * 0) * (1 - .88 * press), 0, 1)[..., None]; col = col * (1 - cov) + np.array([.66, .70, .76]) * (.90 + .12 * n2) * cov; wet = wet * (1 - cov[..., 0]) + .25 * cov[..., 0]
    if kind == 'Partial':
        col = col * np.array([1.25, 1.12, .95]); rng = np.random.default_rng(6)                                     # dry fir needles, some pressed in
        for _ in range(420):
            cx, cy = rng.uniform(-.33, .33, 2); a = rng.random() * PI; i0, j0 = int((cy + W / 2) / W * N), int((cx + W / 2) / W * N); s0 = slice(max(i0 - 26, 0), i0 + 26); s1 = slice(max(j0 - 26, 0), j0 + 26); u, v = x[s0, s1] - cx, y[s0, s1] - cy; p, q = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
            m = (np.abs(p) < .011) & (np.abs(q) < .0009); col[s0, s1][m] = np.array([.23, .13, .055]) * rng.uniform(.6, 1.3); h[s0, s1][m] += .0015
    al = np.clip(edge * 1.25 - .35 * fbm2(x, y, 18, 40, 4) * (1 - edge), 0, 1); sm = .20 + .24 * wet
    return dict(h=h, col=col, al=al, sm=sm, W=W)


# ---------------------------------------------------------------- toll booth, gate, bell post
def planks(s, a, b, z0, z1, seed, th=.028, w=.155, k='z'):
    """Vertical boards from a to b (x, y)."""
    r = random.Random(seed); a, b = Vector((*a, 0)), Vector((*b, 0)); L = (b - a).length; u = (b - a) / L; n = max(1, round(L / w)); R = Matrix.Rotation(math.atan2(u.y, u.x), 4, 'Z'); w = L / n
    for i in range(n): c = a + u * (w * (i + .5)); j = r.uniform(-.035, .035); t = r.uniform(-.05, .02); bx(s, (c.x, c.y, (z0 + z1 + t + j) / 2), (w - r.uniform(.006, .018), th, z1 - z0 + t - j), 'Plank' + r.choice('AABC') + k, R @ RX(r.uniform(-.4, .4)) @ RY(r.uniform(-.8, .8)))
    return s


def corrugated(s, c, w, d, k, R, waves=9, amp=.016):
    M = T(*c) @ R; n = waves * 4; top = [(-w / 2 + w * i / n, amp * math.sin(2 * PI * i / 4)) for i in range(n + 1)]; P = [(x, z + .003) for x, z in top] + [(x, z - .003) for x, z in top[::-1]]; f = [s.bm.verts.new(M @ Vector((x, -d / 2, z))) for x, z in P]; b = [s.bm.verts.new(M @ Vector((x, d / 2, z))) for x, z in P]; m = len(P)
    for i in range(m): s.bm.faces.new((f[(i + 1) % m], f[i], b[i], b[(i + 1) % m])).material_index = s.i(k)
    for i in range(n):
        for q in (f, b): s.bm.faces.new((q[i], q[i + 1], q[m - 2 - i], q[m - 1 - i])).material_index = s.i(k)
    return s


def tollbooth():
    s = S('booth'); X, Y = 1.05, .85
    for x, y, h in ((-X, -Y, 2.36), (X, -Y, 2.40), (-X, Y, 2.12), (X, Y, 2.16)): bx(s, (x, y, h / 2 - .10), (.11, .11, h + .20), 'Timber')
    for i in range(7): bx(s, (0, -.72 + .24 * i, .055), (2.10, .225, .040), 'Plank' + 'ABCA'[i % 4] + 'x')
    for y in (-.6, .6): bx(s, (0, y, -.02), (2.1, .10, .11), 'TimberX')
    planks(s, (-X, -Y), (X, -Y), .04, 1.04, 1); planks(s, (-X, -Y), (-X, Y), .04, 1.10, 2); planks(s, (X, -Y), (X, Y), .04, 2.15, 3); planks(s, (-X, Y), (.12, Y), .04, 2.10, 4)
    bx(s, (0, -Y - .13, 1.075), (2.36, .44, .045), 'PlankCx'); bx(s, (0, -Y + .02, 2.16), (2.22, .05, .15), 'PlankAx'); bx(s, (0, Y, 2.12), (2.22, .06, .10), 'TimberX')
    for x in (-X, X): bx(s, (x, 0, 2.20), (.07, 1.80, .10), 'PlankBy', RX(-8.0))
    for x in (-.75, .75): s.rod((x, -Y - .015, .80), (x, -Y - .28, 1.05), .018, 'Iron', 5)
    for x in (-.35, .42): s.rod((x, -Y, 1.09), (x, -Y, 2.10), .011, 'Iron', 5)                                 # bars in the window
    Q = RX(-8.0); corrugated(s, (-.55, -.10, 2.335), 1.30, 2.25, 'RustSheet', Q); corrugated(s, (.62, -.06, 2.368), 1.34, 2.20, 'Galv', Q @ RZ(1.5))
    bx(s, (0, -Y - .030, .60), (2.14, .022, .20), 'SBridgeburners', RY(.8)); bx(s, (X + .031, 0, 1.42), (.022, 1.70, .20), 'SBridgeburners', RX(.6))
    for x in (-X, X): bx(s, (x, -Y, 1.60), (.124, .124, .30), 'SBridgeburners')
    s.lathe([(0, 0, 'TinCan'), (.07, 0, 'TinCan'), (.075, .11, 'TinCan'), (.066, .11, 'TinCan'), (.062, .02, 'TinCan'), (0, .02, 'TinCan')], 12, T(-.62, -Y - .16, 1.098)); bx(s, (.62, -.35, .42), (.50, .42, .66), 'PlankBx')   # cap tin; a stool-height crate inside
    s.done()
    f = S('signs'); F = T(0, -Y + .02 - .030, 2.16) @ FRONT
    plate(f, rect(1.66, .25), F @ T(.05, .030, 0) @ RZ(-.8), 'SignGreen'); M1 = T(-.50, -Y - .046, .52) @ FRONT @ RZ(4)
    plate(f, octo(.27), M1, 'SignRed'); M2 = T(.48, -Y - .046, .555) @ FRONT @ RZ(-2); plate(f, rect(.80, .56), M2, 'SignWhite'); M3 = T(X + .046, .10, 1.45) @ RZ(90) @ FRONT @ RZ(45); plate(f, rect(.56, .56), M3, 'SignYellow'); M4 = T(-X - .020, .05, .62) @ RZ(-90) @ FRONT @ RZ(-3); plate(f, rect(.95, .50), M4, 'SignYellow'); f.done()
    sign_text('HAWTHORNE BR', F @ T(.05, .030, 0) @ RZ(-.8), 1.42, 'SignWhite', 'arialbd.ttf'); sign_text('STOP', M1, .41, 'SignWhite'); sign_text('TOLL', M2 @ T(0, .125, 0), .44, 'SignBlack'); sign_text('12 CAPS', M2 @ T(0, -.115, 0), .62, 'SignRed', HAND); sign_text('SLOW', M3 @ RZ(-45), .44, 'SignBlack', 'arialbd.ttf'); sign_text('PAY HERE', M4, .72, 'SignBlack', HAND)
    return dict(rel='BridgeburnerTollBooth', tiles=True, lod=True, cmat='Wood', ckw=dict(mind=.09, minlen=.8), note='window towards -Y, doorway at the back right')


def tollgate():
    s = S('gate')
    for y in (-.13, .13): bx(s, (0, y, .60), (.16, .10, 1.50), 'Timber', RY(1.0 if y > 0 else -1.0))
    bx(s, (0, 0, .02), (.80, .62, .12), 'Concrete'); bx(s, (0, 0, .30), (.17, .17, .28), 'TimberX'); s.rod((0, -.22, 1.10), (0, .22, 1.10), .025, 'Iron', 8)
    for i in range(12): a, b = .08 + .42 * i, .08 + .42 * (i + 1); bx(s, ((a + b) / 2, 0, 1.10 - .0035 * (a + b) / 2), (.419, .105, .105), 'SBridgeburners' if i % 2 else 'SignWhite')
    bx(s, (-.42, 0, 1.10), (1.00, .12, .12), 'TimberX')
    for x in (-.60, -.80): s.lathe([(.10, -.09, 'Tyre'), (.27, -.09, 'Tyre'), (.31, -.05, 'Tyre'), (.31, .05, 'Tyre'), (.27, .09, 'Tyre'), (.10, .09, 'Concrete'), (.10, -.09, 'Concrete')], 16, T(x, 0, 1.10) @ RY(90))
    for x, y in ((4.98, -.10), (4.98, .10)): branch(s, (x, y * 1.7, -.10), (x, y * .8, 1.24), .055, .042, 'Bark', int(50 + y * 10), 5, 6, .01)
    bx(s, (4.98, 0, .965), (.09, .34, .07), 'PlankBy'); lash(s, (4.98, 0, .965), .075, axis='y', turns=4)
    s.path([(5.02, 0, 1.06), (5.10, -.02, .80), (5.12, -.03, .55)], .012, 'Rope', 5); s.done()
    f = S('signs'); M = T(2.55, -.062, .80) @ FRONT @ RZ(3); plate(f, octo(.33), M, 'SignRed'); f.done(); g = S('hang')
    for x in (2.40, 2.70): g.rod((x, -.058, .98), (x, -.058, 1.16), .006, 'Iron', 4)
    g.done(); sign_text('STOP', M, .50, 'SignWhite')
    return dict(rel='BridgeburnerTollGate', tiles=True, lod=True, cmat='Wood', ckw=dict(mind=.09, minlen=.4), note='pivot post at the origin, arm closed along +X, 5.1 m')


def bellpost():
    s = S('post'); H = 3.45
    bx(s, (0, 0, .06), (.95, .95, .24), 'Concrete'); bx(s, (0, 0, .24), (.62, .62, .18), 'Concrete'); bx(s, (0, 0, H / 2), (.24, .24, H), 'Timber'); bx(s, (.46, 0, H - .22), (1.75, .19, .20), 'TimberX'); s.rod((.10, 0, 2.42), (.86, 0, 3.16), .065, 'Timber', 4)
    for z in (.42, 2.98): bx(s, (0, 0, z), (.27, .27, .07), 'Iron')
    bx(s, (.96, 0, H - .22), (.08, .22, .23), 'Iron'); corrugated(s, (.46, 0, H + .03), 1.95, .62, 'RustSheet', Matrix(), 11, .014); bx(s, (.46, 0, H - .07), (1.70, .05, .12), 'PlankBx')
    bx(s, (0, 0, 1.66), (.256, .256, .36), 'SCompact'); B = T(.96, 0, 2.43)
    s.lathe([(0, .61, 'Bronze'), (.085, .60, 'Bronze'), (.150, .565, 'Bronze'), (.178, .50, 'Bronze'), (.192, .36, 'Bronze'), (.215, .22, 'Bronze'), (.262, .10, 'Bronze'), (.318, .015, 'Bronze'), (.322, 0, 'Bronze'), (.290, 0, 'Dark'), (.235, .10, 'Dark'), (.180, .24, 'Dark'), (.150, .48, 'Dark'), (0, .54, 'Dark')], 28, B)
    for z, r in ((.515, .176), (.17, .240), (.06, .292)): s.lathe([(r - .006, z - .012, 'Bronze'), (r + .012, z - .004, 'Bronze'), (r + .012, z + .006, 'Bronze'), (r - .010, z + .014, 'Bronze')], 28, B)
    bx(s, (.96, 0, 3.075), (.09, .30, .09), 'Iron'); s.rod((.96, 0, 2.91), (.96, .01, 2.36), .015, 'Iron', 6); s.lathe([(0, -.05, 'Iron'), (.045, -.03, 'Iron'), (.055, 0, 'Iron'), (.045, .03, 'Iron'), (0, .05, 'Iron')], 10, T(.96, .01, 2.36))
    s.path([(.96, .01, 2.32), (.955, .02, 2.1), (.94, .03, 1.75), (.95, .02, 1.45), (.955, .015, 1.22)], .014, 'Rope', 6)
    for z in (1.50, 1.24): s.lathe([(0, -.045, 'Rope'), (.032, -.030, 'Rope'), (.040, 0, 'Rope'), (.032, .030, 'Rope'), (0, .045, 'Rope')], 8, T(.953, .018, z))
    for i in range(5): a = i * 1.26; s.rod((.955, .015, 1.21), (.955 + .030 * math.cos(a), .015 + .030 * math.sin(a), 1.09), .005, 'Rope', 4)
    s.done(); f = S('signs'); M = T(0, -.128, 2.10) @ FRONT @ RZ(-1.5); plate(f, rect(.46, .26), M, 'SignWhite'); f.done(); sign_text('MONTAVILLA', M @ T(0, .055, 0), .38, 'SignBlack'); sign_text('RING FOR THE HORDE', M @ T(0, -.055, 0), .40, 'SignRed', 'arialbd.ttf')
    return dict(rel='CompactBellPost', tiles=True, lod=True, cmat='Wood', ckw=dict(mind=.08, minlen=.45), note='post at the origin, bell arm along +X, sign towards -Y')


# ---------------------------------------------------------------- spore shrine
def mushroom(s, p, h, r, seed):
    q = random.Random(seed); M = T(*p) @ RZ(q.uniform(0, 360)) @ RX(q.uniform(-14, 14)); k = r * .22; s.lathe([(0, -.01, 'Fungus'), (k * 1.3, -.01, 'Fungus'), (k, h * .5, 'Fungus'), (k * .9, h * .86, 'Gill'), (r * .95, h * .80, 'Fungus'), (r, h * .86, 'Fungus'), (r * .80, h * .99, 'Fungus'), (r * .40, h * 1.09, 'Fungus'), (0, h * 1.12, 'Fungus')], 9, M)


def shrine():
    s = S('LOW_shrine'); rnd = random.Random(7); n, m = 26, 9; hgt = lambda x, y: .105 * max(0., 1 - (math.hypot(x, y) / .64) ** 2) + .020 * (float(vn(np.array([[x, y, 0.]]), 3, 9)[0]) - .5)
    R = [[s.bm.verts.new((r * math.cos(2 * PI * a / n), r * math.sin(2 * PI * a / n), hgt(r * math.cos(2 * PI * a / n), r * math.sin(2 * PI * a / n)) - (.05 if j == m - 1 else 0))) for a in range(n)] for j, r in enumerate([.66 * (j + 1) / m for j in range(m)])]; c = s.bm.verts.new((0, 0, hgt(0, 0)))
    for a in range(n):
        s.bm.faces.new((c, R[0][a], R[0][(a + 1) % n])).material_index = s.i('Ash')
        for j in range(m - 1): s.bm.faces.new((R[j][a], R[j + 1][a], R[j + 1][(a + 1) % n], R[j][(a + 1) % n])).material_index = s.i('Ash')
    for i in range(12):
        a = 2 * PI * i / 12 + rnd.uniform(-.09, .09)
        if i == 9: continue                                                                                     # a gap at the front to kneel at
        z = rnd.uniform(.17, .30); boulder(s, (.66 * math.cos(a), .66 * math.sin(a), z * .33), (rnd.uniform(.27, .36), rnd.uniform(.20, .27), z), 'Stone', 60 + i, 2, math.degrees(a) + 90, .55)
    boulder(s, (0, -.10, .115), (.50, .40, .17), 'Stone', 80, 2, 20, .25); W = T(0, -.11, .170)
    s.lathe([(0, 0, 'Clay'), (.060, 0, 'Clay'), (.062, .012, 'Clay'), (.105, .040, 'Clay'), (.128, .080, 'Clay'), (.124, .086, 'Clay'), (.112, .074, 'Clay'), (.105, .062, 'Tea'), (0, .062, 'Tea')], 20, W)
    branch(s, (.02, .34, -.05), (-.02, .37, .78), .150, .118, 'Bark', 90, 7, 10, .02); SP = S('STR_band'); SP.lathe([(.139, 0, 'SLoowit'), (.146, .004, 'SLoowit'), (.139, .105, 'SLoowit'), (.132, .109, 'SLoowit')], 16, T(.004, .360, .50) @ RX(-2)); SP.done()
    for i, (a, z, r) in enumerate(((-100, .30, .105), (-60, .40, .085), (-130, .44, .075), (-80, .66, .080), (-35, .24, .075), (-150, .20, .085))):                # shelf fungi on the cedar stump
        t = math.radians(a); C0 = Vector((.01 + .115 * math.cos(t), .352 + .115 * math.sin(t), z)); s.lathe([(0, -.022, 'Gill'), (r * .75, -.012, 'Gill'), (r, .004, 'Fungus'), (r * .80, .020, 'Fungus'), (0, .030, 'Fungus')], 12, T(*C0))
    for i in range(34):
        a = rnd.uniform(0, 2 * PI); r = rnd.choice((rnd.uniform(.42, .56), rnd.uniform(.30, .50), .80)); x, y = r * math.cos(a), r * math.sin(a)
        if y < -.30 and abs(x) < .22: continue
        h = rnd.uniform(.06, .19) * (.7 if r > .7 else 1); mushroom(s, (x, y, hgt(x, y) if r < .64 else 0), h, h * rnd.uniform(.30, .46), i)
    for i, (x, y) in enumerate(((-.17, -.25), (.17, -.23), (.23, -.05))): boulder(s, (x, y, .125), (.040, .034, .066), 'Seed', 130 + i, 2, i * 60, .2)                                # fir cones
    s.done(); h = S('HI_detail')
    for i in range(22):                                                                                          # pale threads running through the ash
        a = 2 * PI * i / 22 + rnd.uniform(-.1, .1); p = []
        for j in range(9): r = .20 + .045 * j; a += rnd.uniform(-.10, .10); x, y = r * math.cos(a), r * math.sin(a); p.append((x, y, hgt(x, y) + .001))
        h.path(p, .0045, 'Fungus', 4)
    for i in range(5): a = i * 1.3; h.lathe([(.006, .0005, 'Seed'), (.004, .002, 'Seed'), (0, .003, 'Seed')], 7, W @ T(.05 * math.cos(a), .05 * math.sin(a), .062))
    h.done(); return dict(rel='LoowitSporeShrine', res=2048, cage=.008, ao=.25, cmat='Stone', ckw=dict(mind=.12, minlen=.2), stripe='Loowit', note='open side towards -Y')


# ---------------------------------------------------------------- Lan Su scholar's rock
def body(D, lo, h):
    """Mesh of the field's largest connected piece; loose crumbs go."""
    D[..., 0] = D[..., -1] = 1; D[0] = D[-1] = 1; D[:, 0] = D[:, -1] = 1; V, F = nets(D, lo, h); par = np.arange(len(V))
    for _ in range(400):
        q = par[F].min(1); new = par.copy(); np.minimum.at(new, F.ravel(), np.repeat(q, 4)); new = new[new]
        if (new == par).all(): break
        par = new
    F = F[(par[F] == np.bincount(par[F[:, 0]]).argmax()).all(1)]; u, ix = np.unique(F, return_inverse=True); return V[u], ix.reshape(-1, 4)


def scholar():
    h = .0125; lo = np.array([-.62, -.40, .20]); n = np.ceil(np.array([1.24, .80, 2.02]) / h).astype(int); G = np.stack(np.meshgrid(*[lo[i] + h * np.arange(n[i]) for i in range(3)], indexing='ij'), -1).reshape(-1, 3).astype(np.float32)
    w = np.stack([fbm(G, 50 + i, 3.2, 2) - .5 for i in range(3)], 1) * np.array([.20, .14, .12]); P = G + w; D = None
    def ell(c, r): r = np.array(r); return (np.linalg.norm((P - np.array(c)) / r, axis=1) - 1) * r.min()
    def smin(a, b, k): t = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - t) + a * t - k * t * (1 - t)
    for c, r in (((.02, 0, .30), (.27, .19, .20)), ((-.07, 0, .60), (.19, .15, .30)), ((.09, .02, .90), (.23, .16, .28)), ((-.13, -.01, 1.16), (.24, .17, .27)), ((.10, .01, 1.45), (.33, .19, .25)), ((.34, .02, 1.38), (.16, .13, .17)), ((-.24, 0, 1.60), (.17, .14, .24)), ((.06, -.01, 1.82), (.17, .13, .26)), ((-.33, .02, 1.02), (.10, .09, .15))): e = ell(c, r); D = e if D is None else smin(D, e, .07)
    for c, r in (((.02, 0, .68), (.065, 1, .11)), ((.14, 0, 1.02), (.075, 1, .10)), ((-.15, 0, 1.20), (.095, 1, .125)), ((.19, 0, 1.44), (.105, 1, .085)), ((-.06, 0, 1.52), (.060, 1, .090)), ((.06, 0, 1.80), (.055, 1, .095)), ((-.25, 0, 1.66), (.048, 1, .070)), ((-.02, 0, .38), (.070, 1, .060)), ((.36, 0, 1.32), (.045, 1, .050))): D = -smin(-D, ell(c, r), .035)
    D0 = D.copy(); r_ = np.random.default_rng(4); near = np.abs(D) < .10; Q = G[near]; pit = np.full(len(Q), 9., np.float32); on = Q[np.abs(D[near]) < .01]
    for c in on[r_.integers(0, len(on), 150)]: pit = np.minimum(pit, np.linalg.norm(Q - c, axis=1) - r_.uniform(.014, .040))
    d2 = D[near]; d2 = -smin(-d2, pit, .016); d2 += .055 * (np.abs(fbm(Q * np.array([1, 1, .42]), 70, 9, 3) - .5) * 2 - .25) + .010 * (fbm(Q, 75, 30, 2) - .5); D[near] = d2
    D0[near] += .040 * (np.abs(fbm(Q * np.array([1, 1, .42]), 70, 9, 2) - .5) * 2 - .25)                          # the game mesh: same rock without the small pits, which are baked
    meshes = [body(q.reshape(n), lo, h) for q in (D, D0)]
    for nm, (V, F) in zip(('HI_rock', 'LOW_rock'), meshes):
        me = bpy.data.meshes.new(nm); me.from_pydata(V.tolist(), [], F.tolist()); me.materials.append(MAT['Taihu']); ob = bpy.data.objects.new(nm, me); bpy.context.scene.collection.objects.link(ob); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
    sm = ob.modifiers.new('s', 'SMOOTH'); sm.factor = .5; sm.iterations = 2; d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = 5200 / (2 * len(F)); bpy.context.view_layer.objects.active = ob
    for m in ('s', 'd'): bpy.ops.object.modifier_apply(modifier=m)
    s = S('LOW_base')
    for z0, z1, w_, d_ in ((-.06, .085, .92, .66), (.085, .115, .84, .58), (.115, .185, .76, .50), (.185, .215, .84, .58), (.215, .275, .88, .62)): s.box((0, 0, (z0 + z1) / 2), (w_, d_, z1 - z0), 'Granite', bevel=.010)
    s.done(); print('rock', len(V), len(F)); return dict(rel='LanSuScholarRock', res=2048, cage=.070, ao=.22, cmat='Stone', slabs=(.20, .22, .20), hi_only=True, lod=True, note='1.9 m rock on a 0.28 m base')


# ---------------------------------------------------------------- Mill Ends Park and the note
def leaf(s, p, L, w, yaw, pitch, k):
    M = T(*p) @ RZ(yaw) @ RX(pitch); a, b, c, d = [s.bm.verts.new(M @ Vector(q)) for q in ((0, 0, 0), (w / 2, L * .45, -.12 * L), (0, L, -.02 * L), (-w / 2, L * .45, -.12 * L))]
    s.bm.faces.new((a, b, c)).material_index = s.i(k); s.bm.faces.new((a, c, d)).material_index = s.i(k)


def millends():
    s = S('LOW_park'); r = random.Random(1948); s.lathe([(.305, -.08, 'Concrete'), (.305, .105, 'Concrete'), (.295, .118, 'Concrete'), (.245, .118, 'Concrete'), (.235, .106, 'Concrete'), (.235, .05, 'Concrete')], 32)
    s.lathe([(.24, .082, 'Soil'), (.16, .098, 'Soil'), (.08, .104, 'Soil'), (0, .106, 'Soil')], 18)
    for i in range(7):                                                                                           # one small rose bush
        a = 2 * PI * i / 7 + r.uniform(-.2, .2); q = (.085 * math.cos(a) * r.uniform(.5, 1.2), .085 * math.sin(a) * r.uniform(.5, 1.2) + .03, .105 + r.uniform(.11, .23)); s.path([(0, .03, .09), (q[0] * .45, .03 + (q[1] - .03) * .45, .09 + (q[2] - .09) * .6), q], .0030, 'Stem', 4)
        for j in range(13): t = r.uniform(.35, 1.); leaf(s, (q[0] * t, .03 + (q[1] - .03) * t, .09 + (q[2] - .09) * t), r.uniform(.032, .050), r.uniform(.018, .028), r.uniform(0, 360), r.uniform(-10, 50), r.choice(('LeafA', 'LeafA', 'LeafB')))
        if i % 2 == 0 or i == 3:
            for j in range(2):
                for p in range(5): leaf(s, (q[0], q[1], q[2] + .004 + .003 * j), .020 - .005 * j, .018, p * 72 + 36 * j, 20 + 32 * j, 'Petal')
    for i in range(52):                                                                                          # clover round the edge
        a = r.uniform(0, 2 * PI); d = r.uniform(.135, .222); z = .090 + r.uniform(.016, .040); x, y = d * math.cos(a), d * math.sin(a)
        if y < -.12 and abs(x) < .075: continue
        s.rod((x, y, .084), (x, y, z), .0013, 'Stem', 3); y0 = r.uniform(0, 120)
        for p in range(3): leaf(s, (x, y, z), .017, .017, y0 + 120 * p, 8, 'LeafB')
    for x in (-.034, .034): s.box((x, -.175, .125), (.006, .005, .085), 'PlankBz')
    s.box((0, -.179, .152), (.112, .005, .050), 'SignGreen'); s.done(); M = T(0, -.1817, .152) @ FRONT; text('MILL ENDS', 'arialbd.ttf', 'SignWhite', M @ T(0, .010, 0), width=.090); text('PARK', 'arialbd.ttf', 'SignWhite', M @ T(0, -.012, 0), width=.042)
    return dict(rel='MillEndsPark', res=1024, cage=.0022, ao=.08, cmat='Concrete', ckw=dict(mind=.2, minlen=.2), boost=2.4, hero=('SignGreen',), note='61 cm across, sign towards -Y')


def note():
    s = S('LOW_note'); w, h = .060, .078; xs, ys = [-.5, -.38, 0, .38, .5], [-.5, -.40, 0, .40, .5]; Z = lambda i, j: .0022 + (.0065 if (i, j) in ((4, 4), (0, 0)) else .0028 if (i, j) in ((3, 4), (4, 3), (0, 1), (1, 0)) else 0)
    for side in (1, 0):
        V = [[s.bm.verts.new((w * x, h * y, Z(i, j) - (0 if side else .0008))) for j, y in enumerate(ys)] for i, x in enumerate(xs)]
        for i in range(4):
            for j in range(4): q = (V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1]); s.bm.faces.new(q if side else q[::-1]).material_index = s.i('Paper')
        if side: U = V
    for a, b in (([U[i][0] for i in range(5)], [V[i][0] for i in range(5)]), ([U[4][i] for i in range(5)], [V[4][i] for i in range(5)]), ([U[i][4] for i in range(4, -1, -1)], [V[i][4] for i in range(4, -1, -1)]), ([U[0][i] for i in range(4, -1, -1)], [V[0][i] for i in range(4, -1, -1)])):
        for i in range(4): s.bm.faces.new((b[i], b[i + 1], a[i + 1], a[i])).material_index = s.i('Paper')
    s.lathe([(.0070, .0018, 'WaxGreen'), (.0072, .0034, 'WaxGreen'), (.0055, .0040, 'WaxGreen'), (.0050, .0034, 'WaxGreen'), (0, .0034, 'WaxGreen')], 14, T(.017, -.0285, 0)); s.done()
    for i, (t, f, wd, k) in enumerate((('TO THE BIG FOLK', HAND, .046, 'InkRed'), ('This park is OURS', HAND, .044, 'Ink'), ('by charter, filed 1948,', HAND, .046, 'Ink'), ('never repealed.', HAND, .032, 'Ink'))): text(t, f, k, T(0, .0265 - .0105 * i - (.002 if i else 0), .0024), width=wd, depth=.0002)
    text('The Leprechauns', HAND, 'Ink', T(-.0075, -.0200, .0024), width=.034, depth=.0002); text('of Mill Ends', HAND, 'Ink', T(-.0105, -.0290, .0024), width=.026, depth=.0002)
    h = S('HI_x'); h.box((0, .0005, .00225), (.056, .00025, .0003), 'PlankBx'); h.done()
    return dict(rel='LeprechaunNote', res=1024, cage=.0012, ao=.01, cmat='Cloth', ckw=dict(mind=.0, minlen=.05), allhull=True, boost=1., hero=(), note='6 x 8 cm, lies flat')


# ---------------------------------------------------------------- export
BUILD = dict(easel=easel, palette=palette_tray, booth=tollbooth, gate=tollgate, bell=bellpost, shrine=shrine, rock=scholar, park=millends, note=note); ROOT = 'New/V021/'


def run(name, pipe, hero):
    """hero(list, boost) sets which lettered faces get extra texture space."""
    palette(); old = pipe.tile

    def tile(m):                                                # faction stripes: point at the installed material, write nothing
        k = m.name.split('.')[0]
        if not k.startswith('STRIPE_'): return old(m)
        f = k[7:]; t = json.load(open(os.path.join(HERE, 'work', 'export_pipe', 'cache', STRIPE[f] + '.json'))); b = 'Materials\\RoseCity\\New\\Factions\\Stripe_%s.BGSM' % f; return dict(t, bgsm=b, bgsm2=b)
    pipe.tile = tile; O = lambda *n: lambda o: o.name.startswith(n)
    if name.startswith('print'): return prints(pipe, dict(printmud='Mud', printsnow='Snow', printpartial='Partial')[name])
    if name == 'canvases': return canvases(pipe, O)
    c = BUILD[name](); rel = ROOT + c['rel']
    if c.get('tiles'): return pipe.export_tiles(pipe.collect(lambda o: True, 2, 0), rel, pipe.LV3 if c.get('lod') else None, cmat=c['cmat'], ckw=c['ckw'], lod_floor=120, note=c['note'])
    hero(c.get('hero', ()), c.get('boost', 1.)); g = pipe.collect(O('LOW_')); base = g.to_obj('HB'); src = [base]
    if c.get('hi_only'): hg = pipe.collect(O('HI_', 'LOW_base')); bpy.data.objects.remove(base); src = [hg.to_obj('HD')]
    elif any(o.name.startswith('HI_') for o in bpy.data.objects): src.append(pipe.collect(O('HI_')).to_obj('HD'))
    if c.get('slabs'): tri = np.array([[g.L[g.S[p]], g.L[g.S[p] + k], g.L[g.S[p] + k + 1]] for p in range(len(g.S)) for k in range(1, g.N[p] - 1)]); coll = pipe.slabs(g.V, tri, c['slabs'])
    elif c.get('allhull'): P = g.V; v, f, _ = pipe.hull(np.r_[P, P * [1, 1, 0]]); coll = (v, f, True)
    else: coll = pipe.collide(g, **c['ckw'])
    h, t = pipe.atlas(g, rel, c['res'], ao_dist=c['ao'], high=src, cage=c['cage'], margin=.003); ex = []
    if c.get('stripe'):
        q = pipe.collect(O('STR_')); ob = q.to_obj(); V, tv, nr, tl, tp, *_ = pipe.mesh_arrays(ob); tt = tile(MAT['S' + c['stripe']]); uv = pipe.tile_uv(V, tv, np.full(len(tv), tt['T']), q.comps()[0][tp]); bpy.data.objects.remove(ob)
        ex = [dict(P=V[tv], N=nr, UV=uv, C=np.full((len(tv), 3, 3), .9), bgsm=tt['bgsm'], tex=dict(Diffuse=tt['d'], Normal=tt['n'], Specular=tt['s']))]
    pipe.sub_atlas(h, rel, t, rel, levels=pipe.LV3 if c.get('lod') else None, lod_floor=120, cmat=c.get('cmat', 'Wood'), collision=coll, extra=ex, note=c['note'])


def nmap(h, step, k=1.):
    """Height (row 0 = bottom, metres) -> tangent normal map 0..1."""
    gy, gx = np.gradient(h, step); n = np.stack([-gx * k, -gy * k, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=2, keepdims=True); return n * .5 + .5


def prints(pipe, kind):
    f = footprint(kind); rel = ROOT + 'SasquatchPrint_' + kind; N = len(f['h']); W = f['W']; st = W / (N - 1); d = pipe.save_dds(rel + '_d', np.concatenate([pipe.srgb(f['col']), f['al'][..., None]], 2), 'BC3_UNORM'); n = pipe.save_dds(rel + '_n', nmap(f['h'], st, 1.2), 'BC5_UNORM')
    s = pipe.save_dds(rel + '_s', pipe.down(np.stack([np.full((N, N), .08), f['sm'], np.zeros((N, N))], -1), 2), 'BC5_UNORM'); b = pipe.write_bgsm(rel, diffuse=d, normal=n, spec=s, blend=True, decal=True, zwrite=False, shadows=False)
    m = 46; ix = np.linspace(0, N - 1, m + 1).astype(int); X = ix * st - W / 2; H = f['h'][np.ix_(ix, ix)] + .004; A = f['al']; P, U = [], []
    for j in range(m):
        for i in range(m):
            if A[ix[j]:ix[j + 1] + 1, ix[i]:ix[i + 1] + 1].max() < .02: continue
            q = [(X[i + a], X[j + b_], H[j + b_, i + a]) for a, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]; u = [((i + a) and ix[i + a] / (N - 1), ix[j + b_] / (N - 1)) for a, b_ in ((0, 0), (1, 0), (1, 1), (0, 1))]
            for t in ((0, 1, 2), (0, 2, 3)): P.append([q[k] for k in t]); U.append([u[k] for k in t])
    P, U = np.array(P, float), np.array(U, float); NN = np.zeros_like(P); NN[..., 2] = 1; info = pipe.write_nif(rel, [dict(P=P, N=NN, UV=U, C=np.ones_like(P), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=s), alpha='blend')]); V = P.reshape(-1, 3) * 70
    info['bounds'] = [round(float(v), 1) for v in (*V.min(0), *V.max(0))]; pipe.finish(rel, info, None, mode='decal', note='foot points to +Y')


def canvases(pipe, O):
    c = canvas_frame(); g = pipe.collect(O('LOW_')); rel = ROOT + 'UmberCanvas'; h, t = pipe.atlas(g, rel + 'Frame', c['res'], ao_dist=c['ao'], margin=.003); P8 = [CANVAS @ Vector((x, y, z)) for x in (-CW / 2, CW / 2) for y in (-.03, .03) for z in (-CH / 2, CH / 2)]; v, f, _ = pipe.hull(np.array([p[:] for p in P8])); w, q = CW / 2 - .010, CH / 2 - .010
    nrm = (CANVAS.to_3x3() @ Vector((0, -1, 0)))[:]; cor = [(CANVAS @ Vector((x, -.0105, z)))[:] for x, z in ((-w, -q), (w, -q), (w, q), (-w, q))]; uv = ((0, 0), (1, 0), (1, 1), (0, 1)); P = np.array([[cor[k] for k in t_] for t_ in ((0, 1, 2), (0, 2, 3))]); U = np.array([[uv[k] for k in t_] for t_ in ((0, 1, 2), (0, 2, 3))], float)
    for st in ('calm', 'steam', 'ash', 'unfinished'):
        nm = dict(calm='Calm', steam='Steaming', ash='Ash', unfinished='Unfinished')[st]; a, H = painting(st); a, H = a[::-1], H[::-1]; N = len(H); r2 = rel + '_' + nm; d = pipe.save_dds(r2 + '_d', a, 'BC1_UNORM'); n = pipe.save_dds(r2 + '_n', nmap(H * .0028, CW / N), 'BC5_UNORM'); s = pipe.save_dds(r2 + '_s', pipe.down(np.stack([np.full((N, N), .16), .22 + .25 * H, H * 0], -1), 2), 'BC5_UNORM')
        b = pipe.write_bgsm(r2, diffuse=d, normal=n, spec=s); pipe.sub_atlas(h, r2, t, rel + 'Frame', collision=(v, f, True), cmat='Cloth', extra=[dict(P=P, N=np.tile(nrm, (2, 3, 1)), UV=U, C=np.ones((2, 3, 3)), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=s))], note='same origin as UmberEasel')
