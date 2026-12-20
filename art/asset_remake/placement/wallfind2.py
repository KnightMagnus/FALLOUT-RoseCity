"""Made from wallfind.py for the murals2.py set (sizes, door and sign clearance). Read-only: find flat, open wall spaces for the new murals in the placed city, by ray casts on the real meshes, and render each spot in clay.
usage: wallfind.py -- <work dir with sites.pkl> <out dir> <site> [site ...]"""
import bpy, sys, os, math, pickle, json, zlib, re, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.environ['APPDATA'], r'Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly')); sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', 'esp'))
import logging; logging.disable(50)
from pyn.pynifly import NifFile
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from ba2tool import read_index
a = sys.argv[sys.argv.index('--') + 1:]; S, OUT = a[:2]; D = pickle.load(open(os.path.join(S, 'sites_m2.pkl'), 'rb')); DATA = r'C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data'; IDX = {}; MESH = {}; TEX = {}
for b in ('Fallout4 - Meshes.ba2', 'Fallout4 - MeshesExtra.ba2'):
    p = os.path.join(DATA, b)
    if os.path.exists(p):
        fh, _, it = read_index(p)
        for n, e in it: IDX.setdefault(n.lower().replace('/', '\\'), (fh, e))
def gxf(sh):
    t = sh.transform; p = sh.parent; k = 0
    while p is not None and k < 16: t = p.transform * t; p = p.parent; k += 1
    return t
def load(m):
    if m in MESH: return MESH[m]
    f = os.path.join(DATA, 'Meshes', m); tmp = None
    if not os.path.exists(f):
        e = IDX.get('meshes\\' + m.lower())
        if not e: MESH[m] = None; return None
        fh, (_, off, pk, sz) = e; fh.seek(off); d = fh.read(pk or sz); d = zlib.decompress(d) if pk else d; f = tmp = os.path.join(S, 'tmp_%d.nif' % os.getpid()); open(f, 'wb').write(d)
    V, F, G, n = [], [], [], 0
    try:
        for sh in NifFile(f).shapes:
            v = np.array(sh.verts, float)
            if not len(v) or not len(sh.tris): continue
            t = gxf(sh); v = v @ np.array([t.rotation[i][:] for i in range(3)], float).T * t.scale + np.array(t.translation[:], float); V.append(v); F.append(np.array(sh.tris) + n); n += len(v); tx = ((sh.textures or {}).get('Diffuse') or '') + '|' + (sh.shader.name or ''); G.append(np.full(len(sh.tris), TEX.setdefault(os.path.basename(tx.split('|')[0]) or os.path.basename(tx.split('|')[1]), len(TEX))))
    except Exception as e: print('SKIP', m, e)
    MESH[m] = (np.concatenate(V), np.concatenate(F), np.concatenate(G)) if V else None; return MESH[m]
