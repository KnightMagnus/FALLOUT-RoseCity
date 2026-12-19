"""Rose City export pipeline (runs inside Blender). Scene scripts -> game NIFs, DDS, BGSM, collision, LOD.
Units: metres inside, x70 on export."""
import re
import bpy, bmesh, os, sys, math, json, hashlib, subprocess, struct, time
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); AR = os.path.dirname(WORK)
ROOT = os.path.dirname(os.path.dirname(AR)); EXP = os.path.join(AR, 'export'); U = 70.0
TMP, CACHE, OUTJ = (os.path.join(HERE, d) for d in ('tmp', 'cache', 'out'))
for d in (TMP, CACHE, OUTJ): os.makedirs(d, exist_ok=True)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.environ['APPDATA'], r'Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly'))
import bgsm
from pyn.pynifly import NifFile, PynBufferTypes, BSXFlags, bhkPhysicsSystem
from pyn.bhk_autopack import pack_shapes
from pyn.bhk_autounpack import CollisionShape, PhysicsProps
from pyn.fo4_havok_materials import material_id
TEXCONV = os.path.join(ROOT, 'tools', 'xEdit', 'Edit Scripts', 'Texconvx64.exe')
HK = 69.99125
CUBE = 'shared/cubemaps/outsideoldtownreflectcube_e.dds'
T0 = time.time()
def env_type(path, scale=1.0):
    """Surfaces with the reflection flag (Shader_Flags_1 & 0x80) must be shader type 1 and carry 6 more bytes (env scale, two bools).
    Left as type 0 the game reads past the end of the material and crashes on load."""
    d = open(path, 'rb').read(); o = d.index(b'\n') + 1; nb = struct.unpack_from('<I', d, o + 9)[0]; o += 17
    for _ in range(4): o += 1 + d[o]
    nt = struct.unpack_from('<H', d, o)[0]; o += 2; T = []
    for _ in range(nt): k = struct.unpack_from('<I', d, o)[0]; T.append(d[o + 4:o + 4 + k]); o += 4 + k
    bt = struct.unpack_from('<%dH' % nb, d, o); so = o + 2 * nb; sz = list(struct.unpack_from('<%dI' % nb, d, so)); e = q = so + 4 * nb; ns = struct.unpack_from('<I', d, q)[0]; q += 8
    for _ in range(ns): q += 4 + struct.unpack_from('<I', d, q)[0]
    q += 4 + 4 * struct.unpack_from('<I', d, q)[0]; mid = d[e:q]; out = []
    for i in range(nb):
        b = d[q:q + sz[i]]; q += sz[i]
        if T[bt[i]] == b'BSLightingShaderProperty':
            x = 4 * struct.unpack_from('<I', b, 8)[0]
            if struct.unpack_from('<I', b)[0] == 0 and struct.unpack_from('<I', b, 16 + x)[0] & 0x80:
                assert len(b) == 140 + x; b = struct.pack('<I', 1) + b[4:] + struct.pack('<f2B', scale, 0, 0); sz[i] += 6
        out.append(b)
    open(path, 'wb').write(d[:so] + struct.pack('<%dI' % nb, *sz) + mid + b''.join(out) + d[q:])

def game_props(blob):
    """Base-game files key a compressed mesh's material table 0xF601; the packer writes 0xF100 (mass properties),
    so the game reads the table as the wrong kind of object and can crash. Polytopes hold mass data and stay as they are."""
    if b'hknpBSMaterialProperties' not in blob or b'hknpCompressedMeshShape\0' not in blob: return blob
    bad, good = b'\x01\0\0\0\x01\0\0\x80' + bytes(8) + b'\x00\xf1\0\0', b'\x01\0\0\0\x01\0\0\x80' + bytes(8) + b'\x01\xf6\0\0'
    assert blob.count(bad) == 1, blob.count(bad); return blob.replace(bad, good)

def log(*a): print('[%5.0fs]' % (time.time() - T0), *a, flush=True)


# ---------------------------------------------------------------- textures
def srgb(x):
    x = np.clip(x, 0, 1); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def save_dds(rel, a, fmt, wrap=False):
    """a: float HxWx(3|4) 0..1, row 0 = bottom (Blender order). rel under Textures\\RoseCity, no extension."""
    h, w = a.shape[:2]
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), a.dtype)], 2)
    b = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1][..., [2, 1, 0, 3]]
    out = os.path.join(EXP, 'Textures', 'RoseCity', os.path.dirname(rel)); os.makedirs(out, exist_ok=True)
    tga = os.path.join(TMP, '%d_%s.tga' % (os.getpid(), os.path.basename(rel)))
    with open(tga, 'wb') as f:
        f.write(struct.pack('<BBBHHBHHHHBB', 0, 0, 2, 0, 0, 0, 0, 0, w, h, 32, 0x28)); f.write(b.tobytes())
    cmd = [TEXCONV, '-nologo', '-y', '-f', fmt, '-o', out] + (['-wrap'] if wrap else []) + (['-sepalpha'] if fmt.startswith('BC3') else []) + [tga]
    r = subprocess.run(cmd, capture_output=True, text=True)
    src = os.path.join(out, os.path.basename(tga)[:-4] + '.DDS'); dst = os.path.join(out, os.path.basename(rel) + '.dds')
    if not os.path.exists(src): raise RuntimeError(r.stdout + r.stderr)
    os.replace(src, dst); os.remove(tga)
    return 'RoseCity/' + rel.replace('\\', '/') + '.dds'


def write_bgsm(rel, **kw):
    p = os.path.join(EXP, 'Materials', 'RoseCity', rel + '.BGSM'); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f: f.write(bgsm.build(**kw))
    return 'Materials\\RoseCity\\' + rel.replace('/', '\\') + '.BGSM'


# ---------------------------------------------------------------- baking
def gpu(samples=8):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; cp = bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type = 'OPTIX'; cp.refresh_devices()
    for d in cp.devices: d.use = d.type == 'OPTIX'
    s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False
    s.render.bake.use_selected_to_active = False


def prin(m): return next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)


