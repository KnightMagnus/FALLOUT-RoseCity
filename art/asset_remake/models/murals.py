"""Three Fallout-style Portland wall murals as 2048x1024 textures, painted-on-brick look, weathered.
 1 Pre-war tourism: 'ROSE CITY - GATEWAY TO THE ATOMIC WEST' (Mt Hood, river, St Johns-style bridge, rose)
 2 Pre-war propaganda: 'COLUMBIA POWER - AMERICA'S ATOMIC HEART' (dam, pylons, worker)
 3 Post-war: 'KEEP PORTLAND WEIRD' with WEIRD crossed out and ALIVE sprayed over, Bridgeburner flames
Usage: python3 murals.py OUTDIR"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/murals'
os.makedirs(OUT, exist_ok=True)
W, H = 2048, 1024
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
HERE = os.path.dirname(os.path.abspath(__file__))
FSCRIPT = os.path.join(HERE, 'Yellowtail-Regular.ttf')

def font(p, s): return ImageFont.truetype(p, s)
def grad(d, box, c0, c1, steps=64):
    x0, y0, x1, y1 = box
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))
        d.rectangle([x0, y0 + (y1 - y0) * i / steps, x1, y0 + (y1 - y0) * (i + 1) / steps + 1], fill=c)

def brick_and_wear(img, seed, flake=0.18):
    rng = np.random.default_rng(seed)
    a = np.asarray(img.convert('RGB')).astype(np.int16)
    # brick pattern
    br = np.zeros((H, W), np.int16)
    bh, bw = 32, 96
    for r in range(H // bh + 1):
        y = r * bh; br[y:y + 3, :] = -40
        off = (bw // 2) * (r % 2)
        for x in range(-off, W, bw): br[y:y + bh, max(0, x):max(0, x) + 3] = -40
    # flaking: low-freq noise threshold reveals brick red underneath
    n = rng.normal(0, 1, (H // 32, W // 32))
    n = np.asarray(Image.fromarray(((n * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(6))).astype(np.int16)
    fine = rng.normal(0, 1, (H // 4, W // 4))
    fine = np.asarray(Image.fromarray(((fine * 40 + 128).clip(0, 255)).astype(np.uint8)).resize((W, H), Image.BILINEAR)).astype(np.int16)
    yy = np.linspace(0, 1, H)[:, None]
    field = n + (fine - 128) * 0.35 + (yy ** 2) * 40 + (np.abs(np.linspace(-1, 1, W))[None, :] ** 4) * 25
    mask = field > np.percentile(field, 100 - flake * 100)
    brick = np.array([110, 50, 35], np.int16)
    a = np.where(mask[..., None], brick + br[..., None] // 2, a + br[..., None] // 3)
    # drips and grime from top and bottom
    y = np.linspace(0, 1, H)[:, None]
    a = a - (((1 - y) ** 6 + y ** 5) * 45)[..., None].astype(np.int16)
    a = a + rng.normal(0, 7, (H, W, 1)).astype(np.int16)
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    for _ in range(40):
        x = rng.integers(0, W); y0 = rng.integers(0, H // 3); L = rng.integers(60, 300)
        d.line([x, y0, x, y0 + L], fill=(40, 35, 30), width=int(rng.integers(2, 5)))
    return out

def mural1():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, 620), (250, 150, 80), (255, 225, 150))
    d.ellipse([1300, 260, 1620, 580], fill=(255, 240, 190))                       # atomic sun
    for k in range(24):
        a = math.radians(k * 15)
        d.line([1460 + 170 * math.cos(a), 420 + 170 * math.sin(a), 1460 + 260 * math.cos(a), 420 + 260 * math.sin(a)], fill=(255, 210, 120), width=10)
    d.polygon([(700, 620), (1000, 230), (1040, 250), (1080, 215), (1420, 620)], fill=(80, 90, 140))   # Mt Hood
    d.polygon([(960, 285), (1000, 230), (1040, 250), (1080, 215), (1140, 300), (1090, 330), (1050, 300), (1010, 335)], fill=(245, 245, 250))
    d.polygon([(0, 620), (300, 480), (520, 560), (760, 620)], fill=(60, 100, 70))
    d.polygon([(1300, 620), (1650, 500), (2048, 590), (2048, 620)], fill=(60, 100, 70))
    grad(d, (0, 620, W, H), (60, 120, 170), (30, 70, 120))                          # river
    # Gothic bridge towers + cables
    for tx in (380, 1660):
        d.rectangle([tx - 30, 330, tx + 30, 760], fill=(40, 90, 80))
        d.polygon([(tx - 30, 330), (tx, 260), (tx + 30, 330)], fill=(40, 90, 80))
        d.ellipse([tx - 16, 380, tx + 16, 470], fill=(250, 200, 140))
    d.line([(0, 700), (2048, 700)], fill=(40, 90, 80), width=22)
    for (a, b) in ((0, 380), (380, 1660), (1660, 2048)):
        pts = [(a + (b - a) * t / 30, 340 + 330 * (1 - (2 * t / 30 - 1) ** 2) if a == 380 else 340 + (360 * (t / 30 if a == 0 else 1 - t / 30))) for t in range(31)]
        if a == 380: pts = [(x, 340 + (330 - 330 * (1 - (2 * i / 30 - 1) ** 2))) for i, (x, _) in enumerate(pts)]
        d.line(pts, fill=(40, 90, 80), width=8)
    # rose bottom-left
    for k, s in enumerate((150, 115, 80, 45)):
        c = (190, 30, 50) if k % 2 == 0 else (120, 15, 30)
        for j in range(5):
            a = math.radians(j * 72 + k * 36)
            cx, cy = 230 + s * 0.4 * math.cos(a), 860 + s * 0.4 * math.sin(a)
            d.ellipse([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55], fill=c)
    # banner text
    d.rectangle([520, 40, 1980, 210], fill=(250, 240, 215)); d.rectangle([520, 40, 1980, 210], outline=(150, 30, 45), width=8)
    d.text((1250, 110), 'Rose City', font=font(FSCRIPT if os.path.exists(FSCRIPT) else FS, 120), fill=(170, 25, 45), anchor='mm')
    d.text((1250, 185), 'GATEWAY TO THE ATOMIC WEST', font=font(FB, 44), fill=(40, 70, 110), anchor='mm')
    d.text((1700, 950), 'PORTLAND, ORE.  -  VISIT 2078', font=font(FB, 40), fill=(250, 240, 215), anchor='mm')
    return brick_and_wear(img, 1, 0.07)

def mural2():
    img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    grad(d, (0, 0, W, H), (20, 40, 80), (70, 110, 150))
    # rays from behind the dam
    for k in range(14):
        a = math.radians(190 + k * 12)
        d.polygon([(1024, 640), (1024 + 1600 * math.cos(a - 0.04), 640 + 1600 * math.sin(a - 0.04)), (1024 + 1600 * math.cos(a + 0.04), 640 + 1600 * math.sin(a + 0.04))], fill=(240, 190, 60))
    d.polygon([(380, 640), (1668, 640), (1800, 1024), (248, 1024)], fill=(190, 185, 170))   # dam face
    for k in range(9):
        x = 470 + k * 140
        d.rectangle([x, 640, x + 70, 1024], fill=(160, 155, 140))
        d.rectangle([x + 10, 900, x + 60, 1024], fill=(220, 240, 255))                   # spillway water
    # pylons
    for px, s in ((160, 1.0), (1880, 1.0)):
        d.line([px - 90 * s, 900, px, 220], fill=(30, 30, 35), width=12); d.line([px + 90 * s, 900, px, 220], fill=(30, 30, 35), width=12)
        for y in (330, 450): d.line([px - 120, y, px + 120, y], fill=(30, 30, 35), width=10)
    # atom over the dam
    for k in range(3):
        d.ellipse([824, 260 - 60, 1224, 260 + 60], outline=(250, 245, 230), width=12) if k == 0 else None
    for ang in (0, 60, 120):
        e = Image.new('L', (520, 520)); ed = ImageDraw.Draw(e); ed.ellipse([20, 200, 500, 320], outline=255, width=14)
        e = e.rotate(ang)
        img.paste((250, 245, 230), (764, 0), e)
    d.ellipse([994, 230, 1054, 290], fill=(250, 90, 40))
    d.rectangle([0, 0, W, 120], fill=(180, 30, 30))
    d.text((1024, 62), "COLUMBIA POWER", font=font(FS, 96), fill=(250, 240, 220), anchor='mm')
    d.rectangle([520, 520, 1528, 610], fill=(250, 240, 220))
    d.text((1024, 566), "AMERICA'S ATOMIC HEART", font=font(FB, 64), fill=(20, 40, 80), anchor='mm')
    return brick_and_wear(img, 2, 0.10)

def mural3():
    # old faded KEEP PORTLAND WEIRD mural, then post-war spray paint over it
    img = Image.new('RGB', (W, H), (235, 200, 90)); d = ImageDraw.Draw(img)
    for k in range(10):
        d.rectangle([k * 205, 0, k * 205 + 100, H], fill=(225, 185, 75))
    d.text((1024, 300), 'KEEP', font=font(FB, 200), fill=(40, 60, 120), anchor='mm')
    d.text((1024, 520), 'PORTLAND', font=font(FB, 240), fill=(40, 60, 120), anchor='mm')
    d.text((1024, 770), 'WEIRD', font=font(FB, 250), fill=(180, 40, 90), anchor='mm')
    img = brick_and_wear(img, 3, 0.15)
    d = ImageDraw.Draw(img)
    # spray: X through WEIRD, ALIVE above, flames along bottom, toll tally marks
    sp = Image.new('RGBA', (W, H)); s = ImageDraw.Draw(sp)
    s.line([(640, 650), (1420, 880)], fill=(20, 20, 20, 255), width=34); s.line([(640, 880), (1420, 650)], fill=(20, 20, 20, 255), width=34)
    s.text((1640, 640), 'ALIVE', font=font(FB, 190), fill=(230, 110, 25, 255), anchor='mm')
    s.text((1700, 760), '- BB', font=font(FB, 60), fill=(230, 110, 25, 255), anchor='mm')
    for k in range(9):
        x = 140 + k * 220; h = random.randint(120, 230)
        s.polygon([(x - 60, H), (x, H - h), (x + 60, H)], fill=(230, 110, 25, 210))
    for k in range(22):
        x = 120 + k * 22 + (k // 5) * 18
        s.line([(x, 80), (x, 190)], fill=(240, 240, 240, 230), width=8)
        if k % 5 == 4: s.line([(x - 96, 170), (x + 6, 95)], fill=(240, 240, 240, 230), width=8)
    sp = sp.filter(ImageFilter.GaussianBlur(2.2))
    img = img.convert('RGBA'); img.alpha_composite(sp)
    return img.convert('RGB')

random.seed(4)
for i, f in enumerate((mural1, mural2, mural3), 1):
    f().save(f'{OUT}/mural_{i}.png'); print('wrote mural', i)
