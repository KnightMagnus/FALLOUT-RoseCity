"""Portlandia: original kneeling copper figure, posed from base-game female body, dress top, hair and hands."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rclib import *
import pose_portlandia as PP
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
FINAL = '--final' in sys.argv; SIM = 1/70; FS = .119
start(); rig = skeleton()
dress = wear('clothes/slinkydress/dressfsequin.nif', rig)
for o in list(dress):
    if 'Outfit_Dress' not in o.name and not o.name.startswith('Dress_Sequin'): dress.remove(o); bpy.data.objects.remove(o)
body = wear(CA + 'femalebody.nif', rig)[0]
rest = wear(CA + 'femalehands.nif', rig) + wear(CA + 'basefemalehead.nif', rig) + wear(CA + 'hair/female/femalehair01.nif', rig) + wear(CA + 'faceparts/femaleeyes.nif', rig)
for o in dress + [body] + rest: weld(o)
# surface used for fitting the gown, built in the rest pose
V = []; F = []
for o in dress + [body]:
    b = len(V); V += [v.co.copy() for v in o.data.vertices]; F += [tuple(b+i for i in p.vertices) for p in o.data.polygons]
bvh = BVHTree.FromPolygons(V, F)
def rad(z, a, cap=24):
    d = Vector((math.sin(a), math.cos(a), 0)); h = bvh.ray_cast(Vector((0, -1, z)) + d*cap, -d); return cap - h[3] if h[0] else 8
collider = body.copy(); collider.data = body.data.copy(); bpy.context.scene.collection.objects.link(collider); collider.name = 'Collider'
kd = KDTree(len(body.data.vertices))
for v in body.data.vertices: kd.insert(v.co, v.index)
kd.balance(); names = {g.index: g.name for g in body.vertex_groups}
def bind(o):
    """Copy skin weights from the nearest body vertex."""
    for v in o.data.vertices:
        for g in body.data.vertices[kd.find(v.co)[1]].groups:
            n = names[g.group]
            if n.startswith('FO4'): continue
            (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index], g.weight, 'REPLACE')
    o.modifiers.new('Arm', 'ARMATURE').object = rig
NA, NR, ZT, ZB = 168, 76, 80.5, 2.5
waist = [rad(79, 2*math.pi*i/NA) for i in range(NA)]; hip = [max(rad(z, 2*math.pi*i/NA) for z in (70, 66, 72)) for i in range(NA)]
bm = bmesh.new(); rows = []
for j in range(NR+1):
    t = j/NR; z = ZT + (ZB-ZT)*t; row = []
    for i in range(NA):
        a = 2*math.pi*i/NA; k = min(t/.16, 1); k = k*k*(3-2*k)
        r = waist[i]*(1-k) + (hip[i]+1.2)*k + .9 + 17*max(0, t-.1)**1.05 + math.sin(a*21 + math.sin(a*3))*(.25 + 1.9*t)
        row.append(bm.verts.new((math.sin(a)*r, math.cos(a)*r - 1, z)))
    rows.append(row)
for a, b in zip(rows, rows[1:]):
    for i in range(NA): bm.faces.new((a[i], b[i], b[(i+1) % NA], a[(i+1) % NA]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); skirt = C.new_obj('Gown', bm); smooth(skirt); bind(skirt)
pin = skirt.vertex_groups.new(name='pin'); pin.add(list(range(NA*4)), 1., 'REPLACE'); pin.add(list(range(NA*4, NA*6)), .4, 'REPLACE')
belt = []
for k in range(2):
    pts = []
    for i in range(97):
        a = 2*math.pi*i/96; r = rad(79.3, a) + 1.5 + .45*math.cos(a*20 + k*math.pi); pts.append((math.sin(a)*r, math.cos(a)*r - 1, 79.3 + .6*math.sin(a*20 + k*math.pi)))
    o = tube('Girdle', pts, .8, 8); bind(o); belt.append(o)
for o in dress: cut(o, lambda v: v.z < 77.5)
cut(body, lambda v: v.z > 79)
# animate rest -> kneel and let the cloth settle
figure = dress + [body, skirt] + belt + rest
for o in figure + [collider, rig]: o.matrix_world = Matrix.Scale(SIM, 4)
def key(fr):
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        for p in ('location', 'rotation_quaternion', 'scale'): pb.keyframe_insert(p, frame=fr)
END = 130; sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, END; sc.render.fps = 24
sc.frame_set(1); key(4); PP.pose(rig); key(60); sc.frame_set(1)
col = collider.modifiers.new('Col', 'COLLISION'); collider.collision.thickness_outer = .012; collider.collision.cloth_friction = 12; collider.hide_render = True
bm = bmesh.new(); C.box(bm, (0, 0, -.1), (6, 6, .2)); floor = C.new_obj('Floor', bm); floor.modifiers.new('Col', 'COLLISION'); floor.collision.thickness_outer = .008; floor.collision.cloth_friction = 15
cl = skirt.modifiers.new('Cloth', 'CLOTH'); s = cl.settings; s.quality = 10; s.mass = .35; s.air_damping = 2
s.tension_stiffness = s.compression_stiffness = 20; s.shear_stiffness = 8; s.bending_stiffness = .25; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1
cl.collision_settings.collision_quality = 4; cl.collision_settings.distance_min = .006; cl.collision_settings.use_self_collision = True; cl.collision_settings.self_distance_min = .004
cl.point_cache.frame_start, cl.point_cache.frame_end = 1, END
for f in range(1, END+1): sc.frame_set(f)
print('SIM done'); upd()
P = lambda b: rig.pose.bones[b].head.copy()
grip = sum((P(f'Arm_Finger{i}{j}.R') for i in (2, 3, 4) for j in (1, 3)), Vector())/6
wrist = P('Arm_Hand.R'); kn = (P('Arm_Finger51.R') - P('Arm_Finger21.R')).normalized(); print('GRIP', grip, wrist, kn)
for o in (dress + [body] + rest):
    o.modifiers.new('S', 'SUBSURF').render_levels = 1; o.modifiers['S'].levels = 1
so = skirt.modifiers.new('T', 'SOLIDIFY'); so.thickness = .5; so.offset = 0
for o in figure: apply(o); o.matrix_world = Matrix.Identity(4); smooth(o)
for o in (collider, floor, rig): bpy.data.objects.remove(o)
# trident, through the closed right hand
ax = Vector((.05, -.06, 1)).normalized(); base = grip - ax*(grip.z/ax.z); Q = Matrix.Translation(base) @ ax.to_track_quat('Z', 'Y').to_matrix().to_4x4()
T = []
T.append(lathe('Shaft', [(.6, 0), (1.5, .4), (1.5, 2.5), (1.0, 4), (1.02, 60), (1.0, 101), (1.7, 102), (1.9, 103.5), (1.4, 105), (1.4, 107), (2.3, 108.5), (2.3, 110.5), (1.2, 112)], 20))
def tine(pts, rr): T.append(tube('Tine', pts, 1., 12, rr))
tine([(0, 0, 109), (0, 0, 122), (0, 0, 131)], [1.15, 1., .75])
for sx in (-1, 1):
    tine([(0, 0, 109.5)] + [(sx*(8.2*math.sin(t*math.pi/2)), 0, 116 - 6.5*math.cos(t*math.pi/2)) for t in [i/8 for i in range(1, 9)]] + [(sx*8.0, 0, 121), (sx*7.5, 0, 127)], [1.1]*9 + [.95, .7])
for x, z in ((0, 130), (-7.5, 126), (7.5, 126)):                             # leaf-shaped barbed points
    bm = bmesh.new(); pr = [(0, 8), (1.3, 4), (2.7, -.6), (.9, .5), (.7, -1)]
    f = [bm.verts.new((x+a, .0, z+b)) for a, b in pr] + [bm.verts.new((x-a, 0, z+b)) for a, b in pr[::-1][:-1]]
    fr = bm.verts.new((x, .9, z+1.6)); bk = bm.verts.new((x, -.9, z+1.6))
    for i in range(len(f)): bm.faces.new((f[i], f[(i+1) % len(f)], fr)); bm.faces.new((f[(i+1) % len(f)], f[i], bk))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); T.append(C.new_obj('Point', bm))
for o in T: o.data.transform(Q)
bm = bmesh.new(); C.box(bm, (3, 4, -3), (86, 92, 6)); C.box(bm, (3, 4, -8), (92, 98, 4)); ledge = C.new_obj('Ledge', bm)
bv = ledge.modifiers.new('B', 'BEVEL'); bv.width = .5; bv.segments = 2; apply(ledge)
asset = figure + T + [ledge]
for o in asset: o.data.transform(Matrix.Scale(FS, 4) @ Matrix.Translation((0, 0, 10)))
# hammered copper going to verdigris
def copper(name, bare):
    g = G(name); p = g.pos(); big = g.noise(p, .45, 7, .62); fine = g.noise(p, 3.2, 8, .7); run = g.noise(p, 1.1, 8, .65, (1, 1, .13))
    ao = g.ao(1.1); pt = g.point()
    m = g.math('ADD', g.math('MULTIPLY', big, .55), g.math('MULTIPLY', run, .45)); m = g.math('ADD', m, g.math('MULTIPLY', g.math('SUBTRACT', fine, .5), .22))
    m = g.math('ADD', m, g.math('MULTIPLY', g.math('SUBTRACT', .75, ao), .22)); m = g.math('SUBTRACT', m, g.math('MULTIPLY', g.ramp(pt, .505, .58), .16))
    ver = g.ramp(m, bare, bare+.09)
    cu = g.mix(g.ramp(fine, .35, .7), (.46, .19, .085), (.20, .082, .042)); vg = g.mix(g.ramp(fine, .35, .68), (.115, .315, .25), (.26, .47, .39)); vg = g.mix(g.math('MULTIPLY', g.ramp(run, .58, .72), .6), vg, (.05, .10, .085))
    h = g.n('ShaderNodeTexVoronoi', {'Vector': p, 'Scale': 4.0}, feature='SMOOTH_F1'); h.inputs['Smoothness'].default_value = .35
    n = g.bump(h.outputs[0], .75, .07); n = g.bump(fine, .25, .02, n)
    return g.out(g.mix(ver, cu, vg), g.mix(ver, (.36,)*3, (.78,)*3), g.math('SUBTRACT', 1., g.math('MULTIPLY', ver, .85)), n)
cm, tm = copper('hammered_copper', .445), copper('trident_copper', .50)
for o in figure: setmat(o, cm)
for o in T: setmat(o, tm)
setmat(ledge, C.node_mat('ledge_stone', (.33, .31, .28), noise_scale=1.2, dirt=.6, bump=.3))
smooth_off = [p for p in ledge.data.polygons]
for p in smooth_off: p.use_smooth = False
person((-6.4, 5.4, 0), 20)
sky(); C.sun(42, 150, 4.2, (1, .92, .80)); ground(0)
cams = {'front': C.camera((-6.5, 28, 4.2), (.6, .8, 8.7), 32, 'front'), 'reach': C.camera((-27.5, 7.5, 3.2), (0, 1.6, 8.8), 32, 'reach'), 'right': C.camera((23, 21, 6.5), (.4, .8, 9.0), 30, 'right'),
        'closeup': C.camera((-7.5, 14, 8.2), (-.2, 2.6, 9.3), 42, 'closeup')}
finish('Portlandia', cams, 128 if FINAL else 24, asset, FINAL)
