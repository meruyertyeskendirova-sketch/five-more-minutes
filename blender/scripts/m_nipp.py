"""Ниппель: надувной гусь из аквапарка. Белый винил в швах и плесени, шея-шланг, клюв с настоящими зубами."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('nipp'); rg = np.random.default_rng(5)
NY, N0, NS, NN = -.74, .72, .16, 10; HZ = N0 + NS * NN   # шея: прямая, вверх; голова на HZ
S.bone('root', (0, 0, 0)); S.bone('hips', (0, .2, .45), (0, .2, .80), 'root')
for i in range(NN): S.bone('n%d' % i, (0, NY, N0 + i * NS), (0, NY, N0 + (i + 1) * NS), 'n%d' % (i - 1) if i else 'hips')
S.bone('head', (0, NY, HZ), (0, NY, HZ + .20), 'n%d' % (NN - 1)); S.bone('jaw', (0, NY - .035, HZ + .070), (0, NY - .40, HZ + .02), 'head'); S.bone('tail', (0, 1.02, .66), (0, 1.40, .95), 'hips')
for s, n in ((1, 'L'), (-1, 'R')): S.bone('wing' + n, (s * .60, -.22, .66), (s * .78, .60, .62), 'hips'); S.bone('foot' + n, (s * .30, -.12, .12), (s * .36, -.55, .03), 'hips')
# ---- винил: белый, желтеет у швов, плесень по ватерлинии
def vinyl(P, N, a, base_='#eef0ea', wl=True):
    x, y, z = P.T; c = base(P, base_); c = mixc(c, base(P, '#d8cd98'), .60 * sst(.0, 1.2, n3(x, y, z, .55, 2, 3)))
    if wl: b = np.exp(-((z - .30 - .03 * n3(x, y, z, .20, 6, 2)) / .050) ** 2); c = mixc(c, base(P, '#5d6a3c'), .60 * b * (.65 + .35 * n3(x, y, z, .10, 7, 2))); c = mixc(c, base(P, '#8b8f6e'), .40 * sst(.32, .05, z))
    m = sst(.95, 1.5, n3(x, y, z, .34, 10, 2) + .55 * n3(x, y, z, .030, 9, 2)); c = mixc(c, base(P, '#33362a'), m * .55); c = mixc(c, base(P, '#8a7a58'), .75 * sst(.10, .70, 1 - a))
    return c, .17 + .25 * m + .05 * n3(x, y, z, .15, 12, 2), 0
wr = lambda x, y, z: n3(x, y, z, .055, 14, 2, an=(1, 1, 2.0)) * .0007 + n3(x, y, z, .016, 15, 2, an=(.5, 2.2, 1)) * .00016
# ---- тело
v = Vol((-.76, -1.24, -.02), (.76, 1.56, 1.24), .0125)
v.add(ell((0, .24, .47), (.65, 1.04, .455))).add(ell((0, -.46, .52), (.50, .60, .47)), k=.14).add(path([(0, .92, .62), (0, 1.18, .78), (0, 1.42, 1.02)], [.30, .20, .055], 12), k=.12).add(cap((0, NY + .06, .60), (0, NY, .86), .26, .155), k=.10)
def quilt(x, y, z):
    g = 0
    for X in (-.30, 0, .30): g = g - .020 * np.exp(-((x - X) / .018) ** 2) * sst(.50, .75, z) * sst(-.35, .0, y) * sst(1.05, .7, y)
    for Y in (-.05, .28, .60, .88): g = g - .014 * np.exp(-((y - Y) / .016) ** 2) * sst(.45, .72, z)
    e = np.abs(z - .47); g = g + .016 * np.exp(-(e / .008) ** 2); g = g + .0075 * np.exp(-(e / .085) ** 2) * np.sin(np.arctan2(x, y - .1) * 46 + 2.4 * n3(x, y, z, .3, 3, 2)); return g + n3(x, y, z, .55, 4, 2) * .010
v.disp(quilt)
def body_(P, N, a):
    c, r, m = vinyl(P, N, a); x, y, z = P.T
    for cx, cy, w, h, q, col in ((.36, .62, .11, .08, .3, '#7b8f9e'), (-.30, .15, .09, .10, -.4, '#8b8a86'), (.10, .95, .08, .07, .9, '#6f86a0')):   # заплатки
        X, Y = (x - cx) * math.cos(q) + (y - cy) * math.sin(q), -(x - cx) * math.sin(q) + (y - cy) * math.cos(q); k = sst(1.04, .98, np.maximum(np.abs(X) / w, np.abs(Y) / h)) * sst(.50, .60, z); c = mixc(c, base(P, col), k * .9)
    d = np.abs(z - .47); c = mixc(c, base(P, '#b9b38e'), .7 * np.exp(-(d / .012) ** 2)); bl = sst(.55, 1.0, .55 * n3(x, y, z, .06, 21, 3, an=(.55, .55, 4)) + 1.25 * sst(-.62, -1.02, y) * sst(.42, .75, z) - .05); return mixc(c, base(P, '#4a120b'), bl * .85), r + bl * .1, m
S.part('body', v, 15000, body_, ['hips', ('tail', .10), ('n0', .06)], .10, .55, wr)
# ---- шея гармошкой
v = Vol((-.24, NY - .24, N0 - .10), (.24, NY + .24, HZ + .10), .0060); v.add(path([(0, NY, N0 - .06), (0, NY, N0 + .20), (0, NY, N0 + .8), (0, NY, HZ + .04)], [.168, .135, .112, .106], 40, lambda t, x, y, z: .0085 * np.abs(np.sin(np.pi * 27 * t)) ** .6 - .004))
def neck_(P, N, a):
    c, r, m = vinyl(P, N, a, wl=False); x, y, z = P.T; bl = sst(.50, .95, .55 * n3(x, y, z, .040, 22, 3, an=(.6, .6, 5)) + 1.15 * sst(NY + .05, NY - .10, y) * sst(N0 - .1, HZ, z) - .05); c = mixc(c, base(P, '#d6d0ae'), .30); return mixc(c, base(P, '#5a140c'), bl * .9), r + bl * .12, m
S.part('neck', v, 9000, neck_, [('hips', .05)] + ['n%d' % i for i in range(NN)] + [('head', .05)], .075, .75, lambda x, y, z: n3(x, y, z, .030, 16, 2, an=(.6, .6, 2)) * .0005)
# ---- голова и клюв
O = Vector((0, NY, HZ)); hd = lambda x, y, z: (x, NY + y, HZ + z)
v = Vol((-.20, NY - .56, HZ - .06), (.20, NY + .22, HZ + .34), .0044); v.add(ell(hd(0, .0, .145), (.160, .185, .155))).add(cap(hd(0, 0, -.03), hd(0, 0, .06), .108, .112), k=.05).add(mir(lambda s: ell(hd(s * .092, -.095, .205), (.066, .070, .068))), k=.022)
v.add(path([hd(0, -.10, .150), hd(0, -.26, .128), hd(0, -.42, .102), hd(0, -.485, .092)], [.098, .080, .062, .030], 18), k=.03)
v.sub(rbox(hd(0, -.32, .018), (.40, .50, .130), None, .01), k=.008); v.sub(ell(hd(0, -.26, .080), (.066, .215, .034)), k=.012); v.sub(mir(lambda s: ell(hd(s * .024, -.300, .200), (.008, .026, .014), (0, 0, s * .15))), k=.006)
v.disp(lambda x, y, z: .0045 * np.exp(-(x / .005) ** 2) * sst(HZ + .1, HZ + .2, z) + n3(x, y, z, .10, 17, 2) * .003)
def head_(P, N, a):
    c, r, m = vinyl(P, N, a, wl=False); x, y, z = P[:, 0], P[:, 1] - NY, P[:, 2] - HZ; bk = sst(-.118, -.138, y - .10 * np.abs(x)); og = mixc(base(P, '#e8821a'), base(P, '#b4560e'), sst(-.3, 1, n3(x, y, z, .05, 18, 3))); c = mixc(c, og, bk)
    for s in (1, -1):   # напечатанные глаза на выпуклостях: правый стёрт до серого
        E = np.array((s * .092, -.095, .205)); A_ = np.array((s * .58, -.80, .16)); A_ /= np.linalg.norm(A_); d = np.stack([x, y, z], 1) - E; rr = np.linalg.norm(d, axis=1); d /= rr[:, None]; near = sst(.125, .100, rr); U_ = np.cross((0, 0, 1.), A_); U_ /= np.linalg.norm(U_); W_ = np.cross(A_, U_); u, w_ = d @ U_, d @ W_; f = sst(-.05, .1, d @ A_)
        e = np.sqrt((u / .80) ** 2 + (w_ / .92) ** 2); w = sst(1.0, .95, e) * near * f; k = sst(.70, .65, e) * near * f; hi = sst(.27, .22, np.hypot(u + .20 * s, w_ - .28)) * near * f; rim = sst(1.12, 1.07, e) * near * f; th = np.arctan2(w_, u); lash = sst(.80, .95, np.abs(np.cos(th * 5.5))) * sst(1.02, 1.05, e) * sst(1.42, 1.34, e) * sst(.25, .5, w_) * near * f
        er = sst(.05, .55, n3(x, y, z, .030, 23, 3) + .15) if s < 0 else 0 * x
        for m_, col, q in ((np.maximum(rim, lash), '#15161a', 1 - er * .8), (w, '#f6f6f0', 1 - er * .6), (k, '#121316', 1 - er * .85), (hi, '#ffffff', 1 - er)): c = mixc(c, base(P, col), m_ * q)
        ch = sst(1.0, .5, np.sqrt(((y + .060) / .050) ** 2 + ((z - .105) / .032) ** 2)) * sst(.03, .06, s * x) * (1 - bk); c = mixc(c, base(P, '#e08a86'), ch * .6)
    inn = sst(.082, .074, z) * sst(-.03, -.06, y) * sst(.086, .070, np.abs(x)); c = mixc(c, base(P, '#6d0f0e'), inn); bl = sst(.55, 1.0, .5 * n3(x, y, z, .030, 24, 3, an=(.7, .7, 2.5)) + 1.2 * sst(.135, .085, z) * sst(-.05, -.16, y) - .05); return shade(mixc(c, base(P, '#4e0d08'), bl * .85), a, .75), np.clip(r - .05 + .1 * inn, .12, 1), m
S.part('head', v, 7000, head_, ['head', ('n%d' % (NN - 1), .03)], .03, .9, lambda x, y, z: n3(x, y, z, .03, 19, 2) * .0004)
v = Vol((-.14, NY - .52, HZ - .05), (.14, NY + .03, HZ + .14), .0040); v.add(path([hd(0, -.02, .050), hd(0, -.24, .034), hd(0, -.40, .034), hd(0, -.455, .040)], [.080, .066, .052, .026], 18)); v.sub(rbox(hd(0, -.26, .135), (.40, .70, .130), None, .01), k=.006); v.sub(ell(hd(0, -.24, .072), (.054, .20, .032)), k=.010)
def jaw_(P, N, a):
    x, y, z = P[:, 0], P[:, 1] - NY, P[:, 2] - HZ; c = mixc(base(P, '#e07c18'), base(P, '#a94e0c'), sst(-.3, 1, n3(x, y, z, .05, 25, 3))); inn = sst(.046, .054, z) * sst(.062, .052, np.abs(x)) * sst(-.44, -.42, y); c = mixc(c, base(P, '#7a1210'), inn); bl = sst(.2, .9, .6 * n3(x, y, z, .04, 26, 3, an=(.7, .7, 2.5)) + .55 * sst(-.02, .06, z)); return shade(mixc(c, base(P, '#4e0d08'), bl * .7), a, .75), .26 + .1 * bl, 0
S.part('jaw', v, 3000, jaw_, ['jaw'], .02, 1.0, lambda x, y, z: n3(x, y, z, .008, 19, 2) * .0005)
# ---- крылья и лапы
for s, n in ((1, 'L'), (-1, 'R')):
    lo, hi_ = sorted((s * .44, s * .96)); v = Vol((lo, -.42, .30), (hi_, 1.02, 1.00), .0085); v.add(ell((s * .665, .12, .64), (.085, .42, .23), (0, s * .18, 0)))
    for j, (y, z, l, r_) in enumerate(((.42, .76, .34, .075), (.46, .63, .40, .080), (.40, .50, .32, .070))): v.add(cap((s * .690, y - .20, z), (s * (.735 + j * .012), y + l * .75, z - .02), r_ * 1.05, r_ * .55), k=.035)
    v.disp(lambda x, y, z: n3(x, y, z, .12, 27, 2) * .006); S.part('wing' + n, v, 3400, lambda P, N, a: vinyl(P, N, a), ['wing' + n, ('hips', .04)], .06, .65, wr)
    lo, hi_ = sorted((s * .06, s * .66)); v = Vol((lo, -.86, -.02), (hi_, .06, .22), .0070); v.add(cap((s * .28, -.06, .13), (s * .32, -.24, .060), .085, .062))
    [v.add(cap((s * .32, -.22, .052), (s * (.34 + q * .17), -.70 + abs(q) * .07, .040), .048, .040), k=.03) for q in (-1, 0, 1)]; v.add(rbox((s * .34, -.44, .034), (.26, .36, .030), None, .012), k=.03)
    S.part('foot' + n, v, 2600, lambda P, N, a: (shade(mixc(base(P, '#e07c18'), base(P, '#7d4413'), sst(-.2, .9, n3(P[:, 0], P[:, 1], P[:, 2], .06, 28, 3) + sst(.08, .0, P[:, 2]))), a, .8), .30, 0), ['foot' + n], .04, .75, wr)
# ---- жёсткие детали: зубы, язык, бескозырка, ручки, ниппель с пробкой
def cone(p, b, d, r, h, col, m=4, n=6): lathe(p, [(r, 0), (r * .62, h * .5), (.0004, h)], col, m, n, Matrix.Translation(Vector(b)) @ Vector((0, 0, 1)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4())
def rows(p, z, up, sd, k=1.0):
    q = np.random.default_rng(sd)
    for s in (1, -1):
        for j, t in enumerate(np.linspace(0, 1, 19)):
            y = -.075 - .345 * t; w = (.074 - .030 * t ** 1.6) * k; h = q.uniform(.020, .034) * (1.15 - .3 * t); cone(p, hd(s * w, y, z), (-s * .16, .10, -1 if up else 1), .0052, h, L_(('#e6dcc0', '#d2c59c', '#efe8d4')[j % 3]))
        for j, t in enumerate(np.linspace(.05, .9, 12)): cone(p, hd(s * (.050 - .022 * t), -.10 - .30 * t, z + (.006 if up else -.006)), (0, .35, -1 if up else 1), .0040, q.uniform(.012, .020), L_('#c9a58c'))
p = P(); rows(p, .083, True, 1); ex(p, 'np_tu', hd(0, 0, 0)); p = P(); rows(p, .052, False, 2, .86); ex(p, 'np_tl', hd(0, -.035, .070))
p = P(); T_ = [hd(0, -.07, .052), hd(0, -.18, .062), hd(0, -.30, .060), hd(0, -.40, .066)]; tub(p, T_, .021, L_('#8a2a26'), 4, 12, 16); [cone(p, hd(s * .012, -.09 - .028 * j, .074), (s * .25, .55, 1), .0042, .018, L_('#c07a66')) for j in range(11) for s in (1, -1)]; ex(p, 'np_tg', hd(0, -.035, .070))
p = P(); M = Matrix.Translation(Vector(hd(0, .045, .285))) @ Rm(-.16, .12, 0) @ Matrix.Scale(1.12, 4); lathe(p, [(.001, .066), (.085, .064), (.118, .048), (.112, .030), (.094, .020)], L_('#dfe2e2'), 6, 30, M); lathe(p, [(.094, .022), (.096, -.016), (.090, -.020)], L_('#1c2f5e'), 6, 30, M); tub(p, [tuple(M @ Vector((.0965 * math.cos(a), .0965 * math.sin(a), .004))) for a in np.linspace(0, 6.283, 31)], .0022, L_('#d9b13a'), 4, 6, 60)
for s in (1, -1):
    V = [M @ Vector((s * .018 + x, .094 + y, z)) for x, y, z in ((-.013, 0, 0), (.013, 0, 0), (.018, .030, -.07), (-.010, .030, -.07), (.026 + s * .01, .050, -.15), (-.004 + s * .01, .050, -.15))]; p.add(V + [v_ + Vector((0, .0015, 0)) for v_ in V], [(0, 1, 2, 3), (3, 2, 4, 5), (9, 8, 7, 6), (11, 10, 8, 9)], [(0, 0)] * 12, L_('#1c2f5e'), 6)
ex(p, 'np_cap', hd(0, 0, 0))
p = P(); [tub(p, [(s * .17, -.30, .955), (s * .185, -.28, 1.03), (s * .185, -.12, 1.045), (s * .17, -.10, .945)], .016, L_('#15171a'), 4, 10, 22) for s in (1, -1)]; [lathe(p, [(.034, -.012), (.036, .004), (.020, .012)], L_('#15171a'), 4, 14, Matrix.Translation(Vector((s * .17, y, z)))) for s in (1, -1) for y, z in ((-.30, .960), (-.10, .950))]; ex(p, 'np_hnd', (0, .2, .45))
Mv = Matrix.Translation(Vector((0, 1.00, .930))) @ Rm(-.55); p = P(); lathe(p, [(.070, -.030), (.066, .004), (.040, .012), (.036, .070), (.044, .074), (.044, .086), (.030, .086), (.028, .02)], L_('#c9b36a'), 4, 22, Mv); ex(p, 'np_vlv', (0, 1.02, .66))
p = P(); lathe(p, [(.001, .132), (.024, .130), (.030, .120), (.030, .092), (.048, .090), (.048, .082), (.001, .082)], L_('#d9402a'), 4, 22, Mv); ex(p, 'np_plug', (0, 1.02, .66))
fin(S, aod=.06)
if 'pic' in sys.argv:
    att(S, dict(np_tu='head', np_tl='jaw', np_tg='jaw', np_cap='head', np_hnd='hips', np_vlv='hips', np_plug='hips')); pose(S, {'jaw': (.60, 0, 0), 'n2': (.10, 0, 0), 'n5': (-.12, 0, 0), 'head': (-.05, 0, 0)})
    shots('nipp', [((-3.6, -4.8, 2.0), (0, .1, 1.1), 46), ((.75, -2.4, 2.55), (0, -.86, 2.42), 60), ((3.4, 3.8, 2.4), (0, .2, .9), 44)], (800, 800), 28)
