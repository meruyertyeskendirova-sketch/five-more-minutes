"""Кровавые смерти: рука и нога героя (с костями для пальцев), обрубок рукава, куски. Плечо сверху, пальцы вниз по -Z."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('gore'); CL, CD = '#3d4a35', '#232b20'                                        # куртка-аляска защитного цвета
LG = .60                                                                               # нога и куски стоят в стороне, чтобы не слипались
S.bone('up', (0, 0, 0), (0, .012, -.29)); S.bone('fore', (0, .012, -.29), (0, -.02, -.55), 'up'); S.bone('hand', (0, -.02, -.55), (0, -.025, -.645), 'fore')
FY = [(-.0315, .074, -.10), (-.0108, .083, -.02), (.0102, .077, .06), (.0292, .060, .16)]
for i, (y, l, sp) in enumerate(FY): b = (0, y - .024, -.645); m = (-.006, y - .024 + sp * l * .45, -.645 - l * .47); S.bone('f%da' % i, b, m, 'hand'); S.bone('f%db' % i, m, (-.020, y - .024 + sp * l, -.645 - l * .95), 'f%da' % i)
S.bone('tha', (-.004, -.050, -.588), (-.012, -.078, -.622), 'hand'); S.bone('thb', (-.012, -.078, -.622), (-.018, -.088, -.655), 'tha')
S.bone('thigh', (LG, 0, 0), (LG, .0, -.30)); S.bone('shin', (LG, 0, -.24), (LG, .02, -.62), 'thigh'); S.bone('foot', (LG, .02, -.64), (LG, -.10, -.71), 'shin')
S.bone('stump', (-LG, 0, 0), (-LG, 0, -.12)); [S.bone('ch%d' % i, (-LG - .4 - .25 * i, 0, 0)) for i in range(3)]
wool = lambda x, y, z: np.sin((x + z) * 1500) * np.sin((y - z) * 1500) * .00008 + n3(x, y, z, .006, 7, 2) * .00016
RED, DK, FAT = '#8a1410', '#3a0504', '#c9803c'
def flesh(P, sd=11):
    a = n3(P[:, 0], P[:, 1], P[:, 2], .016, sd, 3); b = n3(P[:, 0], P[:, 1], P[:, 2], .008, sd + 4, 2, an=(1, 1, 3)); c = mixc(base(P, RED), base(P, DK), sst(-.4, 1.2, a)); c = mixc(c, base(P, '#b8382c'), sst(.6, 1.6, b) * .6); return mixc(c, base(P, FAT), sst(1.5, 2.1, a) * .45)
def torn(ph, z0, amp, n):
    """рваный край ткани: высота кромки по кругу"""
    r = np.random.default_rng(ph); k = [(int(q), r.uniform(0, 6.28), 1 / (1 + .35 * i)) for i, q in enumerate(r.permutation(np.arange(2, 2 + n)))]
    return lambda a: z0 + amp * sum(w * np.sin(q * a + p) for q, p, w in k) / 1.6
# ---------------- рука: рукав с рваным верхом, внутри мясо и кость
def sleeve(name, cx, pts, rad, e, vox, tris, bones, zmin, wr=1., clr=CL, uv=.8):
    lo = min(p[0] for p in pts) - .10; hi = max(p[0] for p in pts) + .10; z0 = min(p[2] for p in pts); v = Vol((lo, -.12, z0 - .02), (hi, .13, .075), vox)
    top = (pts[0][0], pts[0][1], .07); v.add(path([top] + pts, [rad[0] * 1.02] + rad, 22)); v.disp(lambda x, y, z: ((1 - np.abs(n3(x, y, z, .070, 21, 2, an=(1.4, 1.4, .7)))) * .0095 * wr - .004) * (z < .03) + np.exp(-((z + .045) / .012) ** 2) * -.004)
    v.sub(path([(pts[0][0], pts[0][1], .09), pts[0], (pts[0][0] * .5 + pts[1][0] * .5, pts[0][1], -.05)], [rad[0] - .0065, rad[0] - .0065, rad[0] - .012], 8), k=.002)
    E = torn(e, .012, .017, 7); v.cut(((lambda x, y, z: z - E(np.arctan2(y - pts[0][1], x - pts[0][0])).astype(F4)), None, None))
    def pc(P, N, a):
        x, y, z = P.T; c = mixc(base(P, clr), base(P, CD), sst(-.6, 1.8, n3(x, y, z, .05, 23, 3)) * .6) * (1 + .10 * n3(x, y, z, .004, 25, 2))[:, None]; rr_ = np.hypot(x - pts[0][0], y - pts[0][1]); inn = (rr_ < rad[0] - .001) & (z > -.06) & ((x - pts[0][0]) * N[:, 0] + (y - pts[0][1]) * N[:, 1] < 0); c = np.where(inn[:, None], base(P, '#7d6a4c') * .7, c)
        w = sst(-.17, -.01, z + .055 * n3(x, y, z, .045, 27, 3)); c = mixc(c, base(P, '#2b0504') * (1 + .3 * n3(x, y, z, .02, 29, 2))[:, None], w * .94); dr = sst(.9, 1.5, n3(x, y, z, .030, 31, 2, an=(.7, .7, 5))) * sst(-.42, -.10, z); c = mixc(c, base(P, '#3b0705'), dr * .85); wt = np.maximum(w, dr); return shade(c, np.maximum(a, .35), .85), .90 - .62 * wt, 0
    S.part(name, v, tris, pc, bones, .03, uv, wool); return v
A_ = [(0, 0, 0), (0, .012, -.16), (0, .014, -.29), (0, -.002, -.42), (0, -.016, -.515)]
sleeve('sl', 0, A_, [.057, .058, .053, .049, .046], 5, .0036, 2300, ['up', ('fore', .0)], 0)
v = Vol((-.06, -.08, -.555), (.06, .05, -.485), .0026); v.add(path([(0, -.014, -.500), (0, -.018, -.530), (0, -.019, -.542)], [.0385, .0375, .0350], 6)); v.disp(lambda x, y, z: np.abs(np.sin(np.arctan2(y + .018, x) * 22)) * .0016); v.sub(path([(0, -.018, -.52), (0, -.020, -.56)], [.030, .030], 3))
S.part('cuff', v, 500, lambda P, N, a: (shade(base(P, '#1d211c') * (.8 + .3 * np.abs(np.sin(np.arctan2(P[:, 1] + .018, P[:, 0]) * 22)))[:, None], a, .9), .95, 0), ['fore'], .02, .9)
def stub(v, cx, cy, r, s):
    """мясо в разрыве: неровное, с торчащей костью"""
    v.add(cap((cx, cy, -.055), (cx, cy, .004), r * .86, r * .78)); [v.add(ell((cx + r * .45 * math.cos(a), cy + r * .45 * math.sin(a), .012 + .010 * math.sin(a * 3 + s)), (r * .36, r * .36, .020)), k=.012) for a in np.linspace(0, 6.28, 6)[:-1] + s]
    v.disp(lambda x, y, z: n3(x, y, z, .011, 33 + s, 3) * .0022 + n3(x, y, z, .03, 35 + s, 2) * .003); [v.add(path([(cx + r * .6 * math.cos(a), cy + r * .6 * math.sin(a), .005), (cx + r * .75 * math.cos(a), cy + r * .75 * math.sin(a), .035), (cx + r * 1.0 * math.cos(a + .2), cy + r * 1.0 * math.sin(a + .2), .048 + .012 * math.cos(a * 5))], [.0062, .0040, .0016], 7), k=.006) for a in (s + .4, s + 2.1, s + 3.4, s + 5.0)]
def bone_(v, cx, cy, h, r): v.add(path([(cx, cy, -.04), (cx + .002, cy, h * .6), (cx + .004, cy + .002, h)], [r, r * .98, r * 1.05], 7)); v.sub(cap((cx + .004, cy, h - .012), (cx + .005, cy, h + .03), r * .52)); v.disp(lambda x, y, z: (z > h - .022) * n3(x, y, z, .013, 41, 2) * .0020)
pf = lambda P, N, a: (shade(flesh(P), a, .8, (1, .6, .6)), .20 + .08 * n3(P[:, 0], P[:, 1], P[:, 2], .01, 43, 2), 0)
pb = lambda P, N, a: (lambda n: (shade(mixc(base(P, '#e4d5b4'), base(P, '#8c1a12'), np.clip(sst(.2, 1.4, n) + sst(.035, .010, P[:, 2]), 0, .95)), a, .8), .34, 0))(n3(P[:, 0], P[:, 1], P[:, 2], .014, 45, 3))
wet = lambda x, y, z: n3(x, y, z, .0055, 47, 2) * .00035
v = Vol((-.075, -.075, -.075), (.075, .075, .075), .0021); stub(v, 0, 0, .052, 0); S.part('m_arm', v, 1000, pf, ['up'], .02, 1.0, wet); v = Vol((-.03, -.03, -.05), (.03, .03, .085), .0016); bone_(v, .004, .004, .062, .0115); S.part('b_arm', v, 380, pb, ['up'], .02, 1.0)
# ---------------- кисть: ладонь смотрит в -X, большой палец в -Y
v = Vol((-.05, -.115, -.745), (.035, .040, -.515), .00145); O = lambda y, z: (0, y - .024, z)
v.add(path([(0, -.018, -.515), (0, -.021, -.556)], [.0255, .0250], 4)).add(loft3([(0, -.021, -.548, .0205, .0275, 2.1), (0, -.023, -.575, .0185, .0345, 2.2), (-.001, -.025, -.605, .0165, .0410, 2.4), (-.001, -.025, -.635, .0140, .0425, 2.5), (-.001, -.025, -.655, .0110, .0405, 2.4)]), k=.012)
v.add(ell((-.009, -.050, -.594), (.0145, .0185, .0290), (.25, 0, 0)), k=.012).add(ell((-.008, .004, -.600), (.0115, .0140, .0300)), k=.012)
for i, (y, l, sp) in enumerate(FY):
    b = (0, y - .024, -.640); r = (.0094, .0098, .0092, .0080)[i]; kn = (-.003, y - .024 + sp * l * .43, -.645 - l * .44); e = (-.010, y - .024 + sp * l * .74, -.645 - l * .74); t = (-.0215, y - .024 + sp * l, -.645 - l * .97); v.add(path([b, kn, e, t], [r * 1.10, r * 1.0, r * .93, r * .80], 14), k=.0045); v.add(ell(kn, (r * 1.07, r * 1.06, r * 1.15)), k=.004).add(ell((.0085, y - .024, -.638), (.0080, .0085, .0095)), k=.007)
v.add(path([(-.006, -.046, -.580), (-.011, -.071, -.612), (-.015, -.083, -.638), (-.021, -.091, -.664)], [.0150, .0118, .0108, .0088], 12), k=.008)
NL = [((-.0215 + .0070, y - .024 + sp * l, -.645 - l * .955), .0054) for i, (y, l, sp) in enumerate(FY)] + [((-.0130, -.0935, -.660), .0064)]
def ph(P, N, a):
    x, y, z = P.T; m = n3(x, y, z, .018, 51, 3); c = mixc(base(P, '#d6a684'), base(P, '#c4805f'), sst(-1, 1.6, m) * .8); kn = sum(gauss(P, (.010, q[0] - .024, -.640), (.012, .010, .012)) + gauss(P, (.006, q[0] - .024 + q[2] * q[1] * .43, -.645 - q[1] * .44), (.010, .009, .010)) for q in FY); c = mixc(c, base(P, '#bd6650'), np.clip(kn, 0, 1) * .55); tip = sum(gauss(P, (-.020, q[0] - .024 + q[2] * q[1], -.645 - q[1] * .97), (.012, .010, .014)) for q in FY); c = mixc(c, base(P, '#c9705a'), np.clip(tip, 0, 1) * .5); ln = np.exp(-(np.sin(z * 520 + 3 * y / .02) ** 2) / .02) * (kn > .25) * .18; c = c * (1 - ln)[:, None]
    for (q, r) in NL: d = np.sqrt(((P[:, 1] - q[1]) / r) ** 2 + ((P[:, 2] - q[2]) / (r * 1.35)) ** 2 + ((P[:, 0] - q[0]) / (r * 1.4)) ** 2); c = mixc(c, base(P, '#e6bba6'), sst(1.05, .85, d) * .9); c = c * (1 - .45 * np.exp(-((d - 1.08) / .12) ** 2))[:, None]
    bl = sst(1.0, 1.35, n3(x, y, z, .026, 53, 3)); st = sst(1.1, 1.5, n3(x, y, z, .016, 55, 2, an=(1, 1, 4))); b = np.maximum(bl, st * .9); c = mixc(c, base(P, '#6d0a08'), b * .92); return shade(c, a, .8, (1, .74, .66)), .50 - .32 * b, 0
sk = lambda x, y, z: n3(x, y, z, .0034, 57, 2) * .00007 + n3(x, y, z, .014, 59, 2, an=(1, .5, 2)) * .00028 * (z > -.64)
S.part('hnd', v, 3000, ph, ['hand', ('fore', .012)] + [n for i in range(4) for n in ('f%da' % i, 'f%db' % i)] + ['tha', 'thb'], .0045, 1.9, sk)
v = Vol((-.045, -.065, -.572), (.045, .025, -.530), .0014); v.add(tor((0, -.0205, -.551), .0268, .0052, None, 1.7)); v.sub(cyl((0, -.0205, -.551), .0262, .06)); v.add(rbox((.0275, -.0205, -.551), (.0090, .0300, .0260), None, .003), k=.002)
def pw(P, N, a): x, y, z = P.T; c = base(P, '#1a1b1e'); f = (x > .0300); q = f & (np.abs(y + .0205) < .0122) & (np.abs(z + .551) < .0100); c = np.where(f[:, None], base(P, '#a9adb0'), c); c = np.where(q[:, None], base(P, '#9aa58a'), c); return shade(c, a, .85), np.where(f, .3, .7), np.where(f & ~q, .8, 0)
S.part('watch', v, 700, pw, ['fore'], .02, 1.6)
# ---------------- нога: джинсы и ботинок
L_P = [(LG, 0, 0), (LG, .004, -.14), (LG, .004, -.26), (LG, .022, -.44), (LG, .020, -.615)]
v = Vol((LG - .13, -.13, -.65), (LG + .13, .14, .075), .0044); v.add(path([(LG, 0, .07)] + L_P, [.083, .082, .076, .066, .062, .066], 20)); v.disp(lambda x, y, z: ((1 - np.abs(n3(x, y, z, .075, 61, 2, an=(1.5, 1.5, .6)))) * .0085 * (np.exp(-((z + .26) / .07) ** 2) + np.exp(-((z + .58) / .07) ** 2) + .3) - .003) * (z < .03)); v.sub(path([(LG, 0, .09), (LG, 0, 0), (LG, .002, -.05)], [.0755, .0750, .066], 8), k=.002); v.sub(cap((LG, .020, -.60), (LG, .020, -.67), .056), k=.002)
Eg = torn(9, .010, .020, 7); v.cut(((lambda x, y, z: z - Eg(np.arctan2(y, x - LG)).astype(F4)), None, None))
def pj(P, N, a):
    x, y, z = P.T; n = n3(x, y, z, .004, 63, 2); c = base(P, '#33456a') * (1 + .16 * n)[:, None]; w = sst(-.1, 1.4, n3(x, y, z, .06, 65, 3) + 1.2 * np.exp(-((z + .24) / .09) ** 2) * (y < 0)); c = mixc(c, base(P, '#6f86ab'), w * .55); se = np.abs(np.abs(np.arctan2(y, x - LG)) - 1.45 * (x > LG) - 1.65 * (x <= LG)) < .035; c = np.where(se[:, None], c * .6, c); g = sst(-.42, -.62, z + .03 * n3(x, y, z, .04, 67, 2)); c = mixc(c, c * .5, g); bw = sst(-.20, -.02, z + .07 * n3(x, y, z, .05, 69, 3)); dr = sst(.85, 1.4, n3(x, y, z, .034, 71, 2, an=(.7, .7, 5))) * sst(-.5, -.12, z); b = np.maximum(bw, dr); c = mixc(c, base(P, '#260404'), b * .93); return shade(c, np.maximum(a, .35), .85), .92 - .6 * b, 0
S.part('jean', v, 1900, pj, ['thigh', ('shin', .0)], .035, .72, wool)
v = Vol((LG - .10, -.09, -.08), (LG + .10, .09, .085), .0024); stub(v, LG, 0, .071, 1); S.part('m_leg', v, 1000, pf, ['thigh'], .02, 1.0, wet); v = Vol((LG - .035, -.035, -.05), (LG + .035, .035, .095), .0018); bone_(v, LG + .003, .006, .070, .0150); S.part('b_leg', v, 380, pb, ['thigh'], .02, 1.0)
v = Vol((LG - .08, -.20, -.735), (LG + .08, .10, -.555), .0030); fx = lambda x, y, z: (LG + x, .020 + y, -.735 + z)
v.add(path([fx(0, 0, .175), fx(0, 0, .11), fx(0, -.005, .07)], [.054, .050, .048], 8)).add(path([fx(0, .035, .045), fx(0, -.05, .050), fx(0, -.13, .038), fx(0, -.165, .034)], [.040, .043, .042, .032], 12), k=.02); v.sub(plane((0, 0, 1), -.735 + .012) if False else rbox(fx(0, -.05, -.02), (.3, .5, .05), None, .001), k=.002)
v.add(inter(loft3([(LG, .020 - .060, -.735 + .001, .046, .128, 2.6), (LG, .020 - .060, -.735 + .022, .047, .130, 2.6)]), neg(plane((0, 0, -1), 9))), k=.001); [v.add(path([fx(-.030, -.030 - .022 * i, .092 - .010 * i), fx(0, -.040 - .022 * i, .101 - .010 * i), fx(.030, -.030 - .022 * i, .092 - .010 * i)], .0034, 8), k=.001) for i in range(4)]
S.part('boot', v, 1500, lambda P, N, a: (lambda x, y, z: (lambda so, lc, b: (shade(mixc(np.where(so[:, None], base(P, '#17130f'), np.where(lc[:, None], base(P, '#a88a55'), base(P, '#5b3d25') * (1 + .12 * n3(x, y, z, .02, 73, 3))[:, None])), base(P, '#4a0806'), b * .9), a, .9), .62 - .35 * b, 0))(z < -.735 + .023, (np.abs(x - LG) < .034) & (z > -.735 + .055) & (N[:, 1] < -.2) & (np.sin((z + .5 * y) * 400) > .55), sst(1.0, 1.5, n3(x, y, z, .035, 75, 3))))(*P.T), ['foot', ('shin', .03)], .03, .95)
# ---------------- обрубок плеча (виден у края экрана) и куски
v = Vol((-LG - .10, -.10, -.075), (-LG + .10, .10, .135), .0030); v.add(path([(-LG, 0, .13), (-LG, 0, 0), (-LG, 0, -.055)], [.066, .060, .058], 8)); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .06, 77, 2))) * .008 - .003); v.sub(path([(-LG, 0, .16), (-LG, 0, -.08)], [.053, .051], 4), k=.002); Es = torn(14, .045, .018, 7); v.cut(((lambda x, y, z: -z - Es(np.arctan2(y, x + LG)).astype(F4)), None, None))
S.part('st_c', v, 900, lambda P, N, a: (lambda x, y, z: (lambda w: (shade(mixc(base(P, CL) * (1 + .1 * n3(x, y, z, .004, 25, 2))[:, None], base(P, '#2b0504'), w * .95), np.maximum(a, .35), .85), .9 - .62 * w, 0))(sst(.075, -.005, z + .04 * n3(x, y, z, .04, 79, 3))))(*P.T), ['stump'], .02, .8, wool)
v = Vol((-LG - .085, -.085, -.095), (-LG + .085, .085, .10), .0024); v.add(cap((-LG, 0, .09), (-LG, 0, -.020), .050, .044)); [v.add(ell((-LG + .024 * math.cos(a), .024 * math.sin(a), -.030 - .010 * math.sin(a * 3)), (.019, .019, .022)), k=.012) for a in np.linspace(.3, 6.58, 6)[:-1]]; v.disp(lambda x, y, z: n3(x, y, z, .011, 81, 3) * .0024 + n3(x, y, z, .03, 83, 2) * .003); [v.add(path([(-LG + .034 * math.cos(a), .034 * math.sin(a), -.02), (-LG + .040 * math.cos(a), .040 * math.sin(a), -.055), (-LG + .046 * math.cos(a + .3), .046 * math.sin(a + .3), -.080 + .010 * math.sin(a * 4))], [.007, .0045, .0018], 7), k=.006) for a in (.2, 1.5, 2.9, 4.2, 5.3)]
S.part('st_m', v, 1100, lambda P, N, a: (shade(flesh(P, 13), a, .8, (1, .6, .6)), .18, 0), ['stump'], .02, 1.0, wet); v = Vol((-LG - .03, -.03, -.085), (-LG + .03, .03, .03), .0016); v.add(cap((-LG + .004, 0, .02), (-LG + .006, .002, -.056), .0115)).sub(cap((-LG + .006, .002, -.045), (-LG + .006, .002, -.09), .006)); v.disp(lambda x, y, z: (z < -.04) * n3(x, y, z, .013, 41, 2) * .0020); S.part('st_b', v, 300, lambda P, N, a: (shade(mixc(base(P, '#e4d5b4'), base(P, '#8c1a12'), np.clip(sst(.2, 1.4, n3(P[:, 0], P[:, 1], P[:, 2], .014, 45, 3)) + sst(-.038, -.020, P[:, 2]), 0, .95)), a, .8), .34, 0), ['stump'], .02, 1.0)
for i in range(3):
    cx = -LG - .4 - .25 * i; r = np.random.default_rng(60 + i); v = Vol((cx - .09, -.09, -.08), (cx + .09, .09, .08), .0024); q = [r.uniform(-.030, .030, 3) for _ in range(4)]; [v.add(ell((cx + a[0], a[1], a[2] * .7), r.uniform(.016, .032, 3), tuple(r.uniform(0, 3, 3))), k=.016) for a in q]; v.disp(lambda x, y, z: n3(x, y, z, .013, 85 + i, 3) * .0030 + n3(x, y, z, .034, 87 + i, 2) * .004)
    if i == 1: v.add(path([(cx - .05, 0, 0), (cx, .008, .006), (cx + .052, .004, .012)], [.0075, .0068, .0090], 8), k=.002)
    S.part('chunk%d' % i, v, 520, pf if i != 1 else (lambda P, N, a: (lambda k: (mixc(pf(P, N, a)[0], shade(base(P, '#dccba6'), a, .8), k), .22, 0))(sst(.030, .040, np.abs(P[:, 0] - cx)))), ['ch%d' % i], .02, 1.0, wet)
fin(S, 2048 if 'lo' not in sys.argv else 1024)
if 'pic' in sys.argv:
    S.o.location = (0, 0, .85); S.arm.location = (0, 0, .85); S.o.location = (0, 0, 0)
    shots('gore', [((-.55, -1.15, .62), (0, 0, .47), 62), ((.42, -.62, .28), (0, -.02, .22), 80), ((.2, -.95, 1.10), (.3, 0, .62), 38), ((LG - .9, -1.4, .7), (LG, 0, .48), 60), ((-LG - .5, -.55, .55), (-LG - .30, 0, .85), 45)], (760, 760), 40, 60, 50)
