"""Лепка персонажей: объёмы из формул (SDF) -> сетка -> запечённые карты -> кости -> GLB.
Лицо смотрит в -Y, верх +Z, левая рука персонажа в +X."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import openvdb as vdb
F4 = np.float32
def rot3(r): return np.array(Rm(*r))[:3, :3].astype(F4)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * (k / 6)

# ---------- объёмный шум (бесшовный, выборка в любой точке)
_nv = {}
def nvol(seed):
    if seed not in _nv:
        r = np.random.default_rng(1000 + seed); n = 64; f = np.fft.fftfreq(n) * n; a, b, c = np.meshgrid(f, f, np.fft.rfftfreq(n) * n, indexing='ij'); k = np.sqrt(a * a + b * b + c * c); s = (r.normal(size=k.shape) + 1j * r.normal(size=k.shape)) * np.exp(-((k - 8) / 3.) ** 2); v = np.fft.irfftn(s, s=(n, n, n)); _nv[seed] = (v / v.std()).astype(F4)
    return _nv[seed]
def _tri(v, x, y, z):
    n = v.shape[0]; X = [np.asarray(q, F4) for q in (x, y, z)]; I = [np.floor(q) for q in X]; W_ = [q - i for q, i in zip(X, I)]; I = [i.astype(np.int32) % n for i in I]; J = [(i + 1) % n for i in I]; out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): out = out + v[(J if a else I)[0], (J if b else I)[1], (J if c else I)[2]] * (W_[0] if a else 1 - W_[0]) * (W_[1] if b else 1 - W_[1]) * (W_[2] if c else 1 - W_[2])
    return out
def n3(x, y, z, wl, seed=0, octv=1, gain=.5, an=(1, 1, 1)):
    """шум с длиной волны wl метров; an — растяжение по осям"""
    s = 0; a = 1; t = 0
    for o in range(octv): s = s + a * _tri(nvol(seed + o), x / (wl * an[0]) * 8, y / (wl * an[1]) * 8, z / (wl * an[2]) * 8); t += a * a; a *= gain; wl *= .5
    return s / math.sqrt(t)

# ---------- простые тела: (функция расстояния, нижний угол, верхний угол)
def A3(v): return np.asarray(v, F4)
def sph(c, r): c = A3(c); return (lambda x, y, z: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - F4(r)), c - r, c + r
def _loc(c, R):
    def g(x, y, z):
        x = x - c[0]; y = y - c[1]; z = z - c[2]
        if R is None: return x, y, z
        return R[0, 0] * x + R[1, 0] * y + R[2, 0] * z, R[0, 1] * x + R[1, 1] * y + R[2, 1] * z, R[0, 2] * x + R[1, 2] * y + R[2, 2] * z
    return g
def ell(c, r, rot=None):
    c = A3(c); r = A3(r); R = rot3(rot) if rot is not None else None; g = _loc(c, R); m = float(r.max())
    def f(x, y, z): x, y, z = g(x, y, z); k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + F4(1e-5); k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + F4(1e-5) / r.min(); return k0 * (k0 - 1) / k1
    e = np.abs(R) @ r if R is not None else r; return f, c - e, c + e
def cap(a, b, ra, rb=None):
    a = A3(a); b = A3(b); rb = ra if rb is None else rb; ba = b - a; bb = float(ba @ ba) + 1e-12; m = max(ra, rb)
    def f(x, y, z): px = x - a[0]; py = y - a[1]; pz = z - a[2]; h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / bb, 0, 1); return np.sqrt((px - h * ba[0]) ** 2 + (py - h * ba[1]) ** 2 + (pz - h * ba[2]) ** 2) - (F4(ra) + F4(rb - ra) * h)
    return f, np.minimum(a, b) - m, np.maximum(a, b) + m
def rbox(c, s, rot=None, r=.004):
    c = A3(c); s = A3(s) / 2 - F4(r); R = rot3(rot) if rot is not None else None; g = _loc(c, R)
    def f(x, y, z): x, y, z = g(x, y, z); qx = np.abs(x) - s[0]; qy = np.abs(y) - s[1]; qz = np.abs(z) - s[2]; return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2 + np.maximum(qz, 0) ** 2) + np.minimum(np.maximum(np.maximum(qx, qy), qz), 0) - F4(r)
    e = s + r; e = np.abs(R) @ e if R is not None else e; return f, c - e, c + e
def tor(c, R0, r, rot=None, sq=1.):
    """кольцо в плоскости XY; sq — сплющивание по оси"""
    c = A3(c); R = rot3(rot) if rot is not None else None; g = _loc(c, R)
    def f(x, y, z): x, y, z = g(x, y, z); return np.sqrt((np.sqrt(x * x + y * y) - F4(R0)) ** 2 + (z / F4(sq)) ** 2) - F4(r)
    e = A3((R0 + r, R0 + r, r * max(sq, 1))); e = np.abs(R) @ e if R is not None else e; return f, c - e, c + e
def cyl(c, r, h, rot=None, rd=.002):
    """цилиндр вдоль Z высотой h"""
    c = A3(c); R = rot3(rot) if rot is not None else None; g = _loc(c, R)
    def f(x, y, z): x, y, z = g(x, y, z); a = np.sqrt(x * x + y * y) - F4(r - rd); b = np.abs(z) - F4(h / 2 - rd); return np.minimum(np.maximum(a, b), 0) + np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) - F4(rd)
    e = A3((r, r, h / 2)); e = np.abs(R) @ e if R is not None else e; return f, c - e, c + e
def path(pts, rad, n=14, fold=None, k=0):
    """трубка по точкам; rad — радиусы по длине; fold(t, x, y, z) — добавка к радиусу"""
    Q = A3(bez(pts, n)) if len(pts) > 2 else A3(np.linspace(pts[0], pts[-1], n)); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = (L / L[-1]).astype(F4); r = np.interp(t, np.linspace(0, 1, len(rad)), rad).astype(F4) if hasattr(rad, '__len__') else np.full(len(Q), rad, F4); m = float(r.max())
    def f(x, y, z):
        best = None; T_ = None
        for i in range(len(Q) - 1):
            a = Q[i]; ba = Q[i + 1] - a; bb = float(ba @ ba) + 1e-12; px = x - a[0]; py = y - a[1]; pz = z - a[2]; h = np.clip((px * ba[0] + py * ba[1] + pz * ba[2]) / bb, 0, 1); d = np.sqrt((px - h * ba[0]) ** 2 + (py - h * ba[1]) ** 2 + (pz - h * ba[2]) ** 2) - (r[i] + (r[i + 1] - r[i]) * h)
            if best is None: best = d; T_ = (t[i] + (t[i + 1] - t[i]) * h) if fold else None
            else:
                if fold: w = d < best; T_ = np.where(w, t[i] + (t[i + 1] - t[i]) * h, T_)
                best = np.minimum(best, d)
        return best - fold(T_, x, y, z).astype(F4) if fold else best
    return f, Q.min(0) - m - .004, Q.max(0) + m + .004
def loft3(rings, fold=None):
    """тело из поперечников по высоте: (cx, cy, z, rx, ry, степень 2=овал, 4=прямоугольник)"""
    q = np.array(sorted(rings, key=lambda a: a[2]), float); zz = q[:, 2]; m = q[:, 3:5].max(); zf = np.linspace(zz[0], zz[-1], 160); C = [np.interp(zf, zz, q[:, i]) for i in (0, 1, 3, 4, 5)]; ker = np.ones(9) / 9; C = [np.convolve(np.pad(c, 4, 'edge'), ker, 'valid') for c in C]; hh = (zz[-1] - zz[0]) / 2; zc = (zz[-1] + zz[0]) / 2
    def f(x, y, z):
        c = [np.interp(z, zf, k).astype(F4) for k in C]; dx = x - c[0]; dy = y - c[1]; p = c[4]; L = np.sqrt(dx * dx + dy * dy) + F4(1e-6); u = ((np.abs(dx) / c[2]) ** p + (np.abs(dy) / c[3]) ** p) ** (1 / p); d = L * (1 - 1 / np.maximum(u, F4(1e-4)))
        if fold is not None: d = d - fold(np.arctan2(dy, dx), x, y, z).astype(F4)
        e = np.abs(z - F4(zc)) - F4(hh); return np.minimum(np.maximum(d, e), 0) + np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(e, 0) ** 2)
    x0 = (q[:, 0] - q[:, 3]).min(); x1 = (q[:, 0] + q[:, 3]).max(); y0 = (q[:, 1] - q[:, 4]).min(); y1 = (q[:, 1] + q[:, 4]).max(); return f, A3((x0, y0, zz[0])) - F4(.02), A3((x1, y1, zz[-1])) + F4(.02)
def plane(n, d): n = A3(n); n = n / np.linalg.norm(n); return (lambda x, y, z: x * n[0] + y * n[1] + z * n[2] - F4(d)), None, None
def inter(a, *bs):
    """пересечение тел (границы берутся у первого)"""
    def f(x, y, z):
        d = a[0](x, y, z)
        for b in bs: d = np.maximum(d, b[0](x, y, z))
        return d
    return f, a[1], a[2]
def neg(a): return (lambda x, y, z: -a[0](x, y, z)), a[1], a[2]
def shell(a, t): return (lambda x, y, z: np.abs(a[0](x, y, z) + F4(t / 2)) - F4(t / 2)), a[1], a[2]
def mir(fn):
    """fn(s) для левой и правой стороны"""
    return [q for s in (1, -1) for q in (lambda r: r if isinstance(r, list) else [r])(fn(s))]

class Vol:
    """объём: сетка расстояний"""
    def __init__(s, lo, hi, vox):
        s.vox = F4(vox); s.lo = A3(lo); s.n = tuple(int(math.ceil((hi[i] - lo[i]) / vox)) + 1 for i in range(3)); s.ax = [np.arange(k, dtype=F4) * F4(vox) + s.lo[i] for i, k in enumerate(s.n)]; s.d = np.full(s.n, 9, F4)
    def _sl(s, lo, hi, pad):
        if lo is None: return tuple(slice(0, k) for k in s.n)
        return tuple(slice(max(0, int((lo[i] - pad - s.lo[i]) / s.vox)), max(0, min(s.n[i], int((hi[i] + pad - s.lo[i]) / s.vox) + 2))) for i in range(3))
    def _pt(s, sl): return np.meshgrid(*(s.ax[i][sl[i]] for i in range(3)), indexing='ij', sparse=True)
    def add(s, p, k=0, pad=None):
        for q in (p if isinstance(p, list) else [p]):
            sl = s._sl(q[1], q[2], pad or max(k + .012, .045))
            if all(a.stop > a.start for a in sl): s.d[sl] = smin(s.d[sl], q[0](*s._pt(sl)), k)
        return s
    def sub(s, p, k=0, pad=None):
        for q in (p if isinstance(p, list) else [p]):
            sl = s._sl(q[1], q[2], pad or max(k + .012, .045))
            if all(a.stop > a.start for a in sl): s.d[sl] = -smin(-s.d[sl], q[0](*s._pt(sl)), k)
        return s
    def cut(s, p, k=0): s.d = -smin(-s.d, -p[0](*s._pt(tuple(slice(0, q) for q in s.n))), k); return s          # оставить внутри p
    def disp(s, f, lo=None, hi=None, pad=0):
        """вздутие поверхности: f(x,y,z) в метрах наружу"""
        sl = s._sl(lo, hi, pad) if lo is not None else tuple(slice(0, k) for k in s.n); b = np.abs(s.d[sl]) < .05
        if b.any(): e = np.broadcast_to(f(*s._pt(sl)), b.shape); s.d[sl] = np.where(b, s.d[sl] - e.astype(F4), s.d[sl])
        return s
    def quads(s):
        g = vdb.FloatGrid(9.); w = float(s.vox) * 5; g.copyFromArray(np.ascontiguousarray(np.clip(s.d, -w, w))); p, q = g.convertToQuads(0.); p = p * s.vox + s.lo; q = q.astype(np.int32); a, b, c = p[q[:, 0]], p[q[:, 1]], p[q[:, 2]]; d = p[q[:, 3]]; v = (np.einsum('ij,ij->i', a, np.cross(b, c)) + np.einsum('ij,ij->i', a, np.cross(c, d))).sum(); return p, (q if v > 0 else q[:, ::-1])
    def samp(s, P):
        q = (P - s.lo) / s.vox; n = np.array(s.n); ok = ((q >= 0) & (q <= n - 1.01)).all(1); out = np.full(len(P), 9, F4); q = q[ok]
        if not len(q): return out
        i = np.floor(q).astype(np.int64); f = (q - i).astype(F4); d = s.d.ravel(); sy = s.n[2]; sx = s.n[1] * sy; b = i[:, 0] * sx + i[:, 1] * sy + i[:, 2]; r = 0
        for a in (0, 1):
            for c in (0, 1):
                for e in (0, 1): r = r + d[b + a * sx + c * sy + e] * (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if c else 1 - f[:, 1]) * (f[:, 2] if e else 1 - f[:, 2])
        out[ok] = r; return out
    def grad(s, P, e=None):
        e = e or float(s.vox); g = np.empty((len(P), 3), F4)
        for i in range(3): o = np.zeros(3, F4); o[i] = e; g[:, i] = s.samp(P + o) - s.samp(P - o)
        return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)

def np_mesh(name, V, Q):
    me = bpy.data.meshes.new(name); n = len(Q); k = Q.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, F4).ravel()); me.loops.add(n * k); me.loops.foreach_set('vertex_index', np.ascontiguousarray(Q).astype(np.int32).ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.update(calc_edges=True); me.validate(); return link(bpy.data.objects.new(name, me))

def loose(o, least=24):
    """убрать мелкие оторванные кусочки"""
    me = o.data; n = len(me.vertices); r = list(range(n))
    def f(a):
        while r[a] != a: r[a] = r[r[a]]; a = r[a]
        return a
    for e in me.edges: a, b = f(e.vertices[0]), f(e.vertices[1]); r[a] = b
    c = {}
    for p in me.polygons: c[f(p.vertices[0])] = c.get(f(p.vertices[0]), 0) + 1
    bad = {k for k, v in c.items() if v < least}
    if bad: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if f(v.index) in bad], context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
    return len(bad)
class Part:
    def __init__(s, name, vol, tris, paint, bones, soft=.03, uv=1., bump=None, wfn=None): s.__dict__.update(name=name, vol=vol, tris=tris, paint=paint, bones=bones, soft=soft, uv=uv, bump=bump, wfn=wfn)  # wfn(P) -> {кость: доля} поверх обычных весов
class Sculpt:
    """собирает части в одну модель с общей развёрткой"""
    def __init__(s, name): s.name = name; s.parts = []; s.bones = {}
    def bone(s, n, h, t=None, par=None): s.bones[n] = (A3(h), A3(t if t is not None else np.array(h) + (0, 0, .08)), par)
    def part(s, *a, **k): p = Part(*a, **k); s.parts.append(p); return p
    def low(s):
        obs = []
        for i, p in enumerate(s.parts):
            V, Q = p.vol.quads(); o = np_mesh(p.name, V, Q); n = len(Q) * 2; o = decimate(o, p.tris); m = o.modifiers.new('t', 'TRIANGULATE'); o = apply_all(o); loose(o); o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', np.full(len(o.data.polygons), i, np.int32)); g = o.data.attributes.new('partv', 'INT', 'POINT'); g.data.foreach_set('value', np.full(len(o.data.vertices), i, np.int32)); log(s.name, p.name, n, '->', len(o.data.polygons)); obs.append(o)
        o = join(obs, s.name); me = o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UV'); activate(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(getattr(s, 'angle', 62)), island_margin=.003); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        if getattr(s, 'unlap', 0): s._unlap(me, s.unlap)
        if any(p.uv != 1 for p in s.parts):
            uv = np.empty(len(me.loops) * 2, F4); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); f = np.empty(len(me.polygons), np.int32); me.attributes['part'].data.foreach_get('value', f); uv *= np.array([p.uv for p in s.parts], F4)[np.repeat(f, 3)][:, None]; me.uv_layers['UV'].data.foreach_set('uv', uv.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); (bpy.ops.uv.pack_islands(margin_method='FRACTION', margin=s.margin, rotate=True) if getattr(s, 'margin', 0) else bpy.ops.uv.pack_islands(margin=.0035, rotate=True)); bpy.ops.object.mode_set(mode='OBJECT'); s.o = o; return o
    def _unlap(s, me, rounds=2, size=2048):
        """острова, которые при проекции легли сами на себя (нос, ухо, подбородок), режет и разворачивает куски заново"""
        n = len(me.polygons); li = np.empty(n * 3, np.int32); me.loops.foreach_get('vertex_index', li); V = np.empty(len(me.vertices) * 3, F4); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); T = V[li.reshape(-1, 3)]; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(N, axis=1) + 1e-12
        for r in range(rounds):
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.002, rotate=False); bpy.ops.object.mode_set(mode='OBJECT')
            uv = np.empty(n * 6, F4); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); q = np.round(uv.reshape(-1, 2) * 2e5).astype(np.int64); _, cid = np.unique(np.stack([li.astype(np.int64), q[:, 0], q[:, 1]], 1), axis=0, return_inverse=True); cid = cid.reshape(-1, 3); lab = np.arange(n)
            for _ in range(600):                                                  # номер острова
                m = np.full(cid.max() + 1, n, np.int64); np.minimum.at(m, cid.ravel(), np.repeat(lab, 3)); w = m[cid].min(1)
                if (w == lab).all(): break
                lab = w
            mean = np.zeros((n, 3)); np.add.at(mean, lab, N); mean /= np.linalg.norm(mean, axis=1, keepdims=True) + 1e-12; face = (N / L[:, None] * mean[lab]).sum(1); U = uv * size - .5; A = []; B = []
            for t in range(n):
                a, b, c = U[t]; D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
                if abs(D) < 1e-6: continue
                x0, x1 = int(np.ceil(min(a[0], b[0], c[0]))), int(np.floor(max(a[0], b[0], c[0]))); y0, y1 = int(np.ceil(min(a[1], b[1], c[1]))), int(np.floor(max(a[1], b[1], c[1])))
                if x1 < x0 or y1 < y0: continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1, dtype=F4), np.arange(y0, y1 + 1, dtype=F4)); l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / D; l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / D; k = (l1 > .02) & (l2 > .02) & (1 - l1 - l2 > .02)
                if k.any(): A.append((Y[k] * size + X[k]).astype(np.int64)); B.append(np.full(int(k.sum()), t))
            A = np.concatenate(A); B = np.concatenate(B); o = np.argsort(A, kind='stable'); A = A[o]; B = B[o]; d = np.where(A[1:] == A[:-1])[0]; bad = np.zeros(n, bool)
            if len(d): t1, t2 = B[d], B[d + 1]; bad[np.where(face[t1] < face[t2], t1, t2)] = True
            for _ in range(2): c = np.zeros(cid.max() + 1, bool); c[cid[bad].ravel()] = True; bad |= c[cid].any(1) & (face < .55)
            log('накладки развёртки: проход', r, 'треугольников', int(bad.sum()), 'из', n)
            if not bad.any(): break
            me.polygons.foreach_set('select', bad); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.object.mode_set(mode='OBJECT'); me.polygons.foreach_set('select', bad); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.003); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    def dist(s, P):
        d = np.full(len(P), 9, F4)
        for p in s.parts: d = np.minimum(d, p.vol.samp(P))
        return d
    def ao(s, P, N, hs=(.004, .009, .018, .032), k=1.0):
        a = np.zeros(len(P), F4); w = 1.; t = 0
        for h in hs: a += w * np.clip(1 - s.dist(P + N * F4(h)) / h, 0, 1); t += w; w *= .8
        return np.clip(1 - k * a / t, 0, 1)
    def bake(s, size=2048, tag=None):
        o = s.o; me = o.data; T_ = len(me.polygons); li = np.empty(T_ * 3, np.int32); me.loops.foreach_get('vertex_index', li); V = np.empty(len(me.vertices) * 3, F4); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); N = np.empty(len(me.vertices) * 3, F4); me.vertices.foreach_get('normal', N); N = N.reshape(-1, 3); uv = np.empty(T_ * 6, F4); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 3, 2); tri = li.reshape(-1, 3); pt = np.empty(T_, np.int32); me.attributes['part'].data.foreach_get('value', pt)
        U = uv.copy(); U[..., 0] = U[..., 0] * size - .5; U[..., 1] = (1 - U[..., 1]) * size - .5; IY = []; IX = []; IT = []; BA = []
        for t in range(T_):
            a, b, c = U[t]; x0 = max(0, int(min(a[0], b[0], c[0]) - .6)); x1 = min(size - 1, int(max(a[0], b[0], c[0]) + 1.6)); y0 = max(0, int(min(a[1], b[1], c[1]) - .6)); y1 = min(size - 1, int(max(a[1], b[1], c[1]) + 1.6)); D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(D) < 1e-9 or x1 < x0 or y1 < y0: continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1, dtype=F4), np.arange(y0, y1 + 1, dtype=F4)); l1 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / D; l2 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / D; l3 = 1 - l1 - l2; e = min(.45, .8 * max(abs(b[0] - a[0]) + abs(b[1] - a[1]), abs(c[0] - a[0]) + abs(c[1] - a[1]), 1) / abs(D)); k = (l1 >= -e) & (l2 >= -e) & (l3 >= -e)
            if k.any(): IY.append(Y[k].astype(np.int32)); IX.append(X[k].astype(np.int32)); IT.append(np.full(k.sum(), t, np.int32)); BA.append(np.stack([l1[k], l2[k], l3[k]], 1))
        IY = np.concatenate(IY); IX = np.concatenate(IX); IT = np.concatenate(IT); BA = np.concatenate(BA).astype(F4); C = np.full((size, size, 3), .5, F4); NR = np.zeros((size, size, 3), F4); NR[...] = (.5, .5, 1); O = np.zeros((size, size, 3), F4); O[...] = (1, .8, 0); K = np.zeros((size, size), bool)
        q1 = V[tri[:, 1]] - V[tri[:, 0]]; q2 = V[tri[:, 2]] - V[tri[:, 0]]; d1 = uv[:, 1] - uv[:, 0]; d2 = uv[:, 2] - uv[:, 0]
        IN = BA.min(1) > -.02                                                     # сначала поля островов, потом их нутро: сосед не закрасит мелкий остров
        for st, pi, p in [(st, pi, p) for st in (False, True) for pi, p in enumerate(s.parts)]:
            k = (pt[IT] == pi) & (IN == st)
            if not k.any(): continue
            t = IT[k]; b = BA[k]; iy = IY[k]; ix = IX[k]; P = np.einsum('ij,ijk->ik', b, V[tri[t]]); Nl = np.einsum('ij,ijk->ik', b, N[tri[t]]); Nl /= np.linalg.norm(Nl, axis=1, keepdims=True) + 1e-9; v = p.vol
            for _ in range(2): P = P - v.grad(P) * np.clip(v.samp(P), -.012, .012)[:, None]
            G = v.grad(P, float(v.vox) * 1.2); bad = (G * Nl).sum(1) < .05; G[bad] = Nl[bad]; ao_ = s.ao(P, G)
            if p.bump:                                                       # мелкий рельеф: h(x,y,z) в метрах
                e = max(float(v.vox) * .35, 4e-4); h0 = p.bump(P[:, 0], P[:, 1], P[:, 2]); g = np.stack([p.bump(P[:, 0] + e * (i == 0), P[:, 1] + e * (i == 1), P[:, 2] + e * (i == 2)) - h0 for i in range(3)], 1) / e; g -= G * (g * G).sum(1, keepdims=True); G = G - g; G /= np.linalg.norm(G, axis=1, keepdims=True) + 1e-9
            c, r, m = p.paint(P, G, ao_); C[iy, ix] = c; O[iy, ix] = np.stack([ao_, np.broadcast_to(r, ao_.shape), np.broadcast_to(m, ao_.shape)], 1)
            a1, a2 = q1[t], q2[t]; X1 = np.cross(a2, Nl); X2 = np.cross(Nl, a1); D = np.sign((a1 * X1).sum(1, keepdims=True)); Tn = (X1 * d1[t, :1] + X2 * d2[t, :1]) * D; Bn = (X1 * d1[t, 1:] + X2 * d2[t, 1:]) * D; sc = 1 / (np.sqrt(np.maximum((Tn ** 2).sum(1), (Bn ** 2).sum(1))) + 1e-12)[:, None]; Tn *= sc; Bn *= sc; M_ = np.stack([Tn, Bn, Nl], 2); det = np.linalg.det(M_); M_[np.abs(det) < 1e-4] = np.eye(3); w = np.linalg.solve(M_.astype(np.float64), G[..., None].astype(np.float64))[..., 0]; w[:, 2] = np.maximum(w[:, 2], .12); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-9; NR[iy, ix] = w * .5 + .5; K[iy, ix] = True
        for _ in range(10):                                                  # поля вокруг островов
            f = np.zeros_like(K);
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                S = np.roll(K, (dy, dx), (0, 1)) & ~K & ~f
                if S.any():
                    for A_ in (C, NR, O): A_[S] = np.roll(A_, (dy, dx), (0, 1))[S]
                    f |= S
            K |= f
        g = tag or s.name; F_ = {}
        for a, n, q in ((C, 'c', 90), (NR, 'n', 88), (O, 'o', 82)): F_[n] = A + '/tex/%s_%s.webp' % (g, n); save_img(a, F_[n], q)
        s.files = F_; log(s.name, 'карты', size, 'заполнено %.0f%%' % (100 * K.mean()), [os.path.getsize(f) // 1024 for f in F_.values()]); return F_
    def weights(s, smooth=2):
        o = s.o; me = o.data; n = len(me.vertices); V = np.empty(n * 3, F4); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); pv = np.empty(n, np.int32); me.attributes['partv'].data.foreach_get('value', pv); names = list(s.bones); Wt = np.zeros((n, len(names)), F4)
        for i, p in enumerate(s.parts):
            k = np.where(pv == i)[0]; bl = [b if isinstance(b, tuple) else (b, 0.) for b in p.bones]; D = []
            for b, off in bl: h, t, _ = s.bones[b]; e = t - h; u = np.clip(((V[k] - h) @ e) / (float(e @ e) + 1e-9), 0, 1); D.append(np.linalg.norm(V[k] - h - u[:, None] * e, axis=1) + off)
            D = np.stack(D, 1); w = np.exp(-(D - D.min(1, keepdims=True)) / p.soft); w /= w.sum(1, keepdims=True)
            for j, (b, _) in enumerate(bl): Wt[k, names.index(b)] += w[:, j]
            for b, q in (p.wfn(V[k]) if p.wfn else {}).items(): Wt[k] *= (1 - q)[:, None]; Wt[k, names.index(b)] += q
        ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
        for _ in range(smooth): S = Wt.copy(); c = np.ones(n, F4); np.add.at(S, ed[:, 0], Wt[ed[:, 1]]); np.add.at(S, ed[:, 1], Wt[ed[:, 0]]); np.add.at(c, ed[:, 0], 1); np.add.at(c, ed[:, 1], 1); Wt = S / c[:, None]
        o4 = np.argsort(-Wt, 1)[:, 4:]; np.put_along_axis(Wt, o4, 0, 1); Wt[Wt < .02] = 0; Wt /= Wt.sum(1, keepdims=True); s.W = Wt
        for j, b in enumerate(names):
            k = np.where(Wt[:, j] > 0)[0]
            if not len(k): continue
            g = o.vertex_groups.new(name=b); q = np.round(Wt[k, j], 3)
            for v in np.unique(q): g.add([int(x) for x in k[q == v]], float(v), 'REPLACE')
        arm = link(bpy.data.objects.new(s.name + '_rig', bpy.data.armatures.new(s.name + '_rig'))); activate(arm); bpy.ops.object.mode_set(mode='EDIT')
        for b, (h, t, par) in s.bones.items():
            eb = arm.data.edit_bones.new(b); eb.head = Vector(h.tolist()); eb.tail = eb.head + Vector((0, 0, .08)); eb.roll = 0
            if par: eb.parent = arm.data.edit_bones[par]
        bpy.ops.object.mode_set(mode='OBJECT'); o.parent = arm; m = o.modifiers.new('a', 'ARMATURE'); m.object = arm; s.arm = arm; return arm
    def material(s, rough=1.):
        m = img_mat(s.name, s.files['c'], s.files['n'], rough=.8); t = m.node_tree; b = bsdf(m); n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(s.files['o']); n.image.colorspace_settings.name = 'Non-Color'; q = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(n.outputs[0], q.inputs[0]); t.links.new(q.outputs[1], b.inputs['Roughness']); t.links.new(q.outputs[2], b.inputs['Metallic']); s.o.data.materials.clear(); s.o.data.materials.append(m); s.o.data.polygons.foreach_set('material_index', np.zeros(len(s.o.data.polygons), np.int32)); return m
    def finish(s, size=2048, extra=(), file=None):
        s.low(); s.bake(size); s.material()
        if s.bones: s.weights()
        for n in ('part', 'partv'):
            if n in s.o.data.attributes: s.o.data.attributes.remove(s.o.data.attributes[n])
        obs = [s.o] + ([s.arm] if s.bones else []) + list(extra); export_glb(A + '/models/%s.glb' % (file or s.name), obs, export_vertex_color='ACTIVE' if extra else 'NONE', export_active_vertex_color_when_no_material=False); return s.o

# ---------- краски (работаем в sRGB 0..1)
def rgb(h): return hexc(h)
def mixc(a, b, t): t = np.clip(t, 0, 1); t = t[:, None] if getattr(t, 'ndim', 0) == 1 else t; return a + (b - a) * t
def base(P, h): return np.broadcast_to(rgb(h), (len(P), 3)).copy()
def gauss(P, c, r): return np.exp(-(((P - A3(c)) / A3(r)) ** 2).sum(1))
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def shade(c, ao, k=.75, tint=(1, .93, .88)): g = np.clip(ao, 0, 1)[:, None]; return c * (1 - k * (1 - g)) * (np.array(tint, F4) ** ((1 - g) * 1.6))

# ---------- проверка глазами
def studio(cam, target, lens=50, key=(-1.6, -2.2, 2.6), e=120, bg=(.05, .05, .06), rim=80):
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]: bpy.data.objects.remove(o)
    light('AREA', key, e, (1, .94, .86), target, 1.0); light('AREA', (1.8, 1.6, 2.2), rim, (.55, .7, 1), target, 1.0); light('AREA', (2.2, -2, 1.2), e * .22, (.8, .88, 1), target, 1.6); world(bg); camera(cam, target, lens)
