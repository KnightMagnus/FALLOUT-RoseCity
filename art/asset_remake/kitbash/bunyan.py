"""Paul Bunyan (Kenton): painted fibreglass lumberjack from base-game male parts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rclib import *
import pose_bunyan as PB
from mathutils.bvhtree import BVHTree
FINAL = '--final' in sys.argv; FS = .185
start(); rig, d = PB.build(); eyes = wear(CA + 'faceparts/maleeyes.nif', rig)
skin, outfit = d['outfit'][0], d['outfit'][1]
if 'Outfit' not in outfit.name: skin, outfit = outfit, skin
cut_islands(outfit, lambda lo, hi, n: lo[2] > 107 and n < 20)                # frayed shoulder threads
head, cap = d['head'][0], d['cap'][0]
for o in (skin, outfit, head, cap, *d['hands'], *eyes): weld(o)
HV = BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices], [tuple(p.vertices) for p in head.data.polygons])
def to_head(o):
    o.vertex_groups.clear(); o.vertex_groups.new(name='HEAD').add(list(range(len(o.data.vertices))), 1., 'REPLACE')
    o.modifiers.clear(); o.modifiers.new('Arm', 'ARMATURE').object = rig
def solid(parts, name, voxel, thick, it=4):
    """Turn hair cards into one sculpted solid."""
    for o in parts:
        o.modifiers.clear()
        if thick: m = o.modifiers.new('S', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
    o = freeze(parts, name); m = o.modifiers.new('R', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    m = o.modifiers.new('Sm', 'SMOOTH'); m.iterations = it; m.factor = .5; m = o.modifiers.new('D', 'DECIMATE'); m.ratio = .35; apply(o); smooth(o); to_head(o); return o
def blob(c, r, strands=0, amp=0.):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=36, radius=1)
    for v in bm.verts:
        a = math.atan2(v.co.x, v.co.y); k = 1 + amp*math.sin(a*strands + 2.2*math.sin(v.co.z*2.5 + a*2)) * (1 - abs(v.co.z)**4)
        tz = v.co.z; taper = 1 - .42*max(0, -tz)**1.5
        v.co = Vector((c[0] + v.co.x*r[0]*k*taper, c[1] + v.co.y*r[1]*k*taper, c[2] + tz*r[2]))
    return C.new_obj('blob', bm)
beard = solid(d['beard'] + [blob((0, 5.0, 112.6), (5.0, 3.9, 6.2), 22, .06)] + [tube('chop', [(s*6.15, 1.6, 123.2), (s*6.2, 2.1, 120.5), (s*5.9, 2.9, 117.8), (s*5.0, 3.9, 115), (s*3.2, 4.8, 112.5)], 1., 12, [.55, .95, 1.35, 1.9, 2.4]) for s in (-1, 1)] +
              [tube('stache', [(s*.1, 8.2, 119.3), (s*1.1, 8.2, 119.35), (s*2.3, 7.7, 118.8), (s*3.4, 6.9, 117.7), (s*4.2, 6.1, 116.3), (s*4.6, 5.6, 115)], 1., 12, [.75, 1.0, 1.1, 1.0, .75, .35]) for s in (-1, 1)], 'Beard', .2, .3)
hair = d['hair'][0]; cut(hair, lambda v: v.z > 120.5 or v.y > 3.5); hair = solid([hair], 'Hair', .25, .4)
brows = []
for s in (-1, 1):
    pts = []
    for i in range(9):
        x = s*(1.1 + i*.42); z = 124.95 + .55*math.sin(i/8*math.pi) - i*.04; h = HV.ray_cast(Vector((x, 14, z)), Vector((0, -1, 0))); pts.append(h[0] + Vector((0, .12, 0)))
    o = tube('Brow', pts, .42, 8, [.55, .9, 1, 1.05, 1, .9, .8, .65, .4]); to_head(o); brows.append(o)
# buffalo-check coordinates follow the cloth: torso wraps the body, sleeves run along the arm
ra = outfit.data.attributes['rest'].data; uvs = outfit.data.uv_layers[0].data; pl = outfit.data.uv_layers.new(name='plaid').data
A = Vector((12.7, -3.8, 105.2)); AX = (Vector((38.1, 7.7, 84.0)) - A).normalized(); E1 = AX.cross(Vector((0, 0, 1))).normalized(); E2 = AX.cross(E1)
cls = []
for p in outfit.data.polygons:
    rs = [Vector(ra[v].vector) for v in p.vertices]; c = sum(rs, Vector())/len(rs); u = sum(uvs[l].uv.x for l in p.loop_indices)/p.loop_total; v = 1 - sum(uvs[l].uv.y for l in p.loop_indices)/p.loop_total
    boots = c.z < 16 and .325 < u < .6 and .2 < v < .6 or c.z < 13
    pants = not boots and c.z < 76 and v > .425 and u < .765 and not (u > .57 and v < .478 + (u-.576)*.34)
    cls.append(2 if boots else 1 if pants else 0)
    q = Vector((abs(c.x), c.y, c.z)) - A; sleeve = q.dot(AX) > 5.2 and abs(c.x) > 16.5; first = None
    for l, r in zip(p.loop_indices, rs):
        if sleeve:
            q = Vector((abs(r.x), r.y, r.z)) - A; a = math.atan2(q.dot(E1), q.dot(E2)); w = 6.2; k = q.dot(AX)
        else: a = math.atan2(r.x, r.y + 1); w = 13.; k = r.z
        if first is None: first = a
        while a - first > math.pi: a -= 2*math.pi
        while a - first < -math.pi: a += 2*math.pi
        pl[l].uv = (a*w, k)
CLS = cls
hands = d['hands']; pv = [rig.pose.bones[f'Arm_Finger{i}{j}.{s}'].head for s in 'LR' for i in (2, 3, 4, 5) for j in (1, 2, 3)]
low = min(v.z for v in pv); ctr = sum((Vector(v) for v in pv), Vector())/len(pv); print('HANDS low', low, 'ctr', ctr)
fig = [skin, outfit, head, cap, beard, hair] + brows + hands + eyes
setm = {}
for o in (skin, outfit, head, cap, *hands):
    m = o.modifiers.new('S', 'SUBSURF'); m.levels = m.render_levels = 1
# ---- paint ----
def painted(name, col, nm=None, chip=.64, rough=.42, strength=1., shade=None, fade=.34):
    """Glossy colour coat over pale fibreglass: chips, hairline crazing, grime runs, sun fade."""
    g = G(name); p = g.pos(); col = col(g) if callable(col) else col
    f = g.noise(p, .35, 5); c = g.mix(g.math('MULTIPLY', g.ramp(f, .42, .75), fade), col, (.55, .50, .44))
    if shade: l = g.n('ShaderNodeRGBToBW', {0: g.img(shade).outputs[0]}).outputs[0]; l = g.ramp(l, .0, .30); c = g.mix(.30, c, g.mix(1., c, g.n('ShaderNodeCombineColor', {0: l, 1: l, 2: l}).outputs[0], 'MULTIPLY'))
    run = g.noise(p, 1.5, 8, .65, (1, 1, .10)); c = g.mix(g.math('MULTIPLY', g.ramp(run, .50, .70), .62), c, (.045, .04, .032)); c = g.mix(g.math('MULTIPLY', g.math('SUBTRACT', 1., g.ao(.9)), .7), c, (.03, .027, .022))
    k = g.math('ADD', g.math('MULTIPLY', g.noise(p, .9, 4), .5), g.math('MULTIPLY', g.noise(p, 4.5, 9, .7), .5)); k = g.math('ADD', k, g.math('MULTIPLY', g.ramp(g.point(), .51, .60), .07))
    ch = g.ramp(k, chip-.045, chip-.037); deep = g.ramp(k, chip-.015, chip-.007); c = g.mix(ch, c, (.60, .56, .46)); c = g.mix(deep, c, (.33, .25, .14))
    n = g.nmap(nm, strength) if nm else None; n = g.bump(g.math('SUBTRACT', 1., ch), .5, .03, n)
    return g.out(c, g.mix(ch, (rough,)*3, (.85,)*3), 0., n)
def check(g):
    uv = g.n('ShaderNodeUVMap', uv_map='plaid').outputs[0]; x = g.n('ShaderNodeSeparateXYZ', {0: uv}); W = 5.2
    a, b = (g.math('GREATER_THAN', g.math('PINGPONG', x.outputs[i], W), W/2) for i in (0, 1)); s = g.math('ADD', a, b)
    return g.mix(g.math('GREATER_THAN', s, 1.5), g.mix(g.math('GREATER_THAN', s, .5), (.56, .022, .018), (.20, .010, .010)), (.012, .011, .011))
WC = 'clothes/wastelandcommon/wastelandcommon_n.dds'; BH = 'actors/character/basehumanmale/'
has = lambda r: r if os.path.exists(os.path.join(SRC, 'textures', *r.split('/'))) else None
print('HEADTEX', [f for f in os.listdir(os.path.join(SRC, 'textures/actors/character/basehumanmale'))])
def axe_col(g):
    x = g.n('ShaderNodeSeparateXYZ', {0: g.pos()}).outputs[0]; a = g.math('ABSOLUTE', x)            # red cheeks, bare bright edges
    return g.mix(g.math('GREATER_THAN', a, 2.35), (.36, .022, .016), (.27, .28, .285))
M = dict(shirt=painted('paint_plaid', check, WC), jeans=painted('paint_jeans', (.045, .115, .30), WC, .645), boots=painted('paint_boots', (.085, .036, .016), WC, .66, .35), skin=painted('paint_skin', (.60, .315, .20), None, .67, .4),
         face=painted('paint_face', (.60, .315, .20), has(BH + 'basemalehead_n.dds'), .675, .4, .8, has(BH + 'basemalehead_d.dds')), beard=painted('paint_beard', (.060, .024, .009), None, .78, .55, fade=.05), cap=painted('paint_cap', (.50, .025, .02), None, .66),
         eye=painted('paint_eye', (.75, .73, .68), None, .9, .2), pupil=painted('paint_pupil', (.02, .03, .05), None, .9, .15), steel=painted('paint_steel', axe_col, None, .625, .4, fade=.12), wood=painted('paint_haft', (.50, .27, .075), None, .64))
def strands(m):
    nt = m.node_tree; 
    g = G.__new__(G); g.m = m; g.nt = nt; g.p = nt.nodes['Principled BSDF']; b = g.p.inputs['Normal'].links[0].from_socket
    n = g.noise(g.pos(), 5.5, 4, .6, (1, 1, .16)); g.set(g.p.inputs['Normal'], g.bump(n, .9, .10, b))
strands(M['beard'])
outfit.data.materials.clear()
for k in ('shirt', 'jeans', 'boots'): outfit.data.materials.append(M[k])
for p, c in zip(outfit.data.polygons, CLS): p.material_index = c
setmat(skin, M['skin']); setmat(head, M['face']); setmat(cap, M['cap']); setmat(beard, M['beard']); setmat(hair, M['beard'])
for o in hands: setmat(o, M['skin'])
for o in brows: setmat(o, M['beard'])
for o in eyes: setmat(o, M['eye'])
for o in fig: apply(o); smooth(o)
for e in list(eyes):                                                         # painted irises
    vs = [v.co for v in e.data.vertices]
    for s in (-1, 1):
        side = [v for v in vs if v.x*s > 0]; f = max(side, key=lambda v: v.y); cx = sum(v.x for v in side)/len(side); cz = sum(v.z for v in side)/len(side)
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1, matrix=Matrix.Translation((cx, f.y-.10, cz)) @ Matrix.Diagonal((.62, .22, .62, 1))); o = C.new_obj('Iris', bm, [M['pupil']]); smooth(o); fig.append(o)
bpy.data.objects.remove(rig)
# ---- axe: double-bit head under the hands, haft planted between the boots ----
top = low - 1.6; ax, ay, hz = 0., ctr.y, top - 5.0; axe = []
haft = lathe('Haft', [(1.2, 0), (2.5, .6), (2.7, 2.5), (2.0, 6), (1.65, 14), (1.6, 40), (1.75, hz-8), (1.9, hz-4), (1.9, top+.5), (1.3, top+.9)], 24); haft.data.transform(Matrix.Translation((ax, ay, 0)) @ Matrix.Diagonal((.85, 1.1, 1, 1))); setmat(haft, M['wood']); axe.append(haft)
bm = bmesh.new(); NS, NT = 14, 14
for sx in (-1, 1):
    for face in (-1, 1):
        g_ = []
        for i in range(NS+1):
            s = i/NS; hh = 4.6 - 1.1*math.sin(s*math.pi*.8) + 5.2*s**2.2; th = 2.3*(1-s)**.8 + .10; row = []
            for j in range(NT+1):
                t = 2*j/NT - 1; x = s*(15.5 + 2.2*(1-t*t)*s); row.append(bm.verts.new((ax + sx*x, ay + face*th*(1 - .25*abs(t)**4), hz + t*hh)))
            g_.append(row)
        for i in range(NS):
            for j in range(NT): bm.faces.new((g_[i][j], g_[i+1][j], g_[i+1][j+1], g_[i][j+1]))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.02)
be = [e for e in bm.edges if e.is_boundary]; bmesh.ops.bridge_loops(bm, edges=be) if False else None
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = C.new_obj('AxeHead', bm, [M['steel']]); sd = o.modifiers.new('S', 'SOLIDIFY'); sd.thickness = .25; apply(o); smooth(o); axe.append(o)
cap_ = []
for z in (-1, 1):                                                            # closing strips top and bottom
    bm = bmesh.new(); L = []
    for k in range(-NS, NS+1):
        s = abs(k)/NS; hh = 4.6 - 1.1*math.sin(s*math.pi*.8) + 5.2*s**2.2; th = (2.3*(1-s)**.8 + .10)*.75; x = (1 if k >= 0 else -1)*s*15.5; L.append([bm.verts.new((ax+x, ay+f*th, hz + z*hh)) for f in (-1, 1)])
    for a, b in zip(L, L[1:]): bm.faces.new((a[0], b[0], b[1], a[1]))
    axe.append(C.new_obj('AxeEdge', bm, [M['steel']]))
bulk = Matrix.Diagonal((1.12, 1.10, 1, 1))                                    # stockier build, as roadside giants have
for o in fig + axe: o.data.transform(bulk)
bm = bmesh.new(); C.box(bm, (0, 9, -2.5), (62, 56, 5)); C.box(bm, (0, 9, -6.5), (70, 64, 3)); base = C.new_obj('Plinth', bm, [C.node_mat('plinth_concrete', (.36, .35, .33), noise_scale=1.5, dirt=.6, bump=.3)])
bv = base.modifiers.new('B', 'BEVEL'); bv.width = .5; bv.segments = 2; apply(base)
asset = fig + axe + [base]
for o in asset: o.data.transform(Matrix.Scale(FS, 4) @ Matrix.Translation((0, 0, 8)))
person((-5.5, 9.5, 0), 15)
sky(); C.sun(40, 150, 4.2, (1, .92, .80)); ground(0)
cams = {'front': C.camera((-4, 42, 3.0), (0, 1, 13.2), 33, 'front'), 'angle': C.camera((-28, 31, 5), (0, 1, 12.9), 31, 'angle'), 'low': C.camera((17, 22, 2.0), (0, 1, 14.5), 24, 'low'), 'closeup': C.camera((-7, 21, 19), (0, 2, 20), 42, 'closeup')}
finish('PaulBunyan', cams, 128 if FINAL else 24, asset, FINAL)