def bake(targets, sources, res, kind, samples=4, margin=0, **kw):
    """Bake into one image. kind: a Principled socket name, 'NORMAL' or 'AO'. -> float array, bottom row first."""
    s = bpy.context.scene; s.cycles.samples = samples
    img = bpy.data.images.new('bk', res, res, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    undo = []; tn = []
    if kind not in ('NORMAL', 'AO'):                        # source materials: route the socket to emission
        for m in sources:
            nt = m.node_tree; p = prin(m); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
            old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None
            e = nt.nodes.new('ShaderNodeEmission'); sk = p.inputs[kind]
            if sk.links: nt.links.new(sk.links[0].from_socket, e.inputs['Color'])
            else:
                v = sk.default_value; e.inputs['Color'].default_value = tuple(v)[:3] + (1,) if hasattr(v, '__len__') else (v, v, v, 1)
            if kind == 'Emission Color': e.inputs['Strength'].default_value = 1.0 if p.inputs['Emission Strength'].default_value > .2 else 0.0
            nt.links.new(e.outputs[0], out.inputs['Surface']); undo.append((nt, e, out, old))
    for m in targets:                                       # target materials: active image node
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img
        for x in m.node_tree.nodes: x.select = False
        m.node_tree.nodes.active = n; n.select = True; tn.append((m, n))
    ty = kind if kind in ('NORMAL', 'AO') else 'EMIT'
    k = dict(type=ty, margin=margin, margin_type='EXTEND', use_clear=True, **kw)
    if ty == 'NORMAL': k.update(normal_space='TANGENT', normal_r='POS_X', normal_g='NEG_Y', normal_b='POS_Z')
    bpy.ops.object.bake(**k)
    a = np.empty(res * res * 4, np.float32); img.pixels.foreach_get(a); a = a.reshape(res, res, 4).copy()
    for m, n in tn: m.node_tree.nodes.remove(n)
    for nt, e, out, old in undo:
        nt.nodes.remove(e)
        if old: nt.links.new(old, out.inputs['Surface'])
    bpy.data.images.remove(img); return a


def minfo(m):
    p = prin(m)
    def g(k): return p.inputs[k].default_value
    em = tuple(g('Emission Color'))[:3] if g('Emission Strength') > 0.2 else None
    return dict(name=m.name, metal=g('Metallic'), rough=g('Roughness'), trans=g('Transmission Weight'), alpha=g('Alpha'), emit=em,
                glass=g('Transmission Weight') > .05 or (g('Alpha') < 1 and not p.inputs['Alpha'].links))


def sig(m):
    o = []
    for n in m.node_tree.nodes:
        o.append((n.bl_idname, [(list(i.default_value) if hasattr(i.default_value, '__len__') and not isinstance(i.default_value, str) else i.default_value)
                                for i in n.inputs if hasattr(i, 'default_value')],
                  [(e.position, list(e.color)) for e in n.color_ramp.elements] if n.type == 'VALTORGB' else 0))
    return hashlib.md5(json.dumps(o, default=str).encode()).hexdigest()[:6]


def only(ob):
    for o in list(bpy.data.objects): o.hide_render = o is not ob
    bpy.ops.object.select_all(action='DESELECT'); ob.hide_render = False; ob.hide_viewport = False; ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def compose(base, rough, metal, ao=None):
    """-> diffuse (srgb), spec (R specular, G smoothness)"""
    r, m = rough[..., :1], metal[..., :1]; c = base[..., :3] * (1 - .35 * m)
    if ao is not None: c = c * (.40 + .60 * ao[..., :1])
    sp = np.clip(.12 + .30 * (1 - r) + .45 * m, 0, .95); sm = np.clip((1 - r) * .9 + .05, 0.03, .95)
    return srgb(c), np.concatenate([sp, sm, np.zeros_like(sp)], 2)


def down(a, k):
    h, w, c = a.shape; return a.reshape(h // k, k, w // k, k, c).mean((1, 3))


def tile(m):
    """Bake a procedural material to a wrapping tile. Cached and shared by its settings."""
    nm = ''.join(ch for ch in m.name.split('.')[0] if ch.isalnum()) + '_' + sig(m); jf = os.path.join(CACHE, nm + '.json'); i = minfo(m)
    if os.path.exists(jf):
        with open(jf) as f: return json.load(f)
    ns = next((n.inputs['Scale'].default_value for n in m.node_tree.nodes if n.type == 'TEX_NOISE'), 1.0)
    neon = i['emit'] is not None; T = 2.0 if neon else float(np.clip(5 / ns, 3, 16)); R = 128 if neon else 1024; S = 1.25; L = T * S
    me = bpy.data.meshes.new('pl'); me.from_pydata([(0, 0, 0), (L, 0, 0), (L, 0, L), (0, 0, L)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='U')
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    ob = bpy.data.objects.new('pl', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m); only(ob)
    N = int(R * S)
    def get(k): return bake([m], [m], N, k, 4)
    def wrap(a):
        q = N - R; w = np.linspace(0, 1, q)[None, :, None]; w = w * w * (3 - 2 * w)
        b = a[:, :R].copy(); b[:, :q] = a[:, :q] * w + a[:, R:] * (1 - w)
        c = b[:R].copy(); w = w.transpose(1, 0, 2); c[:q] = b[:q] * w + b[R:] * (1 - w); return c
    base, ro, mt, no = wrap(get('Base Color')), wrap(get('Roughness')), wrap(get('Metallic')), wrap(get('NORMAL'))
    rng = np.random.default_rng(1)
    gr = rng.standard_normal((R, R, 1)) * .6 + np.kron(rng.standard_normal((R // 4, R // 4)), np.ones((4, 4)))[..., None] * .4
    if not neon: base[..., :3] *= 1 + .07 * gr; ro = ro * (1 + .05 * gr)
    d, s = compose(base, ro, mt); n = no[..., :3] * 2 - 1; n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; n = n * .5 + .5
    rel = 'Shared/' + nm; mean = [float(x) for x in d.reshape(-1, 3).mean(0)]
    t = dict(name=nm, T=T, mean=mean, info=i, d=save_dds(rel + '_d', d, 'BC1_UNORM', True), n=save_dds(rel + '_n', n, 'BC5_UNORM', True),
             s=save_dds(rel + '_s', down(s, 2), 'BC5_UNORM', True))
    kw = dict(diffuse=t['d'], normal=t['n'], spec=t['s']); env = 1
    if i['glass']: kw.update(blend=True, alpha=.5, env=CUBE, env_scale=.8, two_sided=True, shadows=False)
    elif i['rough'] < .25 and not neon: kw.update(env=CUBE, env_scale=.8)
    elif i['metal'] >= .75: kw.update(env=CUBE, env_scale=.35)
    else: env = 0
    t['env'] = env
    if neon:
        e = np.array(i['emit']); e = e / e.max(); t['g'] = save_dds(rel + '_g', np.tile(srgb(e), (32, 32, 1)), 'BC1_UNORM')
        t['mean'] = [float(x) for x in srgb(e)]; kw.update(glow=t['g'], emit=tuple(float(x) for x in e), emit_mult=2.5)
    t['bgsm'] = write_bgsm('Shared/' + nm, **kw)
    t['bgsm2'] = t['bgsm'] if i['glass'] else write_bgsm('Shared/' + nm + '_2S', **dict(kw, two_sided=True))
    bpy.data.objects.remove(ob)
    with open(jf, 'w') as f: json.dump(t, f, indent=1)
    log('tile', nm, 'T', round(T, 1)); return t


# ---------------------------------------------------------------- geometry
class Geo:
    """Polygon soup in metres: V, loops L, poly start S, poly size N, material M, object O, uv {name: per loop}."""
    def __init__(s):
        s.V = np.zeros((0, 3)); s.L, s.S, s.N, s.M, s.O = (np.zeros(0, int) for _ in range(5)); s.mats = []; s.names = []; s.uv = {}; s._c = None

    def add_mesh(s, me, M, name, mats):
        n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); M = np.array(M); v = v @ M[:3, :3].T + M[:3, 3]
        l = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', l); k = len(me.polygons)
        st, ln, mi = (np.empty(k, np.int32) for _ in range(3))
        me.polygons.foreach_get('loop_start', st); me.polygons.foreach_get('loop_total', ln); me.polygons.foreach_get('material_index', mi)
        idx = []
        for m in mats:
            if m not in s.mats: s.mats.append(m)
            idx.append(s.mats.index(m))
        idx = np.array(idx or [0]); flip = np.linalg.det(M[:3, :3]) < 0
        rev = np.arange(len(l))
        if flip:
            for a, b in zip(st, ln): rev[a:a + b] = rev[a:a + b][::-1]
            l = l[rev]
        old = len(s.L); s.L = np.r_[s.L, l + len(s.V)]; s.S = np.r_[s.S, st + old]; s.N = np.r_[s.N, ln]; s.M = np.r_[s.M, idx[np.clip(mi, 0, len(idx) - 1)]]
        s.names.append(name); s.O = np.r_[s.O, np.full(k, len(s.names) - 1)]; s.V = np.r_[s.V, v]
        lay = {}; act = next((u.name for u in me.uv_layers if u.active_render), None)
        for u in me.uv_layers:
            a = np.empty(len(l) * 2, np.float32); u.data.foreach_get('uv', a); lay['SRC' if u.name == act else u.name] = a.reshape(-1, 2)[rev]
        for k_ in set(s.uv) | set(lay):
            s.uv[k_] = np.r_[s.uv.get(k_, np.zeros((old, 2))), lay.get(k_, np.zeros((len(l), 2)))]
        s._c = None; return s

    def mi(s, name): return next(i for i, m in enumerate(s.mats) if m.name.split('.')[0] == name)

    def box(s, c, size, mat, taper=1.0, name='added'):
        """Axis-aligned box; taper scales the bottom face."""
        h = np.array(size) / 2; b = len(s.V); o = len(s.L)
        v = np.array([[sx * h[0] * (1 if sz > 0 else taper), sy * h[1] * (1 if sz > 0 else taper), sz * h[2]] for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]) + np.array(c)
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]; m = s.mi(mat) if isinstance(mat, str) else mat
        s.V = np.r_[s.V, v]; s.L = np.r_[s.L, np.array(f).ravel() + b]; s.S = np.r_[s.S, o + 4 * np.arange(6)]; s.N = np.r_[s.N, [4] * 6]; s.M = np.r_[s.M, [m] * 6]
        s.names.append(name); s.O = np.r_[s.O, [len(s.names) - 1] * 6]
        for k in s.uv: s.uv[k] = np.r_[s.uv[k], np.zeros((24, 2))]
        s._c = None; return s

    def weld(s, mm=2):
        """Join loose single-polygon panels that share corners, so a wall or roof made of panels counts as one piece."""
        lab, c = s.comps(); one = np.repeat(c['polys'][lab] <= 2, s.N); v = np.unique(s.L[one]); m = np.arange(len(s.V))
        if len(v):
            _, f, k = np.unique(np.round(s.V[v] * 1000 / mm), axis=0, return_index=True, return_inverse=True); m[v] = v[f][k.ravel()]; s.L = m[s.L]; s._c = None
        return s

    def prism(s, pts, z0, z1, mat, name='added'):
        """Upright prism from a CCW outline (pts) between z0 and z1 (each a number or one per point)."""
        n = len(pts); b = len(s.V); o = len(s.L); p = np.array(pts, float); one = np.ones(n)
        s.V = np.r_[s.V, np.c_[p, one * z0], np.c_[p, one * z1]]; m = s.mi(mat) if isinstance(mat, str) else mat
        f = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
        s.L = np.r_[s.L, np.concatenate(f) + b]; N = np.array([len(x) for x in f]); s.N = np.r_[s.N, N]; s.S = np.r_[s.S, o + np.r_[0, np.cumsum(N)[:-1]]]; s.M = np.r_[s.M, [m] * len(f)]
        s.names.append(name); s.O = np.r_[s.O, [len(s.names) - 1] * len(f)]
        for k in s.uv: s.uv[k] = np.r_[s.uv[k], np.zeros((int(N.sum()), 2))]
        s._c = None; return s

    def areas(s):
        a = np.zeros(len(s.S)); P = s.V[s.L]
        for k in range(1, (s.N.max() - 1) if len(s.N) else 0):
            m = s.N > k + 1; i = s.S[m]; a[m] += np.linalg.norm(np.cross(P[i + k] - P[i], P[i + k + 1] - P[i]), axis=1) / 2
        return a

    def comps(s):
        """Connected pieces -> (label per polygon, dict of per-piece arrays)."""
        if s._c is not None: return s._c
        p = np.arange(len(s.V)); pl = np.repeat(np.arange(len(s.S)), s.N); first = s.L[s.S][pl]
        while True:                                          # min-label propagation with pointer jumping
            q = p.copy(); np.minimum.at(q, first, p[s.L]); np.minimum.at(q, s.L, q[first]); q = np.minimum(q, p); q = q[q]
            if (q == p).all(): break
            p = q
        u, lab = np.unique(p[s.L[s.S]], return_inverse=True); vl = lab[pl]; k = len(u)
        lo = np.full((k, 3), 1e9); hi = -lo; np.minimum.at(lo, vl, s.V[s.L]); np.maximum.at(hi, vl, s.V[s.L])
        mt = np.zeros(k, int); mt[lab] = s.M; ob = np.zeros(k, int); ob[lab] = s.O
        s._c = lab, dict(lo=lo, hi=hi, polys=np.bincount(lab, minlength=k), tris=np.bincount(lab, s.N - 2, k).astype(int), area=np.bincount(lab, s.areas(), k), mat=mt, obj=ob)
        return s._c

    def keep(s, mask):
        ix = np.flatnonzero(mask); l = np.concatenate([np.arange(s.S[i], s.S[i] + s.N[i]) for i in ix]) if len(ix) else np.zeros(0, int)
        for k in s.uv: s.uv[k] = s.uv[k][l]
        used, s.L = np.unique(s.L[l], return_inverse=True); s.V = s.V[used]; s.N = s.N[ix]
        s.S = np.r_[0, np.cumsum(s.N)[:-1]].astype(int) if len(ix) else s.N.copy(); s.M = s.M[ix]; s.O = s.O[ix]; s._c = None; return s

    def drop(s, fn):
        """Remove the connected pieces fn(piece dict) marks."""
        lab, c = s.comps(); k = np.asarray(fn(c), bool); s.keep(~k[lab]); return int(k.sum())

    def xf(s, M): M = np.array(M); s.V = s.V @ M[:3, :3].T + M[:3, 3]; s._c = None; return s
    def scale(s, f): s.V = s.V * np.array(f); s._c = None; return s
    def move(s, d): s.V = s.V + np.array(d); s._c = None; return s
    def rotz(s, deg): return s.xf(Matrix.Rotation(math.radians(deg), 4, 'Z'))

    def remap(s, ax, a, b):
        x = s.V[:, ax]; y = np.interp(x, a, b); y = np.where(x < a[0], x - a[0] + b[0], np.where(x > a[-1], x - a[-1] + b[-1], y))
        s.V[:, ax] = y; s._c = None; return s

    def bounds(s): return [round(float(x) * U, 1) for x in np.r_[s.V.min(0), s.V.max(0)]]
    def ntris(s): return int((s.N - 2).sum())

    def copy(s):
        g = Geo()
        for k in 'VLSNMO': setattr(g, k, getattr(s, k).copy())
        g.mats = list(s.mats); g.names = list(s.names); g.uv = {k: v.copy() for k, v in s.uv.items()}; return g

    def to_obj(s, name='WORK', angle=38):
        """Blender object: outward normals on closed pieces, sharp edges by angle. Sets s.open (per piece)."""
        me = bpy.data.meshes.new(name); me.from_pydata(s.V.tolist(), [], [s.L[a:a + b].tolist() for a, b in zip(s.S, s.N)])
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', s.M.astype(np.int32))
        for k, a in s.uv.items(): me.uv_layers.new(name=k).data.foreach_set('uv', a.ravel().astype(np.float32))
        at = me.attributes.new('pid', 'INT', 'FACE'); at.data.foreach_set('value', np.arange(len(s.S), dtype=np.int32))
        bm = bmesh.new(); bm.from_mesh(me); lab, c = s.comps(); pid = bm.faces.layers.int['pid']; op = np.zeros(len(c['area']), bool)
        for e in bm.edges:
            if len(e.link_faces) == 1: op[lab[e.link_faces[0][pid]]] = True
        bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if not op[lab[f[pid]]]]); vol = np.zeros(len(op))
        for f in bm.faces: vol[lab[f[pid]]] += f.normal.dot(f.calc_center_median() - Vector(c['lo'][lab[f[pid]]])) * f.calc_area()
        bmesh.ops.reverse_faces(bm, faces=[f for f in bm.faces if not op[lab[f[pid]]] and vol[lab[f[pid]]] < 0]); ca = math.radians(angle)
        for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < ca
        for f in bm.faces: f.smooth = True
        bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); s.open = op; return ob


def collect(fn, res_u=None, bevel=None):
    """Join every mesh/curve/text object fn accepts, world transforms applied."""
    for o in bpy.data.objects:
        if o.type in ('CURVE', 'FONT') and fn(o):
            if res_u is not None:
                o.data.resolution_u = res_u
                if o.type == 'CURVE':
                    for sp in o.data.splines: sp.resolution_u = min(sp.resolution_u, res_u)
            if bevel is not None: o.data.bevel_resolution = bevel
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); g = Geo()
    for o in sorted((o for o in bpy.data.objects if o.type in ('MESH', 'CURVE', 'FONT') and fn(o)), key=lambda o: o.name):
        ev = o.evaluated_get(dg); me = ev.to_mesh(preserve_all_data_layers=True, depsgraph=dg); mats = [m.original if m else None for m in me.materials]
        if len(me.polygons): g.add_mesh(me, o.matrix_world, o.name, mats)
        ev.to_mesh_clear()
    return g.keep(np.ones(len(g.S), bool))                    # drops loose vertices too


