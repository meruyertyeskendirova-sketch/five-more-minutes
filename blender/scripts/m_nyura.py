"""Баба Нюра: кукла-грелка на чайник, выросшая до потолка. Стёганая юбка, капроновое лицо, глаза-конфорки, вилки из прихваток."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('nyura'); K = 1.55; HZ = 1.93; O = A3((0, -.02, HZ)); T = lambda x, y, z: O + A3((x, y, z)) * K
S.bone('root', (0, 0, 0)); S.bone('hips', (0, 0, .95), (0, 0, 1.2), 'root'); S.bone('chest', (0, 0, 1.30), (0, 0, 1.55), 'hips'); S.bone('neck', (0, .02, 1.62), (0, .01, 1.74), 'chest'); S.bone('head', (0, .01, 1.76), (0, 0, 2.05), 'neck'); S.bone('jaw', (0, .02, 1.885), (0, -.12, 1.80), 'head')
for s, n in ((1, 'L'), (-1, 'R')): S.bone('arm' + n, (s * .215, .01, 1.50), (s * .33, .02, 1.12), 'chest'); S.bone('fore' + n, (s * .33, .02, 1.12), (s * .38, -.05, .74), 'arm' + n); S.bone('hand' + n, (s * .38, -.05, .74), (s * .39, -.07, .55), 'fore' + n)
NS = 6
for i in range(NS): a = 2 * math.pi * i / NS; S.bone('sk%d' % i, (.22 * math.sin(a), -.22 * math.cos(a), .97), (.60 * math.sin(a), -.60 * math.cos(a), .2), 'hips')
def ang(x, y): return np.arctan2(x, -y)
def qlt(x, y, z, N=13, h=.165): u = ang(x, y) / (2 * math.pi) * N; v = z / h; p = u + v; q = u - v; return p, q
def puff(x, y, z, N=13, h=.165, a=.017): p, q = qlt(x, y, z, N, h); return a * np.sqrt(np.clip(np.abs(np.sin(np.pi * p) * np.sin(np.pi * q)), 0, 1))
PC = [rgb(c) for c in ('#9a2a22', '#d6c6a0', '#33506e', '#b9822a', '#56663a', '#74384a', '#b8553a')]
def patch(P, N=13, h=.165):
    p, q = qlt(P[:, 0], P[:, 1], P[:, 2], N, h); a = np.floor(p).astype(int); b = np.floor(q).astype(int); d = a - b; e = (a + b) % (2 * N); k = ((d * 7 + e * 13 + d * e * 3) % 7 + 7) % 7; c = np.array(PC)[k]; fp = p - np.floor(p); fq = q - np.floor(q); dots = (((fp * 4) % 1 - .5) ** 2 + ((fq * 4) % 1 - .5) ** 2 < .035) & (k % 2 == 0); c = np.where(dots[:, None], np.clip(c * 1.0 + .28, 0, 1), c); st = ((np.floor((fp + fq) * 9) + np.floor((fp - fq) * 9)) % 2 == 0) & (k == 1); c = np.where(st[:, None], c * np.array((.90, .62, .55)), c)
    e_ = np.minimum(np.minimum(fp, 1 - fp), np.minimum(fq, 1 - fq)); return c * (1 - .55 * np.exp(-(e_ / .045) ** 2))[:, None], e_
# ---- юбка-колокол, снизу открыта
v = Vol((-.92, -.92, -.01), (.92, .92, 1.10), .0085)
fold = lambda a, x, y, z: (np.sin(7 * a + .6) * .5 + np.sin(12 * a + 2.1) * .3) * np.clip((.75 - z) / .7, 0, 1) * .045
R_ = [(0, 0, .02, .80, .78, 2), (0, 0, .20, .78, .76, 2), (0, 0, .45, .69, .67, 2), (0, 0, .68, .55, .53, 2), (0, 0, .85, .40, .38, 2), (0, 0, .97, .29, .26, 2), (0, 0, 1.06, .25, .21, 2)]
v.add(loft3(R_, fold)); v.disp(lambda x, y, z: puff(x, y, z) + n3(x, y, z, .06, 3, 2) * .002)
v.sub(loft3([(c[0], c[1], c[2] - .05 if i < 2 else c[2] - .02, c[3] - .042, c[4] - .042, 2) for i, c in enumerate(R_[:6])], lambda a, x, y, z: fold(a, x, y, z)), k=.004)
def pk(P, N, a):
    c, e = patch(P); r = np.hypot(P[:, 0], P[:, 1]) + 1e-6; out = (P[:, 0] * N[:, 0] + P[:, 1] * N[:, 1]) / r; inn = sst(.15, -.25, out) * sst(1.02, .9, P[:, 2]); g = n3(P[:, 0], P[:, 1], P[:, 2], .09, 5, 3); c = c * (1 + .06 * n3(P[:, 0], P[:, 1], P[:, 2], .006, 7, 2))[:, None]; dirt = sst(.42, .02, P[:, 2] + .10 * g); c = mixc(c, base(P, '#241813'), dirt * .72); burn = sst(1.2, 2.2, n3(P[:, 0], P[:, 1], P[:, 2], .22, 9, 3)); c = mixc(c, base(P, '#120b08'), burn * .8); c = mixc(c, base(P, '#1c0806') * (1 + .5 * n3(P[:, 0], P[:, 1], P[:, 2], .03, 11, 2))[:, None], inn); return shade(c, a, .85), .90 - .1 * dirt, 0
def wk(P):
    a = ang(P[:, 0], P[:, 1]); h = sst(1.0, .62, P[:, 2]); o = {}
    for i in range(NS): d = np.abs((a - 2 * math.pi * i / NS + math.pi) % (2 * math.pi) - math.pi); o['sk%d' % i] = np.clip(np.cos(np.clip(d * 1.5, 0, math.pi / 2)) ** 2, 0, 1)
    t = sum(o.values()) + 1e-6; rest = np.ones(len(P), F4); out = {}
    for k in o: w = (o[k] / t * h).astype(F4); f = np.where(rest > 1e-4, w / rest, 0); out[k] = np.clip(f, 0, 1); rest = rest - w
    return out
cloth = lambda x, y, z: np.sin(x * 1100) * np.sin(z * 1100) * .00012 + n3(x, y, z, .005, 13, 2) * .00018
S.part('skirt', v, 6400, pk, ['hips'], .05, .62, cloth, wk)
# ---- вязаная кофта и фартук
v = Vol((-.36, -.30, .92), (.36, .30, 1.74), .0052); v.add(loft3([(0, 0, .96, .262, .225, 2.1), (0, -.004, 1.10, .285, .245, 2.1), (0, -.012, 1.26, .275, .240, 2.1), (0, .002, 1.42, .245, .190, 2.1), (0, .010, 1.53, .190, .140, 2), (0, .014, 1.62, .110, .100, 2), (0, .014, 1.70, .088, .084, 2)])).add(mir(lambda k: ell((k * .095, -.165, 1.315), (.120, .100, .115))), k=.05).add(mir(lambda k: cap((k * .10, .010, 1.515), (k * .215, .010, 1.480), .072, .078)), k=.05)
knit = lambda x, y, z: (np.abs(np.sin(ang(x, y) * 62 + np.sin(z * 720) * .55)) * .0022 + np.sin(z * 720) * .0007)
v.disp(lambda x, y, z: n3(x, y, z, .11, 15, 2) * .005); apr = lambda P: sst(.62, .56, np.abs(ang(P[:, 0], P[:, 1])) * (1 + (P[:, 2] - 1.0) * .8)) * sst(1.40, 1.385, P[:, 2]) * (P[:, 1] < 0)
def pj(P, N, a):
    n = np.sin(np.abs(np.sin(ang(P[:, 0], P[:, 1]) * 62 + np.sin(P[:, 2] * 720) * .55)) * 3); c = base(P, '#5b6b58') * (.80 + .22 * n)[:, None]; st = (np.floor(P[:, 2] / .055) % 4 == 0); c = np.where(st[:, None], base(P, '#8f7a50') * (.80 + .22 * n)[:, None], c); k = apr(P); w = base(P, '#cfc6b0') * (1 + .03 * n3(P[:, 0], P[:, 1], P[:, 2], .01, 17, 2))[:, None]; s = sst(.7, 1.6, n3(P[:, 0], P[:, 1], P[:, 2], .10, 19, 3)); w = mixc(w, base(P, '#6e3a20'), s * .75); hx = P[:, 0] / .055; hz = (P[:, 2] - 1.205) / .055; hr = (hx * hx + hz * hz - 1) ** 3 - hx * hx * hz ** 3 < 0; w = np.where((hr & (P[:, 1] < 0))[:, None], base(P, '#a3231c'), w); return shade(mixc(c, w, k), np.maximum(a, .5), .85), .93, 0
S.part('body', v, 3000, pj, ['hips', 'chest', ('neck', .02)], .06, .85, knit)
v = Vol((-.60, -.92, .20), (.60, -.02, 1.12), .0072)
v.add(inter(loft3([(c[0], c[1], c[2], c[3] + .050, c[4] + .050, 2) for c in R_], fold), neg(loft3([(c[0], c[1], c[2] - (.02 if c[2] < .1 else 0), c[3] + .027, c[4] + .027, 2) for c in R_], fold)), plane((0, 0, -1), -.31), plane((0, 1, 0), -.10), (lambda x, y, z: (np.abs(ang(x, y)) - (.50 + .12 * np.cos(z * 3))) * .5, None, None)), k=0)
v.disp(lambda x, y, z: n3(x, y, z, .10, 21, 2, an=(1, 1, 2.5)) * .006)
def pa(P, N, a):
    w = base(P, '#d2c9b3') * (1 + .03 * n3(P[:, 0], P[:, 1], P[:, 2], .01, 23, 2))[:, None]; s = sst(.35, 1.3, n3(P[:, 0], P[:, 1], P[:, 2], .16, 25, 3) + .9 * sst(.75, .35, P[:, 2]) - .35); w = mixc(w, base(P, '#5e2c18'), s * .85); ed = P[:, 2] < .375; l = (np.sin(ang(P[:, 0], P[:, 1]) * 70) * np.sin(P[:, 2] * 170) > .25) & ed; w = np.where(l[:, None], w * .42, w); return shade(w, a, .85), .9, 0
S.part('apron', v, 1500, pa, ['hips'], .05, .7, cloth, wk)
# ---- лицо из капрона
v = Vol((-.21, -.24, HZ - .29), (.21, .20, HZ + .22), .0026); hi = head(v, O, K, age=1., male=.15, nose=1.42, jaw=1.02, brow=.35, cheek=1.75, lip=.55, smile=2.2, neck=.12, ears=False)
E_ = [T(k * .0325, -.0790, .0050) for k in (1, -1)]
for e in E_: v.add(ell(e + A3((0, .020, 0)), (.050, .040, .046)), k=.03); v.add(tor(e + A3((0, -.012, 0)), .0425, .0085, (math.pi / 2, 0, 0)), k=.010); v.sub(cyl(e + A3((0, -.030, 0)), .0395, .060, (math.pi / 2, 0, 0)), .002)
MZ, MY = -.0520, -.092; W = .0400                                                            # пасть: настоящая полость
slit = lambda up: path([T(-W * 1.05, MY + .030, MZ + .0165), T(-W * .55, MY - .004, MZ + .0020), T(0, MY - .010, MZ - .0025), T(W * .55, MY - .004, MZ + .0020), T(W * 1.05, MY + .030, MZ + .0165)], [.0030, .0052, .0060, .0052, .0030], 18)
v.sub(slit(0), k=.004); v.sub(path([T(-W, MY + .040, MZ + .0155), T(-W * .55, MY + .010, MZ + .0020), T(0, MY + .004, MZ - .0020), T(W * .55, MY + .010, MZ + .0020), T(W, MY + .040, MZ + .0155)], [.006, .0115, .0130, .0115, .006], 18), k=.002); v.sub(ell(T(0, -.052, MZ + .003), (.056, .066, .0125)), k=.002); v.add(mir(lambda k: ell(T(k * .0530, -.0590, -.0290), (.030, .030, .030))), k=.03)
for k in (1, -1): v.sub(path([T(k * .0440, -.0830, -.0200), T(k * .0510, -.0740, -.0400), T(k * .0460, -.0690, -.0600)], .0022, 8), k=.012)       # складки от стяжек
v.sub(mir(lambda k: [cap(T(k * a, -.0850, .0470 + b), T(k * (a + .010), -.0800, .0500 + b), .0016) for a, b in ((.006, .0), (.012, .012), (.020, .022))]), k=.008)
def ps(P, N, a):
    q = (P - O) / K; c = base(P, '#d6ab8c') * (1 + .06 * n3(P[:, 0], P[:, 1], P[:, 2], .05, 27, 3))[:, None]; ck = sum(gauss(q, (k * .050, -.066, -.022), (.021, .03, .019)) for k in (1, -1)); c = mixc(c, base(P, '#b3352c'), np.clip(ck * .95, 0, .85)); ns = gauss(q, (0, -.112, -.016), (.016, .02, .013)); c = mixc(c, base(P, '#b8473a'), ns * .55)
    m = np.abs(q[:, 2] - (MZ + 9.0 * q[:, 0] ** 2)) ; lp = np.exp(-(m / .0065) ** 2) * (np.abs(q[:, 0]) < W * 1.1) * sst(-.055, -.080, q[:, 1]); c = mixc(c, base(P, '#7e1a1c'), lp * .9); inn = (q[:, 1] > MY + .010) & (m < .0062) & (np.abs(q[:, 0]) < .040); c = np.where(inn[:, None], base(P, '#2a0605'), c); sc = sum(np.exp(-((np.linalg.norm(P - e, axis=1) - .047) / .012) ** 2) for e in E_); c = mixc(c, base(P, '#2a150e'), np.clip(sc * .85, 0, .9)); soot = sst(.5, 1.6, n3(P[:, 0], P[:, 1], P[:, 2], .06, 29, 3)); c = mixc(c, base(P, '#6a4632'), soot * .28); return shade(c, a, .8, (1, .84, .78)), .62, 0
nyl = lambda x, y, z: (np.sin((x + z) * 2600) * np.sin((x - z) * 2600)) * .00010 + n3(x, y, z, .012, 31, 2) * .00020
jw = lambda P: {'jaw': (lambda q: sst(.0015, -.0015, q[:, 2] - (MZ + 9.0 * q[:, 0] ** 2)) * sst(.020, -.030, q[:, 1]) * sst(-.170, -.125, q[:, 2]) * sst(.066, .040, np.abs(q[:, 0])))((P - O) / K)}
S.part('skin', v, 6200, ps, ['head', ('neck', .012)], .02, 1.7, nyl, jw)
# ---- платок и седая пряжа
v = Vol((-.26, -.27, HZ - .36), (.26, .25, HZ + .28), .0036); v.add(ell(T(0, .016, .032), (.150, .172, .158))).add(ell(T(0, .060, -.030), (.120, .110, .150)), k=.05).add(path([T(.070, -.030, -.040), T(.045, -.066, -.088), T(0, -.078, -.102), T(-.045, -.066, -.088), T(-.070, -.030, -.040)], [.036, .030, .026, .030, .036], 16), k=.02)
v.sub(ell(T(0, -.085, -.004), (.108, .150, .128)), k=.012); v.sub(ell(T(0, .0, -.005), (.122, .140, .135)), k=.004)
v.add(ell(T(0, -.092, -.108), (.032, .024, .026)), k=.006).add(mir(lambda k: path([T(k * .004, -.094, -.108), T(k * .034, -.110, -.130), T(k * .060, -.104, -.168)], [.012, .026, .006], 12)), k=.006)
v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .08, 33, 2, an=(1.4, 1, 1)))) * .006)
def pp(P, N, a):
    c = base(P, '#9e1d1c'); q = (P - O) / K; U = np.arctan2(q[:, 0], q[:, 2] + .02) / .42; V_ = np.arctan2(q[:, 1], np.hypot(q[:, 0], q[:, 2])) / .42; i, j = np.floor(U), np.floor(V_); fu, fv = U - i - .5, V_ - j - .5; r = np.hypot(fu, fv); th = np.arctan2(fv, fu) + i; fl = r < .24 + .09 * np.cos(5 * th); c = np.where(fl[:, None], rgb('#d8c9a4'), c); c = np.where((r < .09)[:, None], rgb('#c98a22'), c); lf = (np.abs(np.hypot(fu - .28, fv - .25) - .10) < .05); c = np.where(lf[:, None], rgb('#3f5a34'), c); c = c * (1 + .06 * n3(P[:, 0], P[:, 1], P[:, 2], .02, 35, 2))[:, None]; return shade(c, a, .88, (1, .8, .8)), .88, 0
S.part('shawl', v, 3400, pp, ['head', ('neck', .04)], .03, .95, cloth)
v = Vol((-.18, -.22, HZ), (.18, .12, HZ + .20), .0030); rg = np.random.default_rng(3)
for k in (1, -1):
    for i in range(8): u = i / 7; w = rg.uniform(-.002, .002); v.add(path([T(k * (.001 + .003 * u), -.062 - .034 * (1 - u), .094 - .010 * (1 - u)), T(k * (.030 + .022 * u), -.094 + .012 * u, .066 + .018 * u + w), T(k * (.062 + .016 * u), -.076 + .016 * u, .036 + .024 * u + w), T(k * (.078 + .010 * u), -.046 + .010 * u, .004 + .030 * u)], [.0075, .0090, .0085, .0060], 12), k=.0015)
S.part('yarn', v, 1500, lambda P, N, a: (shade(mixc(base(P, '#8d8980'), base(P, '#cfcabb'), sst(-1, 1.2, n3(P[:, 0], P[:, 1], P[:, 2], .008, 37, 2, an=(1, 1, 5)))), a, .9), .85, 0), ['head'], .02, .9, lambda x, y, z: n3(x, y, z, .004, 39, 2, an=(1, 1, 4)) * .0006)
# ---- рукава и прихватки
for s, n in ((1, 'L'), (-1, 'R')):
    v = Vol((min(s * .10, s * .48), -.18, .66), (max(s * .10, s * .48), .14, 1.62), .0052); v.add(path([(s * .175, .010, 1.500), (s * .245, .014, 1.420), (s * .330, .020, 1.120), (s * .378, -.045, .760)], [.070, .088, .080, .070, .062], 16)); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .075, 41 + s, 2, an=(1.3, 1.3, .7)))) * .009 - .004)
    S.part('sleeve' + n, v, 1500, lambda P, N, a: (lambda w: (shade(np.where(((np.floor(P[:, 2] / .055) % 4 == 0) & (P[:, 2] > .80))[:, None], base(P, '#8f7a50'), np.where((P[:, 2] < .80)[:, None], base(P, '#6b4a3a'), base(P, '#5b6b58'))) * w[:, None], np.maximum(a, .55), .85), .93, 0))(.82 + .2 * np.abs(np.sin(P[:, 2] * 720))), ['arm' + n, 'fore' + n, ('chest', .06)], .03, .75, lambda x, y, z: np.abs(np.sin(z * 720)) * .0014 + np.sin(np.arctan2(y, x - s * .33) * 26) * .0006)
    g = lambda x, y, z: (s * (.388 + x), -.060 + y, .640 + z); v = Vol((min(s * .26, s * .54), -.20, .44), (max(s * .26, s * .54), .08, .82), .0036); v.add(loft3([(s * .390, -.064, .505, .062, .036, 2.4), (s * .392, -.066, .56, .088, .046, 2.4), (s * .388, -.060, .64, .092, .050, 2.4), (s * .380, -.050, .72, .074, .054, 2.2), (s * .378, -.046, .775, .086, .072, 2)])).add(path([g(-.050, -.02, .02), g(-.095, -.055, -.02), g(-.110, -.075, -.075)], [.034, .034, .026], 10), k=.018); v.disp(lambda x, y, z: .008 * np.sqrt(np.abs(np.sin((x + z) * 52) * np.sin((x - z) * 52))) * (z < .745))
    def pm(P, N, a): cf = P[:, 2] > .742; e = np.sqrt(np.abs(np.sin((P[:, 0] + P[:, 2]) * 52) * np.sin((P[:, 0] - P[:, 2]) * 52))); c = np.where(cf[:, None], base(P, '#d2c9b3'), base(P, '#a8322a') * (.55 + .5 * e)[:, None]); b = sst(.60, .50, P[:, 2] + .03 * n3(P[:, 0], P[:, 1], P[:, 2], .03, 43, 2)); c = mixc(c, base(P, '#140c09'), b * .92); return shade(c, a, .85), .9, 0
    S.part('mitt' + n, v, 1600, pm, ['hand' + n, ('fore' + n, .02)], .014, .95, cloth)
# ---- жёсткие детали: конфорки, зубы-рафинад, вилки
p = P(); coil = P()
for e in E_:
    c = Vector([float(q) for q in e]); lathe(p, [(.040, 0), (.0455, .004), (.0455, .012), (.040, .014), (.038, .010)], L_('#a8a49a'), 1, 26, Matrix.Translation(c + Vector((0, -.012, 0))) @ Rm(math.pi / 2)); lathe(p, [(.001, 0), (.0385, 0)], (.010, .008, .008), 4, 24, Matrix.Translation(c + Vector((0, -.004, 0))) @ Rm(math.pi / 2))
    for k0 in (0, math.pi): tub(coil, [(c.x + (.006 + .0270 * t) * math.cos(k0 + t * 9.6), c.y - .0125, c.z + (.006 + .0270 * t) * math.sin(k0 + t * 9.6)) for t in np.linspace(0, 1, 34)], .0032, (1, 1, 1), 5, 6, 68)
ctr = E_[0] * .5 + E_[1] * .5; ex(p, 'ny_eyes', ctr); ex(coil, 'ny_coil', ctr)
def teeth(up):
    p = P(); rg = np.random.default_rng(8 + up)
    for i in range(9 if up else 8): u = (i - (4 if up else 3.5)) / 4.4; x = u * .0355; y = MY + .012 + .052 * u * u * .8; z = MZ + 9.0 * x * x * .9 + (.0052 if up else -.0062); q = T(x, y, z); box(p, (0, 0, 0), (.0115, .0100, .0140 if up else .0125), L_('#f0ebdc') * rg.uniform(.8, 1), 4, .0010, Matrix.Translation(Vector([float(a) for a in q])) @ Rm(rg.uniform(-.12, .12), rg.uniform(-.14, .14), -u * .8))
    return p
ex(teeth(1), 'ny_tu', T(0, 0, 0)); ex(teeth(0), 'ny_tl', (0, .02, 1.885))
for s, n in ((1, 'L'), (-1, 'R')): # вилки вместо пальцев
    p = P(); st = L_('#b8b4aa')
    for i, (x, a, l) in enumerate(((-.045, -.16, .92), (.0, .0, 1.06), (.045, .16, .95))):
        M = Matrix.Translation(Vector((s * .391 + x, -.066, .545))) @ Rm(.10, -a, 0) @ Matrix.Scale(l, 4); tub(p, [M @ Vector(q) for q in ((0, 0, .06), (0, 0, -.02), (0, -.004, -.075))], .0058, st, 1, 7, 6); box(p, (0, -.006, -.088), (.036, .005, .028), st, 1, .002, M)
        for k in range(4): tub(p, [M @ Vector(q) for q in (((k - 1.5) * .0105, -.006, -.095), ((k - 1.5) * .0112, -.012, -.130), ((k - 1.5) * .0112, -.004, -.172))], .0030, st, 1, 5, 7)
    ex(p, 'ny_fork' + n, (s * .38, -.05, .74))
fin(S)
if 'pic' in sys.argv:
    att(S, dict(ny_eyes='head', ny_coil='head', ny_tu='head', ny_tl='jaw', ny_forkL='handL', ny_forkR='handR')); m = EG[5] if 'EG' in globals() else chars.EG[5]; b = bsdf(m); b.inputs['Emission Color'].default_value = (1, .12, .02, 1); b.inputs['Emission Strength'].default_value = 9
    pose(S, {'armL': (-.25, 0, .10), 'armR': (-.9, 0, -.12), 'foreR': (-.8, 0, 0), 'jaw': (.30, 0, 0)})
    shots('nyura', [((-1.9, -4.4, 1.7), (0, 0, 1.12), 50), ((.35, -1.5, 1.95), (0, -.05, 1.90), 62)], (700, 900), 32)
    pose(S, {'jaw': (.42, 0, 0), 'armL': (-1.5, 0, .5), 'armR': (-1.5, 0, -.5), 'foreR': (-.3, 0, 0), **{'sk%d' % i: (-math.cos(2 * math.pi * i / NS), 0, math.sin(2 * math.pi * i / NS), .95) for i in range(NS)}}); shots('nyura2', [((.5, -2.5, .75), (0, 0, 1.15), 34)], (700, 900), 24)
