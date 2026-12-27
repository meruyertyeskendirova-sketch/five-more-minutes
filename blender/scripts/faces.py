"""Головы людей: череп, лицо, веки, уши, волосы. Начало координат — центр головы, лицо в -Y."""
from sc import *
def head(v, o=(0, 0, 0), s=1., age=0., male=1., nose=1., jaw=1., brow=1., cheek=1., lip=1., child=0., neck=.12, eye=1., ears=True, smile=0., nostril=True):
    """o — центр головы; age 0..1 — дряблость и складки; child 0..1 — детские пропорции"""
    o = A3(o); T = lambda x, y, z: o + A3((x, y, z)) * s; R = lambda *r: tuple(q * s for q in r) if len(r) > 1 else r[0] * s
    c = child; ez = lerp_(.012, -.004, c); jw = lerp_(1, .82, c) * jaw; jz = lerp_(-.072, -.058, c); fy = lerp_(0, .010, c)
    v.add(ell(T(0, .014, .045 + .004 * c), R(.0755, .0955, .0880 + .004 * c))).add(ell(T(0, -.018 + fy, -.008), R(.0640 + .004 * c, .0730, .096 - .014 * c)), k=R(.030))
    v.add(ell(T(0, -.026 + fy, jz), R(.050 * jw, .050, .036)), k=R(.034)).add(sph(T(0, -.066 + fy * 1.3, jz - .020 + .004 * c), R(.0165 * (.8 + .2 * male))), k=R(.026))
    if neck: v.add(cap(T(0, .016, jz + .01), T(0, .034, jz - neck), R(.050 * lerp_(1, .72, c) * (.86 + .14 * male)), R(.056 * lerp_(1, .72, c) * (.86 + .14 * male))), k=R(.022))
    v.add(mir(lambda k: ell(T(k * .046, -.050 + fy, -.006 + ez * .3), R(.021 * cheek, .019, .016))), k=R(.024))                      # скулы
    if c > .3: v.add(mir(lambda k: ell(T(k * .040, -.060 + fy, -.036), R(.022, .020, .021))), k=R(.026))                              # щёки ребёнка
    b = brow * (1 - .75 * c)
    if b > .1: v.add(mir(lambda k: path([T(k * .008, -.0855, .030), T(k * .030, -.0850, .037 - .002 * age), T(k * .052, -.066, .029)], [R(.0048 * b), R(.0066 * b), R(.0046 * b)], 6)), k=R(.016))
    v.sub(mir(lambda k: ell(T(k * .0315, -.095 + fy, ez), R(.0200, .0150, .0135 + .002 * age))), k=R(.014))                          # глазницы
    n = nose * (1 - .30 * c); nl = lerp_(1, .72, c)
    v.add(path([T(0, -.080 + fy, .030), T(0, -.092 + fy * .8, .012), T(0, -.1055 * lerp_(1, .955, c), -.010 * nl)], [R(.0066 * n), R(.0078 * n), R(.0100 * n)], 8), k=R(.012)).add(ell(T(0, -.108 * lerp_(1, .945, c), -.0155 * nl), R(.0118 * n, .0112 * n, .0102 * n)), k=R(.007)).add(mir(lambda k: ell(T(k * .0112 * n, -.0965 * lerp_(1, .96, c), -.0195 * nl), R(.0072 * n, .0092 * n, .0070 * n))), k=R(.005))
    if nostril: v.sub(mir(lambda k: ell(T(k * .0056 * n, -.1015 * lerp_(1, .955, c), -.0262 * nl), R(.0032 * n, .0048 * n, .0034 * n))), k=R(.003))
    mz = lerp_(-.0500, -.0415, c); my = -.0905 + fy * .9; w = .0215 * (1 - .18 * c)                                                    # рот
    v.add(ell(T(0, my + .012, mz), R(.030 * (1 - .1 * c), .018, .021)), k=R(.018))
    v.add([path([T(-w, my + .0055, mz + .001 + .004 * smile), T(-w * .4, my - .0058, mz + .0044), T(0, my - .0068, mz + .0036), T(w * .4, my - .0058, mz + .0044), T(w, my + .0055, mz + .001 + .004 * smile)], [R(.0024 * lip), R(.0042 * lip), R(.0040 * lip), R(.0042 * lip), R(.0024 * lip)], 12), path([T(-w * .9, my + .0052, mz - .0030 + .003 * smile), T(0, my - .0066, mz - .0066), T(w * .9, my + .0052, mz - .0030 + .003 * smile)], [R(.0026 * lip), R(.0056 * lip), R(.0026 * lip)], 10)], k=R(.0045))
    v.sub(path([T(-w * 1.06, my - .0006, mz - .0005 + .004 * smile), T(0, my - .0128, mz - .0012), T(w * 1.06, my - .0006, mz - .0005 + .004 * smile)], R(.0017), 12), k=R(.0028)); v.sub(cap(T(0, my - .013, mz + .010), T(0, my - .0145, mz + .017), R(.0022)), k=R(.005))
    if age > .05:                                                                                                                       # складки, мешки под глазами
        a = age; v.sub(mir(lambda k: path([T(k * .0165, -.0960, -.0140), T(k * .0270, -.0880, -.0330), T(k * .0310, -.0800, -.0560)], [R(.0016 * a), R(.0030 * a), R(.0020 * a)], 8)), k=R(.010)); v.sub(mir(lambda k: path([T(k * .0170, -.0850, ez - .0165), T(k * .0310, -.0850, ez - .0215), T(k * .0440, -.0760, ez - .0150)], R(.0022 * a), 8)), k=R(.007)); v.add(mir(lambda k: ell(T(k * .0300, -.0790, ez - .0140), R(.0130, .0070 * a, .0055))), k=R(.006))
        for z in (.052, .061, .070): v.sub(path([T(-.040, -.074, z - .003), T(-.015, -.0850, z + .001), T(.012, -.0855, z - .0005), T(.040, -.074, z - .002)], R(.0011 * a), 10), k=R(.0045))
        v.sub(mir(lambda k: [path([T(k * .0480, -.0690, ez + dz * .5), T(k * .0600, -.0560, ez + dz)], R(.0009 * a), 4) for dz in (-.010, -.001, .008)]), k=R(.004)); v.sub(mir(lambda k: cap(T(k * .0050, -.0900, .030), T(k * .0065, -.0880, .043), R(.0013 * a))), k=R(.005))
        v.sub(mir(lambda k: ell(T(k * .052, -.045, -.040), R(.014, .012, .020 * a))), k=R(.022))
    er = .0122 * eye; ey = -.0730 + fy * .75; E = [T(k * .0310, ey, ez) for k in (1, -1)]                                              # веки вокруг глазного яблока
    for k, e in zip((1, -1), E):
        L = sph(e, R(er + .0021)); up = ell(e + A3((0, -.0125, .0004)) * s, R(.0118 * eye * (1 + .06 * c), .0110, .0048 * (1 + .55 * c) * (1 - .16 * age)), (0, k * -.10, 0)); v.add(inter(L, neg(up)), k=R(.0032)); v.sub(ell(e, R(er * .985, er * .985, er * .985)), 0)
        v.sub(inter(sph(e, R(er + .0008)), ell(e + A3((0, -.0125, .0004)) * s, R(.0118 * eye, .0110, .0050 * (1 + .55 * c)), (0, k * -.10, 0))), 0)
    if ears:
        for k in (1, -1): p = T(k * .0745, .012, .0045); v.add(ell(p, R(.0058, .0165, .0270), (.16, k * -.10, k * .40)), k=R(.006)); v.sub(ell(p + A3((k * .0052, -.0030, .0030)) * s, R(.0042, .0100, .0185), (.16, k * -.10, k * .40)), k=R(.004)); v.add(ell(p + A3((k * -.0010, -.0045, -.0215)) * s, R(.0050, .0072, .0075)), k=R(.006))
    return dict(eyes=E, er=er * s, mouth=T(0, my - .006, mz), T=T)
