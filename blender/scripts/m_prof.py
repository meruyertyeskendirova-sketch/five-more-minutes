"""Профилактика: тело из перепутанной магнитной ленты, вместо головы переносной телевизор с усами-антеннами, вместо зубов осколки кинескопа."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('prof'); rg = np.random.default_rng(31)
HX = 2.16; O = Vector((0, -.05, HX))   # центр корпуса-головы
S.bone('root', (0, 0, 0)); S.bone('hips', (0, .02, 1.24), (0, .02, 1.40), 'root'); S.bone('spine', (0, .03, 1.42), (0, .03, 1.60), 'hips'); S.bone('chest', (0, .02, 1.64), (0, .01, 1.88), 'spine'); S.bone('neck', (0, .01, 1.93), (0, -.02, 2.02), 'chest'); S.bone('head', (0, -.03, 2.05), (0, -.05, 2.30), 'neck'); S.bone('jaw', (0, .10, 2.060), (0, -.18, 2.02), 'head')
for s, n in ((1, 'L'), (-1, 'R')):
    S.bone('arm' + n, (s * .165, .015, 1.865), (s * .285, .045, 1.300), 'chest'); S.bone('fore' + n, (s * .285, .045, 1.300), (s * .345, -.030, .740), 'arm' + n); S.bone('hand' + n, (s * .345, -.030, .740), (s * .352, -.045, .56), 'fore' + n)
    S.bone('thigh' + n, (s * .095, .015, 1.215), (s * .125, -.020, .640), 'hips'); S.bone('shin' + n, (s * .125, -.020, .640), (s * .135, .030, .085), 'thigh' + n); S.bone('foot' + n, (s * .135, .030, .085), (s * .140, -.12, .02), 'shin' + n)
# ---- жгуты ленты: пряди вокруг стержня
def strands(v, pts, R, r, n, tw, seed, k=.004, m=26, wob=.25):
    """n прядей, закрученных вокруг ломаной pts; R — радиус пучка вдоль пути"""
    q = np.random.default_rng(seed); P_ = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; L /= L[-1]; t = np.linspace(0, 1, m); C_ = np.stack([np.interp(t, L, P_[:, i]) for i in range(3)], 1)
    for _ in range(3): C_[1:-1] = (C_[:-2] + C_[1:-1] * 2 + C_[2:]) / 4
    T_ = np.gradient(C_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; A_ = np.cross(T_, (0, 1, .02)); A_ /= np.linalg.norm(A_, axis=1)[:, None]; B_ = np.cross(T_, A_); RR = np.interp(t, np.linspace(0, 1, len(R)), R)
    for i in range(n):
        a = 2 * np.pi * i / n + tw * t * 2 * np.pi + q.uniform(-.4, .4) + wob * np.sin(t * q.uniform(6, 14) + q.uniform(0, 6)); rr = RR * (1 + .22 * np.sin(t * q.uniform(8, 18) + q.uniform(0, 6))); c = C_ + A_ * (np.cos(a) * rr)[:, None] + B_ * (np.sin(a) * rr)[:, None]
        v.add(path([A3(tuple(p)) for p in c], [r * q.uniform(.8, 1.15)] * 3, m), k=k)
def tape_(P, N, a):
    x, y, z = P.T; c = base(P, '#3a2114') * (1 + .16 * n3(x, y, z, .013, 3, 2, an=(1, 1, .25)))[:, None]; e = sst(.55, 1.2, n3(x, y, z, .006, 5, 2, an=(1, 1, .18))); c = mixc(c, base(P, '#6a4630'), e * .55); d = sst(.4, 1.4, n3(x, y, z, .10, 7, 3)); c = mixc(c, base(P, '#120a07'), d * .7); return shade(c, np.maximum(a, .22), .95), .20 + .16 * e + .22 * d, 0
bump = lambda x, y, z: n3(x, y, z, .0045, 9, 2, an=(1, 1, .22)) * .00055
v = Vol((-.30, -.24, 1.10), (.30, .26, 2.06), .0056)
v.add(loft3([(0, .02, 1.20, .070, .055, 2), (0, .03, 1.42, .045, .042, 2), (0, .03, 1.60, .075, .060, 2), (0, .015, 1.78, .120, .080, 2), (0, .012, 1.90, .085, .060, 2), (0, .0, 1.98, .045, .045, 2)]))
strands(v, [(0, .02, 1.16), (0, .03, 1.42), (0, .03, 1.62), (0, .015, 1.80), (0, .01, 1.93), (0, -.02, 2.05)], [.085, .062, .105, .148, .10, .055], .0165, 11, 1.4, 1, m=30); strands(v, [(0, .02, 1.18), (0, .03, 1.42), (0, .02, 1.66), (0, .01, 1.86)], [.10, .070, .13, .15], .012, 8, -1.8, 2, m=30)
v.add(mir(lambda s: cap((s * .06, .012, 1.875), (s * .165, .015, 1.865), .050, .046))); strands(v, [(-.19, .015, 1.86), (0, .01, 1.90), (.19, .015, 1.86)], [.05, .05, .05], .014, 6, 2.0, 3)
v.sub(ell((0, -.125, 1.735), (.155, .070, .105)), k=.012)   # грудная клетка раскрыта: там катушки
S.part('torso', v, 8000, tape_, ['hips', 'spine', 'chest', ('neck', .03)], .05, .85, bump)
for s, n, sd in ((1, 'L', 11), (-1, 'R', 17)):
    lo, hi_ = sorted((s * .06, s * .46)); v = Vol((lo, -.16, .52), (hi_, .16, 1.96), .0052); A_ = [(s * .165, .015, 1.875), (s * .230, .035, 1.58), (s * .285, .045, 1.300), (s * .320, .010, 1.02), (s * .345, -.030, .740), (s * .350, -.040, .66)]
    v.add(path([A3(p) for p in A_], [.034, .024, .028, .021, .018, .018], 24)); strands(v, A_, [.044, .030, .036, .026, .022, .024], .0125, 6, 3.2 * s, sd, m=40); S.part('arm' + n, v, 3600, tape_, ['arm' + n, 'fore' + n, ('hand' + n, .02), ('chest', .03)], .05, .85, bump)
    v = Vol((min(s * .20, s * .52), -.26, .16), (max(s * .20, s * .52), .12, .76), .0034); g = lambda x, y, z: A3((s * (.350 + x), -.040 + y, .640 + z)); v.add(ell(g(0, 0, -.02), (.044, .026, .062)))
    for j, (x, l, sp) in enumerate(((-.036, .235, -.050), (-.012, .285, -.018), (.013, .275, .018), (.037, .225, .052))): v.add(path([g(x * .7, 0, -.05), g(x, -.020, -.09), g(x + sp * .5, -.030, -.09 - l * .45), g(x + sp, -.058, -.09 - l * .78), g(x + sp * 1.05, -.100, -.09 - l)], [.0135, .0120, .0110, .0085, .0030], 16, lambda t, a, b, c: .0016 * np.sin(t * 60)), k=.007)
    v.add(path([g(-.036, -.004, -.005), g(-.080, -.026, -.045), g(-.104, -.052, -.105), g(-.108, -.080, -.160)], [.0150, .0130, .0095, .0030], 12), k=.010); S.part('hand' + n, v, 3200, tape_, ['hand' + n, ('fore' + n, .02)], .014, 1.1, bump)
    lo, hi_ = sorted((s * .0, s * .24)); v = Vol((lo - .02, -.14, .05), (hi_ + .02, .14, 1.28), .0052); B_ = [(s * .085, .015, 1.235), (s * .110, .000, .93), (s * .125, -.020, .640), (s * .132, .005, .36), (s * .135, .030, .085)]
    v.add(path([A3(p) for p in B_], [.046, .032, .034, .023, .020], 24)); strands(v, B_, [.058, .042, .044, .030, .024], .0135, 6, -2.8 * s, sd + 3, m=40); S.part('leg' + n, v, 3600, tape_, ['thigh' + n, 'shin' + n, ('hips', .04), ('foot' + n, .02)], .05, .85, bump)
    v = Vol((min(s * .02, s * .26), -.28, -.01), (max(s * .02, s * .26), .12, .16), .0036); v.add(ell((s * .135, .010, .060), (.036, .050, .042)))
    for j, (x, l) in enumerate(((-.030, .15), (0, .19), (.030, .15))): v.add(path([A3((s * (.136 + x * .5), .0, .055)), A3((s * (.137 + x), -.06, .050)), A3((s * (.138 + x * 1.7), -.06 - l * .55, .040)), A3((s * (.138 + x * 2.0), -.06 - l, .006))], [.021, .016, .012, .004], 12), k=.010)
    S.part('foot' + n, v, 1500, tape_, ['foot' + n, ('shin' + n, .02)], .016, 1.0, bump)
# ---- корпус-голова: пластик под дерево, в трещинах
CR, WD, SV, DK2 = L_('#e2dccb'), L_('#5a3018'), L_('#a9adb0'), L_('#16171a'); TB = lambda p, c, s_, col, m, b, M=None: box(p, c, s_, col, m, b, M or Matrix())
W_, D_, YF = .50, .36, -.235   # ширина, глубина, передняя плоскость
def at_(x, y, z): return (x, O.y + y, O.z + z)
p = P(); y0 = .0
TB(p, at_(0, .03, .215), (W_, D_, .030), WD, 4, .010); [TB(p, at_(s * (W_ / 2 - .012), .03, .070), (.024, D_, .30), WD, 4, .008) for s in (-1, 1)]; TB(p, at_(0, .195, .070), (W_ * .92, .03, .28), DK2, 4, .010); TB(p, at_(0, .27, .060), (W_ * .62, .14, .20), DK2, 4, .030)
FY = -.145; TB(p, at_(0, FY, .196), (W_ - .03, .035, .040), CR, 4, .010); [TB(p, at_(s * .222, FY, .070), (.034, .035, .29), CR, 4, .010) for s in (-1, 1)]; TB(p, at_(0, FY, -.052), (W_ - .03, .035, .036), CR, 4, .010); TB(p, at_(0, .02, -.066), (W_ - .02, D_ - .04, .020), DK2, 4, .004)   # рамка экрана и дно верхней половины
[TB(p, at_(-.20 + i * .021, .216, .10), (.010, .006, .16), DK2 * .4, 4, .001) for i in range(20)]; lathe(p, [(.001, .046), (.030, .044), (.036, .010), (.040, 0)], SV, 1, 20, Matrix.Translation(Vector(at_(.0, .02, .230)))); [lathe(p, [(.001, .024), (.017, .022), (.020, .004), (.022, 0)], SV, 1, 16, Matrix.Translation(Vector(at_(.222, FY - .017, .150 - i * .055))) @ Rm(math.pi / 2)) for i in range(3)]
for s, L_a, k in ((1, .46, 1), (-1, .38, -1)): a0 = Vector(at_(s * .012, .02, .262)); a1 = a0 + Vector((s * .20, .05, .22)); a2 = a1 + (Vector((s * .16, .02, .15)) if s > 0 else Vector((s * .12, -.04, -.02))); tub(p, [tuple(a0), tuple(a1)], .0058, SV, 1, 8, 2); tub(p, [tuple(a1), tuple(a2)], .0040, SV, 1, 8, 2); tub(p, [tuple(a2), tuple(a2 + (a2 - a1).normalized() * .012)], .0085, SV, 1, 8, 2)
ex(p, 'pr_case', at_(0, 0, 0))
# осколки кинескопа: верхний ряд на корпусе, нижний на челюсти
def shard(p, x, y, z, w, h, up, sd):
    q = np.random.default_rng(sd); s = 1 if up else -1; b = .010; V = [(x - w / 2, y - b, z), (x + w / 2, y - b, z), (x + w / 2, y + b, z), (x - w / 2, y + b, z), (x + q.uniform(-.25, .25) * w, y - .004 + q.uniform(-.004, .004), z - s * h)]; p.add([Vector(a) for a in V], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)] if up else [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4), (0, 1, 2, 3)], [(0, 0)] * 5, L_(('#cfe0dc', '#a9c4c0', '#e6efe9')[sd % 3]), 4)
p = P(); [shard(p, x, O.y + FY + .010 + .03 * abs(x) / .2, O.z - .068, rg.uniform(.026, .040), rg.uniform(.035, .085) * (1.15 - abs(x) * 2), True, i) for i, x in enumerate(np.linspace(-.205, .205, 13))]; ex(p, 'pr_tu', at_(0, 0, 0))
p = P(); JZ = -.150; TB(p, at_(0, .03, JZ), (W_, D_, .030), WD, 4, .010); [TB(p, at_(s * (W_ / 2 - .012), .03, JZ + .040), (.024, D_, .060), WD, 4, .008) for s in (-1, 1)]; TB(p, at_(0, FY, JZ + .036), (W_ - .03, .035, .052), CR, 4, .010); [TB(p, at_(x, FY - .018, JZ + .036), (.007, .004, .032), DK2, 4, .001) for x in np.linspace(-.19, .06, 20)]; TB(p, at_(.155, FY - .019, JZ + .036), (.085, .005, .020), L_('#8a1c14'), 4, .002)
[shard(p, x, O.y + FY + .012 + .03 * abs(x) / .2, O.z + JZ + .058, rg.uniform(.026, .040), rg.uniform(.030, .070) * (1.15 - abs(x) * 2), False, 40 + i) for i, x in enumerate(np.linspace(-.195, .195, 12))]; ex(p, 'pr_jaw', (0, .10, 2.060))
# язык и космы: ленты настоящими полосками
def ribbon(p, pts, w, col, m=4, n=28, tw=0.0, ph=0.0, side=(1, 0, 0)):
    P_ = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; L /= L[-1]; t = np.linspace(0, 1, n); c = np.stack([np.interp(t, L, P_[:, i]) for i in range(3)], 1)
    for _ in range(4): c[1:-1] = (c[:-2] + c[1:-1] * 2 + c[2:]) / 4
    T_ = np.gradient(c, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None] + 1e-9; s0 = np.array(side, float); V = []; F = []
    for i in range(n):
        a = s0 - T_[i] * s0.dot(T_[i]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(T_[i], a); q = ph + tw * t[i] * 6.283; d = a * math.cos(q) + b * math.sin(q); k = w / 2; V += [Vector(c[i] - d * k), Vector(c[i] + d * k)]
    m_ = len(V); nn = [Vector((V[2 * i + 1] - V[2 * i]).cross(Vector(T_[i]))).normalized() * .0009 for i in range(n)]; V += [V[i] + nn[i // 2] for i in range(m_)]
    for i in range(n - 1): a, b, c_, d = 2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2; F += [(a, b, c_, d), (d + m_, c_ + m_, b + m_, a + m_)]
    p.add(V, F, [(0, 0)] * len(V), col, m)
BR = ['#4a2a1a', '#3a2014', '#5c3a26', '#2a1710']; p = P(); [ribbon(p, [at_(x, .06, -.115), at_(x * 1.1, -.10, -.108 + .01 * i), at_(x * 1.5, -.19, -.125), at_(x * 2 + .02 * (i - 1), -.215, -.25 - .05 * i), at_(x * 2.4 + .03 * (i - 1), -.20, -.36 - .06 * i)], .020, L_(BR[i % 4]), 4, 26, .3 * (i - 1)) for i, x in enumerate((-.05, 0, .05))]; ex(p, 'pr_tongue', (0, .10, 2.060))
p = P()
for i in range(26):
    a = rg.uniform(0, 6.283); r = rg.uniform(.10, .15); z0 = rg.uniform(1.50, 1.93); l = rg.uniform(.18, .55); x, y = r * math.cos(a), .015 + r * .7 * math.sin(a); o = rg.uniform(.05, .15); ribbon(p, [(x * .8, y * .8, z0), (x * (1.3 + o * 2), y * (1.3 + o * 2), z0 + .03), (x * (1.7 + o * 3), y * (1.7 + o * 3), z0 - l * .5), (x * (1.3 + o * 2), y * (1.3 + o * 2), z0 - l), (x * .9, y * .9, z0 - l * rg.uniform(.6, .9))][:5 if i % 3 else 4], rg.uniform(.010, .017), L_(BR[i % 4]), 4, 26, rg.uniform(-1, 1), rg.uniform(0, 6), (math.sin(a), -math.cos(a), 0))
ex(p, 'pr_rib', (0, .02, 1.64))
for s, n in ((1, 'L'), (-1, 'R')):
    p = P()
    for i in range(9): z0 = rg.uniform(.92, 1.24); a = rg.uniform(0, 6.283); r = .03; l = rg.uniform(.14, .42); cx, cy = s * (.285 + (1.3 - z0) * .11), .045 - (1.3 - z0) * .13; ribbon(p, [(cx + r * math.cos(a), cy + r * math.sin(a), z0), (cx + (r + .06) * math.cos(a), cy + (r + .06) * math.sin(a), z0 - .02), (cx + (r + .07) * math.cos(a), cy + (r + .07) * math.sin(a), z0 - l * .6), (cx + (r + .02) * math.cos(a + .6), cy + (r + .02) * math.sin(a + .6), z0 - l)], .012, L_(BR[i % 4]), 4, 20, rg.uniform(-.8, .8), 0, (math.sin(a), -math.cos(a), 0))
    ex(p, 'pr_rb' + n, (s * .285, .045, 1.300))
# ---- катушки в груди
for s, n in ((1, 'L'), (-1, 'R')):
    c = Vector((s * .068, -.128, 1.735)); M = Matrix.Translation(c) @ Rm(math.pi / 2); p = P(); lathe(p, [(.012, -.012), (.020, -.012), (.020, .012), (.012, .012), (.012, -.012)], L_('#e6e2d6'), 4, 20, M); lathe(p, [(.0205, -.010), (.046 if s > 0 else .058, -.010), (.046 if s > 0 else .058, .010), (.0205, .010)], L_('#24130c'), 4, 34, M)
    for k in (-1, 1):
        for j in range(3): a = j * 2.094; tub(p, [tuple(M @ Vector((.016 * math.cos(a), .016 * math.sin(a), k * .012))), tuple(M @ Vector((.062 * math.cos(a), .062 * math.sin(a), k * .012)))], .0052, L_('#e6e2d6'), 4, 6, 2)
        lathe(p, [(.058, k * .012 - .002), (.0645, k * .012 - .002), (.0645, k * .012 + .002), (.058, k * .012 + .002), (.058, k * .012 - .002)], L_('#e6e2d6'), 4, 36, M)
    ex(p, 'pr_reel' + n, tuple(c))
p = P(); [ribbon(p, [(s * .13, -.128 + .0, 1.735), (s * .10, -.128, 1.69), (0, -.150, 1.672), (-s * .04, -.128, 1.69)], .012, L_('#4a2a1a'), 4, 18, 0, 0, (0, 1, 0)) for s in (1,)]; ex(p, 'pr_path', (0, -.128, 1.70))
fin(S)
if 'pic' in sys.argv:
    p = P(); TB(p, at_(0, -.128, .070), (.41, .012, .22), (1, 1, 1), 5, .002); ex(p, 'scr', at_(0, 0, 0)); chars.OB[-1].data.materials.clear(); chars.OB[-1].data.materials.append(chars.EG[5]); [setattr(f, 'material_index', 0) for f in chars.OB[-1].data.polygons]
    att(S, dict(pr_case='head', pr_tu='head', scr='head', pr_jaw='jaw', pr_tongue='jaw', pr_rib='chest', pr_rbL='armL', pr_rbR='armR', pr_reelL='chest', pr_reelR='chest', pr_path='chest')); m = chars.EG[5]; b = bsdf(m); b.inputs['Emission Color'].default_value = (.55, .75, 1, 1); b.inputs['Emission Strength'].default_value = 2.4
    pose(S, {'armL': (-.5, 0, .25), 'armR': (-1.3, 0, -.25), 'foreR': (-.5, 0, 0), 'foreL': (-.3, 0, 0), 'jaw': (.55, 0, 0), 'spine': (.12, 0, 0), 'head': (.12, 0, .12), 'thighL': (-.2, 0, 0), 'shinL': (.3, 0, 0)})
    shots('prof', [((-2.0, -4.6, 1.5), (0, 0, 1.25), 48), ((.45, -1.6, 2.16), (0, -.1, 2.05), 50), ((2.4, 3.0, 1.7), (0, 0, 1.25), 42)], (700, 900), 28)
