"""Абонент: тело свито из телефонных проводов, вместо лица — диск с десятью ртами и ухом посередине, грива из трубок, ступни — аппараты, когти — штекеры."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
AR = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
S = begin('abon'); rnd = np.random.default_rng(77); HC = A3((0, -.02, 2.235)); C_ = lambda h: L_(h) if isinstance(h, str) else h
TMx = lambda c: Matrix.Translation(Vector([float(q) for q in c]))
# ---------- скелет: руки длиннее человеческих
S.bone('hips', (0, 0, 1.28), (0, 0, 1.40)); S.bone('spine', (0, 0, 1.44), (0, 0, 1.62), 'hips'); S.bone('chest', (0, 0, 1.68), (0, 0, 1.88), 'spine'); S.bone('neck', (0, .015, 1.96), (0, 0, 2.06), 'chest'); S.bone('head', (0, .008, 2.08), (0, 0, 2.24), 'neck'); S.bone('dial', tuple(HC), tuple(HC + A3((0, -.1, 0))), 'head')
SH = lambda s: A3((s * .285, .005, 1.885)); EL = lambda s: A3((s * .390, .012, 1.470)); WR = lambda s: A3((s * .432, -.012, 1.060)); HP = lambda s: A3((s * .135, 0, 1.255)); KN = lambda s: A3((s * .150, -.008, .680)); AN = lambda s: A3((s * .152, .012, .122))
FG = []   # пальцы: (сторона, номер, корень, сустав, кончик)
for s, n in ((1, 'L'), (-1, 'R')):
    S.bone('clav' + n, (s * .07, 0, 1.90), (s * .24, 0, 1.90), 'chest'); S.bone('arm' + n, SH(s), EL(s), 'clav' + n); S.bone('fore' + n, EL(s), WR(s), 'arm' + n); S.bone('hand' + n, WR(s), WR(s) + A3((0, -.01, -.10)), 'fore' + n); S.bone('thigh' + n, HP(s), KN(s), 'hips'); S.bone('shin' + n, KN(s), AN(s), 'thigh' + n); S.bone('foot' + n, AN(s), AN(s) + A3((0, -.13, -.09)), 'shin' + n)
    for i, (y, L, sp) in enumerate(((-.052, .235, -.030), (-.018, .265, -.008), (.018, .255, .014), (.050, .215, .036), (-.050, .165, -.085))):
        w = WR(s); r = w + A3((s * (.004 if i < 4 else -.034), y, -.085 if i < 4 else -.045)); j = r + A3((s * (.018 if i < 4 else -.020), sp * .7, -L * .45)); t = r + A3((s * (-.012 if i < 4 else -.004), sp * 1.3 - .012, -L)); FG.append((s, n, i, r, j, t)); S.bone('f%d%s' % (i, n), r, j, 'hand' + n); S.bone('g%d%s' % (i, n), j, t, 'f%d%s' % (i, n))
COLS = ['#0e0f11', '#141618', '#101213', '#0b0c0d', '#2a0f0d', '#0f211a', '#3f3626', '#5a120f', '#13202e']
class CV(Vol):
    """объём, который помнит, какому проводу принадлежит точка"""
    def __init__(s, *a): super().__init__(*a); s.bd = np.full(s.n, 9, F4); s.lb = np.zeros(s.n, np.int16)
    def cord(s, pts, r, c, n=22, k=0):
        p = path(pts, r, n); sl = s._sl(p[1], p[2], .03)
        if not all(a.stop > a.start for a in sl): return s
        d = np.broadcast_to(p[0](*s._pt(sl)), s.d[sl].shape).astype(F4); s.d[sl] = smin(s.d[sl], d, k); m = d < s.bd[sl]; s.bd[sl] = np.where(m, d, s.bd[sl]); s.lb[sl] = np.where(m, c, s.lb[sl]); return s
    def at(s, P): i = np.clip(np.round((P - s.lo) / s.vox).astype(int), 0, np.array(s.n) - 1); return s.lb[i[:, 0], i[:, 1], i[:, 2]]
CL = np.stack([rgb(c) for c in COLS]).reshape(-1, 3).astype(F4)
blood = lambda P, sd: mixc(base(P, '#4a0706'), base(P, '#1a0303'), sst(-.6, 1, n3(*P.T, .05, sd, 2)))
def cordp(v, sd=3, bl=None):
    def f(P, N, a):
        x, y, z = P.T; k = v.at(P); c = CL[k] * (1 + .10 * n3(x, y, z, .05, sd, 2))[:, None]; br = np.isin(k, (6, 8)); c = np.where(br[:, None], c * (1 + .35 * np.sin(x * 900 + z * 700) * np.sin(y * 900 - z * 700))[:, None], c)
        d = sst(.25, 1.5, n3(x, y, z, .14, sd + 2, 3) + .8 * np.clip(N[:, 2], 0, 1)); c = mixc(c, base(P, '#57524a'), d * .20); g = sst(1.25, 1.6, n3(x, y, z, .022, sd + 4, 2)); c = mixc(c, base(P, '#8a5a3a'), g * .55)
        b = 0 if bl is None else np.clip(bl(P), 0, 1); c = mixc(c, blood(P, sd + 6), b * .95); return shade(c, np.maximum(a, .16), .95), np.where(br, .85, .36 + .30 * d) - .08 * b, 0
    return f
def wear(v):
    def f(x, y, z):
        k = v.at(np.stack([np.ravel(x), np.ravel(y), np.ravel(z)], 1)).reshape(np.shape(x)); h = n3(x, y, z, .006, 41, 2) * .0002; h = h + np.where(np.isin(k, (0, 2, 4, 7)), np.sin(z * 2 * math.pi / .0105) * .0013, 0) + np.where(np.isin(k, (6, 8)), np.sin((x + y) * 620 + z * 520) * np.sin((x + y) * 620 - z * 520) * .0007, 0); return h
    return f
# ==================================================================== торс: провода обтекают дыру в груди
PR = [(1.17, .120, .100), (1.24, .168, .128), (1.31, .160, .122), (1.42, .108, .092), (1.52, .125, .100), (1.66, .205, .142), (1.78, .232, .150), (1.88, .225, .128), (1.95, .125, .095), (2.02, .070, .068)]
pz = [q[0] for q in PR]; rx = lambda z: np.interp(z, pz, [q[1] for q in PR]); ry = lambda z: np.interp(z, pz, [q[2] for q in PR])
v = CV((-.40, -.27, 1.10), (.40, .30, 2.16), .0074); v.add(loft3([(0, 0, q[0], q[1] - .022, q[2] - .022, 2) for q in PR]))
for i in range(24):
    a0 = 2 * math.pi * i / 24; tw = rnd.uniform(.9, 2.3) * (1 if i % 5 else -1); r = rnd.uniform(.019, .031); pts = []
    for z in np.linspace(1.18, 1.965, 9):
        a = a0 + tw * (z - 1.55); X, Y = (rx(z) - .008) * math.sin(a), -(ry(z) - .008) * math.cos(a); h = 1 - ((z - 1.715) / .165) ** 2
        if Y < 0 and h > 0: X = math.copysign(max(abs(X), .118 * math.sqrt(h)), X if abs(X) > .004 else (1 if i % 2 else -1))
        pts.append((X, Y, z))
    v.cord(pts, [r, r, r * .9, r, r], int(rnd.integers(9)), 26)
for s in (1, -1):
    for i in range(6): y = -.055 + i * .024; v.cord([(s * .022, .010 + y * .5, 2.05), (s * .10, y * 1.2, 1.975 + .012 * (i % 2)), (s * .20, y * 1.35, 1.945 - .006 * i), (s * .285, y, 1.885)], [.018, .021, .024, .026], int(rnd.integers(9)), 14)
    v.add(ell(SH(s), (.070, .068, .072)), k=.02)
for i in range(7): t = rnd.uniform(-.045, .045); zc = 1.225 + i * .021; v.cord([((rx(zc) + .012) * math.sin(a), -(ry(zc) + .012) * math.cos(a), zc + t * math.sin(a + i)) for a in np.linspace(0, 2 * math.pi, 13)], .0165, int(rnd.integers(9)), 30)
for i in range(5): a = i * 1.257; v.cord([(.045 * math.sin(a + q * 5) * (1 - .1 * q), .022 - .045 * math.cos(a + q * 5), 1.93 + q * .21) for q in np.linspace(0, 1, 6)], .0215, int(rnd.integers(9)), 16)
for s in (1, -1):
    for i in range(4): g = rnd.uniform(-.02, .02); v.cord([(s * (.10 + .03 * i), .055 + .012 * i, 1.955), (s * (.25 + .028 * i), .130 + .02 * i, 1.965 - .035 * i + g), (s * (.285 + .022 * i), .150 + .012 * i, 1.78 - .03 * i), (s * (.215 + .01 * i), .120, 1.62 - .045 * i), (s * .125, .080, 1.50 - .02 * i)], [.0135, .0145, .0145, .0130], int(rnd.integers(9)), 26)
v.sub(ell((0, -.165, 1.715), (.098, .135, .128)), k=.010)
S.part('body', v, 13500, cordp(v, 3, lambda P: sst(.5, 1.1, n3(*P.T, .09, 15, 3, an=(.8, .8, 2.4)) + .9 * gauss(P, (0, -.13, 1.60), (.13, .10, .10)) - .15)), ['hips', 'spine', 'chest', ('neck', .03), ('head', .02), ('clavL', .03), ('clavR', .03)], .07, .85, wear(v))
# ==================================================================== руки и ноги: жгуты
def limb_(pts, R, n, r, tw, v, sd):
    """жгут из n проводов вокруг ломаной pts; R и r — радиусы жгута и провода по длине"""
    Q = np.array(bez(pts, 30)); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = L / L[-1]; T_ = np.gradient(Q, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; e1 = np.cross(T_, (0, 1, 0)); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(T_, e1); g = np.random.default_rng(sd)
    for i in range(n): a = 2 * math.pi * i / n + t * tw + .35 * np.sin(t * 7 + i * 2.1); rr = np.interp(t, np.linspace(0, 1, len(R)), R) * g.uniform(.82, 1.12); k = g.uniform(.85, 1.15); P_ = Q + e1 * (rr * np.cos(a))[:, None] + e2 * (rr * np.sin(a))[:, None]; v.cord(P_[::2], [q * k for q in r], int(g.integers(9)), 40)
for s, n in ((1, 'L'), (-1, 'R')):
    lo, hi = sorted((s * .19, s * .53)); v = CV((lo, -.13, 1.00), (hi, .14, 1.97), .0068); v.add(path([SH(s), EL(s), WR(s)], [.040, .030, .026], 16)); limb_([SH(s) + A3((-s * .02, 0, .015)), SH(s) * .5 + EL(s) * .5 + A3((s * .012, 0, 0)), EL(s), EL(s) * .5 + WR(s) * .5, WR(s)], [.040, .046, .036, .034, .024], 7, [.021, .024, .020, .019, .015], 6.5 * s, v, 100 + s)
    for i in range(3): z = 1.60 - i * .19; c = SH(s) + (WR(s) - SH(s)) * ((1.885 - z) / .825) + A3((s * .012, 0, 0)); v.cord([tuple(c + A3((.058 * math.cos(a), .058 * math.sin(a), .016 * math.sin(a * 2 + i)))) for a in np.linspace(0, 6.283, 11)], .0100, (7, 6, 4)[i], 20)
    S.part('arm' + n, v, 3300, cordp(v, 23 + s, lambda P: sst(.9, 1.5, n3(*P.T, .08, 31, 3, an=(.8, .8, 2.4)) + 1.3 * sst(1.36, 1.06, P[:, 2]))), ['arm' + n, 'fore' + n, ('clav' + n, .02)], .045, .85, wear(v))
    # кисть: узел и пальцы-шнуры
    w = WR(s); lo, hi = sorted((s * .33, s * .53)); v = CV((lo, -.17, .70), (hi, .16, 1.11), .0050); v.add(ell(w + A3((s * .002, -.002, -.045)), (.030, .058, .058)))
    for i in range(5): v.cord([tuple(w + A3((s * .030 * math.cos(a), .060 * math.sin(a), -.018 - i * .017 + .010 * math.sin(a * 2 + i)))) for a in np.linspace(0, 6.283, 11)], .0125, int(rnd.integers(9)), 20)
    for (s_, n_, i, r, j, t) in FG:
        if s_ == s: v.cord([tuple(r + A3((0, 0, .040))), tuple(r), tuple(j), tuple(j * .45 + t * .55 + A3((s * .008, 0, 0))), tuple(t)], [.0165, .0150, .0128, .0115, .0100], int(rnd.integers(9)), 20); v.add(sph(j, .0165), k=.006)
    ww = lambda P, s=s, n=n: {}
    S.part('hand' + n, v, 2300, cordp(v, 33 + s, lambda P: sst(-.2, .7, n3(*P.T, .05, 35, 3, an=(.8, .8, 2)) + 1.5 * sst(1.02, .80, P[:, 2]))), ['hand' + n] + [(b + str(i) + n, .010) for i in range(5) for b in 'fg'], .012, .95, wear(v))
    # нога
    lo, hi = sorted((s * .02, s * .27)); v = CV((lo, -.15, .08), (hi, .16, 1.34), .0074); v.add(path([HP(s), KN(s), AN(s)], [.052, .036, .030], 18)); limb_([HP(s) + A3((0, 0, .03)), HP(s) * .5 + KN(s) * .5 + A3((s * .010, -.012, 0)), KN(s), KN(s) * .5 + AN(s) * .5 + A3((0, .016, 0)), AN(s)], [.062, .066, .042, .046, .028], 8, [.026, .028, .022, .023, .017], 5.2 * s, v, 200 + s)
    [v.cord([tuple(KN(s) + A3((.066 * math.cos(a), .066 * math.sin(a), .02 * math.sin(a + i) + (i - 1) * .026))) for a in np.linspace(0, 6.283, 11)], .0125, int(rnd.integers(9)), 20) for i in range(3)]
    S.part('leg' + n, v, 3000, cordp(v, 43 + s, lambda P: sst(1.0, 1.5, n3(*P.T, .09, 37, 3, an=(.8, .8, 2.4)) + .7 * sst(.40, .10, P[:, 2]))), ['thigh' + n, 'shin' + n, ('hips', .02), ('foot' + n, .02)], .05, .8, wear(v))
# оборванные провода с пояса и спины
v = CV((-.30, -.26, .58), (.30, .34, 1.62), .0074)
for i in range(13): a = 2 * math.pi * (i + .5) / 13 + rnd.uniform(-.1, .1); L = rnd.uniform(.30, .62); X, Y = .155 * math.sin(a), -.118 * math.cos(a); v.cord([(X, Y, 1.33), (X * 1.32, Y * 1.36, 1.26), (X * 1.42 + rnd.uniform(-.02, .02), Y * 1.5, 1.26 - L * .5), (X * 1.36 + rnd.uniform(-.03, .03), Y * 1.45, 1.26 - L)], [.014, .0145, .0135, .012], int(rnd.integers(9)), 18)
for i in range(5): x = -.12 + i * .06; v.cord([(x, .115, 1.56), (x * 1.2, .205, 1.50), (x * 1.3, .235, 1.30), (x * 1.25 + rnd.uniform(-.03, .03), .215, 1.02 + rnd.uniform(-.1, .1))], [.015, .015, .014, .012], int(rnd.integers(9)), 18)
def cw(P): k = sst(1.24, .72, P[:, 2]) * .70 * (P[:, 1] < .19); q = sst(-.14, .14, P[:, 0]); return {'thighL': k * q, 'thighR': k * (1 - q)}
S.part('tail', v, 3000, cordp(v, 53, lambda P: sst(.8, 1.3, n3(*P.T, .07, 39, 3) + .8 * sst(1.0, .7, P[:, 2]))), ['hips', ('spine', .05)], .05, .7, wear(v), cw)
# ==================================================================== голова: кольцо ртов, ухо, диск
AG = [2 * math.pi * (i + .5) / 10 for i in range(10)]; MC = [HC + A3((.156 * math.sin(a), -.048, .156 * math.cos(a))) for a in AG]; OP = [.9, .35, 1.0, .6, .15, .8, .45, 1.0, .25, .7]
v = Vol(tuple(HC + A3((-.225, -.085, -.225))), tuple(HC + A3((.225, .035, .225))), .0036); v.add(cyl(HC + A3((0, -.012, 0)), .212, .060, (math.pi / 2, 0, 0), .010)); v.disp(lambda x, y, z: n3(x, y, z, .06, 61, 2) * .006)
for c, o, a in zip(MC, OP, AG):
    w, h = .0265, .0055 + .0165 * o; ro = .25 * math.sin(a * 3)
    lp = [tuple(c + A3((w * math.cos(u) * math.cos(ro) - h * math.sin(u) * math.sin(ro), -.004 - .004 * math.sin(u) ** 2, h * math.sin(u) * math.cos(ro) + w * math.cos(u) * math.sin(ro)))) for u in np.linspace(0, 6.283, 15)]
    v.add(ell(c, (.034, .010, .016 + h)), k=.014).sub(ell(c + A3((0, .012, 0)), (w * .88, .036, h * .92), (0, -ro, 0)), k=.003).add(path(lp, [.0062, .0078, .0074, .0062, .0070, .0088, .0070, .0062], 22), k=.0035)
def maw(P, N, a):
    x, y, z = P.T; c = base(P, '#a8806c') * (1 + .10 * n3(x, y, z, .03, 63, 3))[:, None]; c = mixc(c, base(P, '#5d4a48'), sst(.2, 1.4, n3(x, y, z, .05, 65, 3)) * .6); m = np.zeros(len(P), F4); b = np.zeros(len(P), F4); inn = np.zeros(len(P), F4)
    for q, o in zip(MC, OP): h = .0055 + .0165 * o; e = np.sqrt(((x - q[0]) / .0265) ** 2 + ((z - q[2]) / h) ** 2); m = np.maximum(m, np.exp(-((e - 1.02) / .30) ** 2)); inn = np.maximum(inn, sst(.95, .75, e) * (y > q[1] + .001)); b = np.maximum(b, np.exp(-((x - q[0] - .004 * np.sin(z * 300)) / .013) ** 2) * sst(.004, -.012, z - q[2]) * sst(-.055, -.02, z - q[2]))
    c = mixc(c, base(P, '#6e2623'), np.clip(m, 0, 1) * .85); c = mixc(c, base(P, '#170303'), inn); b = np.maximum(b, sst(.7, 1.1, n3(x, y, z, .035, 67, 3))); c = mixc(c, blood(P, 69), np.clip(b, 0, 1) * .93); return shade(c, a, .95, (1, .7, .65)), .34 + .2 * (1 - b) * (1 - m), 0
S.part('maw', v, 6500, maw, ['head'], .02, 1.7, lambda x, y, z: n3(x, y, z, .005, 71, 2) * .0004)
E0 = HC + A3((0, -.074, .004)); q = lambda x, z, y=0: tuple(E0 + A3((x * 1.06, y, z * 1.06)))
v = Vol(tuple(E0 + A3((-.085, -.055, -.115))), tuple(E0 + A3((.085, .040, .115))), .0024); v.add(ell(E0 + A3((-.004, .014, 0)), (.066, .020, .092))).add(ell(q(-.006, .004), (.046, .020, .072)), k=.012)
v.add(path([q(.024, -.004, -.006), q(.044, .028, -.014), q(.036, .066, -.020), q(.004, .084, -.022), q(-.032, .072, -.024), q(-.050, .036, -.024), q(-.047, -.006, -.022), q(-.032, -.040, -.018), q(-.010, -.066, -.012)], [.0095, .0115, .0125, .0125, .0125, .0120, .0110, .0100, .0100], 34), k=.007)
v.add(path([q(.012, .050, -.010), q(-.010, .046, -.014), q(-.024, .024, -.018), q(-.026, -.004, -.018), q(-.016, -.030, -.018), q(.002, -.042, -.014)], [.0070, .0085, .0095, .0095, .0090, .0085], 22), k=.007).add(path([q(-.012, .044, -.012), q(-.004, .062, -.010), q(.012, .068, -.008)], [.0075, .0065, .005], 10), k=.006)
v.add(ell(q(.027, -.018, -.014), (.0095, .0135, .0150), (0, 0, .4)), k=.008).add(ell(q(-.002, -.078, -.010), (.0260, .0130, .0220)), k=.012); v.sub(ell(q(.004, -.008, -.012), (.0190, .0200, .0260)), k=.008).sub(cap(q(.012, -.012, -.004), q(.020, -.010, .040), .0088, .0070), k=.004)
def earp(P, N, a):
    x, y, z = P.T; g = P - E0; c = base(P, '#c79a80') * (1 + .06 * n3(x, y, z, .02, 73, 3))[:, None]; rd = sst(.005, -.016, -g[:, 1] - .012); c = mixc(c, base(P, '#a8483c'), sst(.75, .25, a) * .75); vn = np.exp(-(n3(x, y, z, .030, 75, 2) / .07) ** 2); c = mixc(c, base(P, '#7a5a78'), vn * .22)
    hole = np.exp(-((g[:, 0] - .014) ** 2 + (g[:, 2] + .012) ** 2) / .0095 ** 2); c = mixc(c, base(P, '#140202'), np.clip(hole * 1.4, 0, 1)); b = np.exp(-((g[:, 0] - .010 - .010 * np.sin(z * 60)) / .0085) ** 2) * sst(-.006, -.020, g[:, 2]); b = np.maximum(b, sst(1.1, 1.4, n3(x, y, z, .020, 77, 2))); c = mixc(c, blood(P, 79), np.clip(b, 0, 1) * .93); return shade(c, np.maximum(a, .12), .95, (1, .72, .66)), .46 - .16 * b, 0
S.part('ear', v, 3600, earp, ['head'], .02, 2.0, lambda x, y, z: n3(x, y, z, .0045, 81, 2) * .00018)
D0 = HC + A3((0, -.082, 0)); v = Vol(tuple(D0 + A3((-.236, -.022, -.236))), tuple(D0 + A3((.236, .024, .236))), .0038); v.add(cyl(D0, .214, .0125, (math.pi / 2, 0, 0), .003)).add(tor(D0 + A3((0, .002, 0)), .214, .0095, (math.pi / 2, 0, 0)), k=.004).sub(cyl(D0, .094, .05, (math.pi / 2, 0, 0)), k=.003).add(tor(D0, .098, .0072, (math.pi / 2, 0, 0)), k=.003)
for a in AG: c = D0 + A3((.156 * math.sin(a), 0, .156 * math.cos(a))); v.sub(cyl(c, .0345, .05, (math.pi / 2, 0, 0)), k=.003).add(tor(c, .0375, .0048, (math.pi / 2, 0, 0)), k=.002)
a = AG[4]; v.sub(ell(D0 + A3((.219 * math.sin(a + .30), 0, .219 * math.cos(a + .30))), (.022, .05, .016)), k=.003)   # выкрошенный край
def dialp(P, N, a):
    x, y, z = P.T; g = P - D0; c = base(P, '#d3c6a2') * (1 + .06 * n3(x, y, z, .05, 83, 3))[:, None]; c = mixc(c, base(P, '#7a6440'), sst(.1, 1.5, n3(x, y, z, .07, 85, 3)) * .65); ck = np.exp(-(n3(x, y, z, .09, 87, 3) / .030) ** 2) * sst(.1, .7, n3(x, y, z, .12, 89, 2)); c = mixc(c, base(P, '#1a120c'), ck * .95); r = np.hypot(g[:, 0], g[:, 2])
    b = sst(.55, .95, n3(x, y, z, .055, 91, 3) + .35 * sst(.02, -.16, g[:, 2])); hs = np.zeros(len(P), F4)
    for q in AG: d = np.hypot(g[:, 0] - .156 * math.sin(q), g[:, 2] - .156 * math.cos(q)); hs = np.maximum(hs, sst(.046, .036, d))
    c = mixc(c, base(P, '#4a3a28'), hs * .5); b = np.maximum(b, hs * sst(-.2, .9, n3(x, y, z, .03, 93, 2)) * .9); c = mixc(c, blood(P, 95), np.clip(b, 0, 1) * .94); return shade(c, np.maximum(a, .3), .9), .30 + .2 * ck - .05 * b, 0
S.part('dial', v, 5200, dialp, ['dial'], .02, 1.4, lambda x, y, z: n3(x, y, z, .009, 97, 2) * .0002)
# ==================================================================== железо и пластмасса
BR, ST_, BK, IV = '#b08a3c', '#8f9498', '#101113', '#cbbf9c'
MH = TMx(HC) @ Rm(math.pi / 2); p = P(); lathe(p, [(.001, -.115), (.090, -.110), (.175, -.075), (.225, -.020), (.240, .030), (.240, .062), (.230, .074), (.219, .066), (.216, .020), (.001, .016)], C_(BK), 4, 46, MH); [box(p, tuple(HC + A3((s * .10, .105, .02))), (.05, .02, .16), C_('#1c1e21'), 4, .006) for s in (1, -1)]
for s in (1, -1): tub(p, bez([tuple(HC + A3((s * .045, .010, .232))), tuple(HC + A3((s * .060, -.004, .268))), tuple(HC + A3((s * .098, -.026, .290))), tuple(HC + A3((s * .128, -.056, .286)))], 12), .0100, C_('#c4c8ca'), 1, 9)
ex(p, 'ab_case', HC); p = P(); c = HC + A3((.150, -.100, -.176)); tub(p, bez([tuple(c + A3((.052, .035, -.045))), tuple(c + A3((.030, -.012, -.022))), tuple(c + A3((-.020, -.018, .022)))], 8), .0075, C_('#c4c8ca'), 1, 8); ex(p, 'ab_stop', c)
p = P()   # зубы
for c, o, a in zip(MC, OP, AG):
    h = .0055 + .0165 * o
    for up in (1, -1):
        for i in range(6 if up > 0 else 5): u = (i - (2.5 if up > 0 else 2)) * .0072; zz = h * .80 * math.sqrt(max(.05, 1 - (u / .0245) ** 2)); hh = (.0075 if up > 0 else .0062) * rnd.uniform(.8, 1.15); ellip(p, tuple(c + A3((u, .0035 + abs(u) * .25, up * (zz - hh * .45)))), (.0036, .0030, hh), C_(('#cfc3a0', '#b9a678', '#a08a58')[rnd.integers(3)]), (0, rnd.uniform(-.12, .12), 0), 7, 5, 4, 0)
ex(p, 'ab_teeth', HC)
def hset(p, M, col, d=C_('#17181a')):
    tub(p, [M @ Vector(q) for q in bez([(0, -.026, .078), (0, .004, .064), (0, .012, 0), (0, .004, -.064), (0, -.026, -.078)], 12)], .0135, col, 4, 8); [lathe(p, [(.001, -.018), (.022, -.018), (.030, .000), (.0295, .012), (.026, .015), (.001, .015)], col, 4, 16, M @ Matrix.Translation((0, -.026, s * .086)) @ Rm(math.pi / 2)) for s in (1, -1)]; [lathe(p, [(.001, .0165), (.021, .0155), (.023, .013)], d, 4, 14, M @ Matrix.Translation((0, -.026, s * .086)) @ Rm(math.pi / 2)) for s in (1, -1)]
HA = [math.radians(q) for q in (28, 66, 104, 140, -28, -66, -104, -140)]
for i, a in enumerate(HA):
    h0 = HC + A3((.232 * math.sin(a), .018, .232 * math.cos(a))); M = TMx(h0) @ Rm(0, a, 0); p = P(); tub(p, [M @ Vector((.012 * math.cos(u * 9), .012 * math.sin(u * 9), u * .055 / 4.2)) for u in np.arange(0, 4.2, .16)], .0040, C_('#1a1b1d'), 7, 5); hset(p, M @ Matrix.Translation((0, .0, .160)) @ Matrix.Rotation(rnd.uniform(-.25, .25), 4, 'Z'), np.array(C_(IV)) * rnd.uniform(.62, 1.05) if i not in (2, 7) else np.array(C_('#1c1c1f')))
    e = M @ Vector((0, .0, .272)); g = rnd.uniform(.10, .20); c0 = [e + Vector((0, .006 * t, -g * t * t * .9)) + Vector((math.sin(a) * .06 * math.sin(t * 2.4), .03 * t, 0)) for t in np.linspace(0, 1, 92)]; tub(p, [c + Vector((.0088 * math.cos(k * .72), .0088 * math.sin(k * .72), 0)) for k, c in enumerate(c0)], .0034, C_('#1d1e20'), 7, 4)
    ex(p, 'ab_h%d' % i, h0)
# грудь: релейный блок за медными рёбрами, лампы, звонок
G0 = A3((0, -.075, 1.715)); p = P(); box(p, (0, -.030, 1.715), (.165, .030, .215), C_('#23272a'), 3, .004)
for i in range(3):
    for j in range(4): c = (-.052 + i * .052, -.066, 1.640 + j * .048); box(p, c, (.044, .044, .036), C_(('#6d6650', '#565e58', '#7a6f50')[(i + j) % 3]), 3, .003); lathe(p, [(.001, .030), (.012, .030), (.0135, .026), (.0135, -.002)], C_('#a8623a'), 3, 12, TMx((c[0], c[1] - .012, c[2])) @ Rm(math.pi / 2)); [box(p, (c[0] + dx, c[1] - .030, c[2] + .012), (.004, .026, .004), C_(BR), 1, .0005) for dx in (-.014, .014)]
for i in range(5): z = 1.622 + i * .047; k = .100 * math.sqrt(max(.1, 1 - ((z - 1.715) / .16) ** 2)); tub(p, bez([(-k - .012, -.095, z - .004), (-k * .62, -.158, z + .004), (0, -.182, z + .008), (k * .62, -.158, z + .004), (k + .012, -.095, z - .004)], 16), .0068, C_('#a8623a'), 1, 7)
tub(p, bez([(0, -.186, 1.620), (0, -.193, 1.71), (0, -.184, 1.815)], 8), .0085, C_('#a8623a'), 1, 8); [tub(p, bez([(rnd.uniform(-.07, .07), -.09, 1.83), (rnd.uniform(-.09, .09), -.13, 1.74), (rnd.uniform(-.07, .07), -.10, 1.62)], 10), .0036, C_(c), 7, 5) for c in ('#a02020', '#c0a030', '#2a4a8a', '#8a2020', '#2a6a3a')]; ex(p, 'ab_core', G0)
for g in range(3):
    p = P()
    for i in range(12):
        if (i * 7 + i // 3) % 3 == g: ellip(p, (-.052 + (i % 3) * .052 + .013, -.092, 1.640 + (i // 3) * .048 - .010), (.0055, .006, .0055), (1, .45, .12), None, 8, 6, 0, 0)
    ex(p, 'ab_la%d' % g, G0)
p = P(); [lathe(p, [(.001, .020), (.006, .020), (.030, .016), (.043, .004), (.046, -.012), (.043, -.012), (.038, .000), (.001, .010)][::1], C_(BR), 1, 26, TMx((s * .054, -.166, 1.545)) @ Rm(math.pi / 2)) for s in (1, -1)]; [lathe(p, [(.001, .030), (.007, .028), (.008, .018), (.001, .018)], C_('#6a6d70'), 3, 10, TMx((s * .054, -.166, 1.545)) @ Rm(math.pi / 2)) for s in (1, -1)]; ex(p, 'ab_bell', (0, -.166, 1.545)); p = P(); tub(p, [(0, -.176, 1.625), (0, -.180, 1.552)], .0030, C_(ST_), 1, 6, 2); ellip(p, (0, -.180, 1.545), (.0095, .0095, .0095), C_(BR), None, 12, 8, 1, 0); box(p, (0, -.170, 1.628), (.022, .018, .016), C_('#2a2d30'), 3, .002); ex(p, 'ab_ham', (0, -.176, 1.625))
# ступни — телефонные аппараты
for s, n, col in ((1, 'L', '#121315'), (-1, 'R', '#4a1412')):
    p = P(); M = TMx((s * .154, -.030, 0)) @ Rm(0, 0, s * .12); box(p, (0, 0, .038), (.215, .275, .076), C_(col), 4, .022, M); box(p, (0, .030, .100), (.178, .175, .075), C_(col), 4, .026, M); box(p, (0, .036, .142), (.13, .11, .030), C_(col), 4, .012, M); D = M @ Matrix.Translation((0, -.082, .090)) @ Rm(.72); lathe(p, [(.074, -.012), (.074, .006), (.066, .010), (.001, .010)], C_('#c9bd98'), 4, 30, D); [lathe(p, [(.001, .0125), (.0105, .0118), (.0115, .010)], C_('#0c0c0d'), 4, 9, D @ Matrix.Translation((.048 * math.cos(a), .048 * math.sin(a), 0))) for a in np.arange(.5, 6.0, .56)]; lathe(p, [(.001, .015), (.020, .015), (.022, .010)], C_(col), 4, 16, D); [tub(p, [M @ Vector((k * .075, .060, .125)), M @ Vector((k * .078, .056, .168)), M @ Vector((k * .100, .050, .178))], .0075, C_('#b9bdc0'), 1, 7, 8) for k in (1, -1)]; [box(p, (k * .085, j * .105, .004), (.03, .03, .012), C_('#1a1a1a'), 7, .003, M) for k in (1, -1) for j in (1, -1)]; ex(p, 'ab_ft' + n, AN(s))
# штекеры
for (s, n, i, r, j, t) in FG:
    d = t - j; d = d / np.linalg.norm(d); M = TMx(t - d * .006) @ Vector([float(k) for k in d]).to_track_quat('Z', 'Y').to_matrix().to_4x4(); p = P(); lathe(p, [(.001, -.004), (.0125, -.004), (.0135, .004), (.0135, .040), (.0105, .046), (.001, .046)], C_(('#1a1a1c', '#7a1a16', '#1a1a1c', '#2a3a5a', '#7a1a16')[i]), 4, 14, M); lathe(p, [(.0062, .045), (.0062, .066), (.0050, .0668), (.0050, .0690), (.0062, .070), (.0062, .080), (.0044, .083), (.0044, .085), (.0068, .090), (.0052, .099), (.001, .106)], C_('#c9a24a'), 1, 12, M); ellip(p, tuple(t + d * .070), (.0078, .0078, .020), C_('#4a0706'), None, 8, 6, 4, .1) if i % 2 else None; ex(p, 'ab_p%d%s' % (i, n), t)
o = fin(S, 2048)
if 'pic' in AR:
    A = {'ab_case': 'head', 'ab_stop': 'head', 'ab_teeth': 'head', 'ab_core': 'chest', 'ab_la0': 'chest', 'ab_la1': 'chest', 'ab_la2': 'chest', 'ab_bell': 'chest', 'ab_ham': 'chest', 'ab_ftL': 'footL', 'ab_ftR': 'footR'}; A.update({'ab_h%d' % i: 'head' for i in range(8)}); A.update({'ab_p%d%s' % (i, n): 'g%d%s' % (i, n) for i in range(5) for n in 'LR'}); att(S, A)
    pose(S, {'armL': (-.5, 0, .25), 'foreL': (-.7, 0, 0), 'armR': (-.15, 0, -.22), 'foreR': (-.35, 0, 0), 'thighL': (-.25, 0, 0), 'shinL': (.3, 0, 0), 'thighR': (.12, 0, 0), 'dial': (0, .5, 0), 'chest': (.10, 0, 0), 'neck': (.08, 0, 0), 'head': (-.12, .10, .06)})
    b = bsdf(chars.EG[0]); b.inputs['Emission Strength'].default_value = 6; b.inputs['Emission Color'].default_value = (1, .42, .12, 1)
    shots('abon', [((.9, -4.6, 1.5), (0, 0, 1.36), 50), ((.5, -1.5, 1.62), (0, 0, 1.68), 58), ((-2.8, 3.4, 1.9), (0, 0, 1.40), 48)], (640, 800), 40, e=150, rim=110, exposure=1.0)
