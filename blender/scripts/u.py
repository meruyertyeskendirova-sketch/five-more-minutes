"""Общие инструменты для сборки моделей в Blender (фон, без интерфейса)."""
import bpy, bmesh, numpy as np, math, os, sys, time, json
from mathutils import Vector, Matrix, Quaternion
import mathutils
import OpenImageIO as oiio
W = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
A = os.path.join(W, 'game', 'assets'); SRC = os.path.join(W, 'blender', 'src2d'); OUT = os.path.join(W, 'tools', 'out')
T0 = time.time()
def log(*a): print('[%.1fs]' % (time.time() - T0), *a, flush=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    if 'cycles' not in bpy.context.preferences.addons: bpy.ops.preferences.addon_enable(module='cycles')
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = (d.type == 'METAL')
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'GPU'
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception: pass
    sc.view_settings.view_transform = 'Standard'
    return sc

# ---------- картинки ----------
def save_img(arr, path, q=90):
    """arr: HxWxC float 0..1 (уже в sRGB, если это цвет) или uint8; строка 0 — верх."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    a = arr if arr.dtype == np.uint8 else (np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)
    if a.ndim == 2: a = a[..., None]
    if a.shape[2] == 1 and path.endswith('.webp'): a = np.repeat(a, 3, 2)
    a = np.ascontiguousarray(a)
    spec = oiio.ImageSpec(a.shape[1], a.shape[0], a.shape[2], 'uint8')
    if path.endswith('.webp'): spec.attribute('Compression', 'webp:%d' % q)
    if path.endswith('.jpg'): spec.attribute('Compression', 'jpeg:%d' % q)
    o = oiio.ImageOutput.create(path); o.open(path, spec); o.write_image(a); o.close()
def load_img(path):
    b = oiio.ImageBuf(path); a = b.get_pixels(oiio.FLOAT); return np.asarray(a, dtype=np.float32).reshape(b.spec().height, b.spec().width, b.spec().nchannels)
def s2l(c): c = np.asarray(c, dtype=np.float32); return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def l2s(c): c = np.clip(np.asarray(c, dtype=np.float32), 0, None); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def hexc(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], dtype=np.float32)
def lin(h): return tuple(float(x) for x in s2l(hexc(h)))

def fnoise(h, w, beta=2.0, seed=0, lo=0, hi=None, aniso=(1, 1)):
    """бесшовный шум через FFT со спектром 1/f^beta, выход ~N(0,1)"""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(h)[:, None] * h * aniso[1]; fx = np.fft.rfftfreq(w)[None, :] * w * aniso[0]
    f = np.sqrt(fx * fx + fy * fy); f[0, 0] = 1
    s = f ** (-beta / 2); s[f < lo] = 0
    if hi: s *= np.exp(-(f / hi) ** 4)
    s[0, 0] = 0
    ph = r.normal(size=(h, w // 2 + 1)) + 1j * r.normal(size=(h, w // 2 + 1))
    n = np.fft.irfft2(ph * s, s=(h, w)); return ((n - n.mean()) / (n.std() + 1e-9)).astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(a, s):
    """гауссово размытие по кругу (бесшовно) через FFT"""
    h, w = a.shape[:2]; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
    g = np.exp(-2 * (math.pi * s) ** 2 * (fx * fx + fy * fy))
    if a.ndim == 2: return np.fft.irfft2(np.fft.rfft2(a) * g, s=(h, w)).astype(np.float32)
    return np.stack([blur(a[..., i], s) for i in range(a.shape[2])], -1)
def facets(h, w, n, seed, amp=1.0):
    """мятая бумага: случайные точки + Делоне, внутри треугольника плоскость. Бесшовно."""
    r = np.random.default_rng(seed); asp = w / h
    p = r.random((n, 2)) * [w, h]; z = r.normal(size=n)
    P = []; Z = []
    m = 0.35
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            q = p + [dx * w, dy * h]; k = (q[:, 0] > -m * w) & (q[:, 0] < (1 + m) * w) & (q[:, 1] > -m * h) & (q[:, 1] < (1 + m) * h)
            P.append(q[k]); Z.append(z[k])
    P = np.concatenate(P); Z = np.concatenate(Z)
    v, e, f, *_ = mathutils.geometry.delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in P], [], [], 0, 1e-6, True)
    orig = _[0] if _ else None
    V = np.array([[a.x, a.y] for a in v]); zz = np.zeros(len(V))
    for i, o in enumerate(orig): zz[i] = Z[o[0]] if o else 0
    H = np.zeros((h, w), np.float32); 
    for t in f:
        a, b, c = V[t[0]], V[t[1]], V[t[2]]
        x0 = max(0, int(np.floor(min(a[0], b[0], c[0])))); x1 = min(w - 1, int(np.ceil(max(a[0], b[0], c[0]))))
        y0 = max(0, int(np.floor(min(a[1], b[1], c[1])))); y1 = min(h - 1, int(np.ceil(max(a[1], b[1], c[1]))))
        if x1 < x0 or y1 < y0: continue
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        l3 = 1 - l1 - l2; k = (l1 >= -1e-4) & (l2 >= -1e-4) & (l3 >= -1e-4)
        H[Y[k], X[k]] = (l1 * zz[t[0]] + l2 * zz[t[1]] + l3 * zz[t[2]])[k]
    return H * amp
def normal_map(H, px, wrap=True, strength=1.0):
    """H в метрах, px — метров на пиксель. OpenGL (Y вверх)."""
    if wrap: gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px)
    else: gy, gx = np.gradient(H, px)
    n = np.stack([-gx * strength, gy * strength, np.ones_like(H)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return n * 0.5 + 0.5
def samp(img, u, v):
    """билинейная выборка с повтором; v=0 — низ картинки"""
    h, w = img.shape[:2]; x = (np.asarray(u) % 1) * w - 0.5; y = (1 - np.asarray(v) % 1) * h - 0.5
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0
    if img.ndim == 3: fx = fx[..., None]; fy = fy[..., None]
    g = lambda a, b: img[a % h, b % w]
    return (g(y0, x0) * (1 - fx) + g(y0, x0 + 1) * fx) * (1 - fy) + (g(y0 + 1, x0) * (1 - fx) + g(y0 + 1, x0 + 1) * fx) * fy

# ---------- меши ----------
def link(o, col=None): (col or bpy.context.scene.collection).objects.link(o); return o
def mesh(name, V, F, uv=None, mats=(), mi=None, smooth_=True, luv=None):
    """uv — по вершинам (Nx2); luv — по углам граней (список)"""
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(int(i) for i in f) for f in F])
    if uv is not None or luv is not None:
        l = me.uv_layers.new(name='UV')
        if luv is None:
            idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx); d = np.asarray(uv, np.float32)[idx]
        else: d = np.asarray(luv, np.float32)
        l.data.foreach_set('uv', d.ravel())
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.polygons.foreach_set('use_smooth', np.full(len(me.polygons), smooth_, bool)); me.update(); me.validate()
    return link(bpy.data.objects.new(name, me))
def activate(*obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
def apply_all(o):
    activate(o); bpy.ops.object.convert(target='MESH'); return bpy.context.view_layer.objects.active
def join(obs, name=None):
    activate(*obs)
    if len(obs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    if name: o.name = name; o.data.name = name
    return o
def apply_xf(o): activate(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); return o
def ell(loc, r, rot=(0, 0, 0), seg=32, ring=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, radius=1, location=loc, rotation=rot); o = bpy.context.object
    o.scale = r if hasattr(r, '__len__') else (r, r, r); return apply_xf(o)
def capsule(a, b, ra, rb=None, seg=24):
    """капсула/конус со сферами на концах"""
    a = Vector(a); b = Vector(b); rb = ra if rb is None else rb; d = b - a; L = d.length; q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    V = []; F = []; n = 8; prof = []
    for i in range(n + 1): t = -math.pi / 2 + (math.pi / 2) * i / n; prof.append((ra * math.cos(t), ra * math.sin(t)))
    for i in range(n + 1): t = (math.pi / 2) * i / n; prof.append((rb * math.cos(t), L + rb * math.sin(t)))
    for r, z in prof:
        for k in range(seg): an = 2 * math.pi * k / seg; V.append(a + (q @ Vector((r * math.cos(an), r * math.sin(an), z))))
    for i in range(len(prof) - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    return mesh('cap', V, F)
def remesh(o, vox, smooth_it=0, fac=0.5):
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = vox; m.use_smooth_shade = True
    if smooth_it: s = o.modifiers.new('s', 'SMOOTH'); s.factor = fac; s.iterations = smooth_it
    return apply_all(o)
def decimate(o, tris):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > tris: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / n; o = apply_all(o)
    return o
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def frames(P):
    """параллельный перенос репера вдоль ломаной"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    n = np.cross(T[0], [0, 0, 1.0]); 
    if np.linalg.norm(n) < 1e-3: n = np.cross(T[0], [0, 1.0, 0])
    n /= np.linalg.norm(n); N = [n]
    for i in range(1, len(P)):
        v = N[-1] - T[i] * np.dot(N[-1], T[i]); N.append(v / (np.linalg.norm(v) + 1e-12))
    N = np.array(N); return T, N, np.cross(T, N)
def tube(P, r, sides=8, uvs=(1, 1), cap=True, off=None):
    """трубка вдоль пути; r — число или массив. Возвращает V,F,UV"""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(np.asarray(r, float), (n,)); T, N, B = frames(P)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); V = []; U = []; F = []
    for i in range(n):
        for k in range(sides + 1):
            a = 2 * math.pi * k / sides; V.append(P[i] + r[i] * (math.cos(a) * N[i] + math.sin(a) * B[i])); U.append((k / sides * uvs[0], s[i] * uvs[1]))
    w = sides + 1
    for i in range(n - 1):
        for k in range(sides): F.append((i * w + k, i * w + k + 1, (i + 1) * w + k + 1, (i + 1) * w + k))
    if cap:
        for i, rev in ((0, True), (n - 1, False)):
            c = len(V); V.append(P[i]); U.append((0.5, s[i] * uvs[1]))
            for k in range(sides): t = (c, i * w + k, i * w + k + 1); F.append(t[::-1] if not rev else (c, i * w + k + 1, i * w + k)[::1] if False else ((c, i * w + k + 1, i * w + k) if rev else (c, i * w + k, i * w + k + 1)))
    return np.array(V), F, np.array(U)
