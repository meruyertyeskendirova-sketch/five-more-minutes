"""Набор деталей: накопитель геометрии, игрушечные/металлические части, затенение вершин."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from u import *
from mathutils.bvhtree import BVHTree
rng = np.random.default_rng(42)
class P:
    """накопитель геометрии с цветом вершин и материалом граней"""
    def __init__(s): s.V = []; s.F = []; s.U = []; s.C = []; s.M = []; s.A = []; s.n = 0; s.pt = 1.  # pt — номер части тела (уходит в прозрачность цвета вершин)
    def add(s, V, F, U, col, m=0, M=None):
        V = np.asarray(V, float); U = np.zeros((len(V), 2)) if U is None else U
        if M is not None: A = np.array(M); V = V @ A[:3, :3].T + A[:3, 3]; flip = np.linalg.det(A[:3, :3]) < 0
        else: flip = False
        c = np.asarray(col, float); c = np.broadcast_to(c, (len(V), 3)) if c.ndim == 1 else c
        s.V.append(V); s.U.append(np.asarray(U, float)); s.C.append(c); s.A.append(np.full(len(V), s.pt)); s.F += [tuple(i + s.n for i in (f[::-1] if flip else f)) for f in F]; s.M += [m] * len(F); s.n += len(V)
    def merge(s, o, M):
        A = np.array(M); s.add(np.concatenate(o.V), o.F, np.concatenate(o.U), np.concatenate(o.C), 0, M); s.M[-len(o.F):] = o.M
    def obj(s, name, mats):
        o = mesh(name, np.concatenate(s.V), s.F, np.concatenate(s.U), mats, s.M); a = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); c = np.concatenate(s.C); a.data.foreach_set('color', np.concatenate([c, np.concatenate(s.A)[:, None]], 1).astype(np.float32).ravel()); o.data.color_attributes.active_color = a; return o
def Rm(rx=0, ry=0, rz=0): return mathutils.Euler((rx, ry, rz)).to_matrix().to_4x4()
def ellip(p, loc, r, col, rot=(0, 0, 0), seg=16, ring=10, m=0, nz=.06, flat=None, ts=.11):
    """плюшевая деталь — слегка мятый эллипсоид"""
    r = np.array(r if hasattr(r, '__len__') else (r,) * 3, float); V = []; U = []; ph = rng.uniform(0, 6.28, 6)
    for i in range(ring + 1):
        t = math.pi * i / ring
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg; d = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); w = 1 + nz * (math.sin(2.3 * a + ph[0]) * math.sin(t) * .5 + math.sin(3 * t + ph[1] + a) * .5 * math.sin(t)); q = d * r * w
            if flat: q[2] = max(q[2], -r[2] * flat)
            V.append(q); U.append((k / seg * 2 * math.pi * max(r[0], r[1]) / ts, i / ring * math.pi * r[2] / ts))
    F = []; w = seg + 1
    for i in range(ring):
        for k in range(seg): a = i * w + k; F.append((a, a + w, a + w + 1, a + 1))
    p.add(V, F, U, col, m, Matrix.Translation(loc) @ Rm(*(rot or (0, 0, 0))))
def tub(p, pts, r, col, m=0, sides=6, n=12): V, F, U = tube(bez(pts, n), r, sides, uvs=(1, 9)); p.add(V, F, U, col, m)
def button(p, M, r, col, thread=(.75, .7, .6), seg=20):
    """пуговица лицом к -Y"""
    pr = [(r, 0), (r * 1.02, .12 * r), (r * .96, .26 * r), (r * .80, .28 * r), (r * .72, .18 * r), (.001, .18 * r)]; V = []; U = []; F = []
    for a, b in pr:
        for k in range(seg): t = 2 * math.pi * k / seg; V.append((a * math.cos(t), -b, a * math.sin(t))); U.append((0, 0))
    for i in range(len(pr) - 1):
        for k in range(seg): F.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg)[::-1][::-1])
    p.add(V, F, U, col, 1, M)
    for s in (-1, 1): q = P(); tub(q, [(-.26 * r, -.16 * r, -.26 * r * s), (0, -.34 * r, 0), (.26 * r, -.16 * r, .26 * r * s)], .07 * r, thread, 0, 5, 8); p.merge(q, M)
L_ = lambda h: np.array(lin(h))
def seam(p, pts, col, step=.020, w=.012, r=.0020):
    """грубые стежки поперёк линии"""
    Q = bez(pts, 60); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    for t in np.arange(step / 2, s[-1], step):
        c = np.array([np.interp(t, s, Q[:, k]) for k in range(3)]); d = np.array([np.interp(min(t + .004, s[-1]), s, Q[:, k]) for k in range(3)]) - c; n = np.cross(d, c); n /= np.linalg.norm(n) + 1e-9; o = c / (np.linalg.norm(c) + 1e-9)
        V, F, U = tube([c + n * w, c + o * .004, c - n * w], r, 4); p.add(V, F, U, col, 0)
def lathe(p, prof, col, m, seg=28, M=None):
    V = []; U = []; F = []; s = 0
    for i, (r, z) in enumerate(prof):
        if i: s += math.hypot(r - prof[i - 1][0], z - prof[i - 1][1])
        for k in range(seg + 1): a = 2 * math.pi * k / seg; V.append((r * math.cos(a), r * math.sin(a), z)); U.append((k / seg * 2, s * 4))
    w = seg + 1
    for i in range(len(prof) - 1):
        for k in range(seg): a = i * w + k; F.append((a, a + 1, a + w + 1, a + w))
    p.add(V, F, U, col, m, M)
def box(p, c, s, col, m, b=.008, M=None):
    """коробка со снятой фаской"""
    x, y, z = np.array(s) / 2; V = []; F = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1): V += [(sx * (x - b), sy * (y - b), sz * z), (sx * (x - b), sy * y, sz * (z - b)), (sx * x, sy * (y - b), sz * (z - b))]
    bm = bmesh.new(); [bm.verts.new(np.array(v) + c) for v in V]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.dissolve_limit(bm, angle_limit=.05, verts=bm.verts[:], edges=bm.edges[:]); bm.verts.index_update(); VV = []; U = []; FF = []
    for f in bm.faces:
        n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); i0 = len(VV)
        for v in f.verts: VV.append(v.co[:]); q = [v.co[i] for i in range(3) if i != a]; U.append((q[0] * 3, q[1] * 3))
        FF.append(tuple(range(i0, len(VV))))
    bm.free(); p.add(VV, FF, U, col, m, M)
def ao(obs, dist=.22, rays=26):
    """затенение в цвет вершин"""
    V = []; F = []; o = 0
    for ob in obs: V += [ob.matrix_world @ v.co for v in ob.data.vertices]; F += [[i + o for i in f.vertices] for f in ob.data.polygons]; o = len(V)
    T = BVHTree.FromPolygons(V, F); D = rng.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]
    for ob in obs:
        a = ob.data.color_attributes['Col']; c = np.empty(len(ob.data.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); k = np.zeros(len(c))
        for i, v in enumerate(ob.data.vertices):
            n = v.normal; q = ob.matrix_world @ v.co + n * .004; h = 0
            for d in D:
                if d.dot(n) < 0: d = -d
                r = T.ray_cast(q, d, dist); h += 0 if r[0] is None else 1 - .5 * r[3] / dist
            k[i] = 1 - h / rays
        g = np.clip(.10 + 1.05 * k, 0, 1)[:, None]; nz = np.array([mathutils.noise.noise(ob.matrix_world @ v.co * 9) for v in ob.data.vertices])[:, None]; c[:, :3] *= (g ** 1.25) * (.86 + .28 * nz) * np.array([1, .96, .90]) ** (3 * (1 - g)); a.data.foreach_set('color', np.clip(c, 0, 1).astype(np.float32).ravel())