def ao_corners(V, tri, nrm, rays=24, dist=None):
    """Ambient occlusion per triangle corner, sampled inset from the corner so joints between parts don't blacken it."""
    ext = np.ptp(V, axis=0).max(); dist = dist or float(np.clip(ext * .12, .3, 8)); rc = BVHTree.FromPolygons(V.tolist(), tri.tolist()).ray_cast
    P = V[tri]; c = P.mean(1, keepdims=True); Q = P * .55 + c * .45; out = np.ones((len(tri), 3)); n = nrm.reshape(-1, 3)
    r1 = (np.arange(rays) + .5) / rays; ph = np.arange(rays) * 2.399963; loc = np.stack([np.sqrt(r1) * np.cos(ph), np.sqrt(r1) * np.sin(ph), np.sqrt(1 - r1)], 1)
    a = np.where(np.abs(n[:, :1]) < .7, [[1., 0, 0]], [[0, 1., 0]]); t = np.cross(n, a); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; b = np.cross(n, t)
    O = (Q.reshape(-1, 3) + n * .01).tolist(); out = np.ones(len(O))
    for s in range(0, len(O), 20000):
        e = min(len(O), s + 20000); D = np.einsum('rk,nkj->nrj', loc, np.stack([t[s:e], b[s:e], n[s:e]], 1)).tolist()
        for i in range(s, e):
            o = O[i]; oc = 0.
            for d in D[i - s]:
                h = rc(o, d, dist)[3]
                if h is not None: oc += 1 - h / dist * .6
            out[i] = 1 - oc / rays
    return out.reshape(-1, 3)