def merge(parts):
    """[(V,F,UV)] -> один"""
    V = []; F = []; U = []; o = 0
    for v, f, u in parts: V.append(v); U.append(u); F += [tuple(i + o for i in q) for q in f]; o += len(v)
    return np.concatenate(V), F, np.concatenate(U)
def twist_rope(P, R, strands=3, pitch=0.07, sides=6, step=None, uvs=(1, 8)):
    """кручёная верёвка из нескольких жил вдоль пути"""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s[-1]
    n = max(4, int(L / (step or pitch / 9))); t = np.linspace(0, L, n); Q = np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1); T, N, B = frames(Q)
    ro = R * 0.52; rs = R * 0.56; parts = []
    for j in range(strands):
        a = 2 * math.pi * (j / strands + t / pitch); C = Q + ro * (np.cos(a)[:, None] * N + np.sin(a)[:, None] * B); parts.append(tube(C, rs, sides, uvs))
    return merge(parts)
def bez(pts, n=40):
    """Catmull-Rom через точки"""
    p = np.asarray(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    m = len(p) - 3
    for i in range(m):
        k = max(2, n // m); 
        for t in np.linspace(0, 1, k, endpoint=(i == m - 1)):
            a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
            out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (-a + 3 * b - 3 * c + d) * t ** 3))
    return np.array(out)

