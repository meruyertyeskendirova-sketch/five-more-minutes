"""Лица без пакетов: Тёма (под чужим пакетом), Соня (спит, потом откроет глаза), Марк в четырнадцать лет. Садятся на туловище куклы из people.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
AR = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
S = begin('kids'); S.angle = 80; S.margin = .0014; S.unlap = 6; rnd = np.random.default_rng(9); C_ = lambda h: L_(h) if isinstance(h, str) else h; MT = lambda c: Matrix.Translation(Vector([float(q) for q in c]))
blood = lambda P, sd: mixc(base(P, '#5a0c0a'), base(P, '#250404'), sst(-.6, 1, n3(*P.T, .02, sd, 2)))
W_ = [('T', 0.0, .93, 1.0, '#d3b09c', '#9d6560', '#4c3a2c'), ('S', 1.0, .91, 1.0, '#dcb298', '#b56259', '#5a4330'), ('M', 2.0, 1.0, .42, '#d6a98c', '#a8625a', '#4a4236')]
A_ = {}
for k, (n, X, s, ch, tone, lips, iris) in enumerate(W_):
    O = A3((X, 0, 1.0)); S.bone('h' + n, (X, .012, .905), (X, .012, 1.02)); S.bone('j' + n, (X, -.004 * s, 1.0 - .012 * s), (X, -.07, .95), 'h' + n); q = lambda P, O=O, s=s: (P - O) / s
    v = Vol(tuple(O + A3((-.105, -.130, -.215))), tuple(O + A3((.105, .125, .150))), .0015); hi = head(v, tuple(O), s, age=0, male=0 if n == 'S' else .25, child=ch, neck=.11, eye=1.34 if n != 'M' else 1.12, nose=.70 if n != 'M' else .90, jaw=.92 if n != 'M' else 1, lip=1.0 if n == 'S' else .90, brow=0, smile=.3 if n == 'S' else 0); T = hi['T']; A_[n] = hi
    if n != 'M': v.add(mir(lambda j: ell(T(j * .0430, -.0480, -.0330), tuple(z * s for z in (.0265, .0250, .0255)))), k=.030 * s).add(ell(T(0, -.030, .078), tuple(z * s for z in (.052, .050, .046))), k=.030 * s)
    jw = lambda P, q=q, n=n: {'j' + n: sst(-.040, -.052, q(P)[:, 2]) * sst(.030, -.030, q(P)[:, 1]) * sst(-.150, -.105, q(P)[:, 2])}
    def pf(P, N, a, O=O, s=s, tone=tone, lips=lips, n=n, k=k):
        c, r = skin(P, N, a, O, s, tone, age=.55 if n == 'T' else .12, cold=.10 if n == 'T' else .30, seed=k * 7, lips=lips); g = (P - O) / s
        if n == 'T':
            e = sum(gauss(g, (j * .031, -.083, -.013), (.017, .02, .009)) for j in (1, -1)); c = mixc(c, base(P, '#6a4a5a'), np.clip(e * .62, 0, .62)); vn = np.exp(-(n3(*g.T, .026, 11, 2) / .05) ** 2) * sum(gauss(g, (j * .058, -.045, .030), (.02, .03, .028)) for j in (1, -1)); c = mixc(c, base(P, '#6a7aa0'), vn * .30)
            b = np.exp(-((g[:, 0] - .0125 - .10 * np.clip(-.044 - g[:, 2], 0, 1) - .0016 * np.sin(g[:, 2] * 420)) / (.0020 + .02 * np.clip(-.060 - g[:, 2], 0, 1))) ** 2) * sst(-.040, -.046, g[:, 2]) * sst(-.084, -.060, g[:, 2]) * (g[:, 1] < -.05); c = mixc(c, blood(P, 13), np.clip(b, 0, 1) * .88); c = mixc(c, blood(P, 14), np.clip(gauss(g, (.006, -.098, -.046), (.012, .008, .004)) * .8, 0, .7))
        zb = .0300 + .0045 * np.sin(np.clip((np.abs(g[:, 0]) - .012) / .042, 0, 1) * 2.6) + (.004 if n != 'M' else 0); w = sst(.010, .018, np.abs(g[:, 0])) * sst(.056, .044, np.abs(g[:, 0])) * (g[:, 1] < -.03); bw = np.exp(-((g[:, 2] - zb) / (.0024 if n != 'S' else .0018)) ** 2) * w * (.75 + .25 * n3(*g.T, .004, 19, 1, an=(3, 1, .8))); c = mixc(c, base(P, {'T': '#2b1d15', 'S': '#4a3020', 'M': '#23180f'}[n]), np.clip(bw * 1.25, 0, 1) * .92)
        if n == 'M': f = sst(1.5, 2.1, n3(*g.T, .0060, 15, 1)) * (gauss(g, (0, -.09, -.004), (.045, .03, .014))); c = mixc(c, base(P, '#a8704c'), f * .28)
        return c, r, 0
    S.part('skin' + n, v, 4600, pf, ['h' + n], .02, 1.5, pores(k), jw)
    # волосы
    v = Vol(tuple(O + A3((-.125, -.135, -.140 if n == 'M' else -.09))), tuple(O + A3((.125, .140, .165))), .0019); E = lambda a, b, c, r: ell(T(a, b, c), tuple(j * s for j in r))
    if n == 'T':
        v.add(E(0, .020, .052, (.0835, .1015, .0935))).sub(E(0, -.080, -.010, (.0960, .0880, .0640)), k=.006).sub(E(0, .010, -.075, (.12, .13, .070)), k=.010)
        for i in range(26): a = (i - 12.5) / 12.5 * 1.35; x0, y0 = .070 * math.sin(a), .010 - .088 * math.cos(a); v.add(path([T(x0 * .75, y0 * .72, .120), T(x0 * 1.02, y0 * 1.02 - .004, .088), T(x0 * 1.06 + rnd.uniform(-.006, .006), y0 * 1.05 - .004, .052 + rnd.uniform(-.008, .012) + .012 * abs(math.sin(a)))], [.0110, .0085, .0018], 8), k=.004)
        for j in (1, -1): v.add(path([T(j * .078, -.004, .040), T(j * .079, -.008, .012), T(j * .077, -.012, -.010)], [.010, .008, .002], 6), k=.006)
    elif n == 'S':
        v.add(E(0, .018, .052, (.0880, .1060, .0960))).sub(E(0, -.086, -.012, (.0960, .0840, .0640)), k=.006).sub(E(0, .000, -.090, (.12, .13, .070)), k=.010)
        for i in range(22): a = (i - 10.5) / 10.5 * 1.0; x0, y0 = .074 * math.sin(a), .010 - .094 * math.cos(a); v.add(path([T(x0 * .75, y0 * .74, .122), T(x0 * 1.02, y0 * 1.03, .086), T(x0 * 1.03, y0 * 1.04 + .003, .049 + .010 * abs(math.sin(a)))], [.0125, .0100, .0045], 8), k=.006)
        v.add(mir(lambda j: path([T(j * .060, -.040, .070), T(j * .080, -.010, .030), T(j * .086, .024, -.004)], [.020 * s, .020 * s, .018 * s], 8)), k=.012)
    else:   # стрижка «под горшок»
        v.add(E(0, .016, .050, (.0930, .1090, .0960))).add(E(0, .024, .010, (.0890, .0980, .0560)), k=.012).sub(E(0, -.100, -.030, (.0980, .0860, .0660)), k=.005).sub(E(0, -.010, -.075, (.13, .15, .050)), k=.006)
        for i in range(30): a = (i - 14.5) / 14.5 * 1.15; x0, y0 = .080 * math.sin(a), .012 - .100 * math.cos(a); v.add(path([T(x0 * .8, y0 * .82, .110), T(x0 * 1.0, y0 * 1.03, .070), T(x0 * 1.02 + rnd.uniform(-.004, .004), y0 * 1.02, .030 + rnd.uniform(-.006, .006))], [.011, .0085, .0025], 8), k=.005)
    st = (1, 1, 5); v.disp(lambda x, y, z: n3(x, y, z, .016, 31 + k, 1, an=st) * .0019 + n3(x, y, z, .007, 33 + k, 1, an=st) * .0005)
    hc = {'T': ('#2b1d15', '#5a3e2a'), 'S': ('#3c2616', '#7a5232'), 'M': ('#23180f', '#523823')}[n]
    def ph(P, N, a, hc=hc, k=k): t = n3(*P.T, .006, 35 + k, 2, an=(1, 1, 7)); m = n3(*P.T, .04, 37 + k, 2); return shade(mixc(base(P, hc[0]), base(P, hc[1]), sst(-1.0, 1.7, t + .5 * m)), np.maximum(a, .3), .9), .62, 0
    S.part('hair' + n, v, 3800, ph, ['h' + n], .02, 1.15, hairy(.0040, (1, 1, 8), .0005, 41 + k))
o = None
for (n, X, s, ch, tone, lips, iris) in W_:
    hi = A_[n]; c = hi['eyes'][0] * .5 + hi['eyes'][1] * .5; ex(eyeballs(hi['eyes'], hi['er'] * .985, iris), 'kd_e' + n, c)
    for j, e in enumerate(hi['eyes']):
        p = P(); r = hi['er'] + .0019 * s; prof = [(r * math.sin(t), r * math.cos(t)) for t in np.linspace(math.radians(84), .02, 10)]; lathe(p, prof, np.array(C_(tone)) * (.80, .68, .66), 4, 20, MT(e) @ Rm(math.pi / 2)); tub(p, [tuple(e + A3((r * 1.01 * math.sin(a), -r * 1.01 * math.cos(a) * .30 - r * .10, -r * .90 * math.cos(a)))) for a in np.linspace(-1.2, 1.2, 9)], .0006, C_('#1a100c'), 4, 5); ex(p, 'kd_l%s%d' % (n, j), e)
    ey = [] ; p = P()
    for e in hi['eyes']:   # ресницы верхние
        for i in range(9): u = (i - 4) * .0024; b = e + A3((u, -hi['er'] * .98 + abs(u) * .4, hi['er'] * .42 - abs(u) * .35)); tub(p, [tuple(b), tuple(b + A3((u * .35, -.0048, .0022)))], .00035, C_('#1a100c'), 4, 3, 2)
    ex(p, 'kd_y' + n, c)
# косы и банты Сони, браслет Тёмы
O = A3((1.0, 0, 1.0)); p = P()
for s in (-1, 1):
    pts = bez([tuple(O + A3(q)) for q in ((s * .078, .030, .000), (s * .100, .026, -.050), (s * .108, -.010, -.130), (s * .100, -.040, -.215))], 34); V, F, U = twist_rope(pts, .0175, 3, .055, 8); p.add(V, F, U, C_('#4c3120'), 6); V, F, U = twist_rope(pts, .0150, 3, .055, 6); p.add(V, F, U, C_('#6a4629'), 6)
    b = O + A3((s * .101, -.036, -.200)); [ellip(p, tuple(b + A3((j * .030, -.006, .004))), (.034, .012, .022), C_('#e6e3dc'), (0, j * .5, 0), 12, 8, 6, .05) for j in (-1, 1)]; ellip(p, tuple(b), (.011, .013, .011), C_('#d6d2c8'), None, 10, 7, 6, 0); [tub(p, bez([tuple(b), tuple(b + A3((j * .012, -.006, -.030))), tuple(b + A3((j * .020, -.004, -.062)))], 6), .0055, C_('#e6e3dc'), 6, 5) for j in (-1, 1)]
ex(p, 'kd_br', O); p = P(); lathe(p, [(.0265, -.008), (.0280, -.008), (.0280, .008), (.0265, .008)], C_('#dfe6ea'), 4, 26); box(p, (0, -.0290, 0), (.030, .003, .013), C_('#f2f2ee'), 4, .001); ex(p, 'kd_band', (0, 0, 0))
fin(S, 2048, .02)
if 'pic' in AR:
    A = {}; [A.update({'kd_e' + n: 'h' + n, 'kd_y' + n: 'h' + n}) for n in 'TSM']; A['kd_br'] = 'hS'; att(S, A)
    for n in 'TM':
        for j in (0, 1): q = bpy.data.objects['kd_l%s%d' % (n, j)]; q.rotation_euler = (math.radians(-122), 0, 0)
    shots('kids', [((0.10, -.62, 1.02), (0, 0, .985), 62), ((1.10, -.62, 1.02), (1, 0, .97), 62), ((2.12, -.62, 1.02), (2, 0, .985), 62), ((.45, -.45, 1.04), (0, 0, .985), 62), ((1.45, -.45, 1.04), (1, 0, .97), 62), ((2.5, .55, 1.06), (2, 0, .985), 62)], (520, 600), 40, e=9, rim=7, exposure=1.0)