MS = float(os.environ.get('RC_MSCALE', 1)); SIZE = lambda n: (700 * MS, 350 * MS) if 'Mural' in n else (42.2, 44.1) if 'Poster' in n else (70, 70) if 'Stencil' in n else (98, 98)
SOFT = re.compile(r'tree|shrub|grass|fern|ivy|vine|weed|leaf|leaves|decal|mural|wire|cable|fx', re.I); HOUSE = re.compile(r'architecture|merged|interiors\\|rosecity\\', re.I); NOT = re.compile(r'road|bridge|sidewalk|highway|rock|cliff|vehicle|monorail|fence|shack|maxcar|landmarks|rubble|debris', re.I)
res = {}
for site in a[2:]:
    q = D['sites'][site]; c = q['c']; V, F, W, G, n = [], [], [], [], 0
    for e, m, p, R, sc, b in q['refs']:
        if SOFT.search(m) or max(b[3] - b[0], b[4] - b[1], b[5] - b[2]) * sc < 40: continue
        g = load(m)
        if g is None: continue
        v = g[0] * sc @ R.T + np.array(p); V.append(v); F.append(g[1] + n); n += len(v); G.append(g[2]); W.append(np.full(len(g[1]), bool(HOUSE.search(m)) and not NOT.search(m + e)))
    V = np.concatenate(V); F = np.concatenate(F); W = np.concatenate(W); G = np.concatenate(G); TN = {v: k for k, v in TEX.items()}; T = BVHTree.FromPolygons(V.tolist(), F.tolist()); X, Y, Z = q['X'], q['Y'], q['Z']; print('SITE', site, 'tris', len(F), flush=True)
    def gz(x, y):
        i = int(np.clip(round((y - Y[0, 0]) / 160), 0, len(Y) - 1)); j = int(np.clip(round((x - X[0, 0]) / 160), 0, len(Y) - 1)); z = float(Z[i, j]); h = T.ray_cast(Vector((x, y, z + 140)), Vector((0, 0, -1)), 200)[0]; return max(z, h[2]) if h else z
    AVOID = [(np.array(p) + np.array([0, 0, 60 if 'door' in (m + e).lower() else 0]), 110 if 'door' in (m + e).lower() else 45) for e, m, p, R_, sc_, b in q['refs'] if re.search(r'door|decal|mural|poster|graffiti|sign|advert|banner|billboard|ladder|firescape', m + '|' + (e or ''), re.I)]; TAKEN = []
    walls = {}; fixed = json.load(open(os.environ['RC_SPOTS'])) if os.environ.get('RC_SPOTS') else None      # RC_SPOTS: render chosen spots, no search
    if fixed: res = {k: [v] for k, v in fixed.items() if v['site'] == site}
    for dx in [] if fixed else range(-2800, 2801, 240):                                     # stand in the open and look round
        for dy in range(-2800, 2801, 240):
            x, y = c[0] + dx, c[1] + dy; z = gz(x, y)
            if T.ray_cast(Vector((x, y, z + 60)), Vector((0, 0, 1)), 1500)[0] is not None: continue
            for k in range(16):
                d = Vector((math.cos(k * math.pi / 8), math.sin(k * math.pi / 8), 0)); h, nn, i, dist = T.ray_cast(Vector((x, y, z + 190)), d, 1500)
                if h is None or dist < 260 or not W[i] or abs(nn.z) > .06: continue
                nn = nn if nn.dot(d) < 0 else -nn
                if nn.dot(d) > -.35: continue
                walls.setdefault((round(math.atan2(nn.y, nn.x) * 18 / math.pi), round(h.dot(nn) / 20), round(h.dot(Vector((-nn.y, nn.x, 0))) / 150)), []).append((h, nn, z))
    for name, ss in D['want'].items():
        if site not in ss or fixed: continue
        st = 'Mural' not in name; w, hh = SIZE(name); best = []
        for key, L in walls.items():
            h, nn, _ = L[0]; nn = Vector((nn.x, nn.y, 0)).normalized(); t = Vector((-nn.y, nn.x, 0)); foot = gz(h.x + nn.x * 60, h.y + nn.y * 60)
            for lift in ((75, 90) if hh < 50 else (55, 75) if hh < 80 else (40, 60) if st else (60, 130, 230, 360)):
                z0 = foot + lift; dev = []; used = set(); ok = True
                for u in np.linspace(-.5, .5, 5 if st else 9):
                    for v_ in np.linspace(0.02, .98, 9 if st else 27):
                        o = h + t * (u * w); o = Vector((o.x, o.y, z0 + v_ * hh)) + nn * 150; r = T.ray_cast(o, -nn, 190)
                        if r[0] is None or not W[r[2]] or abs(r[3] - 150) > 12 or re.search('window|glass|door|shop', TN[int(G[r[2]])], re.I): ok = False; break
                        used.add(TN[int(G[r[2]])])
                        dev.append(r[3] - 150)
                    if not ok: break
                if not ok: continue
                P9 = np.array([h.x, h.y, z0 + hh / 2])
                if any(np.linalg.norm(a_ - P9) < b_ + math.hypot(w, hh) / 2 for a_, b_ in AVOID) or any(np.linalg.norm(a_ - P9) < b_ + math.hypot(w, hh) / 2 + 25 for a_, b_ in TAKEN): continue
                off = -min(dev); P0 = Vector((h.x, h.y, z0)); o = P0 + nn * 8 + Vector((0, 0, hh / 2)); far = []
                for an in (-40, -20, 0, 20, 40): r = math.radians(an); dd = nn * math.cos(r) + t * math.sin(r); g = T.ray_cast(o, dd, 1600); far.append(1600 if g[0] is None else g[3])
                if min(far[1:4]) < (250 if st else 450): continue
                best.append((sum(far) / 1600 + len(L) * .12 - (max(dev) - min(dev)) * .06 - lift * .0012 - math.hypot(h.x - c[0], h.y - c[1]) / 2600, P0 + nn * (off + 1.5), nn, t, max(dev) - min(dev), foot, far, sorted(used))); break
        best.sort(key=lambda b: -b[0]); pick = []
        for b in best:
            if all((b[1] - p[1]).length > 500 for p in pick): pick.append(b)
            if len(pick) == 1: break
        print('FOUND', name, site, len(best), flush=True)
        for b in pick: yaw = math.degrees(math.atan2(-b[2].x, -b[2].y)) % 360; res.setdefault(name, []).append(dict(site=site, score=round(b[0], 2), pos=[round(v, 1) for v in b[1]], rz=round(yaw, 1), uneven=round(b[4], 1), above_ground=round(b[1].z - b[5]), clear=[round(v) for v in b[6]], wall=b[7])); TAKEN.append((np.array(b[1]) + np.array([0, 0, hh / 2]), math.hypot(w, hh) / 2)); print('  ', res[name][-1], flush=True)
    for name in [k for k, v in res.items() if v and v[0]['site'] == site]:
        b = res[name][0]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; P0 = np.array(b['pos']); near = (np.abs(V[F[:, 0]][:, :2] - P0[:2]).max(1) < 2600); f = F[near]; ids, inv = np.unique(f, return_inverse=True)
        def mk(v, f_, col, tex=None):
            me = bpy.data.meshes.new('m'); me.from_pydata(v, [], f_); m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = .9; me.materials.append(m)
            if tex:
                u = me.uv_layers.new(name='U'); [setattr(u.data[i], 'uv', k) for i, k in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex); nt.links.new(t.outputs[0], p.inputs['Base Color']); nt.links.new(t.outputs[1], p.inputs['Alpha'])
            sc.collection.objects.link(bpy.data.objects.new('m', me))
        mk(((V[ids] - P0) / 70).tolist(), inv.reshape(-1, 3).tolist(), (.34, .30, .27)); k = len(X); gv = np.c_[(X.ravel() - P0[0]) / 70, (Y.ravel() - P0[1]) / 70, (Z.ravel() - P0[2]) / 70 - .05]; mk(gv.tolist(), [(i * k + j, i * k + j + 1, i * k + k + j + 1, i * k + k + j) for i in range(k - 1) for j in range(k - 1)], (.16, .17, .14))
        yw = math.radians(b['rz']); nn = np.array([-math.sin(yw), -math.cos(yw), 0]); t = np.array([math.cos(yw), -math.sin(yw), 0]); st = 'Mural' not in name; w, hh = [v / 70 for v in SIZE(name)]
        o = nn * .02; mk([tuple(o - t * w / 2), tuple(o + t * w / 2), tuple(o + t * w / 2 + [0, 0, hh]), tuple(o - t * w / 2 + [0, 0, hh])], [(0, 1, 2, 3)], (1, 1, 1), os.path.join(S, 'pieces', name + '.png'))
        g0 = -b['above_ground'] / 70; cl = min(b['clear'][1:4]) / 70 * .9; dist = min(cl, 5 if st else 20); cam = nn * dist * .93 + t * dist * .3 + np.array([0, 0, g0 + 1.7]); tg = np.array([0, 0, hh * .42])
        cd = bpy.data.cameras.new('c'); cd.lens = 24; cd.clip_start = .05; co = bpy.data.objects.new('c', cd); sc.collection.objects.link(co); sc.camera = co; co.location = cam; co.rotation_euler = Vector(tg - cam).to_track_quat('-Z', 'Y').to_euler()
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .85, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.lights.new('s', 'SUN'); l.energy = 2.6; lo = bpy.data.objects.new('s', l); sc.collection.objects.link(lo); lo.rotation_euler = Vector(-(nn + t * .8 + np.array([0, 0, 1.3]))).to_track_quat('-Z', 'Y').to_euler()
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = 800, 500; sc.view_settings.view_transform = 'Standard'; sc.render.filepath = os.path.join(OUT, name + '_spot_' + site + '.png'); bpy.ops.render.render(write_still=True); print('SPOT', name, site, flush=True)
json.dump(res, open(os.path.join(S, 'm2walls_%s.json' % a[2]), 'w'), indent=1)
