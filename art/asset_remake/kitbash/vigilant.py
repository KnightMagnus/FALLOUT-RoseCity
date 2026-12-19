"""The Vigilant: Brotherhood airship built from base-game Prydwen exterior sections."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rclib import *
from mathutils.bvhtree import BVHTree
import random
FINAL = '--final' in sys.argv; SC = .8175/70; P = 'interiors/prydwen/'
start(); asset = []; mats = {}
TINT = {'hull': ((1.12, .98, .72), .55), 'canvas': ((.95, .42, .20), .9), 'fin': ((.9, .86, .76), 1.), 'plain': ((1., .95, .85), .25)}
def mat(tex, kind):
    if (tex, kind) in mats: return mats[tex, kind]
    g = G(f'{tex}_{kind}'); t = f'{P}{tex}'; tint, f = TINT[kind]
    d = g.img(t + '_d.dds').outputs[0]
    lum = g.n('ShaderNodeRGBToBW', {0: d}).outputs[0]; gray = g.n('ShaderNodeCombineColor', {0: lum, 1: lum, 2: lum}).outputs[0]
    
    if kind == 'canvas': gray = g.mix(1., gray, (1.2, 1.2, 1.2), 'MULTIPLY')
    c = g.mix(1., g.mix(f, d, gray), tint, 'MULTIPLY')
    if 'tail' in tex:                                                        # red rudders become cream with worn paint
        sc = g.n('ShaderNodeSeparateColor', {0: d}); red = g.ramp(g.math('SUBTRACT', sc.outputs[0], g.math('MULTIPLY', sc.outputs[1], 1.6)), .005, .03)
        c = g.mix(red, c, g.mix(1., gray, (6.5, 5.9, 4.7), 'MULTIPLY'))
    p = g.pos(); run = g.noise(p, .5, 8, .7, (1, 1, .12)); c = g.mix(g.math('MULTIPLY', g.ramp(run, .56, .72), .55), c, (.09, .045, .025))
    if os.path.exists(os.path.join(SRC, 'textures', *(t + '_s.dds').split('/'))):
        sp = g.n('ShaderNodeSeparateColor', {0: g.img(t + '_s.dds', True).outputs[0]}); rough = g.math('SUBTRACT', .95, g.math('MULTIPLY', sp.outputs[1], .6))
    else: rough = .6
    mats[tex, kind] = g.out(c, rough, 0. if kind == 'canvas' else .35, g.nmap(t + '_n.dds')); return g.m
def put(n, y, dz=0, xf=None, kind=None):
    ms, _ = nif(P + n + '.nif'); r = []
    for o in ms:
        im = [x.image.name.lower() for m in o.data.materials if m for x in m.node_tree.nodes if x.type == 'TEX_IMAGE' and x.image and '_d' in x.image.name.lower()]
        for m in list(o.modifiers): o.modifiers.remove(m)
        if not im or 'decal' in im[0]: print('DROP', o.name, im); bpy.data.objects.remove(o); continue
        tex = im[0].split('_d')[0]; bake(o); o.data.transform((xf or Matrix.Identity(4))); o.data.transform(Matrix.Translation((0, y, dz)))
        k = kind or ('canvas' if 'canvas' in tex else 'hull' if 'hull' in tex or 'tail' in tex else 'plain')
        setmat(o, mat(tex, k)); r.append(o); asset.append(o)
    return r
bow = put('prydwenext01', 0)
for o in bow: cut(o, lambda v: v.y < -1502)          # bow gangway, prongs and ring frame removed
put('prydwenext04', 1024)
for n in ('02', '05', '06'): put('prydwenext' + n, 1024)
put('prydwenext09', 2048)
put('prydwenarm01', 0, 0, Matrix.Translation((0, 1330, -1330)) @ Matrix.Scale(.62, 4) @ Matrix.Translation((0, 0, -1180)))
# dorsal radar dome and flank ballast tanks
put('hull/prygasbag01', 0, 0, Matrix.Translation((0, 1030, 985)) @ Matrix.Diagonal((.42, .62, .42, 1)), 'hull')
# mooring cone
hullobjs = [o for o in asset if not any(k in o.data.materials[0].name for k in ('walkway', 'engine', 'details'))]
V = []; F = []
for o in hullobjs:
    b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [tuple(b+i for i in p.vertices) for p in o.data.polygons]
bvh = BVHTree.FromPolygons(V, F)
def radius(y, a):
    d = Vector((math.cos(a), 0, math.sin(a))); h = bvh.ray_cast(Vector((0, y, 0)) + d*2600, -d); return 2600 - h[3] if h[0] else None
print('BOWR', [(y, [round(radius(y, a) or 0) for a in (0, .8, 1.57, 3.9, 4.71)]) for y in (-1554, -1545, -1500, -1400)])
def steel(name, col, metal=.6, rough=.45):
    g = G(name); p = g.pos(); n = g.noise(p, 1.3, 8); c = g.mix(g.ramp(n, .5, .72), col, (.10, .05, .03)); return g.out(c, rough, metal, g.bump(n, .3, .02))
dark, orange, white = steel('cone_steel', (.10, .10, .095)), steel('cone_orange', (.55, .16, .03), .1, .55), steel('cone_white', (.55, .53, .47), .1, .55)
R0 = max(radius(-1545, a) or 0 for a in (.4, 1.2, 2.2, 3.5, 4.4, 5.5)); R0 = R0 if 120 < R0 < 420 else 250
cone = [('ConeSkirt', [(470, -1370), (500, -1385), (492, -1405), (455, -1460), (402, -1512), (R0+50, -1566), (R0+24, -1584), (R0+24, -1600), (R0+2, -1606), (R0*.93, -1690)], dark), ('ConeBand1', [(R0*.93, -1690), (R0*.79, -1790)], orange), ('ConeBand2', [(R0*.79, -1790), (R0*.62, -1890)], white),
        ('ConeBand3', [(R0*.62, -1890), (R0*.44, -1980)], orange), ('ConeNose', [(R0*.44, -1980), (R0*.49, -1986), (R0*.49, -2020), (R0*.30, -2028), (R0*.26, -2100), (R0*.40, -2106), (R0*.40, -2130), (R0*.2, -2136), (R0*.17, -2160), (R0*.25, -2176), (R0*.25, -2196), (R0*.1, -2210)], dark)]
for n, prof, m in cone: o = lathe(n, prof, 40, 'Y'); setmat(o, m); asset.append(o)
for i in range(12):                                                          # bow battens, as on real mooring noses
    a = 2*math.pi*(i+.5)/12; pts = []
    for k in range(9):
        y = -1375 + k*75; r = radius(y, a)
        if r and (not pts or abs(r - pr) < 120): pts.append((math.cos(a)*(r+8), y, math.sin(a)*(r+8))); pr = r
    if len(pts) > 2: o = tube('Batten', pts, 15, 8); setmat(o, dark); asset.append(o)
t = lathe('MooringRing', [(1, 0), (1, .1)], 4); bpy.data.objects.remove(t)
bpy.ops.mesh.primitive_torus_add(major_radius=62, minor_radius=13, major_segments=28, minor_segments=8, location=(0, -2225, -20), rotation=(0, math.pi/2, 0)); o = bpy.context.object; o.name = 'MooringRing'; bake(o); setmat(o, orange); smooth(o); asset.append(o)
# painted name and Brotherhood emblem, projected on to the hull
def paint(name, emblem=False):
    g = G(name); p = g.pos(); w = g.noise(p, .9, 9, .75); w2 = g.noise(p, 3.5, 6, .7, (1, 1, .25))
    a = g.math('MULTIPLY', g.ramp(w, .66, .60), g.ramp(w2, .70, .62))
    if emblem: a = g.math('MULTIPLY', a, g.math('GREATER_THAN', g.img(P + 'prydecal01_d.dds').outputs[1], .5))
    return g.out(g.mix(g.ramp(w, .3, .6), (.74, .70, .60), (.52, .49, .42)), .65, 0., None, a)
pm, em = paint('name_paint'), paint('emblem_paint', True)
def project(o, side):
    bad = []
    for v in o.data.vertices:
        h = bvh.ray_cast(Vector((side*3000, v.co.y, v.co.z)), Vector((-side, 0, 0)))
        if h[0]: v.co = h[0] + h[1]*0 + Vector((side*5, 0, 0)) 
        else: bad.append(v.index)
    if bad: print('UNPROJECTED', o.name, len(bad))
def name_side(side, y0, z0, size):
    cu = bpy.data.curves.new('VIGILANT', 'FONT'); cu.body = 'VIGILANT'; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.12
    cu.font = bpy.data.fonts.load('C:/Windows/Fonts/bahnschrift.ttf'); cu.resolution_u = 4
    o = bpy.data.objects.new('VIGILANT', cu); bpy.context.scene.collection.objects.link(o); upd(); me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
    bm = bmesh.new(); bm.from_mesh(me)
    for k in range(-40, 41):                                                 # slice so the letters follow the hull curve
        for no in ((1, 0, 0), (0, 1, 0)): bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=Vector(no)*k*size*.12, plane_no=no)
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('VIGILANT_' + ('stbd' if side > 0 else 'port'), me); bpy.context.scene.collection.objects.link(o)
    for v in me.vertices: v.co = Vector((0, y0 + side*v.co.x, z0 + v.co.y))
    project(o, side); setmat(o, pm); asset.append(o)
def emblem_side(side, y0, z0, w):
    bm = bmesh.new(); n = 14; uvl = bm.loops.layers.uv.new('UVMap'); h = w*.81/.76
    vs = [[bm.verts.new((0, y0 + side*(i/n-.5)*w, z0 + (j/n-.5)*h)) for i in range(n+1)] for j in range(n+1)]
    for j in range(n):
        for i in range(n):
            f = bm.faces.new((vs[j][i], vs[j][i+1], vs[j+1][i+1], vs[j+1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i+1, j), (i+1, j+1), (i, j+1))): l[uvl].uv = (a/n*.76, b/n*.81)
    o = C.new_obj('Emblem', bm, [em]); project(o, side); asset.append(o)
for s in (-1, 1): name_side(s, 2800, 330, 375); emblem_side(s, -330, -410, 400)
for o in asset: o.matrix_world = Matrix.Scale(SC, 4) @ Matrix.Translation((0, -2470, 0))
upd(); sky(); C.sun(38, 235, 3.6); ground(-75, (.13, .15, .10), (.60, .64, .66), 120, 1500, .05)
l = bpy.data.lights.new('Fill', 'SUN'); l.energy = 1.1; l.angle = 1.; l.color = (.75, .85, 1.); lo = bpy.data.objects.new('Fill', l); bpy.context.scene.collection.objects.link(lo); lo.rotation_euler = (math.radians(125), 0, math.radians(35))
l2 = bpy.data.lights.new('only_below', 'SUN'); l2.energy = 8.; l2.angle = .6; l2.color = (1., .93, .84); o2 = bpy.data.objects.new('only_below', l2); bpy.context.scene.collection.objects.link(o2); o2.rotation_euler = (Vector((0, 0, 0)) - Vector((60, -75, -14))).to_track_quat('-Z', 'Y').to_euler()
cams = {'side': C.camera((-190, 0, -4), (0, 0, -7), 50, 'side'), 'bow': C.camera((-66, -92, 4), (-2, -6, -6), 34, 'bow'), 'below': C.camera((78, -56, -34), (0, 2, -4), 26, 'below')}
finish('Vigilant', cams, 128 if FINAL else 24, asset, FINAL)
