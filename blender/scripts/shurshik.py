"""ШУРШИК — ожившая картонная фигура/пакет. Собирает модель, делает превью, стойку и GLB со скелетом."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from u import *
BW, BD, BH = 0.98, 0.50, 1.34; BP = 2 * (BW + BD); Z0 = 0.80
GR = dict(hw=0.36, cut=(0.525, 0.175))
EYES = [(-0.205, 0.985, 0.128), (0.205, 0.985, 0.106)]           # x, высота от низа пакета, радиус
SH = {'L': Vector((0.50, 0.0, Z0 + 0.80)), 'R': Vector((-0.50, 0.0, Z0 + 0.80))}   # плечи
HIP = {'L': Vector((0.23, 0.0, Z0 + 0.015)), 'R': Vector((-0.23, 0.0, Z0 + 0.015))}
ARM, LEG, RA, RL = 1.50, 0.66, 0.026, 0.030
Hmap = None
def disp(u, v):
    global Hmap
    if Hmap is None: Hmap = np.load(os.path.join(OUT, 'bag_h.npy'))
    return samp(Hmap, u, v)
def front_y(x, h):
    """передняя стенка пакета (Blender: вперёд = -Y)"""
    t = h / BH; dep = BD * (1 - 0.30 * t ** 1.5); bulge = 0.055 * math.cos(min(1, abs(x) / (BW / 2)) * math.pi / 2) * math.sin(math.pi * min(1, t * 1.02)) ** 0.7
    return -(dep / 2 + bulge)
NX, NS, NZ = 60, 22, 68
def bag():
    ring = []                                                        # (u, x, y01, panel)
    for i in range(NX): ring.append((i / NX * BW, -BW / 2 + BW * i / NX, 'f'))
    for i in range(NS): ring.append((BW + i / NS * BD, i / NS, 'r'))
    for i in range(NX): ring.append((BW + BD + i / NX * BW, BW / 2 - BW * i / NX, 'b'))
    for i in range(NS): ring.append((2 * BW + BD + i / NS * BD, i / NS, 'l'))
    n = len(ring); rm = NZ // 2; V = []; UV = []; rng = np.random.default_rng(2)
    jag = rng.uniform(-1, 1, n) * 0.010 + 0.008 * np.where(np.arange(n) % 2, 1, -1)
    def ycut(i):
        u, x, p = ring[i % n]
        if p != 'f': return 0.70
        t = abs(x) / GR['hw']
        return GR['cut'][0] + GR['cut'][1] * min(t, 1) ** 2 if t <= 1 else 0.70
    def pos(i, h, off=0.0):
        u, x, p = ring[i % n]; t = h / BH; dep = BD * (1 - 0.30 * t ** 1.5); wid = BW * (1 - 0.035 * math.sin(math.pi * t)); cr = 0.0
        d = float(disp(u / BP, t)) * (0.35 if i % n in (0,) else 1)
        if p == 'f': return Vector((x * wid / BW, front_y(x, h) - d - off, h))
        if p == 'b': return Vector((x * wid / BW, -front_y(x, h) + d + off, h))
        s = x; y = -dep / 2 + dep * s; fold = (1 - abs(2 * s - 1)) * (0.055 + 0.075 * t ** 2); sg = 1 if p == 'r' else -1
        return Vector((sg * (wid / 2 - fold + d + off), y if p == 'r' else -y, h))
    H = np.zeros((NZ + 1, n))
    for r in range(NZ + 1):
        for i in range(n):
            yc = ycut(i); H[r, i] = yc * r / rm if r <= rm else yc + (BH - yc) * (r - rm) / (NZ - rm)
    H[NZ] += np.where(np.arange(n) % 2, 0.007, -0.007) + 0.006 * np.sin(np.arange(n) * 0.13)
    cols = n + 1                                                    # шов по u: дублируем столбец
    for r in range(NZ + 1):
        for i in range(cols):
            h = H[r, i % n]; cut = r == rm and ring[i % n][2] == 'f' and abs(ring[i % n][1]) < GR['hw'] - 0.002
            if cut: h += jag[i % n]
            V.append(pos(i, h)); UV.append(((ring[i][0] if i < n else BP) / BP, h / BH))
    lip = [i for i in range(cols - 1) if ring[i][2] == 'f' and abs(ring[i][1]) < GR['hw'] - 0.002]; up = {}
    for i in lip: up[i] = len(V); V.append(V[rm * cols + i].copy()); UV.append(UV[rm * cols + i])
    F = []
    for r in range(NZ):
        for i in range(n):
            a, b = r * cols + i, r * cols + i + 1; c, d = b + cols, a + cols
            if r == rm: a = up.get(i, a); b = up.get(i + 1, b)
            F.append((a, b, c, d))
    # дно
    mi = [0] * len(F); c0 = len(V); V.append(Vector((0, 0, 0.012))); UV.append((0.72, 0.03))
    for i in range(n): F.append((c0, i + 1, i)); mi.append(0)
    # рот изнутри: воронка из красной бумаги, + зубы
    lipU = [up[i] for i in lip]; lipL = [rm * cols + i for i in lip]; loop = lipU + lipL[::-1]; m = len(loop); K = 7; rows = [loop]; cz = GR['cut'][0] + 0.03
    mo = []                                                         # (вершина, вес раскрытия, сторона)
    for k in range(1, K + 1):
        row = []; f = k / K
        for j, vi in enumerate(loop):
            p = V[vi]; s = (1 - f) ** 0.8; q = Vector((p.x * (0.16 + 0.84 * s), p.y + 0.012 + 0.34 * f ** 1.2, cz + (p.z - cz) * s)); row.append(len(V)); V.append(q); UV.append((j / m * 6, f * 2)); mo.append((row[-1], 1 - f, 1 if j < len(lipU) else -1, vi))
        rows.append(row)
    dup = []                                                        # начало воронки отдельными вершинами (другой материал/UV)
    for j, vi in enumerate(loop): dup.append(len(V)); V.append(V[vi] + Vector((0, 0.002, 0))); UV.append((j / m * 6, 0)); mo.append((dup[-1], 1, 1 if j < len(lipU) else -1, vi))
    rows[0] = dup
    for k in range(K):
        for j in range(m): a, b = rows[k][j], rows[k][(j + 1) % m]; F.append((a, b, rows[k + 1][(j + 1) % m], rows[k + 1][j])); mi.append(1)
    c1 = len(V); V.append(sum((V[i] for i in rows[K]), Vector()) / m); UV.append((0, 2))
    for j in range(m): F.append((rows[K][j], rows[K][(j + 1) % m], c1)); mi.append(1)
    teeth = []
    for side, ids, cnt, ln in ((1, lipU, 15, 0.105), (-1, lipL, 13, 0.085)):
        for k in range(cnt):
            t = (k + 0.5) / cnt; j = t * (len(ids) - 1); w = len(ids) / cnt * 0.52; a = ids[max(0, int(round(j - w)))]; b = ids[min(len(ids) - 1, int(round(j + w)))]
            e = math.sin(math.pi * t) ** 0.6 * rng.uniform(0.75, 1.2) * ln; pa, pb = V[a], V[b]; tip = (pa + pb) / 2 + Vector((rng.uniform(-.01, .01), 0.052, -side * e)); base = len(V)
            for p, u, vi in ((pa + Vector((0, .014, 0)), 0, a), (pb + Vector((0, .014, 0)), 1, b), (tip, .5, None), ((pa + pb) / 2 + Vector((0, .020, -side * e * .45)), .5, None)):
                V.append(p); UV.append((0.62 + u * 0.03, 0.62 + (0 if vi else 0.03))); mo.append((len(V) - 1, 1, side, vi if vi else (a, b)))
            for f in ((base, base + 3, base + 2), (base + 3, base + 1, base + 2), (base, base + 1, base + 3)): F.append(f if side > 0 else f[::-1]); mi.append(2)
    V = [v + Vector((0, 0, Z0)) for v in V]
    o = mesh('shur_bag', V, F, UV, [bpy.data.materials['bag'], bpy.data.materials['mouth'], bpy.data.materials['tooth']], mi)
    # морф «пасть»
    A0 = np.array([v[:] for v in V]); D = np.zeros_like(A0); nb = (NZ + 1) * cols
    def field(x, h, side, dist):
        w = max(0, 1 - (abs(x) / GR['hw']) ** 2.4); g = math.exp(-dist / (0.17 if side < 0 else 0.13)); 
        return Vector((0.0, -0.07 * w * g * (1.15 if side < 0 else 0.8), (0.17 if side > 0 else -0.33) * w * g + (0.03 * g * w)))
    lipset = {}
    for r in range(NZ + 1):
        for i in range(cols):
            u, x, p = ring[i % n]
            if p != 'f': continue
            side = -1 if r <= rm else 1; dist = abs(H[r, i % n] - ycut(i)); D[r * cols + i] = field(x, H[r, i % n], side, dist)
    for i in lip: D[up[i]] = field(ring[i][1], 0, 1, 0)
    for idx, w, side, src in mo: s = (D[src[0]] + D[src[1]]) / 2 if isinstance(src, tuple) else D[src]; D[idx] = s * (w ** 0.8 if w < 1 else 1)
    o.shape_key_add(name='Basis'); k = o.shape_key_add(name='open'); k.data.foreach_set('co', (A0 + D).astype(np.float32).ravel()); k.value = 0
    return o
def handle(side):
    """верёвочная ручка-«ухо»"""
    s = side; zt = Z0 + BH
    p = [(s * .33, -.085, zt - .16), (s * .345, -.10, zt - .04), (s * .39, -.07, zt + .13), (s * .37, -.03, zt + .29), (s * .27, -.01, zt + .36), (s * .185, -.02, zt + .27), (s * .16, -.07, zt + .10), (s * .135, -.10, zt - .04), (s * .13, -.085, zt - .16)]
    if s < 0: p = [(x * 1.02 - .01, y - .02 + .10 * max(0, z - zt), z - .30 * max(0, z - zt - .12)) for x, y, z in p]   # одно ухо надломлено
    V, F, U = twist_rope(bez(p, 90), 0.017, 2, 0.055, 7, uvs=(1, 10)); return mesh('ear%+d' % s, V, F, U, [bpy.data.materials['rope']])
def rope_line(a, b, R, name):
    P = np.linspace(np.array(a), np.array(b), 60); V, F, U = twist_rope(P, R, 3, 0.085, 7, uvs=(1, 8)); return mesh(name, V, F, U, [bpy.data.materials['rope']])
def rope_path(P, R, name): V, F, U = twist_rope(P, R, 3, 0.085, 7, uvs=(1, 8)); return mesh(name, V, F, U, [bpy.data.materials['rope']])

# ---- перчатка: запястье в нуле, пальцы вниз (-Z), ладонь вперёд (-Y), большой палец наружу (+X) для левой
FIN = [((-.062, 0, -.150), (-.082, -.004, -.235), (-.092, -.022, -.312)), ((-.004, 0, -.165), (-.006, -.004, -.262), (-.008, -.024, -.345)), ((.056, 0, -.150), (.074, -.004, -.238), (.084, -.022, -.316)), ((.070, -.012, -.060), (.128, -.030, -.108), (.152, -.044, -.172))]
def glove():
    ps = [ell((0, .004, -.105), (.088, .052, .088)), ell((0, .002, -.055), (.062, .046, .06))]
    for a, b, c in FIN: ps += [capsule(a, b, .034, .032), capsule(b, c, .032, .035)]
    o = join(ps, 'glove'); o = remesh(o, .0065, 6); o = decimate(o, 4200)
    # валик манжеты и три стёжки на тыльной стороне
    th = np.linspace(0, 2 * math.pi, 37); cuff = []
    for z, r, t in ((-.012, .060, .017), (.012, .064, .019)): P = np.stack([r * np.cos(th), .8 * r * np.sin(th), np.full_like(th, z)], 1); cuff.append(tube(P, t, 10, cap=False))
    for x in (-.042, 0, .042): P = bez([(x * .9, .050, -.075), (x, .0585, -.105), (x * 1.08, .053, -.145)], 14); cuff.append(tube(P, .0052, 6))
    V, F, U = merge(cuff); c = mesh('cuff', V, F, U); o.data.materials.clear(); o = join([o, c], 'glove'); 
    for p in o.data.polygons: p.use_smooth = True
    return o
def shoe():
    """туфля: щиколотка в (0,0,.17), носок вперёд (-Y), подошва z=0"""
    up = join([ell((0, -.155, .078), (.098, .125, .078)), ell((0, -.03, .085), (.078, .115, .075)), capsule((0, .03, .08), (0, .02, .165), .070, .056)], 'up'); up = remesh(up, .007, 5)
    bm = bmesh.new(); bm.from_mesh(up.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, .028), plane_no=(0, 0, 1), clear_inner=True); bm.to_mesh(up.data); bm.free(); up = decimate(up, 2600)
    # подошва: контур
    ang = np.linspace(0, 2 * math.pi, 49)[:-1]; P = []
    for a in ang:
        x, y = math.cos(a), math.sin(a); L = .165 if y > 0 else .195; wd = .094 if y < 0 else .080; P.append((wd * np.sign(x) * abs(x) ** .8 * (1 - .06 * (y > -.2) * (y < .5)), -.09 + L * np.sign(y) * abs(y) ** .85))
    V = []; F = []; U = []; n = len(P); prof = ((0, .96), (.006, 1.0), (.024, 1.02), (.036, 1.0), (.040, .93))
    for z, s in prof:
        for x, y in P: V.append((x * s, -.09 + (y + .09) * s, z)); U.append((x, y))
    for k in range(len(prof) - 1):
        for i in range(n): F.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    F.append(tuple(range(n))[::-1]); F.append(tuple(range((len(prof) - 1) * n, len(prof) * n))); sole = mesh('sole', V, F, U)
    parts = []; th = np.linspace(0, 2 * math.pi, 31); parts.append(tube(np.stack([.060 * np.cos(th), .02 + .060 * np.sin(th), np.full_like(th, .170)], 1), .015, 8, cap=False))
    for k in range(4): y, z = -.088 + k * .028, .148 + k * .009 - (0 if k else .006); parts.append(tube(bez([(-.046, y + .012, z - .022), (-.02, y, z + .004), (.02, y + .012, z + .006), (.046, y, z - .020)], 14), .0065, 6))
    for s in (-1, 1): parts.append(tube(bez([(0, -.012, .176), (s * .05, -.03, .19), (s * .085, -.05, .155), (s * .05, -.045, .15), (0, -.015, .172)], 24), .0060, 6)); parts.append(tube(bez([(0, -.012, .176), (s * .03, -.06, .165), (s * .055, -.10, .115), (s * .07, -.13, .085)], 16), .0055, 6))
    V, F, U = merge(parts); lace = mesh('lace', V, F, U); up.data.materials.clear(); up.data.materials.append(bpy.data.materials['shoe_red'])
    for ob, m in ((sole, 'shoe_sole'), (lace, 'shoe_lace')): ob.data.materials.clear(); ob.data.materials.append(bpy.data.materials[m])
    o = join([up, sole, lace], 'shoe')
    for p in o.data.polygons: p.use_smooth = p.area < .002
    return o
def surf(x, h):
    return front_y(x, h) - float(disp((x + BW / 2) / BP, h / BH))
def eye(x, h, r):
    pts = [(x + r * a * math.cos(t), h + r * a * math.sin(t)) for a in (0, .5, 1.05) for t in np.linspace(0, 2 * math.pi, 14)[:-1]]
    M = np.array([[1, p[0] - x, p[1] - h] for p in pts]); Y = np.array([surf(*p) for p in pts]); k, *_ = np.linalg.lstsq(M, Y, rcond=None); y = k[0] + min(0, (Y - M @ k).min()) * .75 - .003
    nr = Vector((-k[1], 1, -k[2])).normalized(); q = Vector((0, 1, 0)).rotation_difference(nr).to_matrix().to_4x4()
    th = np.linspace(0, math.pi / 2, 9); seg = 40
    def lathe(prof, name, m):
        V = []; F = []; U = []
        for a, b in prof:
            for k in range(seg): an = 2 * math.pi * k / seg; V.append((a * math.cos(an), -b, a * math.sin(an))); U.append((.5 + .5 * a / r * math.cos(an), .5 + .5 * a / r * math.sin(an)))
        for i in range(len(prof) - 1):
            for k in range(seg): F.append((i * seg + k, (i + 1) * seg + k, (i + 1) * seg + (k + 1) % seg, i * seg + (k + 1) % seg))
        F.append(tuple((len(prof) - 1) * seg + k for k in range(seg))); return mesh(name, V, F, U, [bpy.data.materials[m]])
    tag = 'L' if x > 0 else 'R'; base = lathe([(r * 1.04, -.01), (r * 1.04, .010), (r * 1.0, .016), (r * .97, .010), (.001, .009)], 'eye_' + tag, 'eye_white')
    dome = lathe([(r * math.cos(t) * .985, .010 + r * .30 * math.sin(t)) for t in th[:-1]] + [(.002, .010 + r * .30)], 'dome_' + tag, 'eye_dome'); rp = r * .52
    pup = lathe([(rp, .000), (rp, .009), (rp * .93, .012), (.001, .012)], 'pupil_' + tag, 'eye_black'); loc = Matrix.Translation((x, y, Z0 + h)) @ q
    for o in (base, dome): o.matrix_world = loc; apply_xf(o)
    pup.matrix_world = loc @ Matrix.Translation((0, -.0115, 0)); return base, dome, pup
def tongue(P=None, w=.085, L=1.0, n=40):
    """язык — кассовый чек"""
    if P is None: P = [(0, front_y(0, .5) + .10 - i / n * L, 0) for i in range(n + 1)]; P = np.array(P) + [0, 0, Z0 + .50]
    V = []; U = []; F = []; P = np.asarray(P)
    for i, p in enumerate(P):
        for k in range(5): s = k / 4 - .5; V.append((p[0] + s * w, p[1], p[2] + .012 * (4 * s * s))); U.append((k / 4, 1 - i / (len(P) - 1)))
    for i in range(len(P) - 1):
        for k in range(4): a = i * 5 + k; F.append((a, a + 1, a + 6, a + 5))
    return mesh('tongue', V, F, U, [bpy.data.materials['receipt']])

def materials():
    T = A + '/tex/'
    img_mat('bag', T + 'bag_c.webp', T + 'bag_n.webp', T + 'bag_r.webp')
    m = mat('mouth', lin('#5a0f0c'), .55); q = NT(m.node_tree); m.node_tree.links.new(q.ramp(q.noise(9), [(.3, lin('#1a0303')), (.7, lin('#7a1510'))]), bsdf(m).inputs[0])
    mat('tooth', lin('#e8d5ae'), .8); m = mat('rope', lin('#a9814e'), .85); q = NT(m.node_tree); m.node_tree.links.new(q.ramp(q.noise(14, 8, .7), [(.3, lin('#5d4124')), (.7, lin('#b98f58'))]), bsdf(m).inputs[0])
    m = mat('glove', lin('#e9e2d2'), .9); t = m.node_tree; q = NT(t); b = bsdf(m); ao = q.ao(.05); n = q.noise(16, 8, .65); g = q.math('MULTIPLY', q.math('SUBTRACT', 1.25, ao), q.math('ADD', n, .55), clamp=True)
    c = q.ramp(g, [(.18, lin('#e6dcc6')), (.42, lin('#b39a76')), (.75, lin('#4a3522'))]); st = q.ramp(q.noise(7, 5, .6, dist=1.2), [(.56, (1, 1, 1)), (.68, lin('#7a4030'))]); t.links.new(q.mix(.8, c, st, 'MULTIPLY'), b.inputs[0])
    wv = q.n('ShaderNodeTexWave', Scale=230.0); t.links.new(q.obj(), wv.inputs['Vector']); bp = q.n('ShaderNodeBump', Strength=.25, Distance=.002, Height=q.math('ADD', q.math('MULTIPLY', wv.outputs[1], .5), q.math('MULTIPLY', q.noise(45, 6, .6), 1.4))); t.links.new(bp.outputs[0], b.inputs['Normal'])
    for nm, c0, c1, r in (('shoe_red', '#a3201a', '#2b0a08', .38), ('shoe_sole', '#d8cbb0', '#4b3a28', .8), ('shoe_lace', '#d9cdb4', '#5a452e', .9)):
        m = mat(nm, lin(c0), r); t = m.node_tree; q = NT(t); b = bsdf(m); g = q.math('MULTIPLY', q.math('SUBTRACT', 1.3, q.ao(.06)), q.math('ADD', q.noise(12, 9, .7), .5), clamp=True); t.links.new(q.ramp(g, [(.25, lin(c0)), (.8, lin(c1))]), b.inputs[0]); sc = q.noise(34, 8, .75)
        t.links.new(q.ramp(sc, [(.4, (r, r, r)), (.62, (min(1, r + .4),) * 3)]), b.inputs['Roughness']); bp = q.n('ShaderNodeBump', Strength=.3, Distance=.003, Height=q.noise(60, 6, .7)); t.links.new(bp.outputs[0], b.inputs['Normal'])
    mat('eye_white', lin('#efeadd'), .28); mat('eye_black', (.004, .004, .004), .2); m = mat('eye_dome', (1, 1, 1), .04, Transmission_Weight=1.0, IOR=1.2); mat('receipt', lin('#efeadc'), .8)

def pose_static(kind):
    """статичная поза для превью и для печати стойки"""
    obs = [bag(), handle(1), handle(-1)]
    for x, h, r in EYES: obs += list(eye(x, h, r))
    g0 = glove(); s0 = shoe(); g0.data.materials.append(bpy.data.materials['glove'])
    def put(src, M, mirror=False):
        o = src.copy(); o.data = src.data.copy(); link(o); mm = Matrix.Scale(-1, 4, (1, 0, 0)) if mirror else Matrix(); o.matrix_world = M @ mm; apply_xf(o)
        if mirror: o.data.flip_normals()
        return o
    if kind == 'wave': arms = {'L': [SH['L'], (.72, -.08, 1.42), (.93, -.14, 1.52), (.90, -.16, 1.80), (.84, -.18, 2.05)], 'R': [SH['R'], (-.68, -.03, 1.42), (-.86, -.10, 1.18), (-.82, -.22, .98), (-.68, -.28, .93)]}; hd = {'L': ((0, 0, 1), (0, -1, 0)), 'R': ((.96, -.1, .12), (0, -1, 0))}
    else: arms = {'L': [SH['L'], (.72, -.05, 1.45), (.80, -.18, 1.05), (.76, -.42, .72), (.70, -.62, .62)], 'R': [SH['R'], (-.74, -.10, 1.66), (-.86, -.40, 1.72), (-.72, -.72, 1.62), (-.58, -.95, 1.56)]}; hd = {'L': ((-.05, -.45, -.9), (0, -.9, .45)), 'R': ((.35, -.9, .25), (0, -.25, -.95))}
    for s in 'LR':
        P = bez(arms[s], 60); obs.append(rope_path(P, RA, 'arm' + s)); d = Vector(hd[s][0]).normalized(); pn = Vector(hd[s][1]); pn = (pn - d * pn.dot(d)).normalized(); z = -d; y = -pn; x = y.cross(z); M = Matrix.Translation(Vector(P[-1])) @ Matrix((x, y, z)).transposed().to_4x4(); obs.append(put(g0, M, s == 'R'))
        sg = 1 if s == 'L' else -1; ft = Vector((sg * .25, -.02 if kind == 'wave' else sg * .12, .17)); P = bez([HIP[s], (sg * .27, -.03, .5), ft], 30); obs.append(rope_path(P, RL, 'leg' + s)); obs.append(put(s0, Matrix.Translation(ft - Vector((0, .02, .165))) @ Matrix.Rotation(sg * .22, 4, 'Z')))
    bpy.data.objects.remove(g0); bpy.data.objects.remove(s0); return obs
def baked(o, name, size, maps=('COLOR', 'NORMAL'), ao=.0):
    """развёртка + запекание процедурного материала в текстуры"""
    activate(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
    f = {}
    for k in maps:
        a = bake(o, k, size, 10 if k == 'COLOR' else 4); s = {'COLOR': 'c', 'NORMAL': 'n', 'ROUGH': 'r'}[k]; f[s] = A + '/tex/%s_%s.webp' % (name, s); save_img(l2s(a) if k == 'COLOR' else a, f[s], 88)
    o.data.materials.clear(); o.data.materials.append(img_mat(name, f.get('c'), f.get('n'), f.get('r')))
    for p in o.data.polygons: p.material_index = 0
    log('baked', name, tris(o)); return o
def rope_tex():
    h, w = 256, 128; f = fnoise(h, w, 1.1, 3, aniso=(1.0, .25)); g = fnoise(h, w, 1.8, 4); c = hexc('#a8814f') * (1 + .16 * f[..., None] + .10 * g[..., None]); c *= (1 - .35 * smooth(.9, 2, g))[..., None]
    save_img(c, A + '/tex/rope_c.webp', 88); save_img(normal_map(f * .0012, .002), A + '/tex/rope_n.webp', 85)
NA, NL, NT_ = 10, 6, 8
def rig():
    rope_tex(); T = A + '/tex/'; b = bag(); parts = []                        # (объект, функция весов)
    J = {}                                                              # кость -> (голова, родитель)
    J['root'] = (Vector((0, 0, 0)), None); J['bag0'] = (Vector((0, 0, Z0)), 'root'); J['bag1'] = (Vector((0, 0, Z0 + .45)), 'bag0'); J['bag2'] = (Vector((0, 0, Z0 + .92)), 'bag1')
    def wbag(p):
        h = p.z - Z0; a = float(smooth(.22, .62, h)); c = float(smooth(.68, 1.10, h)); return {'bag0': 1 - a, 'bag1': a * (1 - c), 'bag2': a * c}
    def add(o, w): parts.append(o); setw(o, w)
    def setw(o, w):
        gs = {}
        for v in o.data.vertices:
            d = w(v.co) if callable(w) else w; tot = sum(d.values())
            for k, x in d.items():
                if x > .001:
                    if k not in gs: gs[k] = o.vertex_groups.new(name=k)
                    gs[k].add([v.index], x / tot, 'REPLACE')
    setw(b, wbag)
    for s in (1, -1): add(handle(s), {'bag2': 1})
    for x, h, r in EYES:
        ba, dm, pu = eye(x, h, r); w = wbag(Vector((x, 0, Z0 + h))); add(ba, w); add(dm, w); t = 'L' if x > 0 else 'R'; J['pup' + t] = (pu.matrix_world.translation.copy(), 'bag2'); apply_xf(pu); add(pu, {'pup' + t: 1})
    def chain(nm, a, bb, N):
        L = (bb - a).length; d = (bb - a) / L
        for i in range(N + 1): J['%s%d' % (nm, i)] = (a + d * (L * i / N), 'root')
        def w(p): t = min(max((p - a).dot(d) / L * N, 0), N); i = min(int(t), N - 1); f = t - i; return {'%s%d' % (nm, i): 1 - f, '%s%d' % (nm, i + 1): f}
        return w
    g0 = glove(); g0.data.materials.clear(); g0.data.materials.append(bpy.data.materials['glove'])
    for p in g0.data.polygons: p.material_index = 0
    g0 = baked(g0, 'glove2', 1024); s0 = baked(shoe(), 'shoe', 1024, ('COLOR', 'NORMAL', 'ROUGH')); bpy.data.materials['glove2'].name = 'glove_b'
    for s in 'LR':
        sg = 1 if s == 'L' else -1; a = SH[s] + Vector((-.02 * sg, 0, 0)); e = SH[s] + Vector((sg * ARM, 0, 0)); w = chain('arm' + s, SH[s], e, NA); add(rope_line(a, e + Vector((sg * .01, 0, 0)), RA, 'arm' + s), w)
        hp = HIP[s]; ft = Vector((sg * .25, 0, .165)); w = chain('leg' + s, hp, ft, NL); add(rope_line(hp + Vector((0, 0, .02)), ft - Vector((0, 0, .02)), RL, 'leg' + s), w)
        g = g0.copy(); g.data = g0.data.copy(); link(g)
        if s == 'R': g.scale.x = -1; apply_xf(g); g.data.flip_normals()
        J['hand' + s] = (e.copy(), 'root'); fb = []
        for k, (fa, f1, f2) in enumerate(FIN):
            for t, q, par in (('a', fa, 'hand' + s), ('b', f1, 'f%s%da' % (s, k))): J['f%s%d%s' % (s, k, t)] = (e + Vector((q[0] * sg, q[1], q[2])), par)
            fb.append([Vector((q[0] * sg, q[1], q[2])) for q in (fa, f1, f2)])
        def wh(p):
            best = {'hand' + s: 1.0}; bd = 9
            for k, (pa, pb, pc) in enumerate(fb):
                for ia, (q0, q1) in enumerate(((pa, pb), (pb, pc))):
                    d = q1 - q0; t = max(0, min(1, (p - q0).dot(d) / d.length_squared)); ds = (p - (q0 + d * t)).length
                    if ds < bd and ds < .05:
                        bd = ds
                        if ia == 0: f = float(smooth(-.25, .45, (p - q0).dot(d) / d.length_squared)); h = float(smooth(.72, 1.15, (p - q0).dot(d) / d.length_squared)); best = {'hand' + s: 1 - f, 'f%s%da' % (s, k): f * (1 - h), 'f%s%db' % (s, k): f * h}
                        else: h = float(smooth(-.2, .25, (p - q0).dot(d) / d.length_squared)); best = {'f%s%da' % (s, k): 1 - h, 'f%s%db' % (s, k): h}
            return best
        setw(g, wh); g.location = e; apply_xf(g); parts.append(g)
        J['shoe' + s] = (ft.copy(), 'root'); sh = s0.copy(); sh.data = s0.data.copy(); link(sh); sh.location = ft - Vector((0, .02, .165)); apply_xf(sh); add(sh, {'shoe' + s: 1})
    bpy.data.objects.remove(g0); bpy.data.objects.remove(s0)
    t0 = Vector((0, front_y(0, .5) + .12, Z0 + .50)); t1 = t0 + Vector((0, -1.0, 0)); w = chain('tng', t0, t1, NT_); add(tongue(np.linspace(np.array(t0), np.array(t1), 33)), w)
    r = join(parts, 'shur_rest')
    arm = link(bpy.data.objects.new('shur', bpy.data.armatures.new('shur'))); activate(arm); bpy.ops.object.mode_set(mode='EDIT')
    for k, (h, par) in J.items():
        eb = arm.data.edit_bones.new(k); eb.head = h; eb.tail = h + Vector((0, 0, .08)); eb.roll = 0
        if par: eb.parent = arm.data.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in (b, r): o.parent = arm; m = o.modifiers.new('a', 'ARMATURE'); m.object = arm
    log('bones', len(J), 'tris', tris(b), tris(r)); export_glb(A + '/models/shurshik.glb', [arm, b, r]); save_blend('Шуршик.blend')
def standee():
    """чистая «печатная» версия для картонной стойки"""
    m = img_mat('bag_clean', OUT + '/bag_clean.png'); obs = pose_static('wave'); obs[0].data.materials[0] = m
    for nm in ('glove', 'shoe_red'):
        t = bpy.data.materials[nm].node_tree; b = bsdf(bpy.data.materials[nm]); [t.links.remove(l) for l in list(b.inputs[0].links)]; b.inputs[0].default_value = (*lin('#f4efe2' if nm == 'glove' else '#c22a20'), 1)
    for o in obs:
        if o.name.startswith('pupil'): o.location += Vector((0, 0, -.01))
    light('AREA', (-2, -4, 4), 170, (1, .97, .92), (0, 0, 1.3), 3); light('AREA', (3, -3, 2), 70, (1, 1, 1), (0, 0, 1.2), 3); world((.42, .42, .42), 1); camera((0, -6, 1.235), (0, 0, 1.235), ortho=2.60); render(OUT + '/standee_raw.png', (1024, 1280), 64, True, 0, 'Standard')
if __name__ == '__main__':
    what = sys.argv[-1]; reset(); materials()
    if what == 'rig': rig()
    if what == 'standee': standee()
    if what == 'preview':
        obs = pose_static('stalk'); b = obs[0]; b.data.shape_keys.key_blocks['open'].value = 1.0; pts = bez([(0, -.10, 1.33), (0, -.30, 1.27), (0, -.42, 1.12), (.03, -.40, .92), (.0, -.46, .78), (-.04, -.40, .70)], 40); obs.append(tongue(pts))
        for o in obs:
            if o.name.startswith('pupil'): o.location += Vector((.02 if 'L' in o.name else .03, 0, -.035))
        fl = mesh('fl', [(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0), (-6, 3, 0), (6, 3, 0), (6, 3, 6), (-6, 3, 6)], [(0, 1, 2, 3), (4, 5, 6, 7)], None, [mat('fl', (.05, .05, .055), .35)], None, False)
        light('SPOT', (.9, -4.2, 1.5), 420, (1, .93, .82), (0, 0, 1.3), .05, 50, .6); light('AREA', (-2.5, 1.5, 3), 60, (.35, .5, 1), (0, 0, 1.4), 1.2); light('AREA', (2.8, 1.2, 2.2), 35, (1, .25, .2), (0, 0, 1.2), 1); world((.01, .012, .02))
        log('tris', sum(tris(o) for o in obs[:]))
        camera((.55, -4.3, 1.25), (0, 0, 1.25), 46); render(OUT + '/sh1.png', (760, 900), 64); camera((-.25, -1.7, 1.45), (0, 0, 1.55), 32); render(OUT + '/sh2.png', (760, 700), 64)
