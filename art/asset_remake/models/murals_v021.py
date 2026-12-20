"""New murals and street art for v0.2.1: paints the pictures (PNG with see-through paint loss). The three existing murals are not touched.
Original drawings. Fonts are baked in: Yellowtail (Apache 2.0) and the Windows fonts the v0.2.1 props already use.
Run with the QGIS Python (PyQt6, numpy, scipy): murals_v021.py OUTDIR [name ...]"""
import sys, os, math, random
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen'); os.environ.setdefault('QT_QPA_FONTDIR', r'C:\Windows\Fonts')
if os.name == 'nt': os.add_dll_directory(os.path.join(os.environ.get('OSGEO4W_ROOT', r'C:\Program Files\QGIS 4.2.3'), 'apps', 'Qt6', 'bin'))
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
from PyQt6.QtGui import QGuiApplication, QImage, QPainter, QPainterPath, QColor, QPen, QBrush, QLinearGradient, QRadialGradient, QPolygonF, QFont, QFontDatabase, QTransform
from PyQt6.QtCore import QPointF as P, QRectF as R, Qt
APP = QGuiApplication([]); HERE = os.path.dirname(os.path.abspath(__file__))
FAM = {k: QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(p))[0] for k, p in dict(
    script=os.path.join(HERE, 'work', 'misc', 'rc', 'Yellowtail-Regular.ttf'), block=r'C:\Windows\Fonts\impact.ttf', black=r'C:\Windows\Fonts\ariblk.ttf', serif=r'C:\Windows\Fonts\georgiab.ttf', hand=r'C:\Windows\Fonts\Inkfree.ttf').items()}
CREAM, INK = '#efe3c6', '#1b1a1c'


def col(c, a=255):
    q = QColor(*c) if isinstance(c, tuple) else QColor(c)
    if a != 255: q.setAlpha(a)
    return q
def lin(x0, y0, x1, y1, *st):
    g = QLinearGradient(x0, y0, x1, y1)
    for i, c in enumerate(st): g.setColorAt(i / (len(st) - 1), col(c))
    return QBrush(g)
def rad(x, y, r, *st):
    g = QRadialGradient(x, y, r)
    for i, c in enumerate(st): g.setColorAt(i / (len(st) - 1), c if isinstance(c, QColor) else col(c))
    return QBrush(g)


class Art:
    def __init__(s, w, h, bg=None):
        s.w, s.h = w, h; s.im = QImage(w, h, QImage.Format.Format_ARGB32); s.im.fill(0); s.q = QPainter(s.im)
        s.q.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        if bg is not None: s.q.fillRect(0, 0, w, h, bg if isinstance(bg, QBrush) else col(bg))
    def path(s, p, f=None, st=None, w=0):
        s.q.setBrush(Qt.BrushStyle.NoBrush if f is None else f if isinstance(f, QBrush) else QBrush(col(f) if not isinstance(f, QColor) else f))
        s.q.setPen(Qt.PenStyle.NoPen if st is None else QPen(st if isinstance(st, (QColor, QBrush)) else col(st), w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)); s.q.drawPath(p)
    def poly(s, pts, f=None, st=None, w=0): p = QPainterPath(); p.addPolygon(QPolygonF([P(*a) for a in pts])); p.closeSubpath(); s.path(p, f, st, w)
    def rect(s, x0, y0, x1, y1, f=None, st=None, w=0): p = QPainterPath(); p.addRect(R(x0, y0, x1 - x0, y1 - y0)); s.path(p, f, st, w)
    def ell(s, x, y, rx, ry=None, f=None, st=None, w=0): p = QPainterPath(); p.addEllipse(P(x, y), rx, ry or rx); s.path(p, f, st, w)
    def line(s, pts, c, w): s.path(spline(pts) if len(pts) > 2 else seg(pts), None, c, w)
    def blob(s, pts, f=None, st=None, w=0): s.path(spline(pts, True), f, st, w)
    def text(s, t, x, y, h, font, f, st=None, w=0, maxw=None, space=0, rot=0, stencil=False, shadow=None):
        """Centred text, h = capital height in pixels, squeezed to maxw."""
        p = letters(t, font, h, space); b = p.boundingRect(); k = min(1, maxw / b.width()) if maxw else 1
        T = QTransform().translate(x, y).rotate(rot).scale(k, 1).translate(-b.center().x(), h / 2); p = T.map(p)
        if stencil:
            cut = QPainterPath(); step = h * 1.07; n = int(b.width() / step) + 2
            for i in range(-n, n): cut.addRect(R(x + i * step * k, y - h, h * .045, h * 2))
            p = p.subtracted(cut)
        if shadow: s.path(QTransform().translate(h * .06, h * .06).map(p), shadow)
        if st: s.path(p, None, st, w)
        s.path(p, f); return p
    def arr(s):
        s.q.end(); m = s.im.convertToFormat(QImage.Format.Format_RGBA8888); b = m.constBits(); b.setsize(m.sizeInBytes()); return np.frombuffer(bytes(b), np.uint8).reshape(s.h, m.bytesPerLine() // 4, 4)[:, :s.w].astype(np.float32) / 255


def seg(pts):
    p = QPainterPath(P(*pts[0]))
    for a in pts[1:]: p.lineTo(*a)
    return p
def spline(pts, closed=False):
    n = len(pts); p = QPainterPath(P(*pts[0])); g = (lambda i: pts[i % n]) if closed else (lambda i: pts[max(0, min(n - 1, i))])
    for i in range(n if closed else n - 1):
        a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); p.cubicTo(P(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6), P(c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6), P(*c))
    if closed: p.closeSubpath()
    return p
def letters(t, font, h, space=0):
    f = QFont(FAM[font]); f.setPixelSize(400); f.setWeight(dict(black=QFont.Weight.Black, serif=QFont.Weight.Bold).get(font, QFont.Weight.Normal)); f.setHintingPreference(QFont.HintingPreference.PreferNoHinting)
    if space: f.setLetterSpacing(QFont.SpacingType.PercentageSpacing, 100 + space)
    c = QPainterPath(); c.addText(0, 0, f, 'H'); p = QPainterPath(); p.addText(0, 0, f, t); k = h / c.boundingRect().height(); return QTransform().scale(k, k).map(p)
def caps(parts):
    """Silhouette from tapered limbs (x0, y0, r0, x1, y1, r1)."""
    u = QPainterPath(); u.setFillRule(Qt.FillRule.WindingFill)
    for x0, y0, r0, x1, y1, r1 in parts:
        a = math.atan2(y1 - y0, x1 - x0); nx, ny = -math.sin(a), math.cos(a); q = QPainterPath()
        q.addPolygon(QPolygonF([P(x0 + nx * r0, y0 + ny * r0), P(x1 + nx * r1, y1 + ny * r1), P(x1 - nx * r1, y1 - ny * r1), P(x0 - nx * r0, y0 - ny * r0)])); q.closeSubpath(); u = u.united(q)
        for x, y, r in ((x0, y0, r0), (x1, y1, r1)): e = QPainterPath(); e.addEllipse(P(x, y), r, r); u = u.united(e)
    return u