def mesh_arrays(ob):
    me = ob.data; me.calc_loop_triangles(); k = len(me.loop_triangles); tv, tl, tp = np.empty(k * 3, np.int32), np.empty(k * 3, np.int32), np.empty(k, np.int32)
    me.loop_triangles.foreach_get('vertices', tv); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('polygon_index', tp)
    cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V)
    mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('material_index', mi); pid = np.arange(len(me.polygons), dtype=np.int32)
    if 'pid' in me.attributes: me.attributes['pid'].data.foreach_get('value', pid)
    V = V.reshape(-1, 3); tv = tv.reshape(-1, 3); P = V[tv]; ok = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-7
    nr = cn.reshape(-1, 3)[tl].reshape(-1, 3, 3); tl = tl.reshape(-1, 3)
    bad = np.einsum('ij,ij->i', np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), nr.sum(1)) < 0    # bow-tie polygons: wind each triangle to its normal
    tv[bad] = tv[bad][:, ::-1]; tl[bad] = tl[bad][:, ::-1]; nr[bad] = nr[bad][:, ::-1]; return V, tv[ok], nr[ok], tl[ok], tp[ok], mi, pid


def loop_uv(ob, name):
    a = np.empty(len(ob.data.loops) * 2, np.float32); ob.data.uv_layers[name].data.foreach_get('uv', a); return a.reshape(-1, 2)


def tile_uv(V, tv, T, comp):
    """World-aligned box mapping at T metres a tile, kept near 0 so half-float UVs stay exact."""
    P = V[tv]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ax = np.abs(fn * np.array([1, 1, 1.001])).argmax(1); sg = np.sign(fn[np.arange(len(fn)), ax]); sg[sg == 0] = 1
    x, y, z = P[..., 0], P[..., 1], P[..., 2]; a = ax[:, None]; s = sg[:, None]
    uv = np.stack([np.where(a == 0, s * y, np.where(a == 1, -s * x, x)), np.where(a == 2, s * y, z)], 2) / T[:, None, None]
    u, k = np.unique(comp * 6 + ax * 2 + (sg > 0), return_inverse=True)
    for c in (0, 1):
        lo = np.full(len(u), 1e9); hi = -lo; np.minimum.at(lo, k, uv[..., c].min(1)); np.maximum.at(hi, k, uv[..., c].max(1)); uv[..., c] -= np.round((lo + hi) / 2)[k][:, None]
    return uv


