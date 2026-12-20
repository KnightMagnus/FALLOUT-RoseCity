"""Lloyd Center v2 -> game files, in work/v021/lloyd_stage first (copied to export/ by hand after the checks).
Uses the existing pipeline unchanged (redirected in memory, CPU). Weathered walls depend on height, so each weathered material is baked twice:
a wall strip whose v is the real height (0..12.88 m) and a flat tile for floors, slabs and tops."""
import sys, os, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); AR = os.path.normpath(os.path.join(HERE, '..', '..')); EP = os.path.join(AR, 'work', 'export_pipe'); sys.path[:0] = [AR, EP]
import pipe, rcrun, bpy, numpy as np
pipe.EXP = os.path.join(HERE, 'lloyd_stage'); os.makedirs(pipe.EXP, exist_ok=True)
for k, d in (('TMP', 'tmp_lloyd'), ('CACHE', 'cache_lloyd'), ('OUTJ', 'out')): setattr(pipe, k, os.path.join(HERE, d)); os.makedirs(getattr(pipe, k), exist_ok=True)
for f in os.listdir(os.path.join(EP, 'cache')):                   # tiles that exist already are reused, not baked again
    if f.endswith('.json') and not os.path.exists(os.path.join(pipe.CACHE, f)): shutil.copy2(os.path.join(EP, 'cache', f), pipe.CACHE)


def cpu(samples=8):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.render.bake.use_selected_to_active = False


pipe.gpu = cpu; T = 12.88; WEATHERED = dict(ConcreteWeathered=(2048, 10.75), BrickWeathered=(2048, 7.0), PaintedWallPeeling=(1024, 2.4), Rubble=(1024, 1.0))   # wall size, height the flat tile is taken at


