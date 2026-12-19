import bpy, sys, os, glob
SRC = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.preferences.addon_enable(module='io_scene_nifly')
from mathutils import Vector
for pat in sys.argv[sys.argv.index('--')+2:]:
    for p in sorted(glob.glob(os.path.join(SRC, 'meshes', pat))):
        before = set(bpy.data.objects)
        try: bpy.ops.import_scene.pynifly(filepath=p)
        except Exception as e: print('PROBE FAIL', p, str(e)[:200]); continue
        new = [o for o in bpy.data.objects if o not in before]
        print('PROBE', os.path.basename(p))
        for o in new:
            if o.type == 'MESH':
                c = [o.matrix_world @ Vector(b) for b in o.bound_box]
                lo = [round(min(v[i] for v in c), 2) for i in range(3)]; hi = [round(max(v[i] for v in c), 2) for i in range(3)]
                o.data.calc_loop_triangles()
                print('PROBE   ', o.name, len(o.data.loop_triangles), lo, hi, [m.name for m in o.data.materials], 'vg', len(o.vertex_groups))
            elif o.type == 'ARMATURE': print('PROBE    ARM', o.name, len(o.data.bones))