def avg_ao(ao, tv, nr):
    key = np.c_[tv.reshape(-1), np.round(nr.reshape(-1, 3) * 20)]; _, k = np.unique(key, axis=0, return_inverse=True); k = k.ravel()
    return (np.bincount(k, ao.reshape(-1)) / np.bincount(k))[k].reshape(ao.shape)


# ---------------------------------------------------------------- nif
def write_nif(rel, parts, collision=None, root='BSFadeNode'):
    """parts: [{P (tris,3,3) metres, N, UV (v up), C (tris,3,3), bgsm, tex{}, two, alpha, env}]. rel under Meshes\\RoseCity."""
    path = os.path.join(EXP, 'Meshes', 'RoseCity', rel.replace('/', os.sep) + '.nif'); os.makedirs(os.path.dirname(path), exist_ok=True); name = os.path.basename(rel)
    if os.path.exists(path): os.remove(path)
    nif = NifFile(); nif.initialize('FO4', path, root_type=root, root_name=name); nt = nv = ns = hk = 0
    def f(A): return [tuple(r) for r in A.tolist()]
    for p in parts:
        for a in range(0, len(p['P']), 21000):
            sl = slice(a, a + 21000); n = len(p['P'][sl]) * 3; uv = p['UV'][sl].reshape(n, 2)
            R = np.c_[np.round(p['P'][sl].reshape(n, 3) * U, 3), np.round(p['N'][sl].reshape(n, 3), 2), np.round(np.c_[uv[:, 0], 1 - uv[:, 1]], 5), np.round(p['C'][sl].reshape(n, -1)[:, :3] * 64) / 64]
            q, ix = np.unique(R, axis=0, return_inverse=True); ix = ix.reshape(-1, 3); ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 0] != ix[:, 2])]
            if not len(ix): continue
            assert len(q) < 65000; nn = q[:, 3:6] / (np.linalg.norm(q[:, 3:6], axis=1, keepdims=True) + 1e-9); nv += len(q); nt += len(ix)
            sh = nif.createShapeFromData('%s:%d' % (name, ns), f(q[:, :3]), f(ix), f(q[:, 6:8]), f(nn), use_type=PynBufferTypes.BSTriShapeBufType); ns += 1
            sh.set_colors(f(np.c_[q[:, 8:11], np.ones(len(q))])); s = sh.shader
            if p.get('bgsm'): s.name = p['bgsm']
            for k, v in p['tex'].items(): s.set_texture(k, 'textures\\' + v.replace('/', '\\'))
            pr = s.properties; pr.Shader_Flags_1 = 0x80400201 | (0x80 if p.get('env') else 0); pr.Shader_Flags_2 = 0x81 | 0x20 | (0x10 if p.get('two') else 0)
            if p.get('alpha'): pr.Shader_Flags_2 &= ~1
            sh.save_shader_attributes()
            if p.get('alpha'):
                sh.has_alpha_property = True; ap = sh.alpha_property.properties
                ap.flags, ap.threshold = (0x12ED, 0) if p['alpha'] == 'blend' else (0x12EC, 128); sh.save_alpha_property()
    if collision:
        (cv, cf, one), mat = collision; hk = len(cf); r = nif.rootNode; st = 'polytope' if one else 'compressed_mesh'
        co = r.add_collision(None, flags=0x80, collision_type=PynBufferTypes.bhkNPCollisionObjectBufType, body_id=0)
        cs = CollisionShape(shape_type=st, name='c', transform=None, verts=f(np.asarray(cv) * U / HK), faces=[list(map(int, t)) for t in cf], convex_radius=.01 if one else 0.0,
                            children=[], physics=PhysicsProps(), user_data=material_id(mat))
        ps = bhkPhysicsSystem.New(file=nif, data=game_props(pack_shapes([cs])), parent=co); co.properties.dataID = ps.id; co.properties.bodyID = 0; co.write_properties()
        BSXFlags.New(nif, name='BSX', flags=130, parent=r)
    if root == 'NiNode': nif.rootNode.flags = 14
    nif.save(); env_type(path, max([p.get('env_scale', .8) for p in parts if p.get('env')] + [.35])); return dict(nif='Meshes\\RoseCity\\' + rel.replace('/', '\\') + '.nif', tris=nt, verts=nv, shapes=ns, coll=hk)


# ---------------------------------------------------------------- collision hulls
def hull(P):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in np.asarray(P).tolist()]
    r = bmesh.ops.convex_hull(bm, input=vs, use_existing_faces=False)
    bmesh.ops.delete(bm, geom=list({v for v in r['geom_interior'] + r['geom_unused'] if isinstance(v, bmesh.types.BMVert)}), context='VERTS')
    bmesh.ops.triangulate(bm, faces=bm.faces); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update()
    v = np.array([x.co[:] for x in bm.verts]).reshape(-1, 3); q = np.array([[x.index for x in t.verts] for t in bm.faces]).reshape(-1, 3).astype(int); vol = abs(bm.calc_volume()); bm.free()
    return (v, q, vol) if len(q) >= 4 and vol > 1e-9 else None


def hulls_mesh(hs):
    V, F, b = [], [], 0
    for v, f in hs: V.append(v); F.append(f + b); b += len(v)
    return np.concatenate(V), np.concatenate(F), len(hs) == 1


def collide(g, mind=.45, minlen=.9, cap=260, skip=None, maxtri=9000):
    """One convex hull per sizeable part (boxes, cylinders). A part that is clearly hollow or bent keeps its own triangles."""
    lab, c = g.comps(); d = np.sort(c['hi'] - c['lo'], 1); sc = d[:, 1] * d[:, 2]; ok = (d[:, 1] >= mind) & (d[:, 2] >= minlen)
    for i in np.flatnonzero(ok):
        if minfo(g.mats[c['mat'][i]])['emit'] or (skip and skip(g.names[c['obj'][i]], g.mats[c['mat'][i]].name)): ok[i] = False
    ids = [i for i in np.argsort(-sc) if ok[i]][:cap]; hs = []; n = conc = 0; order = np.argsort(lab, kind='stable'); st = np.searchsorted(lab[order], np.arange(len(sc) + 1))
    for i in ids:
        po = order[st[i]:st[i + 1]]; tr = np.array([[g.L[g.S[p]], g.L[g.S[p] + k], g.L[g.S[p] + k + 1]] for p in po for k in range(1, g.N[p] - 1)])
        u, k = np.unique(tr, return_inverse=True); own = (g.V[u], k.reshape(-1, 3)); h = hull(g.V[u]); A = g.V[tr]
        vol = abs(np.einsum('ij,ij->i', A[:, 0] - A[0, 0], np.cross(A[:, 1] - A[0, 0], A[:, 2] - A[0, 0])).sum() / 6)
        if h is None or (h[2] > 1.35 * vol and h[2] > .05 and len(tr) <= 3500): h = own; conc += 1
        if n + len(h[1]) > maxtri: continue
        n += len(h[1]); hs.append(h[:2])
    log('collision: %d parts, %d tris, %d kept as meshes' % (len(hs), n, conc)); return hulls_mesh(hs) if hs else None


