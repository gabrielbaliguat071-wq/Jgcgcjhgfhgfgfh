"""Photoreal (Blender Cycles) shots for clue #2. usage: python fairy.py <assets> <shot> <outprefix> <w> <h> <spp> <seconds> <fps> a-b[:step]
CC0 scans: Poly Haven. The photo, the book cover and the cut-outs are the real 1917/1922 material. Metres."""
import bpy, sys, math, random, os, glob
import numpy as np
from mathutils import Vector as V, noise, Euler, Matrix
from mathutils.bvhtree import BVHTree
A, SHOT, OUT, W, H, SPP, DUR, FPS, FR = sys.argv[1:10]; A = os.path.abspath(A); DUR = float(DUR); FPS = float(FPS); PUB = os.path.abspath(os.path.dirname(__file__) + '/../../public/inside/clue2')
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data
def link(o): S.collection.objects.link(o); return o
def mesh(n, v, f, m=None, uv=None, smooth=True):
    e = D.meshes.new(n); e.from_pydata(v, [], f); e.update(); [setattr(p, 'use_smooth', smooth) for p in e.polygons]
    if m: e.materials.append(m)
    if uv:
        u = e.uv_layers.new()
        for l in e.loops: u.data[l.index].uv = uv[l.vertex_index]
    return e
def obj(n, e, p=(0, 0, 0), r=(0, 0, 0)): o = link(D.objects.new(n, e)); o.location = p; o.rotation_euler = r; return o
class M:
    def __init__(s, n): s.m = D.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(x for x in s.t.nodes if x.type == 'BSDF_PRINCIPLED'); s.o = next(x for x in s.t.nodes if x.type == 'OUTPUT_MATERIAL')
    def n(s, k, inp={}, **kw):
        x = s.t.nodes.new(k); [setattr(x, a, b) for a, b in kw.items()]
        for a, b in inp.items():
            if hasattr(b, 'is_output'): s.t.links.new(b, x.inputs[a])
            else: x.inputs[a].default_value = b
        return x
    def set(s, **k):
        for a, b in k.items():
            i = s.b.inputs[a.replace('_', ' ')]
            if hasattr(b, 'is_output'): s.t.links.new(b, i)
            else: i.default_value = b
        return s
    def out(s, sh): s.t.links.new(sh, s.o.inputs[0]); return s
    def img(s, f, vec=None, data=False, clip=False):
        i = D.images.load(f, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return s.n('ShaderNodeTexImage', {'Vector': vec} if vec else {}, image=i, extension='CLIP' if clip else 'REPEAT').outputs['Color']
    def scan(s, n, scale, tint=(1, 1, 1, 1), nor=1.0):
        v = s.n('ShaderNodeMapping', {'Vector': s.n('ShaderNodeTexCoord').outputs['UV'], 'Scale': (scale,) * 3}).outputs[0]; f = f'{A}/{n}_'
        return s.n('ShaderNodeMix', {0: 1.0, 6: s.img(f + 'Diffuse.jpg', v), 7: tint}, data_type='RGBA', blend_type='MULTIPLY').outputs[2], s.img(f + 'Rough.jpg', v, True), s.n('ShaderNodeNormalMap', {'Strength': nor, 'Color': s.img(f + 'nor_gl.jpg', v, True)}).outputs[0]
def plane(n, w, h, mat, nx=1, ny=1, z=lambda x, y: 0, uvs=1): 
    v = [((i / nx - .5) * w, (j / ny - .5) * h, z(i / nx - .5, j / ny - .5)) for j in range(ny + 1) for i in range(nx + 1)]
    return mesh(n, v, [[j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i] for j in range(ny) for i in range(nx)], mat, [(i / nx * uvs, j / ny * uvs * (h / w if uvs != 1 else 1)) for j in range(ny + 1) for i in range(nx + 1)])
def box(n, s, mat, bev=.001):
    x, y, z = (q / 2 for q in s); v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; e = mesh(n, v, [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], mat, smooth=False); o = obj(n, e)
    u = e.uv_layers.new()
    for p in e.polygons:
        ax = max(range(3), key=lambda k: abs(p.normal[k]))
        for l in p.loop_indices: c = e.vertices[e.loops[l].vertex_index].co; q = [c[k] for k in range(3) if k != ax]; u.data[l].uv = (q[0] * 4, q[1] * 4)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 4; return o
def rod(n, prof, mat, sg=48):
    v = [(math.cos(j / sg * math.tau) * r, math.sin(j / sg * math.tau) * r, z) for r, z in prof for j in range(sg)]; N = len(prof); f = [[i * sg + j, i * sg + (j + 1) % sg, (i + 1) * sg + (j + 1) % sg, (i + 1) * sg + j] for i in range(N - 1) for j in range(sg)] + [list(range(sg))[::-1], [(N - 1) * sg + j for j in range(sg)]]; return mesh(n, v, f, mat)
def model(n, pick=None):
    with D.libraries.load(f'{A}/{n}/{n}.blend') as (s, d): d.objects = [x for x in s.objects if not x.startswith('wdg')]
    for i in D.images:
        if i.filepath.startswith('//') or (n in i.filepath and not os.path.exists(i.filepath)):
            q = glob.glob(f'{A}/{n}/**/' + os.path.basename(i.filepath.replace('\\', '/')), recursive=True)
            if q: i.filepath = q[0]
    return {o.name: o for o in d.objects if o and o.type == 'MESH' and (not pick or pick(o.name))}
def put(o, p, r=(0, 0, 0), s=1): q = D.objects.new(o.name, o.data); q.location = p; q.rotation_euler = r; q.scale = (s,) * 3; return link(q)
def world(h, rot, st, col=None):
    w = D.worlds.new('w'); S.world = w; w.use_nodes = True; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); bg.inputs[1].default_value = st
    if h is None: bg.inputs[0].default_value = col; return
    e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(f'{A}/{h}.hdr'); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = rot; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Generated'], m.inputs['Vector']); t.links.new(m.outputs[0], e.inputs['Vector']); t.links.new(e.outputs[0], bg.inputs[0])