def bake_w(m, flat):
    """Wraps sideways; the wall strip does not wrap in height (v = z / T)."""
    nm = m.name.split('.')[0]; R, z0 = WEATHERED[nm]; R = 1024 if flat else R; N = R * 5 // 4; L = T * 1.25; jf = os.path.join(pipe.CACHE, 'W_%s_%d.json' % (nm, flat)); rel = 'New/Lloyd' + nm + ('_Flat' if flat else '')
    if os.path.exists(jf): return json.load(open(jf))
    co = [(0, 0, z0), (L, 0, z0), (L, L, z0), (0, L, z0)] if flat else [(0, 0, 0), (L, 0, 0), (L, 0, L), (0, 0, L)]; me = bpy.data.meshes.new('pl'); me.from_pydata(co, [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='U')
    for l, c in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = c
    ob = bpy.data.objects.new('pl', me); bpy.context.scene.collection.objects.link(ob); me.materials.append(m); pipe.only(ob); nt = m.node_tree; extra = []
    if not flat:                                                  # the brick node lays courses in x,y: feed it x,z so they run along the wall
        for b in [n for n in nt.nodes if n.type == 'TEX_BRICK']:
            src = b.inputs['Vector'].links[0].from_socket; s, c = nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(src, s.inputs[0]); nt.links.new(s.outputs[0], c.inputs[0]); nt.links.new(s.outputs[2], c.inputs[1]); nt.links.new(c.outputs[0], b.inputs['Vector']); extra.append((b, src, s, c))

    def wrap(a):
        q = N - R; w = np.linspace(0, 1, q)[None, :, None]; w = w * w * (3 - 2 * w); b = a[:, :R].copy(); b[:, :q] = a[:, :q] * w + a[:, R:] * (1 - w)
        if not flat: return b[:R]
        c = b[:R].copy(); w = w.transpose(1, 0, 2); c[:q] = b[:q] * w + b[R:] * (1 - w); return c
    for b in [n for n in nt.nodes if n.type == 'BUMP']: b.inputs['Distance'].default_value = .010      # 1 cm of relief: the script leaves Blender's tiny default, which bakes flat
    g = lambda k: wrap(pipe.bake([m], [m], N, k, 8)); base, ro, mt, no = g('Base Color'), g('Roughness'), g('Metallic'), g('NORMAL'); gr = np.random.default_rng(1).standard_normal((R, R, 1)); base[..., :3] *= 1 + .05 * gr; ro = ro * (1 + .05 * gr); d, s = pipe.compose(base, ro, mt)
    n = no[..., :3] * 2 - 1; print('BUMP', nm, flat, 'mean tilt z', float(n[..., 2].mean())); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9; n = n * .5 + .5
    t = dict(name=nm, T=T, mean=[float(x) for x in d.reshape(-1, 3).mean(0)], info=pipe.minfo(m), env=0, d=pipe.save_dds(rel + '_d', d, 'BC1_UNORM', flat), n=pipe.save_dds(rel + '_n', n, 'BC5_UNORM', flat), s=pipe.save_dds(rel + '_s', pipe.down(s, 2), 'BC5_UNORM', flat))
    kw = dict(diffuse=t['d'], normal=t['n'], spec=t['s']); t['bgsm'] = pipe.write_bgsm(rel, **kw); t['bgsm2'] = t['bgsm']; bpy.data.objects.remove(ob)
    for b, src, s, c in extra: nt.links.new(src, b.inputs['Vector']); nt.nodes.remove(s); nt.nodes.remove(c)
    json.dump(t, open(jf, 'w'), indent=1); pipe.log('baked', rel); return t


def main():
    rcrun.RC = AR; src = open(os.path.join(AR, 'lloyd.py'), encoding='utf8').read(); assert src.count('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') == 1
    rcrun.run('lloyd.py', [os.path.join(HERE, 'tmp_lloyd')]); g = pipe.collect(lambda o: 'RENDERONLY' not in o.name, 2, 0); rel = 'New/LloydCenter'; cpu()
    used = sorted(set(g.M.tolist())); nm = {i: g.mats[i].name.split('.')[0] for i in used}; W = {i: (bake_w(g.mats[i], False), bake_w(g.mats[i], True)) for i in used if nm[i] in WEATHERED}; TL = {i: W[i][0] if i in W else pipe.tile(g.mats[i]) for i in used}
    ob = g.to_obj(); V, tv, nr, tl, tp, mi, pid = pipe.mesh_arrays(ob); m = mi[tp]; lab = g.comps()[0][pid[tp]]; op = g.open[lab]; bpy.data.objects.remove(ob); P = V[tv]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True)
    uv = pipe.tile_uv(V, tv, np.array([TL[i]['T'] if i in TL else 1 for i in range(len(g.mats))])[m], lab); up = np.abs(fn[:, 2]) > .75; wall = np.isin(m, list(W)) & ~up
    uv[wall, :, 1] = np.clip(P[wall][..., 2] / T, .001, .999)     # real height; pieces that dip under the ground keep the lowest row
    ao = pipe.avg_ao(pipe.ao_corners(V, tv, nr, 24), tv, nr); parts = []
    for i in used:
        for flat in ((False, True) if i in W else (False,)):
            t = W[i][flat] if i in W else TL[i]; em = t['info']['emit']; gl = t['info']['glass']; c = np.ones_like(ao) if em else .42 + .58 * ao
            for two in (False, True):
                k = (m == i) & (op == two) & ((up == flat) if i in W else True)
                if not k.any(): continue
                tx = dict(Diffuse=t['d'], Normal=t['n'], Specular=t['s'])
                if em: tx['Glow'] = t['g']
                if t['env']: tx['EnvMap'] = pipe.CUBE
                parts.append(dict(P=V[tv][k], N=nr[k], UV=uv[k], C=np.repeat(c[k][..., None], 3, 2), bgsm=t['bgsm2'] if two else t['bgsm'], tex=tx, two=two or gl, alpha='blend' if gl else None, env=t['env']))
    co = pipe.collide(g, mind=.14, minlen=1.0, cap=1400, maxtri=20000, skip=lambda o, m: 'Text' in o or m.startswith('Rebar')); info = pipe.write_nif(rel, parts, (co, 'Concrete'))
    info['lod'] = [dict(nif=l['nif'], tris=l['tris']) for l in pipe.lods(g, rel, info['tris'], pipe.LV3, lambda i: TL[i]['mean'] if i in TL else [.4] * 3, floor=900)]
    lb, c = g.comps()
    for ax in range(3):                                          # what sets the outer bounds
        for s, k in ((1, 'lo'), (-1, 'hi')):
            for i in np.argsort(s * c[k][:, ax])[:3]: print('FAR', 'xyz'[ax], k, g.mats[c['mat'][i]].name, g.names[c['obj'][i]], (c['lo'][i] * 70).round(), (c['hi'][i] * 70).round())
    pipe.finish(rel, info, g, mode='tiles', note='v2, weathered walls baked by height', materials=sorted({p['bgsm'] for p in parts}))


main()
