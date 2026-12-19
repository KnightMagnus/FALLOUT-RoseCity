"""Shared helpers: NIF import, retarget to one skeleton, posing, materials, studio."""
import bpy, os, sys, math, bmesh
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import common as C
from mathutils import Vector, Matrix, Quaternion
PC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SRC = os.path.join(PC, 'src'); OUT = os.path.join(PC, 'renders')
CA = 'actors/character/characterassets/'

def start():
    C.reset(); bpy.ops.preferences.addon_enable(module='io_scene_nifly')

def nif(rel):
    """Import a nif; returns (render meshes, armature). Collision and markers are removed."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.pynifly(filepath=os.path.join(SRC, 'meshes', *rel.split('/')))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    arm = next((o for o in new if o.type == 'ARMATURE'), None)
    ms = [o for o in new if o.type == 'MESH' and not o.name.startswith(('bhk', 'BSB'))]
    for o in ms:
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
    for o in new:
        if o not in ms and o is not arm: bpy.data.objects.remove(o)
    return ms, arm

def skeleton():
    ms, arm = nif(CA + 'skeleton.nif')
    for o in ms: bpy.data.objects.remove(o)
    arm.parent = None; arm.name = 'Rig'
    return arm

def wear(rel, rig, rename=None):
    ms, arm = nif(rel)
    for o in ms:
        for m in list(o.modifiers): o.modifiers.remove(m)
        bake(o)
        a = o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT')
        for v in o.data.vertices: a.data[v.index].vector = v.co
        o.modifiers.new('Arm', 'ARMATURE').object = rig
        if rename: o.name = rename
    if arm: bpy.data.objects.remove(arm)
    return ms

def bake(o):
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)

def upd(): bpy.context.view_layer.update()
def head(rig, b): return rig.pose.bones[b].head.copy()

def rot(rig, bone, axis, deg, pivot=None):
    """Rotate a pose bone (and children) about an armature-space axis through its head."""
    pb = rig.pose.bones[bone]; p = pivot or pb.head.copy()
    q = axis if isinstance(axis, Quaternion) else Quaternion(Vector(axis).normalized(), math.radians(deg))
    pb.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ pb.matrix
    upd()

def aim(rig, bone, end, target):
    h = head(rig, bone); cur = head(rig, end) - h
    rot(rig, bone, cur.rotation_difference(Vector(target) - h), 0)

def ik(rig, up, lo, end, target, pole):
    """Analytic two-bone IK in armature space; pole = direction the joint bends toward."""
    a = head(rig, up); t = Vector(target)
    l1 = (head(rig, lo) - a).length; l2 = (head(rig, end) - head(rig, lo)).length
    d = t - a; L = min(d.length, (l1 + l2) * .998); dn = d.normalized()
    x = (l1*l1 - l2*l2 + L*L) / (2*L); h = math.sqrt(max(l1*l1 - x*x, 0))
    p = Vector(pole); p = (p - dn * p.dot(dn)).normalized()
    aim(rig, up, lo, a + dn * x + p * h); aim(rig, lo, end, a + dn * L)

def curl(rig, side, degs=(35, 45, 35), thumb=20):
    """Close the fingers by rotating each joint about its own local knuckle axis."""
    for f in range(2, 6):
        for j, d in enumerate(degs, 1):
            b = f'Arm_Finger{f}{j}.{side}'; nxt = f'Arm_Finger{f}{j+1}.{side}'
            kn = head(rig, f'Arm_Finger51.{side}') - head(rig, f'Arm_Finger21.{side}')
            rot(rig, b, kn, d if side == 'L' else -d)

def freeze(objs, name):
    """Apply all modifiers and join into one mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.clear(); o.data = me
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    objs[0].name = name
    return objs[0]

