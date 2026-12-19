"""Check every exported file; write verify.json. Also writes work/nocollision/<same path> copies with the physics link removed."""
import sys, os, glob, json, re, struct, shutil
sys.path.insert(0, os.path.join(os.environ['APPDATA'], r'Blender Foundation\Blender\5.3\scripts\addons\io_scene_nifly'))
HERE = os.path.dirname(os.path.abspath(__file__)); AR = os.path.normpath(os.path.join(HERE, '..', '..')); EXP = os.path.join(AR, 'export'); ESP = os.path.normpath(os.path.join(AR, '..', '..', 'esp')); sys.path.insert(0, ESP)
from pyn.pynifly import NifFile
from pyn.bgsmaterial import MaterialFile
from pyn import bhk_autounpack as BU
from ba2tool import read_index
from nifraw import Nif
import numpy as np
D = r'C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data'; base = set()
for b in glob.glob(D + r'\Fallout4 - Textures*.ba2') + [D + r'\Fallout4 - Materials.ba2']:
    f, k, it = read_index(b); base |= {n.lower().replace('/', '\\') for n, e in it}
print('base files', len(base)); prob = []; used = set(); R = {}
def have(p):
    p = p.lower().replace('/', '\\').lstrip('\\'); used.add(p); return os.path.exists(os.path.join(EXP, p)) or p in base
for p in sorted(glob.glob(EXP + r'\Meshes\**\*.nif', recursive=True)):
    rel = os.path.relpath(p, EXP); e = lambda *m: prob.append((rel, ' '.join(map(str, m)))); f = NifFile(p); lo, hi, tr, mats = [], [], 0, set()
    if not f.shapes: e('no shapes')
    for s in f.shapes:
        v = np.array(s.verts); t = np.array(s.tris); n = np.array(s.normals); uv = np.array(s.uvs); tr += len(t)
        if not np.isfinite(v).all() or not np.isfinite(n).all() or not np.isfinite(uv).all(): e(s.name, 'non-finite data')
        if len(v) >= 65000: e(s.name, 'too many verts', len(v))
        if t.max() >= len(v): e(s.name, 'index out of range')
        if np.abs(uv).max() > 600: e(s.name, 'uv huge', float(np.abs(uv).max()))
        lo.append(v.min(0)); hi.append(v.max(0)); m = s.shader.name
        if m: mats.add(m); have(m) or e('missing material', m)
        elif '\\LOD\\' not in rel: e(s.name, 'no material')
        for k, x in s.textures.items():
            if x and not have(x if x.lower().startswith('textures') else 'textures\\' + x): e('missing texture', k, x)
    lo, hi = np.min(lo, 0), np.max(hi, 0); r = dict(tris=tr, shapes=len(f.shapes), bounds=[round(float(x)) for x in (*lo, *hi)], mats=sorted(mats), col=None)
    # physics: decode our own blob back
    raw = Nif(open(p, 'rb').read()); hk = [i for i in range(len(raw.blocks)) if raw.tname(i) == 'bhkPhysicsSystem']
    if hk:
        try:
            P = []; F = 0
            for s in BU.extract_bhk_physics_system(raw_data=bytes(raw.blocks[hk[0]])[4:]):
                X = np.array(s.verts, float); X = X @ np.array(s.transform.rotation).T + np.array(s.transform.position) if s.transform else X; P.append(X); F += len(s.faces)
            P = np.concatenate(P) * 69.99125; cl, ch = P.min(0), P.max(0); r['col'] = dict(tris=F, bounds=[round(float(x)) for x in (*cl, *ch)], bytes=len(raw.blocks[hk[0]]))
            if (cl < lo - 12).any() or (ch > hi + 12).any(): e('collision outside mesh', r['col']['bounds'], r['bounds'])
            j = os.path.join(HERE, 'out', os.path.relpath(p, EXP + r'\Meshes\RoseCity')[:-4].replace('\\', '__') + '.json')
            if os.path.exists(j) and json.load(open(j)).get('coll') != F: e('collision tri count', F, 'expected', json.load(open(j)).get('coll'))
        except Exception as x: e('collision decode failed', repr(x))
        q = os.path.join(HERE, '..', 'nocollision', rel); os.makedirs(os.path.dirname(q), exist_ok=True)
        root = f.rootNode; root.properties.collisionID = 0xffffffff; root.write_properties() if hasattr(root, 'write_properties') else None
        f.filepath = q; f.save(); g = Nif(open(q, 'rb').read()); c2 = NifFile(q); r['nocol'] = sum(len(s.tris) for s in c2.shapes) == tr and c2.rootNode.collision_object is None
    elif '\\LOD\\' not in rel: r['col'] = None
    R[rel] = r
for p in glob.glob(EXP + r'\Materials\**\*.bgsm', recursive=True):
    rel = os.path.relpath(p, EXP); m = MaterialFile.Open(p)
    for k, x in m.textures.items():
        if x and k != 'RootMaterialPath' and not have('textures\\' + x): prob.append((rel, 'missing texture %s %s' % (k, x)))
    if rel.lower() not in used: prob.append((rel, 'NOTE unused by any NIF'))
T = {}
for p in glob.glob(EXP + r'\Textures\**\*.dds', recursive=True):
    rel = os.path.relpath(p, EXP); h = open(p, 'rb').read(148); hh, w = struct.unpack_from('<II', h, 12); mip = struct.unpack_from('<I', h, 28)[0]; cc = h[84:88]; fmt = {71: 'BC1', 77: 'BC3', 83: 'BC5', 80: 'BC4', 98: 'BC7'}.get(struct.unpack_from('<I', h, 128)[0]) if cc == b'DX10' else cc.decode('latin1')
    T[rel] = (w, hh, mip, fmt, os.path.getsize(p))
    if w & (w - 1) or hh & (hh - 1) or mip < 2 and w > 4: prob.append((rel, 'dds %s' % (T[rel],)))
    if rel.lower() not in used: prob.append((rel, 'NOTE unused'))
json.dump(dict(nifs=R, tex=T, problems=prob), open(os.path.join(HERE, 'verify.json'), 'w'), indent=1)
print(len(R), 'nifs', len(T), 'textures', sum(t[4] for t in T.values()) // 2**20, 'MB', 'with collision', sum(1 for r in R.values() if r['col']), 'nocol ok', sum(1 for r in R.values() if r.get('nocol')))
for x in prob: print(*x)
