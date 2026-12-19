"""Run one of the rc scene scripts inside this Blender, without renders or saving: scene left in memory."""
import sys, os, types
HERE = os.path.dirname(os.path.abspath(__file__)); RC = os.path.join(os.path.dirname(HERE), 'misc', 'rc')
def run(script, argv, env=None, subs=()):
    for k, v in (env or {}).items(): os.environ[k] = str(v)
    sys.path[:0] = [RC, os.path.join(HERE, 'shim')]
    import common
    common.render = lambda *a, **k: None
    common.setup_render = lambda *a, **k: None
    src = open(os.path.join(RC, script), encoding='utf8').read()
    src = src.replace('bpy.ops.wm.save_as_mainfile(', '(lambda **k: None)(').replace('bpy.ops.render.render(', '(lambda **k: None)(')
    src = src.replace('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf')
    src = src.replace('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 'C:/Windows/Fonts/georgiab.ttf')
    src = src.replace("'LiberationSerif-Bold.ttf')", "'LiberationSerif-Bold.ttf', 'georgiab.ttf')")
    for a, b in subs:
        assert src.count(a) == 1, (src.count(a), a)
        src = src.replace(a, b)
    old = sys.argv; sys.argv = ['blender', '-b', '--'] + [str(a) for a in argv]
    g = {'__name__': '__main__', '__file__': os.path.join(RC, script)}
    try: exec(compile(src, script, 'exec'), g)
    finally: sys.argv = old
    return g
