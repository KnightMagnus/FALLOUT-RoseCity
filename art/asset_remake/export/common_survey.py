import bpy
from mathutils import Vector
dg = bpy.context.evaluated_depsgraph_get(); tot = 0
bpy.context.view_layer.update()
for o in bpy.data.objects:
    if o.type not in ('MESH', 'CURVE', 'FONT'): print('OBJ', o.type, o.name); continue
    me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); t = len(me.loop_triangles); tot += t
    if not me.vertices: print('OBJ empty', o.name); continue
    c = [o.matrix_world @ v.co for v in me.vertices]
    lo = [min(v[i] for v in c) for i in range(3)]; hi = [max(v[i] for v in c) for i in range(3)]
    print('OBJ', o.type, o.name, t, 'units', [round(v * 70) for v in lo + hi], 'mats', [m.name if m else None for m in me.materials][:20], 'uv', [u.name for u in me.uv_layers], 'hide' if o.hide_render else '')
print('TOTAL', tot)