# ---------- материалы ----------
class NT:
    """короткая запись узлов: n('ShaderNodeTexNoise', Scale=5)"""
    def __init__(s, tree): s.t = tree
    def n(s, typ, **kw):
        nd = s.t.nodes.new(typ)
        for k, v in kw.items():
            if k.startswith('_'): setattr(nd, k[1:], v)
            else:
                i = nd.inputs[int(k[1:])] if k[0] == 'i' and k[1:].isdigit() else nd.inputs[k.replace('_', ' ')]
                if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
                else: i.default_value = v
        return nd
    def l(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=0.0, c=0.0, clamp=False):
        nd = s.t.nodes.new('ShaderNodeMath'); nd.operation = op; nd.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, nd.inputs[i])
            else: nd.inputs[i].default_value = v
        return nd.outputs[0]
    def ramp(s, f, stops, interp='LINEAR'):
        nd = s.t.nodes.new('ShaderNodeValToRGB'); s.t.links.new(f, nd.inputs[0]); cr = nd.color_ramp; cr.interpolation = interp
        while len(cr.elements) < len(stops): cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
        return nd.outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        nd = s.t.nodes.new('ShaderNodeMix'); nd.data_type = 'RGBA'; nd.blend_type = mode
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, nd.inputs[i])
            else: nd.inputs[i].default_value = v if i == 0 else ((*v, 1) if len(v) == 3 else v)
        return nd.outputs[2]
    def noise(s, scale, detail=6, rough=0.6, vec=None, dist=0.0):
        nd = s.t.nodes.new('ShaderNodeTexNoise'); nd.inputs['Scale'].default_value = scale; nd.inputs['Detail'].default_value = detail; nd.inputs['Roughness'].default_value = rough; nd.inputs['Distortion'].default_value = dist
        s.t.links.new(vec or s.obj(), nd.inputs['Vector']); return nd.outputs[0]
    def obj(s):
        if not hasattr(s, '_o'): s._o = s.t.nodes.new('ShaderNodeTexCoord').outputs['Object']
        return s._o
    def ao(s, dist, inside=False, samples=16):
        nd = s.t.nodes.new('ShaderNodeAmbientOcclusion'); nd.inputs['Distance'].default_value = dist; nd.inside = inside; nd.samples = samples; return nd.outputs['AO']
