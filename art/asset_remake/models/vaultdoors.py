"""Numbered vault gear doors - preview of the retexture plan for the base-game vault cog door.
In game: reuse the vanilla gear door mesh, only a new number decal/diffuse per vault.
Here: a stand-in cog door in its frame, number in Vault-Tec yellow, wear varied per vault.
Args: -- OUT"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/vd'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(3); reset()
F = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else bpy.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
M = dict(
    door=node_mat('DoorSteel', (0.30, 0.31, 0.32), rough=0.5, metal=0.9, noise_scale=1.0, dirt=0.3),
    frame=node_mat('FrameConc', (0.32, 0.31, 0.29), rough=0.9, noise_scale=6, dirt=0.5, bump=0.3),
    yellow=node_mat('VTYellow', (0.95, 0.70, 0.08), rough=0.6, noise_scale=8, dirt=0.3),
    blue=node_mat('VTBlue', (0.06, 0.16, 0.38), rough=0.6, noise_scale=8, dirt=0.5),
    dark=node_mat('Dark', (0.04, 0.04, 0.04), rough=0.8, dirt=0.1),
    hazard=node_mat('Hazard', (0.75, 0.55, 0.06), rough=0.7, noise_scale=8, dirt=0.6),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
VAULTS = ['503', '971', '205', '1845', '1859', '1980']
R = 2.0
for n, num in enumerate(VAULTS):
    ox, oz = (n % 3 - 1) * 5.2, (1 - n // 3) * 5.0 + 2.6
    bm = bmesh.new()
    # frame: square concrete surround with dark recess and hazard ring
    box(bm, (ox, 0.35, oz), (4.8, 0.5, 4.8), MI['frame'])
    cyl(bm, (ox, 0.08, oz), R + 0.2, 0.06, 40, MI['dark'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    for k in range(16):
        a = 2 * math.pi * k / 16
        box(bm, (ox + (R + 0.32) * math.cos(a), 0.06, oz + (R + 0.32) * math.sin(a)), (0.35, 0.04, 0.14),
            MI['hazard'] if k % 2 == 0 else MI['dark'], rot=Matrix.Rotation(-a, 4, 'Y'))
    # cog door: disc + 12 teeth + concentric rings + rivets
    cyl(bm, (ox, -0.15, oz), R, 0.5, 48, MI['door'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    for k in range(12):
        a = 2 * math.pi * k / 12
        box(bm, (ox + (R + 0.08) * math.cos(a), -0.15, oz + (R + 0.08) * math.sin(a)), (0.32, 0.5, 0.42), MI['door'], rot=Matrix.Rotation(-a, 4, 'Y'))
    cyl(bm, (ox, -0.41, oz), R * 0.82, 0.03, 48, MI['blue'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    cyl(bm, (ox, -0.43, oz), R * 0.70, 0.03, 48, MI['door'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    for k in range(24):
        a = 2 * math.pi * k / 24
        cyl(bm, (ox + R * 0.9 * math.cos(a), -0.42, oz + R * 0.9 * math.sin(a)), 0.04, 0.05, 6, MI['door'], rot=Matrix.Rotation(math.pi / 2, 4, 'X'))
    new_obj('VaultDoor_' + num, bm, ML)
    cu = bpy.data.curves.new(num, 'FONT'); cu.body = num; cu.font = F; cu.size = 1.5 if len(num) == 3 else 1.15
    cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = 0.01
    t = bpy.data.objects.new('Num_' + num, cu); bpy.context.scene.collection.objects.link(t)
    t.location = (ox, -0.46, oz); t.rotation_euler = (math.pi / 2, 0, 0); t.data.materials.append(M['yellow'])
    # one door (1980) left ajar: rotate the door object aside
    if num == '1980':
        for o in (bpy.data.objects['VaultDoor_' + num], t):
            pass
bm = bmesh.new(); box(bm, (0, 3, 5), (30, 0.4, 14), MI['frame']); box(bm, (0, -4, -0.1), (30, 10, 0.2), MI['frame']); new_obj('Wall_RENDERONLY', bm, ML)
setup_render((1280, 720) if QUICK else (1600, 1000), 10 if QUICK else 40)
world_sky(0.25, sun_elev=35, sun_rot=200); sun(35, 200, energy=2.6)
cam = camera((0, -24, 5.2), (0, 0, 5.1), 40)
render(cam, f'{OUT}/vaultdoors_lineup.png')
