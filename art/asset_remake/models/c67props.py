"""New v0.2.1 quest props (nothing here replaces an existing model, and none of it is the robot).
Metres, Z up, front towards -Y. Objects named LOW_* are the game mesh; HI_* is detail that only gets baked into the textures.
Used by work/v021/export_v021.py: build(name) leaves the scene in memory and returns its export settings."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector, Matrix
from common import reset, new_obj, node_mat
HERE = os.path.dirname(os.path.abspath(__file__)); PI = math.pi
SCRIPT = os.path.join(HERE, 'work', 'misc', 'rc', 'Yellowtail-Regular.ttf')
T = lambda x, y, z: Matrix.Translation((x, y, z))
RX = lambda d: Matrix.Rotation(math.radians(d), 4, 'X')
RZ = lambda d: Matrix.Rotation(math.radians(d), 4, 'Z')
FRONT = RX(90)                                                  # local +Z becomes -Y (towards the viewer)
MAT = {}; FONT = {}


def mat(key, base, rough=.6, metal=0., scale=18, dirt=.3, dirt_col=(.10, .07, .05), bump=.08, edge=None, edge_amt=.8, emit=None, stretch=None, rust=0.):
    """node_mat plus worn edges (Cycles bevel node) in the colour of what lies under the paint."""
    m = node_mat('C67' + key, base, rough=rough, metal=metal, noise_scale=scale, dirt=dirt, dirt_col=dirt_col, bump=bump, stretch=stretch, rust=rust,
                 emit=emit, emit_strength=1.0 if emit else 0.)
    if edge:
        nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; p = nt.nodes['Principled BSDF']; old = p.inputs['Base Color'].links[0].from_socket
        bv = N('ShaderNodeBevel'); bv.samples = 8; bv.inputs['Radius'].default_value = .004; ge = N('ShaderNodeNewGeometry')
        dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L(bv.outputs[0], dt.inputs[0]); L(ge.outputs['Normal'], dt.inputs[1])
        mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .985; mr.inputs['From Max'].default_value = .90; L(dt.outputs['Value'], mr.inputs['Value'])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 45; tc = N('ShaderNodeTexCoord'); L(tc.outputs['Object'], nz.inputs['Vector'])
        r2 = N('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = .42; r2.inputs['From Max'].default_value = .58; L(nz.outputs['Fac'], r2.inputs['Value'])
        mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(mr.outputs[0], mu.inputs[0]); L(r2.outputs[0], mu.inputs[1])
        m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = edge_amt; L(mu.outputs[0], m2.inputs[0])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(m2.outputs[0], mx.inputs['Factor']); L(old, mx.inputs[6]); mx.inputs[7].default_value = (*edge, 1); L(mx.outputs[2], p.inputs['Base Color'])
    MAT[key] = m


def palette():
    MAT.clear()
    mat('Walnut', (.165, .070, .030), .42, scale=9, dirt=.55, dirt_col=(.060, .024, .012), stretch=.12, bump=.05, edge=(.34, .19, .10))
    mat('Cream', (.74, .64, .45), .38, scale=12, dirt=.22, dirt_col=(.36, .24, .13), bump=.02, edge=(.42, .30, .18), edge_amt=.35)
    mat('Brass', (.62, .41, .15), .30, 1., scale=22, dirt=.45, dirt_col=(.20, .115, .045), edge=(.86, .64, .30))
    MAT['RING'] = MAT['Brass'].copy(); MAT['RING'].name = 'C67RING'
    mat('Chrome', (.62, .63, .64), .20, 1., scale=20, dirt=.30, dirt_col=(.22, .18, .14))
    mat('Cloth', (.40, .28, .14), .95, scale=120, dirt=.6, dirt_col=(.17, .10, .05), bump=.35)
    mat('Dark', (.025, .021, .018), .75, scale=20, dirt=.3, bump=.05)
    mat('Ink', (.055, .035, .028), .7, bump=0, dirt=.15)
    mat('InkRed', (.46, .045, .030), .6, bump=0, dirt=.2)
    mat('Card', (.70, .58, .37), .92, scale=26, dirt=.35, dirt_col=(.40, .27, .14), bump=.10, edge=(.50, .37, .21))
    mat('String', (.58, .49, .34), .95, scale=90, dirt=.5, bump=.2)
    mat('Teal', (.075, .34, .34), .35, scale=7, dirt=.28, dirt_col=(.05, .10, .09), edge=(.55, .53, .48))
    mat('Enamel', (.22, .27, .20), .45, .2, scale=10, dirt=.45, dirt_col=(.10, .075, .045), edge=(.34, .27, .19))
    mat('Iron', (.055, .054, .052), .62, .8, scale=24, dirt=.45, dirt_col=(.105, .050, .024), bump=.25)
    mat('Steel', (.25, .26, .26), .45, .9, scale=16, dirt=.45, dirt_col=(.09, .07, .05), edge=(.58, .57, .54))
    mat('CoreGreen', (.13, .19, .13), .48, .2, scale=14, dirt=.4, dirt_col=(.06, .05, .035), edge=(.45, .44, .40))
    mat('Tin', (.42, .42, .40), .42, .9, scale=11, dirt=.5, dirt_col=(.16, .11, .07), edge=(.66, .65, .62))
    mat('Tape', (.085, .042, .024), .28, scale=60, dirt=.2, bump=.03)
    mat('Glass', (.030, .030, .060), .06, scale=8, dirt=.12, dirt_col=(.10, .09, .08), bump=0)
    mat('GlassEdge', (.12, .07, .16), .10, scale=8, dirt=.1, bump=0)
    mat('Dial', (.80, .62, .34), .35, scale=10, dirt=.15, bump=0, emit=(.55, .30, .09))
    mat('DialInk', (.10, .045, .02), .5, bump=0, dirt=0, emit=(.020, .008, .002))
    mat('LensDim', (.30, .10, .03), .15, bump=0, dirt=0, emit=(.20, .050, .008))
    mat('Spark', (1., .66, .30), .2, bump=0, dirt=0, emit=(1., .50, .13))
    mat('Bulb', (1., .85, .55), .12, bump=0, dirt=0, emit=(1., .74, .36))
    mat('BulbDead', (.33, .30, .26), .2, scale=30, dirt=.5, bump=0)
    mat('LampRed', (1., .20, .07), .15, bump=0, dirt=0, emit=(1., .16, .035))


class S:
    """One object made of several materials."""
    def __init__(s, name): s.bm = bmesh.new(); s.name = name; s.keys = []

    def i(s, k):
        if k not in s.keys: s.keys.append(k)
        return s.keys.index(k)

    def box(s, c, size, k, M=None, bevel=0.):
        r = bmesh.ops.create_cube(s.bm, size=1., matrix=(M or Matrix()) @ T(*c) @ Matrix.Diagonal((*size, 1)))
        fs = list({f for v in r['verts'] for f in v.link_faces})
        for f in fs: f.material_index = s.i(k)
        if bevel: bmesh.ops.bevel(s.bm, geom=list({e for f in fs for e in f.edges}), offset=bevel, segments=1, affect='EDGES', material=-1)
        return s

    def lathe(s, prof, n, M=None):
        """prof: (radius, height, material of the band that starts here)."""
        M = M or Matrix(); rings = []
        for r, z, _ in prof:
            rings.append([s.bm.verts.new(M @ Vector((0, 0, z)))] if r < 1e-6 else [s.bm.verts.new(M @ Vector((r * math.cos(2 * PI * a / n), r * math.sin(2 * PI * a / n), z))) for a in range(n)])
        for a, b, p in zip(rings, rings[1:], prof):
            if len(a) == len(b) == 1: continue
            for j in range(n):
                u = list(dict.fromkeys([a[j % len(a)], a[(j + 1) % len(a)], b[(j + 1) % len(b)], b[j % len(b)]]))
                s.bm.faces.new(u).material_index = s.i(p[2])
        return s

    def outline(s, pts, y0, y1, k, front=None, bevel=0., segs=2):
        """Front-view outline (x, z) pushed from y0 (front) to y1 (back); the front edge can be rounded."""
        f = [s.bm.verts.new((x, y0, z)) for x, z in pts]; b = [s.bm.verts.new((x, y1, z)) for x, z in pts]; n = len(pts)
        ff = s.bm.faces.new(f); ff.material_index = s.i(front or k); s.bm.faces.new(b[::-1]).material_index = s.i(k)
        for i in range(n): s.bm.faces.new((f[(i + 1) % n], f[i], b[i], b[(i + 1) % n])).material_index = s.i(k)
        if bevel: bmesh.ops.bevel(s.bm, geom=list(ff.edges), offset=bevel, segments=segs, affect='EDGES', profile=.5)
        return s

    def rod(s, p, q, r, k, n=6):
        p, q = Vector(p), Vector(q); d = q - p; M = Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        return s.lathe([(0, 0, k), (r, 0, k), (r, d.length, k), (0, d.length, k)], n, M)

    def path(s, pts, r, k, n=5):
        """Round wire along an open polyline."""
        P = [Vector(p) for p in pts]; m = len(P); rings = []
        for i in range(m):
            Q = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).to_track_quat('Z', 'Y').to_matrix()
            rings.append([s.bm.verts.new(P[i] + Q @ Vector((r * math.cos(2 * PI * j / n), r * math.sin(2 * PI * j / n), 0))) for j in range(n)])
        for a, b in zip(rings, rings[1:]):
            o = min(range(n), key=lambda o: sum((a[j].co - b[(j + o) % n].co).length for j in range(n)))
            for j in range(n): s.bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1 + o) % n], b[(j + o) % n])).material_index = s.i(k)
        for q in (rings[0][::-1], rings[-1]): s.bm.faces.new(q).material_index = s.i(k)
        return s

    def done(s):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:]); return new_obj(s.name, s.bm, [MAT[k] for k in s.keys])


def rrect(w, h, r, n=6, cx=0., cz=0., rb=None):
    """Rounded rectangle; rb = radius of the two lower corners."""
    o = []
    for sx, sz, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        q = r if sz > 0 or rb is None else rb; m = n if q > .025 else 2
        for i in range(m + 1): t = math.radians(a + 90 * i / m); o.append((cx + sx * (w / 2 - q) + q * math.cos(t), cz + sz * (h / 2 - q) + q * math.sin(t)))
    return o


def text(body, font, k, M, width=None, height=None, depth=.0006, spacing=1.):
    """Baked lettering in the local XY plane, centred, facing local +Z."""
    if font not in FONT: FONT[font] = bpy.data.fonts.load(font if os.path.isabs(font) else 'C:/Windows/Fonts/' + font)
    cu = bpy.data.curves.new(body, 'FONT'); cu.body = body; cu.font = FONT[font]; cu.align_x = cu.align_y = 'CENTER'; cu.size = 1; cu.space_character = spacing; cu.resolution_u = 5
    ob = bpy.data.objects.new('HI_' + body, cu); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.update()
    c = [Vector(v) for v in ob.bound_box]; lo = [min(v[i] for v in c) for i in (0, 1)]; hi = [max(v[i] for v in c) for i in (0, 1)]
    f = width / (hi[0] - lo[0]) if width else height / (hi[1] - lo[1])
    cu.extrude = depth / f; ob.matrix_world = M @ Matrix.Scale(f, 4) @ T(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, 0); cu.materials.append(MAT[k]); return ob


def ring_text(body, font, k, M, radius, size, span):
    """Letters set round a ring at one common size, read clockwise."""
    n = len(body)
    for i, c in enumerate(body):
        if c == ' ': continue
        ob = text(c, font, k, Matrix(), height=1.); f = size / .716                 # cap height of the font at size 1
        w = ob.data; w.extrude = .0006 / f; bb = [Vector(v) for v in ob.bound_box]; cx = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
        w.align_y = 'TOP_BASELINE' if hasattr(w, 'align_y') else w.align_y
        ob.matrix_world = M @ RZ(span / 2 - span * i / (n - 1)) @ T(0, radius - size / 2, 0) @ Matrix.Scale(f, 4) @ T(-cx, 0, 0)


def star(s, k, r, M, rays=12, thin=.10):
    for i in range(rays):
        a = 2 * PI * i / rays; L = r * (1 if i % 2 == 0 else .68); p = [(0, 0), (L * .34, -r * thin * .5), (L, 0), (L * .34, r * thin * .5)]; c, d = math.cos(a), math.sin(a)
        s.bm.faces.new([s.bm.verts.new(M @ Vector((x * c - y * d, x * d + y * c, .0006 + .0001 * (i % 2)))) for x, y in p]).material_index = s.i(k)
    s.lathe([(0, .0009, k), (r * .20, .0009, k)], 12, M)


# ------------------------------------------------------------------ the props
def ambrose():
    s = S('LOW_cabinet'); s.outline(rrect(.46, .50, .15, 7, 0, .27, .02), -.15, .15, 'Walnut', bevel=.016)
    s.outline(rrect(.395, .435, .122, 7, 0, .272, .015), -.162, -.145, 'Cream', bevel=.006, segs=1)
    s.box((0, 0, .030), (.470, .312, .016), 'Brass')
    for x in (-.17, .17):
        for y in (-.10, .10): s.box((x, y, .011), (.045, .045, .022), 'Dark')
    s.outline(rrect(.31, .145, .060, 5, 0, .398, .010), -.1655, -.155, 'Brass', front='Cloth')
    for i in range(5): s.box((0, -.170, .345 + .0265 * i), ((.292, .292, .292, .268, .205)[i], .010, .0065), 'Brass')
    D = T(0, -.160, .206) @ FRONT @ Matrix.Scale(.88, 4)
    s.lathe([(0, 0, 'Brass'), (.094, 0, 'Brass'), (.094, .008, 'Brass'), (.086, .013, 'Brass'), (.081, .006, 'Dial'), (0, .006, 'Dial')], 28, D)
    for x in (-.150, .150): s.lathe([(0, 0, 'Brass'), (.027, 0, 'Brass'), (.027, .004, 'Walnut'), (.022, .006, 'Walnut'), (.019, .026, 'Brass'), (.012, .028, 'Brass'), (0, .028, 'Brass')], 14, T(x, -.160, .098) @ FRONT)
    LN = T(0, -.160, .083) @ FRONT
    s.lathe([(0, 0, 'Brass'), (.030, 0, 'Brass'), (.030, .007, 'Brass'), (.0235, .010, 'Brass'), (.0215, .006, 'LensDim'), (0, .010, 'LensDim')], 20, LN)
    for x in (-.085, .085): s.box((x, 0, .532), (.018, .026, .028), 'Brass')
    s.path([(-.085, 0, .540), (-.066, 0, .560), (0, 0, .567), (.066, 0, .560), (.085, 0, .540)], .0075, 'Walnut', 6)
    s.outline(rrect(.37, .36, .10, 5, 0, .245, .012), .148, .155, 'Dark'); s.done()
    h = S('HI_detail'); star(h, 'Spark', .0185, LN @ T(0, 0, .0105))
    for i in range(41):
        a = 210 - 240 * i / 40; L = .013 if i % 5 == 0 else .007; h.box((.071 - L / 2, 0, .0066), (L, .0016 if i % 5 == 0 else .0009, .0008), 'DialInk', D @ RZ(a))
    h.box((.026, 0, .0072), (.062, .0020, .0010), 'InkRed', D @ RZ(118)); h.lathe([(.008, .0062, 'Brass'), (.008, .0085, 'Brass'), (0, .0085, 'Brass')], 14, D)
    for i in range(9): h.box((0, .1555, .13 + .028 * i), (.26, .0012, .009), 'Tin')
    for x in (-.165, .165):
        for z in (.10, .33): h.lathe([(.005, 0, 'Brass'), (.004, .0015, 'Brass'), (0, .002, 'Brass')], 10, T(x, .155, z) @ RX(-90))
    h.done()
    for i, t in enumerate(('55', '70', '90', '110', '140', '160')):
        a = math.radians(210 - 48 * i); text(t, 'arialbd.ttf', 'DialInk', D @ T(.047 * math.cos(a), .047 * math.sin(a), .0064), height=.0085)
    text('Rosaria', SCRIPT, 'Brass', T(0, -.1626, .3075) @ FRONT, width=.092, depth=.0008)
    return dict(rel='AmbroseRadioCabinet', res=1024, hero=('Dial', 'Cream', 'LensDim'), cage=.006, ao=.08, cmat='Wood', hull='all', ref='1950s walnut and Bakelite table radios; louvred front, big needle dial and chunky knobs like the radios in the base game')


def plinth():
    s = S('LOW_plinth'); n = 36
    s.lathe([(0, 0, 'Dark'), (.95, 0, 'Teal'), (.95, .085, 'Chrome'), (.965, .090, 'Chrome'), (.965, .112, 'Chrome'), (.93, .118, 'Cream'), (.82, .118, 'Teal'), (.82, .255, 'Chrome'),
             (.835, .260, 'Chrome'), (.835, .285, 'Chrome'), (.80, .292, 'Cream'), (0, .292, 'Cream')], n)
    random.seed(67)
    for i in range(18):
        if min(i, 18 - i) * 20 < 25: continue                    # left clear behind the placard
        k = 'BulbDead' if random.random() < .33 else 'Bulb'; s.lathe([(0, 0, k), (.026, 0, k), (.024, .018, k), (0, .032, k)], 6, RZ(-90 + 20 * i) @ T(.876, 0, .118))
    P = T(0, -.885, .118) @ RX(-14)
    for x in (-.27, .27): s.box((x, .014, .10), (.022, .016, .20), 'Chrome', P)
    s.box((0, 0, .275), (.84, .022, .270), 'Chrome', P); s.box((0, -.0085, .275), (.80, .016, .232), 'Card', P); s.done()
    h = S('HI_detail')
    for r0, r1 in ((.60, .625), (.640, .648)): h.lathe([(r0, .2915, 'Teal'), (r0, .2930, 'Teal'), (r1, .2930, 'Teal'), (r1, .2915, 'Teal')], 72)
    for i in range(24): h.box((.8205, 0, .186), (.006, .012, .105), 'Cream', RZ(15 * i + 7.5))
    h.box((0, -.0168, .208), (.62, .0012, .0045), 'InkRed', P); h.done(); F = P @ T(0, -.0168, 0)
    text('Tomorrow Shop', SCRIPT, 'InkRed', F @ T(0, 0, .300) @ FRONT, width=.70); text('THE HELP OF THE FUTURE, TODAY', 'georgiab.ttf', 'Ink', F @ T(0, 0, .184) @ FRONT, width=.60)
    return dict(rel='TomorrowShopPlinth', res=1024, hero=('Card',), boost=3.2, cage=.008, ao=.25, cmat='Metal', hull='plinth', ref='round robot-pod bases and teal, cream and chrome showroom finish of the base game; 1950s appliance showrooms')


def pricetag():
    s = S('LOW_tag'); w, h_ = .34, .215; c = .055; z1 = -.185; z0 = z1 - h_; ez = z1 - .024
    s.outline([(-w / 2, z0), (w / 2, z0), (w / 2, z1 - c), (w / 2 - c, z1), (-w / 2 + c, z1), (-w / 2, z1 - c)], -.0025, .0025, 'Card')
    for R_ in (FRONT, RX(-90)): s.lathe([(0, 0, 'Brass'), (.014, 0, 'Brass'), (.014, .0045, 'Brass'), (.0065, .0045, 'Dark'), (0, .0040, 'Dark')], 12, T(0, 0, ez) @ R_)
    s.path([(0, -.006, ez), (-.010, -.007, ez + .035), (-.020, -.004, -.10), (-.013, 0, -.035), (0, 0, 0), (.015, .001, -.04), (.018, .004, -.11), (.009, .007, ez + .035), (0, .006, ez)], .0022, 'String', 4); s.done()
    for k, M in (('f', T(0, -.0025, 0) @ FRONT), ('b', T(0, .0025, 0) @ RZ(180) @ FRONT)):
        Q = lambda z: M @ T(0, z, 0)
        text('$1,995', 'georgiab.ttf', 'InkRed', Q(z0 + .085), width=.265, depth=.0004); text('TOMORROW SHOP', 'arialbd.ttf', 'Ink', Q(z0 + .146), width=.19, depth=.0004); text('EASY TERMS', 'arialbd.ttf', 'Ink', Q(z0 + .024), width=.105, depth=.0004)
        b = S('HI_rule' + k); b.box((0, z0 + .0425, 0), (.25, .0022, .0008), 'InkRed', M); b.done()
    return dict(rel='TomorrowShopPriceTag', res=1024, hero=(), cage=.0012, ao=.05, cmat='Wood', hull='tag', ref='cardboard swing tags on string from 1950s shops; sign-painter serif price')


def pahorn():
    s = S('LOW_horn'); H = T(0, -.60, 0) @ RX(90 + 12); E, B, D = 'Enamel', 'Brass', 'Dark'
    s.lathe([(0, -.30, E), (.070, -.30, E), (.088, -.285, E), (.088, -.17, B), (.096, -.165, B), (.096, -.145, E), (.056, -.135, E), (.056, -.06, E), (.074, .02, E), (.082, .02, E), (.104, .09, E), (.114, .09, E),
             (.146, .155, E), (.158, .155, E), (.212, .215, E), (.236, .232, B), (.268, .232, B), (.268, .250, B), (.246, .252, D), (.150, .170, D), (.085, .06, D), (.050, -.05, D), (0, -.05, D)], 28, H)
    s.lathe([(0, .02, B), (.030, .02, B), (.046, .10, B), (.036, .165, B), (0, .190, B)], 12, H)
    s.box((0, -.010, 0), (.15, .020, .34), 'Iron', bevel=.005); s.box((0, -.215, .075), (.034, .40, .020), 'Iron'); s.rod((0, -.02, -.135), (0, -.33, .062), .011, 'Iron', 6)
    s.path([(0, -.115 + (.056 - .0031 * t) * math.cos(1.571 + t * .62), .014 + (.056 - .0031 * t) * math.sin(1.571 + t * .62)) for t in range(15)], .007, 'Iron', 4)
    s.box((0, -.330, .050), (.030, .030, .070), 'Iron')
    s.lathe([(.089, -.262, 'Iron'), (.099, -.262, 'Iron'), (.099, -.222, 'Iron'), (.089, -.222, 'Iron')], 20, H); s.done()
    h = S('HI_detail')
    for x in (-.05, .05):
        for z in (-.145, .145): h.lathe([(.013, 0, 'Iron'), (.013, .004, 'Iron'), (.008, .006, 'Iron'), (0, .006, 'Iron')], 6, T(x, -.020, z) @ FRONT)
    h.done()
    return dict(rel='UnionStationPAHorn', res=1024, hero=(), cage=.007, ao=.15, cmat='Metal', hull='horn', ref='1930s to 1950s station paging horns: stepped deco rings, bullet in the mouth, cast-iron scroll bracket')


def lens():
    s = S('LOW_lens'); M = T(0, 0, .096) @ FRONT; B, D = 'Brass', 'Dark'
    s.lathe([(0, -.185, 'Glass'), (.044, -.185, D), (.044, -.190, B), (.058, -.190, B), (.060, -.186, B), (.060, -.095, B), (.066, -.090, B), (.066, -.070, B), (.096, -.066, B), (.096, -.050, B), (.074, -.046, B), (.074, .030, D),
             (.082, .034, D), (.082, .098, D), (.076, .102, B), (.076, .128, B), (.088, .134, B), (.088, .186, B), (.085, .190, 'RING'), (.063, .190, D), (.060, .172, 'GlassEdge'), (.050, .170, 'Glass'), (0, .186, 'Glass')], 32, M)
    K = M @ RZ(52) @ T(.072, 0, -.005) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    s.lathe([(0, 0, B), (.007, 0, B), (.007, .012, B), (.014, .013, B), (.014, .026, B), (0, .027, B)], 10, K); s.done()
    h = S('HI_detail')
    for i in range(48): h.box((.0815, 0, .066), (.0040, .0050, .054), 'Steel', M @ RZ(7.5 * i))
    for i in range(6): h.lathe([(.0062, -.0505, 'Chrome'), (.0062, -.0480, 'Chrome'), (0, -.0480, 'Chrome')], 12, M @ RZ(60 * i + 15) @ T(.085, 0, 0))
    for z, r in ((.142, .088), (.178, .088), (-.176, .060), (-.104, .060)): h.lathe([(r - .002, z, D), (r + .0005, z, D), (r + .0005, z + .0016, D), (r - .002, z + .0016, D)], 64, M)
    h.done(); ring_text('COLUMBIA OPTICAL CO.   PORTLAND ORE.   5 IN. F/1.9', 'arialbd.ttf', 'Ink', M @ T(0, 0, .1901), .0742, .0090, 318)
    return dict(rel='HollywoodProjectorLens', res=1024, hero=('RING',), cage=.004, ao=.05, cmat='Metal', hull='all', ref='brass-barrelled 35 mm cinema projection lenses: maker, focal length and speed engraved round the front ring, knurled focus collar')


def core():
    s = S('LOW_core'); G, B, St, D = 'CoreGreen', 'Brass', 'Steel', 'Dark'
    pr = [(0, .022, B), (.060, .022, B), (.066, .030, B), (.066, .048, G), (.080, .054, G), (.080, .150, St)]
    for i in range(4): z = .156 + .016 * i; pr += [(.068, z, St), (.084, z + .002, St), (.084, z + .009, St), (.068, z + .011, St)]
    s.lathe(pr + [(.068, .222, G), (.078, .226, G), (.078, .258, B), (.066, .268, B), (0, .268, B)], 24)
    for i in range(3): s.lathe([(0, 0, B), (.008, 0, B), (.009, .024, B), (0, .024, B)], 8, RZ(120 * i + 90) @ T(.038, 0, 0))
    s.lathe([(0, .266, St), (.032, .266, St), (.032, .276, St), (.025, .278, 'LampRed'), (.024, .292, 'LampRed'), (.015, .305, 'LampRed'), (0, .309, 'LampRed')], 14)
    for x in (-.080, .080): s.box((x, 0, .243), (.012, .026, .026), St)
    s.path([(-.087, 0, .245), (-.087, 0, .318), (-.066, 0, .342), (.066, 0, .342), (.087, 0, .318), (.087, 0, .245)], .0058, St, 6); s.rod((-.045, 0, .342), (.045, 0, .342), .0105, D, 8)
    s.box((0, -.078, .102), (.094, .012, .070), 'Cream', bevel=.002); s.box((0, .077, .102), (.036, .012, .078), St); s.box((0, .0825, .102), (.022, .004, .062), 'LampRed'); s.done()
    h = S('HI_detail')
    for i in range(4): h.box((0, .0850, .080 + .0148 * i), (.024, .0012, .0026), D)
    for x in (-.040, .040):
        for z in (.073, .131): h.lathe([(.0032, 0, St), (.0026, .001, St), (0, .0012, St)], 8, T(x, -.084, z) @ FRONT)
    for i in range(0, 18, 2): h.box((.0775, 0, .242), (.0024, .0125, .024), D, RZ(20 * i))
    h.box((0, -.0843, .1035), (.074, .0008, .0012), 'InkRed'); h.done(); F = lambda z: T(0, -.0841, z) @ FRONT
    text('FOREMAN', 'arialbd.ttf', 'Ink', F(.117), width=.066, depth=.0004); text('LINE CONTROL CORE', 'arialbd.ttf', 'Ink', F(.0945), width=.066, depth=.0004); text('UNIT 1', 'arialbd.ttf', 'InkRed', F(.0815), width=.022, depth=.0004)
    return dict(rel='ForemanPortableCore', res=1024, hero=('Cream',), boost=2.4, cage=.003, ao=.05, cmat='Metal', hull='all', ref='cartridge shape of the base game fusion cores and valve-era plug-in modules; own markings')


def reels():
    s = S('LOW_tin'); w, d, t, hh = .50, .262, .0035, .046
    s.box((0, 0, t / 2), (w, d, t), 'Tin')
    for x in (-1, 1): s.box((x * (w - t) / 2, 0, hh / 2), (t, d, hh), 'Tin')
    for y in (-1, 1): s.box((0, y * (d - t) / 2, hh / 2), (w - 2 * t, t, hh), 'Tin')
    L = T(0, d / 2 + .003, hh) @ RX(76)                          # lid hinged open at the back: local +y runs up it, +z faces forward
    s.box((0, d / 2, -.001), (w + .006, d + .004, .0035), 'Tin', L)
    for x in (-1, 1): s.box((x * (w + .003) / 2, d / 2, .006), (.0035, d + .004, .016), 'Tin', L)
    s.box((0, d + .001, .006), (w + .003, .0035, .016), 'Tin', L)
    for x in (-.15, .15): s.rod((x - .02, d / 2 + .003, hh), (x + .02, d / 2 + .003, hh), .0045, 'Brass', 6)
    s.box((0, d / 2, .0014), (.30, .150, .0012), 'Card', L)
    for x in (-.121, .121):
        s.lathe([(0, .0045, 'Cream'), (.112, .0045, 'Cream'), (.112, .0070, 'Cream'), (.092, .0070, 'Tape'), (.092, .0255, 'Cream'), (.112, .0255, 'Cream'), (.112, .0285, 'Cream'), (.026, .0285, 'Brass'),
                 (.024, .0335, 'Brass'), (.009, .0335, 'Dark'), (.008, .0275, 'Dark'), (0, .0275, 'Dark')], 32, T(x, 0, 0))
    s.done(); h = S('HI_detail'); tilt = (20, 68)
    for x, a0 in zip((-.121, .121), tilt):
        for j in range(3):                                       # three windows in each flange, showing the wound tape
            P = [(r, a0 + 120 * j + 82 * i / 10) for r, rg in ((.097, range(11)), (.043, range(10, -1, -1))) for i in rg]
            h.bm.faces.new([h.bm.verts.new((x + r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), .0288)) for r, a in P]).material_index = h.i('Tape')
            h.box((.0165, 0, .0336), (.013, .005, .0006), 'Dark', T(x, 0, 0) @ RZ(120 * j))
    for i in range(3): h.box((0, .078 + .016 * i, .0022), (.25, .0012, .0005), 'Ink', L)
    h.done(); text('ARCHIVE', 'georgiab.ttf', 'InkRed', L @ T(0, .184, .0021), width=.17, depth=.0004); text('2 REELS - DO NOT ERASE', 'arialbd.ttf', 'Ink', L @ T(0, .137, .0021), width=.22, depth=.0004)
    for x, a0, c in zip((-.121, .121), tilt, 'AB'): a = math.radians(a0 - 19); text(c, 'georgiab.ttf', 'InkRed', T(x + .07 * math.cos(a), .07 * math.sin(a), .0288), height=.014, depth=.0004)
    return dict(rel='ArchiveTapeReels', res=1024, hero=('Card', 'Cream'), boost=1.7, cage=.0025, ao=.06, cmat='Metal', hull='tin', ref='quarter-inch tape on three-window reels in a hinged film tin')


ASSETS = dict(ambrose=ambrose, plinth=plinth, pricetag=pricetag, pahorn=pahorn, lens=lens, core=core, reels=reels)


def build(name):
    reset(); FONT.clear(); palette(); return ASSETS[name]()