def mat(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    return m
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
def img_mat(name, col=None, nrm=None, rgh=None, rough=0.7, nstr=1.0):
    m = mat(name, rough=rough); t = m.node_tree; b = bsdf(m)
    def im(p, data):
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True)
        if data: n.image.colorspace_settings.name = 'Non-Color'
        return n.outputs[0]
    if col: t.links.new(im(col, 0), b.inputs['Base Color'])
    if rgh: t.links.new(im(rgh, 1), b.inputs['Roughness'])
    if nrm: nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = nstr; t.links.new(im(nrm, 1), nm.inputs[1]); t.links.new(nm.outputs[0], b.inputs['Normal'])
    return m
def img_arr(im):
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[::-1]
def bake(o, kind, size, samples=16, margin=8, uv=None, extra=()):
    """kind: COLOR (через Emission), ROUGH, NORMAL, AO. Возвращает HxWx3 линейные/данные"""
    sc = bpy.context.scene; w, h = size if hasattr(size, '__len__') else (size, size)
    im = bpy.data.images.new('bk', w, h, alpha=False, float_buffer=True, is_data=True); undo = []
    for m in {s.material for s in o.material_slots if s.material}:
        t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.name = '__bk'; t.nodes.active = n; undo.append((t, n))
        if kind in ('COLOR', 'ROUGH'):
            b = next((x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'), None); out = next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'); old = out.inputs[0].links[0].from_socket
            e = t.nodes.new('ShaderNodeEmission'); s = b.inputs['Base Color' if kind == 'COLOR' else 'Roughness']
            if s.links: t.links.new(s.links[0].from_socket, e.inputs[0])
            else: v = s.default_value; e.inputs[0].default_value = tuple(v) if kind == 'COLOR' else (v, v, v, 1)
            t.links.new(e.outputs[0], out.inputs[0]); undo.append((t, e)); undo.append((t, (old, out)))
    if uv: o.data.uv_layers.active = o.data.uv_layers[uv]
    activate(o); sc.cycles.samples = samples; dn = sc.cycles.use_denoising; sc.cycles.use_denoising = False
    sc.render.bake.margin = margin; sc.render.bake.use_selected_to_active = False
    bpy.ops.object.bake(type={'COLOR': 'EMIT', 'ROUGH': 'EMIT', 'NORMAL': 'NORMAL', 'AO': 'AO'}[kind]); sc.cycles.use_denoising = dn
    a = img_arr(im)[..., :3].copy()
    for t, n in undo:
        if isinstance(n, tuple): t.links.new(n[0], n[1].inputs[0])
    for t, n in undo:
        if not isinstance(n, tuple): t.nodes.remove(n)
    bpy.data.images.remove(im); return a

# ---------- свет, камера, рендер ----------
def light(kind, loc, energy, color=(1, 1, 1), target=None, size=1.0, spot=60, blend=0.4, name='L'):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == 'AREA': d.size = size
    elif kind in ('POINT', 'SPOT'): d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = math.radians(spot); d.spot_blend = blend
    o = link(bpy.data.objects.new(name, d)); o.location = loc
    if target is not None: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def camera(loc, target, lens=50, ortho=None):
    c = bpy.data.cameras.new('cam'); o = link(bpy.data.objects.new('cam', c)); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_start = 0.02
    if ortho: c.type = 'ORTHO'; c.ortho_scale = ortho
    bpy.context.scene.camera = o; return o
def world(color=(0.02, 0.02, 0.025), s=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); b.inputs[0].default_value = (*color, 1); b.inputs[1].default_value = s
def render(path, res=(700, 900), samples=48, transparent=False, exposure=0.0, look='AgX'):
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.cycles.samples = samples; sc.render.film_transparent = transparent
    sc.view_settings.view_transform = look; sc.view_settings.exposure = exposure
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; sc.render.filepath = path; bpy.ops.render.render(write_still=True); log('render', path)
def export_glb(path, obs, **kw):
    os.makedirs(os.path.dirname(path), exist_ok=True); activate(*obs)
    a = dict(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_apply=False, export_materials='EXPORT', export_image_format='NONE', export_animations=False, export_skins=True, export_morph=True, export_morph_normal=False, export_tangents=False, export_cameras=False, export_lights=False, export_extras=True)
    a.update(kw); bpy.ops.export_scene.gltf(**a); log('glb', path, os.path.getsize(path) // 1024, 'KB')
def save_blend(name): p = os.path.join(W, 'blender', 'blend', name); bpy.ops.wm.save_as_mainfile(filepath=p, compress=True); log('blend', name)
