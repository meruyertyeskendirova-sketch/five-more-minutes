"""Чистюля: поломоечная машина ПМ-3. Щётки вместо ног, шланг вместо хребта, рабочий халат, мокрая швабра вместо волос, эмалевая улыбка."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('chist'); K = 1.42; HZ = 1.86; O = A3((0, -.03, HZ)); T = lambda x, y, z: O + A3((x, y, z)) * K
S.bone('root', (0, 0, 0)); S.bone('base', (0, 0, .10), (0, 0, .40), 'root'); S.bone('sp1', (0, .06, .44), (0, .08, .78), 'base'); S.bone('sp2', (0, .08, .80), (0, .06, 1.12), 'sp1'); S.bone('chest', (0, .05, 1.16), (0, .03, 1.44), 'sp2'); S.bone('neck', (0, .03, 1.50), (0, .01, 1.66), 'chest'); S.bone('head', (0, .01, 1.68), (0, 0, 1.98), 'neck'); S.bone('jaw', (0, .02, 1.82), (0, -.12, 1.74), 'head')
for s, n in ((1, 'L'), (-1, 'R')): S.bone('arm' + n, (s * .205, .02, 1.42), (s * .335, .03, 1.02), 'chest'); S.bone('fore' + n, (s * .335, .03, 1.02), (s * .400, -.06, .60), 'arm' + n); S.bone('hand' + n, (s * .400, -.06, .60), (s * .410, -.08, .42), 'fore' + n)
NM = 8
for i in range(NM): a = 2 * math.pi * i / NM; S.bone('mp%d' % i, (.115 * math.sin(a), .01 - .125 * math.cos(a), HZ + .13), (.17 * math.sin(a), -.17 * math.cos(a), HZ - .40), 'head')
ang = lambda x, y: np.arctan2(x, -y)
# ---- хребет и шея: гофрированный шланг
rib = lambda n: (lambda t, x, y, z: .0085 * np.abs(np.sin(math.pi * n * t)) ** .7)
v = Vol((-.16, -.12, .34), (.16, .24, 1.30), .0052); v.add(path([(0, .05, .38), (0, .10, .62), (0, .075, .92), (0, .05, 1.24)], .066, 26, rib(24)))
hose = lambda c0, c1, n: (lambda P, N, a: (shade(mixc(base(P, c0) * (1 + .10 * n3(P[:, 0], P[:, 1], P[:, 2], .02, 3, 2))[:, None], base(P, c1), sst(.2, 1.5, n3(P[:, 0], P[:, 1], P[:, 2], .09, 5, 3))), a, .8), .48, 0))
S.part('spine', v, 2200, hose('#3b4247', '#1d1a16', 1), ['base', 'sp1', 'sp2', 'chest'], .05, .7)
v = Vol((-.11, -.12, 1.42), (.11, .13, 1.80), .0042); v.add(path([(0, .035, 1.44), (0, .035, 1.58), (0, .015, 1.78)], .047, 18, rib(12))); S.part('nhose', v, 900, hose('#3b4247', '#1d1a16', 1), ['chest', 'neck', ('head', .03)], .03, .9)
# ---- халат уборщицы: мокрый, на пуговицах, снизу распахнут
v = Vol((-.40, -.30, .52), (.40, .36, 1.62), .0056)
fold = lambda a, x, y, z: (np.sin(5 * a + 1.0) * .5 + np.sin(9 * a + .4) * .35 + np.sin(16 * a) * .15) * np.clip((1.12 - z) / .5, 0, 1) * .040
R_ = [(0, .055, .56, .285, .235, 2), (0, .055, .80, .250, .205, 2), (0, .050, 1.02, .205, .165, 2), (0, .045, 1.18, .205, .150, 2.1), (0, .035, 1.34, .215, .145, 2.2), (0, .030, 1.45, .195, .120, 2.1), (0, .030, 1.52, .110, .092, 2), (0, .030, 1.57, .080, .076, 2)]
v.add(loft3(R_, fold)).add(mir(lambda k: cap((k * .10, .030, 1.455), (k * .205, .024, 1.415), .062, .068)), k=.04).add(mir(lambda k: ell((k * .082, -.085, 1.245), (.090, .070, .085))), k=.05)
v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .14, 7, 2, an=(1, 1, 2.2)))) * .010 - .004)
v.sub(loft3([(c[0], c[1], c[2] - .05 if i == 0 else c[2] - .015, c[3] - .020, c[4] - .020, 2) for i, c in enumerate(R_[:4])], fold), k=.003); v.sub(((lambda x, y, z: np.maximum(np.maximum(np.abs(x) - (.012 + .17 * np.clip(.98 - z, 0, 1)), y), z - .98)), A3((-.2, -.4, .4)), A3((.2, 0, 1.0))), k=.004)
def pr(P, N, a):
    x, y, z = P.T; c = base(P, '#3f6f96') * (1 + .05 * n3(x, y, z, .012, 9, 2))[:, None]; seam_ = (np.abs(x) < .0035) & (y < 0) & (z > .98); c = np.where(seam_[:, None], c * .5, c); col = (z > 1.42) & (np.abs(ang(x, y)) < 1.1); c = np.where(col[:, None], base(P, '#d9dcd2'), c); pk = np.zeros(len(P), bool)
    for k in (1, -1): pk |= (np.abs(np.abs(x - k * .115) - .052) < .003) & (z > .985) & (z < 1.10) & (y < 0) | (np.abs(z - 1.10) < .003) & (np.abs(x - k * .115) < .052) & (y < 0)
    c = np.where(pk[:, None], c * .55, c); wet = sst(1.12, .72, z + .09 * n3(x, y, z, .10, 11, 3)); c = mixc(c, c * .42, wet); g = sst(.72, .56, z + .05 * n3(x, y, z, .05, 13, 3)); c = mixc(c, base(P, '#14110d'), g * .9); r = np.hypot(x, y - .05) + 1e-6; inn = sst(.1, -.3, (x * N[:, 0] + (y - .05) * N[:, 1]) / r) * (z < 1.0); c = mixc(c, base(P, '#16222c'), inn); st = sst(1.1, 1.8, n3(x, y, z, .12, 15, 3)); c = mixc(c, base(P, '#7d7a5e'), st * .5); return shade(c, np.maximum(a, .4), .85), .86 - .45 * wet, 0
cloth = lambda x, y, z: np.sin(x * 1100) * np.sin(z * 1100) * .00012 + n3(x, y, z, .005, 17, 2) * .00018
S.part('robe', v, 5200, pr, ['sp1', 'sp2', 'chest', ('neck', .02)], .09, .70, cloth)
# ---- лицо: эмаль, нарумяненные щёки, улыбка до ушей, вместо зубов щетина
v = Vol((-.20, -.23, HZ - .25), (.20, .19, HZ + .20), .0026); head(v, O, K, age=.25, male=.0, nose=.80, jaw=.92, brow=.1, cheek=1.9, lip=.8, smile=2.6, neck=.12, ears=False)
E_ = [T(k * .0345, -.0820, .0080) for k in (1, -1)]
for e in E_: v.add(ell(e + A3((0, .024, 0)), (.046, .040, .044)), k=.03); v.sub(cyl(e + A3((0, -.030, 0)), .0345, .072, (math.pi / 2, 0, 0)), .003)
MZ, MY, CV = -.0500, -.094, 12.5; W = .0480
slit = lambda dy, r: path([T(-W, MY + .034 + dy, MZ + CV * W * W), T(-W * .55, MY - .002 + dy, MZ + CV * (W * .55) ** 2), T(0, MY - .008 + dy, MZ - .003), T(W * .55, MY - .002 + dy, MZ + CV * (W * .55) ** 2), T(W, MY + .034 + dy, MZ + CV * W * W)], r, 20)
v.sub(slit(0, [.0045, .0085, .0105, .0085, .0045]), k=.004); v.sub(slit(.012, [.007, .015, .018, .015, .007]), k=.002); v.sub(ell(T(0, -.050, MZ + .004), (.060, .070, .0165)), k=.002)
def ps(P, N, a):
    q = (P - O) / K; x, y, z = P.T; c = base(P, '#e9e4d8') * (1 + .03 * n3(x, y, z, .05, 27, 3))[:, None]; ck = sum(np.exp(-(((q[:, 0] - k * .056) ** 2 + (q[:, 2] + .020) ** 2) / .017 ** 2) ** 2) for k in (1, -1)); c = mixc(c, base(P, '#d8505a'), np.clip(ck * .85, 0, .8)); m = q[:, 2] - (MZ + CV * q[:, 0] ** 2); lp = np.exp(-((np.abs(m) - .0085) / .0055) ** 2) * (np.abs(q[:, 0]) < W * 1.08) * sst(-.050, -.078, q[:, 1]); c = mixc(c, base(P, '#a51522'), np.clip(lp * 1.2, 0, .95)); inn = (q[:, 1] > MY + .012) & (np.abs(m) < .0095) & (np.abs(q[:, 0]) < .046); c = np.where(inn[:, None], base(P, '#120406'), c)
    ch = sst(.95, 1.12, n3(x, y, z, .035, 29, 3)); rg_ = sst(.78, .95, n3(x, y, z, .035, 29, 3)); c = mixc(c, base(P, '#6e3a1e'), rg_ * .8); c = mixc(c, base(P, '#1a1614'), ch); bw = sum(np.exp(-((q[:, 2] - .047 + 6 * (q[:, 0] - k * .036) ** 2) / .0030) ** 2) * (np.abs(q[:, 0] - k * .036) < .024) for k in (1, -1)) * (q[:, 1] < -.03); c = mixc(c, base(P, '#2a1a14'), np.clip(bw, 0, .9)); drip = sst(.4, 1.6, n3(x, y, z, .035, 31, 2, an=(.5, .5, 5))) * sst(-.02, .05, q[:, 2]); c = mixc(c, base(P, '#8a8468'), drip * .45); return shade(c, a, .85), .20 + .5 * np.maximum(ch, rg_ * .8), 0
jw = lambda P: {'jaw': (lambda q: sst(.0015, -.0015, q[:, 2] - (MZ + CV * q[:, 0] ** 2)) * sst(.020, -.030, q[:, 1]) * sst(-.170, -.125, q[:, 2]) * sst(.072, .046, np.abs(q[:, 0])))((P - O) / K)}
S.part('face', v, 6000, ps, ['head', ('neck', .012)], .02, 1.7, lambda x, y, z: n3(x, y, z, .012, 33, 2) * .00012, jw)
# ---- мокрая швабра
rg = np.random.default_rng(12); v = Vol((-.34, -.34, HZ - .56), (.34, .32, HZ + .26), .0050); ST = []
for i in range(46):
    a = 2 * math.pi * (i + rg.uniform(-.3, .3)) / 46 * 1.0; fr = math.cos(a); ln = rg.uniform(.34, .52) if fr < .80 or i % 9 == 4 else rg.uniform(.015, .075); r1 = rg.uniform(.145, .165) + .012 * (i % 3); ca, sa = math.cos(a), math.sin(a); sw = rg.uniform(-.05, .05)
    top = A3((.035 * sa, .012 - .035 * ca, HZ + .205 + .012 * (i % 2))); p1 = A3((r1 * .78 * sa, .012 - r1 * .86 * ca, HZ + .150)); p2 = A3((r1 * 1.02 * sa, .008 - r1 * 1.13 * ca, HZ + .010)); p3 = A3(((r1 * 1.04 + .012) * sa + sw * ca * .5, -(r1 * 1.12) * ca + sw * sa * .5, HZ - ln * .55)); p4 = A3(((r1 + rg.uniform(-.01, .035)) * sa + sw * ca, -(r1 * 1.05 + rg.uniform(-.01, .03)) * ca + sw * sa, HZ - ln)); r = rg.uniform(.0105, .0135); ph = rg.uniform(0, 6)
    v.add(path([top, p1, p2, p3, p4], [r * .8, r, r, r * 1.05, r * .55], 14, (lambda ph: (lambda t, x, y, z: .0022 * np.sin(t * 95 + ph + np.arctan2(y, x) * 2)))(ph)), k=.003)
v.disp(lambda x, y, z: n3(x, y, z, .016, 35, 2, an=(1, 1, 3)) * .0016)
def pm(P, N, a): x, y, z = P.T; c = mixc(base(P, '#a59c86'), base(P, '#d8d0bb'), sst(-1, 1.2, n3(x, y, z, .010, 37, 2, an=(1, 1, 5)))); d = sst(HZ - .02, HZ - .42, z + .10 * n3(x, y, z, .06, 39, 2)); c = mixc(c, base(P, '#33291d'), d * .88); return shade(c, a, 1.0, (1, .93, .8)), .42 + .2 * (1 - d), 0
def wm(P):
    a = ang(P[:, 0], P[:, 1] - .01); h = sst(HZ + .12, HZ - .12, P[:, 2]); o = {}
    for i in range(NM): d = np.abs((a - 2 * math.pi * i / NM + math.pi) % (2 * math.pi) - math.pi); o['mp%d' % i] = np.clip(np.cos(np.clip(d * NM / 4, 0, math.pi / 2)) ** 2, 0, 1)
    t = sum(o.values()) + 1e-6; rest = np.ones(len(P), F4); out = {}
    for k in o: w = (o[k] / t * h).astype(F4); f = np.where(rest > 1e-4, w / rest, 0); out[k] = np.clip(f, 0, 1); rest = rest - w
    return out
S.part('mop', v, 9000, pm, ['head'], .03, .62, None, wm)
# ---- руки: шланги и распухшие резиновые перчатки
for s, n in ((1, 'L'), (-1, 'R')):
    lo, hi_ = sorted((s * .12, s * .52)); v = Vol((lo, -.16, .55), (hi_, .14, 1.50), .0046); v.add(path([(s * .195, .022, 1.43), (s * .285, .040, 1.22), (s * .345, .030, 1.00), (s * .385, -.030, .78), (s * .400, -.060, .60)], .036, 30, rib(30))); S.part('ahose' + n, v, 1700, hose('#71828c', '#2c2a24', 1), ['arm' + n, 'fore' + n, ('chest', .03)], .035, .8)
    v = Vol((lo, -.14, 1.10), (hi_, .16, 1.52), .0046); sl = [(s * .180, .024, 1.450), (s * .255, .034, 1.330), (s * .300, .036, 1.190)]; v.add(path(sl, [.066, .078, .086], 10)); v.sub(path([sl[1], sl[2], (s * .318, .034, 1.14)], [.040, .060, .066], 8), k=.004); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .08, 41 + s, 2))) * .008 - .004); S.part('slv' + n, v, 900, pr, ['arm' + n, ('chest', .06)], .03, .75, cloth)
    g = lambda x, y, z: (s * (.402 + x), -.066 + y, .520 + z); v = Vol((min(s * .28, s * .54), -.24, .28), (max(s * .28, s * .54), .06, .74), .0030)
    v.add(loft3([(s * .402, -.066, .465, .042, .028, 2.3), (s * .402, -.066, .52, .058, .036, 2.3), (s * .401, -.063, .58, .044, .036, 2.1), (s * .400, -.060, .62, .043, .041, 2), (s * .400, -.058, .68, .058, .056, 2), (s * .400, -.058, .70, .061, .059, 2)]))
    for j, (x, l, sp) in enumerate(((-.040, .078, -.030), (-.014, .094, -.010), (.014, .090, .010), (.040, .074, .032))): v.add(path([g(x, -.004, -.045), g(x + sp * .5, -.018, -.045 - l * .55), g(x + sp, -.050, -.045 - l)], [.0165, .0185, .0145], 9), k=.010)
    v.add(path([g(-.045, -.010, .010), g(-.085, -.034, -.018), g(-.098, -.056, -.060)], [.020, .021, .016], 9), k=.014); v.sub(ell((s * .400, -.058, .715), (.050, .048, .040)), k=.003); v.add(tor((s * .400, -.058, .695), .058, .005), k=.003); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .035, 43, 2))) * .0040 - .002)
    S.part('glove' + n, v, 2400, lambda P, N, a: (lambda x, y, z: (shade(mixc(mixc(base(P, '#d9647c') * (1 + .05 * n3(x, y, z, .02, 45, 2))[:, None], base(P, '#b23a55'), sst(.2, 1.4, n3(x, y, z, .05, 47, 2))), base(P, '#2a1812'), sst(.48, .37, z + .03 * n3(x, y, z, .03, 49, 2)) * .85), a, .9, (1, .75, .75)), .24, 0))(*P.T), ['hand' + n, ('fore' + n, .02)], .012, 1.1)
# ---- жёсткое: корпус машины
YL, BK, ST_ = L_('#d6a21c'), L_('#141414'), L_('#a8adb0'); p = P(); rg = np.random.default_rng(3)
lathe(p, [(.10, .43), (.17, .425), (.24, .40), (.33, .34), (.375, .27), (.385, .20), (.385, .125), (.40, .12), (.43, .12), (.445, .135), (.445, .165), (.43, .18), (.388, .18)][::-1], YL * .9, 4, 40); p.F and None
for i in range(24): a0 = 2 * math.pi * i / 24; [box(p, (0, 0, 0), (.060, .012, .046), BK if i % 2 else YL, 7, .003, Matrix.Translation(Vector((.440 * math.sin(a0), -.440 * math.cos(a0), .150))) @ Rm(0, 0, a0))]
box(p, (0, -.372, .262), (.24, .012, .075), L_('#d9d6cc'), 3, .003, Rm(0, 0, 0)); box(p, (0, -.379, .262), (.21, .006, .050), L_('#a3231c'), 4, .002); [box(p, (x, -.383, .262), (.010, .004, .026), L_('#f0ece0'), 4, .001) for x in np.linspace(-.085, .085, 8)]
box(p, (0, .30, .47), (.40, .22, .30), L_('#3f6f96') * .8, 4, .03); box(p, (0, .30, .635), (.42, .24, .03), BK, 7, .01); lathe(p, [(.05, 0), (.05, .03), (.001, .035)], BK, 7, 16, Matrix.Translation(Vector((.10, .30, .65)))); [tub(p, [(s * .15, .42, .42), (s * .15, .50, .72), (s * .15, .46, .86), (0, .46, .88)], .011, ST_, 1, 8, 12) for s in (1, -1)]
[lathe(p, [(.001, -.022), (.060, -.022), (.066, -.014), (.066, .014), (.060, .022), (.001, .022)], BK, 7, 18, Matrix.Translation(Vector((s * .22, .36, .066))) @ Rm(0, math.pi / 2, 0)) for s in (1, -1)]; tub(p, [(-.10, .22, .40), (-.16, .10, .52), (-.06, .12, .60), (0, .09, .66)], .020, L_('#2a2d30'), 7, 8, 14)
for s in (1, -1): [tub(p, [(s * (.20 + .02 * k), -.20 - .02 * k, .36), (s * (.27 + .02 * k), -.30, .30 - .05 * k), (s * .30, -.33 - .01 * k, .19)], .007, L_(('#a3231c', '#2a2d30')[k]), 7, 6, 10) for k in range(2)]
ex(p, 'cl_base', (0, 0, .10))
for s, n in ((1, 'L'), (-1, 'R')):
    p = P(); lathe(p, [(.001, .115), (.15, .115), (.165, .10), (.165, .085), (.001, .085)][::-1], L_('#2f4f6a'), 4, 24); rg = np.random.default_rng(5)
    for i in range(150): a = rg.uniform(0, 6.283); r = .16 * math.sqrt(rg.uniform(.05, 1)); c, q = math.cos(a), math.sin(a); r2 = r * 1.16 + .004; tub(p, [(r * c, r * q, .09), (r2 * c, r2 * q, .002)], .0052, L_(('#c9c2ae', '#8f8a78', '#4a4336')[i % 3]), 4, 4, 2)
    ex(p, 'cl_br' + n, (0, 0, .05)); o = OB[-1] if 'OB' in globals() else chars.OB[-1]; o.location = Vector((s * .19, -.08, .05))
p = P(); [lathe(p, [(.0335, 0), (.0395, .004), (.0395, .014), (.034, .017)], ST_, 1, 24, Matrix.Translation(Vector([float(q) for q in e]) + Vector((0, -.010, 0))) @ Rm(math.pi / 2)) for e in E_]; ex(p, 'cl_rims', T(0, 0, 0)); p = P(); [lathe(p, [(.001, .012), (.018, .010), (.033, .001)], (1, 1, 1), 5, 22, Matrix.Translation(Vector([float(q) for q in e]) + Vector((0, -.008, 0))) @ Rm(math.pi / 2)) for e in E_]; ex(p, 'cl_eyes', T(0, 0, 0))
def bristle(up):
    p = P(); rg = np.random.default_rng(8 + up)
    for i in range(15): u = (i - 7) / 7.0; x = u * W * .90; y = MY + .010 + .040 * u * u; z0 = MZ + CV * x * x + (.0125 if up else -.0125) * (1 - .45 * abs(u)); [tub(p, [T(x + rg.uniform(-.0018, .0018), y + rg.uniform(-.002, .004), z0), T(x + rg.uniform(-.003, .003), y - .003 + rg.uniform(-.003, .002), z0 + (-1 if up else 1) * rg.uniform(.0095, .0135) * (1 - .35 * abs(u)))], .00095 * K, L_(('#f2efe4', '#cfc8b0', '#9fd0d8')[(i + k) % 3]), 4, 4, 2) for k in range(9)]
    return p
ex(bristle(1), 'cl_tu', T(0, 0, 0)); ex(bristle(0), 'cl_tl', (0, .02, 1.82))
p = P(); box(p, (0, .012, HZ + .222), (.20, .085, .032), L_('#a3231c'), 4, .008); [box(p, (s * .085, .012, HZ + .236), (.016, .10, .05), ST_, 1, .004) for s in (1, -1)]; lathe(p, [(.022, 0), (.022, .10), (.018, .115), (.001, .10)][::-1], L_('#8a5a34'), 4, 12, Matrix.Translation(Vector((0, .012, HZ + .235))) @ Rm(.22, .1, 0)); ex(p, 'cl_clamp', T(0, 0, 0))
p = P(); lathe(p, [(.001, .085), (.030, .075), (.040, .045), (.042, 0)][::-1], (1, 1, 1), 5, 18, Matrix.Translation(Vector((-.10, .30, .652)))); ex(p, 'cl_beacon', (-.10, .30, .65)); p = P(); box(p, (.105, -.128, 1.300), (.085, .006, .045), L_('#e8e4d6'), 4, .003, Matrix.Translation(Vector((.105, -.128, 1.300))) @ Rm(0, 0, .35) @ Matrix.Translation(-Vector((.105, -.128, 1.300)))); ex(p, 'cl_badge', (.1, -.12, 1.30))
fin(S)
if 'pic' in sys.argv:
    att(S, dict(cl_base='base', cl_brL='base', cl_brR='base', cl_rims='head', cl_eyes='head', cl_tu='head', cl_tl='jaw', cl_clamp='head', cl_beacon='base', cl_badge='chest')); m = chars.EG[5]; b = bsdf(m); b.inputs['Emission Color'].default_value = (.85, .95, 1, 1); b.inputs['Emission Strength'].default_value = 5
    pose(S, {'armL': (-.5, 0, .15), 'armR': (-1.1, 0, -.15), 'foreR': (-.6, 0, 0), 'jaw': (.16, 0, 0), 'sp1': (.12, 0, 0), 'head': (.10, 0, .12)})
    shots('chist', [((-1.9, -4.2, 1.5), (0, 0, 1.05), 50), ((.30, -1.45, 1.80), (0, -.05, 1.80), 58), ((2.4, 2.6, 1.7), (0, 0, 1.05), 46)], (700, 900), 28)