# ------------------------------------------------------------------ motifs
def rays(a, x, y, r, n, c, off=0., duty=.5):
    for i in range(n):
        t = 2 * math.pi * (i + off) / n; d = math.pi / n * duty; a.poly([(x, y), (x + r * math.cos(t - d), y + r * math.sin(t - d)), (x + r * math.cos(t + d), y + r * math.sin(t + d))], c)
def rose(a, x, y, r, hue=((232, 70, 78), (176, 24, 44), (92, 8, 26)), seed=1):
    g = random.Random(seed); a.ell(x, y, r * .5, None, hue[1])
    for k, (s, n) in enumerate(((1., 7), (.84, 6), (.68, 6), (.52, 5), (.37, 4), (.23, 3))):
        for i in range(n):
            t = 2 * math.pi * (i + .5 * (k % 2) + g.uniform(-.1, .1)) / n; px, py = x + r * s * .5 * math.cos(t), y + r * s * .5 * math.sin(t); u = r * s * .56
            pts = [(px + u * m * math.cos(t + v), py + u * m * math.sin(t + v)) for v, m in ((-1.9, .75), (-1.1, .98), (-.45, 1.05), (0, .96), (.45, 1.05), (1.1, .98), (1.9, .75), (math.pi, .6))]
            f = QRadialGradient(x, y, r * s * 1.08); f.setColorAt(0, col(hue[2])); f.setColorAt(.5, col(hue[1])); f.setColorAt(.93, col(hue[0])); f.setColorAt(1, col(tuple(min(255, int(c * 1.15 + 14)) for c in hue[0])))
            a.blob(pts, QBrush(f), hue[2], r * .016)
    a.line([(x - r * .1, y + r * .02), (x - r * .03, y - r * .1), (x + r * .09, y - r * .03), (x + r * .03, y + r * .08), (x - r * .03, y + r * .03)], hue[2], r * .03)
def leaf(a, x, y, L, ang, c, vein):
    a.q.save(); a.q.translate(x, y); a.q.rotate(ang); n = 7; top = [(L * i / n, -L * .27 * math.sin(math.pi * (i / n) ** .8) * (1 + .12 * (i % 2))) for i in range(n + 1)]; a.poly(top + [(p, -q) for p, q in top[::-1]], c)
    a.line([(0, 0), (L * .92, 0)], vein, L * .02)
    for i in range(1, 6): a.line([(L * i / 7, 0), (L * (i + .8) / 7, -L * .15)], vein, L * .012); a.line([(L * i / 7, 0), (L * (i + .8) / 7, L * .15)], vein, L * .012)
    a.q.restore()
def fern(a, x, y, L, ang, c, bend=26., n=17):
    t = math.radians(ang); px, py = x, y
    for i in range(n):
        s = 1 - i / n; t += math.radians(bend / n); nx, ny = px + L / n * math.cos(t), py + L / n * math.sin(t); a.line([(px, py), (nx, ny)], c, L * .022 * s + 2)
        for sd in (-1, 1):
            u = t + sd * 1.15; l = L * .30 * s ** .8 * min(1, (i + 2) / 4); a.poly([(px, py), (px + l * .5 * math.cos(u - .18), py + l * .5 * math.sin(u - .18)), (px + l * math.cos(u - sd * .25), py + l * math.sin(u - sd * .25)), (px + l * .5 * math.cos(u + .18), py + l * .5 * math.sin(u + .18))], c)
        px, py = nx, ny
def fir(a, x, y, h, c, seed=0):
    g = random.Random(seed); n = 11; w = h * .21; pts = [(x, y - h)]; left = []
    for i in range(1, n + 1):
        f = i / n; pts.append((x + w * f * g.uniform(.85, 1.1), y - h + h * .95 * f + h * .02)); pts.append((x + w * f * .5, y - h + h * .95 * f)); left += [(x - w * f * g.uniform(.85, 1.1), y - h + h * .95 * f + h * .02), (x - w * f * .5, y - h + h * .95 * f)]
    a.rect(x - h * .018, y - h * .1, x + h * .018, y + h * .03, c); a.poly(pts + left[::-1], c)
def mushroom(a, x, y, h, cap, stem, spot=None):
    a.poly([(x - h * .08, y), (x - h * .055, y - h * .7), (x + h * .055, y - h * .7), (x + h * .08, y)], stem); p = QPainterPath(P(x - h * .42, y - h * .62)); p.cubicTo(P(x - h * .36, y - h * 1.12), P(x + h * .36, y - h * 1.12), P(x + h * .42, y - h * .62)); p.quadTo(P(x, y - h * .5), P(x - h * .42, y - h * .62)); a.path(p, cap)
    if spot:
        for dx, dy, r in ((-.18, .76, .05), (.02, .87, .06), (.2, .74, .045)): a.ell(x + h * dx, y - h * dy, h * r, h * r * .75, spot)
def mountain(a, x, y, w, h, c, shade, snow):
    L = [(x - w, y), (x - w * .55, y - h * .42), (x - w * .22, y - h * .82), (x - w * .06, y - h), (x + w * .03, y - h * .95), (x + w * .1, y - h * .98), (x + w * .3, y - h * .74), (x + w * .6, y - h * .36), (x + w, y)]; a.poly(L, c)
    a.poly([(x + w * .03, y - h * .95), (x + w * .1, y - h * .98), (x + w * .3, y - h * .74), (x + w * .6, y - h * .36), (x + w, y), (x + w * .2, y), (x + w * .28, y - h * .3), (x + w * .1, y - h * .48), (x + w * .13, y - h * .72)], shade)
    a.poly([(x - w * .36, y - h * .65), (x - w * .22, y - h * .82), (x - w * .06, y - h), (x + w * .03, y - h * .95), (x + w * .1, y - h * .98), (x + w * .36, y - h * .66), (x + w * .27, y - h * .6), (x + w * .2, y - h * .69), (x + w * .13, y - h * .5), (x + w * .04, y - h * .7), (x - w * .06, y - h * .55), (x - w * .13, y - h * .72), (x - w * .24, y - h * .57)], snow)
def flame(a, x, y, h, *cs):
    for k, c in enumerate(cs):
        s = 1 - .3 * k; H = h * s; w = h * .24 * s
        a.blob([(x, y + w * .3), (x - w, y - H * .2), (x - w * .62, y - H * .52), (x - w * .75, y - H * .78), (x - w * .05, y - H * .62), (x + w * .12, y - H), (x + w * .6, y - H * .55), (x + w, y - H * .22)], c)
def bell(a, x, y, h, c0, c1, c2, edge):
    w = h * .5; p = QPainterPath(P(x - w * .34, y - h * .84)); p.cubicTo(P(x - w * .62, y - h * .5), P(x - w * .5, y - h * .2), P(x - w, y)); p.quadTo(P(x, y + h * .07), P(x + w, y)); p.cubicTo(P(x + w * .5, y - h * .2), P(x + w * .62, y - h * .5), P(x + w * .34, y - h * .84)); p.quadTo(P(x, y - h * .98), P(x - w * .34, y - h * .84))
    a.ell(x, y + h * .07, h * .1, h * .1, c2, edge, h * .02); a.ell(x, y - h * .97, h * .085, h * .085, None, edge, h * .05); a.path(p, lin(x - w, 0, x + w, 0, c2, c0, c1, c2), edge, h * .022)
    for f, k in ((.12, .8), (.17, .74), (.72, .5)): a.line([(x - w * k, y - h * f), (x, y - h * f + h * .05 * k), (x + w * k, y - h * f)], edge, h * .012)


