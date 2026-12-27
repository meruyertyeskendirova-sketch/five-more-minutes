"""Дед Мороз: аниматроник с утренника. Шуба на каркасе, борода из ваты, щелкунчиковая челюсть, посох со звездой и мешок, в котором кто-то есть."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
AR = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
_l3 = loft3
def loft3(rows, fold=None): return _l3([tuple(c[:5]) + ((c[5] if len(c) > 5 else 2),) for c in rows], fold)
S = begin('frost'); H, W = 1.48, 1.36; biped(S, H, W); HC = A3((0, -.02, 2.46)); T = lambda x, y, z: HC + A3((x, y, z)); rnd = np.random.default_rng(12)
SH = lambda s: A3((s * .182 * W * H, .005 * H, 1.385 * H)); EL = lambda s: A3((s * .250 * W * H, .012 * H, 1.130 * H)); WR = lambda s: A3((s * .272 * W * H, -.012 * H, .905 * H)); ang = lambda x, y: np.arctan2(x, -y)
CO = [(0, .01, .34, .56, .50), (0, .01, .55, .525, .475), (0, 0, .90, .48, .44), (0, -.02, 1.25, .455, .43), (0, -.03, 1.46, .45, .435), (0, -.02, 1.66, .425, .395), (0, -.005, 1.86, .415, .345, 2.2), (0, 0, 2.02, .39, .285, 2.3), (0, .01, 2.12, .27, .215), (0, .012, 2.20, .16, .15)]
infl = lambda d, a=0, b=99: [(c[0], c[1], c[2], c[3] + d, c[4] + d, c[5] if len(c) > 5 else 2) for c in CO if a <= c[2] <= b]
fold = lambda a, x, y, z: (np.sin(7 * a + .6) * .5 + np.sin(11 * a + 2) * .35 + np.sin(17 * a) * .15) * np.clip((1.55 - z) / 1.2, 0, 1) * .030
def rad_(z):   # полуоси шубы на высоте z
    for a, b in zip(CO, CO[1:]):
        if a[2] <= z <= b[2]: t = (z - a[2]) / (b[2] - a[2]); return a[1] + (b[1] - a[1]) * t, a[3] + (b[3] - a[3]) * t, a[4] + (b[4] - a[4]) * t
    return CO[-1][1], CO[-1][3], CO[-1][4]
def rag(p, k, wl, sd): f, lo, hi = p; return (lambda x, y, z: f(x, y, z) + k * n3(x, y, z, wl, sd, 2)), lo - k * 1.6, hi + k * 1.6
HOLE = A3((.165, -.355, 1.815)); weave = lambda x, y, z, f: np.sin(x * f) * np.sin(z * f)
blood = lambda P, sd: mixc(base(P, '#4a0706'), base(P, '#1c0303'), sst(-.6, 1, n3(*P.T, .05, sd, 2)))
def cr_(P, sd): x, y, z = P.T; m = sst(.05, .8, n3(x, y, z, .16, sd, 2)); return np.exp(-(n3(x, y, z, .075, sd + 1, 3) / .035) ** 2) * m
# ==================================================================== шуба
def coat(P, N, a):
    x, y, z = P.T; an = ang(x, y); c = base(P, '#84141a') * (1 + .16 * n3(x, y, z, .16, 3, 3))[:, None]; c = c * (1 + .05 * n3(x, y, z, .012, 4, 1))[:, None]
    q = np.abs(z - .66); fl = (np.abs(np.sin(an * 7)) < .10 + .9 * np.clip(.07 - q, 0, 1) * 6 * np.abs(np.cos(an * 14))) * (q < .085) + (np.abs(q - .10) < .006); c = mixc(c, base(P, '#b9b4a8'), fl * .55 * sst(-1.2, .6, n3(x, y, z, .10, 5, 2)))
    d = sst(1.15, .42, z + .20 * n3(x, y, z, .20, 7, 3)); c = mixc(c, base(P, '#2c1410'), d * .75); st = sst(.7, 1.7, n3(x, y, z, .24, 9, 3)); c = mixc(c, base(P, '#3a1c14'), st * .6)
    for px, pz, w, h, col in ((-.24, 1.32, .085, .10, '#6a2a1c'), (.30, .98, .10, .09, '#4a1a2a'), (-.30, .72, .09, .11, '#7a4a2a')):
        u, v = x - px, z - pz; on = (y < .05) * (np.abs(u) < w) * (np.abs(v) < h); c = mixc(c, base(P, col) * (1 + .1 * weave(x, y, z, 700))[:, None], on * .95); e = (np.abs(np.maximum(np.abs(u) / w, np.abs(v) / h) - 1.03) < .05) * (y < .05) * (np.sin((u + v) * 260) > 0); c = mixc(c, base(P, '#15100c'), e)
    b = sst(.35, 1.0, n3(x, y, z, .10, 11, 3, an=(.8, .8, 2.6)) + 1.0 * sst(.42, .05, np.abs(x)) * sst(1.05, 1.95, z) * (y < 0) - .45); b = np.maximum(b, sst(.45, 1.1, n3(x, y, z, .09, 13, 3, an=(.8, .8, 2)) + .9 * sst(.85, .35, z) - .2)); c = mixc(c, blood(P, 15), b * .94)
    dh = np.linalg.norm((P - HOLE) / A3((.15, .17, .19)), axis=1); c = mixc(c, base(P, '#b8a78c'), sst(1.28, 1.10, dh) * sst(.90, 1.02, dh) * .6); inn = (dh < 1.02) | ((np.linalg.norm((P - A3((.13, -.20, 1.80))) / A3((.20, .175, .21)), axis=1) < 1.04)); c = np.where(inn[:, None], base(P, '#0d0606'), c); r = np.hypot(x, y) + 1e-6; un = sst(.05, -.3, (x * N[:, 0] + y * N[:, 1]) / r) * (z < 1.12); c = mixc(c, base(P, '#160809'), un * .9)
    return shade(c, np.maximum(a, .30), .85), np.where(b > .45, .44, .88 - .08 * fl), 0
v = Vol((-.68, -.64, .27), (.68, .62, 2.26), .0105); v.add(loft3(CO, fold)); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .30, 21, 1, an=(1, 1, 2.4)))) * .013 - .006); v.sub(loft3([(0, .01, .20, .535, .475)] + [(c[0], c[1], c[2], c[3] - .034, c[4] - .034, 2) for c in CO if c[2] <= .95] + [(0, 0, 1.08, .30, .28), (0, 0, 1.14, .05, .05)], fold), k=.004); v.sub(rag(ell(HOLE, (.125, .16, .165)), .030, .085, 31), k=.004); v.sub(ell((.13, -.20, 1.80), (.19, .165, .20)), k=.004)
def cw(P): k = sst(1.30, .55, P[:, 2]) * .62; s = sst(-.16, .16, P[:, 0]); return {'thighL': k * s, 'thighR': k * (1 - s)}
S.part('coat', v, 7600, coat, ['hips', 'spine', 'chest'], .07, .9, lambda x, y, z: n3(x, y, z, .007, 41, 2) * .0008 + (1 - np.abs(n3(x, y, z, .09, 45, 2, an=(1, 1, 1.8)))) * .0060, cw)
# ==================================================================== мех: опушка, борт, воротник
def fur(sd=3, wet=0.):
    def f(P, N, a):
        x, y, z = P.T; c = base(P, '#c2b9a8') * (1 + .13 * n3(x, y, z, .05, sd, 3))[:, None]; g = sst(-.3, 1.5, n3(x, y, z, .11, sd + 2, 3)); c = mixc(c, base(P, '#6a5a44'), g * .8); c = mixc(c, base(P, '#3a2c20'), sst(.62, .30, z) * .7); b = sst(.35, 1.0, n3(x, y, z, .07, sd + 5, 3, an=(1, 1, 2)) + .9 * sst(.30, .03, np.abs(x)) * sst(1.2, 2.0, z) * (y < 0) + .5 * sst(.60, .32, z) - .30 + wet); c = mixc(c, blood(P, sd + 7), b * .92); return shade(c, np.maximum(a, .25), .9), .92 - .5 * b, 0
    return f
tuft = lambda k=.016, sd=51, s=.050: (lambda x, y, z: n3(x, y, z, s * 1.7, sd, 1) * k * .60)
hair_ = lambda x, y, z: n3(x, y, z, .011, 53, 2, an=(1, 1, 3.2)) * .0036 + n3(x, y, z, .034, 55, 1, an=(1, 1, 1.8)) * .0050
v = Vol((-.72, -.68, .22), (.72, .66, .54), .0105); v.add(loft3([(0, .01, .28, .545, .485), (0, .01, .31, .600, .540), (0, .01, .42, .590, .530), (0, .01, .47, .535, .480)], fold)); v.disp(tuft(.020)); v.sub(loft3([(0, .01, .16, .520, .460), (0, .01, .60, .505, .450)], fold)); S.part('hem', v, 2300, fur(3, .1), ['hips'], .05, .8, hair_, cw)
v = Vol((-.13, -.66, .42), (.13, 0, 2.16), .0095); v.add(inter(loft3([(c[0], c[1], c[2], c[3] + .036, c[4] + .036, c[5]) for c in infl(0)], fold), rbox((0, -.42, 1.28), (.082, .34, .86), None, .03))); v.disp(tuft(.017, 57)); S.part('trim', v, 1500, fur(13), ['hips', 'spine', 'chest'], .07, .8, hair_, cw)
v = Vol((-.36, -.32, 2.00), (.36, .32, 2.32), .0095); v.add(loft3([(0, 0, 2.06, .275, .225), (0, 0, 2.10, .305, .255), (0, 0, 2.17, .290, .245), (0, .005, 2.23, .225, .195)])); v.disp(tuft(.022, 59)); S.part('collar', v, 1300, fur(23, .1), ['chest', ('neck', .03)], .05, .8, hair_)
def leather(P, N, a): x, y, z = P.T; c = base(P, '#17120f') * (1 + .2 * n3(x, y, z, .07, 71, 3))[:, None]; c = mixc(c, base(P, '#5a4634'), sst(1.0, 1.7, n3(x, y, z, .03, 73, 3)) * .6); return shade(c, a, .8), .46, 0
bl = [(0, rad_(z_)[0], z_, rad_(z_)[1] + d, rad_(z_)[2] + d) for z_, d in ((1.52, .006), (1.53, .024), (1.61, .024), (1.62, .006))]; v = Vol((-.50, -.52, 1.49), (.50, .48, 1.65), .0085); v.add(loft3(bl)); S.part('belt', v, 900, leather, ['spine'], .03, .8)
# ==================================================================== рукава, варежки
def knit(P, N, a): x, y, z = P.T; c = base(P, '#b3a894') * (1 + .10 * np.sin(z * 520) * np.sin((x + y) * 300))[:, None]; k = (np.abs(np.sin(z * 46)) < .22) * (np.sin((x + y) * 90) > -.2); c = mixc(c, base(P, '#8a1c1c'), k * .75); c = mixc(c, base(P, '#4a3a2a'), sst(.1, 1.5, n3(x, y, z, .07, 81, 3)) * .75); b = sst(-.1, .7, n3(x, y, z, .06, 83, 3) + 1.2 * sst(1.26, 1.14, z)); c = mixc(c, blood(P, 85), b * .93); return shade(c, np.maximum(a, .3), .85), .9 - .5 * b, 0
for s, n in ((1, 'L'), (-1, 'R')):
    a_, b_, c_ = SH(s), EL(s), WR(s); lo, hi = sorted((s * .16, s * .76)); v = Vol((lo, -.24, 1.36), (hi, .24, 2.24), .0095); v.add(path([a_ + A3((-s * .10, .0, .045)), a_ + A3((s * .02, .002, -.02)), (a_ + b_) / 2 + A3((s * .010, 0, 0)), b_, (b_ + c_) / 2, c_ + A3((0, 0, .06))], [.125, .150, .140, .128, .122, .118], 24)); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .17, 91 + s, 1, an=(1, 1, .6)))) * .014 - .006)
    if s < 0: v.sub(rag(ell((b_ + c_) / 2 + A3((s * .02, -.13, .03)), (.075, .085, .125)), .022, .06, 95), k=.004)
    S.part('sleeve' + n, v, 1900, coat, ['clav' + n, 'arm' + n, 'fore' + n], .05, .9, lambda x, y, z: n3(x, y, z, .007, 43, 2) * .0008 + (1 - np.abs(n3(x, y, z, .07, 47, 2, an=(1, 1, .7)))) * .0055)
    v = Vol(tuple(c_ + A3((-.18, -.18, -.02))), tuple(c_ + A3((.18, .18, .18))), .0085); v.add(path([c_ + A3((0, 0, .035)), c_ + A3((0, .0, .08)), c_ + A3((-s * .006, .002, .13))], [.122, .140, .124], 8)); v.disp(tuft(.018, 61 + s)); S.part('cuff' + n, v, 800, fur(33 + s, .15), ['fore' + n], .03, .8, hair_)
    g = lambda x, y, z: c_ + A3((s * x, y, z)); v = Vol(tuple(c_ + A3((-.16, -.20, -.32))), tuple(c_ + A3((.16, .16, .06))), .0075)
    v.add(cap(g(0, 0, .04), g(0, 0, -.05), .066, .070))
    if s > 0: v.add(ell(g(0, -.004, -.150), (.056, .092, .135)), k=.03).add(path([g(-.010, -.055, -.055), g(-.016, -.110, -.100), g(-.018, -.128, -.165)], [.040, .037, .031], 12), k=.02)
    else: v.add(ell(g(.004, -.006, -.115), (.082, .098, .088)), k=.03).add(path([g(-.055, -.030, -.055), g(-.088, -.055, -.105), g(-.060, -.075, -.165), g(-.005, -.07, -.185)], [.036, .038, .035, .030], 14), k=.012)
    v.disp(lambda x, y, z: n3(x, y, z, .06, 97 + s, 2) * .006); S.part('mit' + n, v, 1300, knit, ['hand' + n, ('fore' + n, .02)], .03, 1.1, lambda x, y, z: np.sin(z * 520) * np.sin((x + y) * 300) * .0006)
    # валенок
    fx = s * .102 * W * H; q = lambda x, y, z: A3((fx + s * x, y, z)); v = Vol((fx - .17, -.36, -.01), (fx + .17, .18, .80), .0085); v.add(path([q(0, .0, .74), q(0, .005, .45), q(0, .012, .20), q(0, .015, .12)], [.112, .118, .112, .112], 14)).add(path([q(0, .03, .105), q(.004, -.09, .095), q(.008, -.215, .082)], [.103, .102, .080], 12), k=.03); v.disp(lambda x, y, z: n3(x, y, z, .11, 101 + s, 2) * .008)
    def felt(P, N, a): x, y, z = P.T; c = base(P, '#57534c') * (1 + .12 * n3(x, y, z, .03, 103, 3))[:, None]; c = mixc(c, base(P, '#2a1c12'), ((z < .085) | ((y < -.17) & (z < .15)) | ((np.abs(z - .36) < .06) & (y < 0) & (np.abs(x - fx) < .07))) * .9); c = mixc(c, base(P, '#241a12'), sst(.4, .05, z + .1 * n3(x, y, z, .08, 105, 3)) * .5); b = sst(.75, 1.2, n3(x, y, z, .05, 107, 3) + .5 * sst(.3, .05, z)); c = mixc(c, blood(P, 109), b * .9); return shade(c, a, .8), .93 - .5 * b, 0
    S.part('boot' + n, v, 1300, felt, ['thigh' + n, 'shin' + n, 'foot' + n], .04, .8)
# ==================================================================== голова: лаковое папье-маше
def face(P, N, a):
    x, y, z = P.T; g = lambda q, r: gauss(P, T(*q), r); c = base(P, '#d8a184') * (1 + .04 * n3(x, y, z, .06, 111, 3))[:, None]; rd = np.clip(sum(g((s * .092, -.150, -.045), (.050, .06, .046)) for s in (1, -1)) * 1.15 + g((0, -.25, -.032), (.045, .05, .042)) * 1.1, 0, 1); c = mixc(c, base(P, '#bb2a20'), rd * .92); c = mixc(c, base(P, '#7a4a3a'), sum(g((s * .072, -.17, .045), (.052, .05, .048)) for s in (1, -1)) * .8); lp = np.exp(-((z - HC[2] + .098 - .12 * (x * 3) ** 2) / .014) ** 2) * (np.abs(x) < .10) * (y < HC[1] - .08); c = mixc(c, base(P, '#7a1212'), lp * .9)
    d = sst(.0, 1.6, n3(x, y, z, .10, 113, 3) + .5 * np.clip(-N[:, 2], 0, 1)); c = mixc(c, base(P, '#5a4632'), d * .5); ch = sst(1.05, 1.18, n3(x, y, z, .075, 115, 3) + .55 * gauss(P, T(-.09, -.13, .02), (.07, .08, .10))); c = mixc(c, base(P, '#8f8672') * (1 + .25 * np.sin(z * 900) * np.sin(x * 260))[:, None], ch); ck = cr_(P, 117); c = mixc(c, base(P, '#120a08'), np.clip(ck, 0, .95)); b = np.clip(gauss(P, T(0, -.19, -.135), (.105, .07, .045)) * 1.5 * (.55 + .45 * n3(x, y, z, .05, 119, 2)), 0, 1); b = np.maximum(b, sst(1.0, 1.15, n3(x, y, z, .016, 121, 2)) * gauss(P, T(0, -.16, -.05), (.14, .12, .12))); c = mixc(c, blood(P, 123), b * .95); return shade(c, a, .95), .26 + .5 * ch + .2 * d, 0
v = Vol(tuple(T(-.20, -.27, -.24)), tuple(T(.20, .22, .26)), .0060); v.add(ell(T(0, .01, .03), (.166, .186, .205))).add(ell(T(0, -.045, -.10), (.135, .135, .125)), k=.05); v.add(mir(lambda s: ell(T(s * .090, -.128, -.048), (.060, .052, .052))), k=.022).add(cap(T(0, -.165, .055), T(0, -.196, -.018), .022, .034), k=.02).add(ell(T(0, -.212, -.034), (.052, .050, .044)), k=.010).add(mir(lambda s: ell(T(s * .036, -.196, -.040), (.024, .026, .022))), k=.010).add(mir(lambda s: ell(T(s * .072, -.146, .095), (.062, .034, .020))), k=.018)
v.sub(mir(lambda s: ell(T(s * .072, -.182, .042), (.042, .050, .037))), k=.006); v.sub(ell(T(0, -.130, -.132), (.094, .095, .034)), k=.004); v.sub(ell(T(0, -.12, -.225), (.135, .15, .092)), k=.004); S.part('face', v, 4200, face, ['head'], .02, 1.7)
def jawp(P, N, a): c, r, m = face(P, N, a); x, y, z = P.T; k = np.exp(-((z - HC[2] + .156) / .017) ** 2) * (y < HC[1] - .08); c = mixc(c, base(P, '#6a0e0e'), k * .8); inn = (N[:, 2] > .5) * (y > HC[1] - .165); return mixc(c, base(P, '#1a0405'), inn * .9), r, m
v = Vol(tuple(T(-.15, -.25, -.31)), tuple(T(.15, .06, -.12)), .0055); v.add(ell(T(0, -.090, -.212), (.108, .110, .068))).add(path([T(-.086, -.130, -.160), T(-.05, -.178, -.164), T(0, -.194, -.166), T(.05, -.178, -.164), T(.086, -.130, -.160)], [.013, .017, .018, .017, .013], 16), k=.012); v.sub(ell(T(0, -.085, -.140), (.080, .088, .040)), k=.004); S.part('jaw', v, 1500, jawp, ['jaw'], .02, 1.5)
# ==================================================================== борода: свалявшаяся вата
def wad(sd=3, tip=0.):
    def f(P, N, a):
        x, y, z = P.T; s = n3(x, y, z, .030, sd, 3, an=(1, 1, 4)); c = base(P, '#cdc4b0') * (1 + .16 * s)[:, None]; c = mixc(c, base(P, '#8a7757'), sst(.0, 1.6, n3(x, y, z, .12, sd + 2, 3)) * .6); q = P - T(0, -.17, -.17); b = np.exp(-((x / .085) ** 2) * (1 + .3 * s)) * sst(.10, -.02, q[:, 2]) * sst(-.75, -.05, q[:, 2]) * (y < HC[1] - .02); b = np.clip(b * 1.35 + .35 * s * b, 0, 1); c = mixc(c, mixc(blood(P, sd + 5), base(P, '#5a1410'), .35), b * .9); c = mixc(c, base(P, '#4a3a28'), sst(-.55, -.85, q[:, 2]) * .6); return shade(c, np.maximum(a, .22), .9), .93 - .45 * b, 0
    return f
v = Vol(tuple(T(-.30, -.62, -.96)), tuple(T(.27, .16, .06)), .0090); v.add(mir(lambda s: path([T(s * .158, .02, .055), T(s * .172, -.03, -.06), T(s * .158, -.09, -.18), T(s * .10, -.15, -.29)], [.030, .048, .062, .080], 16))).add(path([T(0, -.150, -.265), T(-.010, -.275, -.40), T(-.050, -.385, -.56), T(-.075, -.445, -.72), T(-.110, -.465, -.90)], [.110, .145, .125, .082, .014], 20), k=.05)
for i in range(16): a_ = rnd.uniform(-1.25, 1.25); x_ = .15 * math.sin(a_); ln_ = rnd.uniform(.34, .66) * (1 - .35 * abs(a_) / 1.25); v.add(path([T(x_, -.10 - .085 * math.cos(a_), -.24), T(x_ * 1.15 - .02 + rnd.uniform(-.02, .02), -.24 - .13 * math.cos(a_), -.24 - ln_ * .5), T(x_ * .95 - .06 + rnd.uniform(-.05, .05), -.38 - .10 * math.cos(a_), -.24 - ln_)], [.044, .042, .008], 12), k=.018)
v.disp(lambda x, y, z: n3(x, y, z, .060, 131, 1, an=(1, 1, 3.5)) * .012); v.sub(ell(T(0, -.18, -.135), (.112, .12, .050)), k=.01)
S.part('beard', v, 3600, wad(5), ['jaw'], .03, 1.1, lambda x, y, z: n3(x, y, z, .010, 133, 2, an=(1, 1, 5)) * .0030 + n3(x, y, z, .030, 135, 2, an=(1, 1, 4)) * .0060, lambda P: {'chest': sst(HC[2] - .34, HC[2] - .66, P[:, 2]) * .72, 'head': sst(HC[2] - .14, HC[2] - .02, P[:, 2])})
v = Vol(tuple(T(-.25, -.10, -.36)), tuple(T(.25, .30, .16)), .0085); v.add(mir(lambda s: path([T(s * .168, .0, .10), T(s * .168, .07, -.03), T(s * .115, .155, -.10), T(0, .195, -.13)], [.034, .060, .078, .080], 16))).add(path([T(0, .175, .12), T(0, .185, 0), T(0, .185, -.16), T(0, .19, -.30)], [.060, .085, .085, .030], 14), k=.04).add(mir(lambda s: path([T(s * .09, .165, -.10), T(s * .11, .17, -.22), T(s * .10, .19, -.32)], [.070, .055, .012], 10)), k=.03); v.disp(lambda x, y, z: n3(x, y, z, .060, 136, 1, an=(1, 1, 3.5)) * .010); S.part('hair', v, 1500, wad(15), ['head'], .02, 1.0, lambda x, y, z: n3(x, y, z, .010, 133, 2, an=(1, 1, 5)) * .0030 + n3(x, y, z, .030, 135, 2, an=(1, 1, 4)) * .0060)
v = Vol(tuple(T(-.23, -.30, -.24)), tuple(T(.23, -.02, .15)), .0065); v.add(mir(lambda s: path([T(s * .008, -.232, -.078), T(s * .060, -.226, -.082), T(s * .125, -.180, -.118), T(s * .178, -.140, -.180)], [.022, .034, .030, .007], 18))).add(mir(lambda s: path([T(s * .020, -.205, .086), T(s * .070, -.208, .112), T(s * .135, -.160, .078)], [.012, .024, .008], 12))); v.disp(lambda x, y, z: n3(x, y, z, .030, 137, 1, an=(3, 1, 1)) * .005); S.part('stache', v, 1200, wad(9), ['head'], .02, 1.1, lambda x, y, z: n3(x, y, z, .009, 139, 2, an=(4, 1, 1)) * .0022 + n3(x, y, z, .020, 138, 1, an=(3, 1, 1)) * .0034)
# ==================================================================== шапка
v = Vol(tuple(T(-.24, -.24, .08)), tuple(T(.34, .26, .56)), .0075); v.add(path([T(0, .0, .135), T(.0, .012, .25), T(.025, .045, .37), T(.095, .085, .44), T(.190, .105, .375), T(.232, .110, .26)], [.180, .152, .106, .072, .048, .034], 28)); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .15, 141, 1))) * .012 - .005); S.part('hat', v, 1700, coat, ['head'], .02, .9, lambda x, y, z: (1 - np.abs(n3(x, y, z, .06, 143, 2))) * .0045)
v = Vol(tuple(T(-.27, -.28, .06)), tuple(T(.33, .28, .30)), .0080); v.add(loft3([(0, -.018, HC[2] + .100, .160, .172), (0, -.018, HC[2] + .115, .208, .222), (0, -.014, HC[2] + .175, .204, .216), (0, -.010, HC[2] + .195, .150, .160)])).add(sph(T(.236, .110, .215), .056)); v.disp(tuft(.018, 63, .040)); S.part('band', v, 1500, fur(43), ['head'], .02, .9, hair_)
# ==================================================================== мешок за спиной: изнутри упираются ладошки
def sackp(P, N, a):
    x, y, z = P.T; w = .5 + .5 * np.sin((x + y) * 330) * np.sin(z * 330); c = base(P, '#6d5636') * (.86 + .22 * w)[:, None]; c = mixc(c, base(P, '#2e2114'), sst(.0, 1.6, n3(x, y, z, .18, 151, 3)) * .75); b = sst(-.1, .8, n3(x, y, z, .13, 153, 3, an=(1, 1, 1.8)) + 1.6 * sst(1.62, 1.22, z) - .25); c = mixc(c, blood(P, 155), b * .94)
    for px, pz, q_, h_ in ((.12, 1.80, .075, .06), (-.26, 1.52, .06, .08)): u, t = x - px, z - pz; on = (y > .35) * (np.abs(u) < q_) * (np.abs(t) < h_); c = mixc(c, base(P, '#7a2a24'), on * .85); e = (np.abs(np.maximum(np.abs(u) / q_, np.abs(t) / h_) - 1.05) < .07) * (y > .35) * (np.sin((u + t) * 280) > 0); c = mixc(c, base(P, '#d0c4a4'), e * .8)
    return shade(c, np.maximum(a, .3), .85), .93 - .5 * b, 0
v = Vol((-.60, .02, 1.10), (.44, .92, 2.42), .0105); v.add(ell((-.06, .52, 1.64), (.405, .300, .455))).add(path([(-.10, .44, 2.00), (-.15, .27, 2.22), (-.19, .10, 2.27)], [.19, .105, .075], 14), k=.09); r_ = lambda lo, hi: rnd.uniform(lo, hi)
for hx, hz, ro in ((.17, 1.62, .2), (-.30, 1.76, -.3), (-.02, 1.42, .1)):   # отпечатки ладошек
    yb = .52 + .30 * math.sqrt(max(0, 1 - ((hx + .06) / .405) ** 2 - ((hz - 1.64) / .455) ** 2)); n_ = A3(((hx + .06) / .405 ** 2, (yb - .52) / .30 ** 2, (hz - 1.64) / .455 ** 2)); n_ = n_ / np.linalg.norm(n_); up = A3((math.sin(ro), 0, math.cos(ro))); up = up - n_ * (up @ n_); up /= np.linalg.norm(up); sd_ = np.cross(up, n_); p0 = A3((hx, yb, hz)) + n_ * .004; v.add(ell(p0 + n_ * .008, (.048, .024, .052)), k=.022)
    for i in range(5): t = (i - 2) * .34; dr = up * math.cos(t) + sd_ * math.sin(t); v.add(cap(p0 + dr * .045 + n_ * .006, p0 + dr * (.118 if i else .092) + n_ * .014, .0165, .0125), k=.014)
v.add(ell((-.20, .80, 1.60), (.075, .045, .095)), k=.05); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .24, 157, 1, an=(1, 1, 1.6)))) * .012 - .005); S.part('sack', v, 3400, sackp, ['chest'], .03, .85, lambda x, y, z: np.sin((x + y) * 330) * np.sin(z * 330) * .0012 + (1 - np.abs(n3(x, y, z, .07, 159, 2, an=(1, 1, 1.6)))) * .0040)
# ==================================================================== железо
BR, ST_, DK = '#b08a3c', '#8f9498', '#1a1a1c'
def gear(p, c, R, n, t, col, ax=(0, 0, 0), m=3):
    M = Matrix.Translation(Vector([float(q) for q in c])) @ Rm(*ax); lathe(p, [(.012, -t), (R * .30, -t), (R * .30, -t * .4), (R * .80, -t * .4), (R * .80, -t), (R, -t), (R, t), (R * .80, t), (R * .80, t * .4), (R * .30, t * .4), (R * .30, t), (.012, t)][::-1], C_(col), m, 26, M)
    for i in range(n): a = 2 * math.pi * i / n; box(p, (0, 0, 0), (R * .16, R * .20, t * 1.8), C_(col), m, .0015, M @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Translation((R * 1.06, 0, 0)))
C_ = lambda h: L_(h) if isinstance(h, str) else h
p = P(); O = (.13, -.215, 1.80); gear(p, (.10, -.245, 1.86), .072, 16, .010, BR, (math.pi / 2, 0, 0)); gear(p, (.205, -.232, 1.80), .050, 12, .009, ST_, (math.pi / 2, 0, 0)); gear(p, (.135, -.262, 1.735), .042, 10, .008, BR, (math.pi / 2, 0, 0)); lathe(p, [(.001, .09), (.040, .09), (.040, -.09), (.001, -.09)], C_(BR), 3, 22, Matrix.Translation((.13, -.17, 1.83)) @ Rm(0, math.pi / 2))
for i in range(40): a, x_ = rnd.uniform(0, 6.28), rnd.uniform(-.08, .08); box(p, (.13 + x_, -.17 + .042 * math.cos(a), 1.83 + .042 * math.sin(a)), (.004, .007, .007), C_('#d8c070'), 3, .0008)
for z_ in (1.70, 1.90): tub(p, bez([(-.02, -.24, z_), (.12, -.30, z_ + .01), (.27, -.22, z_)], 10), .010, C_(ST_), 3, 8)
for s_ in (-.01, .27): tub(p, [(s_, -.21, 1.64), (s_, -.21, 1.97)], .012, C_('#5a5c60'), 3, 8)
[tub(p, bez([(.04 + i * .05, -.20, 1.66), (.06 + i * .045, -.31, 1.70 + .03 * i), (.10 + i * .03, -.33, 1.62), (.12 + i * .03, -.34, 1.55 - i * .02)], 14), .0045, C_(('#a02020', '#c0a030', '#2a4a8a')[i]), 7, 6) for i in range(3)]; ellip(p, (.19, -.262, 1.70), (.030, .022, .045), C_('#8a1a1a'), (0, 0, .5), 14, 10, 6, .03); core = ex(p, 'dm_core', O)
p = P(); ellip(p, (.075, -.285, 1.755), (.021, .021, .027), (1, .10, .05), None, 14, 10, 0, 0); ex(p, 'dm_lamp', (.075, -.285, 1.755))
def teeth(up):
    p = P(); n = 7
    for i in range(n):
        a = (i - (n - 1) / 2) * .30; r = .086; c = T(r * math.sin(a) * 1.02, -.085 - r * math.cos(a) * 1.05, -.112 if up else -.158); q = P(); box(q, (0, 0, 0), (.0225, .012, (.040 if up else .030) * rnd.uniform(.9, 1.08)), C_('#c9b88e' if (i * 7 + up) % 5 else '#8a7448'), 4, .004); p.merge(q, Matrix.Translation(Vector([float(t) for t in c])) @ Rm(rnd.uniform(-.1, .1), 0, a))
    return p
ex(teeth(1), 'dm_tu', T(0, -.10, -.10)); p = teeth(0); [box(p, T(s * .118, -.075, -.17), (.012, .035, .10), C_(ST_), 3, .002) for s in (-1, 1)]; [lathe(p, [(.001, .008), (.014, .008), (.016, -.008), (.001, -.008)], C_(BR), 3, 14, Matrix.Translation(Vector([float(t) for t in T(s * .126, -.045, -.125)])) @ Rm(0, math.pi / 2)) for s in (-1, 1)]; ex(p, 'dm_tl', T(0, .005, -.133))
for s, n in ((1, 'L'), (-1, 'R')):
    c = T(s * .072, -.158, .044); p = P(); lathe(p, [(.001, .030), (.012, .028), (.022, .021), (.028, .010), (.030, 0), (.001, -.002)], (1, .86, .62), 0, 20, Matrix.Translation(Vector([float(t) for t in c])) @ Rm(math.pi / 2)); ex(p, 'dm_e' + n, c); p = P(); lathe(p, [(.030, .012), (.036, .010), (.038, -.004), (.030, -.010)], C_(BR), 1, 22, Matrix.Translation(Vector([float(t) for t in c])) @ Rm(math.pi / 2)); ex(p, 'dm_r' + n, c)
# предплечье без рукава: поршни
p = P(); a_, b_ = EL(-1), WR(-1); [tub(p, [tuple(a_ + A3((o, -.03 + q, -.02))), tuple(b_ + A3((o * .8, -.03 + q, .09)))], r, C_(col), 1 if r < .015 else 3, 10) for o, q, r, col in ((-.03, -.02, .013, '#d0d4d8'), (.03, -.02, .013, '#d0d4d8'), (0, .035, .030, '#44474b'))]; tub(p, bez([tuple(a_ + A3((-.05, -.06, -.02))), tuple(a_ + A3((-.09, -.12, -.12))), tuple(b_ + A3((-.05, -.10, .10)))], 12), .007, C_('#a02020'), 7, 6); ex(p, 'dm_pis', EL(-1))
# посох вдоль Y: когда рука вперёд — стоит вертикально
G_ = WR(-1) + A3((-.004, -.006, -.115)); p = P(); ln = lambda t: tuple(G_ + A3((0, t, 0))); tub(p, [ln(1.34), ln(-1.30)], .023, C_('#6d7f8f'), 3, 12, 2)
for i in range(30): t = 1.25 - i * .083; a = i * 1.1; q = P(); box(q, (0, 0, 0), (.058, .030, .004), C_('#c9ccd4'), 1, .001); p.merge(q, Matrix.Translation(Vector(ln(t))) @ Rm(0, a, .5) @ Matrix.Translation((0, 0, .024)))
lathe(p, [(.001, .06), (.030, .05), (.036, .0), (.026, -.05), (.010, -.11), (.001, -.13)], C_('#4a4c50'), 3, 16, Matrix.Translation(Vector(ln(1.33))) @ Rm(math.pi / 2)); lathe(p, [(.001, .05), (.034, .045), (.052, .0), (.034, -.045), (.001, -.05)], C_(BR), 1, 18, Matrix.Translation(Vector(ln(-1.30))) @ Rm(math.pi / 2)); ex(p, 'dm_staff', G_)
SC = G_ + A3((0, -1.52, 0)); p = P(); sp = []
for i in range(16): a = 2 * math.pi * i / 16; r = (.205 if i % 4 == 0 else .150) if i % 2 == 0 else .070; sp.append((r * math.sin(a), -r * math.cos(a)))
for f in (1, -1):
    V = [(0, 0, f * .040)] + [(x_, y_, f * .006) for x_, y_ in sp]; p.add([tuple(SC + A3(q)) for q in V], [((0, 1 + i, 1 + (i + 1) % 16) if f > 0 else (0, 1 + (i + 1) % 16, 1 + i)) for i in range(16)], None, (1, 1, 1), 0)
ex(p, 'dm_star', SC); p = P(); [tub(p, [tuple(SC + A3((sp[i][0], sp[i][1], 0))), tuple(SC + A3((sp[(i + 1) % 16][0], sp[(i + 1) % 16][1], 0)))], .0055, C_('#d8dade'), 1, 6, 1) for i in range(16)]; ex(p, 'dm_rim', SC)
# гирлянда вокруг шубы, пряжка, варежки-трофеи
p = P(); q = P(); pts = []; cols = ((1, .22, .10), (1, .70, .22), (.25, .55, 1))
for i in range(130): t = i / 129; a = .8 + t * 4.3 * math.pi; z_ = 1.98 - 1.36 * t; cy, rx, ry = rad_(z_); pts.append((rx * 1.0 * math.sin(a) + .022 * math.sin(a), cy - (ry + .022) * math.cos(a), z_ - .035 * abs(math.sin(a * 1.5))))
tub(p, pts, .0065, C_('#12201a'), 7, 6); ex(p, 'dm_wire', (0, 0, 1.5))
for g in range(3):
    q = P()
    for i in range(3 + g * 2, 128, 6): a = A3(pts[i]); o = a - A3((0, 0, a[2])); o = o / np.linalg.norm(o); ellip(q, tuple(a + o * .016), (.013, .013, .017), cols[g], None, 10, 7, 0, 0)
    ex(q, 'dm_g%d' % (g + 1), (0, 0, 1.5))
p = P(); cy, rx, ry = rad_(1.57); [box(p, c, s_, C_(BR), 1, .004) for c, s_ in (((-.05, cy - ry - .030, 1.57), (.016, .016, .11)), ((.05, cy - ry - .030, 1.57), (.016, .016, .11)), ((0, cy - ry - .030, 1.618), (.10, .016, .016)), ((0, cy - ry - .030, 1.522), (.10, .016, .016)))]
for i, (a, col) in enumerate(((-.62, '#a03028'), (-.80, '#2a4a7a'), (-.95, '#8a7a30'), (-1.13, '#5a2a5a'))): cy, rx, ry = rad_(1.42); b_ = A3((rx * math.sin(a) * 1.07, cy - ry * math.cos(a) * 1.07, 1.40 - .03 * (i % 2))); t_ = A3((rx * math.sin(a) * 1.05, cy - ry * math.cos(a) * 1.05, 1.54)); tub(p, [tuple(t_), tuple(b_)], .003, C_('#c9c0a8'), 6, 5); ellip(p, tuple(b_ - A3((0, 0, .05))), (.034, .020, .052), C_(col), (0, 0, a), 12, 8, 6, .02); ellip(p, tuple(b_ + A3((.030, 0, -.045))), (.013, .012, .024), C_(col), (0, .5, a), 8, 6, 6, .02)
ex(p, 'dm_bel', (0, 0, 1.55))
# раскрытый мешок для развязки
p = P(); X0 = 5.0; pr = [(.02, 0), (.36, .01), (.47, .10), (.52, .30), (.50, .55), (.44, .78), (.43, .90), (.475, .955), (.46, 1.0), (.40, .985), (.375, .90), (.385, .78), (.43, .52), (.44, .30), (.36, .10), (.02, .07)]; seg = 40; V, F, U, CC = [], [], [], []
for j, (r, z_) in enumerate(pr):
    for k in range(seg): a = 2 * math.pi * k / seg; w = 1 + .045 * math.sin(a * 5 + z_ * 6) + .03 * math.sin(a * 9 + 1.3 + z_ * 3); V.append((X0 + r * w * math.cos(a), r * w * math.sin(a), max(0, z_ + (.03 * math.sin(a * 3 + 1) + .02 * math.sin(a * 7)) * min(1, z_)))); U.append((k / seg * 5, j * .32)); d = 1 if j < 9 else .16; b_ = max(0, 1 - z_ / .5) * .7 if j < 9 else .5; CC.append(tuple((np.array(C_('#6d5636')) * (1 - b_) + np.array(C_('#2a0504')) * b_) * d * (.85 + .3 * ((k * 7 + j * 3) % 5) / 5)))
F = [(j * seg + k, j * seg + (k + 1) % seg, (j + 1) * seg + (k + 1) % seg, (j + 1) * seg + k) for j in range(len(pr) - 1) for k in range(seg)]; p.add(V, F, U, CC, 6); ex(p, 'dm_sk', (X0, 0, 0))
fin(S, 1024 if 'draft' in AR else 2048)
if 'pic' in AR:
    att(S, dict(dm_core='chest', dm_lamp='chest', dm_tu='head', dm_tl='jaw', dm_eL='head', dm_eR='head', dm_rL='head', dm_rR='head', dm_pis='foreR', dm_staff='handR', dm_star='handR', dm_rim='handR', dm_wire='spine', dm_g1='spine', dm_g2='spine', dm_g3='spine', dm_bel='spine')); pose(S, {'armR': (-.55, 0, 0), 'foreR': (-1.02, 0, 0), 'jaw': (.42, 0, 0), 'armL': (-.25, 0, .10), 'foreL': (-.5, 0, 0)})
    shots('frost', [((0, -6.2, 1.7), (0, 0, 1.35), 44), ((.55, -1.75, 2.42), (0, -.05, 2.36), 60), ((1.0, -2.6, 2.1), (.05, -.1, 1.95), 50)], (700, 900), 22, e=150, rim=120, exposure=.75)
