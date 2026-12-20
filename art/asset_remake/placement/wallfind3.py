"""Walls for the 20 extra murals and street-art pieces (RCMural04_* to 11_*, RCStreet*), from wallfind2.py: tests the suggested wall first, then searches nearby.
usage: wallfind3.py -- <work dir with sites_m2.pkl> <out json> <piece> [piece ...]"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, 'wallfind2.py'), encoding='utf8').read(); __file__ = os.path.join(H, 'wallfind2.py')
exec(src[:src.index('res = {}\nfor site in a[2:]')])                                        # mesh loading and the wall rules of wallfind2
SIZE = lambda n: (315, 630) if n[:7] in ('Mural04', 'Mural07', 'Mural10') else (700, 350) if 'Mural' in n else (175, 175)
TAKEN = []; OUTJ = {}; body = src[src.index('for site in a[2:]'):]; pre = body[body.index('\n') + 1:body.index("    walls = {}; fixed")]; import textwrap; pre = textwrap.dedent(pre).replace('TAKEN = []', '_n = 0')
def fit(h, nn, z0, w, hh):
    t = Vector((-nn.y, nn.x, 0)); dev = []
    for u in np.linspace(-.5, .5, 9):
        for v_ in np.linspace(.02, .98, 13):
            o = h + t * (u * w); o = Vector((o.x, o.y, z0 + v_ * hh)) + nn * 150; r = T.ray_cast(o, -nn, 190)
            if r[0] is None: return 'edge'
            if not W[r[2]]: return 'not a wall'
            if abs(r[3] - 150) > 12: return 'uneven %d' % (r[3] - 150)
            if re.search('window|glass|door|shop', TN[int(G[r[2]])], re.I): return 'window'
            dev.append(r[3] - 150)
    P9 = np.array([h.x, h.y, z0 + hh / 2])
    for a_, b_ in AVOID:
        d = P9 - a_; al = abs(d[0] * t.x + d[1] * t.y); aw = abs(d[0] * nn.x + d[1] * nn.y)
        if aw < 60 + b_ * .5 and al < w / 2 + b_ and abs(d[2]) < hh / 2 + b_: return 'sign, door or picture in the way'
    for e_, m_, p_, R_, sc_, b_ in q['refs']:                                                   # placed pictures by their full size
        if not e_.startswith('poster_'): continue
        c_ = np.array(p_) + np.array([0, 0, b_[5] * sc_ / 2]); d = P9 - c_
        if abs(d[0] * nn.x + d[1] * nn.y) < 90 and abs(d[0] * t.x + d[1] * t.y) < w / 2 + b_[3] * sc_ + 25 and abs(d[2]) < hh / 2 + b_[5] * sc_ / 2 + 20: return 'picture in the way'
    for a_, b_ in TAKEN:
        if np.linalg.norm(a_ - P9) < b_ + math.hypot(w, hh) / 2 + 25: return 'taken by another new piece'
    o = Vector((h.x, h.y, z0 + hh / 2)) + nn * 8; far = []
    for an in (-40, -20, 0, 20, 40): r = math.radians(an); g = T.ray_cast(o, nn * math.cos(r) + t * math.sin(r), 1600); far.append(1600 if g[0] is None else g[3])
    if min(far[1:4]) < 300: return 'view blocked'
    ok = False                                                                                  # someone on the street, under open sky, sees the whole picture
    for dist in (350, 550, 800):
        e0 = Vector((h.x, h.y, 0)) + nn * dist; e0.z = gz(e0.x, e0.y) + 130
        if T.ray_cast(e0, Vector((0, 0, 1)), 12000)[0] is not None: continue
        for u in (-.42, 0, .42):
            for v_ in (.25, .85):
                g = Vector((h.x, h.y, z0 + v_ * hh)) + t * (u * w) + nn * 6; d_ = g - e0
                if T.ray_cast(e0, d_.normalized(), d_.length - 2)[0] is not None: break
            else: continue
            break
        else: ok = True; break
    if not ok: return 'not seen from the street'
    return dict(pos=[round(v, 1) for v in (h + nn * (1.5 - min(dev)))[:2]] + [round(z0, 1)], rz=round(math.degrees(math.atan2(-nn.x, -nn.y)) % 360, 1), far=round(sum(far) / 5), uneven=round(max(dev) - min(dev), 1))
for site in a[2:]:
    name, _, other = site.partition('@'); site = other or name; exec(pre); site = name; w, hh = SIZE(site); r0 = math.radians(q['rz']); nn = Vector((-math.sin(r0), -math.cos(r0), 0)); hit = T.ray_cast(Vector(c) + nn * 30, -nn, 60); got = fit(hit[0], nn, c[2], w, hh) if hit[0] else 'no wall there'; first = got; kind = 'suggested'
    if isinstance(got, str):
        best = []; kind = 'new'; seen = set()
        for dx in range(-4200, 4201, 300):
            for dy in range(-4200, 4201, 300):
                x, y = c[0] + dx, c[1] + dy; z = gz(x, y)
                if T.ray_cast(Vector((x, y, z + 60)), Vector((0, 0, 1)), 1500)[0] is not None: continue
                for k in range(16):
                    d = Vector((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0)); h, n2, i, dist = T.ray_cast(Vector((x, y, z + 190)), d, 1500)
                    if h is None or dist < 260 or not W[i] or abs(n2.z) > .06: continue
                    n2 = n2 if n2.dot(d) < 0 else -n2; n2 = Vector((n2.x, n2.y, 0)).normalized(); key = (round(h.x / 90), round(h.y / 90))
                    if n2.dot(d) > -.35 or key in seen: continue
                    seen.add(key); foot = gz(h.x + n2.x * 60, h.y + n2.y * 60)
                    for lift in ((30, 60) if hh < 200 else (60, 130, 230)):
                        f = fit(h, n2, foot + lift, w, hh)
                        if isinstance(f, str): continue
                        best.append((f['far'] / 1600 - math.hypot(h.x - c[0], h.y - c[1]) / 2600 - lift * .001 - f['uneven'] * .05, f)); break
        got = max(best, key=lambda b: b[0])[1] if best else None
    print('PIECE', site, kind if got else 'NONE', '' if kind == 'suggested' else '(suggested: %s)' % first, got, flush=True)
    if got: OUTJ[site] = dict(got, spot=kind); TAKEN.append((np.array(got['pos']) + np.array([0, 0, hh / 2]), math.hypot(w, hh) / 2))
json.dump(OUTJ, open(OUT, 'w'), indent=1)
