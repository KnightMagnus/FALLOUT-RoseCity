"""Render exported NIFs (read back from disk, with their DDS) beside the installed ones.
args: out.png az el rel [rel...]. '@rel' is read from the installed Data; '+rel' adds to the previous cell.
env: EQ=1 every cell scaled to the same size, ZOOM, OFF=x,z, PX, SUN, SKY"""
import bpy, sys, os, math, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); EXP = os.path.abspath(os.path.join(HERE, '..', '..', 'export'))
DATA = r'C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data'
sys.path.insert(0, os.path.join(os.environ['APPDATA'], r'Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly'))
import logging; logging.disable(50)
from pyn.pynifly import NifFile
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, az, el, rels = a[0], float(a[1]), float(a[2]), a[3:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; S = .01; cache = {}


def mat(sh, inst, alpha):
    tx = {k: v for k, v in sh.textures.items() if v}; d = tx.get('Diffuse', ''); two = bool(sh.properties.Shader_Flags_2 & 0x10)
    key = (d, tx.get('Normal'), tx.get('Glow'), inst, two, alpha)
    if key in cache: return cache[key]
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; N = nt.nodes.new; L = nt.links.new
    vc = N('ShaderNodeVertexColor'); vc.layer_name = 'C'; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
    L(vc.outputs[0], mx.inputs[7]); mx.inputs[6].default_value = (.75, .75, .75, 1); L(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .7
    def im(rel, data=False):
        if inst or not rel: return None
        f = os.path.join(EXP, rel) if rel.lower().startswith('textures') else os.path.join(EXP, 'Textures', rel)
        if not os.path.exists(f):
            if 'rosecity' in rel.lower(): print('MISSING', rel)
            return None
        n = N('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True)
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n
    n, b, s, g = im(d), im(tx.get("Normal"), True), im(tx.get("Specular"), True), im(tx.get("Glow"))
    def one_minus(sock): x = N('ShaderNodeMath'); x.operation = 'SUBTRACT'; x.inputs[0].default_value = 1; L(sock, x.inputs[1]); return x.outputs[0]
    if n: L(n.outputs[0], mx.inputs[6])
    if b:
        sp, cb, nm = N('ShaderNodeSeparateColor'), N('ShaderNodeCombineColor'), N('ShaderNodeNormalMap'); L(b.outputs[0], sp.inputs[0]); L(sp.outputs[0], cb.inputs[0])
        L(one_minus(sp.outputs[1]), cb.inputs[1]); cb.inputs[2].default_value = 1; L(cb.outputs[0], nm.inputs['Color']); L(nm.outputs[0], p.inputs['Normal'])
    if s: sp = N('ShaderNodeSeparateColor'); L(s.outputs[0], sp.inputs[0]); L(one_minus(sp.outputs[1]), p.inputs['Roughness'])
    if g: L(g.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 2
    if alpha == 'const': p.inputs['Alpha'].default_value = .5
    elif alpha and n: L(n.outputs[1], p.inputs['Alpha'])
    elif not two and not inst:                               # single-sided: show the game's back-face culling
        geo, tr, ms = N('ShaderNodeNewGeometry'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader'); L(geo.outputs['Backfacing'], ms.inputs[0]); L(p.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2]); L(ms.outputs[0], nt.nodes['Material Output'].inputs[0])
    cache[key] = m; return m


cells = []
for rel in rels:
    add = rel.startswith('+'); rel = rel.lstrip('+'); inst = rel.startswith('@'); rel = rel.lstrip('@')
    f = NifFile(os.path.join(DATA if inst else EXP, 'Meshes', 'RoseCity', rel.replace('/', os.sep) + '.nif')); lo = np.full(3, 1e9); hi = -lo; obs = []; nt = 0
    for s in f.shapes:
        tr = s.global_transform; v = np.array(s.verts) * tr.scale @ np.array([list(r) for r in tr.rotation]).T + np.array(list(tr.translation)); t = np.array(s.tris); nt += len(t)
        lo = np.minimum(lo, v.min(0)); hi = np.maximum(hi, v.max(0)); me = bpy.data.meshes.new('q'); me.from_pydata((v * S).tolist(), [], t.tolist())
        L = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', L); uv = np.array(s.uvs, np.float32); uv[:, 1] = 1 - uv[:, 1]; me.uv_layers.new(name='U').data.foreach_set('uv', uv[L].ravel())
        c = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); cc = np.array(s.colors, np.float32) if s.colors else np.ones((len(v), 4), np.float32); c.data.foreach_set('color', cc.ravel())
        me.normals_split_custom_set_from_vertices(np.array(s.normals).tolist()); al = s.alpha_property; alpha = None
        if al: alpha = 'tex' if al.properties.threshold or 'lume' in s.textures.get('Diffuse', '') or 'Paint' in s.textures.get('Diffuse', '') else 'const'
        me.materials.append(mat(s.shader, inst, alpha)); o = bpy.data.objects.new('q', me); sc.collection.objects.link(o); obs.append(o)
    print('QA', rel, 'INSTALLED' if inst else '', nt, 'shapes', len(f.shapes), lo.round().tolist(), hi.round().tolist())
    if add: c = cells[-1]; c[0].extend(obs); c[1] = np.minimum(c[1], lo); c[2] = np.maximum(c[2], hi)
    else: cells.append([obs, lo, hi])
r = max(np.linalg.norm(c[2] - c[1]) for c in cells) * S; A, E = math.radians(az), math.radians(el)
d = Vector((math.sin(A) * math.cos(E), -math.cos(A) * math.cos(E), math.sin(E))); rt = Vector((math.cos(A), math.sin(A), 0)); gap = float(os.environ.get('GAP', '.95'))
for i, (obs, lo, hi) in enumerate(cells):
    k = r / (np.linalg.norm(hi - lo) * S) if os.environ.get('EQ') else 1; c = Vector(((lo + hi) / 2 * S * k).tolist())
    for o in obs: o.scale = (k,) * 3; o.location = rt * r * gap * i - c
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.55, .62, .7, 1); bg.inputs[1].default_value = float(os.environ.get('SKY', '.7'))
l = bpy.data.lights.new('s', 'SUN'); l.energy = float(os.environ.get('SUN', '3.2')); lt = bpy.data.objects.new('s', l); sc.collection.objects.link(lt); lt.rotation_euler = (math.radians(50), 0, A + math.radians(35))
n = len(cells); z = float(os.environ.get('ZOOM', '1')); W = r * gap * n / z; H = r * .8 / z; cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = max(W, H); cd.clip_end = 1e5
co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); off = [float(v) for v in os.environ.get('OFF', '0,0').split(',')]
t = rt * r * gap * (n - 1) / 2 + rt * off[0] * r + Vector((0, 0, off[1] * r)); co.location = t + d * r * 6; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
PX = int(os.environ.get('PX', '1500')); sc.render.resolution_x = PX; sc.render.resolution_y = int(min(PX, PX * H / W)); sc.render.engine = 'CYCLES'
cp = bpy.context.preferences.addons['cycles'].preferences; cp.compute_device_type = 'OPTIX'; cp.refresh_devices()
for dv in cp.devices: dv.use = dv.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
