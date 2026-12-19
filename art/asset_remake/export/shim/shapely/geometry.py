"""Tiny stand-in for the two shapely calls whitestag.py makes: Polygon(pts).buffer(-d).intersection(LineString)."""
import math
class LineString:
    geom_type = 'LineString'
    def __init__(s, pts): s.coords = [tuple(map(float, p[:2])) for p in pts]
    @property
    def length(s): return sum(math.dist(a, b) for a, b in zip(s.coords, s.coords[1:]))
    @property
    def is_empty(s): return len(s.coords) < 2
class MultiLineString:
    geom_type = 'MultiLineString'
    def __init__(s, g): s.geoms = list(g)
    is_empty = property(lambda s: not s.geoms)
class Polygon:
    geom_type = 'Polygon'; is_valid = True
    def __init__(s, pts, inset=0.0): s.p = [tuple(map(float, q[:2])) for q in pts]; s.inset = inset
    def buffer(s, d): return Polygon(s.p, s.inset - d)
    @property
    def bounds(s):
        xs, ys = zip(*s.p); return min(xs) + s.inset, min(ys) + s.inset, max(xs) - s.inset, max(ys) - s.inset
    def _in(s, x, y):
        c = False; dm = 1e9; n = len(s.p)
        for i in range(n):
            (x0, y0), (x1, y1) = s.p[i], s.p[(i + 1) % n]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
            dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy or 1e-12
            t = max(0, min(1, ((x - x0) * dx + (y - y0) * dy) / L)); dm = min(dm, math.hypot(x0 + t * dx - x, y0 + t * dy - y))
        return c and dm >= s.inset
    def contains(s, pt): return s._in(*pt.coords[0])
    def intersection(s, line):
        out = []
        for a, b in zip(line.coords, line.coords[1:]):
            L = math.dist(a, b); n = max(2, int(L / 0.01)); run = None
            for k in range(n + 1):
                t = k / n; q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                if s._in(*q): run = [q, q] if run is None else [run[0], q]
                elif run: out.append(LineString(run)); run = None
            if run: out.append(LineString(run))
        out = [o for o in out if o.length > 1e-6]
        return out[0] if len(out) == 1 else MultiLineString(out)