# ------------------------------------------------------------------ murals (opaque pictures, worn afterwards)
def rosarian():
    a = Art(1024, 2048, lin(0, 0, 0, 2048, '#1d4a41', '#123430')); rays(a, 512, 700, 1900, 18, '#2a6354'); a.ell(512, 700, 420, None, '#e9b65a'); a.ell(512, 700, 385, None, CREAM)
    a.blob([(110, 2060), (130, 1640), (215, 1330), (400, 1205), (624, 1205), (809, 1330), (894, 1640), (914, 2060)], lin(110, 0, 914, 0, '#fbf6e8', '#f4ecd8', '#cfc6b2'))      # white suit
    a.poly([(420, 1200), (512, 1560), (604, 1200), (512, 1130)], '#ddd5c2'); a.poly([(478, 1225), (546, 1225), (556, 1290), (540, 1560), (512, 1610), (484, 1560), (468, 1290)], '#b3202f')
    for s in (-1, 1): a.poly([(512 + s * 92, 1185), (512 + s * 215, 1275), (512 + s * 168, 1350), (512 + s * 205, 1395), (512, 1790)], '#fffaf0', '#b9ae98', 6); a.line([(512 + s * 262, 1560), (512 + s * 282, 1790), (512 + s * 272, 2060)], '#b9ae98', 7)
    a.line([(512, 1790), (512, 2060)], '#b9ae98', 6)
    for y in (1850, 1950): a.ell(540, y, 15, None, '#c9a14a')
    a.rect(462, 1060, 562, 1210, '#3b6d45')
    for an in (28, 152, 5, 175): leaf(a, 512, 1100, 250, an, '#3f7d4c', '#214a30')
    rose(a, 512, 800, 345); rose(a, 712, 1425, 62, seed=3)
    a.ell(512, 548, 385, 74, '#d9b056', '#7d5a22', 6); a.ell(512, 538, 372, 62, '#efcf7e')                                   # straw boater
    a.poly([(292, 538), (300, 340), (724, 340), (732, 538)], lin(292, 0, 732, 0, '#f3d88d', '#e7c069', '#c2923e')); a.ell(512, 340, 212, 34, '#f6e0a0', '#a87c34', 4); a.ell(512, 538, 220, 34, '#8f1b2a'); a.poly([(294, 450), (730, 450), (732, 538), (292, 538)], '#b3202f')
    for x in range(310, 730, 26): a.line([(x, 356), (x - 2, 444)], col('#a87c34', 110), 3)
    a.rect(0, 60, 1024, 232, '#b3202f'); a.text('CALM  CARE  COMMUNITY', 512, 146, 84, 'serif', CREAM, maxw=930); return a.arr()
def rosarian_tag(a):
    a.text('WHO DID YOU', 500, 1690, 92, 'hand', '#17181a', '#17181a', 13, rot=-7, maxw=800); a.text('USED TO BE?', 530, 1840, 104, 'hand', '#17181a', '#17181a', 14, rot=-5, maxw=840)
def loowit():
    a = Art(2048, 1024, lin(0, 0, 0, 1024, '#10262f', '#1d4a4a', '#5d8a62')); g = random.Random(5)
    for _ in range(150): a.ell(g.uniform(0, 2048), g.uniform(0, 520), g.uniform(1.5, 4.5), None, col('#f3efcf', g.randint(110, 240)))
    a.ell(1024, 400, 350, None, '#d9a955'); a.ell(1024, 400, 322, None, '#ecc877'); mountain(a, 1024, 900, 800, 640, '#3d6f70', '#295457', '#eef1e2')
    for k, (c, b, n, h) in enumerate((('#1f4b43', 850, 22, 260), ('#143731', 950, 17, 350))):
        for i in range(n): fir(a, (i + g.uniform(.2, .8)) * 2048 / n, b + 40, h * g.uniform(.7, 1.15), c, i + 50 * k)
        a.rect(0, b + 20, 2048, 1024, c)
    for x, h in ((380, 210), (455, 130), (290, 130), (1680, 220), (1600, 130), (1790, 150)): mushroom(a, x, 1010, h, rad(x, 1010 - h * .9, h * .6, '#f7c873', '#d8682f'), '#f1e7c4', '#fff4d0')
    for x, an, L in ((-20, -62, 620), (60, -38, 560), (-40, -18, 500), (170, -80, 420)):
        for m in (0, 1): a.q.save(); (a.q.translate(2048, 0), a.q.scale(-1, 1)) if m else None; fern(a, x, 1040, L, an, '#7fb069' if x < 100 else '#5c9455'); a.q.restore()
    for _ in range(70): x, y, r = g.uniform(150, 1900), g.uniform(420, 980), g.uniform(3, 9); a.ell(x, y, r * 3, None, rad(x, y, r * 3, col('#ffe9a0', 150), col('#ffe9a0', 0))); a.ell(x, y, r * .7, None, '#fff6cf')
    a.text('THE FOREST REMEMBERS', 1024, 900, 92, 'serif', '#f4efcb', '#10262f', 18, maxw=1060); return a.arr()
def tollbridge():
    a = Art(2048, 1024, lin(0, 0, 0, 700, '#14100f', '#3a1712', '#a43a17')); g = random.Random(8); a.ell(1024, 600, 900, 420, rad(1024, 600, 900, col('#ff9a2e', 235), col('#e2571a', 130), col('#e2571a', 0)))
    for k in range(34): x = k * 64; h = g.uniform(50, 190); a.rect(x, 660 - h, x + g.uniform(40, 66), 665, '#1d1110')
    a.rect(0, 660, 2048, 1024, lin(0, 660, 0, 1024, '#7a2c14', '#150f10'))
    for _ in range(90): x, y = g.gauss(1024, 480), g.uniform(690, 1000); L = g.uniform(40, 190); a.line([(x - L, y), (x + L, y)], col(g.choice(('#ffb23e', '#f0691f', '#c23d16')), g.randint(70, 190)), g.uniform(4, 10))
    for x in [180 + i * 115 for i in range(16)]: flame(a, x + g.uniform(-25, 25), 560, g.uniform(170, 390), '#d9411a', '#f58a25', '#ffd45c')
    K = '#0f0c0d'; a.rect(0, 552, 2048, 592, K)
    for x0, x1 in ((-420, 560), (560, 1488), (1488, 2468)):
        top = lambda x: 552 - 235 * math.sin(math.pi * (x - x0) / (x1 - x0)) ** .75; xs = [x0 + (x1 - x0) * i / 10 for i in range(11)]; a.line([(x, top(x)) for x in xs], K, 26)
        for i, x in enumerate(xs[1:-1], 1): a.line([(x, top(x)), (x, 560)], K, 13); a.line([(x, top(x)), (xs[i + (1 if i < 5 else -1)], 560)], K, 9)
    for x in (560, 1488): a.poly([(x - 48, 590), (x - 72, 780), (x + 72, 780), (x + 48, 590)], K); a.rect(x - 46, 250, x - 20, 560, K); a.rect(x + 20, 250, x + 46, 560, K); a.rect(x - 58, 250, x + 58, 282, K)
    for _ in range(160): a.ell(g.uniform(0, 2048), g.uniform(20, 540), g.uniform(1.5, 5), None, col('#ffc65a', g.randint(90, 230)))
    a.text('PAY THE TOLL', 1024, 888, 190, 'block', '#f58a25', '#0f0c0d', 34, space=5, maxw=1800); return a.arr()
