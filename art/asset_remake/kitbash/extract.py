"""Extract base-game NIFs matching regexes, plus the materials/textures they name.
usage: extract.py <out_dir> <regex> [<regex>...]   Archives are opened read-only."""
import sys, os, re, glob, zlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..','..','..','..','esp'))
from ba2tool import read_index, dx10_bytes
DATA = r"C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data"
out = os.path.abspath(sys.argv[1]); pats = [re.compile(p, re.I) for p in sys.argv[2:]]
idx = {}
for a in sorted(glob.glob(os.path.join(DATA, 'Fallout4 - *.ba2'))):
    if not re.search(r'Meshes|Materials|Textures', a): continue
    f, kind, items = read_index(a)
    for n, e in items: idx[n.lower().replace('/', '\\')] = (f, n, e)
def get(key):
    f, n, e = idx[key]
    if e[0] == 'DX10': return dx10_bytes(f, e)
    _, off, packed, size = e
    f.seek(off); d = f.read(packed or size)
    return zlib.decompress(d) if packed else d
def save(key):
    dst = os.path.abspath(os.path.join(out, key.replace('\\', os.sep)))
    assert dst.startswith(out + os.sep)
    d = get(key)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True); open(dst, 'wb').write(d)
    return d
R = re.compile(rb'[\w\\/ .\-()&\']+?\.(?:dds|bgsm|bgem)', re.I)
todo = [k for k in idx if k.endswith('.nif') and any(p.search(k) for p in pats)]
seen = set(); miss = set(); cnt = {}
while todo:
    k = todo.pop()
    if k in seen: continue
    seen.add(k); d = save(k); ext = k[-4:]; cnt[ext] = cnt.get(ext, 0) + 1
    if ext == '.dds': continue
    for m in R.findall(d):
        s = m.decode('latin1').lower().replace('/', '\\').lstrip('\\')
        root = 'textures\\' if s.endswith('.dds') else 'materials\\'
        i = s.find(root); s = s[i:] if i >= 0 else root + s
        if s in idx: todo.append(s)
        else: miss.add(s)
print(cnt, 'missing refs:', len(miss), sorted(miss)[:15])
