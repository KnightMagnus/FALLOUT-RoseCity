import bpy, bmesh, math, random
from mathutils import Vector, Matrix

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def new_obj(name, bm, mats=()):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    for m in mats:
        me.materials.append(m)
    return ob

def box(bm, center, size, mat=0, rot=None):
    m = Matrix.Translation(Vector(center))
    if rot is not None:
        m = m @ rot
    m = m @ Matrix.Diagonal((size[0], size[1], size[2], 1))
    r = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    for v in r['verts']:
        for f in v.link_faces:
            f.material_index = mat
    return r

def bar(bm, p1, p2, w, mat=0):
    """Square-section bar between two points."""
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    L = d.length
    if L < 1e-6:
        return
    q = d.normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4()
    box(bm, (p1 + p2) / 2, (w, w, L), mat, q)

def cyl(bm, center, r, depth, segs=10, mat=0, rot=None):
    m = Matrix.Translation(Vector(center))
    if rot is not None:
        m = m @ rot
    res = bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r, depth=depth, matrix=m)
    for v in res['verts']:
        for f in v.link_faces:
            f.material_index = mat
    return res

def node_mat(name, base, rough=0.7, metal=0.0, noise_scale=6.0, dirt=0.35, dirt_col=(0.08, 0.06, 0.05),
             bump=0.25, emit=None, emit_strength=0.0, transmission=0.0, alpha=1.0, rust=0.0, stretch=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    n = nt.nodes
    l = nt.links
    p = n['Principled BSDF']
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    tc = n.new('ShaderNodeTexCoord')
    coord = tc.outputs['Object']
    if stretch:
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, stretch)
        l.new(coord, mp.inputs['Vector']); coord = mp.outputs['Vector']
    nz = n.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = noise_scale
    nz.inputs['Detail'].default_value = 8
    l.new(coord, nz.inputs['Vector'])
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.45
    ramp.color_ramp.elements[1].position = 0.75
    l.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    mix = n.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (*base, 1)
    mix.inputs[7].default_value = (*dirt_col, 1)
    fac = n.new('ShaderNodeMath'); fac.operation = 'MULTIPLY'
    fac.inputs[1].default_value = dirt
    l.new(ramp.outputs['Color'], fac.inputs[0])
    l.new(fac.outputs[0], mix.inputs['Factor'])
    col_out = mix.outputs[2]
    if rust > 0:
        nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = noise_scale * 2.3
        nz2.inputs['Detail'].default_value = 10
        l.new(coord, nz2.inputs['Vector'])
        r2 = n.new('ShaderNodeValToRGB')
        r2.color_ramp.elements[0].position = 0.55 - rust * 0.2
        r2.color_ramp.elements[1].position = 0.62 - rust * 0.2
        l.new(nz2.outputs['Fac'], r2.inputs['Fac'])
        mix2 = n.new('ShaderNodeMix'); mix2.data_type = 'RGBA'
        l.new(col_out, mix2.inputs[6])
        mix2.inputs[7].default_value = (0.28, 0.11, 0.04, 1)
        l.new(r2.outputs['Color'], mix2.inputs['Factor'])
        col_out = mix2.outputs[2]
    l.new(col_out, p.inputs['Base Color'])
    if bump > 0:
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
        l.new(nz.outputs['Fac'], bp.inputs['Height'])
        l.new(bp.outputs['Normal'], p.inputs['Normal'])
    if emit is not None:
        p.inputs['Emission Color'].default_value = (*emit, 1)
        p.inputs['Emission Strength'].default_value = emit_strength
    if transmission:
        p.inputs['Transmission Weight'].default_value = transmission
        p.inputs['IOR'].default_value = 1.45
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    return m

def world_sky(strength=1.0, sun_elev=35, sun_rot=140, dusk=False):
    w = bpy.data.worlds.new('World'); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes['Background']
    try:
        sky = nt.nodes.new('ShaderNodeTexSky')
        for t in ('MULTIPLE_SCATTERING', 'NISHITA', 'SINGLE_SCATTERING', 'HOSEK_WILKIE'):
            try:
                sky.sky_type = t; break
            except Exception:
                pass
        if hasattr(sky, 'sun_elevation'):
            sky.sun_elevation = math.radians(sun_elev)
            sky.sun_rotation = math.radians(sun_rot)
        if hasattr(sky, 'air_density'):
            sky.air_density = 1.6
        if hasattr(sky, 'dust_density'):
            sky.dust_density = 3.0
        if hasattr(sky, 'sun_disc'):
            sky.sun_disc = False
        nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
    except Exception as e:
        print('sky fallback', e)
        bg.inputs['Color'].default_value = (0.5, 0.55, 0.6, 1)
    bg.inputs['Strength'].default_value = strength

def sun(elev, rot, energy=3.5, color=(1, 0.93, 0.82)):
    ld = bpy.data.lights.new('Sun', 'SUN'); ld.energy = energy; ld.color = color
    ld.angle = math.radians(2)
    ob = bpy.data.objects.new('Sun', ld); bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90 - elev), 0, math.radians(rot))
    return ob

def camera(loc, target, lens=35, name='Cam'):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    ob = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob

def setup_render(res=(1600, 900), samples=40):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    try:
        cp = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI', 'METAL'):
            try:
                cp.compute_device_type = kind
            except Exception:
                continue
            cp.refresh_devices()
            gpus = [d for d in cp.devices if d.type == kind]
            if gpus:
                for d in cp.devices:
                    d.use = d.type == kind
                s.cycles.device = 'GPU'
                print('RENDER DEVICE', kind, [d.name for d in gpus])
                break
        else:
            print('RENDER DEVICE CPU (no GPU backend found)')
    except Exception as e:
        print('GPU setup failed, CPU:', e)
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = 'AgX'
    try:
        s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    s.render.image_settings.file_format = 'PNG'
    s.view_settings.exposure = -1.0

def render(cam, path):
    s = bpy.context.scene
    s.camera = cam
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)

def tri_count(objs):
    t = 0
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles(); t += len(me.loop_triangles)
        o.evaluated_get(dg).to_mesh_clear()
    return t
