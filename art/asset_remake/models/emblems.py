"""Faction banner textures (512x1024) for the six Rose City local factions. Painted-cloth look, weathered.
Usage: python3 emblems.py OUTDIR"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/emblems'
os.makedirs(OUT, exist_ok=True)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FS = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
W, H = 512, 1024
CX, CY = W // 2, 430

def star(d, cx, cy, r, col, n=5, inner=0.45, rot=-90):
    pts = []
    for i in range(n * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 180 / n)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=col)

def rose(d, cx, cy, r, petal, dark, leaf):
    d.polygon([(cx - r * 1.3, cy + r * 1.1), (cx - r * 0.2, cy + r * 0.5), (cx - r * 0.5, cy + r * 1.4)], fill=leaf)
    d.polygon([(cx + r * 1.3, cy + r * 1.1), (cx + r * 0.2, cy + r * 0.5), (cx + r * 0.5, cy + r * 1.4)], fill=leaf)
    d.rectangle([cx - 6, cy + r * 0.5, cx + 6, cy + r * 2.0], fill=leaf)
    for k, s in enumerate((1.0, 0.78, 0.56, 0.34)):
        col = petal if k % 2 == 0 else dark
        rr = r * s
        for j in range(5):
            a = math.radians(j * 72 + k * 36 - 90)
            px, py = cx + rr * 0.45 * math.cos(a), cy + rr * 0.45 * math.sin(a)
            d.ellipse([px - rr * 0.6, py - rr * 0.6, px + rr * 0.6, py + rr * 0.6], fill=col)

FACTIONS = {
    'RoseAccord': dict(bg=(226, 214, 190), fg=(150, 30, 45), acc=(60, 95, 55), name='ROSE ACCORD', sub='CALM  CARE  COMMUNITY'),
    'FreeCoop': dict(bg=(196, 150, 50), fg=(60, 38, 22), acc=(235, 220, 180), name='STUMPTOWN|FREE CO-OP', sub='ONE VOICE, ONE VOTE'),
    'Bridgeburners': dict(bg=(25, 22, 20), fg=(230, 110, 25), acc=(200, 190, 170), name='BRIDGEBURNERS', sub='PAY THE TOLL'),
    'Loowit': dict(bg=(40, 70, 45), fg=(190, 200, 170), acc=(120, 150, 90), name='CHILDREN OF|THE LOOWIT', sub='THE FOREST REMEMBERS'),
    'Compact': dict(bg=(45, 60, 85), fg=(210, 205, 190), acc=(170, 140, 60), name='EASTSIDE|COMPACT', sub='HOLD THE LINE'),
    'FortVancouver': dict(bg=(165, 30, 30), fg=(240, 235, 225), acc=(30, 40, 80), name='FORT VANCOUVER|REPUBLIC', sub='GATES CLOSED - ALIVE'),
}

def emblem(key, d, f):
    fg, acc, bg = f['fg'], f['acc'], f['bg']
    if key == 'RoseAccord':
        d.ellipse([CX - 170, CY - 170, CX + 170, CY + 170], outline=acc, width=14)
        rose(d, CX, CY - 30, 70, fg, tuple(int(c * 0.6) for c in fg), acc)
    elif key == 'FreeCoop':
        # cog ring with a cut stump inside
        for i in range(12):
            a = math.radians(i * 30)
            d.polygon([(CX + 150 * math.cos(a - 0.12), CY + 150 * math.sin(a - 0.12)), (CX + 190 * math.cos(a - 0.08), CY + 190 * math.sin(a - 0.08)),
                       (CX + 190 * math.cos(a + 0.08), CY + 190 * math.sin(a + 0.08)), (CX + 150 * math.cos(a + 0.12), CY + 150 * math.sin(a + 0.12))], fill=fg)
        d.ellipse([CX - 155, CY - 155, CX + 155, CY + 155], fill=fg)
        d.ellipse([CX - 125, CY - 125, CX + 125, CY + 125], fill=bg)
        d.polygon([(CX - 80, CY + 80), (CX - 60, CY - 20), (CX + 60, CY - 20), (CX + 80, CY + 80)], fill=fg)
        d.ellipse([CX - 62, CY - 45, CX + 62, CY + 5], fill=acc)
        for r in (45, 30, 15): d.ellipse([CX - r, CY - 20 - r * 0.4, CX + r, CY - 20 + r * 0.4], outline=fg, width=3)
    elif key == 'Bridgeburners':
        # truss arch bridge with flames
        d.arc([CX - 200, CY - 110, CX + 200, CY + 190], 180, 360, fill=acc, width=18)
        d.rectangle([CX - 210, CY + 40, CX + 210, CY + 60], fill=acc)
        for k in range(-4, 5):
            x = CX + k * 45
            y = CY + 40 - int(150 * math.sqrt(max(0, 1 - (k * 45 / 200) ** 2)))
            d.line([x, y, x, CY + 40], fill=acc, width=6)
        for k in range(7):
            x = CX - 150 + k * 50; h = random.randint(90, 170)
            d.polygon([(x - 28, CY + 60), (x, CY + 60 - h), (x + 28, CY + 60)], fill=fg)
            d.polygon([(x - 14, CY + 60), (x + 3, CY + 60 - h * 0.55), (x + 14, CY + 60)], fill=(250, 200, 60))
    elif key == 'Loowit':
        # mountain with a fern frond rising from its base, ring of seeds
        d.polygon([(CX - 190, CY + 120), (CX - 50, CY - 120), (CX - 20, CY - 95), (CX + 20, CY - 110), (CX + 190, CY + 120)], fill=acc)
        d.polygon([(CX - 50, CY - 120), (CX - 20, CY - 95), (CX + 20, CY - 110), (CX + 5, CY - 60), (CX - 40, CY - 70)], fill=fg)
        d.line([CX, CY + 160, CX, CY - 20], fill=fg, width=10)
        for k in range(9):
            y = CY + 150 - k * 20; L = 90 - k * 9
            d.line([CX, y, CX - L, y - 30], fill=fg, width=7); d.line([CX, y, CX + L, y - 30], fill=fg, width=7)
        for i in range(16):
            a = math.radians(i * 22.5)
            d.ellipse([CX + 205 * math.cos(a) - 8, CY + 205 * math.sin(a) - 8, CX + 205 * math.cos(a) + 8, CY + 205 * math.sin(a) + 8], fill=fg)
    elif key == 'Compact':
        # heater shield with a bell
        d.polygon([(CX - 160, CY - 170), (CX + 160, CY - 170), (CX + 150, CY + 40), (CX, CY + 190), (CX - 150, CY + 40)], fill=fg)
        d.polygon([(CX - 135, CY - 148), (CX + 135, CY - 148), (CX + 127, CY + 30), (CX, CY + 160), (CX - 127, CY + 30)], fill=bg)
        d.ellipse([CX - 20, CY - 120, CX + 20, CY - 85], fill=acc)
        d.polygon([(CX - 35, CY - 95), (CX + 35, CY - 95), (CX + 55, CY + 10), (CX + 85, CY + 40), (CX - 85, CY + 40), (CX - 55, CY + 10)], fill=acc)
        d.ellipse([CX - 16, CY + 40, CX + 16, CY + 70], fill=acc)
    elif key == 'FortVancouver':
        # stockade palisade under a star
        for k in range(-5, 6):
            x = CX + k * 32
            d.polygon([(x - 14, CY + 150), (x - 14, CY - 10), (x, CY - 40), (x + 14, CY - 10), (x + 14, CY + 150)], fill=fg)
        d.rectangle([CX - 180, CY + 40, CX + 180, CY + 56], fill=acc)
        star(d, CX, CY - 120, 70, fg)

def weather(img, seed):
    rng = np.random.default_rng(seed)
    a = np.asarray(img).astype(np.int16)
    n = rng.normal(0, 1, (H // 8, W // 8)); n = np.kron(n, np.ones((8, 8)))
    n = np.asarray(Image.fromarray(((n * 30 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))).astype(np.int16) - 128
    grain = rng.normal(0, 6, (H, W))
    a = a + (n[..., None] * 0.6 + grain[..., None]).astype(np.int16)
    y = np.linspace(0, 1, H)[:, None, None]
    a = a - (y ** 2 * 50).astype(np.int16)           # grime toward bottom
    a = a.clip(0, 255).astype(np.uint8)
    out = Image.fromarray(a).convert('RGBA')
    # ragged bottom and a couple of holes in alpha
    al = Image.new('L', (W, H), 255); d = ImageDraw.Draw(al)
    pts = [(0, H)] + [(x, H - 40 + random.randint(-15, 30) - (50 if x in (128, 384) else 0)) for x in range(0, W + 1, 32)] + [(W, H)]
    d.polygon([(0, H - 120)] + pts[1:-1] + [(W, H - 120), (W, H), (0, H)], fill=0)
    d.polygon(pts, fill=0)
    for _ in range(3):
        x, yy, r = random.randint(60, W - 60), random.randint(120, H - 200), random.randint(8, 22)
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=0)
    out.putalpha(al.filter(ImageFilter.GaussianBlur(1.2)))
    return out

for i, (key, f) in enumerate(FACTIONS.items()):
    random.seed(i + 3)
    img = Image.new('RGB', (W, H), f['bg']); d = ImageDraw.Draw(img)
    d.rectangle([18, 18, W - 18, H - 18], outline=f['acc'], width=8)
    emblem(key, d, f)
    lines = f['name'].split('|')
    y = 680
    for ln in lines:
        size = 64
        while True:
            fnt = ImageFont.truetype(FS, size)
            if d.textlength(ln, font=fnt) < W - 70 or size < 20: break
            size -= 2
        d.text((CX, y), ln, font=fnt, fill=f['fg'], anchor='mm'); y += size + 12
    fnt = ImageFont.truetype(FB, 24)
    d.text((CX, y + 20), f['sub'], font=fnt, fill=f['acc'], anchor='mm')
    weather(img, i).save(f'{OUT}/banner_{key}.png')
    print('wrote', key)
