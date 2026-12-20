"""Stage the new v0.2.1 models with the existing export pipeline (work/export_pipe/pipe.py), unchanged.
Only its output folders and render device are redirected, in memory: export_v021, own cache/tmp/out, CPU (the GPU belongs to the voice work).
usage: export_v021.py -- prop:<name> | sign:<name> | b:<name>"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); AR = os.path.normpath(os.path.join(HERE, '..', '..')); sys.path[:0] = [AR, os.path.join(AR, 'work', 'export_pipe')]
import pipe, bpy, numpy as np
pipe.EXP = os.path.join(AR, 'export_v021'); kind, name = sys.argv[-1].split(':')
for k, d in (('TMP', 'tmp'), ('CACHE', 'cache_' + name), ('OUTJ', 'out')): setattr(pipe, k, os.path.join(HERE, d)); os.makedirs(getattr(pipe, k), exist_ok=True)


def cpu(samples=8):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = False; s.render.bake.use_selected_to_active = False


pipe.gpu = cpu
_bake, _unwrap = pipe.bake, pipe.unwrap; HERO = []; BOOST = 1.


def bake2(targets, sources, res, kind, samples=4, margin=0, **kw):
    """Bake atlases at twice the size and average down, so small lettering has clean edges."""
    if kw.get('uv_layer') != 'ATLAS' or name == 'rock': return _bake(targets, sources, res, kind, samples, margin, **kw)
    return pipe.down(_bake(targets, sources, res * 2, kind, samples, margin * 2, **kw), 2)


def unwrap2(ob, margin=.0015, angle=66):
    """The pipeline's unwrap, then lettered faces are scaled up and everything is packed again."""
    _unwrap(ob, margin, angle); me = ob.data; ids = [i for i, m in enumerate(me.materials) if m and m.name.split('.')[0] in ['C67' + h for h in HERO]]
    if not ids: return
    uv = me.uv_layers['ATLAS'].data; par = list(range(len(me.polygons))); seen = {}
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for p in me.polygons:
        for l in p.loop_indices: k = (me.loops[l].vertex_index, round(uv[l].uv[0], 5), round(uv[l].uv[1], 5)); par[find(p.index)] = find(seen.setdefault(k, p.index))
    hot = {find(p.index) for p in me.polygons if p.material_index in ids}; isl = {}
    for p in me.polygons: isl.setdefault(find(p.index), []).extend(p.loop_indices)
    for k in hot:
        c = sum((uv[l].uv for l in isl[k]), start=uv[0].uv * 0) / len(isl[k])
        for l in isl[k]: uv[l].uv = c + (uv[l].uv - c) * BOOST
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, margin=margin); bpy.ops.object.mode_set(mode='OBJECT')


pipe.bake, pipe.unwrap = bake2, unwrap2
O = lambda *n: lambda o: o.name.startswith(n)


def pts_box(lo, hi): return [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
def ring(r, z, n=14): return [(r * np.cos(2 * np.pi * i / n), r * np.sin(2 * np.pi * i / n), z) for i in range(n)]


def hulls(kind, V):
    """A few convex pieces per prop."""
    def few(P, n=40): return P[np.unique((P @ pipe.fib(n).T).argmax(0))]
    if kind == 'all': sets = [few(V)]
    elif kind == 'tag': b = V[V[:, 2] < -.18]; sets = [pts_box(b.min(0), b.max(0))]
    elif kind == 'plinth': sets = [ring(.96, 0) + ring(.96, .118), ring(.83, .10) + ring(.83, .292), few(V[(V[:, 1] < -.78) & (V[:, 2] > .25) & (np.abs(V[:, 0]) > .30) & (np.abs(V[:, 0]) < .43)])]
    elif kind == 'horn': sets = [few(V[V[:, 1] < -.36]), pts_box((-.075, -.02, -.17), (.075, 0, .17)), pts_box((-.02, -.42, .06), (.02, -.01, .09))]
    elif kind == 'tin': a = V[V[:, 1] <= .1311]; sets = [pts_box(a.min(0), a.max(0)), few(V[V[:, 1] > .133])]
    hs = [pipe.hull(np.array(s)) for s in sets]; return pipe.hulls_mesh([h[:2] for h in hs if h])


if kind == 'prop':
    import c67props; c = c67props.build(name); HERO[:] = c['hero']; BOOST = c.get('boost', 1.6); rel = 'New/C67/' + c['rel']; g = pipe.collect(O('LOW_')); hi = pipe.collect(O('HI_'))
    base = g.to_obj('HB'); det = hi.to_obj('HD'); coll = hulls(c['hull'], g.V)
    h, t = pipe.atlas(g, rel, c['res'], ao_dist=c['ao'], high=[base, det], cage=c['cage'], margin=.004)
    pipe.sub_atlas(h, rel, t, rel, cmat=c['cmat'], collision=coll, note=c['ref'])
elif kind == 'b':
    import batchb
    def hero(h, b): global BOOST; HERO[:] = h; BOOST = b
    batchb.run(name, pipe, hero)
else:
    import signs_v021; c = signs_v021.build(name); g = pipe.collect(lambda o: True, 2, 0)
    pipe.export_tiles(g, 'Landmarks/' + c['rel'], pipe.LV3, cmat='Metal', ckw=c['ckw'], lod_floor=180, note=c['ref'])