def bells():
    a = Art(1024, 2048, lin(0, 0, 0, 2048, '#5f7fa6', '#2c4468', '#1b2a44')); rays(a, 512, 800, 1900, 22, '#48658d'); g = random.Random(4)
    for r, c in ((440, '#6f8db2'), (395, '#e9dcb8'), (372, '#34507a')): a.ell(512, 800, r, None, c)
    a.rect(90, 300, 934, 360, '#6b4527', '#2b1b10', 8); a.poly([(150, 360), (190, 360), (330, 520), (300, 540)], '#593820'); a.poly([(874, 360), (834, 360), (694, 520), (724, 540)], '#593820'); a.rect(496, 360, 528, 470, '#2b1b10')
    a.q.save(); a.q.translate(512, 440); a.q.rotate(13); a.q.translate(-512, -440); bell(a, 512, 1010, 560, '#f6d272', '#d89a33', '#84521a', '#3a2410'); a.q.restore()
    for s in (-1, 1):
        for k in range(3): r = 350 + k * 62; p = QPainterPath(); t = 0 if s > 0 else 180; p.arcMoveTo(R(512 - r, 830 - r, 2 * r, 2 * r), t - 24); p.arcTo(R(512 - r, 830 - r, 2 * r, 2 * r), t - 24, 48); a.path(p, None, '#f6e7b4', 17 - 3 * k)
    for row, (y, c, n) in enumerate(((1560, '#24385a', 9), (1650, '#17243c', 8), (1765, '#0e1728', 6))):                      # the town turning out
        for i in range(n):
            x = (i + g.uniform(.25, .75)) * 1024 / n; s = 1 + .25 * row; parts = [(x, y - 120 * s, 33 * s, x, y - 110 * s, 33 * s), (x - 34 * s, y - 40 * s, 34 * s, x + 34 * s, y - 40 * s, 34 * s), (x, y, 64 * s, x, y + 300, 72 * s)]; k = (i + row) % 3
            a.path(caps(parts), c)
            if k == 0: a.line([(x + 62 * s, y + 70 * s), (x + 74 * s, y - 205 * s)], c, 11 * s); a.line([(x + 70 * s, y - 60 * s), (x + 66 * s, y + 60 * s)], c, 19 * s)
            if k == 1: a.ell(x, y - 140 * s, 58 * s, 11 * s, c); a.rect(x - 30 * s, y - 180 * s, x + 30 * s, y - 138 * s, c)
            if k == 2:
                a.line([(x - 60 * s, y + 70 * s), (x - 66 * s, y - 190 * s)], c, 9 * s)
                for d in (-18, 0, 18): a.line([(x - 66 * s + d * s, y - 185 * s), (x - 66 * s + d * s, y - 245 * s)], c, 6 * s)
    a.rect(0, 1800, 1024, 2048, '#0e1728'); a.text('HOLD THE LINE', 512, 1915, 130, 'block', '#f0d07a', space=4, maxw=900); a.text('WHEN IT RINGS', 512, 170, 118, 'block', CREAM, '#1b2a44', 16, space=4, maxw=880); return a.arr()
def heron():
    a = Art(2048, 1024, lin(0, 0, 0, 720, '#f2a65e', '#f7cf8a', '#f9e7bd')); g = random.Random(12); a.ell(1430, 470, 210, None, '#f5f0d8'); a.ell(1430, 470, 180, None, '#ee6a45')
    for y, c, am, b in ((560, '#b9896f', 60, 3.1), (620, '#7f7f78', 46, 4.3), (670, '#4b6a6a', 34, 5.7)): a.blob([(-80, 1100)] + [(x, y - am * math.sin(x / 2048 * b * 2 + b) - am * .4 * math.sin(x / 130)) for x in range(-80, 2200, 80)] + [(2200, 1100)], c)
    a.rect(0, 700, 2048, 1024, lin(0, 700, 0, 1024, '#6fa3a4', '#1f4a57'))
    for _ in range(70): y = g.uniform(715, 1015); L = g.uniform(30, 190); x = g.gauss(1430, 160) if g.random() < .5 else g.uniform(0, 2048); a.line([(x - L, y), (x + L, y)], col('#f7cf8a' if abs(x - 1430) < 330 else '#a9ccc6', g.randint(90, 200)), g.uniform(3, 8))
    for d in range(3):                                                                                             # standing heron
        x = (700, 790)[d % 2]
        if d < 2: a.line([(x, 640), (x - 18 + 36 * d, 790), (x + 4, 985)], '#2b2a2c', 17); a.line([(x - 42, 990), (x + 4, 982), (x + 62, 992)], '#2b2a2c', 12)
    a.blob([(905, 380), (850, 300), (700, 340), (560, 470), (420, 660), (330, 800), (470, 745), (640, 700), (800, 655), (900, 540)], '#54708c', '#22303e', 9)
    for i in range(9): t = i / 8; a.blob([(830 - 250 * t, 400 + 130 * t), (720 - 250 * t, 520 + 165 * t), (560 - 215 * t, 655 + 135 * t), (650 - 250 * t, 560 + 160 * t), (770 - 250 * t, 420 + 150 * t)], '#6f8fab' if i % 2 else '#3d566f', '#22303e', 4)
    for i in range(8): a.line([(905 - i * 9, 470 + i * 13), (925 - i * 7, 560 + i * 12), (918 - i * 11, 620 + i * 9)], '#e8e2d2', 9)
    n = [(850, 420), (955, 420), (1010, 350), (965, 270), (930, 190), (985, 122)]
    a.line(n, '#22303e', 92); a.line(n, '#8ba0b3', 74); a.line([(p[0] + 12, p[1] + 8) for p in n], '#ece6d8', 24)
    for i in range(9): x, y = 985 - 4 * i, 395 - 26 * i; a.line([(x - (35 if 2 < i < 7 else 0), y), (x - (33 if 2 < i < 7 else 0), y + 14)], '#22303e', 8)
    a.blob([(925, 135), (950, 78), (1025, 70), (1085, 104), (1075, 150), (985, 168)], '#f3eee0', '#22303e', 8); a.poly([(1070, 98), (1345, 152), (1072, 148)], '#e6a13a', '#22303e', 8); a.line([(1075, 125), (1300, 148)], '#8c5a1c', 5)
    a.blob([(1062, 92), (1000, 74), (930, 90), (780, 60), (730, 78), (850, 108), (800, 122), (930, 124), (1010, 106)], '#1d2833'); a.ell(1040, 112, 15, None, '#f2c230', '#1d2833', 5); a.ell(1043, 112, 6, None, '#101014')
    for x0 in (60, 1830, 1960, 190, 300):
        for i in range(9): x = x0 + g.uniform(-60, 60); h = g.uniform(280, 560); b = g.uniform(-70, 70); a.line([(x, 1040), (x + b * .3, 1024 - h * .5), (x + b, 1024 - h)], g.choice(('#2f5a45', '#24493f', '#4c7a4c')), g.uniform(8, 15)); a.line([(x + b, 1024 - h), (x + b * 1.12, 1024 - h - 80)], '#6b3f22', 25) if i % 3 == 0 else None
    a.rect(0, 0, 2048, 26, '#1f4a57'); a.text('Willamette', 1620, 850, 120, 'script', CREAM, '#1f4a57', 20); a.text('THE CITY BIRD OF PORTLAND', 1620, 962, 38, 'serif', CREAM, space=8, maxw=640); return a.arr()
