"""Build height grid + diffuse/normal textures for a backdrop mountain from Terrarium DEM tiles.
usage: python3 -I mtn_prep.py <dem.npy> <cx> <cy> <outdir> <name> <base_m> <snowline_m> [crop_px]"""
import sys, numpy as np
from PIL import Image

dem, cx, cy, out, name, base, snow = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5], float(sys.argv[6]), float(sys.argv[7])
crop = int(sys.argv[8]) if len(sys.argv) > 8 else 520
h = np.load(dem)
r = crop // 2
h = h[cy - r:cy + r, cx - r:cx + r].astype(np.float32)
PX = 53.7 * 520 / crop * crop / 520     # metres per source pixel at z11, lat ~45-46

def resize(a, n):
    return np.asarray(Image.fromarray(a, 'F').resize((n, n), Image.BICUBIC))

rng = np.random.default_rng(3)
def fbm(n, octaves=6, base_res=4):
    acc = np.zeros((n, n), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        res = base_res * 2 ** o
        g = rng.standard_normal((res + 1, res + 1)).astype(np.float32)
        acc += amp * resize(g, n); tot += amp; amp *= 0.5
    return acc / tot

# --- mesh grid
N = 193
g = resize(h, N)
yy, xx = np.mgrid[0:N, 0:N] / (N - 1) * 2 - 1
rad = np.sqrt(xx ** 2 + yy ** 2)
fall = np.clip((1.0 - rad) / 0.25, 0, 1) ** 1.5           # sink the edges
gh = np.clip(g - base, 0, None) * fall
np.save(f'{out}/{name}_grid.npy', gh)

# --- textures (2048)
T = 2048
H = resize(h, T)
H = H + fbm(T, 6, 16) * 12.0                                # break up bicubic smoothness
gy, gx = np.gradient(H, PX * crop / T)
slope = np.degrees(np.arctan(np.hypot(gx, gy)))
lap = H - np.asarray(Image.fromarray(H, 'F').resize((T // 8, T // 8), Image.BILINEAR).resize((T, T), Image.BILINEAR))
n1 = fbm(T, 7, 8)
n2 = fbm(T, 5, 32)

forest = np.array([0.10, 0.13, 0.07]); dead = np.array([0.24, 0.20, 0.13])
rock = np.array([0.30, 0.27, 0.25]); scree = np.array([0.42, 0.37, 0.32])
snowc = np.array([0.90, 0.92, 0.95])
treeline = base + (snow - base) * 0.70
w_dead = np.clip(0.15 + n2 * 0.7, 0, 1)[..., None]          # patches of dead / burnt timber
low = forest * (1 - w_dead) + dead * w_dead
t_tree = np.clip((H - treeline + n1 * 120) / 220, 0, 1)[..., None]
alp = rock * (1 - np.clip(n2 + 0.5, 0, 1)[..., None]) + scree * np.clip(n2 + 0.5, 0, 1)[..., None]
col = low * (1 - t_tree) + alp * t_tree
import os
if os.environ.get('BLAST'):
    # 1980 lateral blast zone: grey pumice and ash plain fanning north of the crater, no standing timber
    yy3, xx3 = np.mgrid[0:T, 0:T] / (T - 1) * 2 - 1
    ang = np.degrees(np.arctan2(xx3, -yy3))          # 0 = north (top of image)
    rr = np.sqrt(xx3 ** 2 + yy3 ** 2)
    bz = np.clip((70 - np.abs(ang)) / 25, 0, 1) * np.clip((0.85 - rr) / 0.2, 0, 1)
    bz = np.clip(bz + n1 * 0.4, 0, 1)[..., None]
    ash = np.array([0.46, 0.43, 0.40]) * (0.85 + 0.3 * (n2[..., None] + 0.5))
    col = col * (1 - bz) + ash * bz
    # bare ash/scree on all upper slopes too
    up = np.clip((H - (base + 650)) / 350, 0, 1)[..., None]
    col = col * (1 - up) + ash * up
# snow: above the snowline, less on steep faces, fingers down gullies (negative laplacian)
s = (H - snow + n1 * 260 - np.clip(lap, -60, 60) * 3.0) / 160
s -= np.clip((slope - 38) / 12, 0, 1) * 0.9
yy2, xx2 = np.mgrid[0:T, 0:T] / (T - 1) * 2 - 1
s *= np.clip((0.75 - np.sqrt(xx2 ** 2 + yy2 ** 2)) / 0.2, 0, 1)
s = np.clip(s, 0, 1)[..., None]
col = col * (1 - s) + snowc * s
# cavity darkening
col *= np.clip(1.0 + np.clip(lap, -40, 40)[..., None] / 120, 0.7, 1.15)
col *= (0.9 + 0.2 * (n2[..., None] + 0.5))
img = (np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)
Image.fromarray(img).save(f'{out}/{name}_d.png')
# normal map (tangent space, Z up; green = +Y north)
strength = 1.0
nx = -gx * strength; ny = gy * strength; nz = np.ones_like(nx)
L = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
nm = np.stack([nx / L, ny / L, nz / L], -1) * 0.5 + 0.5
Image.fromarray((nm * 255).astype(np.uint8)).save(f'{out}/{name}_n.png')
np.save(f'{out}/{name}_meta.npy', np.array([crop * PX, float(gh.max())]))
print('width_m', crop * PX, 'relief_m', gh.max())