def lerp_(a, b, t): return a + (b - a) * t
def skin(P, N, ao, o, s=1., tone='#c99b80', age=0., cold=0., old_spots=0., seed=0, lips='#a8655a'):
    """кожа: пятнистость, румянец, губы, тени"""
    q = (P - A3(o)) / s; c = base(P, tone); n1 = n3(P[:, 0], P[:, 1], P[:, 2], .045, seed, 3); n2 = n3(P[:, 0], P[:, 1], P[:, 2], .009, seed + 3, 2); c = c * (1 + .045 * n1 + .028 * n2)[:, None]; red = gauss(q, (0, -.108, -.014), (.018, .016, .016)) + .75 * sum(gauss(q, (k * .045, -.062, -.020), (.020, .03, .020)) for k in (1, -1)) + .6 * sum(gauss(q, (k * .080, .01, 0), (.012, .03, .035)) for k in (1, -1)); c = mixc(c, base(P, '#b4574a'), np.clip(red * (.24 + .45 * cold), 0, .8))
    eye = sum(gauss(q, (k * .031, -.085, .004), (.019, .02, .015)) for k in (1, -1)); c = mixc(c, base(P, '#7c5a56'), np.clip(eye * (.25 + .35 * age), 0, .7)); L = gauss(q, (0, -.099, -.0515), (.019, .010, .0085)); c = mixc(c, base(P, lips), np.clip(L * 1.15 - .15, 0, .75))
    if old_spots: sp = sst(1.35, 2.0, n3(P[:, 0], P[:, 1], P[:, 2], .016, seed + 9, 2)); c = mixc(c, base(P, '#8d6248'), sp * .42 * old_spots)
    return shade(np.clip(c, 0, 1), ao, .80, (1, .86, .80)), .52 + .08 * n2
def pores(seed=0, a=1.): return lambda x, y, z: (n3(x, y, z, .0042, seed + 20, 2) * .00006 + n3(x, y, z, .011, seed + 24, 2) * .00007) * a
def eyeballs(E, r, iris='#5a4632', seg=28, look=(0, 0)):
    """глазные яблоки с нарисованной радужкой (цвет вершин), центр E"""
    p = P()
    for e in E:
        V = []; C = []; U = []; F_ = []; n = 22; w = seg + 1; I_ = L_(iris); Wh = L_('#d9cfc4')
        for i in range(n + 1):
            t = math.pi * (i / n) ** 1.25
            for k in range(w): a = 2 * math.pi * k / seg; d = np.array((math.sin(t) * math.cos(a), -math.cos(t), math.sin(t) * math.sin(a))); b = 1 + .05 * math.exp(-(t / .42) ** 2); V.append(d * r * b); q = t; C.append((.004, .003, .003) if q < .20 else I_ * (.55 + 1.3 * (q - .20) / .26) if q < .46 else I_ * .22 if q < .52 else Wh * (1 - .25 * min(1, (q - .5))) * np.array((1, .93, .90)) ** min(1, q)); U.append((0, 0))
        for i in range(n):
            for k in range(seg): a = i * w + k; F_.append((a, a + w, a + w + 1, a + 1))
        p.add(V, F_, U, np.array(C), 0, Matrix.Translation(Vector([float(x) for x in e])) @ Rm(look[1], 0, look[0]))
    return p
def hairy(wl=.010, an=(1, 1, 6), a=.0016, seed=40): return lambda x, y, z: n3(x, y, z, wl, seed, 2, .6, an) * a