def sasquatch():
    a = Art(2048, 1024, '#26435a'); g = random.Random(21)
    for r, c in ((820, '#3d6a77'), (690, '#e8c46b'), (570, '#ec9a45'), (450, '#dd6238'), (330, '#a8343a')): a.ell(1024, 760, r, None, c)
    for i, b in enumerate((820, 900)):
        c = ('#1d4a48', '#12302f')[i]
        for k in range(15 + 3 * i):
            x = (k + g.uniform(.2, .8)) * 2048 / (15 + 3 * i)
            if abs(x - 1024) > (430, 520)[i]: fir(a, x, b, g.uniform(330, 560), c, k + 40 * i)
        a.blob([(-60, 1100), (-60, b - 10), (500, b - 25), (1024, b + 10), (1550, b - 20), (2110, b - 5), (2110, 1100)], c)
    f = '#1b1310'; X = [(1030, 330, 62, 1022, 352, 66), (1018, 420, 100, 1008, 560, 112), (1008, 560, 112, 1010, 640, 96), (1062, 350, 34, 1076, 366, 26),                       # head, trunk
        (985, 440, 60, 880, 575, 45), (880, 575, 45, 800, 700, 33), (800, 700, 33, 780, 738, 30), (1075, 440, 58, 1165, 560, 42), (1165, 560, 42, 1262, 628, 32), (1262, 628, 32, 1290, 650, 28),   # arms
        (975, 650, 80, 905, 775, 56), (905, 775, 56, 800, 880, 40), (800, 880, 34, 775, 925, 30), (1050, 650, 80, 1130, 780, 56), (1130, 780, 56, 1125, 915, 40), (1125, 928, 30, 1200, 935, 24)]
    X = [(x0, y0 - 85, r0, x1, y1 - 85, r1) for x0, y0, r0, x1, y1, r1 in X]; body = caps(X); a.path(body, f, f, 8)
    for i in range(420):                                                                                            # shaggy edge
        t = body.percentAtLength(body.length() * i / 420); q = body.pointAtPercent(t); d = g.uniform(14, 32); an = math.radians(g.uniform(60, 120)); a.poly([(q.x() - 9, q.y()), (q.x() + 9, q.y()), (q.x() + d * math.cos(an) * .5, q.y() + d * math.sin(an))], f)
    for x, y, L in [(g.uniform(930, 1090), g.uniform(315, 565), g.uniform(18, 46)) for _ in range(60)]: a.line([(x, y), (x - 5, y + L)], '#4a2f22', 5)
    a.ell(1068, 253, 8, 6, '#f0c060'); a.rect(0, 845, 2048, 1024, '#12302f')
    a.text('STILL OUT THERE', 1024, 915, 70, 'block', '#e8c46b', space=22, maxw=1500); return a.arr()
def umbrella():
    a = Art(1024, 2048, lin(0, 0, 0, 2048, '#39424d', '#66727b', '#9aa19c')); g = random.Random(31)
    for k in range(26): x = k * 42; h = g.uniform(130, 520); a.rect(x, 1560 - h, x + g.uniform(40, 70), 1580, g.choice(('#4c565f', '#434c55')))
    for _ in range(170): x, y, L = g.uniform(-50, 1074), g.uniform(-50, 1560), g.uniform(40, 120); a.line([(x, y), (x - L * .16, y + L)], col('#cfd8d8', 95), 4)
    def bomb(x, y, s):
        a.q.save(); a.q.translate(x, y); a.q.rotate(8); a.poly([(-30 * s, -118 * s), (30 * s, -118 * s), (14 * s, -58 * s), (-14 * s, -58 * s)], '#1d2127'); a.blob([(0, 92 * s), (-36 * s, 34 * s), (-32 * s, -38 * s), (0, -74 * s), (32 * s, -38 * s), (36 * s, 34 * s)], '#1d2127'); a.line([(-29 * s, -20 * s), (29 * s, -20 * s)], '#d8a735', 9 * s); a.q.restore()
    for x, y, s in ((150, 250, 1.), (400, 150, .8), (660, 300, 1.05), (900, 180, .85), (90, 620, .75), (300, 520, .9), (800, 560, .9), (960, 760, .7), (520, 430, .7), (120, 980, .65)): bomb(x, y, s)
    a.rect(0, 1570, 1024, 2048, lin(0, 1570, 0, 2048, '#6d7a7d', '#2f3a42'))
    for _ in range(50): y = g.uniform(1640, 2030); x = g.uniform(0, 1024); L = g.uniform(20, 90); a.line([(x - L, y), (x + L, y)], col('#b9c5c3', g.randint(60, 140)), 5)
    a.poly([(400, 1830), (624, 1830), (690, 2048), (330, 2048)], col('#e2ad2d', 70)); a.ell(512, 1835, 210, 26, '#27313a')
    for s in (-1, 1): a.poly([(512 + s * 22, 1660), (512 + s * 78, 1660), (512 + s * 84, 1822), (512 + s * 112, 1836), (512 + s * 18, 1836)], '#27201d')
    a.line([(590, 1290), (590, 820)], '#3b2a1e', 17); a.blob([(440, 1215), (395, 1400), (340, 1690), (512, 1722), (684, 1690), (629, 1400), (584, 1215), (512, 1180)], lin(340, 0, 684, 0, '#f3c53f', '#e2ad2d', '#a87616'), '#5c3f0c', 7)
    a.line([(512, 1230), (512, 1712)], '#a87616', 6); a.path(caps([(598, 1270, 42, 640, 1390, 36), (640, 1390, 36, 596, 1300, 30)]), '#d19c24', '#5c3f0c', 6); a.path(caps([(425, 1280, 40, 380, 1470, 32)]), '#f3c53f', '#5c3f0c', 6)
    a.blob([(512, 1020), (424, 1070), (412, 1180), (460, 1245), (564, 1245), (612, 1180), (600, 1070)], '#f0bf38', '#5c3f0c', 7)
    U = QPainterPath(P(150, 1060)); U.cubicTo(P(170, 700), P(440, 640), P(590, 640)); U.cubicTo(P(740, 640), P(1000, 720), P(1000, 1060)); pts = [(1000 - 141.7 * i, 1060) for i in range(7)]
    for p0, p1 in zip(pts, pts[1:]): U.quadTo(P((p0[0] + p1[0]) / 2, 985), P(*p1))
    a.path(U, lin(150, 0, 1000, 0, '#d8404a', '#b3202f', '#7c1422'), '#4a0b16', 8)
    for x in (292, 433, 575, 717, 858): p = QPainterPath(P(590, 640)); p.quadTo(P((x + 590) / 2 + (x - 590) * .33, 720), P(x, 1050)); a.path(p, None, '#7c1422', 6)
    a.line([(590, 640), (590, 596)], '#3b2a1e', 14); a.text('LOOKS LIKE RAIN', 512, 1948, 84, 'block', CREAM, '#27313a', 16, space=8, maxw=860); return a.arr()
