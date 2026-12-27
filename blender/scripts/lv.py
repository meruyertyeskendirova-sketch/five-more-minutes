"""Сборщик помещений: поверхности с картой освещения, мелкие предметы с освещением в вершинах, лампы, коллайдеры, экспорт."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
T = A + '/tex/'
# имя: (метров на плитку | None для атласа, шероховатость, металл, базовый цвет для запекания)
MATS = {'terrazzo': (2.4, .35, 0), 'lino': (1.6, .45, 0), 'plaster': (3.0, .85, 0), 'ceiling': (1.2, .9, 0), 'concrete': (3.0, .85, 0), 'tilew': (1.2, .25, 0), 'wood': (1.2, .5, 0), 'metal': (1.0, .45, .1), 'shutter': (.64, .5, .2), 'carpet': (3.2, .95, 0), 'brick': (1.0, .9, 0), 'snow': (3.0, .75, 0), 'asphalt': (3.0, .7, 0), 'cardb': (.6, .9, 0), 'puzzle': (2.0, .8, 0), 'wallpaper': (2.2, .85, 0), 'fabric': (.4, .95, 0), 'plush': (.25, .95, 0), 'cloth': (.25, .95, 0), 'chrome': (.5, .3, 1),
        'plastic': (None, .42, 0), 'rubber': (None, .9, 0), 'products': (None, .5, 0), 'posters': (None, .8, 0), 'signs': (None, .5, 0), 'bagface': (None, .85, 0), 'needles': (None, .9, 0), 'extra': (None, .7, 0), 'extra2': (None, .75, 0)}
MN = list(MATS); M_ = {k: i for i, k in enumerate(MN)}
def bmat(name, emit=None):
    """материал для запекания: текстура × цвет вершин"""
    key = name + ('!e' if emit else ''); m = bpy.data.materials.get(key)
    if m: return m
    f = T + name + ('_c.webp' if MATS[name][0] else '.webp'); m = mat(key, (1, 1, 1), .95); t = m.node_tree; b = bsdf(m); q = NT(t); vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; col = vc.outputs[0]
    if os.path.exists(f):
        im = t.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(f, check_existing=True); u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UV'; t.links.new(u.outputs[0], im.inputs[0]); col = q.mix(1, im.outputs[0], vc.outputs[0], 'MULTIPLY')
        if name in ('needles', 'extra'): t.links.new(im.outputs[1], b.inputs['Alpha'])
    if emit: t.links.new(col, b.inputs['Emission Color']); b.inputs['Base Color'].default_value = (0, 0, 0, 1); g = t.nodes.new('ShaderNodeNewGeometry'); k = q.math('MULTIPLY', q.math('SUBTRACT', 1.0, g.outputs['Backfacing']), 0.0); k.node.name = 'EM'; t.links.new(k, b.inputs['Emission Strength'])
    else: t.links.new(col, b.inputs['Base Color'])
    return m
def undup(p):
    """двусторонние грани на общих вершинах Blender считает дублями — раздаём им свои вершины"""
    seen = set(); V = np.concatenate(p.V); U = np.concatenate(p.U); C = np.concatenate(p.C); A_ = np.concatenate(p.A); ex = []; n = len(V)
    for i, f in enumerate(p.F):
        k = frozenset(f)
        if k in seen: p.F[i] = tuple(range(n, n + len(f))); ex += list(f); n += len(f)
        else: seen.add(k)
    if ex: V = np.concatenate([V, V[ex]]); U = np.concatenate([U, U[ex]]); C = np.concatenate([C, C[ex]]); A_ = np.concatenate([A_, A_[ex]])
    p.V = [V]; p.U = [U]; p.C = [C]; p.A = [A_]; p.n = n
def sub(rect, holes):
    """прямоугольник минус дыры -> список прямоугольников"""
    x0, y0, x1, y1 = rect; hs = [(max(a, x0), max(b, y0), min(c, x1), min(d, y1)) for a, b, c, d in holes]; hs = [h for h in hs if h[2] - h[0] > 1e-4 and h[3] - h[1] > 1e-4]; xs = sorted({x0, x1, *[h[0] for h in hs], *[h[2] for h in hs]}); out = []
    for a, c in zip(xs[:-1], xs[1:]):
        m = (a + c) / 2; ys = [y0]
        for h in sorted((h for h in hs if h[0] < m < h[2]), key=lambda h: h[1]): ys += [h[1], h[3]]
        ys.append(y1)
        for b, d in zip(ys[::2], ys[1::2]):
            if d - b > 1e-4: out.append((a, b, c, d))
    # склейка соседних столбцов
    i = 0
    while i < len(out):
        for j in range(i + 1, len(out)):
            if abs(out[i][2] - out[j][0]) < 1e-5 and abs(out[i][1] - out[j][1]) < 1e-5 and abs(out[i][3] - out[j][3]) < 1e-5: out[i] = (out[i][0], out[i][1], out[j][2], out[i][3]); out.pop(j); i -= 1; break
        i += 1
    return out
class Zone:
    def __init__(s, name, size=1024, dens=60, states='B'):
        s.name = name; s.size = size; s.dens = dens; s.states = states; s.q = []; s.vl = P(); s.em = {}; s.gl = P(); s.col = []; s.fl = []; s.mk = {}; s.lights = []; s.pr = []; s.world = {'A': ((.0, .0, .0), 0), 'B': ((0, 0, 0), 0)}; s.emis = {}; s.extra_em = []; s.reflect = None; s.box = None; s.envc = None
    # --- крупные поверхности
    def quad(s, p, du, dv, m, tint=(1, 1, 1), uv=None, d=1.0): s.q.append((np.array(p, float), np.array(du, float), np.array(dv, float), m, np.array(L_(tint) if isinstance(tint, str) else tint, float), uv, d))
    def floor(s, x0, y0, x1, y1, z, m, holes=(), tint=(1, 1, 1), walk=True, d=1.0):
        for a, b, c, e in sub((x0, y0, x1, y1), holes):
            s.quad((a, b, z), (c - a, 0, 0), (0, e - b, 0), m, tint, None, d)
            if walk: s.fl.append([a, b, c, e, z, z, 0])
    def ceil(s, x0, y0, x1, y1, z, m='ceiling', holes=(), tint=(1, 1, 1), d=.6):
        for a, b, c, e in sub((x0, y0, x1, y1), holes): s.quad((a, e, z), (c - a, 0, 0), (0, b - e, 0), m, tint, None, d)
    def wall(s, x0, y0, x1, y1, z0, z1, m='plaster', holes=(), tint=(1, 1, 1), col=True, th=.3, d=1.0):
        """внутренняя сторона — слева по ходу (x0,y0)->(x1,y1). holes: (s0,s1,z0,z1) вдоль стены"""
        L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L
        for a, b, c, e in sub((0, z0, L, z1), [(h[0], h[2], h[1], h[3]) for h in holes]): s.quad((x0 + ux * c, y0 + uy * c, b), (-ux * (c - a), -uy * (c - a), 0), (0, 0, e - b), m, tint, None, d)
        if col:
            for a, b, c, e in sub((0, z0, L, z1), [(h[0], h[2], h[1], h[3]) for h in holes]):
                p = (x0 + ux * a, y0 + uy * a); q = (x0 + ux * c, y0 + uy * c); nx, ny = uy * th, -ux * th; s.colb(min(p[0], q[0], p[0] + nx, q[0] + nx), min(p[1], q[1], p[1] + ny, q[1] + ny), b, max(p[0], q[0], p[0] + nx, q[0] + nx), max(p[1], q[1], p[1] + ny, q[1] + ny), e)
    def room(s, x0, y0, x1, y1, z0, z1, m='plaster', holes={}, tint=(1, 1, 1), tints={}, mats={}, col=True):
        for k, w in (('S', (x0, y0, x1, y0)), ('E', (x1, y0, x1, y1)), ('N', (x1, y1, x0, y1)), ('W', (x0, y1, x0, y0))):
            hs = []
            for a, b, c, e in holes.get(k, ()):                              # дыры задаём в мировых координатах вдоль оси
                o = {'S': (a - x0, b - x0), 'E': (a - y0, b - y0), 'N': (x1 - b, x1 - a), 'W': (y1 - b, y1 - a)}[k]; hs.append((*o, c, e))
            s.wall(*w, z0, z1, mats.get(k, m), hs, tints.get(k, tint), col)
    def lbox(s, x0, y0, z0, x1, y1, z1, m, f='xXyYZ', tint=(1, 1, 1), col=False, d=1.0):
        X, Y, Zz = x1 - x0, y1 - y0, z1 - z0
        for k in f:
            p, u, v = {'Z': ((x0, y0, z1), (X, 0, 0), (0, Y, 0)), 'z': ((x0, y1, z0), (X, 0, 0), (0, -Y, 0)), 'y': ((x0, y0, z0), (X, 0, 0), (0, 0, Zz)), 'Y': ((x1, y1, z0), (-X, 0, 0), (0, 0, Zz)), 'X': ((x1, y0, z0), (0, Y, 0), (0, 0, Zz)), 'x': ((x0, y1, z0), (0, -Y, 0), (0, 0, Zz))}[k]; s.quad(p, u, v, m, tint, None, d)
        if col: s.colb(x0, y0, z0, x1, y1, z1)
    def lcyl(s, x, y, r, z0, z1, m, tint=(1, 1, 1), seg=20, col=True, d=1.0): s.q.append(('cyl', (x, y, r, z0, z1, seg), None, m, np.array(tint, float), None, d)); s.colb(x - r * .86, y - r * .86, z0, x + r * .86, y + r * .86, z1) if col else None
    # --- логика
    def colb(s, x0, y0, z0, x1, y1, z1, tag=''): s.col.append([round(float(v), 3) for v in (x0, y0, z0, x1, y1, z1)] + ([tag] if tag else []))
    def ramp(s, x0, y0, x1, y1, z0, z1, axis): s.fl.append([x0, y0, x1, y1, z0, z1, axis])   # axis 1: по X, 2: по Y
    def mark(s, name, x, y, z=0, yaw=0, **kw): s.mk[name] = dict(p=[round(float(v), 4) for v in (x, y, z)], yaw=yaw, **kw)
    def light(s, kind, loc, e, col=(1, 1, 1), st='B', **kw): s.lights.append((kind, loc, e, col, st, kw))
    def emit(s, g, color=(1, 1, 1), A=0.0, B=8.0, mat_='plastic'):
        if g not in s.em: s.em[g] = P(); s.emis[g] = dict(color=[float(c) for c in color], A=A, B=B, mat=mat_)
        return s.em[g]
    def lamp(s, x, y, z, w, l, g='lamp', color=(1, .95, .82), A=0, B=9, frame=True):
        """потолочная панель: светящийся прямоугольник вниз"""
        p = s.emit(g, color, A, B); p.add([(x - w / 2, y + l / 2, z), (x + w / 2, y + l / 2, z), (x + w / 2, y - l / 2, z), (x - w / 2, y - l / 2, z)], [(0, 1, 2, 3)], [(0, 0)] * 4, (1, 1, 1), M_['plastic'])
        if frame:
            for cx, cy, a, b in ((x - w / 2 - .02, y, .04, l + .08), (x + w / 2 + .02, y, .04, l + .08), (x, y - l / 2 - .02, w, .04), (x, y + l / 2 + .02, w, .04)): box(s.vl, (cx, cy, z - .005), (a, b, .03), (.6, .6, .58), M_['plastic'], .004)
    def pq(s, x, y, z, w, h, yaw, cell, atlas='posters', tint=(1, 1, 1), em=None, tilt=0, off=.006):
        """плакат/табличка на стене; yaw — куда смотрит (0 = -Y, 90 = +X, 180 = +Y, 270 = -X). cell: (u0,v0,u1,v1)"""
        n = 1 if em else 3; V = []; U = []; F = []; u0, v0, u1, v1 = cell
        for j in range(n + 1):
            for i in range(n + 1): a, b = i / n, j / n; c = .010 * math.sin(a * 3.1) * (b if not em else 0); V.append(((a - .5) * w, -off - c * (0 if em else 1), (b - .5) * h)); U.append((u0 + (u1 - u0) * a, v0 + (v1 - v0) * b))
        for j in range(n):
            for i in range(n): k = j * (n + 1) + i; F.append((k, k + 1, k + n + 2, k + n + 1))
        (s.em[em] if em else s.vl).add(V, F, U, tint, M_[atlas], Matrix.Translation((x, y, z)) @ Rm(0, 0, math.radians(yaw)) @ Rm(0, math.radians(tilt), 0))
    def poster(s, i, x, y, z, yaw, h=.9, tilt=None): c, r = i % 4, i // 4; s.pq(x, y, z, h * .8, h, yaw, (c / 4, 1 - (r + 1) / 4, (c + 1) / 4, 1 - r / 4), tilt=rng.uniform(-2, 2) if tilt is None else tilt)
    def plate(s, k, x, y, z, yaw, w=.5): i = 14 + k // 8; j = k % 8; u = (i % 2) * .5 + (j % 4) * .125; v = 1 - ((i // 2) * .125 + (j // 4) * .0625); s.pq(x, y, z, w, w * .5, yaw, (u + .002, v - .0605, u + .123, v - .002), 'signs', tilt=rng.uniform(-1, 1))
    def sign(s, i, x, y, z, yaw, w, g=None, B=2.2, A=0, back=(.08, .08, .09), dep=.16):
        """световой короб"""
        g = g or 'sign%d' % i; s.emit(g, (1, 1, 1), A, B, 'signs'); u = (i % 2) * .5; v = 1 - (i // 2) * .125; h = w / 4; s.pq(x, y, z, w, h, yaw, (u + .002, v - .123, u + .498, v - .002), 'signs', em=g, off=dep + .004); box(s.vl, (0, -dep / 2, 0), (w + .06, dep, h + .06), back, M_['plastic'], .01, Matrix.Translation((x, y, z)) @ Rm(0, 0, math.radians(yaw)))
    def probes(s, x0, y0, x1, y1, z, step): nx = max(1, round((x1 - x0) / step)); ny = max(1, round((y1 - y0) / step)); s.pr.append(dict(x0=x0, y0=y0, x1=x1, y1=y1, z=z, nx=nx + 1, ny=ny + 1))
    # --- сборка
    def pack(s):
        items = []
        for i, q in enumerate(s.q):
            if isinstance(q[0], str): x, y, r, z0, z1, seg = q[1]; w, h = 2 * math.pi * r, z1 - z0
            else: w, h = np.linalg.norm(q[1]), np.linalg.norm(q[2])
            items.append((w * q[6], h * q[6], i))
        N = s.size; pad = 2
        def tryd(d):
            R = []
            for w, h, i in items: a, b = max(2, int(math.ceil(w * d))), max(2, int(math.ceil(h * d))); rot = b > a; R.append((min(a, b), max(a, b), i, rot))
            if max(r[1] for r in R) + 2 * pad > N: return None
            R.sort(key=lambda r: (-r[0], -r[1])); shelves = []; y = 0; pos = {}
            for h, w, i, rot in R:
                h2, w2 = h + 2 * pad, w + 2 * pad
                for sh in shelves:
                    if sh[1] >= h2 and sh[2] + w2 <= N: pos[i] = (sh[2] + pad, sh[0] + pad, w, h, rot); sh[2] += w2; break
                else:
                    if y + h2 > N: return None
                    shelves.append([y, h2, w2]); pos[i] = (pad, y + pad, w, h, rot); y += h2
            return pos
        lo, hi = 1.0, float(s.dens)
        if tryd(hi): return tryd(hi), hi
        for _ in range(22):
            m = (lo + hi) / 2
            if tryd(m): lo = m
            else: hi = m
        return tryd(lo), lo
    def build(s):
        pos, d = s.pack(); N = s.size; V = []; F = []; U = []; W2 = []; C = []; MI = []; n = 0
        for i, q in enumerate(s.q):
            x, y, w, h, rot = pos[i]; tile = MATS[q[3]][0] or 1
            if isinstance(q[0], str):
                cx, cy, r, z0, z1, seg = q[1]; g = [(k / seg, t) for t in (0, 1) for k in range(seg + 1)]; vs = [(cx + r * math.cos(a * 2 * math.pi), cy + r * math.sin(a * 2 * math.pi), z0 + (z1 - z0) * b) for a, b in g]; uv = [(a * 2 * math.pi * r / tile, (z0 + (z1 - z0) * b) / tile) for a, b in g]; fs = [(k, k + 1, k + seg + 2, k + seg + 1) for k in range(seg)]
            else:
                g = [(0, 0), (1, 0), (1, 1), (0, 1)]; p, du, dv = q[:3]; vs = [p + du * a + dv * b for a, b in g]; nn = np.cross(du, dv); ax = int(np.argmax(np.abs(nn))); fs = [(0, 1, 2, 3)]
                uv = q[5] or [((v[0], v[1]) if ax == 2 else (v[1], v[2]) if ax == 0 else (v[0], v[2])) for v in vs]
                if not q[5]: uv = [(a / tile, b / tile) for a, b in uv]
            for (a, b), v, u in zip(g, vs, uv):
                if rot: a, b = b, a
                V.append(v); U.append(u); W2.append(((x + .5 + a * (w - 1)) / N, (y + .5 + b * (h - 1)) / N)); C.append(q[4])
            F += [tuple(n + k for k in f) for f in fs]; MI += [M_[q[3]]] * len(fs); n = len(V)
        used = sorted(set(MI)); o = mesh(s.name + '_lm', V, F, U, [bmat(MN[k]) for k in used], [used.index(k) for k in MI], False); l2 = o.data.uv_layers.new(name='LM'); idx = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', idx); l2.data.foreach_set('uv', np.asarray(W2, np.float32)[idx].ravel()); a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.array(C), np.ones((n, 1))], 1).astype(np.float32).ravel())
        for p in o.data.polygons: p.use_smooth = False
        s.olm = o; s.used = used; log(s.name, 'LM quads', len(s.q), 'texel/m %.1f' % d)
        def mk(p, nm, emit=None):
            undup(p); us = sorted(set(p.M)); ob = p.obj(nm, [bmat(MN[k], emit) for k in us]); ob.data.polygons.foreach_set('material_index', np.array([us.index(k) for k in p.M], np.int32)); ob['mats'] = us; ob.data.set_sharp_from_angle(angle=math.radians(38)); return ob
        s.ovl = mk(s.vl, s.name + '_vl') if s.vl.n else None; s.oem = {}
        for g, p in s.em.items():
            if p.n:
                ob = mk(p, 'em_' + g, True); s.oem[g] = ob
                for sl in ob.material_slots: m = sl.material.copy(); sl.material = m; b = bsdf(m); 
        s.ogl = mk(s.gl, s.name + '_gl') if s.gl.n else None
        if s.ogl: s.ogl.hide_render = True
        pv = []; pf = []
        for g in s.pr:
            for j in range(g['ny']):
                for i in range(g['nx']):
                    x = g['x0'] + (g['x1'] - g['x0']) * i / max(1, g['nx'] - 1); y = g['y0'] + (g['y1'] - g['y0']) * j / max(1, g['ny'] - 1); b = len(pv); e = .03; pv += [(x + e, y, g['z']), (x - e, y, g['z']), (x, y + e, g['z']), (x, y - e, g['z']), (x, y, g['z'] + e), (x, y, g['z'] - e)]; pf += [(b + a, b + c, b + d_) for a, c, d_ in ((4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3))]
        s.opr = mesh('probes', pv, pf, None, [mat('pm', (.5, .5, .5))]) if pv else None
        if s.opr: s.opr.hide_render = True
    def setstate(s, st):
        for g, o in s.oem.items():
            e = s.emis[g]
            for sl in o.material_slots:
                b = bsdf(sl.material); sl.material.node_tree.nodes['EM'].inputs[1].default_value = e[st]; q = b.inputs['Emission Color']
                if not q.links or e['mat'] == 'plastic': [sl.material.node_tree.links.remove(l) for l in list(q.links)]; q.default_value = (*e['color'], 1)
        for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
        for kind, loc, e, c, sts, kw in s.lights:
            if st in sts: light(kind, loc, e, c, **kw)
        world(*s.world[st])
    def vbake(s, o, spp):
        h = o.hide_render; o.hide_render = False; me = o.data; k = me.color_attributes.get('L') or me.color_attributes.new('L', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = k; sc = bpy.context.scene; activate(o); sc.cycles.samples = spp; sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_pass_direct = True; sc.render.bake.use_pass_indirect = True; sc.render.bake.use_pass_color = False; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); c = np.empty(len(me.vertices) * 4, np.float32); k.data.foreach_get('color', c); o.hide_render = h; return c.reshape(-1, 4)[:, :3].copy()
    def lbake(s, spp):
        N = s.size; im = bpy.data.images.new('lm', N, N, alpha=False, float_buffer=True, is_data=True); o = s.olm
        for sl in o.material_slots: t = sl.material.node_tree; n = t.nodes.get('__bk') or t.nodes.new('ShaderNodeTexImage'); n.name = '__bk'; n.image = im; t.nodes.active = n
        o.data.uv_layers.active = o.data.uv_layers['LM']; activate(o); sc = bpy.context.scene; sc.cycles.samples = spp; sc.render.bake.target = 'IMAGE_TEXTURES'; sc.render.bake.margin = 3; sc.render.bake.margin_type = 'EXTEND'; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); a = denoise(im); bpy.data.images.remove(im); return a
    def run(s, spp=96, only=None):
        s.build(); sc = bpy.context.scene; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 6; sc.cycles.use_fast_gi = False; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; R = {}
        for st in s.states:
            t = time.time(); s.setstate(st); L = s.lbake(spp); t1 = time.time(); VL = s.vbake(s.ovl, spp * 2) if s.ovl else None; PR = s.vbake(s.opr, spp * 6) if s.opr else None; R[st] = (L, VL, PR); log(s.name, st, 'lm %.0fs vl %.0fs' % (t1 - t, time.time() - t1), 'mean %.3f p99 %.2f' % (L.mean(), np.percentile(L, 99.5)))
        s.export(R)
    def shots(s, cams, st='B', spp=40, res=(960, 540), exp=0.0):
        s.build(); s.setstate(st)
        if s.ogl: s.ogl.hide_render = True
        for i, (p, t, l) in enumerate(cams): camera(p, t, l); render(OUT + '/%s_%d.png' % (s.name, i), res, spp, exposure=exp)
    def go(s, cams=(), spp=96, exp=1.2, pspp=32, st='B'):
        if 'pv' in sys.argv: s.shots(cams, 'A' if 'A' in sys.argv else st, pspp, exp=exp)
        else: s.run(spp)
    def export(s, R):
        os.makedirs(A + '/level', exist_ok=True); H = dict(name=s.name, states=s.states, meshes=[], colliders=s.col, floors=s.fl, markers=s.mk, emis=s.emis, probes=[], lm=s.size, scale={}); B = bytearray(); sc = {}
        if s.box: x0, y0, x1, y1, z0, z1 = s.box; H['box'] = [x0, -y1, x1, -y0, z0, z1]   # коробка отражений (Blender) -> three
        if s.envc: H['envc'] = [s.envc[0], s.envc[2], -s.envc[1]]
        for st, (L, VL, PR) in R.items():
            m = max(.004, float(np.percentile(L.max(-1), 99.8)), float(np.percentile(VL, 99.7)) if VL is not None else 0); H['scale'][st] = m; sc[st] = m; save_img(np.sqrt(np.clip(L / m, 0, 1)), A + '/level/%s_%s.webp' % (s.name, st), 90)
        def put(a): 
            o = len(B); b = np.ascontiguousarray(a).tobytes(); B.extend(b); B.extend(b'\0' * (-len(b) % 4)); return o
        def dump(o, kind, mats, group=None, lum=None):
            me = o.data; me.calc_loop_triangles(); nl = len(me.loops); vi = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(nl * 2, np.float32); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); c = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', c); c = c.reshape(-1, 4)[vi, :3]
            lt = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); lt = lt.reshape(-1, 3); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi); l2 = None
            if kind == 'lm': l2 = np.empty(nl * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', l2); l2 = l2.reshape(-1, 2)
            for k in np.unique(mi):
                tri = lt[mi == k]; w = co[vi]; # (x,y,z)->(x,z,-y)
                key = np.concatenate([w, np.round(nr, 2), np.round(uv, 4), np.round(c, 3)] + ([l2] if l2 is not None else []) + ([lum[st][vi] for st in lum] if lum else []), 1).astype(np.float32); ids = tri.ravel(); kk = np.ascontiguousarray(key[ids]).view(np.dtype((np.void, key.shape[1] * 4))).ravel(); _, first, inv = np.unique(kk, return_index=True, return_inverse=True); sel = ids[first]; nv = len(sel); p = w[sel][:, [0, 2, 1]] * [1, 1, -1]; n = nr[sel][:, [0, 2, 1]] * [1, 1, -1]; mn, mx = p.min(0), p.max(0); ext = np.maximum(mx - mn, 1e-6); u = uv[sel]; um, uM = u.min(0), u.max(0); ue = np.maximum(uM - um, 1e-6); d = dict(kind=kind, mat=MN[mats[k]], n=nv, i=int(len(ids)), min=[float(x) for x in mn], ext=[float(x) for x in ext], umin=[float(x) for x in um], uext=[float(x) for x in ue])
                if group: d['group'] = group
                d['p'] = put(np.concatenate([np.round((p - mn) / ext * 65535), np.zeros((nv, 1))], 1).astype(np.uint16)); d['nr'] = put(np.concatenate([np.round(np.clip(n, -1, 1) * 127), np.zeros((nv, 1))], 1).astype(np.int8)); d['uv'] = put(np.round((u - um) / ue * 65535).astype(np.uint16)); d['c'] = put(np.concatenate([np.round(np.clip(l2s(c[sel]), 0, 1) * 255), np.full((nv, 1), 255)], 1).astype(np.uint8))
                if l2 is not None: d['uv1'] = put(np.round(np.clip(l2[sel], 0, 1) * 65535).astype(np.uint16))
                if lum:
                    for st in lum: d['L' + st] = put(np.concatenate([np.round(np.sqrt(np.clip(lum[st][vi][sel] / sc[st], 0, 1)) * 255), np.full((nv, 1), 255)], 1).astype(np.uint8))
                d['idx'] = put(inv.astype(np.uint32 if nv > 65535 else np.uint16)); H['meshes'].append(d)
        dump(s.olm, 'lm', s.used)
        if s.ovl: dump(s.ovl, 'vl', list(s.ovl['mats']), None, {st: R[st][1] for st in R})
        for g, o in s.oem.items(): dump(o, 'em', list(o['mats']), g)
        if s.ogl: dump(s.ogl, 'gl', list(s.ogl['mats']))
        o = 0
        for g in s.pr:
            n = g['nx'] * g['ny']; d = dict(g)
            for st in R: v = R[st][2][o * 6:(o + n) * 6].reshape(n, 6, 3)[:, [0, 1, 4, 5, 3, 2]]; d['L' + st] = [round(float(x), 4) for x in v.ravel()]
            H['probes'].append(d); o += n
        open(A + '/level/%s.bin' % s.name, 'wb').write(B); json.dump(H, open(A + '/level/%s.json' % s.name, 'w'), ensure_ascii=False, separators=(',', ':')); log(s.name, 'export: verts', sum(m['n'] for m in H['meshes']), 'tris', sum(m['i'] for m in H['meshes']) // 3, 'bin %d KB' % (len(B) // 1024), 'draws', len(H['meshes']))
def denoise(im):
    """OIDN через композитор"""
    sc0 = bpy.context.window.scene if bpy.context.window else bpy.context.scene; N = im.size[0]; raw = img_arr(im)[..., :3].copy()
    try:
        s2 = bpy.data.scenes.new('dn'); s2.render.resolution_x = s2.render.resolution_y = N; s2.render.resolution_percentage = 100; s2.render.engine = 'CYCLES'; s2.cycles.samples = 1; s2.view_settings.view_transform = 'Raw'; g = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a = g.nodes.new('CompositorNodeImage'); a.image = im; d = g.nodes.new('CompositorNodeDenoise'); 
        if 'HDR' in d.inputs: d.inputs['HDR'].default_value = True
        o = g.nodes.new('NodeGroupOutput'); g.links.new(a.outputs[0], d.inputs[0]); g.links.new(d.outputs[0], o.inputs[0]); s2.compositing_node_group = g; s2.render.use_compositing = True; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s2.collection.objects.link(cam); s2.camera = cam; s2.render.image_settings.file_format = 'OPEN_EXR'; s2.render.image_settings.color_depth = '32'; f = os.path.join(OUT, 'dn_%d.exr' % os.getpid()); s2.render.filepath = f; bpy.ops.render.render(write_still=True, scene='dn'); r = load_img(f)[..., :3]; os.remove(f); bpy.data.scenes.remove(s2); bpy.data.node_groups.remove(g); assert abs(r.mean() - raw.mean()) < .25 * raw.mean() + .01, (r.mean(), raw.mean()); return r
    except Exception as e: log('denoise failed', repr(e)[:300]); return raw
