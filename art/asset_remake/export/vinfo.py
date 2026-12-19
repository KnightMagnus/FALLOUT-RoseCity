import bpy,sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+1])
for o in bpy.data.objects:
    if o.type in('MESH','CURVE','FONT'): print('O',o.name,o.type,'uv',[u.name+('*' if u.active_render else '') for u in getattr(o.data,'uv_layers',[])],'mods',[m.type for m in o.modifiers],'scale',[round(x,3) for x in o.matrix_world.to_scale()],'parent',o.parent and o.parent.name)
for m in bpy.data.materials:
    if not m.users or not m.node_tree: continue
    print('M',m.name,'users',m.users)
    for n in m.node_tree.nodes:
        x=n.image.filepath if n.type=='TEX_IMAGE' and n.image else ''
        print('   ',n.type,x,[(i.name,(list(i.default_value) if hasattr(i.default_value,'__len__') else round(i.default_value,3)) if not i.links else 'L:'+i.links[0].from_node.type) for i in n.inputs if hasattr(i,'default_value') and n.type in('BSDF_PRINCIPLED','MIX','TEX_NOISE','TEX_COORD','MAPPING','BUMP','NORMAL_MAP') and (i.links or i.name in('Base Color','Roughness','Metallic','Alpha','Scale','Strength','Factor','Coat Weight'))])