def ghostsign():
    a = Art(2048, 1024, '#27483f'); a.rect(36, 36, 2012, 988, None, CREAM, 14); a.rect(66, 66, 1982, 958, None, CREAM, 5)
    a.text('Rose City', 800, 250, 215, 'script', '#e9c46a', shadow='#14261f'); a.text('ICE & COLD STORAGE', 1024, 525, 160, 'serif', CREAM, maxw=1800, shadow='#14261f')
    a.rect(120, 655, 1928, 775, '#a52a2f'); a.text('KEEPS TILL THE END OF THE WORLD', 1024, 715, 62, 'black', CREAM, maxw=1720); a.text('EST. 1921  -  BLOCK, CRUSHED & FUSION-CHILLED', 1024, 868, 52, 'serif', '#e9c46a', maxw=1700)
    x, y = 1640, 250; a.poly([(x - 130, y - 70), (x, y - 120), (x + 130, y - 70), (x + 130, y + 80), (x, y + 130), (x - 130, y + 80)], '#a9d3d8', CREAM, 8); a.poly([(x - 130, y - 70), (x, y - 20), (x + 130, y - 70), (x, y - 120)], '#d9eeee', CREAM, 6); a.line([(x, y - 20), (x, y + 130)], CREAM, 6); a.line([(x - 95, y + 10), (x - 40, y + 70)], '#eefafa', 9); return a.arr()


# ------------------------------------------------------------------ street art (see-through background)
def gasrose():
    a = Art(1024, 1024); K = '#17181a'
    for s, an in ((1, 35), (-1, 145)): leaf(a, 512, 800, 230, an - 30 * s, K, '#8d8a80')
    a.line([(512, 700), (500, 850), (520, 1000)], K, 30); rose(a, 512, 330, 265, ((214, 48, 56), (170, 22, 38), (70, 6, 18)), 4)
    a.blob([(300, 430), (330, 610), (430, 720), (594, 720), (694, 610), (724, 430), (620, 390), (512, 420), (404, 390)], K); [a.ell(512 + s * 105, 500, 70, None, '#c9c4b4', K, 12) for s in (-1, 1)]
    for s in (-1, 1): a.line([(512 + s * 135, 460), (512 + s * 80, 535)], '#f3efe2', 11); a.ell(512 + s * 150, 690, 66, None, K, '#8d8a80', 8); [a.ell(512 + s * 150 + 24 * math.cos(t), 690 + 24 * math.sin(t), 8, None, '#c9c4b4') for t in np.arange(6) * math.pi / 3]
    a.ell(512, 655, 44, None, '#8d8a80', K, 8); [a.line([(490, 640 + i * 15), (534, 640 + i * 15)], K, 6) for i in range(3)]; return a.arr()
def brahmin():
    a = Art(1024, 1024); K = '#17181a'; X = [(390, 470, 125, 640, 480, 110), (330, 560, 45, 320, 760, 24), (430, 570, 42, 440, 765, 24), (640, 560, 42, 640, 765, 24), (710, 540, 40, 735, 760, 24)]
    a.path(caps(X), K); a.line([(268, 440), (215, 560), (240, 660)], K, 16); a.ell(240, 675, 18, 30, K)
    for y0, y1, t in ((420, 270, -12), (500, 480, 14)):
        a.path(caps([(690, y0 + 10, 72, 800, y1 + 20, 46)]), K); a.q.save(); a.q.translate(820, y1); a.q.rotate(t); a.blob([(-58, -44), (30, -50), (125, 22), (116, 66), (50, 62), (-50, 46)], K); a.ell(18, -14, 11, None, '#f0ead8'); a.ell(104, 34, 6, None, '#f0ead8'); a.line([(-12, -48), (4, -105), (44, -122)], K, 16); a.line([(-42, -40), (-92, -64)], K, 22); a.q.restore()
    a.blob([(430, 585), (455, 650), (530, 655), (555, 585)], '#c65a64'); a.text('TWICE THE OPINION', 512, 880, 92, 'block', '#b3202f', maxw=880, stencil=True); return a.arr()
def paper(a, x0, y0, x1, y1, c, seed):
    g = random.Random(seed); pts = []
    for (ax, ay), (bx, by) in zip(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), ((x1, y0), (x1, y1), (x0, y1), (x0, y0))): pts += [(ax + (bx - ax) * i / 22 + g.uniform(-5, 5), ay + (by - ay) * i / 22 + g.uniform(-5, 5)) for i in range(22)]
    pts[0] = (x0 + 85, y0 + 10); pts[-1] = (x0 + 10, y0 + 70); a.poly(pts, c)
def krse():
    a = Art(1024, 1024); paper(a, 150, 40, 874, 984, '#e6b23c', 2); rays(a, 512, 420, 340, 16, '#f2cf73')
    a.poly([(480, 690), (505, 250), (519, 250), (544, 690)], '#5b2c1c'); [a.line([(512 - 6 - (y - 250) * .075, y), (512 + 6 + (y - 250) * .075, y + 40)], '#5b2c1c', 7) for y in range(280, 660, 45)]
    for s in (0, 180):
        for k in range(4): r = 70 + 58 * k; p = QPainterPath(); b = R(512 - r, 250 - r, 2 * r, 2 * r); p.arcMoveTo(b, s - 38); p.arcTo(b, s - 38, 76); a.path(p, None, '#b3202f', 19)
    a.ell(512, 250, 26, None, '#b3202f'); a.rect(190, 690, 834, 862, '#5b2c1c'); a.text('KRSE', 512, 776, 128, 'black', '#f2cf73', space=8, maxw=560); a.text('FREE RADIO. NOBODY OWNS IT.', 512, 918, 40, 'black', '#5b2c1c', maxw=620); return a.arr()
