"""Rose City murals, round 2 (v0.2.1): six new 2048x1024 wall murals plus a 2048x2048 street-art decal atlas.
New file. murals.py and its three murals are untouched.

Pre-war (painted 2070s, faded and flaking):
  4 VAULT-TEC 'A Brighter Tomorrow, Underground' - Vault 503, Washington Park
  5 'RIDE THE ATOMIC MAX' - streamliner light rail, roses
  6 'OREGON TIMBER - Atomic Lumber Co.' - giant axe, firs, atom-powered saw mill
Post-war (painted over ruins, spray and brush):
  7 Rose Accord 'CALM IS KINDNESS' rose, defaced by the Co-op: KINDNESS struck out, 'NOT CONSENT' sprayed in
  8 Stumptown Free Co-op 'STAY WEIRD - TELL THE TRUTH' patchwork crowd with KRSE 101.9 mast
  9 Children of the Loowit 'THE MOUNTAIN IS LISTENING' - ash-grey Hood with an eye, fungal roots
Street art atlas (RGBA, 4x4 cells of 512): tags, stencils, wheatpaste posters, pre- and post-war.

Usage: python murals2.py OUTDIR   (PIL + numpy only)
Fonts: DejaVu Sans/Serif Bold, Liberation Sans Narrow Bold (optional) and Yellowtail (in this folder). Set RC_FONTS to a folder holding them on Windows.
"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/murals2'
os.makedirs(OUT, exist_ok=True)
W, H = 2048, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
_DIRS = [os.environ.get('RC_FONTS', ''), HERE, os.path.join(HERE, 'fonts'), '/usr/share/fonts/truetype/dejavu', '/usr/share/fonts/truetype/liberation', 'C:/Windows/Fonts']

def _find(name):
    for d in _DIRS:
        if d and os.path.exists(os.path.join(d, name)): return os.path.join(d, name)
    raise FileNotFoundError(name)
FB = _find('DejaVuSans-Bold.ttf')
FS = _find('DejaVuSerif-Bold.ttf')
try:
    FC = _find('LiberationSansNarrow-Bold.ttf')
except FileNotFoundError:
    FC = FB
FSCRIPT = _find('Yellowtail-Regular.ttf')
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def ftext(d, xy, text, fnt, size, fill, maxw, **kw):
    """Draw text, shrinking the size until it fits maxw pixels."""
    while size > 10 and d.textlength(text, font=font(fnt, size)) > maxw: size -= 2
    d.text(xy, text, font=font(fnt, size), fill=fill, anchor=kw.pop('anchor', 'mm'), **kw)
    return size

def grad(d, box, c0, c1, steps=64):
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))
        d.rectangle([x0, y0 + (y1 - y0) * i / steps, x1, y0 + (y1 - y0) * (i + 1) / steps + 1], fill=c)

def lowfreq(rng, h, w, cell, blur):
    n = rng.normal(0, 1, (max(2, h // cell), max(2, w // cell)))
    return np.asarray(Image.fromarray(((n * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((w, h), Image.BICUBIC)
                      .filter(ImageFilter.GaussianBlur(blur))).astype(np.int16)

def wall(img, seed, flake=0.15, substrate='brick', fade=0.0):
    """Paint on brick or concrete: mortar lines, flaking, fading, drips, grime top and bottom."""
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB')).astype(np.int16)
    if fade:
        a = (a * (1 - fade) + np.array([205, 195, 175]) * fade).astype(np.int16)
    lines = np.zeros((H, W), np.int16)
    if substrate == 'brick':
        bh, bw = 32, 96
        for r in range(H // bh + 1):
            y = r * bh; lines[y:y + 3, :] = -40
            off = (bw // 2) * (r % 2)
            for x in range(-off, W, bw): lines[y:y + bh, max(0, x):max(0, x) + 3] = -40
        base = np.array([110, 50, 35], np.int16)
    else:
        for y in range(0, H, 170): lines[y:y + 2, :] = -25         # board-form lift lines
        for x in range(0, W, 512): lines[:, x:x + 3] = -30          # panel joints
        base = np.array([120, 116, 108], np.int16)
    n = lowfreq(rng, H, W, 64, 10)
    mid = lowfreq(rng, H, W, 16, 2)
    fine = lowfreq(rng, H, W, 4, 0)
    yy = np.linspace(0, 1, H)[:, None]
    field = n * 1.0 + (mid - 128) * 0.35 + (fine - 128) * 0.12 + (yy ** 3) * 70 + (np.abs(np.linspace(-1, 1, W))[None, :] ** 6) * 50
    mask = field > np.percentile(field, 100 - flake * 100)
    a = np.where(mask[..., None], base + lines[..., None] // 2, a + lines[..., None] // 3)
    a = a - (((1 - yy) ** 6 + yy ** 5) * 45)[..., None].astype(np.int16)
    blot = lowfreq(rng, H, W, 128, 20)
    a = a - ((blot > 150) * (blot - 150) * 0.6)[..., None].astype(np.int16)
    a = a + rng.normal(0, 7, (H, W, 1)).astype(np.int16)
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
    ov = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(ov)
    for _ in range(16):   # rust and soot run-off from the top edge
        x = int(rng.integers(0, W)); L = int(rng.integers(80, 420)); w_ = int(rng.integers(6, 22))
        d.rectangle([x, 0, x + w_, L], fill=(60, 40, 28, int(rng.integers(40, 90))))
    out.alpha_composite(ov.filter(ImageFilter.GaussianBlur(5)))
    return out.convert('RGB')

def spray_layer():
    return Image.new('RGBA', (W, H))

def composite_spray(img, sp, blur=2.0):
    """Overspray: blurred halo under a crisp core, with a few drips."""
    halo = sp.filter(ImageFilter.GaussianBlur(blur * 4))
    ha = np.asarray(halo).copy(); ha[..., 3] = (ha[..., 3] * 0.45).astype(np.uint8)
    img = img.convert('RGBA'); img.alpha_composite(Image.fromarray(ha)); img.alpha_composite(sp.filter(ImageFilter.GaussianBlur(blur * 0.5)))
    return img

def drips(s, x0, x1, y, col, n, rng):
    for _ in range(n):
        x = rng.randint(int(x0), int(x1)); L = rng.randint(20, 110)
        s.line([(x, y), (x, y + L)], fill=col, width=rng.randint(3, 6))
        s.ellipse([x - 4, y + L - 3, x + 4, y + L + 5], fill=col)

def gear(d, cx, cy, r, teeth, fill, hole=None):
    pts = []
    for k in range(teeth * 2):
        a = math.pi * k / teeth
        rr = r if k % 2 == 0 else r * 0.86
        for j in (-0.5, 0.5):
            aa = a + j * math.pi / teeth * 0.9
            pts.append((cx + rr * math.cos(aa), cy + rr * math.sin(aa)))
    d.polygon(pts, fill=fill)
    if hole is not None: d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62], fill=hole)

def rose(d, cx, cy, s, c0=(190, 30, 50), c1=(120, 15, 30)):
    for k, f in enumerate((1.0, 0.77, 0.53, 0.3)):
        c = c0 if k % 2 == 0 else c1
        for j in range(5):
            a = math.radians(j * 72 + k * 36)
            x, y = cx + s * f * 0.4 * math.cos(a), cy + s * f * 0.4 * math.sin(a)
            d.ellipse([x - s * f * 0.55, y - s * f * 0.55, x + s * f * 0.55, y + s * f * 0.55], fill=c)

def mountain(d, x0, x1, base, peak, col, snow=(245, 245, 250), snowline=0.28):
    cx = (x0 + x1) / 2
    d.polygon([(x0, base), (cx - 40, peak + 20), (cx, peak - 10), (cx + 30, peak + 15), (x1, base)], fill=col)
    sy = peak + (base - peak) * snowline
    sxl = cx - 40 - (cx - 40 - x0) * snowline; sxr = cx + 30 + (x1 - cx - 30) * snowline
    d.polygon([(cx - 40, peak + 20), (cx, peak - 10), (cx + 30, peak + 15), (sxr, sy), (sxr - 50, sy + 30), (cx + 10, sy - 10),
               (cx - 50, sy + 35), (sxl, sy)], fill=snow)

def fir(d, x, base, h, col):
    w = h * 0.32
    for k in range(4):
        y0 = base - h * k / 4.2; y1 = base - h * (k + 1.6) / 4.2
        d.polygon([(x - w * (1 - k / 5), y0), (x, y1), (x + w * (1 - k / 5), y0)], fill=col)
    d.rectangle([x - h * 0.03, base, x + h * 0.03, base + h * 0.08], fill=(70, 45, 30))

def atom(img, cx, cy, r, col, width=12, nucleus=(250, 90, 40)):
    for ang in (0, 60, 120):
        e = Image.new('L', (r * 2 + 40, r * 2 + 40)); ed = ImageDraw.Draw(e)
        ed.ellipse([20, r + 20 - r * 0.25, r * 2 + 20, r + 20 + r * 0.25], outline=255, width=width)
        e = e.rotate(ang)
        img.paste(col, (int(cx - r - 20), int(cy - r - 20)), e)
    ImageDraw.Draw(img).ellipse([cx - r * 0.13, cy - r * 0.13, cx + r * 0.13, cy + r * 0.13], fill=nucleus)

def stars(d, cx, cy, r, col):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + math.pi * k / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def sunburst(d, cx, cy, r0, r1, n, col, width=10):
    for k in range(n):
        a = 2 * math.pi * k / n
        d.line([cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)], fill=col, width=width)

def person(d, x, base, h, col, arm=None):
    """Simple poster-style figure. arm: None, 'up', 'wave'."""
    hr = h * 0.11
    d.ellipse([x - hr, base - h, x + hr, base - h + 2 * hr], fill=col)
    d.polygon([(x - h * 0.16, base - h * 0.74), (x + h * 0.16, base - h * 0.74), (x + h * 0.12, base - h * 0.32), (x - h * 0.12, base - h * 0.32)], fill=col)
    d.polygon([(x - h * 0.12, base - h * 0.32), (x + h * 0.12, base - h * 0.32), (x + h * 0.1, base), (x - h * 0.1, base)], fill=col)
    if arm == 'up':
        d.line([(x + h * 0.14, base - h * 0.7), (x + h * 0.22, base - h * 1.05)], fill=col, width=int(h * 0.07))
        d.ellipse([x + h * 0.18, base - h * 1.12, x + h * 0.27, base - h * 1.02], fill=col)
    elif arm == 'wave':
        d.line([(x - h * 0.14, base - h * 0.7), (x - h * 0.3, base - h * 0.95)], fill=col, width=int(h * 0.07))

# ------------------------------------------------------------------ pre-war
def mural4():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, H), (35, 70, 130), (20, 45, 95))
    sunburst(d, 600, 560, 330, 1400, 36, (45, 90, 160), 34)
    gear(d, 600, 560, 330, 20, (235, 190, 50), hole=(55, 60, 70))
    d.ellipse([370, 330, 830, 790], outline=(160, 130, 40), width=14)
    d.text((600, 560), '503', font=font(FB, 210), fill=(235, 190, 50), anchor='mm')
    # family stepping through, silhouettes in cream
    for x, h, arm in ((1060, 360, 'wave'), (1190, 400, None), (1290, 250, 'up'), (1380, 200, None)):
        person(d, x, 880, h, (245, 235, 205), arm)
    d.rectangle([0, 880, W, H], fill=(25, 35, 60))
    d.rectangle([980, 90, 1990, 300], fill=(245, 235, 205)); d.rectangle([980, 90, 1990, 300], outline=(235, 190, 50), width=10)
    d.text((1485, 160), 'VAULT-TEC', font=font(FB, 110), fill=(35, 70, 130), anchor='mm')
    ftext(d, (1485, 255), 'A BRIGHTER TOMORROW, UNDERGROUND', FB, 46, (170, 30, 40), 940)
    ftext(d, (1460, 960), 'VAULT 503  -  WASHINGTON PARK  -  RESERVE YOUR PLACE TODAY', FC, 40, (245, 235, 205), 1100)
    img = wall(img, 41, 0.12, 'brick', fade=0.12)
    # post-war: someone scratched 'LIARS' over the slogan in white, small, later
    sp = spray_layer(); s = ImageDraw.Draw(sp)
    s.text((1760, 380), 'THEY KNEW', font=font(FB, 70), fill=(235, 235, 235, 235), anchor='mm')
    drips(s, 1600, 1920, 405, (235, 235, 235, 220), 6, random.Random(41))
    return composite_spray(img, sp).convert('RGB')

def mural5():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, 640), (255, 200, 120), (255, 120, 90))
    mountain(d, 1300, 1900, 640, 300, (120, 100, 150))
    d.ellipse([200, 140, 520, 460], fill=(255, 235, 170))
    for k in range(7):                                                          # speed lines
        y = 520 + k * 22
        d.line([(0, y), (900 - k * 40, y)], fill=(255, 235, 200), width=8)
    # streamliner MAX car, nose right
    body = [(240, 760), (1320, 760), (1560, 700), (1690, 640), (1690, 600), (1500, 560), (300, 560), (240, 600)]
    d.polygon(body, fill=(240, 235, 225))
    d.polygon([(240, 700), (1500, 700), (1680, 650), (1690, 690), (1560, 760), (240, 760)], fill=(200, 40, 50))
    for k in range(7):
        x = 360 + k * 150
        d.rounded_rectangle([x, 590, x + 110, 660], 18, fill=(60, 90, 120))
    d.polygon([(1500, 580), (1640, 610), (1600, 650), (1480, 650)], fill=(60, 90, 120))
    d.line([(240, 680), (1690, 640)], fill=(235, 190, 50), width=10)
    atom(img, 1360, 700, 70, (235, 190, 50), 6, nucleus=(240, 235, 225))
    d.rectangle([0, 760, W, 800], fill=(60, 55, 60))                            # rail bed
    d.line([(400, 560), (400, 470), (1400, 470), (1400, 560)], fill=(50, 50, 55), width=8)  # pantograph wire
    d.line([(0, 470), (W, 470)], fill=(50, 50, 55), width=5)
    grad(d, (0, 800, W, H), (70, 120, 80), (40, 80, 55))
    for x, s in ((150, 70), (330, 55), (1800, 80), (1950, 60), (1100, 50)):
        rose(d, x, 900, s)
    d.text((1030, 110), 'Ride the', font=font(FSCRIPT, 120), fill=(170, 25, 45), anchor='mm')
    d.text((1030, 230), 'ATOMIC MAX', font=font(FB, 150), fill=(40, 60, 110), anchor='mm')
    ftext(d, (1030, 330), "PORTLAND'S RAIL OF TOMORROW  -  EVERY 7 MINUTES", FC, 44, (80, 30, 40), 1250)
    d.text((1700, 990), 'TRI-COUNTY ATOMIC TRANSIT 2071', font=font(FB, 30), fill=(245, 235, 205), anchor='mm')
    return wall(img, 51, 0.14, 'concrete', fade=0.15)

def mural6():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, H), (240, 225, 180), (225, 175, 110))
    sunburst(d, 1024, 1100, 200, 1500, 28, (230, 195, 140), 40)
    for k in range(26):
        x = 40 + k * 80 + random.randint(-15, 15); h = random.randint(260, 460)
        fir(d, x, 1000, h, (40 + k % 3 * 10, 85, 55))
    # giant crossed axe and saw blade
    d.line([(560, 940), (1100, 260)], fill=(120, 75, 40), width=46)
    d.polygon([(1040, 230), (1210, 170), (1250, 330), (1110, 360)], fill=(150, 155, 165))
    d.polygon([(1200, 170), (1250, 330), (1265, 320), (1215, 165)], fill=(230, 230, 235))
    gear(d, 1450, 640, 230, 32, (170, 175, 185), hole=(225, 175, 110))
    atom(img, 1450, 640, 120, (40, 70, 120), 10, nucleus=(200, 40, 40))
    d.rectangle([60, 50, 1990, 210], fill=(130, 40, 30))
    d.text((1024, 130), 'OREGON TIMBER', font=font(FS, 120), fill=(245, 230, 190), anchor='mm')
    d.rectangle([380, 230, 1660, 310], fill=(245, 230, 190))
    ftext(d, (1020, 270), 'ATOMIC LUMBER CO.  -  BUILDING THE AMERICAN CENTURY', FC, 46, (130, 40, 30), 1240)
    d.rectangle([90, 955, 640, 1015], fill=(130, 40, 30)); d.text((365, 985), 'NOW HIRING AT LINNTON MILL', font=font(FB, 34), fill=(245, 230, 190), anchor='mm')
    return wall(img, 61, 0.2, 'brick', fade=0.2)

# ------------------------------------------------------------------ post-war
def mural7():
    # Rose Accord mural on a concrete wall, neat and recent; Co-op defacement on top
    img = Image.new('RGB', (W, H), (238, 226, 214)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, H), (246, 230, 222), (225, 205, 200))
    d.ellipse([700, 140, 1348, 788], fill=(250, 238, 232))
    rose(d, 1024, 470, 380, (205, 60, 90), (150, 30, 60))
    for side in (-1, 1):                                                         # leaves and stem
        d.polygon([(1024, 700), (1024 + side * 260, 760), (1024 + side * 120, 640)], fill=(80, 130, 80))
    d.line([(1024, 680), (1024, 900)], fill=(70, 110, 70), width=24)
    d.text((1024, 90), 'CALM IS KINDNESS', font=font(FS, 110), fill=(120, 40, 70), anchor='mm')
    d.text((1024, 950), 'THE ROSE ACCORD  -  SAFE  -  FED  -  AT PEACE', font=font(FB, 50), fill=(120, 40, 70), anchor='mm')
    img = wall(img, 71, 0.04, 'concrete')
    sp = spray_layer(); s = ImageDraw.Draw(sp); rr = random.Random(7)
    _cw = d.textlength('CALM IS KINDNESS', font=font(FS, 110)); _cl = d.textlength('CALM', font=font(FS, 110))
    _kl = d.textlength('KINDNESS', font=font(FS, 110))
    s.line([(1024 + _cw / 2 - _kl - 20, 84), (1024 + _cw / 2 + 20, 100)], fill=(25, 25, 25, 255), width=38)   # strike through KINDNESS
    s.text((1520, 250), 'NOT', font=font(FB, 150), fill=(40, 170, 90, 255), anchor='mm')
    s.text((1560, 400), 'CONSENT', font=font(FB, 170), fill=(40, 170, 90, 255), anchor='mm')
    s.line([(1290, 150), (1400, 190)], fill=(40, 170, 90, 255), width=14)                                   # caret from the strike
    drips(s, 1250, 1850, 470, (40, 170, 90, 230), 12, rr)
    s.text((430, 520), 'ASK THEM', font=font(FB, 80), fill=(25, 25, 25, 240), anchor='mm')
    s.text((430, 610), 'WHAT THEY CHOSE', font=font(FB, 56), fill=(25, 25, 25, 240), anchor='mm')
    s.text((1840, 900), 'KRSE 101.9', font=font(FB, 54), fill=(40, 170, 90, 240), anchor='mm')
    img = composite_spray(img, sp, 2.2)
    # half-hearted cleanup: a pale scrub patch over part of CONSENT
    pat = Image.new('RGBA', (W, H)); pd = ImageDraw.Draw(pat)
    pd.rounded_rectangle([1650, 330, 1900, 470], 30, fill=(236, 224, 214, 150))
    img.alpha_composite(pat.filter(ImageFilter.GaussianBlur(12)))
    return img.convert('RGB')

def mural8():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img); rr = random.Random(8)
    cols = [(230, 90, 60), (240, 190, 60), (70, 160, 110), (60, 120, 190), (170, 80, 160), (235, 235, 220)]
    for y in range(0, H, 128):                                                  # patchwork of salvaged paint
        x = 0
        while x < W:
            w_ = rr.randint(140, 320); d.rectangle([x, y, x + w_, y + 128], fill=rr.choice(cols)); x += w_
    d.rectangle([0, 0, W, H], outline=None)
    over = Image.new('RGBA', (W, H), (20, 20, 25, 110)); img = img.convert('RGBA'); img.alpha_composite(over); d = ImageDraw.Draw(img)
    # KRSE mast with radio waves
    d.line([(1700, 900), (1760, 160)], fill=(30, 30, 30), width=18); d.line([(1820, 900), (1760, 160)], fill=(30, 30, 30), width=18)
    for y in range(260, 900, 90): d.line([(1760 - (y - 160) * 0.08, y), (1760 + (y - 160) * 0.08, y)], fill=(30, 30, 30), width=8)
    for k in range(4):
        r = 80 + k * 70
        d.arc([1760 - r, 160 - r, 1760 + r, 160 + r], 200, 340, fill=(250, 240, 200), width=14)
    d.ellipse([1742, 142, 1778, 178], fill=(240, 60, 50))
    # crowd, arms up, many colours
    for k in range(16):
        x = 90 + k * 95 + rr.randint(-20, 20); h = rr.randint(300, 420)
        person(d, x, 1024, h, rr.choice([(250, 240, 220), (30, 30, 35), (240, 190, 60), (230, 90, 60)]), rr.choice(['up', 'up', None, 'wave']))
    d.text((800, 150), 'STAY WEIRD', font=font(FB, 190), fill=(250, 240, 220), anchor='mm', stroke_width=10, stroke_fill=(30, 30, 35))
    d.text((800, 330), 'TELL THE TRUTH', font=font(FB, 120), fill=(240, 190, 60), anchor='mm', stroke_width=8, stroke_fill=(30, 30, 35))
    ftext(d, (800, 450), 'STUMPTOWN FREE CO-OP  -  MEETINGS NIGHTLY  -  EVERYONE GETS A VOICE', FC, 38, (250, 240, 220), 1440, stroke_width=4, stroke_fill=(30, 30, 35))
    img = wall(img.convert('RGB'), 81, 0.06, 'brick')
    sp = spray_layer(); s = ImageDraw.Draw(sp)
    s.text((1840, 960), 'motion carried', font=font(FSCRIPT, 60), fill=(250, 250, 250, 230), anchor='mm')
    return composite_spray(img, sp, 1.6).convert('RGB')

def mural9():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img); rr = random.Random(9)
    grad(d, (0, 0, W, H), (70, 70, 72), (40, 38, 36))
    # ash flakes
    for _ in range(700):
        x, y = rr.randint(0, W), rr.randint(0, 700); r = rr.randint(2, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(150, 148, 140))
    ridge = [(300, 760), (520, 610), (640, 560), (760, 430), (850, 330), (930, 230), (990, 170), (1030, 150), (1070, 185),
             (1120, 215), (1190, 300), (1260, 360), (1340, 470), (1420, 520), (1560, 600), (1760, 760)]
    d.polygon(ridge, fill=(95, 92, 90))
    snow = [(850, 330), (930, 230), (990, 170), (1030, 150), (1070, 185), (1120, 215), (1190, 300), (1150, 330), (1110, 290),
            (1080, 345), (1040, 300), (1000, 360), (960, 310), (910, 370)]
    d.polygon(snow, fill=(205, 200, 190))
    for x0, x1 in ((700, 820), (1240, 1380)):   # gullies
        d.line([(x0 + 60, 470), (x0, 760)], fill=(75, 72, 70), width=8); d.line([(x1 - 40, 470), (x1, 760)], fill=(75, 72, 70), width=8)
    # the eye on the mountain's face
    d.ellipse([870, 380, 1180, 520], fill=(225, 215, 180))
    d.ellipse([965, 390, 1085, 510], fill=(200, 90, 40))
    d.ellipse([1000, 425, 1050, 475], fill=(20, 18, 16))
    for k in range(9):                                                          # lashes as cracks
        a = math.pi + math.pi * k / 8
        d.line([1025 + 160 * math.cos(a), 450 + 80 * math.sin(a), 1025 + 210 * math.cos(a), 450 + 120 * math.sin(a)], fill=(225, 215, 180), width=6)
    # fungal roots spreading under the ground line
    d.rectangle([0, 760, W, H], fill=(35, 30, 28))
    def root(x, y, a, L, w, depth):
        if depth == 0 or L < 12: return
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        d.line([(x, y), (x2, y2)], fill=(215, 205, 175), width=max(2, int(w)))
        for da in (-0.5, 0.45):
            root(x2, y2, a + da + rr.uniform(-0.25, 0.25), L * rr.uniform(0.62, 0.8), w * 0.7, depth - 1)
    for x in range(560, 1500, 120):
        root(x, 760, math.pi / 2 + rr.uniform(-0.6, 0.6), 90, 12, 6)
    for x, sc in ((170, 1.0), (300, 0.7), (1780, 1.15), (1930, 0.8), (1860, 0.55)):   # pale mushrooms, clustered
        mh = 150 * sc; cw = 95 * sc
        d.polygon([(x - 10 * sc, 760), (x - 6 * sc, 760 - mh), (x + 6 * sc, 760 - mh), (x + 12 * sc, 760)], fill=(222, 212, 186))
        d.chord([x - cw, 760 - mh - 55 * sc, x + cw, 760 - mh + 30 * sc], 180, 360, fill=(236, 228, 206))
        for k in range(7): d.line([(x - cw * 0.85 + k * cw * 0.28, 760 - mh - 12 * sc), (x - cw * 0.6 + k * cw * 0.2, 760 - mh + 4 * sc)], fill=(190, 180, 155), width=3)
    d.text((1024, 860), 'THE MOUNTAIN IS LISTENING', font=font(FS, 96), fill=(225, 215, 180), anchor='mm')
    d.text((1024, 960), 'drink the tea  -  feel the ground  -  leave the forest be', font=font(FSCRIPT, 56), fill=(200, 90, 40), anchor='mm')
    return wall(img, 91, 0.05, 'concrete')

# ------------------------------------------------------------------ street art atlas
def atlas():
    A = 2048; C = 512
    img = Image.new('RGBA', (A, A)); rr = random.Random(12)
    def cell(i):
        return (i % 4) * C, (i // 4) * C
    def poster(i, bg, lines, tilt=0, torn=True, pic=None):
        x0, y0 = cell(i)
        p = Image.new('RGBA', (C - 60, C - 40), bg + (255,)); pd = ImageDraw.Draw(p)
        y = 30
        for txt, fnt, size, col in lines:
            sz = ftext(pd, (p.width // 2, y + size // 2), txt, fnt, size, col, p.width - 50); y += int(sz * 1.18) + max(0, size - sz) // 2
        if pic: pic(pd, p)
        a = np.asarray(p).astype(np.int16).copy()
        rng = np.random.default_rng(i)
        n = lowfreq(rng, p.height, p.width, 16, 3)
        a[..., :3] = (a[..., :3] - ((n > 150) * (n - 150))[..., None] * 0.45 - (np.linspace(0, 1, p.height) ** 4 * 35)[:, None, None]).clip(0, 255)   # stains, darker at the bottom
        TEARS = {0: ('tl', 0.20), 1: None, 2: ('bite_r', 0.15), 3: ('bl', 0.42), 4: None, 5: ('strip_b', 0.05), 6: ('tr', 0.24)}
        tear = TEARS.get(i) if torn else None
        if tear:                                                                  # each poster gets its own tear, some none
            kind, amt = tear
            tr = np.random.default_rng(100 + i)                                   # own generator, stains above stay unchanged
            yy, xx = np.mgrid[0:p.height, 0:p.width]
            u, v = xx / p.width, yy / p.height
            jag = (lowfreq(tr, p.height, p.width, 8, 1) / 128.0 - 1.0) * 0.035
            if kind in ('tl', 'tr', 'bl', 'br'):
                cu = u if kind[1] == 'r' else 1 - u
                cv = v if kind[0] == 'b' else 1 - v
                edge = (cu * tr.uniform(0.8, 1.25) + cv) > (2 - amt + jag)
            elif kind == 'bite_r':
                cy = tr.uniform(0.35, 0.65)
                edge = u > (1 - amt * np.sqrt(np.clip(1 - ((v - cy) / 0.2) ** 2, 0, 1)) + jag * 0.5)
            else:                                                                 # ragged strip missing along the bottom
                edge = v > (1 - amt + jag * 2 + 0.04 * np.sin(u * tr.uniform(9, 15)))
            a[..., 3] = np.where(edge, 0, a[..., 3])
        p = Image.fromarray(a.clip(0, 255).astype(np.uint8)).rotate(tilt, resample=Image.BICUBIC, expand=False)
        img.alpha_composite(p, (x0 + 30, y0 + 20))
    def stencil(i, draw_fn, col):
        x0, y0 = cell(i)
        L = Image.new('L', (C, C)); draw_fn(ImageDraw.Draw(L))
        L = L.filter(ImageFilter.GaussianBlur(1.2))
        halo = L.filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * 0.22))
        rgba = Image.new('RGBA', (C, C), col + (0,))
        rgba.putalpha(Image.fromarray(np.maximum(np.asarray(L), np.asarray(halo))))
        img.alpha_composite(rgba, (x0, y0))
    def tag(i, text, col, size, outline=(20, 20, 20), fnt=None):
        x0, y0 = cell(i)
        t = Image.new('RGBA', (C, C)); td = ImageDraw.Draw(t)
        td.text((C // 2, C // 2), text, font=font(fnt or FSCRIPT, size), fill=col + (255,), anchor='mm', stroke_width=6, stroke_fill=outline + (255,))
        drips(td, C * 0.25, C * 0.75, C // 2 + size // 3, col + (230,), 5, rr)
        t = t.rotate(rr.uniform(-12, 12), resample=Image.BICUBIC)
        img.alpha_composite(t.filter(ImageFilter.GaussianBlur(0.8)), (x0, y0))

    # row 0: pre-war wheatpaste posters
    poster(0, (240, 228, 200), [('IN CASE OF', FB, 44, (30, 30, 30, 255)), ('ATOMIC ATTACK', FB, 52, (170, 30, 30, 255)),
                                ('PROCEED CALMLY TO', FC, 34, (30, 30, 30, 255)), ('YOUR ASSIGNED VAULT', FB, 40, (30, 60, 120, 255)),
                                ('VAULT 503  WASHINGTON PARK', FC, 30, (30, 30, 30, 255)), ('OREGON CIVIL DEFENSE', FC, 26, (90, 90, 90, 255))],
           tilt=2, pic=lambda pd, p: [pd.ellipse([p.width // 2 - 70, 300, p.width // 2 + 70, 440], outline=(30, 60, 120, 255), width=10),
                                      pd.text((p.width // 2, 370), '503', font=font(FB, 64), fill=(30, 60, 120, 255), anchor='mm')])
    poster(1, (200, 40, 40), [('BRING THEM', FB, 60, (250, 240, 220, 255)), ('HOME', FB, 110, (250, 240, 220, 255)),
                              ('FROM ANCHORAGE', FB, 46, (250, 240, 220, 255)), ('NO DRAFT  NO WAR', FC, 40, (20, 20, 20, 255)),
                              ('RALLY  PIONEER SQUARE  SAT NOON', FC, 26, (250, 240, 220, 255))], tilt=-3)
    poster(2, (245, 235, 205), [('NUKA-COLA', FS, 64, (190, 20, 30, 255)), ('ZAP THAT THIRST!', FB, 40, (30, 30, 30, 255)),
                                ('5 cents', FSCRIPT, 70, (190, 20, 30, 255))], tilt=1,
           pic=lambda pd, p: [pd.rounded_rectangle([p.width // 2 - 50, 250, p.width // 2 + 50, 440], 30, fill=(90, 40, 30, 255)),
                              pd.rectangle([p.width // 2 - 50, 320, p.width // 2 + 50, 370], fill=(190, 20, 30, 255))])
    poster(3, (230, 220, 190), [('MISSING', FB, 70, (20, 20, 20, 255)), ('BUSTER', FB, 54, (20, 20, 20, 255)),
                                ('brown, friendly, answers to Bus', FC, 26, (40, 40, 40, 255)), ('LAST SEEN OCT 22 2077', FC, 30, (170, 30, 30, 255)),
                                ('SE HAWTHORNE & 37TH', FC, 30, (40, 40, 40, 255))], tilt=-1,
           pic=lambda pd, p: [pd.rectangle([p.width // 2 - 90, 300, p.width // 2 + 90, 430], fill=(120, 110, 95, 255)),
                              pd.ellipse([p.width // 2 - 45, 320, p.width // 2 + 45, 410], fill=(80, 60, 45, 255))])
    # row 1: post-war wheatpaste posters
    poster(4, (235, 235, 225), [('KRSE', FB, 120, (40, 170, 90, 255)), ('101.9', FB, 70, (20, 20, 20, 255)),
                                ('THE TRUTH IS ON THE AIR', FC, 34, (20, 20, 20, 255)), ('ask Static anything', FSCRIPT, 50, (40, 170, 90, 255))], tilt=-4)
    poster(5, (250, 235, 240), [('FREE CALIBRATION', FB, 42, (150, 40, 80, 255)), ('Painless. Ten minutes.', FSCRIPT, 54, (150, 40, 80, 255)),
                                ('Never be afraid again.', FC, 32, (60, 40, 50, 255)), ('ROSEWOOD CLINIC', FB, 40, (60, 40, 50, 255)),
                                ('- THE ROSE ACCORD -', FC, 28, (150, 40, 80, 255))], tilt=2,
           pic=lambda pd, p: rose(pd, p.width // 2, 400, 70, (205, 60, 90, 255), (150, 30, 60, 255)))
    poster(6, (225, 210, 170), [('HORDE NIGHT', FB, 64, (150, 30, 20, 255)), ('WHEN THE BELLS RING', FB, 38, (20, 20, 20, 255)),
                                ('GET INSIDE OR GET A RIFLE', FC, 34, (20, 20, 20, 255)), ('EASTSIDE COMPACT', FB, 36, (60, 60, 60, 255)),
                                ('MONTAVILLA HOLDS', FC, 30, (150, 30, 20, 255))], tilt=-2)
    poster(7, (240, 200, 90), [('TOLL', FB, 130, (20, 20, 20, 255)), ('12 CAPS', FB, 80, (180, 40, 20, 255)),
                               ('NO CAPS  NO CROSSING', FC, 36, (20, 20, 20, 255)), ('- BRIDGEBURNERS -', FC, 30, (20, 20, 20, 255))], tilt=3, torn=False)
    # row 2: stencils
    def st_mtn(d):
        d.polygon([(40, 380), (230, 110), (260, 130), (290, 100), (470, 380)], fill=255)
        for k in range(5): d.line([(255 + (k - 2) * 14, 88), (255 + (k - 2) * 45, 18)], fill=255, width=9)   # steam
        d.text((256, 450), "IT'S WAKING UP", font=font(FB, 46), fill=255, anchor='mm')
    def st_synth(d):
        d.text((256, 130), 'SYNTHS', font=font(FB, 100), fill=255, anchor='mm')
        d.text((256, 250), 'WALK', font=font(FB, 100), fill=255, anchor='mm')
        d.text((256, 370), 'AMONG US', font=font(FB, 80), fill=255, anchor='mm')
        d.ellipse([196, 420, 316, 500], outline=255, width=10); d.ellipse([240, 445, 272, 477], fill=255)
    def st_rose_x(d):
        rose(d, 256, 240, 210, 255, 0); d.line([(80, 60), (432, 420)], fill=255, width=34); d.line([(432, 60), (80, 420)], fill=255, width=34)
        d.text((256, 470), 'NO CHAIR', font=font(FB, 54), fill=255, anchor='mm')
    def st_vault(d):
        gear(d, 256, 220, 170, 16, 255, hole=0)
        d.text((256, 220), '503', font=font(FB, 90), fill=255, anchor='mm')
        d.text((256, 450), 'WE WERE CHOSEN', font=font(FB, 44), fill=255, anchor='mm')
    stencil(8, st_mtn, (230, 230, 230))
    stencil(9, st_synth, (30, 30, 30))
    stencil(10, st_rose_x, (40, 170, 90))
    stencil(11, st_vault, (235, 190, 50))
    # row 3: tags
    tag(12, 'Bunco', (240, 120, 30), 150)
    tag(13, 'BB', (230, 60, 30), 230, fnt=FB)
    tag(14, 'stay weird', (200, 80, 190), 110)
    tag(15, 'Static was here', (90, 200, 230), 80)
    return img

if __name__ == '__main__':
    random.seed(21)
    for i, f in ((4, mural4), (5, mural5), (6, mural6), (7, mural7), (8, mural8), (9, mural9)):
        f().save(f'{OUT}/mural_{i}.png'); print('wrote mural', i)
    atlas().save(f'{OUT}/streetart_atlas.png'); print('wrote atlas')
