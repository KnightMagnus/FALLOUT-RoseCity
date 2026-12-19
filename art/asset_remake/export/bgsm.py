"""Fallout 4 BGSM version 2 writer. Field order checked byte for byte against base-game files (selftest)."""
import struct
def _s(t):
    b = t.replace('\\', '/').encode('latin1') + b'\0'; return struct.pack('<I', len(b)) + b
def build(diffuse, normal='', spec='', env='', glow='', alpha=1.0, blend=False, alphatest=False, testref=128, two_sided=False,
          decal=False, ssr=False, env_scale=1.0, envmapping=None, spec_on=True, spec_mult=1.0, smooth=1.0, fresnel=5.0, emit=None, emit_mult=1.0,
          root='', zwrite=True, shadows=True, backlight=0.0, rim_power=2.0, wet_ssr=False, hide_secret=False, recv=False, gmap=None):
    B = lambda v: struct.pack('<?', bool(v)); F = lambda *v: struct.pack('<%df' % len(v), *v); I = lambda v: struct.pack('<I', v)
    if envmapping is None: envmapping = bool(env)
    o = b'BGSM' + I(2) + I(3) + F(0, 0, 1, 1, alpha)
    o += struct.pack('<BII', 1 if blend else 0, 6, 7) + struct.pack('<B', testref)
    o += B(alphatest) + B(zwrite) + B(True) + B(ssr) + B(wet_ssr) + B(decal) + B(two_sided) + B(False) + B(False) + B(False) + B(False) + F(0)
    o += B(envmapping) + F(env_scale) + B(False)
    for t in (diffuse, normal, spec, '', env, glow, '', '', ''): o += _s(t)
    o += B(False) + B(False) + F(rim_power, backlight) + B(False) + F(0.3) + B(spec_on) + F(1, 1, 1, spec_mult, smooth, fresnel) + F(*[-1.0] * 6)
    o += _s(root) + B(False) + B(emit is not None)
    if emit is not None: o += F(*emit)
    o += F(emit_mult) + B(False) + B(False) + B(False) + B(recv) + B(hide_secret) + B(shadows) + B(False) + B(False)
    o += B(bool(glow) if gmap is None else gmap) + B(False) + B(False) + B(False) + struct.pack('<III', *[0x3f008081] * 3)
    o += B(False) * 4 + F(0, 0, 0, 0, 0) + struct.pack('<I', 0x3f008081) + B(False)
    return o
if __name__ == '__main__':
    import sys, os
    R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ref', 'Materials')
    for rel, kw in (('SetDressing/Signage/LetterSheet01.BGSM', dict(diffuse='SetDressing/Signage/LetterSheet01_d.dds', normal='SetDressing/Signage/LetterSheet01_n.dds', spec='SetDressing/Signage/LetterSheet01_s.dds', alphatest=True)),
                    ('Architecture/Buildings/GlassWindows01Alpha.bgsm', dict(diffuse='architecture/buildings/reswindowglasssheet_d.dds', normal='architecture/buildings/reswindowglasssheet_n.dds', spec='architecture/buildings/reswindowglasssheet_s.dds', env='shared/cubemaps/outsideoldtownreflectcube_e.dds', alphatest=True, backlight=1.0, root='template/defaultTemplate_wet.bgsm'))):
        a = open(os.path.join(R, rel), 'rb').read(); b = build(**kw)
        print(rel, len(a), len(b), 'IDENTICAL' if a == b else [(i, a[i], b[i]) for i in range(min(len(a), len(b))) if a[i] != b[i]][:12])
