"""Lloyd Center mall, ruined. Envelope 5000 x 2700 game units (71.4 x 38.6 m), origin at the footprint centre, z 0 = ground."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = args[0] if args else '/tmp/lloyd'
QUICK = bool(os.environ.get('QUICK'))
os.makedirs(OUT, exist_ok=True)
random.seed(5)
reset()
U = 70.0
HX, HY = 5000 / U / 2, 2700 / U / 2       # 35.71, 19.29
F1, ROOF = 5.0, 10.5
SX, SY = 22.0, 9.0                         # shop line (atrium edge)
GW = 2.5                                   # upper gallery width
DOOR_X = (9900 - 8100) / U                 # Vault 971 exterior door, on the south face


def weathered(name, base, kind='concrete', rough=0.9, paint=None):
    """Brick/concrete with mortar, vertical rain streaks, cracks, faded patches and grime/moss at the base."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; n = nt.nodes; l = nt.links
    p = n['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    co = n.new('ShaderNodeTexCoord').outputs['Object']
    def noise(scale, detail=6, vec=None, stretch=None):
        nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail
        v = co
        if stretch:
            mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; l.new(co, mp.inputs['Vector']); v = mp.outputs['Vector']
        l.new(v, nz.inputs['Vector']); return nz.outputs['Fac']
    def ramp(fac, a, b, c0=(0, 0, 0, 1), c1=(1, 1, 1, 1)):
        r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = a; r.color_ramp.elements[1].position = b
        r.color_ramp.elements[0].color = c0; r.color_ramp.elements[1].color = c1
        l.new(fac, r.inputs['Fac']); return r.outputs['Color']
    def mix(c_a, c_b, fac, mode='MIX'):
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = mode
        for sock, v in ((6, c_a), (7, c_b)):
            if isinstance(v, tuple): mx.inputs[sock].default_value = v
            else: l.new(v, mx.inputs[sock])
        if isinstance(fac, float): mx.inputs['Factor'].default_value = fac
        else: l.new(fac, mx.inputs['Factor'])
        return mx.outputs[2]
    def bw(c):
        g = n.new('ShaderNodeRGBToBW'); l.new(c, g.inputs['Color']); return g.outputs['Val']
    b4 = (*base, 1)
    if kind == 'brick':
        bt = n.new('ShaderNodeTexBrick'); l.new(co, bt.inputs['Vector'])
        bt.inputs['Scale'].default_value = 1.0; bt.inputs['Brick Width'].default_value = 0.23; bt.inputs['Row Height'].default_value = 0.075
        bt.inputs['Mortar Size'].default_value = 0.008; bt.offset = 0.5
        bt.inputs['Color1'].default_value = b4
        bt.inputs['Color2'].default_value = (base[0] * 0.78, base[1] * 0.74, base[2] * 0.72, 1)
        bt.inputs['Mortar'].default_value = (0.24, 0.22, 0.20, 1)
        col = bt.outputs['Color']; height = bt.outputs['Fac']
    else:
        # board-formed concrete: faint horizontal lift lines + blotches
        col = mix(b4, (base[0] * 0.8, base[1] * 0.8, base[2] * 0.78, 1), ramp(noise(0.35, 4), 0.4, 0.7))
        height = noise(4, 8)
    if paint:   # faded, peeling paint over the substrate
        peel = ramp(noise(0.9, 10), 0.46, 0.5)
        col = mix((*paint, 1), col, peel)
        col = mix(col, (0.75, 0.73, 0.68, 1), 0.25)
    # vertical rain streaks: noise stretched along z
    streak = ramp(noise(1.0, 5, stretch=(4, 4, 0.35)), 0.52, 0.78)
    col = mix(col, (0.12, 0.11, 0.095, 1), bw(streak))
    # dark run-off staining under parapets and slab edges: bands near z 10-11 and 4-5.5 (object space)
    sep2 = n.new('ShaderNodeSeparateXYZ'); l.new(co, sep2.inputs['Vector'])
    for zc, w_ in ((10.6, 1.8), (5.2, 1.2)):
        d_ = n.new('ShaderNodeMath'); d_.operation = 'SUBTRACT'; l.new(sep2.outputs['Z'], d_.inputs[0]); d_.inputs[1].default_value = zc
        a_ = n.new('ShaderNodeMath'); a_.operation = 'ABSOLUTE'; l.new(d_.outputs[0], a_.inputs[0])
        mr2 = n.new('ShaderNodeMapRange'); l.new(a_.outputs[0], mr2.inputs['Value'])
        mr2.inputs['From Min'].default_value = 0; mr2.inputs['From Max'].default_value = w_
        mr2.inputs['To Min'].default_value = 0.55; mr2.inputs['To Max'].default_value = 0.0
        sm = n.new('ShaderNodeMath'); sm.operation = 'MULTIPLY'; l.new(mr2.outputs['Result'], sm.inputs[0]); l.new(bw(streak), sm.inputs[1])
        sm2 = n.new('ShaderNodeMath'); sm2.operation = 'ADD'; l.new(sm.outputs[0], sm2.inputs[0]); l.new(mr2.outputs['Result'], sm2.inputs[1])
        sm3 = n.new('ShaderNodeMath'); sm3.operation = 'MULTIPLY'; sm3.inputs[1].default_value = 0.6; l.new(sm2.outputs[0], sm3.inputs[0]); sm3.use_clamp = True
        col = mix(col, (0.07, 0.065, 0.06, 1), sm3.outputs[0])
    # large blotches of soot / water damage
    col = mix(col, (0.07, 0.065, 0.06, 1), bw(ramp(noise(0.25, 6), 0.58, 0.78, (0, 0, 0, 1), (0.7, 0.7, 0.7, 1))))
    # grime + moss rising from the ground (z in metres, object space)
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(co, sep.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); l.new(sep.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 1.6
    mr.inputs['To Min'].default_value = 0.85; mr.inputs['To Max'].default_value = 0.0
    moss = mix((0.10, 0.12, 0.06, 1), (0.06, 0.055, 0.05, 1), ramp(noise(6, 6), 0.4, 0.6))
    gfac = n.new('ShaderNodeMath'); gfac.operation = 'MULTIPLY'; l.new(mr.outputs['Result'], gfac.inputs[0]); l.new(noise(2.5, 4), gfac.inputs[1])
    col = mix(col, moss, gfac.outputs[0])
    # cracks: voronoi edges masked by noise so they run in partial lines
    vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 0.7; l.new(co, vo.inputs['Vector'])
    crack = ramp(vo.outputs['Distance'], 0.0, 0.025, (1, 1, 1, 1), (0, 0, 0, 1))
    cmask = ramp(noise(0.45, 4), 0.63, 0.67)
    cfac = n.new('ShaderNodeMath'); cfac.operation = 'MULTIPLY'; l.new(bw(crack), cfac.inputs[0]); l.new(bw(cmask), cfac.inputs[1])
    col = mix(col, (0.03, 0.03, 0.03, 1), cfac.outputs[0])
    l.new(col, p.inputs['Base Color'])
    # bump: substrate + cracks
    hsum = n.new('ShaderNodeMath'); hsum.operation = 'SUBTRACT'; l.new(height, hsum.inputs[0]); l.new(cfac.outputs[0], hsum.inputs[1])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.45; l.new(hsum.outputs[0], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

M = dict(
    concrete=weathered('ConcreteWeathered', (0.34, 0.33, 0.30), 'concrete'),
    brick=weathered('BrickWeathered', (0.36, 0.20, 0.13), 'brick'),
    paintwall=weathered('PaintedWallPeeling', (0.47, 0.45, 0.41), 'concrete', paint=(0.62, 0.55, 0.42)),
    glass=node_mat('GlassDirty', (0.30, 0.36, 0.36), rough=0.1, transmission=0.8, noise_scale=1.5, dirt=0.5, bump=0),
    steel=node_mat('SteelRust', (0.20, 0.20, 0.21), rough=0.55, metal=0.8, noise_scale=1.5, dirt=0.4, rust=0.5),
    dark=node_mat('ShopDark', (0.03, 0.03, 0.03), rough=0.9, noise_scale=1, dirt=0.2),
    tile=node_mat('FloorTile', (0.55, 0.50, 0.42), rough=0.6, noise_scale=0.5, dirt=0.6),
    ice=node_mat('IceDirty', (0.62, 0.70, 0.74), rough=0.15, noise_scale=0.4, dirt=0.5, dirt_col=(0.25, 0.25, 0.22)),
    rinkwall=node_mat('RinkBoards', (0.80, 0.78, 0.72), rough=0.5, noise_scale=1, dirt=0.5),
    sign_red=node_mat('SignRed', (0.50, 0.07, 0.05), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_teal=node_mat('SignTeal', (0.08, 0.35, 0.33), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_cream=node_mat('SignCream', (0.80, 0.73, 0.55), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    sign_orange=node_mat('SignOrange', (0.70, 0.32, 0.06), rough=0.5, noise_scale=1, dirt=0.4, rust=0.2),
    shutter=node_mat('Shutter', (0.35, 0.33, 0.30), rough=0.5, metal=0.7, noise_scale=1, dirt=0.5, rust=0.5),
    rubble=weathered('Rubble', (0.40, 0.37, 0.33), 'concrete', rough=1.0),
    rebar=node_mat('Rebar', (0.22, 0.12, 0.07), rough=0.8, metal=0.6, noise_scale=3, dirt=0.4),
    marquee=node_mat('Marquee', (0.85, 0.80, 0.65), rough=0.5, noise_scale=1, dirt=0.35, rust=0.2,
                     emit=(1.0, 0.85, 0.55), emit_strength=0.0),
    asphalt=node_mat('Asphalt', (0.12, 0.12, 0.12), rough=0.95, noise_scale=0.2, dirt=0.4),
)
ML = list(M.values()); MI = {k: i for i, k in enumerate(M)}
SIGNS = [MI['sign_red'], MI['sign_teal'], MI['sign_cream'], MI['sign_orange']]

bm = bmesh.new()
def RT(ax, deg): return Matrix.Rotation(math.radians(deg), 4, ax)
def pile(cx, cy, r, n, zmax=2.0, mat=None):
    for _ in range(n):
        a = random.uniform(0, 2 * math.pi); d = r * math.sqrt(random.random())
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        h = zmax * (1 - d / r) ** 1.5
        s_ = random.uniform(0.25, 1.1)
        box(bm, (x, y, max(h * random.uniform(0.3, 1.0), s_ * 0.25)), (s_, s_ * random.uniform(0.5, 1.2), s_ * random.uniform(0.3, 0.7)),
            mat if mat is not None else random.choice([MI['rubble'], MI['rubble'], MI['concrete'], MI['brick']]),
            RT('Z', random.uniform(0, 180)) @ RT('X', random.uniform(-35, 35)) @ RT('Y', random.uniform(-35, 35)))
def rebar(p, direction, n=5, spread=1.2, L=1.2):
    d = Vector(direction).normalized(); side = d.cross(Vector((0, 0, 1)))
    if side.length < 0.1: side = Vector((1, 0, 0))
    side.normalize()
    for i in range(n):
        o = Vector(p) + side * (spread * (i / max(n - 1, 1) - 0.5))
        bend = Vector((random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(-.5, .1)))
        mid = o + d * L * 0.5; tip = o + d * L + bend
        bar(bm, o, mid, 0.025, MI['rebar']); bar(bm, mid, tip, 0.025, MI['rebar'])
# ---------- slabs ----------
box(bm, (0, 0, -0.15), (2 * HX, 2 * HY, 0.3), MI['tile'])                       # ground floor
def ring_slab(z, t, ix, iy, mat, hole_skip=None):
    # rectangle frame between the outer walls and an inner opening (ix, iy); kept inside the walls
    hx, hy = HX - 0.45, HY - 0.45
    box(bm, (0, (hy + iy) / 2, z), (2 * hx, hy - iy, t), mat)
    box(bm, (0, -(hy + iy) / 2, z), (2 * hx, hy - iy, t), mat)
    box(bm, ((hx + ix) / 2, 0, z), (hx - ix, 2 * iy, t), mat)
    box(bm, (-(hx + ix) / 2, 0, z), (hx - ix, 2 * iy, t), mat)
# upper gallery slab; a north section pancaked down onto the ground floor in the quake
_hx, _hy = HX - 0.45, HY - 0.45; _ix, _iy = SX - GW, SY - GW
PX0, PX1 = -13.0, -4.0
box(bm, (0, -(_hy + _iy) / 2, F1), (2 * _hx, _hy - _iy, 0.4), MI['concrete'])
box(bm, ((_hx + _ix) / 2, 0, F1), (_hx - _ix, 2 * _iy, 0.4), MI['concrete'])
box(bm, (-(_hx + _ix) / 2, 0, F1), (_hx - _ix, 2 * _iy, 0.4), MI['concrete'])
box(bm, ((-_hx + PX0) / 2, (_hy + _iy) / 2, F1), (PX0 + _hx, _hy - _iy, 0.4), MI['concrete'])
box(bm, ((PX1 + _hx) / 2, (_hy + _iy) / 2, F1), (_hx - PX1, _hy - _iy, 0.4), MI['concrete'])
# dropped section: wall side still caught at ~3 m, atrium edge on the floor
_dy = _hy - _iy
box(bm, ((PX0 + PX1) / 2, (_hy + _iy) / 2, 1.9), (PX1 - PX0 - 0.3, _dy / math.cos(math.radians(30)), 0.4), MI['concrete'], RT('X', -30) @ RT('Y', 4))
rebar(((PX0 + PX1) / 2, _iy + 0.1, F1 - 0.1), (0, -0.3, -1), n=7, spread=PX1 - PX0 - 1, L=1.5)
rebar((PX0 + 0.1, (_hy + _iy) / 2, F1), (1, 0, -0.6), n=4, spread=_dy - 0.6, L=1.0)
pile((PX0 + PX1) / 2, _iy - 1.2, 3.5, 30, 1.2)
# roof: inside the walls, NE corner collapsed
hx, hy = HX - 0.45, HY - 0.45
HX0, HX1 = 12.0, 19.0     # second quake hole in the south roof, east of the entrance
box(bm, ((-hx + HX0) / 2, -(hy + SY) / 2, ROOF), (HX0 + hx, hy - SY, 0.5), MI['concrete'])           # south strip, west part
box(bm, ((HX1 + hx) / 2, -(hy + SY) / 2, ROOF), (hx - HX1, hy - SY, 0.5), MI['concrete'])            # south strip, east part
box(bm, ((HX0 + HX1) / 2, -(hy + SY) / 2, (ROOF + F1) / 2 + 0.3), (HX1 - HX0 - 0.4, (hy - SY) * 1.05, 0.5), MI['concrete'], RT('Y', 38) @ RT('X', 5))
rebar((HX0 + 0.1, -(hy + SY) / 2, ROOF), (1, 0, -0.4), n=5, spread=hy - SY - 1, L=1.0)
rebar((HX1 - 0.1, -(hy + SY) / 2, ROOF), (-1, 0, -0.2), n=5, spread=hy - SY - 1, L=0.9)

box(bm, (-(hx + SX) / 2, SY / 2, ROOF), (hx - SX, SY, 0.5), MI['concrete'])          # west end, north half
# west end, south half: snapped at mid-span, both halves hanging into the shops (V-collapse)
_wx = (hx - SX)
box(bm, (-SX - _wx * 0.25, -SY / 2, ROOF - 1.6), (_wx * 0.52, SY - 0.4, 0.5), MI['concrete'], RT('Y', 24) @ RT('X', 3))
box(bm, (-hx + _wx * 0.25, -SY / 2, ROOF - 1.9), (_wx * 0.52, SY - 0.4, 0.5), MI['concrete'], RT('Y', -27) @ RT('X', -2))
rebar((-SX - 0.2, -SY / 2, ROOF), (-1, 0, -0.5), n=6, spread=SY - 1, L=1.1)
pile(-(hx + SX) / 2, -SY / 2, 5.0, 40, 2.2)
box(bm, ((hx + SX) / 2, -SY / 2, ROOF), (hx - SX, SY, 0.5), MI['concrete'])          # east end, south half
box(bm, (-(hx - SX) / 2 + 0.0 - SX / 2 + SX / 2, (hy + SY) / 2, ROOF), (hx + SX, hy - SY, 0.5), MI['concrete'])  # north strip, west of the hole
# NE: one fallen roof slab leaning into the shops
box(bm, (SX + 6, SY + 5, 6.0), (11, 9, 0.5), MI['concrete'], Matrix.Rotation(math.radians(28), 4, 'Y') @ Matrix.Rotation(math.radians(-8), 4, 'X'))
for k in range(26):
    x = random.uniform(SX + 1, HX - 1); y = random.uniform(SY + 1, HY - 1)
    s = random.uniform(0.6, 2.2)
    box(bm, (x, y, s * 0.3), (s, s * random.uniform(0.6, 1.2), s * 0.6), MI['rubble'],
        Matrix.Rotation(random.uniform(0, 3), 4, 'Z') @ Matrix.Rotation(random.uniform(-0.4, 0.4), 4, 'X'))

# ---------- outer walls ----------
T = 0.5
PANEL = 4.0
def _panels(a0, a1):
    n = max(1, round((a1 - a0) / PANEL)); return [(a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n) for i in range(n)]
def _top(z1, top_band):
    # ragged parapet: some panels lost their top course in the quake
    return z1 - (random.choice([0, 0, 0, 0.4, 0.8, 1.1]) if top_band else 0)
def wall_x(y, x0, x1, z0, z1, mat):
    top = z1 >= ROOF + 1.0
    for a, b in _panels(x0, x1):
        zt = _top(z1, top)
        if zt <= z0 + 0.05: continue
        box(bm, ((a + b) / 2, y + random.uniform(-0.03, 0.03), (z0 + zt) / 2), (b - a - 0.02, T, zt - z0), mat, RT('Y', random.uniform(-0.4, 0.4)))
def wall_y(x, y0, y1, z0, z1, mat):
    top = z1 >= ROOF + 1.0
    for a, b in _panels(y0, y1):
        zt = _top(z1, top)
        if zt <= z0 + 0.05: continue
        box(bm, (x + random.uniform(-0.03, 0.03), (a + b) / 2, (z0 + zt) / 2), (T, b - a - 0.02, zt - z0), mat, RT('X', random.uniform(-0.4, 0.4)))
# north + east + west: brick lower, concrete band, brick upper, parapet
for z0, z1, mat in [(0, 4.2, MI['brick']), (4.2, 5.6, MI['concrete']), (5.6, ROOF, MI['brick']), (ROOF, ROOF + 1.2, MI['concrete'])]:
    wall_x(HY - T / 2, -HX, HX if z1 <= F1 + 1 else SX + 2, z0, z1, mat)   # NE upper wall has fallen
    wall_y(HX - T / 2, -HY, HY if z1 <= F1 + 1 else SY, z0, z1, mat)
    wall_y(-HX + T / 2, -HY, HY, z0, z1, mat)
# the NE upper walls fell outward: big brick sheets lying on the ground outside, plus spill
box(bm, (SX + 8, HY + 2.6, 0.5), (11, 4.6, 0.5), MI['brick'], RT('X', 8) @ RT('Z', 4))
box(bm, (HX + 2.4, SY + 4.5, 0.6), (4.2, 8, 0.5), MI['brick'], RT('Y', -10) @ RT('Z', -6))
pile(SX + 10, HY + 1.5, 4.0, 26, 1.4); pile(HX + 1.5, SY + 6, 3.5, 20, 1.2)
rebar((SX + 2, HY - 0.3, F1 + 1.0), (0.2, 1, 0.3), n=5, spread=2, L=1.0)
# west wall: a vertical shear crack, upper panel shifted outward
box(bm, (-HX - 0.2, -4.0, 7.8), (T, 4.0, 4.6), MI['brick'], RT('X', 2.5) @ RT('Y', -3))# south face: entrance portal at x 0, Vault 971 service door at DOOR_X, display windows between
PORTAL = 5.0
segs = []
xcur = -HX
for (a, b) in [(-PORTAL, PORTAL), (DOOR_X - 1.6, DOOR_X + 1.6)]:
    segs.append((xcur, a)); xcur = b
segs.append((xcur, HX))
for (a, b) in segs:
    wall_x(-HY + T / 2, a, b, 3.6, 5.6, MI['concrete'])
    wall_x(-HY + T / 2, a, b, 5.6, ROOF, MI['brick'])
    wall_x(-HY + T / 2, a, b, ROOF, ROOF + 1.2, MI['concrete'])
    # ground floor display windows with piers
    n = max(1, int((b - a) / 4.5))
    for i in range(n + 1):
        x = a + (b - a) * i / n
        box(bm, (x, -HY + T / 2, 1.8), (0.7, T + 0.1, 3.6), MI['concrete'])
    for i in range(n):
        x0 = a + (b - a) * i / n; x1 = a + (b - a) * (i + 1) / n
        if random.random() < 0.45:
            box(bm, ((x0 + x1) / 2, -HY + 0.4, 1.9), (x1 - x0 - 0.8, 0.06, 3.0), MI['shutter'] if random.random() < 0.4 else MI['glass'])
        box(bm, ((x0 + x1) / 2, -HY + 3.0, 1.8), (x1 - x0, 0.2, 3.6), MI['dark'])
# entrance portal: tall glass, canopy, columns
box(bm, (0, -HY + 0.3, ROOF / 2), (2 * PORTAL, 0.1, ROOF - 0.6), MI['glass'])
for x in (-PORTAL, -PORTAL / 2, 0, PORTAL / 2, PORTAL):
    box(bm, (x, -HY + 0.3, ROOF / 2), (0.25, 0.3, ROOF), MI['steel'])
for z in (3.2, 6.6):
    box(bm, (0, -HY + 0.3, z), (2 * PORTAL, 0.3, 0.2), MI['steel'])
# canopy: west column held, east column buckled, so the slab slopes down to the east (still walkable under the west half)
box(bm, (0, -HY - 3.0, 3.15), (2 * PORTAL + 4, 6.0, 0.35), MI['concrete'], RT('Y', 9))
box(bm, (-PORTAL - 1.5, -HY - 5.6, 2.0), (0.4, 0.4, 4.0), MI['steel'])
box(bm, (PORTAL + 1.5, -HY - 5.6, 0.9), (0.4, 0.4, 1.8), MI['steel'], RT('Y', 25))
pile(PORTAL + 2.5, -HY - 4.0, 2.2, 12, 0.8)
# Vault 971 service doorway (recessed portal, door ref sits inside it)
box(bm, (DOOR_X, -HY + T / 2, 4.3), (3.6, T + 0.4, 1.4), MI['concrete'])
for sx_ in (-1, 1):
    box(bm, (DOOR_X + sx_ * 1.75, -HY + T / 2, 1.8), (0.5, T + 0.4, 3.6), MI['concrete'])
box(bm, (DOOR_X, -HY + 2.5, 1.8), (3.2, 0.2, 3.6), MI['dark'])
box(bm, (DOOR_X, -HY + 1.4, 0.05), (3.2, 2.6, 0.1), MI['concrete'])

# ---------- shopfronts round the atrium, two floors ----------
def shopfronts(axis, sgn, length, z0):
    n = int(length / 5.0)
    for i in range(n):
        t0 = -length / 2 + length * i / n; t1 = -length / 2 + length * (i + 1) / n; tc = (t0 + t1) / 2
        if axis == 'x':
            line = sgn * SY
            P = lambda t, d, z: (t, line + sgn * d, z); S = lambda a, b, c: (a, b, c)
        else:
            line = sgn * SX
            P = lambda t, d, z: (line + sgn * d, t, z); S = lambda a, b, c: (b, a, c)
        box(bm, P(t0, 0, z0 + 2.4), S(0.5, 0.6, 4.8), MI['paintwall'])                # pier
        rr_ = random.random()
        if rr_ < 0.18:   # sign band dropped at one end
            ang = random.choice([-1, 1]) * random.uniform(8, 18)
            box(bm, P(tc, -0.15, z0 + 3.9), S(t1 - t0, 0.5, 1.2), random.choice(SIGNS), RT('Y' if axis == 'x' else 'X', ang))
        elif rr_ > 0.06:
            box(bm, P(tc, 0, z0 + 4.2), S(t1 - t0, 0.5, 1.2), random.choice(SIGNS))
        # (missing sign band on the rest: torn off)
        box(bm, P(tc, 3.5, z0 + 2.4), S(t1 - t0, 0.2, 4.8), MI['dark'])               # dark interior
        box(bm, P(t0, 1.75, z0 + 2.4), S(0.2, 3.5, 4.8), MI['paintwall'])             # partition
        r = random.random()
        if r < 0.35:
            box(bm, P(tc, 0.1, z0 + 1.8), S(t1 - t0 - 0.5, 0.08, 3.6), MI['shutter'])
        elif r < 0.55:
            box(bm, P(tc, 0.1, z0 + 1.8), S(t1 - t0 - 0.5, 0.04, 3.6), MI['glass'])
        if r > 0.85:   # spilled stock / debris in front
            box(bm, P(tc + random.uniform(-1, 1), -0.8, z0 + 0.3), S(1.4, 1.0, 0.6), MI['rubble'])
for z0 in (0.0, F1 + 0.2):
    shopfronts('x', 1, 2 * SX, z0); shopfronts('x', -1, 2 * SX, z0)
    shopfronts('y', 1, 2 * SY, z0); shopfronts('y', -1, 2 * SY, z0)
# south mall entrance passage through the south shops
box(bm, (0, -(HY + SY) / 2, 0.02), (2 * PORTAL, HY - SY, 0.04), MI['tile'])

# gallery railings
def rail(p0, p1):
    bar(bm, (p0[0], p0[1], F1 + 1.2), (p1[0], p1[1], F1 + 1.2), 0.08, MI['steel'])
    L = (Vector(p1) - Vector(p0)).length; n = int(L / 1.5)
    for i in range(n + 1):
        q = Vector(p0).lerp(Vector(p1), i / max(n, 1))
        bar(bm, (q.x, q.y, F1 + 0.2), (q.x, q.y, F1 + 1.2), 0.05, MI['steel'])
ix, iy = SX - GW, SY - GW
corners = [(-ix, -iy), (ix, -iy), (ix, iy), (-ix, iy)]
for k in range(4):
    a, b = corners[k], corners[(k + 1) % 4]
    if k == 2:   # a broken gap in the north rail
        mid = ((a[0] + b[0]) / 2 + 3, a[1])
        rail(a, mid)
        continue
    rail(a, b)
# escalators (one dead, one broken off)
for sx_ in (-1, 1):
    x = sx_ * (ix - 4)
    box(bm, (x, 0, F1 / 2), (1.4, 9.0, 0.5), MI['steel'], Matrix.Rotation(math.radians(-sx_ * 0) + math.atan2(F1, 9.0) * (1 if sx_ > 0 else -1), 4, 'X'))
    box(bm, (x - 0.8, 0, F1 / 2 + 0.6), (0.15, 9.0, 1.0), MI['steel'], Matrix.Rotation(math.atan2(F1, 9.0) * (1 if sx_ > 0 else -1), 4, 'X'))

# ---------- ice rink ----------
RX, RY = 9.5, 4.6
seg = 40
rv = []
for i in range(seg):
    a = 2 * math.pi * i / seg
    x = RX * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)); y = RY * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))
    rv.append((x, y))
f = bm.faces.new([bm.verts.new((x, y, 0.05)) for x, y in rv]); f.material_index = MI['ice']
for i in range(seg):
    if i in (9, 10, 11): continue          # boards smashed through on one side
    a, b = Vector(rv[i]), Vector(rv[(i + 1) % seg])
    c = (a + b) / 2; d = b - a
    box(bm, (c.x, c.y, 0.55), (d.length + 0.05, 0.15, 1.1), MI['rinkwall'], Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'))

# ---------- barrel-vault skylight over the atrium (broken glass) ----------
R = SY
narch = 13
FALLEN = (8, 9)
xs = [-SX + 2 * SX * i / (narch - 1) for i in range(narch)]
for i in range(narch):
    x = -SX + 2 * SX * i / (narch - 1)
    if i in FALLEN:   # arch lies broken across the atrium floor
        for k in range(3):
            a0 = random.uniform(-1, 1); L_ = random.uniform(4, 7)
            p0 = Vector((x + random.uniform(-1.5, 1.5), random.uniform(-SY + 3, SY - 3), 0.25))
            p1 = p0 + Vector((L_ * math.sin(a0), L_ * math.cos(a0), random.uniform(0, 2.5)))
            bar(bm, p0, p1, 0.22, MI['steel'])
        continue
    prev = None
    for k in range(13):
        a = math.pi * k / 12
        p = (x, -R * math.cos(a), ROOF + 0.3 + R * 0.55 * math.sin(a))
        if prev: bar(bm, prev, p, 0.22, MI['steel'])
        prev = p
for k in range(13):
    a = math.pi * k / 12
    yy, zz = -R * math.cos(a), ROOF + 0.3 + R * 0.55 * math.sin(a)
    bar(bm, (-SX, yy, zz), (xs[FALLEN[0] - 1], yy, zz), 0.12, MI['steel'])
    bar(bm, (xs[FALLEN[-1] + 1], yy, zz), (SX, yy, zz), 0.12, MI['steel'])
    if k % 3 == 0:   # some purlins dangle into the gap
        bar(bm, (xs[FALLEN[0] - 1], yy, zz), (xs[FALLEN[0] - 1] + random.uniform(1, 2.5), yy + random.uniform(-1, 1), zz - random.uniform(2, 4)), 0.12, MI['steel'])
for i in range(narch - 1):
    x0 = -SX + 2 * SX * i / (narch - 1); x1 = -SX + 2 * SX * (i + 1) / (narch - 1)
    for k in range(12):
        if random.random() < 0.45 or i in (FALLEN[0] - 1, FALLEN[0], FALLEN[1]): continue
        a0, a1 = math.pi * k / 12, math.pi * (k + 1) / 12
        p0 = Vector((0, -R * math.cos(a0), ROOF + 0.3 + R * 0.55 * math.sin(a0)))
        p1 = Vector((0, -R * math.cos(a1), ROOF + 0.3 + R * 0.55 * math.sin(a1)))
        c = (p0 + p1) / 2; d = p1 - p0
        box(bm, ((x0 + x1) / 2, c.y, c.z), (x1 - x0 - 0.2, d.length - 0.1, 0.03), MI['glass'],
            Matrix.Rotation(math.atan2(d.z, d.y), 4, 'X'))
# glass shards on the floor
pile((xs[8] + xs[9]) / 2, 0, 4.0, 18, 0.6, MI['glass'])
for k in range(30):
    box(bm, (random.uniform(-ix, ix), random.uniform(-iy, iy), 0.03), (random.uniform(0.3, 1.0), random.uniform(0.3, 0.8), 0.02), MI['glass'],
        Matrix.Rotation(random.uniform(0, 3), 4, 'Z'))

mall = new_obj('LloydCenter', bm, ML)

# ---------- rooftop sign over the entrance ----------
bm = bmesh.new()
box(bm, (0, -HY + 1.5, ROOF + 4.5), (22, 0.5, 4.2), MI['sign_teal'])
box(bm, (0, -HY + 1.6, ROOF + 4.5), (22.8, 0.4, 5.0), MI['steel'])
for x in (-8, -3, 3, 8):
    bar(bm, (x, -HY + 2.2, ROOF + 0.25), (x, -HY + 2.2, ROOF + 2.4), 0.25, MI['steel'])
    bar(bm, (x, -HY + 6.0, ROOF + 0.25), (x, -HY + 2.2, ROOF + 4.0), 0.15, MI['steel'])
# starburst
for k in range(10):
    a = math.pi * 2 * k / 10
    bar(bm, (12.5, -HY + 1.2, ROOF + 6.0), (12.5 + 2.4 * math.cos(a), -HY + 1.2, ROOF + 6.0 + 2.4 * math.sin(a)), 0.18, MI['marquee'])
sign = new_obj('RoofSign', bm, ML)
cu = bpy.data.curves.new('LCText', 'FONT'); cu.body = 'LLOYD CENTER'; cu.size = 3.0; cu.extrude = 0.12; cu.align_x = 'CENTER'
try:
    cu.font = bpy.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
except Exception:
    pass
txt = bpy.data.objects.new('LCText', cu); bpy.context.scene.collection.objects.link(txt)
txt.location = (-0.5, -HY + 1.15, ROOF + 3.4); txt.rotation_euler = (math.radians(90), 0, 0)
cu.materials.append(M['marquee'])

# render-only parking lot
bm = bmesh.new(); box(bm, (0, -HY - 30, -0.06), (160, 120, 0.1), MI['asphalt']); box(bm, (0, 40, -0.06), (160, 60, 0.1), MI['asphalt'])
lot = new_obj('Lot_RENDERONLY', bm, ML)

print('TRIS', tri_count([mall, sign]))
with open(f'{OUT}/lloyd_report.txt', 'w') as fh:
    fh.write(f'Envelope {2*HX:.1f} x {2*HY:.1f} m (5000 x 2700 units), origin footprint centre, z0 ground\n')
    fh.write(f'Vault 971 doorway: local ({DOOR_X*U:.0f}, {(-HY+1.4)*U:.0f}, 0) units, facing south (door ref inside the recess)\n')
    fh.write('Main entrance: south face, centre, 10 m glass portal with canopy\n')
    fh.write('Ice rink: atrium centre, 19 x 9.2 m\n')
    fh.write(f'Triangles: {tri_count([mall, sign])}\n')

setup_render((1280, 720) if QUICK else (1600, 900), 10 if QUICK else 40)
world_sky(0.35, sun_elev=34, sun_rot=200)
sun(34, 200, energy=3.2)
cams = {
    'aerial': camera((52, -62, 42), (0, 0, 4), 32),
    'entrance': camera((-9, -48, 1.8), (0, -HY, 7), 32),
    'atrium': camera((-17, -6.5, 6.8), (6, 2, 2.0), 20),
    'plan': camera((0, 0, 150), (0, 0.001, 0), 30),
    'aerial_sw': camera((-55, -55, 38), (-8, 0, 3), 32),
}
for k in ((os.environ.get('CAMS') or 'aerial').split(',') if QUICK else cams):
    render(cams[k], f'{OUT}/lloyd_{k}.png')
if not QUICK:
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/RC_LloydCenter_v2.blend')
