"""Run the existing export_pipe/verify.py on export_v021. Its text is patched in memory so it reads and writes only v021 folders.
Also checks that shared LODFlat files staged here are the same bytes as the ones in export/."""
import os, sys, glob, filecmp
HERE = os.path.dirname(os.path.abspath(__file__)); EP = os.path.normpath(os.path.join(HERE, '..', 'export_pipe')); SRC = os.path.join(EP, 'verify.py')
s = open(SRC, encoding='utf8').read()
for a, b in (("EXP = os.path.join(AR, 'export')", "EXP = os.path.join(AR, 'export_v021')"), ("os.path.join(HERE, '..', 'nocollision', rel)", "os.path.join(V21, 'nocollision', rel)"),
             ("os.path.join(HERE, 'verify.json')", "os.path.join(V21, 'verify.json')"), ("os.path.join(HERE, 'out',", "os.path.join(V21, 'out',")):
    assert s.count(a) == 1, a; s = s.replace(a, b)
a = 'os.path.exists(os.path.join(EXP, p))'; assert s.count(a) == 1; s = s.replace(a, a + " or os.path.exists(os.path.join(AR, 'export', p))")      # installed faction stripes
assert 'nocollision' not in s.split('"""', 2)[2].replace("V21, 'nocollision'", ''), 'another nocollision path'
NS = {'__name__': '__main__', '__file__': SRC, 'V21': HERE}; exec(compile(s, SRC, 'exec'), NS); Nif, struct = NS['Nif'], NS['struct']
A = os.path.normpath(os.path.join(HERE, '..', '..'))
for p in glob.glob(os.path.join(A, 'export_v021', '**', 'Shared', '*.*'), recursive=True):
    q = p.replace('export_v021', 'export'); print('shared', os.path.basename(p), 'same' if os.path.exists(q) and filecmp.cmp(p, q, False) else 'NOT IN export' if not os.path.exists(q) else 'DIFFERENT')
# crash rule found on 2026-12-19: a surface with the reflection flag (Shader_Flags_1 & 0x80) must be shader type 1, never 0
bad = n = env = 0
for p in glob.glob(os.path.join(A, 'export_v021', 'Meshes', '**', '*.nif'), recursive=True):
    raw = Nif(open(p, 'rb').read())
    for i in range(len(raw.blocks)):
        if raw.tname(i) != 'BSLightingShaderProperty': continue
        b = bytes(raw.blocks[i]); x = 4 * struct.unpack_from('<I', b, 8)[0]; fl = struct.unpack_from('<I', b, 16 + x)[0]; n += 1; env += bool(fl & 0x80)
        if fl & 0x80 and struct.unpack_from('<I', b)[0] != 1: bad += 1; print('REFLECTION RULE BROKEN', p)
print('lighting shaders', n, 'reflective', env, 'breaking the reflection rule', bad)
