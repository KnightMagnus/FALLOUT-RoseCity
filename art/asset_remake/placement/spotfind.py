"""Open ground for the v0.2.1 props, checked on the real meshes (ray casts): flat enough, nothing in the footprint, clear of people, markers and doors.
usage: spotfind.py -- <work dir with jobs.pkl> <out json> <first> <step>"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(H, 'wallfind2.py'), encoding='utf8').read(); __file__ = os.path.join(H, 'wallfind2.py'); A = sys.argv[sys.argv.index('--') + 1:]
src = src.replace("'sites_m2.pkl'", "'jobs.pkl'"); exec(src[:src.index('MS = float(')]); R = {}
for j in D[int(A[2])::int(A[3])]:
    V, F, n = [], [], 0; names = []
    for e, m, p, Rm, sc, b in j['refs']:
        g = load(m)
        if g is None: continue
        V.append(g[0] * sc @ Rm.T + np.array(p)); F.append(g[1] + n); n += len(g[0]); names += [e] * len(g[1])
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()) if V else None; cx, cy = j['c']
    def terr(x, y):
        if j['cell']: return 0.0
        Z = j['Z']; u, v = (x - j['g0'][0]) / 64, (y - j['g0'][1]) / 64; a, b = int(v), int(u); fv, fu = v - a, u - b
        return float(Z[a, b] * (1 - fv) * (1 - fu) + Z[a, b + 1] * (1 - fv) * fu + Z[a + 1, b] * fv * (1 - fu) + Z[a + 1, b + 1] * fv * fu)
    def top(x, y, zt):
        h = T.ray_cast(Vector((x, y, zt)), Vector((0, 0, -1)), 9000) if T else (None,); t = terr(x, y); return (h[0].z, names[h[2]]) if h[0] is not None and h[0].z > t else (t, 'ground')
    def up(x, y, z, hh): h = T.ray_cast(Vector((x, y, z)), Vector((0, 0, 1)), hh) if T else (None,); return h[0] is None
    x0, y0, x1, y1, hh = j['fp']; best = None; why = {}; k = max(1, int(j['r'] // j['step']))
    for ix, iy in sorted(((a, b) for a in range(-k, k + 1) for b in range(-k, k + 1)), key=lambda q: q[0] ** 2 + q[1] ** 2):
        if best: break
        x, y = cx + ix * j['step'], cy + iy * j['step']
        if not j.get('minr', 0) <= math.hypot(x - cx, y - cy) <= j['r'] + 1: continue
        for hd in j['hd']:
            a = math.radians(hd); c, s = math.cos(a), math.sin(a); L = []; bad = None; base = j.get('zb') or terr(x, y); zt = base + 120 if j['cell'] else base + 260
            z0 = top(x, y, min(zt, base + 110) if j['cell'] else zt)[0]
            nx, ny = max(3, min(13, int((x1 - x0) / 24) + 1)), max(3, min(11, int((y1 - y0) / 24) + 1))
            for u in np.linspace(x0, x1, nx):
                for v in np.linspace(y0, y1, ny):
                    X_, Y_ = x + u * c + v * s, y - u * s + v * c; z, nm = top(X_, Y_, z0 + (70 if not j['cell'] else 45)); L.append(z)
                    if abs(z - z0) > j['un'] + 2: bad = 'uneven:' + nm; break
                    if not up(X_, Y_, z + 3, hh): bad = 'blocked above'; break
                if bad: break
            if not bad and max(L) - min(L) > j['un']: bad = 'slope'
            if not bad:                                     # sides: nothing cuts through between the sample points
                for f in (.3, .7):
                    P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
                    for (u0, v0), (u1, v1) in zip(P, P[1:]):
                        p0 = Vector((x + u0 * c + v0 * s, y - u0 * s + v0 * c, max(L) + 4 + hh * f)); p1 = Vector((x + u1 * c + v1 * s, y - u1 * s + v1 * c, max(L) + 4 + hh * f)); d = p1 - p0
                        if T and T.ray_cast(p0, d.normalized(), d.length)[0] is not None: bad = 'side'
            if not bad and not j['cell']:
                for e, p in j['keep']:
                    dx, dy = p[0] - x, p[1] - y; lu, lv = dx * c - dy * s, dx * s + dy * c
                    if x0 - 30 < lu < x1 + 30 and y0 - 30 < lv < y1 + 30 and abs(p[2] - z0) < 250 and not j['id'].startswith('note'): bad = 'marker ' + e
            if bad: why[bad] = why.get(bad, 0) + 1; continue
            best = dict(pos=[round(x, 1), round(y, 1), round(sum(L) / len(L), 1)], rz=hd, lo=round(min(L), 1), hi=round(max(L), 1), on=top(x, y, z0 + 70)[1], moved=round(math.hypot(x - cx, y - cy))); break
    if not (j['id'].startswith('wreck') and not best): print('SPOT', j['id'], best or ('NONE', sorted(why.items(), key=lambda q: -q[1])[:5]), flush=True)
    if best: R[j['id']] = best
json.dump(R, open(OUT, 'w'), indent=1)