def apply(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.clear(); o.data = me

def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True

def orient(rig, side, fwd, index_to_pinky):
    """Turn a hand so fingers point along fwd with the knuckle line along index_to_pinky."""
    def fr(f, k):
        f = Vector(f).normalized(); k = Vector(k); k = (k - f * k.dot(f)).normalized()
        return Matrix((f, k, f.cross(k))).transposed()
    h = head(rig, f'Arm_Hand.{side}')
    cur = fr(head(rig, f'Arm_Finger31.{side}') - h, head(rig, f'Arm_Finger51.{side}') - head(rig, f'Arm_Finger21.{side}'))
    rot(rig, f'Arm_Hand.{side}', (fr(fwd, index_to_pinky) @ cur.transposed()).to_quaternion(), 0)

def move(rig, bone, to):
    pb = rig.pose.bones[bone]; pb.matrix = Matrix.Translation(Vector(to) - pb.head) @ pb.matrix; upd()

def clay_views(objs, prefix, views, res=(700, 900), target=(0, 10, 60), scale=150):
    m = C.node_mat('clay', (.55, .5, .45), bump=0, dirt=0)
    for o in objs: setmat(o, m); smooth(o)
    C.world_sky(.4); C.sun(45, 150, 3.5); C.setup_render(res, 16)
    for n, d in views.items():
        t = Vector(target); c = C.camera(t + Vector(d).normalized() * 400, t, name=n)
        c.data.type = 'ORTHO'; c.data.ortho_scale = scale; C.render(c, f'{prefix}_{n}.png')
VIEWS = {'front': (0, 1, .1), 'q': (.8, 1, .25), 'side': (-1, .25, .1)}

# ---------- mesh helpers ----------
def weld(o, d=.002):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bm.to_mesh(o.data); bm.free(); smooth(o)

def cut(o, fn):
    """Delete vertices whose rest position satisfies fn(co)."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if fn(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free()

def cut_islands(o, fn):
    """Delete connected islands where fn(lo, hi, count) is true."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []
    for v0 in bm.verts:
        if v0 in seen: continue
        st = [v0]; seen.add(v0); isl = []
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        lo = [min(v.co[i] for v in isl) for i in range(3)]; hi = [max(v.co[i] for v in isl) for i in range(3)]
        if fn(lo, hi, len(isl)): kill += isl
    bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free()

def lathe(name, prof, segs=48, axis='Z'):
    """prof = [(radius, height)...]"""
    bm = bmesh.new(); rings = []
    for r, h in prof:
        ring = []
        for i in range(segs):
            a = 2*math.pi*i/segs; p = (r*math.cos(a), r*math.sin(a), h)
            if axis == 'Y': p = (p[0], h, p[1])
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs): bm.faces.new((a[i], a[(i+1) % segs], b[(i+1) % segs], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = C.new_obj(name, bm); smooth(o); return o

def tube(name, pts, r, segs=12, radii=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = max(1, segs//4); cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for i, p in enumerate(pts): sp.points[i].co = (*p, 1); sp.points[i].radius = radii[i] if radii else 1
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); upd()
    me = bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); smooth(o); return o

def tris(objs):
    n = 0
    for o in objs:
        if o.type == 'MESH': o.data.calc_loop_triangles(); n += len(o.data.loop_triangles)
    return n

# ---------- shader helpers ----------
class G:
    """Tiny node-graph builder."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.nt = s.m.node_tree; s.p = s.nt.nodes['Principled BSDF']
    def n(s, t, ins={}, **kw):
        x = s.nt.nodes.new(t)
        for k, v in kw.items(): setattr(x, k, v)
        for k, v in ins.items(): s.set(x.inputs[k], v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif sock.type == 'RGBA' and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0., c=None):
        x = s.n('ShaderNodeMath', {0: a, 1: b}, operation=op)
        if c is not None: s.set(x.inputs[2], c)
        return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def ramp(s, v, lo, hi):
        return s.n('ShaderNodeMapRange', {0: v, 1: lo, 2: hi}, clamp=True).outputs[0]
    def noise(s, vec, scale, detail=6, rough=.6, stretch=None):
        if stretch: vec = s.n('ShaderNodeMapping', {'Vector': vec, 'Scale': stretch}).outputs[0]
        return s.n('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def point(s): return s.n('ShaderNodeNewGeometry').outputs['Pointiness']
    def ao(s, d): return s.n('ShaderNodeAmbientOcclusion', {'Distance': d}, samples=8).outputs['AO']
    def img(s, rel, data=False):
        im = bpy.data.images.load(os.path.join(SRC, 'textures', *rel.split('/')), check_existing=True)
        if data: im.colorspace_settings.name = 'Non-Color'
        return s.n('ShaderNodeTexImage', image=im)
    def nmap(s, rel, strength=1):
        """DirectX two-channel normal map: flip green, rebuild blue."""
        x = s.n('ShaderNodeSeparateColor', {0: s.img(rel, True).outputs[0]})
        c = s.n('ShaderNodeCombineColor', {0: x.outputs[0], 1: s.math('SUBTRACT', 1., x.outputs[1]), 2: 1.})
        return s.n('ShaderNodeNormalMap', {'Color': c.outputs[0], 'Strength': strength}).outputs[0]
    def bump(s, h, strength, dist, normal=None):
        x = s.n('ShaderNodeBump', {'Height': h, 'Strength': strength, 'Distance': dist})
        if normal: s.set(x.inputs['Normal'], normal)
        return x.outputs[0]
    def out(s, col, rough, metal=0., normal=None, alpha=None):
        s.set(s.p.inputs['Base Color'], col); s.set(s.p.inputs['Roughness'], rough); s.set(s.p.inputs['Metallic'], metal)
        if normal: s.set(s.p.inputs['Normal'], normal)
        if alpha is not None: s.set(s.p.inputs['Alpha'], alpha)
        return s.m

def ground(z=0, col=(.16, .155, .14), haze=(.50, .55, .60), near=60, far=900, scale=.35):
    g = G('ground'); p = g.pos(); n = g.noise(p, scale, 10, .65); n2 = g.noise(p, scale*.07, 4)
    c = g.mix(g.ramp(n, .4, .7), col, tuple(x*.45 for x in col)); c = g.mix(g.ramp(n2, .45, .65), c, tuple(a*b for a, b in zip(col, (.75, .95, .6))))
    g.out(c, .9, 0., g.bump(n, .5, .05))
    d = g.n('ShaderNodeCameraData').outputs['View Distance']
    em = g.n('ShaderNodeEmission', {'Color': haze}); mx = g.n('ShaderNodeMixShader', {0: g.ramp(d, near, far), 1: g.p.outputs[0], 2: em.outputs[0]})
    g.nt.links.new(mx.outputs[0], g.nt.nodes['Material Output'].inputs['Surface'])
    bm = bmesh.new(); C.box(bm, (0, 0, z-.5), (8000, 8000, 1)); return C.new_obj('Ground', bm, [g.m])

def sky(top=(.28, .38, .50), hor=(.62, .66, .68), strength=1.):
    """Plain overcast gradient; keeps the horizon the same colour as the ground haze."""
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; N = nt.nodes
    tc = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); mr = N.new('ShaderNodeMapRange'); mr.inputs[2].default_value = .55
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 7
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 4)
    a = N.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.inputs[6].default_value = (*hor, 1); a.inputs[7].default_value = (*top, 1)
    b = N.new('ShaderNodeMix'); b.data_type = 'RGBA'; b.inputs[7].default_value = (.78, .78, .76, 1)
    r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .48; r.inputs[2].default_value = .75; r.inputs[4].default_value = .6
    L = nt.links.new
    L(tc.outputs['Generated'], sp.inputs[0]); L(sp.outputs[2], mr.inputs[0]); L(mr.outputs[0], a.inputs[0]); L(tc.outputs['Generated'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], r.inputs[0])
    L(a.outputs[2], b.inputs[6]); L(r.outputs[0], b.inputs[0]); L(b.outputs[2], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = strength

def person(loc, rotz=0):
    """1.8 m base-game mannequin, for scale."""
    ms, _ = nif('setdressing/mannequin/malemannequin1.nif')
    m = C.node_mat('scale_figure', (.5, .2, .08), bump=0, dirt=0)
    for o in ms:
        bake(o); setmat(o, m); smooth(o)
        o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rotz), 4, 'Z') @ Matrix.Scale(1.8/127, 4)
    return ms

def finish(name, cams, samples, asset, final, extra=''):
    """Render every camera, save the .blend and a stats file."""
    C.setup_render((1600, 900), samples); s = bpy.context.scene; s.view_settings.exposure = 0
    lo = Vector([min((o.matrix_world @ Vector(b))[i] for o in asset for b in o.bound_box) for i in range(3)])
    hi = Vector([max((o.matrix_world @ Vector(b))[i] for o in asset for b in o.bound_box) for i in range(3)])
    st = f'{name}: {tris(asset)} triangles, size {hi.x-lo.x:.1f} x {hi.y-lo.y:.1f} x {hi.z-lo.z:.1f} m {extra}'; print('STATS', st)
    if not final: s.render.resolution_percentage = 60
    only = os.environ.get('CAMS')
    for n, c in cams.items():
        if only and n not in only.split(','): continue
        for l in bpy.data.objects:
            if l.name.startswith('only_'): l.hide_render = l.name != 'only_' + n
        C.render(c, os.path.join(OUT if final else os.environ['PREV'], f'{name.lower()}_{n}.png'))
    if final:
        open(os.path.join(OUT, f'{name.lower()}_stats.txt'), 'w').write(st + '\n')
        bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f'RC_{name}_v2.blend'), compress=True)