def fib(n):
    i = np.arange(n) + .5; p = np.arccos(1 - 2 * i / n); t = np.pi * (1 + 5 ** .5) * i; return np.stack([np.cos(t) * np.sin(p), np.sin(t) * np.sin(p), np.cos(p)], 1)


def slabs(V, F, cell, kd=26):
    """Convex pieces of one big curved body: cut into grid cells, one hull each."""
    k = np.floor((V[F].mean(1) - V.min(0)) / np.array(cell)).astype(int); u, ix = np.unique(k, axis=0, return_inverse=True); ix = ix.ravel(); hs = []; D = fib(kd)
    for i in range(len(u)):
        P = V[np.unique(F[ix == i])]
        if len(P) < 4 or np.sort(np.ptp(P, axis=0))[0] < .02: continue
        if len(P) > kd: P = P[np.unique((P @ D.T).argmax(0))]
        h = hull(P) if len(P) >= 4 else None
        if h: hs.append(h[:2])
    log('collision pieces', len(hs), 'tris', sum(len(f) for _, f in hs)); return hulls_mesh(hs)


# ---------------------------------------------------------------- LOD
def flat_maps():
    if not os.path.exists(os.path.join(EXP, 'Textures', 'RoseCity', 'Shared', 'LODFlat_s.dds')):
        save_dds('Shared/LODFlat_n', np.tile(np.array([.5, .5, 1.]), (32, 32, 1)), 'BC5_UNORM'); save_dds('Shared/LODFlat_s', np.tile(np.array([.12, .2, 0.]), (32, 32, 1)), 'BC5_UNORM')
    return 'RoseCity/Shared/LODFlat_n.dds', 'RoseCity/Shared/LODFlat_s.dds'


def decim(g, ratio):
    """Collapse-decimate a Geo (keeps materials and UVs)."""
    ob = g.to_obj('dec'); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    for u in me.uv_layers: u.active_render = False
    r = Geo(); r.add_mesh(me, Matrix.Identity(4), 'dec', g.mats)
    if 'SRC' not in g.uv and 'SRC' in r.uv and g.uv: r.uv[list(g.uv)[0]] = r.uv.pop('SRC')
    bpy.data.objects.remove(ob); return r


def merge(a, b):
    r = a.copy(); old = len(r.L); ix = []
    for m in b.mats:
        if m not in r.mats: r.mats.append(m)
        ix.append(r.mats.index(m))
    r.L = np.r_[r.L, b.L + len(r.V)]; r.S = np.r_[r.S, b.S + old]; r.N = np.r_[r.N, b.N]; r.M = np.r_[r.M, np.array(ix, int)[b.M]]; r.O = np.r_[r.O, b.O + len(r.names)]
    r.names += b.names; r.V = np.r_[r.V, b.V]
    for k in set(r.uv) | set(b.uv): r.uv[k] = np.r_[r.uv.get(k, np.zeros((old, 2))), b.uv.get(k, np.zeros((len(b.L), 2)))]
    r._c = None; return r


def reduce(g, target, drop=True):
    """Fewer triangles for distance: simplify curved parts, then leave out the parts too thin or small to read."""
    total = g.ntris()
    if total <= target: return g.copy()
    if not drop:
        r = g
        for _ in range(4):
            if r.ntris() > target * 1.1: r = decim(r, target / r.ntris())
        return r
    g = g.copy().weld()
    lab, c = g.comps(); rich = c['tris'] > 24; a = g.copy().keep(~rich[lab]); r = a
    if rich.any():
        b = decim(g.copy().keep(rich[lab]), max(.02, min(1, target / total * 1.2))); r = merge(a, b) if len(a.S) else b
    for _ in range(3):
        if r.ntris() <= target * 1.05: break
        lab, c = r.comps(); diag = np.linalg.norm(c['hi'] - c['lo'], axis=1) + .01; o = np.argsort(-c['area'] * c['area'] / diag)
        cum = np.cumsum(c['tris'][o]); k = np.zeros(len(o), bool); k[o[cum <= target]] = True; k[o[0]] = True; r.keep(k[lab])
        if r.ntris() > target * 1.2: r = decim(r, target / r.ntris())
    return r


