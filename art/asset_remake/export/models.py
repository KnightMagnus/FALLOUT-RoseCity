import re
"""One function per model. Run with run.sh <job> [<job>...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pipe import *
import rcrun
SC = os.path.join(HERE, 'scenes')


def R(*n): return lambda o: 'RENDERONLY' not in o.name and not any(k in o.name for k in n)
def O(*n): return lambda o: any(o.name.startswith(k) for k in n)
def big(g, n=8):
    lab, c = g.comps()
    for ax in range(3):
        for s, k in ((1, 'lo'), (-1, 'hi')):
            for i in np.argsort(s * c[k][:, ax])[:2]: print('FAR', 'xyz'[ax], k, g.mats[c['mat'][i]].name, g.names[c['obj'][i]], (c['lo'][i] * U).round(), (c['hi'][i] * U).round(), c['tris'][i])


# ------------------------------------------------------------------ mountains
def png(path, flip_green=False, alpha=False):
    """8-bit image as stored values 0..1, bottom row first."""
    im = bpy.data.images.load(path); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); a = a.reshape(h, w, 4)
    if flip_green: a[..., 1] = 1 - a[..., 1]
    return a if alpha else a[..., :3]


def mountain(which, rel, H, ex, summit):
    src = os.path.join(WORK, 'mtn', 'mtn'); d = save_dds(rel + '_d', png('%s/%s_d.png' % (src, which)), 'BC1_UNORM'); nf = png('%s/%s_n.png' % (src, which), True)
    n = save_dds(rel + '_n', nf, 'BC5_UNORM'); dl = save_dds(rel + '_LOD_d', down(png('%s/%s_d.png' % (src, which)), 2), 'BC1_UNORM')
    spc = flat_maps()[1]; b = write_bgsm(rel, diffuse=d, normal=n, spec=spc); g = None; info = None
    for kind in ('steam', 'ash'):
        rcrun.run('mountain.py', [src, which, SC, kind], dict(MTN_HEIGHT=H, MTN_EXAG=ex))
        t = collect(lambda o: o.name == which); i = t.V[:, 2].argmax(); mv = np.array(summit) / U - t.V[i]
        pl = collect(lambda o: o.name.startswith('Plume_')).move(mv)
        if g is None:
            g = t.move(mv)
            e = np.sort(np.c_[g.L, np.concatenate([np.roll(g.L[a:a + k], -1) for a, k in zip(g.S, g.N)])], 1)   # skirt below the open rim
            de = np.c_[g.L, np.concatenate([np.roll(g.L[a:a + k], -1) for a, k in zip(g.S, g.N)])]; u, ix, ct = np.unique(e, axis=0, return_index=True, return_counts=True); rim = de[ix[ct == 1]]
            uvv = np.zeros((len(g.V), 2)); uvv[g.L] = g.uv['SRC']; nv = len(g.V); g.V = np.r_[g.V, np.c_[g.V[:, :2], np.full(nv, -625 / U)]]
            q = np.c_[rim[:, 1], rim[:, 0], rim[:, 0] + nv, rim[:, 1] + nv]; o = len(g.L); g.L = np.r_[g.L, q.ravel()]; g.uv['SRC'] = np.r_[g.uv['SRC'], uvv[q.ravel() % nv]]
            g.S = np.r_[g.S, o + 4 * np.arange(len(q))]; g.N = np.r_[g.N, [4] * len(q)]; g.M = np.r_[g.M, [0] * len(q)]; g.O = np.r_[g.O, [0] * len(q)]; g._c = None; g.keep(np.ones(len(g.S), bool))
            ob = g.to_obj(angle=80); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); uv = loop_uv(ob, 'SRC')[tl]; bpy.data.objects.remove(ob)
            part = dict(P=V[tv], N=nr, UV=uv, C=np.ones((len(tv), 3, 3)), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=spc)); info = write_nif(rel, [part])
            h = g.copy(); info['lod'] = [dict(nif=l['nif'], tris=l['tris']) for l in lods(h, rel, info['tris'], ((4, .25), (8, .10), (16, .03)), None, tex=dl, uvname='SRC', nrm=n)]
            finish(rel, info, g, mode='own 2048 textures', note='summit at the installed summit')
        im = bpy.data.images['Smoke_' + kind]; w, hh = im.size; a = np.empty(w * hh * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(hh, w, 4).copy()
        col = np.array((.30, .27, .25) if kind == 'ash' else (.97, .97, .95)); dif = np.concatenate([srgb(np.clip(a[..., :3] * col, 0, 1)), a[..., 3:] * (1 if kind == 'ash' else .95)], 2)
        pd = save_dds('Backdrop/Plume_%s_d' % kind, dif, 'BC3_UNORM'); pb = write_bgsm('Backdrop/Plume_' + kind, diffuse=pd, normal=flat_maps()[0], spec=spc, blend=True, alpha=1.0, two_sided=True, shadows=False)
        ob = pl.to_obj(); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); uv = loop_uv(ob, 'SRC')[tl]; bpy.data.objects.remove(ob)
        pp = dict(P=V[tv], N=np.tile([0, 0, 1.], (len(tv), 3, 1)), UV=uv, C=np.ones((len(tv), 3, 3)), bgsm=pb, tex=dict(Diffuse=pd, Normal=flat_maps()[0], Specular=spc), two=True, alpha='blend')
        K = kind.capitalize(); fi = write_nif(rel + '_Plume' + K, [pp]); finish(rel + '_Plume' + K, fi, pl, note='plume cards only, same origin as the mountain')
        both = merge(g, pl); fi = write_nif(rel + '_' + K, [part, pp]); finish(rel + '_' + K, fi, both, note='mountain with %s plume' % kind)


def hood(): mountain('hood', 'Backdrop/MtHood', 92.857, 3.0, (13808, -2808, 6500))
def helens(): mountain('helens', 'Backdrop/MtStHelens', 60.71, 3.65, (5372, 10720, 4248))


# ------------------------------------------------------------------ MAX
def maxcar():
    rcrun.run('maxcar.py', [SC]); ck = dict(mind=.5, minlen=1.0); rel = 'New/MAX/RCMaxCar01'
    g = collect(lambda o: o.name == 'MAXCar_Intact'); h, t = atlas(g, rel, 2048); print('BND', g.bounds())
    sub_atlas(h, rel, t, rel, LV3, note='whole car, long axis X, nose both ends, rail top z 0', ckw=ck)
    lab, c = h.comps(); a = h.copy().keep((c['hi'][:, 0] < .02)[lab]); b = h.copy().keep((c['hi'][:, 0] >= .02)[lab])
    sub_atlas(a, rel + '_SectionA', t, rel, LV3, note='rear section, same origin as the whole car', ckw=ck); sub_atlas(b, rel + '_SectionB', t, rel, LV3, note='front section with the bellows, same origin', ckw=ck)
    d = collect(lambda o: o.name == 'MAXCar_Derailed'); d.move([-8, 10, 0]); d.move([0, 0, -d.V[:, 2].min() - .12]); export_atlas(d, rel + '_Derailed', 2048, levels=LV3, ckw=dict(mind=.9, minlen=1.5), note='rolled 24 degrees and yawed 28, windows out, wheels sunk 8 units')
    p = collect(lambda o: o.name == 'MAXCatenaryPole').move([-6, -3, 0]); export_atlas(p, 'New/MAX/RCMaxPole01', 512, ckw=dict(mind=.1, minlen=.2), note='arm reaches toward -Y')


# ------------------------------------------------------------------ signs
def whitestag():
    rcrun.run('whitestag.py', [SC, 'night']); g = collect(R(), 2, 0); big(g); export_tiles(g, 'Landmarks/WhiteStagSign', LV4, cmat='Metal', ckw=dict(mind=.25, minlen=1.0, maxtri=3000), lod_floor=250)
    signcard(g, 'Landmarks/WhiteStagSign', ((8, 900), (16, 500), (32, 300)))


def signcard(g, rel, targets):
    a = g.copy(); lab, c = a.comps(); nm = np.array([m.name for m in a.mats]); d = c['hi'] - c['lo']; print('COMPS', rel)
    for i in np.argsort(-c['area'])[:26]: print('   ', a.names[c['obj'][i]], nm[c['mat'][i]], c['tris'][i], c['lo'][i].round(2), c['hi'][i].round(2))
    lit = np.array([bool(re.search('Neon|Bulb|Letter|Socket|Lamp', x)) for x in nm]); a.drop(lambda c: (lit[c['mat']] & (c['area'] < 3 * d[:, 0] * d[:, 2])) | (c['area'] < 2.5)); print('card geo', a.ntris()); set_lods(rel, sign_lods(g, a, rel, targets))


def signs():
    rcrun.run('signs.py', [SC, 'night'], subs=[('for k in range(36):\n', 'for f in bm.faces: f.tag = True\nfor k in range(36):\n')]); kw = dict(cmat='Metal', ckw=dict(mind=.15, minlen=.8, maxtri=1500), lod_floor=200)
    def bracket(g):                                          # wall stand-offs, the frame hung in the air beside the tower before
        lo, hi = g.V.min(0), g.V.max(0); m = g.mi('Steel')
        for x in np.linspace(lo[0] + .5, hi[0] - .5, 4):
            for z in (.15, hi[2] - .15): g.box((x, .28, z), (.08, .5, .08), m)
        return g
    g = collect(O('UNION STATION'), 2, 0); f = g.V[g.L[np.flatnonzero(np.repeat(g.O, g.N) == g.names.index('UNION STATION_Frame'))]]; g.move([0, -f[:, 1].mean(), -f[:, 2].min()]); export_tiles(bracket(g), 'Landmarks/UnionStationSign', None, **kw)
    g = collect(O('GO BY TRAIN'), 2, 0).rotz(-90); f = g.V[g.L[np.flatnonzero(np.repeat(g.O, g.N) == g.names.index('GO BY TRAIN_Frame'))]]; g.move([0, -f[:, 1].mean(), -f[:, 2].min()]); export_tiles(bracket(g), 'Landmarks/GoByTrainSign', None, **kw)
    g = collect(O('POWELL', 'Powells', 'CITY'), 2, 0)
    g = g.keep(np.array(['RENDERONLY' not in g.names[o] for o in g.O])); g.drop(lambda c: (c['hi'][:, 1] > .8)); g.move([-30, 0, -g.V[:, 2].min()]); export_tiles(g, 'Landmarks/PowellsSign', LV4, **kw); signcard(g, 'Landmarks/PowellsSign', ((4, 2500), (8, 900), (16, 300), (32, 120)))


# ------------------------------------------------------------------ lift bridges
def tower(which, state):
    rcrun.run('lifttowers.py', [SC, which, state]); haw = which == 'hawthorne'; g = collect(R())
    dz, sx, sy, topz, bot = (889, 1225 / 1305.5, .89, 3194, -970) if haw else (787, 1025 / 1064., .932, 3398, -752)
    if state == 'normal': print('deck dropped', g.drop(lambda c: np.array([g.mats[m].name.startswith('Deck') for m in c['mat']])))
    H = 60. if haw else 58.; g.scale((sx, sy, 1)).remap(2, [0, 9.3, H], [0, dz / U, topz / U]); lo_, hi_ = dz / U - 1.0, dz / U + 8.6
    tw = np.array([n.endswith('Towers') for n in g.names]); pt = np.array([m.name.startswith('Paint') for m in g.mats])
    print('crossing bars dropped', g.drop(lambda c: tw[c['obj']] & pt[c['mat']] & (c['lo'][:, 1] < 4.7) & (c['hi'][:, 1] > -4.7) & (c['hi'][:, 2] > lo_) & (c['lo'][:, 2] < hi_)))
    for x in (-1, 1):
        cx = x * ((43.3 - 6) / 2 if haw else (37.9 - 7.5) / 2) * sx; tx = (6 if haw else 7.5) * sx; yy = (17.4 if haw else 30) * sy
        for y in (-1, 1): g.box((cx, y * yy / 2, (bot / U - .3) / 2), (tx + 2.0, 2.6, -bot / U - .3), 'Concrete', 1.12)
        g.box((cx, 0, bot / U + 3.5), (tx + 2.6, yy + 2.9, 7.), 'Concrete', 1.05)
    rel = 'Landmarks/%sBridgeTowers' % which.capitalize() + ('' if state == 'normal' else '_' + state.capitalize()); big(g)
    export_tiles(g, rel, LV4, cmat='Metal', ckw=dict(mind=.4, minlen=1.0, cap=400), note='state ' + state)


def haw(): tower('hawthorne', 'normal')
def haw_r(): tower('hawthorne', 'raised')
def haw_d(): tower('hawthorne', 'destroyed')
def steel(): tower('steel', 'normal')
def steel_r(): tower('steel', 'raised')
def steel_d(): tower('steel', 'destroyed')


# ------------------------------------------------------------------ Fremont, St Johns
def fremont():
    L, W, RO = 71.9, 50.476, 1060 / U
    rcrun.run('bridges2.py', [SC, 'fremont'], subs=[('LEN, W, H = 102.8, 35.4, 31.5', 'LEN, W, H = %r, %r, 25.1' % (L, W)), ('    DECK = 4.0\n', '    DECK = 3.257\n'),
        ('box(bm, ((-LEN / 2 + xb) / 2, 0, DECK + 1.3), (xb + LEN / 2, W * 0.66, 0.6)', 'box(bm, (xb / 2, 0, DECK + 1.3), (xb, 27.5, 0.6)'),
        ('box(bm, ((-LEN / 2 + xb) / 2, 0, DECK - 1.4), (xb + LEN / 2, W * 0.66, 0.6)', 'box(bm, (xb / 2, 0, DECK - 1.4), (xb, 27.5, 0.6)'), ('(7, W * 0.5, 0.6)', '(7, 18.0, 0.6)'),
        ('    box(bm, (-LEN / 2 + 2, 0, -1), (6, W * 0.8, 10), MI[\'concrete\'])\n', '')])
    g = collect(R()); dk = g.mi('Deck'); lv = np.zeros(len(g.V), bool); lv[g.L[np.repeat(g.M == dk, g.N)]] = True
    g.V[~lv, 0] += -.796 * g.V[~lv, 1] - 19 / U; g._c = None
    for s in (-1, 1):
        x0 = -L / 2 - .796 * s * RO - 19 / U
        g.box((x0 + .6, s * RO, (-417 + 400) / 2 / U), (4.2, 4.0, 817 / U), 'Concrete', 1.25); g.box((x0 + .6, s * RO, 420 / U), (5.0, 4.8, .9), 'Concrete')
    big(g); export_tiles(g, 'Landmarks/FremontArch', LV4, cmat='Concrete', ckw=dict(mind=.5, minlen=1.2, cap=300))


def stjohns():
    L = 115.5
    rcrun.run('bridges2.py', [SC, 'stjohns'], subs=[('LEN, W, H = 115.5, 32.3, 67.2', 'LEN, W, H = 115.5, 30.28, 55.1'), ('    DECK = 12.0\n', '    DECK = 13.57\n'), ('txs = (-LEN / 2 + 14, LEN / 2 - 14)', 'txs = (-LEN / 2 + 57.41, -LEN / 2 + 92.53)'),
        ('((DECK + 4, 14), (DECK + 22, 12), (DECK + 38, 10), (H - 12, 6))', '((DECK + 10.4, 9), (DECK + 20, 8), (DECK + 28.5, 6.5), (H - 9, 4.2))')])
    g = collect(R()); g.drop(lambda c: np.array([g.mats[m].name.startswith('Deck') for m in c['mat']])); g.move([L / 2, 0, 0])
    v = g.V; x = v[:, 0]; cb = np.zeros(len(v), bool); cb[g.L[np.repeat(g.M == g.mi('Steel'), g.N)]] = True; lo = (v[:, 2] > 12.4) & (v[:, 2] < 17.6) & (np.abs(v[:, 1]) > 8) & (np.abs(v[:, 1]) < 11.2) & (x < 45.7) & ~cb; v[lo, 2] -= 4.57 * (1 - x[lo] / 45.7); c2 = cb & (x < 55); v[c2, 2] -= 4.57 * (1 - x[c2] / 57.41); g._c = None   # the game deck ramps 630 -> 950
    st = g.mi('Steel')
    for s in (-1, 1):                                        # suspenders on the side spans
        y = s * 30.28 * .35
        for e, t in ((0., 57.41), (L, 92.53)):
            for k in range(1, 10):
                f = k / 10; px = e + (t - e) * f; dz = 14.57 - (4.57 * (1 - px / 45.7) if px < 45.7 else 0); z0 = 14.57 - (4.57 if e == 0 else 0); z = z0 + (51.5 - z0) * f - 12 * f * (1 - f)
                if z - dz > .6: g.box((px, y, (z + dz) / 2), (.09, .09, z - dz), st)
    for tx in (57.41, 92.53): g.box((tx, 0, (-774 / U - 2.5) / 2), (11.0, 31.0, 774 / U - 2.5), 'Concrete', 1.1)
    for e in (1.2, L - 1.2):
        for s in (-1, 1): g.box((e, s * 10.6, -.5 if e < 5 else 1.5), (2.4, 2.2, 19 if e < 5 else 24), 'Concrete')   # cable anchorages
    big(g); lg = g.copy()
    def thin(c):
        e = c['hi'] - c['lo']; vol = np.prod(np.sort(np.maximum(e, .05), 1)[:, :2], 1); d = np.linalg.norm(e, axis=1); tr = np.array([lg.mats[m].name.startswith('Paint') for m in c['mat']]) & (c['hi'][:, 2] < 18); k = (c['area'] < 2.2 * d * .35) | (tr & (d < 20))
        for q in (.25, .35, .5): print('thin', q, (c['area'] < 2.2 * d * q).sum(), 'of', len(d))
        return k
    lg.drop(thin); print('SJ lod geo', lg.ntris())
    export_tiles(g, 'North/StJohnsBridge', LV4, lodgeo=lg, lod_floor=5200, cmat='Metal', ckw=dict(mind=.6, minlen=1.5, cap=300, skip=lambda o, m: m.startswith('Steel')))


# ------------------------------------------------------------------ USS Portland
def uss():
    rcrun.run('ussportland.py', [SC]); g = collect(R()); big(g)
    export_tiles(g, 'North/USSPortland', LV3, cmat='Metal', ckw=dict(mind=.5, minlen=1.5, cap=300, maxtri=12000))


# ------------------------------------------------------------------ arenas, hangar, tram
def coliseum():
    rcrun.run('coliseum.py', [SC, 'night']); g = collect(R('FloodGlow', 'Beam'), 2, 0); g.move([0, 0, -.6]); big(g); s = 1495 / 1507.; g.scale((s, s, s)); h = 1495 / U
    for a, b, w, d in ((0, 1, 2 * h, 1.2), (0, -1, 2 * h, 1.2), (1, 0, 1.2, 2 * h), (-1, 0, 1.2, 2 * h)): g.box((a * (h - .6), b * (h - .6), -(420 + 35) / 2 / U), (w, d, (420 - 35) / U), 'Concrete')
    L = g.copy(); fl = np.array([n.startswith('Flood') for n in L.names]); st = L.mi('SteelRust'); L.drop(lambda c: fl[c['obj']] & (c['hi'][:, 2] - c['lo'][:, 2] < 3) & (c['area'] < 12)); L.drop(lambda c: np.array([n == 'FloodTowers' for n in L.names])[c['obj']] & (c['hi'][:, 2] - c['lo'][:, 2] > 12))
    for x, y, H in [(19.9 * a, 19.9 * b, 38) for a in (-1, 1) for b in (-1, 1)] + [(0, 19.9, 31), (0, -19.9, 31), (19.9, 0, 31), (-19.9, 0, 31)]: L.box((x, y, (14 + H) / 2 - .6), (.9, .9, H - 14), st)
    export_tiles(g, 'Core/MemorialColiseum', LV3, lodgeo=L, cmat='Concrete', ckw=dict(mind=.5, minlen=1.2, cap=420, maxtri=16000, skip=lambda o, m: o.startswith('Flood') or 'Text' in o))


def arena():
    rcrun.run('misc.py', [SC, 'arena'], subs=[('        box(bm, (26 * math.cos(a), 26 * math.sin(a), 1.4)', '        if abs(22.2 * math.cos(a)) < 9: continue\n        box(bm, (22.2 * math.cos(a), 22.2 * math.sin(a), 1.4)'), ('r = R + random.uniform(-3, 3)', 'r = R + random.uniform(-3, 0.2)'), ('(0, -R - 2.0, 4.0)', '(0, -R + 1.0, 4.0)'), ('(0, -R - 4.05, 3.0)', '(0, -R - 1.05, 3.0)'), ('(0, -R - 4.0, 8.6)', '(0, -R - 1.0, 8.6)')])
    g = collect(R()); n = 32; a = np.arange(n) * 2 * np.pi / n; g.prism(np.c_[20.3 * np.cos(a), 20.3 * np.sin(a)], -260 / U, .02, 'Concrete'); big(g)
    export_tiles(g, 'Core/RoseGardenArena', LV3, cmat='Concrete', ckw=dict(mind=.25, minlen=1.2, cap=420, maxtri=12000))


def hangar():
    rcrun.run('misc.py', [SC, 'hangar'], subs=[('box(bm, (-L / 2 + 0.5, 0, 0.02), (L - 1, W - 1, 0.04)', 'box(bm, (0, 0, 0.02), (L - 0.4, W - 0.4, 0.04)'), ('(0.3, RR * 0.6, Hw), MI[\'rib\'])   # slid aside', '(0.3, RR * 0.3, Hw), MI[\'rib\'])'), ('(L / 2 + 0.4, RR * 0.85, Hw / 2)', '(L / 2 + 0.4, RR * 0.85, Hw / 2)')])
    g = collect(R()); g.rotz(90).scale((1820 / 1554., 1520 / 1872., 962 / 1130.5)); lo, hi = g.V.min(0), g.V.max(0); g.move([-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0]); g.box((0, 0, -100 / U), (26.0, 21.72, 199 / U), 'Concrete'); big(g); export_tiles(g, 'PDX/PDXHangar', LV3, cmat='MetalSolid', ckw=dict(mind=.1, minlen=.3, cap=400))


def tram():
    rcrun.run('misc.py', [SC, 'tram']); o = bpy.data.objects['tram']; o.matrix_world = Matrix.Identity(4); g = collect(lambda o: o.name == 'tram'); g.move([0, 0, -10.58]).scale((.945,) * 3); big(g)
    export_atlas(g, 'WestHills/RCTramCabin01', 2048, root='NiNode', cmat='Metal', ckw=dict(mind=.3, minlen=.8), note='origin on the rope line, long axis X')


# ------------------------------------------------------------------ story props
def bubbler():
    rcrun.run('bubbler.py', [SC]); rel = 'Story/BensonBubbler'; g = collect(R('Jet')); w = collect(O('Jet'), 3, 0); ck = dict(mind=.08, minlen=.1)
    h, t = atlas(g, rel, 1024, ao_dist=.3); sub_atlas(h, rel, t, rel, ckw=ck)
    spc = flat_maps()[1]; n = flat_maps()[0]; d = save_dds('Story/BubblerWater_d', np.tile(np.array([.62, .72, .76]), (32, 32, 1)), 'BC1_UNORM'); b = write_bgsm('Story/BubblerWater', diffuse=d, normal=n, spec=spc, blend=True, alpha=.55, env=CUBE, two_sided=True, shadows=False)
    ob = w.to_obj(); V, tv, nr, *_ = mesh_arrays(ob); bpy.data.objects.remove(ob); P = V[tv]
    water = dict(P=P, N=nr, UV=np.full((len(tv), 3, 2), .5), C=np.ones((len(tv), 3, 3)), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=spc, EnvMap=CUBE), two=True, alpha='blend', env=1)
    sub_atlas(h, rel + '_Water', t, rel, ckw=ck, extra=[water], note='running water')
    k = 4; V_ = []; uv = []; N = []                                  # steam: crossed cards over each bowl, reusing the mountain steam texture
    for q in range(4):
        a = math.pi / 4 + q * math.pi / 2; c = np.array([.30 * math.cos(a), .30 * math.sin(a), .88])
        for r in (0, 1):
            dx = np.array([math.cos(r * math.pi / 2 + a), math.sin(r * math.pi / 2 + a), 0]) * .11; up = np.array([0, 0, .55]); p = [c - dx * .5, c + dx * .5, c + dx + up, c - dx + up]; u = [(0, 0), (1, 0), (1, 1), (0, 1)]
            for tr in ((0, 1, 2), (0, 2, 3)): V_.append([p[i] for i in tr]); uv.append([u[i] for i in tr]); N.append([[0, 0, 1.]] * 3)
    pd = 'RoseCity/Backdrop/Plume_steam_d.dds'; steam = dict(P=np.array(V_), N=np.array(N), UV=np.array(uv, float), C=np.ones((len(V_), 3, 3)), bgsm='Materials\\RoseCity\\Backdrop\\Plume_steam.BGSM', tex=dict(Diffuse=pd, Normal=n, Specular=spc), two=True, alpha='blend')
    sub_atlas(h, rel + '_Steam', t, rel, ckw=ck, extra=[water, steam], note='act 3: running water and steam')


def weather():
    rcrun.run('weathermachine.py', [SC, 'night']); g = collect(R()); big(g); export_atlas(g, 'New/WeatherMachine', 2048, levels=None, ckw=dict(mind=.12, minlen=.4, maxtri=4000), note='lamps lit')


# ------------------------------------------------------------------ new buildings
def lloyd():
    rcrun.run('lloyd.py', [SC]); g = collect(R(), 2, 0); big(g); export_tiles(g, 'New/LloydCenter', LV3, cmat='Concrete', ckw=dict(mind=.14, minlen=1.0, cap=900, maxtri=20000, skip=lambda o, m: 'Text' in o))


def bigpink():
    rcrun.run('bigpink.py', [SC]); g = collect(lambda o: o.name == 'BigPink'); m = collect(lambda o: o.name == 'MooringMast'); big(g); big(m)
    L = g.copy(); gl = np.array(['Glass' in m.name for m in L.mats]); L.drop(lambda c: gl[c['mat']] | (c['area'] > 8000) & (c['polys'] <= 6) & np.array(['Interior' in m.name for m in L.mats])[c['mat']])
    core = [o for o in bpy.data.objects if o.name == 'BigPink'][0]; v = np.array([x.co[:] for x in core.data.vertices[:4]]); L.prism(v[:, :2] / .94 * .995, 0, 122, L.mi('PinkGlass'))
    export_tiles(g, 'New/BigPink', LV4, lodgeo=L, cmat='Concrete', ckw=dict(mind=.55, minlen=5, cap=160, skip=lambda o, m: 'Glass' in m)); export_tiles(m, 'New/MooringMast', LV4, cmat='Metal', ckw=dict(mind=.4, minlen=1.0), note='same origin as BigPink')


def voodoo():
    rcrun.run('voodoo.py', [SC, 'night']); rel = 'New/VoodooDoughnuts'
    shop = O('VoodooShop', 'Awning', 'Glass', 'Counter', 'OPEN 24'); box_ = O('PinkBox', 'VOODOO RAD', 'Voodoo Rad Doughnuts.')
    g = collect(shop, 1, 0); print('street slabs dropped', g.drop(lambda c: (c['hi'][:, 2] < .01) & (c['area'] > 60))); big(g)
    export_tiles(g, rel, LV3, cmat='Concrete', ckw=dict(mind=.12, minlen=.8, cap=400, maxtri=8000, skip=lambda o, m: 'OPEN' in o), note='front -Y, corner of the building at the origin')
    s = collect(lambda o: R()(o) and not shop(o) and not o.name.startswith(('PinkBox', 'VOODOO RAD')), 1, 0); big(s); print('SIGN', {n: int((s.N[s.O == i] - 2).sum()) for i, n in enumerate(s.names) if (s.N[s.O == i] - 2).sum() > 300})
    export_tiles(s, rel + '_Sign', LV3, cmat='Metal', ckw=dict(mind=.3, minlen=1.5, maxtri=2000), lod_floor=200, note='blade sign and roof sign, same origin as the building')
    for nm, suf in (('PinkBox', ''), ('PinkBox_Open', '_Open')):
        o = bpy.data.objects[nm]; kids = [c for c in bpy.data.objects if c.parent == o]
        M = o.matrix_world.inverted(); g = collect(lambda x: x == o or x in kids, 1, 0); g.xf(M); export_atlas(g, 'New/VoodooPinkBox' + suf, 512, ao_dist=.1, cmat='Wood', ckw=dict(mind=.09, minlen=.2), note='clutter size')


FACTIONS = ('RoseAccord', 'FreeCoop', 'Bridgeburners', 'Loowit', 'Compact', 'FortVancouver')


def faction():
    emb = os.path.join(WORK, 'misc', 'out', 'emblems'); rcrun.run('factionkit.py', [SC, emb]); n, spc = flat_maps()
    pole = collect(lambda o: o.name == 'BannerPole_RoseAccord').move([2.5 * 5.2 - 1.6, 0, 0]); bar_ = collect(lambda o: o.name == 'Barricade_RoseAccord').move([2.5 * 5.2, 1.2, 0])
    def split(g, key):
        k = np.array([m.name.startswith(key) for m in g.mats])[g.M]; return g.copy().keep(~k), g.copy().keep(k)
    p0, cloth = split(pole, 'Banner_'); b0, paint = split(bar_, 'Paint_'); gpu()
    ob = cloth.to_obj(); V, tv, nr, tl, *_ = mesh_arrays(ob); cuv = loop_uv(ob, 'Float2' if 'Float2' in ob.data.uv_layers else ob.data.uv_layers[0].name)[tl]; CP = V[tv]; CN = nr; bpy.data.objects.remove(ob); print('cloth uv', cuv.min((0, 1)), cuv.max((0, 1)))
    ob = paint.to_obj(); V, tv, nr, tl, tp, *_ = mesh_arrays(ob); lab = paint.comps()[0][tp]; PP = V[tv]; PN = nr; bpy.data.objects.remove(ob)
    hp, t1 = atlas(p0, 'New/Factions/BannerPole', 512, ao_dist=.5); hb, t2 = atlas(b0, 'New/Factions/Barricade', 1024, ao_dist=.5)
    for f in FACTIONS:
        a = png('%s/banner_%s.png' % (emb, f), alpha=True); d = save_dds('New/Factions/Banner_%s_d' % f, a, 'BC3_UNORM')
        b = write_bgsm('New/Factions/Banner_' + f, diffuse=d, normal=n, spec=spc, alphatest=True, testref=96, two_sided=True)
        cl = dict(P=CP, N=CN, UV=cuv, C=np.ones((len(CP), 3, 3)), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=spc), two=True, alpha='test')
        sub_atlas(hp, 'New/Factions/BannerPole_' + f, t1, 'New/Factions/BannerPole', extra=[cl], ckw=dict(mind=.09, minlen=.09), note='pole at the origin, banner toward +X')
        pm = next(m for m in bpy.data.materials if m.name == 'Paint_' + f); t = tile(pm); uv = tile_uv(PP.reshape(-1, 3), np.arange(len(PP) * 3).reshape(-1, 3), np.full(len(PP), t['T']), lab); pb = write_bgsm('New/Factions/Stripe_' + f, diffuse=t['d'], normal=t['n'], spec=t['s'])
        pn = dict(P=PP, N=PN, UV=uv, C=np.ones((len(PP), 3, 3)), bgsm=pb, tex=dict(Diffuse=t['d'], Normal=t['n'], Specular=t['s']))
        sub_atlas(hb, 'New/Factions/Barricade_' + f, t2, 'New/Factions/Barricade', extra=[pn], ckw=dict(mind=.1, minlen=.4), note='faces -Y')


def murals():
    n, spc = flat_maps(); w, h = 5.0, 2.5
    for i in (1, 2, 3):
        a = png(os.path.join(WORK, 'misc', 'out', 'murals', 'mural_%d.png' % i)); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
        e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / 40.; rng = np.random.default_rng(i); nz = np.kron(rng.random((H // 16, W // 16)), np.ones((16, 16))) * .5 + np.kron(rng.random((H // 4, W // 4)), np.ones((4, 4))) * .5
        al = np.clip((e - nz * .9) * 2.5, 0, 1); d = save_dds('New/Murals/Mural%02d_d' % i, np.concatenate([a, al[..., None]], 2), 'BC3_UNORM')
        b = write_bgsm('New/Murals/Mural%02d' % i, diffuse=d, normal=n, spec=spc, blend=True, alpha=1.0, decal=True, shadows=False)
        P = np.array([[(-w, 0, 0), (w, 0, 0), (w, 0, 2 * h)], [(-w, 0, 0), (w, 0, 2 * h), (-w, 0, 2 * h)]]); uv = np.array([[(0, 0), (1, 0), (1, 1)], [(0, 0), (1, 1), (0, 1)]], float)
        inf = write_nif('New/Murals/RCMural%02d' % i, [dict(P=P, N=np.tile([0, -1., 0], (2, 3, 1)), UV=uv, C=np.ones((2, 3, 3)), bgsm=b, tex=dict(Diffuse=d, Normal=n, Specular=spc), alpha='blend')])
        inf['bounds'] = [-350, 0, 0, 350, 0, 350]; finish('New/Murals/RCMural%02d' % i, inf, None, note='flat decal, faces -Y, bottom centre at the origin, place 1 unit off the wall')


# ------------------------------------------------------------------ sculpts from the PC .blends
HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(AR, 'pc', 'renders')
MANNEQUIN = ('ArmL:0', 'ArmR:0', 'BaseLo:0', 'BodyLo:0', 'HandR:0', 'HeadLo:0', 'Ground')


def tris_of(g):
    ob = g.to_obj(); V, tv, *_ = mesh_arrays(ob); bpy.data.objects.remove(ob); return V, tv


def low(objs, target, weight):
    """Decimate each object to its share of target; small ones stay whole."""
    gs = {o.name: collect(lambda x, o=o: x == o) for o in objs}; n = {k: g.ntris() for k, g in gs.items()}; small = {k for k in n if n[k] < 700}; w = {k: n[k] ** .6 * weight.get(k, 1) for k in n if k not in small}
    left = target - sum(n[k] for k in small); r = None
    for k, g in gs.items():
        g.uv = {}
        if k not in small:
            t = min(n[k], left * w[k] / sum(w.values())); g = decim(g, t / n[k]) if t < n[k] * .95 else g; print('  low', k, n[k], '->', g.ntris())
            g.uv = {}
        r = merge(r, g) if r else g
    return r


def statue(blend, rel, target, weight, place, cell, extra=None, cage=.04, cmat='Stone', note=''):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PCB, blend)); hi = [o for o in bpy.data.objects if o.type == 'MESH' and o.name not in MANNEQUIN]
    for o in list(bpy.data.objects):
        if o not in hi: bpy.data.objects.remove(o)
    if extra: hi.append(extra())
    g = low(hi, target, weight); print('LOW', g.ntris(), g.bounds()); h, t = atlas(g, rel, 2048, high=hi, cage=cage, margin=.001); place(h); V, F = tris_of(h)
    sub_atlas(h, rel, t, rel, LV3, collision=slabs(V, F, cell), cmat=cmat, note=note, lod_floor=300, drop=False)


def bunyan():
    def place(h): h.rotz(-90).move([-80 / U, 0, 0])
    statue('RC_PaulBunyan_v2.blend', 'North/PaulBunyan', 34000, {'BaseMaleHead:0': 1.6, 'BaseMaleHands3rd:0': .8, 'OutfitM:0': 1.4, 'AxeHead': .5}, place, (2.2, 2.2, 1.9), note='front +X like the installed one')


def portlandia():
    k = .737
    def place(h): h.move([-25 / U, 0, -83 / U]).scale((k, k, k)).move([0, 96 / U, 0])
    def corbel():
        g = Geo(); g.mats = [bpy.data.materials['ledge_stone']]; g.box((25 / U, 33 / U, (0 - 446) / 2 / U), (720 / U, 770 / U, 446 / U), 0, 1.0)
        v = g.V; lo = v[:, 2] < -3; v[lo, 0] = 25 / U + (v[lo, 0] - 25 / U) * .45; b = v[:, 1].min(); v[lo, 1] = b + (v[lo, 1] - b) * .22; return g.to_obj('Corbel')
    statue('RC_Portlandia_v2.blend', 'Story/Portlandia', 38000, {'BaseFemaleHead:0': 1.6, 'Gown': 1.6, 'BaseFemaleHands3rd:0': .9, 'BaseFemaleBody:0': .7, 'BaseFemaleBodyOutfit_Dress_Sequin:0': .9}, place, (1.6, 1.6, 1.5), corbel, cmat='MetalSolid', note='kneels on her ledge: ledge top z 0, wall plane y -180, front +Y')


def vigilant():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(PCB, 'RC_Vigilant_v2.blend')); gpu(); rel = 'North/Vigilant'; obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name != 'Ground']
    paint = [o for o in obs if o.name.startswith(('Emblem', 'VIGILANT'))]; body = [o for o in obs if o not in paint]; n = {o.name: collect(lambda x, o=o: x == o).ntris() for o in body}; big_ = {k for k in n if n[k] > 1200}
    left = 44000 - sum(v for k, v in n.items() if k not in big_); w = {k: n[k] ** .75 * (1.4 if 'Hull' in k or 'hull' in bpy.data.objects[k].material_slots[0].material.name else 1) for k in big_}; g = None
    for o in body:
        a = collect(lambda x, o=o: x == o); a.uv = {'SRC': a.uv.get('SRC', np.zeros((len(a.L), 2)))}
        if o.name in big_:
            t = left * w[o.name] / sum(w.values())
            if t < n[o.name] * .95: a = decim(a, t / n[o.name])
            print('  low', o.name, n[o.name], '->', a.ntris())
        g = merge(g, a) if g else a
    # tinted diffuse per Prydwen material, baked over the unit uv square (tiny plane, so the world-space streaks stay constant)
    tx = {}
    for i in sorted(set(g.M.tolist())):
        m = g.mats[i]; im = {os.path.basename(x.image.filepath.replace('\\', '/')).lower(): x.image for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image}
        if not im: tx[i] = None; continue
        dn = next(k for k in im if k.endswith('_d.dds')); res = min(2048 if 'hull' in dn else 1024, max(256, *im[dn].size)); me = bpy.data.meshes.new('pl'); e = .001; me.from_pydata([(0, 0, 0), (e, 0, 0), (e, 0, e), (0, 0, e)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name='UVMap')
        for l, c in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
        pl = bpy.data.objects.new('pl', me); bpy.context.scene.collection.objects.link(pl); me.materials.append(m); only(pl); b = bake([m], [m], res, 'Base Color', 4)[..., :3]; bpy.data.objects.remove(pl)
        nm = m.name.split('.')[0]; d = save_dds('North/Vigilant_%s_d' % nm, srgb(b), 'BC1_UNORM', True); f = lambda s: next(('Interiors/Prydwen/' + k for k in im if k.endswith(s)), None); nn, ss = f('_n.dds') or flat_maps()[0], f('_s.dds') or flat_maps()[1]
        hull = nm.endswith(('_hull', '_canvas')); kw = dict(diffuse=d, normal=nn, spec=ss, spec_mult=.6 if hull else 1.0)
        tx[i] = dict(d=d, n=nn, s=ss, mean=[float(x) for x in srgb(b).reshape(-1, 3).mean(0)], b1=write_bgsm('North/Vigilant_' + nm, **kw), b2=write_bgsm('North/Vigilant_' + nm + '_2S', two_sided=True, **kw)); log('vig', nm, res, nn)
    til = {i: tile(g.mats[i]) for i in tx if tx[i] is None}; g.rotz(-90); ob = g.to_obj(); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); m = mi[tp]; lab = g.comps()[0][pid[tp]]; op = g.open[lab]; suv = loop_uv(ob, 'SRC')[tl].astype(float); bpy.data.objects.remove(ob)
    suv -= np.floor(suv.min(1))[:, None]                     # whole-tile shifts keep half-float uvs precise
    ao = avg_ao(ao_corners(V, tv, nr, 16), tv, nr); buv = tile_uv(V, tv, np.array([til[i]['T'] if i in til else 1. for i in range(len(g.mats))])[m], lab); parts = []; gl = lambda i: 'window' in g.mats[i].name
    for i in tx:
        for two in (False, True):
            k = (m == i) & (op == two)
            if not k.any(): continue
            t = tx[i] or til[i]; c = np.repeat((.45 + .55 * ao[k])[..., None], 3, 2)
            parts.append(dict(P=V[tv][k], N=nr[k], UV=suv[k] if tx[i] else buv[k], C=c, bgsm=(t['b2'] if two else t['b1']) if tx[i] else (t['bgsm2'] if two else t['bgsm']), tex=dict(Diffuse=t['d'], Normal=t['n'], Specular=t['s']), two=two))
    # emblem and name: painted decals with worn edges
    q = None
    for o in paint: a = collect(lambda x, o=o: x == o); a.uv = {}; q = merge(q, a) if q else a
    ob = q.to_obj(); unwrap(ob, .004); only(ob); ms = [x for x in ob.data.materials]; col = bake(ms, ms, 2048, 'Base Color', 8, 8, uv_layer='ATLAS'); al = bake(ms, ms, 2048, 'Alpha', 8, 8, uv_layer='ATLAS')
    d = save_dds('North/Vigilant_Paint_d', np.concatenate([srgb(col[..., :3]), np.clip(al[..., :1], 0, 1)], 2), 'BC3_UNORM'); pn, ps = flat_maps(); pb = write_bgsm('North/Vigilant_Paint', diffuse=d, normal=pn, spec=ps, blend=True, alpha=1.0, decal=True, two_sided=True, shadows=False)
    pq = unwrapped(q, ob); bpy.data.objects.remove(ob); pq.rotz(-90); ob = pq.to_obj(); PV, ptv, pnr, ptl, *_ = mesh_arrays(ob); puv = loop_uv(ob, 'ATLAS')[ptl]; bpy.data.objects.remove(ob)
    parts.append(dict(P=PV[ptv], N=pnr, UV=puv, C=np.ones((len(ptv), 3, 3)), bgsm=pb, tex=dict(Diffuse=d, Normal=pn, Specular=ps), two=True, alpha='blend'))
    # collision: real floors and walls, simplified shell
    nm = np.array([x.name for x in g.mats]); fl = np.array([x.startswith(('pryfloor', 'pryramp', 'prywall', 'prystairs')) for x in nm]); sh = np.array([x.startswith(('pryhull', 'prytail', 'cone', 'prywindows')) for x in nm])
    a, b = g.copy().keep(fl[g.M]), reduce(g.copy().keep(sh[g.M]), 5000); cv, cf = tris_of(merge(a, b)); log('collision tris', len(cf))
    info = write_nif(rel, parts, ((cv, cf, False), 'Metal'), 'BSFadeNode'); cols = {i: (tx[i] or til[i])['mean'] for i in tx}
    info['lod'] = [dict(nif=l['nif'], tris=l['tris']) for l in lods(g, rel, info['tris'], ((4, .25),), lambda i: cols.get(i, [.4] * 3)) + env_lods(g.copy().keep(np.array([not x.startswith(('prywalkway', 'prystairs')) for x in nm])[g.M]), rel, .5, ((8, 4600), (16, 4000), (32, 4000)), lambda i: cols.get(i, [.4] * 3))]
    ring = collect(lambda o: o.name == 'MooringRing').rotz(-90); print('RING', ring.bounds()); finish(rel, info, g, mode='Prydwen uvs, tinted diffuse, base-game normal and specular maps', note='bow -X; ring bounds %s' % ring.bounds(), materials=sorted({p['bgsm'] for p in parts}))


def vaultdoors():
    """Number decals only: the base-game VltGearDoor01/02/Static01 all carry the number on VaultNumber111.BGSM, so a material swap per door is enough."""
    for num in ('503', '971', '205', '1845', '1859', '1980'):
        d = save_dds('New/VaultNumber%s_d' % num, png('%s/cache/vnum_%s.png' % (HERE, num), alpha=True), 'BC3_UNORM')
        write_bgsm('New/VaultNumber%s' % num, diffuse=d, normal='Shared/FlatFlat_n.dds', blend=True, testref=127, decal=True, spec_mult=.2, smooth=.2); log('DONE VaultNumber', num)


if __name__ == '__main__':
    for w in sys.argv[sys.argv.index('--') + 1:]: globals()[w]()
