"""Photoreal (Blender Cycles) set for clue #1. usage: python sickle.py <assets> <shot> <out> <w> <h> <spp> frame|a-b[:step]
CC0 scans from Poly Haven; sickle and flies are modelled here. Units: metres."""
import bpy, sys, math, random, os
from mathutils import Vector as V, noise, Euler
A, SHOT, OUT, W, H, SPP, FR = sys.argv[1:8]; A = os.path.abspath(A)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; D = bpy.data; FPS = 24
def link(o, c=None): (c or S.collection).objects.link(o); return o
def mesh(n, v, f, m=None, smooth=True):
    e = D.meshes.new(n); e.from_pydata(v, [], f); e.update(); [setattr(p, 'use_smooth', smooth) for p in e.polygons]
    if m: e.materials.append(m)
    return e
class M:
    def __init__(s, n):
        s.m = D.materials.new(n); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = next(x for x in s.t.nodes if x.type == 'BSDF_PRINCIPLED')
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
    def img(s, f, vec, data=False):
        i = D.images.load(f'{A}/{f}.jpg', check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return s.n('ShaderNodeTexImage', {'Vector': vec}, image=i).outputs['Color']
    def scan(s, n, scale, tint=(1, 1, 1, 1), nor=1.0, coord='UV', rough=1.0):
        c = s.n('ShaderNodeTexCoord').outputs[coord]; v = s.n('ShaderNodeMapping', {'Vector': c, 'Scale': (scale, scale, scale)}).outputs[0]
        col = s.n('ShaderNodeMix', {0: 1.0, 6: s.img(n + '_Diffuse', v), 7: tint}, data_type='RGBA', blend_type='MULTIPLY').outputs[2]
        r = s.n('ShaderNodeMath', {0: s.img(n + '_Rough', v, True), 1: rough}, operation='MULTIPLY').outputs[0]
        nn = s.n('ShaderNodeNormalMap', {'Strength': nor, 'Color': s.img(n + '_nor_gl', v, True)}).outputs[0]
        return col, r, nn, v

# ---- materials
g = M('ground'); c, r, nn, _ = g.scan('brown_mud_dry', 1.0, (.62, .5, .39, 1), 1.2); g.set(Base_Color=c, Roughness=r, Normal=nn, Specular_IOR_Level=.2)
w = M('wood'); c, r, nn, _ = w.scan('wood_table_worn', 1.0, (.36, .3, .22, 1), 1.0); w.set(Base_Color=c, Roughness=r, Normal=nn)
b = M('iron'); c, r, nn, v = b.scan('rusty_metal_02', 3.0, (.5, .46, .44, 1), .8)
c = b.n('ShaderNodeHueSaturation', {'Saturation': .75, 'Value': .3, 'Color': c}).outputs[0]
edge = b.n('ShaderNodeAttribute', attribute_name='edge').outputs['Fac']
wob = b.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': 9.0, 'Detail': 9.0}).outputs[0]
mask = b.n('ShaderNodeMapRange', {0: b.n('ShaderNodeMath', {0: edge, 1: wob}, operation='ADD').outputs[0], 1: 1.12, 2: 1.34}).outputs[0]
steel = b.n('ShaderNodeMix', {0: b.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': 60.0, 'Detail': 6.0}).outputs[0], 6: (.3, .29, .28, 1), 7: (.56, .55, .53, 1)}, data_type='RGBA').outputs[2]
scr = b.n('ShaderNodeTexNoise', {'Vector': b.n('ShaderNodeMapping', {'Vector': b.n('ShaderNodeTexCoord').outputs['UV'], 'Scale': (6, 260, 1)}).outputs[0], 'Scale': 4.0, 'Detail': 8.0}).outputs[0]
bump = b.n('ShaderNodeBump', {'Strength': .1, 'Distance': .0003, 'Height': scr, 'Normal': nn}).outputs[0]
b.set(Base_Color=b.n('ShaderNodeMix', {0: mask, 6: c, 7: steel}, data_type='RGBA').outputs[2], Metallic=b.n('ShaderNodeMapRange', {0: mask, 3: .55, 4: 1.0}).outputs[0], Roughness=b.n('ShaderNodeMapRange', {0: mask, 3: .62, 4: .27}).outputs[0], Normal=bump)
def fly_mat(n, a, bb, rough):
    m = M(n); t = m.n('ShaderNodeTexCoord').outputs['Object']; lw = m.n('ShaderNodeLayerWeight', {'Blend': .45}).outputs['Facing']
    nz = m.n('ShaderNodeTexNoise', {'Vector': t, 'Scale': 1400.0, 'Detail': 4.0}).outputs[0]
    return m.set(Base_Color=m.n('ShaderNodeMix', {0: lw, 6: a, 7: bb}, data_type='RGBA').outputs[2], Metallic=.85, Roughness=rough, Coat_Weight=.4, Normal=m.n('ShaderNodeBump', {'Strength': .35, 'Distance': .0002, 'Height': nz}).outputs[0])
green = fly_mat('green', (.03, .2, .07, 1), (.25, .22, .03, 1), .3); blue = fly_mat('thorax', (.025, .13, .1, 1), (.16, .15, .05, 1), .36)
eye = M('eye').set(Base_Color=(.13, .018, .01, 1), Roughness=.22, Coat_Weight=.6); vor = eye.n('ShaderNodeTexVoronoi', {'Vector': eye.n('ShaderNodeTexCoord').outputs['Object'], 'Scale': 5200.0}).outputs[0]; eye.set(Normal=eye.n('ShaderNodeBump', {'Strength': .3, 'Distance': .0001, 'Height': vor}).outputs[0])
blk = M('leg').set(Base_Color=(.012, .01, .009, 1), Roughness=.45); face = M('face').set(Base_Color=(.24, .2, .15, 1), Roughness=.5)
wing = M('wing').set(Base_Color=(.75, .7, .6, 1), Roughness=.12, Transmission_Weight=.0, Alpha=.2, Specular_IOR_Level=.9, Thin_Film_Thickness=380.0)
straw = M('straw').set(Base_Color=(.42, .29, .12, 1), Roughness=.6)

# ---- sickle: forged blade (outer spine 3 mm, inner cutting edge) + tang + ferrule + worn handle
def sickle():
    N, K = 150, 12; vs, fs, ed, uv = [], [], [], []; rnd = random.Random(4)
    for i in range(N + 1):
        t = i / N; a = math.radians(-78 + 205 * t ** .95); R = .118 * (1 + .16 * t); cx = V((-R * math.cos(a) * 1.0, R * math.sin(a) * 1.12, 0)); nrm = V((-math.cos(a), math.sin(a), 0)).normalized()
        wd = .027 * min(1, .35 + 3.2 * t) * (1 - t ** 3.2) + .0012; nick = .0011 * noise.noise(V((i * .9, 3, 0))) + (.0016 if rnd.random() < .05 else 0)
        for s in (1, -1):
            for k in range(K + 1):
                q = k / K; p = cx + nrm * (.45 * wd - q * wd + (nick if k == K else 0)); th = .0015 * (1 - .25 * q) * (1 if q < .72 else max(0, (1 - q) / .28)) * (1 - .55 * t); hm = .00022 * noise.noise(V((i * .16, k * .5, s * 9)))
                vs.append((p.x, p.y, s * (th + (hm if 0 < k < K else 0)))); ed.append(q); uv.append((t * .42 * 3, q * .03 * 3))
    L = K + 1; ST = 2 * L
    for i in range(N):
        for j in range(2):
            for k in range(K):
                q = [i * ST + j * L + k, i * ST + j * L + k + 1, (i + 1) * ST + j * L + k + 1, (i + 1) * ST + j * L + k]; fs.append(q if j else q[::-1])
        fs.append([i * ST, (i + 1) * ST, (i + 1) * ST + L, i * ST + L])
    fs.append([k for k in range(L)] + [L + k for k in range(L)][::-1])
    m = mesh('blade', vs, fs, b.m); at = m.attributes.new('edge', 'FLOAT', 'POINT'); at.data.foreach_set('value', ed); u = m.uv_layers.new()
    for l in m.loops: u.data[l.index].uv = uv[l.vertex_index]
    a = math.radians(-78); base = V((-.118 * math.cos(a), .118 * math.sin(a) * 1.12, 0)); C = D.collections.new('sickle'); C.objects.link(D.objects.new('blade', m))
    def rod(n, y0, y1, rad, mat, NN=48, sg=36):
        v, f, uvs = [], [], []
        for i in range(NN + 1):
            t = i / NN
            for j in range(sg):
                an = j / sg * math.tau; rr = rad(t) * (1 + .035 * noise.noise(V((math.cos(an) * 1.5, math.sin(an) * 1.5, t * 5)))); v.append((base.x + math.cos(an) * rr, base.y + y0 + (y1 - y0) * t, math.sin(an) * rr * .88)); uvs.append((j / sg * .1, t * .14))
        for i in range(NN):
            for j in range(sg): f.append([i * sg + j, i * sg + (j + 1) % sg, (i + 1) * sg + (j + 1) % sg, (i + 1) * sg + j])
        f += [list(range(sg))[::-1], [NN * sg + j for j in range(sg)]]; e = mesh(n, v, f, mat); q = e.uv_layers.new()
        for l in e.loops: q.data[l.index].uv = uvs[l.vertex_index]
        C.objects.link(D.objects.new(n, e))
    rod('tang', .02, -.03, lambda t: .0055, b.m); rod('ferrule', -.012, -.03, lambda t: .0126 + .0006 * math.sin(t * math.pi), b.m, 12)
    rod('handle', -.014, -.165, lambda t: .0118 + .0022 * math.sin(t * 3.0) + (.0018 if t > .93 else 0) - (.004 * max(0, (t - .965) / .035) ** 2), w.m, 80)
    return C

# ---- green bottle fly, 9 mm
def curve(pts, r, mat, C, name='c', cyc=False):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = 3
    for P, rr in zip(pts, r):
        s = c.splines.new('POLY'); s.points.add(len(P) - 1)
        for i, p in enumerate(P): s.points[i].co = (*p, 1); s.points[i].radius = rr[i] if hasattr(rr, '__len__') else rr
    c.materials.append(mat); o = D.objects.new(name, c); C.objects.link(o); return o
def ball(n, p, s, mat, C, rot=(0, 0, 0), seg=48):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2); o = bpy.context.object; [setattr(q, 'use_smooth', True) for q in o.data.polygons]
    e = o.data
    for v in e.vertices: v.co = V((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    e.materials.append(mat); o.name = n; o.location = p; o.rotation_euler = rot; S.collection.objects.unlink(o); C.objects.link(o); return o
def fly(seed, spread=0.0):
    C = D.collections.new(f'fly{seed}'); R = random.Random(seed); mm = .001; P = lambda x, y, z: V((x * mm, y * mm, z * mm))
    ball('thorax', P(0, .3, 2.5), (1.35 * mm, 1.65 * mm, 1.25 * mm), blue.m, C); ab = ball('abdomen', P(0, -2.5, 2.15), (1.5 * mm, 2.1 * mm, 1.2 * mm), green.m, C, (.12, 0, 0))
    for v in ab.data.vertices: v.co *= 1 - .035 * max(0, math.cos(v.co.y / mm * 5.2)) ** 14
    ball('head', P(0, 2.45, 2.35), (1.15 * mm, .72 * mm, .98 * mm), face.m, C)
    for s in (-1, 1): ball('eye', P(s * .72, 2.62, 2.55), (.6 * mm, .66 * mm, .84 * mm), eye.m, C, (0, 0, -s * .35))
    ball('mouth', P(0, 2.95, 1.35), (.28 * mm, .26 * mm, .75 * mm), blk.m, C)
    legs, lr = [], []
    for s in (-1, 1):
        for k, (y0, yk, yf, xk, xf) in enumerate(((1.2, 2.1, 2.9, 1.9, 2.0), (.3, .5, .3, 2.6, 3.7), (-.5, -1.4, -3.2, 2.4, 3.1))):
            j = lambda: R.uniform(-.25, .25); legs.append([P(s * .8, y0, 1.7), P(s * 1.3, y0, 1.35), P(s * (xk + j()), yk + j(), 2.5), P(s * (xf + j()) * .9, yf * .85, .75), P(s * xf, yf + j(), .12), P(s * (xf + .5), yf + (.55 - .4 * k), .04)]); lr.append([.2 * mm, .19 * mm, .15 * mm, .1 * mm, .065 * mm, .045 * mm])
    legs += [[P(s * .16, 3.05, 2.3), P(s * .22, 3.4, 1.95)] for s in (-1, 1)]; lr += [.07 * mm] * 2; curve(legs, lr, blk.m, C, 'legs')
    hair, hr = [], []
    for (cx, cy, cz), (a, bb, c), n, L in (((0, .3, 2.5), (1.35, 1.65, 1.25), 130, .85), ((0, -2.5, 2.15), (1.5, 2.1, 1.2), 170, .55), ((0, 2.45, 2.35), (1.0, .7, .98), 40, .4)):
        for _ in range(n):
            u = V((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, 1)) * .9 - .15)).normalized(); p = V((cx + u.x * a, cy + u.y * bb, cz + u.z * c)); l = L * R.uniform(.5, 1.1); q = p + u * l * .6 + V((0, -.25 * l, 0)); e = p + u * l * .85 + V((0, -.65 * l, 0)); hair.append([p * mm, q * mm, e * mm]); hr.append([.024 * mm, .015 * mm, .004 * mm])
    curve(hair, hr, blk.m, C, 'hair')
    for s in (-1, 1):
        ang = s * (.32 + spread); outl = [(0, 0), (.55, -.55), (1.2, -1.9), (1.55, -3.6), (1.35, -5.2), (.7, -6.1), (0, -5.9), (-.45, -4.6), (-.6, -2.8), (-.42, -1.2)]; N = len(outl); fine = []
        for i in range(N):
            p0, p1, p2, p3 = [V((*outl[(i + q) % N], 0)) for q in (-1, 0, 1, 2)]
            for t in (0, .25, .5, .75): fine.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        T = lambda p: P(*(V((s * p.x * math.cos(ang) + p.y * math.sin(-ang) * 1.0, p.y * math.cos(ang) + s * p.x * math.sin(ang), .12 * math.sin(p.y * 2) * .5 + p.y * .11)) + V((s * .75, .15, 3.45))))
        cen = V((.45, -3, 0)); vv = [T(cen)] + [T(p) for p in fine]; C.objects.link(D.objects.new('wing', mesh('wing', vv, [[0, i + 1, (i + 1) % len(fine) + 1] for i in range(len(fine))], wing.m)))
        ve = [[(0, 0), (.8, -1.8), (1.25, -3.6), (1.1, -5.2)], [(0, 0), (.45, -2), (.7, -4), (.45, -5.9)], [(0, 0), (.1, -2), (.05, -4), (-.1, -5.6)], [(0, -.2), (-.25, -1.8), (-.4, -3.6)], [(.45, -2.2), (.08, -2.5)], [(.7, -4), (.05, -4.3)]]
        curve([[T(V((*p, 0))) + V((0, 0, .00002)) for p in q] for q in ve] + [[T(p) for p in fine + fine[:1]]], [.035 * mm] * 6 + [.03 * mm], blk.m, C, 'veins')
    return C
def inst(C, p, rot=(0, 0, 0), sc=1):
    o = D.objects.new('i_' + C.name, None); o.instance_type = 'COLLECTION'; o.instance_collection = C; o.location = p; o.rotation_euler = rot; o.scale = (sc,) * 3; return link(o)

# ---- ground with true displacement from the scan
def ground(size, div, cy=0, tile=1.6, amp=.03):
    im = D.images.load(f'{A}/brown_mud_dry_Displacement.jpg'); im.colorspace_settings.name = 'Non-Color'; im.scale(1024, 1024); import numpy as np
    px = np.empty(1024 * 1024 * 4, 'f4'); im.pixels.foreach_get(px); hh = px[::4].reshape(1024, 1024); hh = hh - hh.mean()
    def z(x, y): u, v = (x / tile) % 1 * 1024, (y / tile) % 1 * 1024; i, j = int(u), int(v); a, bb = u - i, v - j; q = lambda e, f: hh[f % 1024, e % 1024]; return float((q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - bb) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * bb) * amp
    n = div; vs = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = (i / n - .5) * 2; y = (j / n - .5) * 2; x = size * x * (.25 + .75 * x * x); y = size * y * (.25 + .75 * y * y) + cy; vs.append((x, y, z(x, y)))
    m = mesh('ground', vs, [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)], g.m); u = m.uv_layers.new()
    co = np.array([(v[0] / tile, v[1] / tile) for v in vs], 'f4'); idx = np.empty(len(m.loops), 'i4'); m.loops.foreach_get('vertex_index', idx); u.data.foreach_set('uv', co[idx].ravel()); link(D.objects.new('ground', m)); D.images.remove(im); return z
def litter(z, n, rx, ry, cy, seed=1):
    R = random.Random(seed); P, r = [], []
    for _ in range(n):
        x, y = R.uniform(-rx, rx), cy + R.uniform(-ry, ry); a = R.uniform(0, 6.28); L = R.uniform(.015, .09); k = R.uniform(-.25, .25); pts = [V((x + math.cos(a + k * t) * L * t, y + math.sin(a + k * t) * L * t, 0)) for t in (0, .33, .66, 1)]
        for q in pts: q.z = z(q.x, q.y) + .002 + R.uniform(0, .004)
        P.append(pts); r.append(R.uniform(.0003, .0009))
    curve(P, r, straw.m, S.collection, 'straw')
    names = []
    with D.libraries.load(f'{A}/sand_rocks_small_01/sand_rocks_small_01.blend') as (s, d): d.objects = s.objects
    rocks = [o for o in d.objects if o and o.type == 'MESH']
    for _ in range(n // 2):
        q = R.choice(rocks); o = D.objects.new('peb', q.data); dim = max(q.dimensions) or 1; s = R.choice((.006, .009, .012, .02)) / dim; x, y = R.uniform(-rx, rx), cy + R.uniform(-ry, ry); cen = sum((V(cc) for cc in q.bound_box), V()) / 8; e = Euler((R.uniform(0, .5), R.uniform(0, .5), R.uniform(0, 6.3))); o.rotation_euler = e; o.scale = (s,) * 3; o.location = V((x, y, z(x, y) + .001)) - e.to_matrix() @ (cen * s); link(o)

def world(h, rot, st):
    W_ = D.worlds.new('w'); S.world = W_; W_.use_nodes = True; t = W_.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = D.images.load(f'{A}/{h}.hdr'); m = t.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = rot; c = t.nodes.new('ShaderNodeTexCoord')
    t.links.new(c.outputs['Generated'], m.inputs['Vector']); t.links.new(m.outputs[0], e.inputs['Vector']); t.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = st
def sun(rot, e, ang=.6, col=(1, .74, .47)):
    l = D.lights.new('sun', 'SUN'); l.energy = e; l.angle = math.radians(ang); l.color = col; o = link(D.objects.new('sun', l)); o.rotation_euler = rot
cam = D.cameras.new('c'); co = link(D.objects.new('cam', cam)); S.camera = co; cam.clip_start = .002; cam.dof.use_dof = True
def look(p, l, f): co.location = p; co.rotation_euler = (V(l) - V(p)).to_track_quat('-Z', 'Y').to_euler(); cam.dof.focus_distance = (V(f) - V(p)).length
sm = lambda t: t * t * (3 - 2 * t); mix = lambda a, bb, t: V(a) * (1 - t) + V(bb) * t
SK = sickle(); FL = [fly(i, .25 * (i % 2)) for i in range(3)]
# blade-surface point: t along the arc, q across (0 spine .. 1 edge), in sickle space
def on(t, q=.35):
    a = math.radians(-78 + 205 * t ** .95); R = .118 * (1 + .16 * t); n = V((-math.cos(a), math.sin(a), 0)).normalized(); wd = .027 * min(1, .35 + 3.2 * t) * (1 - t ** 3.2) + .0012; return V((-R * math.cos(a), R * math.sin(a) * 1.12, 0)) + n * (.45 * wd - q * wd) + V((0, 0, .0015 * (1 - .55 * t)))
anim = []
def flies(spec, base, rz, tilt):
    e = Euler(tilt, 'XYZ').to_matrix().to_4x4(); e.translation = base
    for i, (t, q, yaw, sc) in enumerate(spec):
        o = inst(FL[i % 3], (0, 0, 0), sc=sc)
        def f(T, o=o, i=i, t=t, q=q, yaw=yaw):
            n = math.floor(T * 1.3 + i * .37); r0, r1 = random.Random(n * 31 + i), random.Random(n * 31 + 31 + i); k = sm(min(1, max(0, ((T * 1.3 + i * .37) % 1 - .7) / .16)))
            y = yaw + (r0.uniform(-.5, .5) * (1 - k) + r1.uniform(-.5, .5) * k); tt = t + .006 * (r0.uniform(-1, 1) * (1 - k) + r1.uniform(-1, 1) * k); p = e @ on(tt, q); o.location = p; o.rotation_euler = (e.to_3x3() @ Euler((0, 0, y)).to_matrix()).to_euler()
        anim.append(f)
if SHOT == 'macro':
    z = ground(1.4, 620); litter(z, 170, .5, .5, 0); world('qwantani_late_afternoon', 2.2, .34); sun((1.28, 0, 2.5), 5.2)
    B, T_ = V((0, 0, .017)), (.05, -.07, 0); inst(SK, B, T_)
    flies([(.40, .3, 1.9, 1), (.47, .55, 1.2, .92), (.53, .28, -1.9, 1.05), (.6, .5, .9, .95), (.34, .55, -.8, .9), (.68, .4, 2.6, 1.0), (.74, .35, .2, .9)], B, 0, T_)
    ends = 5.0
    def camf(T): k = sm(T / ends); f0 = on(.45 + .1 * k, .4) + V((0, 0, .024)); look(f0 + mix((-.062, -.052, .034), (-.066, -.02, .026), k), f0 + mix((.004, .008, .0), (.004, .004, .001), k), f0)
    cam.lens = 50; cam.dof.aperture_fstop = 16
else:
    z = ground(7, 760, 2.0); litter(z, 700, 1.0, 1.6, 1.0); world('qwantani_late_afternoon', 3.6, .36); sun((1.33, 0, 2.6), 5.5); R = random.Random(7); ends = 5.0; hero = V((.02, .62, z(.02, .62) + .024))
    for j in range(13):
        for i in range(-5, 6):
            x, y = i * .4 + R.uniform(-.06, .06) + (j % 2) * .2, .25 + j * .37 + R.uniform(-.05, .05)
            if abs(x - hero.x) < .22 and abs(y - hero.y) < .22: continue
            inst(SK, (x, y, z(x, y) + .02), (R.uniform(-.05, .05), R.uniform(-.06, .06), R.uniform(-.35, .35)))
    T_ = (.04, -.05, .2); inst(SK, hero, T_); flies([(.40, .3, 1.9, 1), (.5, .55, 1.2, .95), (.58, .3, -1.9, 1), (.68, .5, .9, .95)], hero, 0, T_)
    def camf(T): k = sm(T / ends); look(mix((-.12, .02, .2), (-.1, .22, .13), k), mix((-.01, .85, .05), (-.02, .8, .04), k), hero + V((-.08, .02, .0)))
    cam.lens = 32; cam.dof.aperture_fstop = 5
def setf(s, *_): T = (s.frame_current - 1 + s.frame_subframe) / FPS; camf(T); [f(T) for f in anim]
S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = int(SPP); c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.sample_clamp_indirect = 6; c.caustics_reflective = False; S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y = int(W), int(H); S.render.resolution_percentage = 100; S.render.fps = FPS; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.render.image_settings.file_format = 'PNG'
fr = FR.split(':'); a = fr[0].split('-'); step = int(fr[1]) if len(fr) > 1 else 1
for f in range(int(a[0]), int(a[-1]) + 1, step):
    S.frame_set(f); setf(S); S.render.filepath = os.path.abspath(f'{OUT}_{f:04d}.png'); bpy.ops.render.render(write_still=True)