def lost():
    a = Art(1024, 1024); K = '#262324'; paper(a, 170, 30, 854, 994, '#ded6c0', 9); a.text('MISSING', 512, 140, 125, 'block', '#a52a2f', space=6, maxw=600); a.rect(292, 235, 732, 625, '#b7ae98', K, 7)
    a.path(caps([(512, 395, 78, 512, 430, 74), (440, 590, 60, 584, 590, 60)]), K); a.rect(292, 600, 732, 680, '#ded6c0'); a.line([(292, 625), (732, 625)], K, 7); a.line([(478, 425), (512, 446), (546, 425)], '#ded6c0', 10)
    a.text('MY NEIGHBOR', 512, 705, 64, 'block', K, maxw=560); a.text('Looks the same. Sounds the same.', 512, 790, 38, 'hand', K, K, 3, maxw=600); a.text('Still lives next door.', 512, 850, 38, 'hand', K, K, 3, maxw=600); a.text('IF FOUND, PLEASE TELL THEM', 512, 930, 34, 'block', K, space=8, maxw=560); return a.arr()
def throwup():
    a = Art(1024, 1024); L = []
    for ch, x, y, r in (('P', 205, 560, -8), ('D', 500, 520, 3), ('X', 800, 555, 9)): p = letters(ch, 'black', 290); b = p.boundingRect(); L.append(QTransform().translate(x, y).rotate(r).scale(1, 1.1).translate(-b.center().x(), -b.center().y()).map(p))
    for p in L: a.path(QTransform().translate(26, 30).map(p), '#101012', '#101012', 104)
    for p in L: a.path(p, '#101012', '#101012', 96); a.path(p, '#f1ecdc', '#f1ecdc', 78); a.path(p, lin(0, 330, 0, 740, '#f4a3b5', '#d93a63', '#7b2a86'), lin(0, 330, 0, 740, '#f4a3b5', '#d93a63', '#7b2a86'), 54)
    for p in L: b = p.boundingRect(); a.line([(b.left() + 4, b.center().y() - 20), (b.left() + 6, b.top() + 46), (b.left() + 50, b.top() + 4)], '#fff3f2', 15); a.ell(b.left() + 88, b.top() - 4, 9, None, '#fff3f2')
    rose(a, 655, 290, 78, seed=8); a.text('still here', 560, 862, 78, 'hand', '#101012', '#101012', 6, rot=-4); return a.arr()
def payup():
    a = Art(1024, 1024); c = '#e26a1c'
    for x in range(230, 810, 72): flame(a, x, 500, 190 + 90 * math.sin(x), c, '#f7b53a')
    a.line([(150, 510), (874, 510)], '#141315', 36); a.line([(150, 505), (270, 340), (512, 262), (754, 340), (874, 505)], '#141315', 32); [a.line([(x, 510), (x, 262 + abs(x - 512) ** 2 / 560)], '#141315', 17) for x in range(240, 800, 68)]
    a.text('PAY UP', 512, 700, 190, 'hand', c, c, 36, rot=-4, maxw=740); a.line([(170, 850), (520, 822), (866, 838)], c, 26); return a.arr()
def fernspray():
    a = Art(1024, 1024); G = '#3f7a44'; a.line([(110, 760), (330, 470), (430, 330), (512, 372), (590, 318), (720, 500), (914, 760)], '#dfe6cf', 30)
    for an, L in ((-90, 560), (-128, 450), (-52, 450), (-158, 340), (-22, 340)): fern(a, 512, 820, L, an, G, 0 if an == -90 else (-22 if an < -90 else 22))
    a.text('it remembers you', 512, 930, 78, 'hand', '#dfe6cf', '#dfe6cf', 5, maxw=800); return a.arr()
def shelter():
    a = Art(1024, 1024); c = '#f0d07a'; a.rect(120, 130, 904, 894, '#2c4a78'); a.rect(150, 160, 874, 864, None, c, 12); bell(a, 400, 520, 300, c, c, c, '#2c4a78')
    a.poly([(590, 340), (720, 340), (720, 270), (842, 395), (720, 520), (720, 450), (590, 450)], c); a.text('BELL RINGS?', 512, 655, 88, 'block', CREAM, maxw=640); a.text('GET INSIDE', 512, 775, 100, 'block', c, maxw=640); return a.arr()
def ghouls():
    a = Art(1024, 1024); c, K = '#86a552', '#17181a'
    a.blob([(512, 130), (350, 180), (300, 330), (330, 470), (400, 560), (430, 650), (512, 680), (594, 650), (624, 560), (694, 470), (724, 330), (674, 180)], c, K, 20)
    for s in (-1, 1): a.ell(512 + s * 95, 375, 62, 54, K); a.ell(512 + s * 95, 375, 17, None, '#f4efcb'); a.line([(512 + s * 170, 300), (512 + s * 60, 285)], K, 18)
    a.poly([(512, 430), (482, 505), (505, 492), (519, 492), (542, 505)], K); a.line([(410, 565), (460, 600), (512, 608), (564, 600), (614, 565)], K, 20); [a.line([(x, 585), (x, 625)], K, 9) for x in (455, 493, 531, 569)]
    for p in ([(380, 210), (410, 260), (395, 300)], [(640, 200), (610, 235), (640, 268)], [(650, 455), (620, 480), (636, 520)], [(470, 165), (490, 215)]): a.line(p, '#536b32', 13)
    a.text('GHOULS LIVE HERE', 512, 790, 90, 'block', K, maxw=820, space=4); a.text('knock first', 512, 905, 78, 'hand', '#b3202f', '#b3202f', 6); return a.arr()
def beaver():
    a = Art(1024, 1024); K = '#17181a'; B = '#7a4a28'
    a.blob([(640, 700), (760, 560), (900, 520), (960, 610), (900, 740), (740, 800)], K); [a.line([(740 + i * 36, 640 - i * 12), (790 + i * 36, 735 - i * 12)], '#8d8a80', 6) for i in range(5)]; [a.line([(745, 745 - i * 38), (915 + i * 8, 690 - i * 45)], '#8d8a80', 6) for i in range(4)]
    a.blob([(512, 400), (330, 520), (290, 720), (380, 850), (640, 850), (730, 720), (690, 520)], B, K, 18); a.blob([(512, 560), (410, 640), (410, 790), (512, 835), (614, 790), (614, 640)], '#c99a62')
    a.ell(512, 385, 190, 168, B, K, 18); a.blob([(512, 400), (425, 440), (430, 505), (512, 530), (594, 505), (599, 440)], '#c99a62'); a.ell(512, 408, 42, 28, K); a.rect(478, 490, 510, 566, '#f5efdc', K, 7); a.rect(514, 490, 546, 566, '#f5efdc', K, 7)
    [a.ell(512 + s * 78, 352, 21, 24, K) for s in (-1, 1)]; [a.ell(512 + s * 78 + 6, 344, 7, None, '#f5efdc') for s in (-1, 1)]
    a.blob([(312, 300), (340, 160), (512, 88), (684, 160), (712, 300), (512, 268)], '#5d6b4c', K, 18); a.rect(496, 92, 528, 268, '#49553b'); a.ell(512, 200, 40, None, '#e0b33c', K, 8); a.line([(285, 306), (512, 272), (739, 306)], K, 24)
    for s in (-1, 1): a.path(caps([(512 + s * 170, 600, 38, 512 + s * 95, 712, 32)]), B, K, 14)
    a.line([(250, 740), (760, 690)], '#9b7446', 48); a.line([(250, 740), (760, 690)], '#c9a26a', 22); a.text('DAM RIGHT', 512, 935, 96, 'block', '#b3202f', maxw=640, stencil=True); return a.arr()