def lods(g, rel, full, levels, colour, tex=None, uvname=None, floor=60, nrm=None, drop=True):
    """colour(mat) -> mean sRGB for a small palette texture, unless tex (atlas texture) and uvname are given."""
    out = []; fn, spc = flat_maps(); nrm = nrm or fn; grp, nm = os.path.split(rel)
    if tex is None:
        img = np.full((128, 128, 3), .4)
        for i, m in enumerate(g.mats[:64]): y, x = divmod(i, 8); img[y * 16:y * 16 + 16, x * 16:x * 16 + 16] = colour(i)
        tex = save_dds('%s/%s_LOD_d' % (grp, nm), img, 'BC1_UNORM')
    for lv, fr in levels:
        r = reduce(g, max(floor, int(full * fr)), drop); ob = r.to_obj('lod'); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); ao = avg_ao(ao_corners(V, tv, nr, 10), tv, nr); m = mi[tp]
        uv = loop_uv(ob, uvname)[tl] if uvname else np.repeat(np.stack([(m % 8 + .5) / 8, (m // 8 + .5) / 8], 1)[:, None], 3, 1)
        C = np.repeat((.55 + .45 * ao)[..., None], 3, 2); op = r.open[r.comps()[0]][pid[tp]]
        parts = [dict(P=V[tv][k], N=nr[k], UV=uv[k], C=C[k], tex=dict(Diffuse=tex, Normal=nrm, Specular=spc), two=t) for t, k in ((False, ~op), (True, op)) if k.any()]
        bpy.data.objects.remove(ob); out.append(write_nif('%s/LOD/%s_LOD%d' % (grp, nm, lv), parts))
    log('LOD', rel, [(o['nif'].split('_')[-1], o['tris']) for o in out]); return out


LV3 = ((4, .25), (8, .10), (16, .03)); LV4 = LV3 + ((32, .02),)


def envelope(g, vox):
    """Watertight skin around a Geo (fills the inside), each face painted with the nearest source material. For far LODs of open-shell kitbashes."""
    import openvdb
    from mathutils.bvhtree import BVHTree
    ob = g.to_obj('env'); V, tv, *_ = mesh_arrays(ob); fm = mesh_arrays(ob)[5][mesh_arrays(ob)[4]]; bpy.data.objects.remove(ob); T = V[tv]; lo = V.min(0) - 3 * vox; n = np.ceil((V.max(0) + 3 * vox - lo) / vox).astype(int); occ = np.zeros(n, bool)
    L = np.maximum(np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.maximum(np.linalg.norm(T[:, 2] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1))); k = np.ceil(L / (vox * .6)).astype(int) + 1
    for q in np.unique(k):
        a, b = np.meshgrid(np.arange(q + 1) / q, np.arange(q + 1) / q); m = a + b <= 1.0001; w = np.stack([1 - a[m] - b[m], a[m], b[m]], 1); P = np.einsum('kj,tjc->tkc', w, T[k == q]).reshape(-1, 3); i = ((P - lo) / vox).astype(int); occ[i[:, 0], i[:, 1], i[:, 2]] = True
    out = np.zeros(n, bool); out[0, 0, 0] = True; c = 0
    while True:                                              # flood the outside
        o = out.copy()
        for ax in range(3):
            for d in (1, -1):
                r = np.roll(out, d, ax); ix = [slice(None)] * 3; ix[ax] = 0 if d == 1 else -1; r[tuple(ix)] = False; o |= r
        o &= ~occ; c2 = int(o.sum())
        if c2 == c: break
        out, c = o, c2
    f = (~out).astype(np.float32)
    for ax in range(3): f = .25 * np.roll(f, 1, ax) + .5 * f + .25 * np.roll(f, -1, ax)
    gr = openvdb.FloatGrid(0.0); gr.copyFromArray(f); p, _, q = gr.convertToPolygons(isovalue=.5, adaptivity=.02); p = (np.asarray(p, float) + .5) * vox + lo
    tri = np.asarray(_).reshape(-1, 3); me = bpy.data.meshes.new('e'); me.from_pydata(p.tolist(), [], [list(map(int, x)) for x in tri] + [list(map(int, x)) for x in q]); r = Geo(); r.add_mesh(me, Matrix.Identity(4), 'env', g.mats); r.SRC = (BVHTree.FromPolygons(V.tolist(), tv.tolist()), fm)
    log('envelope', n.tolist(), r.ntris()); return r


def paint_like(r, src):
    t, fm = src
    for i in range(len(r.S)):
        h = t.find_nearest(Vector(r.V[r.L[r.S[i]:r.S[i] + r.N[i]]].mean(0))); r.M[i] = fm[h[2]] if h[2] is not None else 0
    return r


def env_lods(g, rel, vox, targets, colour):
    """targets: ((level, triangles), ...)"""
    e = envelope(g, vox); out = []
    for lv, t in targets:
        r = e
        for _ in range(6):
            if r.ntris() > t * 1.05: r = decim(r, t / r.ntris())
        src = e.SRC; r = paint_like(r.copy(), src); out += lods(r, rel, r.ntris(), ((lv, 1.0),), colour)
    return out


def sign_lods(g, L, rel, targets, res=1024):
    """Flat signs: simple panels L wearing a straight-on picture of the full sign g."""
    grp, nm = os.path.split(rel); sc = bpy.data.scenes.new('card'); ob = g.to_obj('card'); bpy.context.scene.collection.objects.unlink(ob); sc.collection.objects.link(ob); lo, hi = g.V.min(0), g.V.max(0); w = max(hi[0] - lo[0], hi[2] - lo[2]) * 1.04; cx, cz = (lo[0] + hi[0]) / 2, (lo[2] + hi[2]) / 2
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = w; cd.clip_end = 500; co = bpy.data.objects.new('c', cd); co.location = (cx, lo[1] - 20, cz); co.rotation_euler = (math.pi / 2, 0, 0); sc.collection.objects.link(co); sc.camera = co
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'; sc.cycles.samples = 64; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; wd = bpy.data.worlds.new('w'); wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world = wd
    f = os.path.join(TMP, 'card_%s.png' % nm); sc.render.filepath = f; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(f); a = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(res, res, 4)
    side = {i: np.array(tile(m)['mean']) for i, m in enumerate(g.mats) if i in set(L.M.tolist())}; bg = np.mean(list(side.values()), 0); img = a[..., :3] * a[..., 3:] + bg * (1 - a[..., 3:]); ks = sorted(side); cw = res // max(8, len(ks))
    for j, i in enumerate(ks): img[:16, j * cw:(j + 1) * cw] = side[i]
    tex = save_dds('%s/%s_LODCard_d' % (grp, nm), img, 'BC1_UNORM'); bpy.data.objects.remove(ob); fn, spc = flat_maps(); out = []
    for lv, t in targets:
        r = reduce(L, t, False); ob = r.to_obj('lod'); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); P = V[tv]; fr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fr = -fr[:, 1] > .5 * np.linalg.norm(fr, axis=1); uv = np.stack([(P[..., 0] - cx) / w + .5, (P[..., 2] - cz) / w + .5], 2); m = mi[tp]
        uv[~fr] = np.stack([((np.array([ks.index(x) for x in m]) + .5) * cw / res), np.full(len(m), 8 / res)], 1)[~fr][:, None]; bpy.data.objects.remove(ob)
        out.append(write_nif('%s/LOD/%s_LOD%d' % (grp, nm, lv), [dict(P=P, N=nr, UV=uv, C=np.ones((len(P), 3, 3)), tex=dict(Diffuse=tex, Normal=fn, Specular=spc), two=True)]))
    log('CARD', rel, [(o['nif'].split('_')[-1], o['tris']) for o in out]); return out


def set_lods(rel, new):
    """Swap redone levels into the model's record."""
    p = os.path.join(OUTJ, rel.replace('/', '__') + '.json'); d = json.load(open(p)); m = {l['nif']: l for l in d.get('lod', [])}
    for l in new: m[l['nif']] = dict(nif=l['nif'], tris=l['tris'])
    d['lod'] = sorted(m.values(), key=lambda l: int(re.search(r'LOD(\d+)\.nif', l['nif'])[1])); json.dump(d, open(p, 'w'), indent=1)


# ---------------------------------------------------------------- whole-model exports
def finish(rel, info, g, **extra):
    info.update(bounds=g.bounds() if g else info.get('bounds'), rel=rel, **extra)
    with open(os.path.join(OUTJ, rel.replace('/', '__') + '.json'), 'w') as f: json.dump(info, f, indent=1)
    log('DONE', rel, 'tris', info['tris'], 'shapes', info['shapes'], 'coll', info['coll'], 'bounds', info['bounds']); return info


def export_tiles(g, rel, levels=LV3, coll=True, cmat='Concrete', ckw=None, lod_floor=900, note='', aorays=24, root='BSFadeNode', lodgeo=None):
    """Big hard-surface model: wrapping baked textures at constant density, AO in vertex colour."""
    gpu(); used = sorted(set(g.M.tolist())); tl_ = {i: tile(g.mats[i]) for i in used}
    ob = g.to_obj(); V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); m = mi[tp]; lab = g.comps()[0][pid[tp]]; op = g.open[lab]
    uv = tile_uv(V, tv, np.array([tl_[i]['T'] if i in tl_ else 1 for i in range(len(g.mats))])[m], lab); ao = avg_ao(ao_corners(V, tv, nr, aorays), tv, nr); parts = []
    for i in used:
        t = tl_[i]; em = t['info']['emit']; gl = t['info']['glass']; c = np.ones_like(ao) if em else .42 + .58 * ao
        for two in (False, True):
            k = (m == i) & (op == two)
            if not k.any(): continue
            tx = dict(Diffuse=t['d'], Normal=t['n'], Specular=t['s'])
            if em: tx['Glow'] = t['g']
            if t['env']: tx['EnvMap'] = CUBE
            parts.append(dict(P=V[tv][k], N=nr[k], UV=uv[k], C=np.repeat(c[k][..., None], 3, 2), bgsm=t['bgsm2'] if two else t['bgsm'], tex=tx, two=two or gl, alpha='blend' if gl else None, env=t['env']))
    bpy.data.objects.remove(ob); co = collide(g, **(ckw or {})) if coll else None; info = write_nif(rel, parts, (co, cmat) if co else None, root)
    info['lod'] = [dict(nif=l['nif'], tris=l['tris']) for l in lods(lodgeo or g, rel, info['tris'], levels, lambda i: tl_[i]['mean'] if i in tl_ else [.4] * 3, floor=lod_floor)] if levels else []
    return finish(rel, info, g, mode='tiles', note=note, materials=sorted({p['bgsm'] for p in parts}))


def unwrap(ob, margin=.0015, angle=66):
    me = ob.data; me.uv_layers.new(name='ATLAS'); me.uv_layers.active = me.uv_layers['ATLAS']
    if 'SRC' in me.uv_layers: me.uv_layers['SRC'].active_render = True
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')


def bake_atlas(ob, mats, res, texrel, high=None, ao_dist=1.0, cage=.03, samples=8, spec_res=2, emit_peak=None):
    """Bake the materials on ob (or on `high`, projected) to ob's ATLAS uv. Writes _d _n _s (_g); returns texture paths."""
    gpu(samples); only(ob); kw = {}; tg = [m for m in ob.data.materials if m]
    if high:
        high = high if isinstance(high, list) else [high]
        for h_ in high: h_.hide_render = False; h_.hide_viewport = False; h_.hide_set(False); h_.select_set(True)
        bpy.context.view_layer.objects.active = ob; kw = dict(use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage * 2.5)
    def g(k, s=samples): return bake(tg, mats, res, k, s, 12, uv_layer='ATLAS', **kw)
    base, ro, mt, no = g('Base Color'), g('Roughness'), g('Metallic'), g('NORMAL')
    w = bpy.context.scene.world or bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.light_settings.distance = ao_dist
    e = g('Emission Color')[..., :3] if any(minfo(m)['emit'] for m in mats) else None
    for h_ in high or []: h_.hide_render = True; h_.select_set(False)
    ao = bake(tg, tg, res, 'AO', 48, 12, uv_layer='ATLAS'); d, s = compose(base, ro, mt, ao); t = {}
    t['d'] = save_dds(texrel + '_d', d, 'BC1_UNORM'); t['n'] = save_dds(texrel + '_n', no[..., :3], 'BC5_UNORM'); t['s'] = save_dds(texrel + '_s', down(s, spec_res), 'BC5_UNORM')
    t['lod'] = save_dds(texrel + '_LOD_d', down(d, max(1, res // 512)), 'BC1_UNORM')
    if e is not None: t['g'] = save_dds(texrel + '_g', down(srgb(e / max(float(e.max()), 1e-6)), max(1, res // 1024)), 'BC1_UNORM')
    log('atlas', texrel, res); return t


def atlas_parts(ob, g, t, rel):
    """Shapes for an atlas-baked mesh: solid, glass, glowing; open pieces two-sided."""
    V, tv, nr, tl, tp, mi, pid = mesh_arrays(ob); uv = loop_uv(ob, 'ATLAS')[tl]; m = mi[tp]; inf = [minfo(x) if x else None for x in ob.data.materials]
    cls = np.array([1 if i and i['glass'] else 2 if i and i['emit'] else 0 for i in inf])[m]; op = g.open[g.comps()[0][pid[tp]]] if g is not None else np.zeros(len(m), bool); parts = []
    for c, suf in ((0, ''), (1, '_Glass'), (2, '_Glow')):
        for two in (False, True):
            k = (cls == c) & (op == two)
            if not k.any(): continue
            kw = dict(diffuse=t['d'], normal=t['n'], spec=t['s'], two_sided=two or c == 1); tx = dict(Diffuse=t['d'], Normal=t['n'], Specular=t['s'])
            if c == 1: kw.update(blend=True, alpha=.5, env=CUBE, shadows=False); tx['EnvMap'] = CUBE
            if c == 2: kw.update(glow=t['g'], emit=(1., 1., 1.), emit_mult=2.5); tx['Glow'] = t['g']
            b = write_bgsm(rel + suf + ('_2S' if two and c != 1 else ''), **kw)
            parts.append(dict(P=V[tv][k], N=nr[k], UV=uv[k], C=np.ones((int(k.sum()), 3, 3)), bgsm=b, tex=tx, two=kw['two_sided'], alpha='blend' if c == 1 else None, env=c == 1))
    return parts


def unwrapped(g, ob):
    """Geo copy of ob with its ATLAS uv."""
    h = Geo()
    for u in ob.data.uv_layers: u.active_render = False
    h.add_mesh(ob.data, Matrix.Identity(4), 'x', g.mats); h.uv = {'ATLAS': loop_uv(ob, 'ATLAS')}; return h


def sub_atlas(h, rel, t, matrel, levels=None, coll=True, cmat='Metal', ckw=None, note='', lod_floor=40, root='BSFadeNode', extra=(), collision=None, drop=True):
    """Write one NIF from (part of) an unwrapped Geo that shares the texture set t."""
    ob = h.to_obj(); parts = atlas_parts(ob, h, t, matrel) + list(extra); bpy.data.objects.remove(ob)
    co = collision if collision is not None else collide(h, **(ckw or {})) if coll else None; info = write_nif(rel, parts, (co, cmat) if co else None, root)
    info['lod'] = [dict(nif=l['nif'], tris=l['tris']) for l in lods(h, rel, info['tris'], levels, None, tex=t['lod'], uvname='ATLAS', floor=lod_floor, drop=drop)] if levels else []
    return finish(rel, info, h, mode='atlas', note=note, materials=sorted({p['bgsm'] for p in parts}), tex=t)


def atlas(g, matrel, res=1024, ao_dist=1.0, angle=66, high=None, cage=.03, margin=.0015):
    """Unwrap and bake; -> (unwrapped Geo, texture set)"""
    ob = g.to_obj(); unwrap(ob, margin, angle); src = [g.mats[i] for i in sorted(set(g.M.tolist()))]
    if high: src = list({m.name: m for o in high for m in [s.material for s in o.material_slots] if m}.values())
    t = bake_atlas(ob, src, res, matrel, high=high, ao_dist=ao_dist, cage=cage); h = unwrapped(g, ob); bpy.data.objects.remove(ob); return h, t


def export_atlas(g, rel, res=1024, matrel=None, ao_dist=1.0, angle=66, high=None, cage=.03, **kw):
    h, t = atlas(g, matrel or rel, res, ao_dist, angle, high, cage); return sub_atlas(h, rel, t, matrel or rel, **kw)