def light(k, p, e, col, size=.1, aim=None, ang=None):
    l = D.lights.new(k, k); l.energy = e; l.color = col; o = link(D.objects.new(k, l)); o.location = p
    if k == 'SUN': l.angle = size
    elif k == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if ang: l.spot_size = ang; l.spot_blend = .8
    if aim is not None: o.rotation_euler = (V(aim) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    return o
cam = D.cameras.new('c'); co = link(D.objects.new('cam', cam)); S.camera = co; cam.clip_start = .005; cam.dof.use_dof = True
def look(p, l, f): co.location = p; co.rotation_euler = (V(l) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.dof.focus_distance = (V(f) - V(p)).length
def lens(mm, fs): cam.lens = mm; cam.dof.aperture_fstop = fs
sm = lambda t: t * t * (3 - 2 * t); mix = lambda a, b, t: V(a) * (1 - t) + V(b) * t; anim = []; expo = 0

def photo(p, r, w=.2, fade=None):
    m = M('photo'); uv = m.n('ShaderNodeTexCoord').outputs['UV']; mp = m.n('ShaderNodeMapping', {'Vector': uv, 'Location': (-.04, -.055, 0), 'Scale': (1.08, 1.11, 1)}).outputs[0]; c = m.img(f'{PUB}/photo.jpg', mp, clip=True); x = m.n('ShaderNodeSeparateXYZ', {0: mp}); rng = lambda q: m.n('ShaderNodeMath', {0: m.n('ShaderNodeMath', {0: q, 1: .5, 2: .5}, operation='COMPARE').outputs[0], 1: 1.0}, operation='MULTIPLY').outputs[0]
    k = m.n('ShaderNodeMath', {0: rng(x.outputs[0]), 1: rng(x.outputs[1])}, operation='MULTIPLY').outputs[0]
    if fade: fd = m.n('ShaderNodeValue'); k = m.n('ShaderNodeMath', {0: k, 1: fd.outputs[0]}, operation='MULTIPLY').outputs[0]; anim.append(lambda T: setattr(fd.outputs[0], 'default_value', fade(T)))
    nz = m.n('ShaderNodeTexNoise', {'Vector': uv, 'Scale': 60.0, 'Detail': 6.0}).outputs[0]
    m.set(Base_Color=m.n('ShaderNodeMix', {0: k, 6: (.72, .66, .53, 1), 7: c}, data_type='RGBA').outputs[2], Roughness=.42, Specular_IOR_Level=.35, Normal=m.n('ShaderNodeBump', {'Strength': .05, 'Distance': .001, 'Height': nz}).outputs[0])
    o = obj('photo', plane('photo', w, w * 1362 / 1912 * 1.03, m.m, 40, 30, lambda x, y: .012 * (x * 2) ** 4 * (1 if x > 0 else .5) + .004 * (y * 2) ** 4 if not fade else 0), p, r); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .0004; s.offset = -1; return o
def book(p, r, open_=0):
    w, h, t = .147, .2245, .026; cl = M('cloth'); nz = cl.n('ShaderNodeTexNoise', {'Vector': cl.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 900.0}).outputs[0]; cl.set(Base_Color=(.23, .1, .03, 1), Roughness=.75, Normal=cl.n('ShaderNodeBump', {'Strength': .25, 'Distance': .0003, 'Height': nz}).outputs[0])
    pg = M('pages'); wv = pg.n('ShaderNodeTexWave', {'Vector': pg.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 260.0, 'Distortion': 1.5, 'Detail': 2.0}, bands_direction='Z').outputs[0]; pg.set(Base_Color=pg.n('ShaderNodeMix', {0: wv, 6: (.42, .33, .2, 1), 7: (.68, .58, .4, 1)}, data_type='RGBA').outputs[2], Roughness=.9)
    cv = M('cover'); c = cv.img(f'{PUB}/cover.jpg'); cv.set(Base_Color=c, Roughness=.62, Specular_IOR_Level=.3, Normal=cv.n('ShaderNodeBump', {'Strength': .3, 'Distance': .0004, 'Height': cv.n('ShaderNodeRGBToBW', {0: c}).outputs[0]}).outputs[0])
    e = D.objects.new('book', None); link(e); e.location = p; e.rotation_euler = r; L = []
    for z in (.0012, t - .0012): q = box('board', (w, h, .0024), cl.m, .0008); q.location.z = z; L.append(q)
    q = box('pages', (w - .006, h - .008, t - .0052), pg.m, .0004); q.location = (.0, 0, t / 2); L.append(q); q = box('spine', (.004, h, t), cl.m, .0018); q.location = (-w / 2, 0, t / 2); L.append(q)
    q = obj('cover', plane('cover', w - .001, h - .001, cv.m), (0, 0, t + .0001)); L.append(q)
    for q in L: q.parent = e
    return e
def desk():
    m = M('table'); c, r, n = m.scan('wood_table_001', 1.0, (.42, .33, .27, 1), .8); m.set(Base_Color=c, Roughness=r, Normal=n); obj('table', plane('table', 3, 3, m.m, 1, 1, uvs=2.6), (0, .6, 0)); wl = M('wall').set(Base_Color=(.05, .035, .025, 1), Roughness=.9); obj('wall', plane('wall', 5, 3, wl.m), (0, 1.35, .8), (math.pi / 2, 0, 0))
    L = model('vintage_oil_lamp'); B = model('decorative_book_set_01'); g = M('glass'); tr = g.n('ShaderNodeBsdfTransparent', {0: (1, .97, .92, 1)}).outputs[0]; gl = g.n('ShaderNodeBsdfGlossy', {'Roughness': .03}).outputs[0]; g.out(g.n('ShaderNodeMixShader', {0: g.n('ShaderNodeLayerWeight', {'Blend': .25}).outputs['Fresnel'], 1: tr, 2: gl}).outputs[0])
    fm = M('flame'); fm.out(fm.n('ShaderNodeEmission', {0: (1, .42, .1, 1), 1: 26.0}).outputs[0]); lp = V((-.115 if SHOT == 'book' else -.17, .36, 0))
    for k, o in L.items():
        if 'glass' in k: o.data.materials[0] = g.m
        if 'flame' in k: o.data.materials[0] = fm.m
        put(o, lp + o.matrix_world.translation * 0, (0, 0, .6), .72)
    pl = light('POINT', lp + V((.0, -.0, .235)), 30, (1, .6, .3), .02); anim.append(lambda T: setattr(pl.data, 'energy', 30 * (1 + .05 * math.sin(T * 11) + .04 * math.sin(T * 17.3 + 1))))
    bs = list(B.values()); z = 0
    for i, k in enumerate(()):
        o = bs[k % len(bs)]; th = o.dimensions.x; put(o, (.28 + .012 * i, .44 - .11 + .006 * i, z + th * 0 + (.021)), (0, math.pi / 2, .15 * (-1) ** i * .8 + .1), 1).location = V((.17 + .008 * i, .43, z + .021)); z += .0425
    c = model('mantel_clock_01'); [put(o, V((.2, .62, 0)) + (V((0, -.06 * 1, .09)) if 'glass' in k else V()), (0, 0, -.0), 1) for k, o in c.items() if 'glass' not in k]
    world('st_fagans_interior', 1.0, .16); light('AREA', (-.5, -.1, .9), 9, (1, .68, .4), .3, (0, .1, 0)); light('AREA', (1.2, -.2, 1.0), 12, (.45, .6, 1), .7, (0, .1, 0))
def magnifier(tilt=.0):
    o = list(model('magnifying_glass_01').values())[0]; g = M('lens'); gl = g.n('ShaderNodeBsdfGlass', {'Roughness': 0.0, 'IOR': 1.62}).outputs[0]; g.out(g.n('ShaderNodeMixShader', {0: g.n('ShaderNodeLightPath').outputs['Is Shadow Ray'], 1: gl, 2: g.n('ShaderNodeBsdfTransparent', {0: (.96, .96, .96, 1)}).outputs[0]}).outputs[0])
    for i, m in enumerate(o.data.materials):
        if 'lens' in m.name: o.data.materials[i] = g.m
    q = put(o, (0, 0, .05)); lo = min(v.co.z for v in o.data.vertices); hi = max(v.co.z for v in o.data.vertices); return q, hi - (hi - lo) * .245
def forest(rot, st, sunrot, se):
    world('monbachtal_riverbank', rot, st); l = light('SUN', (0, 0, 3), se, (1, .85, .62), .02); l.rotation_euler = sunrot
def surf(o):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); mw = o.matrix_world; b = BVHTree.FromPolygons([mw @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]); return lambda x, y: (b.ray_cast(V((x, y, 5)), V((0, 0, -1)))[0] or None)
def growth(z, spots, R, n_moss, n_sor, n_fern, avoid=lambda x, y: False):
    ms = [o for k, o in model('moss_01').items() if 'LOD0' in k]; so = list(model('shrub_sorrel_01').values()); fe = list(model('fern_02').values()); cx, cy, rx, ry = spots
    for n, L, s0, s1 in ((n_moss, ms, .8, 1.7), (n_sor, so, .5, 1.0)):
        for _ in range(n):
            x, y = cx + R.gauss(0, .5) * rx, cy + R.gauss(0, .5) * ry
            if L is so and avoid(x, y) or z(x, y) is None: continue
            put(R.choice(L), z(x, y) - V((0, 0, .002)), (R.uniform(-.25, .25), R.uniform(-.25, .25), R.uniform(0, 6.28)), R.uniform(s0, s1))
    return fe
def gnd(z=0):
    m = M('ground'); c, r, n = m.scan('forest_ground_04', 1, (.75, .75, .68, 1)); m.set(Base_Color=c, Roughness=r, Normal=n); return obj('g', plane('g', 14, 14, m.m, uvs=9), (0, 0, z))
def boxcam():
    lt = M('leather'); v = lt.n('ShaderNodeTexCoord').outputs['UV']; lt.set(Base_Color=(.009, .007, .006, 1), Roughness=.5, Specular_IOR_Level=.5, Normal=lt.n('ShaderNodeNormalMap', {'Strength': 1.0, 'Color': lt.img(f'{A}/leather_red_02_nor_gl.jpg', lt.n('ShaderNodeMapping', {'Vector': v, 'Scale': (1.3,) * 3}).outputs[0], True)}).outputs[0])
    br = M('brass'); nz = br.n('ShaderNodeTexNoise', {'Vector': br.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 120.0, 'Detail': 8.0}).outputs[0]; br.set(Base_Color=br.n('ShaderNodeMix', {0: nz, 6: (.32, .19, .07, 1), 7: (.75, .52, .22, 1)}, data_type='RGBA').outputs[2], Metallic=1.0, Roughness=br.n('ShaderNodeMapRange', {0: nz, 3: .2, 4: .55}).outputs[0]); gl = M('gl').set(Base_Color=(.01, .012, .02, 1), Roughness=.03, Coat_Weight=1.0, Specular_IOR_Level=.9)
    e = D.objects.new('cam_root', None); link(e); w, d, h = .082, .13, .105; L = []
    b = box('body', (w, d, h), lt.m, .003); L.append(b); f = box('front', (w - .004, .004, h - .004), lt.m, .0015); f.location = (0, -d / 2 - .001, 0); L.append(f)
    for z in (-h / 2 + .002, h / 2 - .002): q = box('trim', (w + .001, .0022, .0022), br.m, .0005); q.location = (0, -d / 2 - .003, z); L.append(q)
    for x in (-w / 2 + .002, w / 2 - .002): q = box('trim', (.0022, .0022, h), br.m, .0005); q.location = (x, -d / 2 - .003, 0); L.append(q)
    def face(n, prof, m, x, z, y=0): q = obj(n, rod(n, prof, m), (x, -d / 2 - .003 + y, z), (math.pi / 2, 0, 0)); L.append(q)
    face('ring', [(.0185, 0), (.0185, .003), (.017, .0042), (.0128, .0042), (.0118, .001), (.0118, 0)], br.m, 0, -.012); face('dark', [(.012, 0), (.012, .0012)], gl.m, 0, -.012); s = obj('len', rod('len', [(.0112 * math.cos(a), .0045 * math.sin(a)) for a in np.linspace(0, 1.5, 24)], gl.m), (0, -d / 2 - .0035, -.012), (math.pi / 2, 0, 0)); L.append(s)
    for x in (-.023, .023): face('vf', [(.0078, 0), (.0078, .002), (.0062, .002), (.0062, .0004)], br.m, x, .033); face('vg', [(.0062, 0), (.0062, .001)], gl.m, x, .033)
    hc = D.curves.new('handle', 'CURVE'); hc.dimensions = '3D'; hc.bevel_depth = .0032; hc.bevel_resolution = 4; sp = hc.splines.new('BEZIER'); sp.bezier_points.add(2)
    for i, (y, z) in enumerate(((-.034, .001), (0, .017), (.034, .001))): bp = sp.bezier_points[i]; bp.co = (0, y, h / 2 + z); bp.handle_left_type = bp.handle_right_type = 'AUTO'
    hc.materials.append(lt.m); L.append(link(D.objects.new('handle', hc)))
    for y in (-.036, .036): q = obj('knob', rod('knob', [(.0045, 0), (.0045, .002), (.003, .0035)], br.m), (0, y, h / 2)); L.append(q)
    lev = box('lever', (.006, .004, .009), br.m, .001); lev.location = (w / 2 + .002, -d / 2 + .012, .012); L.append(lev); anim.append(lambda T: setattr(lev.location, 'z', .012 - .01 * sm(min(1, max(0, (T - DUR + .35) / .12)))) if SHOT == 'cam' else None)
    for q in L: q.parent = e
    return e
def cut(n, p, hgt, yaw, lean=0):
    m = M('paper_' + n); f = f'{A}/fairy_{n}'; im = D.images.load(f + '.png', check_existing=True); a = m.img(f + '_a.png', data=True); c = m.img(f + '.png'); bk = m.n('ShaderNodeNewGeometry').outputs['Backfacing']; fib = m.n('ShaderNodeTexNoise', {'Vector': m.n('ShaderNodeTexCoord').outputs['UV'], 'Scale': 180.0, 'Detail': 8.0}).outputs[0]
    col = m.n('ShaderNodeMix', {0: bk, 6: c, 7: (.74, .68, .55, 1)}, data_type='RGBA').outputs[2]; m.set(Base_Color=col, Roughness=.85, Alpha=a, Normal=m.n('ShaderNodeBump', {'Strength': .25, 'Distance': .0004, 'Height': fib}).outputs[0]); trn = m.n('ShaderNodeBsdfTranslucent', {0: col}).outputs[0]
    ms = m.n('ShaderNodeMixShader', {0: .25, 1: m.b.outputs[0], 2: trn}).outputs[0]; m.out(m.n('ShaderNodeMixShader', {0: a, 1: m.n('ShaderNodeBsdfTransparent').outputs[0], 2: ms}).outputs[0]); m.b.inputs['Alpha'].default_value = 1; [m.t.links.remove(l) for l in list(m.b.inputs['Alpha'].links)]
    w = hgt * im.size[0] / im.size[1]; e = D.objects.new('fairy', None); link(e); e.location = p; q = obj('paper', plane('paper', w, hgt, m.m, 24, 24, lambda x, y: .05 * hgt * (x * 2) ** 2 + .02 * hgt * math.sin(y * 5 + x * 3)), (0, 0, hgt / 2), (math.pi / 2 + lean, 0, 0)); q.parent = e
    st = M('pin').set(Base_Color=(.62, .6, .57, 1), Metallic=1.0, Roughness=.22); pr = M('pearl').set(Base_Color=(.8, .74, .64, 1), Roughness=.16, Coat_Weight=.8); x = -.02 * hgt
    for o in (obj('pin', rod('pin', [(.0007, -.03), (.0009, hgt * .86)], st.m, 16), (x, .006, 0)), obj('head', rod('head', [(.0001 + .0042 * math.sin(a), hgt * .86 - .0042 * math.cos(a)) for a in np.linspace(0, math.pi, 20)], pr.m, 32), (x, .006, 0))): o.parent = e
    ph = p[0] * 40; anim.append(lambda T: setattr(e, 'rotation_euler', (0, 0, yaw + .05 * math.sin(T * 1.9 + ph)))); return e

R = random.Random(5)
if SHOT in ('book', 'lens', 'book2'):
    desk()
    if SHOT == 'book':
        book((.0, .1, 0), (0, 0, .06)); q, LC = magnifier(); q.location = (.125, .02, .012); q.rotation_euler = (math.pi / 2, 0, .35); lens(44, 4.5)
        def camf(T): k = sm(T / DUR); look(mix((.05, -.36, .37), (.02, -.22, .35), k), mix((-.01, .19, .05), (-.005, .165, .035), k), (0, .16, .026))
    elif SHOT == 'lens':
        photo((0, .1, .0006), (0, 0, .04), .2); book((.2, .22, 0), (0, 0, -.25)); q, LC = magnifier(); lens(46, 6.3)
        def mg(T): k = sm(T / DUR); p = mix((.075, .035, .058), (-.02, .085, .05), k); r = Euler((math.pi / 2 - .06, 0, .55 - .15 * k)); q.rotation_euler = r; q.location = p - r.to_matrix() @ V((0, 0, LC))
        anim.append(mg)
        def camf(T): k = sm(T / DUR); look(mix((.03, -.16, .33), (.0, -.06, .29), k), mix((.01, .115, 0), (-.01, .1, .0), k), mix((.03, .07, .0), (-.02, .085, 0), k))
    else:
        book((-.0, .12, 0), (0, 0, -.35)); photo((.12, .0, .0006), (0, 0, .5), .16); q, LC = magnifier(); q.location = (-.1, .0, .012); q.rotation_euler = (math.pi / 2, 0, -.6); lens(42, 3.5)
        def camf(T): k = sm(T / DUR); look(mix((-.17, -.3, .24), (.03, -.32, .25), k), mix((-.03, .2, .06), (-.02, .2, .06), k), (0, .1, .026))
    expo = .25
elif SHOT in ('beck', 'cam'):
    forest(2.4, 1.25, (.85, .1, -.5), 4.5); gnd(-.36); rk = model('rock_moss_set_01'); r0 = put(rk['rock_moss_set_01_rock03'], (0, 0, -.42), (0, 0, .4), .38); z = surf(r0); fe = growth(z, (0, 0, .5, .4), R, 130, 14, 0, lambda x, y: abs(x) < .09 and -.35 < y < .1)
    for x, y, zz, s, a, k in ((-.62, -.12, -.36, .7, .3, 0), (.66, .1, -.36, .75, 2, 1), (.5, .8, -.36, .9, 4, 2), (-.75, .75, -.36, 1, 5, 1), (.05, 1.2, -.36, 1, 1, 2), (-1.4, 1.6, -.36, 1.2, 1, 1), (1.4, 1.8, -.36, 1.2, 3, 2)): put(fe[k % len(fe)], (x, y, zz), (0, 0, a), s)
    for i, (x, y, s) in enumerate(((-1.1, 1.4, .4), (1.2, 1.1, .35), (.3, 2.4, .5))): put(list(rk.values())[i + 1], (x, y, -.42), (0, 0, i * 2), s)
    e = boxcam(); hs = [z(x, y).z for x in (-.035, .035) for y in (-.055, .055)]; top = max(hs); e.location = (0, 0, top + .044); e.rotation_euler = (0, 0, .28); P = V((0, 0, top + .05))
    if SHOT == 'beck':
        lens(32, 2.8)
        def camf(T): k = sm(T / DUR); look(P + mix((-.36, -.66, .09), (-.12, -.44, .09), k), P + mix((-.03, .1, .05), (0, 0, .025), k), P + V((0, -.06, 0)))
    else:
        lens(50, 4)
        def camf(T): k = sm(T / DUR); look(P + mix((.2, -.42, .07), (.07, -.27, .0), k), P + mix((0, 0, .01), (.002, -.02, -.006), k), P + V((.018, -.066, -.01)))
    expo = .35
elif SHOT == 'dark':
    world(None, 0, .02, (.6, .05, .02, 1)); m = M('bench'); c, r, n = m.scan('wood_table_001', 1.0, (.4, .35, .3, 1)); m.set(Base_Color=c, Roughness=r, Normal=n); obj('t', plane('t', 3, 3, m.m, uvs=2.4)); en = M('enamel').set(Base_Color=(.78, .76, .7, 1), Roughness=.18, Coat_Weight=.5); w, h = .3, .24
    q = box('floor', (w, h, .004), en.m); q.location.z = .004
    for x, y, sx, sy in ((-w / 2, 0, .006, h), (w / 2, 0, .006, h), (0, -h / 2, w, .006), (0, h / 2, w, .006)): q = box('side', (sx, sy, .045), en.m, .0025); q.location = (x, y, .024)
    photo((.0, .0, .0075), (0, 0, .06), .235, fade=lambda T: sm(min(1, max(0, (T - .25) / (DUR * .62)))))
    wt = M('liquid'); vv = wt.n('ShaderNodeTexCoord').outputs['Object']; ns = wt.n('ShaderNodeTexNoise', {'Vector': vv, 'Scale': 17.0, 'Detail': 2.0}, noise_dimensions='4D'); bp = wt.n('ShaderNodeBump', {'Strength': .5, 'Distance': .006, 'Height': ns.outputs[0]}).outputs[0]; anim.append(lambda T: setattr(ns.inputs['W'], 'default_value', T * .9))
    wt.out(wt.n('ShaderNodeMixShader', {0: wt.n('ShaderNodeFresnel', {'IOR': 1.45, 'Normal': bp}).outputs[0], 1: wt.n('ShaderNodeBsdfRefraction', {'IOR': 1.12, 'Roughness': 0.0, 'Normal': bp}).outputs[0], 2: wt.n('ShaderNodeBsdfGlossy', {'Roughness': .02, 'Normal': bp}).outputs[0]}).outputs[0]); lq = obj('liq', plane('liq', w - .006, h - .006, wt.m), (0, 0, .02)); lq.visible_shadow = False
    light('AREA', (-.45, .5, .6), 4.2, (1, .07, .025), .16, (0, 0, 0)); light('AREA', (.6, -.1, .7), 1.6, (1, .12, .05), .3, (0, 0, 0)); lens(34, 5.6); expo = .1
    def camf(T): k = sm(T / DUR); look(mix((.05, -.3, .44), (.0, -.17, .4), k), mix((0, .01, .0), (0, .005, 0), k), (0, 0, .008))
else:
    forest(2.4, 1.2, (.85, .15, -.55 if SHOT == 'truth' else 2.4), 4.6); gnd(-.3); rk = model('rock_moss_set_01'); r0 = put(rk['rock_moss_set_01_rock02'], (0, 0, -.42), (0, 0, 1.2), .36); z = surf(r0); FP = ((-.1, .0), (.004, -.015), (.112, .005))
    fe = growth(z, (0, 0, .3, .26), R, 1500, 26, 0, lambda x, y: y < .02 and abs(x) < .22 or min((x - a) ** 2 + (y - b) ** 2 for a, b in FP) < .003)
    for x, y, s, a, k in ((-.7, .5, .6, .3, 0), (.7, .45, .6, 2, 1), (.0, .85, .8, 4, 2), (-.9, -.5, .7, 5, 1), (.95, -.3, .7, 1, 2), (1.2, 1.3, 1, 1, 1), (-1.1, 1.4, 1, 3, 2), (1.0, .1, .7, 3, 0)): put(fe[k % len(fe)], (x, y, -.3), (0, 0, a), s)
    for i, (x, y, s) in enumerate(((-1.5, 1.4, .4), (1.7, .4, .4), (.5, 2.2, .5), (-1.6, -.6, .35))): put(list(rk.values())[i], (x, y, -.4), (0, 0, i * 2), s)
    tops = [z(x, y).z for x, y in FP]; [cut(n, (x, y, t + .004), h, yw) for n, (x, y), t, h, yw in zip('abc', FP, tops, (.15, .155, .165), (.12, 0, -.1))]; P = V((0, 0, sum(tops) / 3 + .085))
    if SHOT == 'truth':
        lens(40, 5)
        def camf(T): k = sm(min(1, max(0, (T - DUR * .22) / (DUR * .78)))); a = -1.32 * k; r = .62 - .16 * k; look(P + V((math.sin(a) * r, -math.cos(a) * r, .03 + .03 * k)), P + V((0, 0, .002)), P + V((-.1 * k, 0, 0)))
    else:
        lens(48, 5.6)
        def camf(T): k = sm(T / DUR); a = math.pi + mix((.75, 0, 0), (.5, 0, 0), k).x; r = .34 - .07 * k; look(P + V((math.sin(a) * r, -math.cos(a) * r, .04)), P + V((.01, 0, .012)), P + V((.05, .01, .02)))
    expo = .3
def setf(f): T = (f - 1) / FPS; camf(min(T, DUR)); [q(T) for q in anim]
S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = int(SPP); c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.transparent_max_bounces = 12; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y = int(W), int(H); S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = expo; S.render.image_settings.file_format = 'PNG'
fr = FR.split(':'); a = fr[0].split('-'); step = int(fr[1]) if len(fr) > 1 else 1; last = int(DUR * FPS + .999)
for f in range(int(a[0]), (int(a[1]) if len(a) > 1 else int(a[0])) + 1, step):
    p = os.path.abspath(f'{OUT}{f:04d}.png')
    if os.path.exists(p): continue
    S.frame_set(f); setf(f); S.render.filepath = p; bpy.ops.render.render(write_still=True)