def damp():
    a = Art(1024, 1024); a.text('NOT DEAD', 512, 360, 190, 'hand', '#e9e6da', '#e9e6da', 24, rot=-3, maxw=820); a.text('JUST DAMP', 512, 610, 170, 'hand', '#5fa3b8', '#5fa3b8', 22, rot=-3, maxw=820); g = random.Random(3)
    for i in range(9): x, y = 150 + i * 92, 770 + g.uniform(-15, 60); a.blob([(x, y - 48), (x - 20, y + 8), (x, y + 28), (x + 20, y + 8)], '#5fa3b8')
    return a.arr()
def poem():
    a = Art(1024, 1024); c = '#c32b3c'
    for i, t in enumerate(('roses are red', 'the river glows', 'who pulled the trigger', 'nobody knows')): a.text(t, 500, 190 + i * 165, 96, 'hand', c, c, 6, rot=-2 + i % 2, maxw=850)
    rose(a, 800, 880, 85, seed=6); leaf(a, 730, 915, 130, 165, '#3f7a44', '#24492c'); return a.arr()


# ------------------------------------------------------------------ wear
def noise(g, h, w, s):
    n = g.normal(0, 1, (h // s + 3, w // s + 3)); z = zoom(n, s, order=3)[:h, :w]; return (z - z.mean()) / z.std()
def wear(a, seed, loss, fade, courses=32, spray=False, tag=None):
    """Roller mottling, sun fade, rain grime and flaked paint. Flakes are see-through, so the real wall shows."""
    g = np.random.default_rng(seed); h, w = a.shape[:2]; c, al = a[..., :3].copy(), a[..., 3].copy()
    if spray: al = np.maximum(gaussian_filter(al, 1.6), .55 * gaussian_filter(al, 12) * (g.random((h, w)) < .5 * gaussian_filter(al, 12) + .02)); solid = gaussian_filter(a[..., :3] * a[..., 3:], (9, 9, 0)) / (gaussian_filter(a[..., 3:], (9, 9, 0)) + 1e-4); c = np.where(a[..., 3:] > .5, c, solid)
    big, mid, fine = noise(g, h, w, 128), noise(g, h, w, 32), noise(g, h, w, 6); y = np.linspace(0, 1, h)[:, None]; bh = courses; bw = courses * 3
    rows = np.arange(h) // bh; my = (np.arange(h) % bh < 3)[:, None]; mx = ((np.arange(w)[None, :] + (rows[:, None] % 2) * bw // 2) % bw) < 3; mortar = gaussian_filter((my | mx).astype(np.float32), .8)
    tone = 1 + .05 * big + .035 * mid + .025 * fine - .16 * mortar; c = c * tone[..., None]; grey = c.mean(2, keepdims=True); c = c * (1 - fade) + (grey * .45 + np.array([.72, .68, .60]) * .55) * fade
    k = g.random((1, w)) ** 9; rain = gaussian_filter(np.repeat(k, h, 0) * 1., (0, 2.5)); rain = rain / rain.max() * np.clip(1.05 - y * g.uniform(.9, 1.3), 0, 1); c = c * (1 - .30 * np.clip(rain + .35 * (y > .86) * (y - .86) / .14 * (1 + .5 * mid), 0, 1))[..., None]
    e = np.minimum(np.minimum(np.arange(w)[None], np.arange(w)[None, ::-1]), np.minimum(np.arange(h)[:, None], np.arange(h)[::-1, None])) / 46.
    f = .75 * mid + .8 * fine * .7 + .55 * big + .7 * mortar + .45 * y ** 3; cut = np.quantile(f, 1 - loss); m = gaussian_filter(f, .8)
    keep = np.clip((cut - m) * 5 + .5, 0, 1); rim = np.clip(1 - np.abs(cut - m - .12) * 7, 0, 1)[..., None] * (0 if spray else .5); c = c * (1 - rim) + np.array([.80, .76, .68]) * rim
    if tag: t = Art(w, h); tag(t); t = t.arr(); ta = np.clip(gaussian_filter(t[..., 3], 1.8), 0, 1); c = c * (1 - ta[..., None] * .93) + t[..., :3] * ta[..., None] * .93; keep = np.maximum(keep, ta * .85)
    if not spray: keep = keep * np.clip((e - .5 * (fine * .25 + mid * .35 + .7)) * 3, 0, 1)
    else: keep = keep * np.clip(e * 2, 0, 1)
    return np.dstack([np.clip(c, 0, 1), np.clip(al * keep, 0, 1) * .97])


SET = dict(Mural04_Rosarian=(rosarian, dict(loss=.07, fade=.10, tag=rosarian_tag)), Mural05_Loowit=(loowit, dict(loss=.05, fade=.05)), Mural06_TollBridge=(tollbridge, dict(loss=.06, fade=.04)), Mural07_Bell=(bells, dict(loss=.06, fade=.08)),
    Mural08_Heron=(heron, dict(loss=.11, fade=.17)), Mural09_Sasquatch=(sasquatch, dict(loss=.07, fade=.10)), Mural10_Umbrella=(umbrella, dict(loss=.045, fade=.06)), Mural11_GhostSign=(ghostsign, dict(loss=.20, fade=.30)),
    Street01_GasRose=(gasrose, dict(loss=.05, fade=.03, spray=True)), Street02_Brahmin=(brahmin, dict(loss=.03, fade=.04, spray=True)), Street03_KRSE=(krse, dict(loss=.07, fade=.12)), Street04_Missing=(lost, dict(loss=.08, fade=.10)), Street05_PDX=(throwup, dict(loss=.05, fade=.03, spray=True)),
    Street06_PayUp=(payup, dict(loss=.05, fade=.03, spray=True)), Street07_Fern=(fernspray, dict(loss=.025, fade=.04, spray=True)), Street08_Shelter=(shelter, dict(loss=.08, fade=.07, spray=True)), Street09_Ghouls=(ghouls, dict(loss=.03, fade=.04, spray=True)), Street10_Beaver=(beaver, dict(loss=.05, fade=.04, spray=True)),
    Street11_Damp=(damp, dict(loss=.03, fade=.03, spray=True)), Street12_Poem=(poem, dict(loss=.018, fade=.03, spray=True)))
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i, (n, (f, kw)) in enumerate(SET.items()):
        if len(sys.argv) > 2 and not any(k in n for k in sys.argv[2:]): continue
        r = (wear(f(), 100 + i, **kw) * 255 + .5).astype(np.uint8); h, w = r.shape[:2]; QImage(np.ascontiguousarray(r).tobytes(), w, h, w * 4, QImage.Format.Format_RGBA8888).save(os.path.join(out, n + '.png')); print('painted', n, w, h, flush=True)
