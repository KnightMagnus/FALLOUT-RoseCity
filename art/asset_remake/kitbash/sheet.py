"""Textured or clay contact sheet of NIFs. args: src out.png cols clay|tex rotdeg pattern..."""
import bpy, sys, os, glob, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import common as C
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--')+1:]
src, out, cols, mode, rot = a[0], a[1], int(a[2]), a[3], float(a[4])
C.reset(); bpy.ops.preferences.addon_enable(module='io_scene_nifly')
files = []
for p in a[5:]: files += sorted(glob.glob(os.path.join(src, 'meshes', p)))
clay = C.node_mat('clay', (.55, .53, .5), bump=0, dirt=0)
R = Matrix.Rotation(math.radians(rot), 4, 'Z')
for i, p in enumerate(files):
    before = set(bpy.data.objects)
    try: bpy.ops.import_scene.pynifly(filepath=p)
    except Exception as e: print('FAIL', p, e); continue
    new = [o for o in bpy.data.objects if o not in before]
    ms = [o for o in new if o.type == 'MESH' and not o.name.startswith('bhk')]
    if not ms: continue
    bpy.context.view_layer.update()
    data = [(o, o.matrix_world.copy()) for o in ms]
    cs = [R @ m @ Vector(b) for o, m in data for b in o.bound_box]
    lo = Vector([min(c[k] for c in cs) for k in range(3)]); hi = Vector([max(c[k] for c in cs) for k in range(3)])
    s = 1.7 / max(hi - lo); ctr = (lo + hi) / 2
    cx, cz = (i % cols) * 2, -(i // cols) * 2.2
    T = Matrix.Translation((cx, 0, cz)) @ Matrix.Scale(s, 4) @ Matrix.Translation(-ctr) @ R
    for o, m in data:
        o.modifiers.clear(); o.parent = None; o.matrix_world = T @ m
        if mode == 'clay': o.data.materials.clear(); o.data.materials.append(clay)
    for o in new:
        if o not in ms: o.hide_render = True
    t = bpy.data.curves.new('t', 'FONT'); t.body = os.path.basename(os.path.dirname(p))[:10] + '/' + os.path.basename(p)[:-4]; t.size = .15; t.align_x = 'CENTER'
    to = bpy.data.objects.new('t', t); bpy.context.scene.collection.objects.link(to); to.location = (cx, -1, cz - 1.05); to.rotation_euler = (math.pi/2, 0, 0)
rows = math.ceil(len(files) / cols)
C.world_sky(.35); C.sun(45, -35, 3)
cam = C.camera(((cols-1), -50, -(rows-1)*1.1 - .1), ((cols-1), 0, -(rows-1)*1.1 - .1)); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(cols*2, rows*2.2)
C.setup_render((cols*200, rows*220), 16); C.render(cam, out)
