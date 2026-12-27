"""Люди с пакетами на головах, манекены, Соня (с пакетом и в маске зайца), плюшевый заяц с номерком."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def loft(p, rings, col, seg=22, m=0, folds=0.0, fk=5, M=None, cap=True, ts=.25, ph=None):
    """rings: (центр xyz, rx, ry, степень) — поперечники одежды"""
    V = []; U = []; F = []; s = 0; ph = rng.uniform(0, 6.28, 4) if ph is None else ph; C = []; col = np.asarray(col, float)
    for i, (c, rx, ry, e) in enumerate(rings):
        if i: s += np.linalg.norm(np.array(c) - np.array(rings[i - 1][0]))
        for k in range(seg + 1):
            a = 2 * math.pi * k / seg; x, y = math.cos(a), math.sin(a); f = 1 + folds * (math.sin(fk * a + ph[0] + s * 3) * .6 + math.sin((fk * 2 + 1) * a + ph[1] - s * 5) * .4) * min(1, i / 2); V.append((c[0] + rx * f * np.sign(x) * abs(x) ** e, c[1] + ry * f * np.sign(y) * abs(y) ** e, c[2])); U.append((k / seg * 2 * math.pi * (rx + ry) / 2 / ts, s / ts)); C.append(col if col.ndim == 1 else col[min(i, len(col) - 1)])
    w = seg + 1; up = rings[-1][0][2] > rings[0][0][2]
    for i in range(len(rings) - 1):
        for k in range(seg): a = i * w + k; f = (a, a + 1, a + w + 1, a + w); F.append(f if up else f[::-1])
    if cap:
        for i, r in ((0, up), (len(rings) - 1, not up)): f = tuple(i * w + k for k in range(seg)); F.append(f[::-1] if r else f)
    p.add(V, F, U, np.array(C), m, M)
def limb(p, pts, rad, col, m=0, seg=12, n=16, wr=.0, ts=.25):
    """рукав/штанина: трубка вдоль пути с заломами"""
    Q = bez(pts, n); t = np.linspace(0, 1, len(Q)); r = np.interp(t, np.linspace(0, 1, len(rad)), rad); r = r * (1 + wr * np.sin(t * 46 + rng.uniform(0, 6)) * np.exp(-((t - .5) / .22) ** 2)); V, F, U = tube(Q, r, seg, uvs=(2 * math.pi * r.mean() / ts, 1 / ts)); p.add(V, F, U, col, m)
def hand(p, M, col, s=1.0, curl=.5, fine=False):
    q = P(); ellip(q, (0, 0, -.045), (.040, .017, .050), col, seg=10, ring=7, nz=0)
    if fine: tub(q, [(0, 0, .055), (0, 0, .015), (0, -.001, -.030)], .0245, col, 0, 9, 3)                          # запястье уходит в рукав
    for i, x in enumerate((-.028, -.009, .010, .028)): l = (.062, .074, .070, .055)[i]; tub(q, [(x, 0, -.082), (x * 1.05, -.010 * curl * 2, -.082 - l * .55), (x * 1.0, -.040 * curl * 1.6, -.082 - l * .95)], .0095, col, 0, 6, 6); fine and ellip(q, (x * 1.0, -.040 * curl * 1.6, -.082 - l * .95), (.0097, .0097, .0105), col, seg=7, ring=5, nz=0)
    tub(q, [(.036, -.004, -.030), (.056, -.016, -.062), (.052, -.028, -.088)], .0105, col, 0, 6, 6); fine and ellip(q, (.052, -.028, -.088), (.0107, .0107, .0115), col, seg=7, ring=5, nz=0); p.merge(q, M @ Matrix.Scale(s, 4))
def shoes(p, x, y, col, s=1.0, heel=.02, boot=0.0):
    ellip(p, (x, y - .055 * s, .045 * s), (.047 * s, .125 * s, .045 * s), col, seg=14, ring=9, nz=0, flat=.75); box(p, (x, y - .05 * s, .010), (.088 * s, .25 * s, .020), np.array(col) * .3, 0, .006); 
    if boot: loft(p, [((x, y + .02, .03), .048, .055, .9), ((x, y + .015, .10), .046, .052, .9), ((x, y + .01, boot), .058, .060, .95), ((x, y + .01, boot + .01), .050, .052, .95)], col, 14)
def bag(p, M, cell, w=.31, d=.23, h=.42, seed=0, tilt=0, dens=1):
    """пакет на голове; cell — номер рисунка в атласе (3x2), последняя ячейка — чистая бумага"""
    r = np.random.default_rng(100 + seed); H = facets(64, 128, 46, 200 + seed) * .0075 + facets(128, 256, 200, 300 + seed)[::2, ::2] * .0028; nx, ns, nz = 14 * dens, 7 * dens, 16 * dens; ring = [('f', i / nx) for i in range(nx + 1)] + [('r', i / ns) for i in range(ns + 1)] + [('b', i / nx) for i in range(nx + 1)] + [('l', i / ns) for i in range(ns + 1)]; V = []; U = []; F = []; cx, cy = cell % 3, 1 - cell // 3; n = len(ring); P_ = 2 * (w + d); off = {'f': 0, 'r': w, 'b': w + d, 'l': 2 * w + d}
    for j in range(nz + 1):
        t = j / nz; ww = w * (1 + .10 * (1 - t) ** 3); dd = d * (1 + .16 * (1 - t) ** 3)
        for q, s in ring:
            ln = w if q in 'fb' else d; k = float(samp(H, (off[q] + s * ln) / P_, t)); e = math.sin(math.pi * s); bl = .010 * e * math.sin(math.pi * t)
            if q == 'f': v = (-ww / 2 + ww * s, -dd / 2 - bl - k, h * t)
            elif q == 'b': v = (ww / 2 - ww * s, dd / 2 + bl + k, h * t)
            else: fo = .030 * (1 - abs(2 * s - 1)) * (.4 + t); g = 1 if q == 'r' else -1; v = (g * (ww / 2 - fo + k), (-dd / 2 + dd * s) * g, h * t)
            v = (v[0], v[1], v[2] + (.010 * math.sin(7 * (off[q] + s * ln) / P_ * 6.28 + seed) - .006 * (len(V) % 2) if j == 0 else 0)); V.append(v); u, vv = (s, t) if q == 'f' else (.04 + .92 * s, .04 + .92 * t); c = (cx, cy) if q == 'f' else (2, 0); U.append(((c[0] + .004 + u * .992) / 3, (c[1] + .004 + vv * .992) / 2))
    for j in range(nz):
        for i in range(n - 1):
            if i in (nx, nx + ns + 1, 2 * nx + ns + 2): continue
            a = j * n + i; F.append((a, a + 1, a + n + 1, a + n))
    b = len(V); top = [j for j in range(n)]; V += [V[nz * n + i] for i in range(n)]; U += [((2 + .1 + .8 * (V[b + i][0] / w + .5)) / 3, (.1 + .8 * (V[b + i][1] / d + .5)) / 2) for i in range(n)]; c = len(V); V.append((0, 0, h - .014)); U.append((2.5 / 3, .25))
    for i in range(n): F.append((b + i, b + (i + 1) % n, c))
    p.add(V, F, U, (1, 1, 1), 1, M)
SK = L_('#c9977a')
def person(kind, seed, dens=1):
    p = P(); p.pt = .5; r = np.random.default_rng(seed); g = lambda *c: L_(c[r.integers(len(c))]); hd = 1.42; cell = int(r.integers(4)); sg = 16 if dens == 1 else 10
    if kind == 'child':
        c = g('#b03a48', '#3f6fa3', '#d0a23c', '#4d8a62'); t = g('#3b4660', '#5b4636'); loft(p, [((0, .0, .42), .135, .105, .9), ((0, 0, .55), .128, .098, .9), ((0, 0, .75), .125, .09, .9), ((0, .0, .86), .105, .075, .9), ((0, 0, .90), .05, .05, 1)], c, sg, folds=.05)
        for s in (-1, 1): p.pt = .1 if s > 0 else .2; limb(p, [(s * .06, 0, .46), (s * .065, -.01, .25), (s * .065, .005, .05)], [.065, .052, .050], t, wr=.06, seg=10); shoes(p, s * .066, 0, g('#6b2a24', '#2b2b33'), .72); p.pt = .3 if s > 0 else .4; limb(p, [(s * .11, 0, .84), (s * .165, .01, .68), (s * .160, -.03, .50)], [.048, .042, .036], c, wr=.08, seg=9); hand(p, Matrix.Translation((s * .160, -.032, .50)) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if s < 0 else Matrix()), SK, .72)
        p.pt = .5; ellip(p, (0, .12, .70), (.11, .06, .14), g('#7a3f8a', '#2f6a5a', '#c0622d'), seg=12, ring=8); p.pt = .6; bag(p, Matrix.Translation((0, 0, .84)) @ Rm(r.uniform(-.08, .02), r.uniform(-.06, .06), r.uniform(-.2, .2)), cell, .27, .21, .36, seed); return p
    sk = kind == 'woman'; c = {'man': g('#2c3038', '#3b3128', '#4a4a46', '#25302c'), 'woman': g('#7c2f3c', '#3d5a78', '#8a6a3c', '#5a3a63'), 'worker': g('#2f4a72', '#3b5a44'), 'guard': L_('#2a3140'), 'young': g('#33383f', '#5b2e2e', '#2f4d45')}[kind]; t = g('#24262b', '#2f3440', '#3d342b')
    lo = {'man': .52, 'woman': .60, 'worker': .82, 'guard': .84, 'young': .84}[kind]; w = .92 if sk else 1.0; q = [((0, .01, lo), (.225 if lo < .7 else .185) * w, (.165 if lo < .7 else .125) * w, .92), ((0, .01, lo + .10), (.212 if lo < .7 else .186) * w, .150 * w if lo < .7 else .126 * w, .92), ((0, 0, .98), .178 * w, .125 * w, .92), ((0, -.005, 1.14), .182 * w, .122 * w, .9), ((0, 0, 1.27), .192 * w, .116 * w, .92), ((0, .005, 1.355), .170 * w, .098 * w, .95), ((0, .01, 1.42), .105 * w, .078 * w, 1), ((0, .01, 1.48), .066, .066, 1), ((0, 0, 1.54), .058, .062, 1)]
    if kind == 'woman':                                                       # пуховик: стёганые валики
        z = np.linspace(lo, 1.40, 19 if dens == 1 else 10); zz = [x[0][2] for x in q]; q2 = [((0, .005, a), np.interp(a, zz, [x[1] for x in q]) * (1 + (.055 if i % 2 else -.02)), np.interp(a, zz, [x[2] for x in q]) * (1 + (.075 if i % 2 else -.02)), .92) for i, a in enumerate(z)]; q = q2 + q[-3:]
    loft(p, q, c, sg + 6, folds=.035 if not sk else .01)
    for s in (-1, 1):
        p.pt = .1 if s > 0 else .2
        if kind == 'woman': limb(p, [(s * .085, 0, lo + .05), (s * .082, 0, .42), (s * .080, .01, .10)], [.080, .056, .042], L_('#3a2f33'), seg=sg - 5); shoes(p, s * .082, 0, L_('#2a1c18'), .92, boot=.36)
        else: limb(p, [(s * .090, 0, max(lo + .04, .60)), (s * .098, -.012, .48), (s * .100, .010, .07)], [.098, .080, .076], t, wr=.05, seg=sg - 4); shoes(p, s * .100, -.005, g('#1d1815', '#3a2519') if kind != 'young' else L_('#cfcabc'), 1.0)
        p.pt = .3 if s > 0 else .4; a = r.uniform(-.03, .03); limb(p, [(s * .150 * w, .005, 1.352), (s * .226 * w, .012, 1.265), (s * .268 * w, .012 + a, 1.08), (s * .262 * w, -.045 + a, .86)], [.058, .072, .062, .052] if not sk else [.062, .080, .072, .056], c * .96, wr=.07 if not sk else .10, seg=sg - 5); hand(p, Matrix.Translation((s * .262 * w, -.048 + a, .865)) @ Rm(-.15) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if s < 0 else Matrix()), SK, 1.0)
    p.pt = .5
    if kind in ('man', 'guard', 'worker'):
        loft(p, [((0, -.004, 1.30), .100, .112, 1), ((0, .0, 1.42), .098, .090, 1), ((0, .01, 1.50), .075, .078, 1)], L_('#d8d2c4') if kind == 'guard' else g('#7a2f2f', '#8a8478', '#3f5570'), 14); 
        for k in range(4): ellip(p, (.012, -.128 - .010 * (1 - k * .25), .78 + k * .14), (.011, .005, .011), (.03, .03, .03), seg=8, ring=4, nz=0)
    if kind == 'guard': box(p, (.09, -.118, 1.26), (.09, .012, .055), L_('#c9a93f'), 0, .003); box(p, (0, -.002, .985), (.39, .27, .045), (.03, .025, .02), 0, .01)
    if kind == 'young': ellip(p, (0, .085, 1.44), (.13, .075, .09), c * .9, seg=14, ring=8); p.pt = .3; limb(p, [(.262, -.05, .80), (.24, -.30, 1.05), (.20, -.55, 1.30)], [.007, .007], (.1, .1, .1), seg=6); box(p, (.20, -.56, 1.34), (.08, .012, .15), (.02, .02, .025), 0, .004)
    if kind == 'woman': p.pt = .3; limb(p, [(.17, -.02, 1.38), (.25, .02, 1.10), (.27, .02, .82)], [.008, .008], (.05, .03, .03), seg=5); box(p, (.30, .02, .72), (.09, .26, .20), g('#5a1f22', '#2a2320'), 0, .02)
    p.pt = .6; bag(p, Matrix.Translation((0, 0, hd)) @ Rm(r.uniform(-.10, .02), r.uniform(-.05, .05), r.uniform(-.2, .2)), cell, seed=seed)
    if kind == 'guard': lathe(p, [(.001, .075), (.15, .07), (.165, .05), (.125, .01), (.125, -.02), (.001, -.02)], L_('#232a38'), 0, 22, Matrix.Translation((0, 0, hd + .43)) @ Rm(-.08)); ellip(p, (0, -.15, hd + .415), (.10, .075, .008), (.02, .02, .02), (.25, 0, 0), 14, 5, nz=0)
    return p
def mannequin(pose):
    """безликий манекен на подставке"""
    p = P(); c = L_('#cfc6b6'); loft(p, [((0, 0, .92), .150, .105, .95), ((0, 0, 1.02), .125, .090, 1), ((0, 0, 1.12), .118, .085, 1), ((0, -.01, 1.28), .160, .105, .95), ((0, 0, 1.40), .165, .080, .92), ((0, 0, 1.455), .07, .06, 1), ((0, 0, 1.54), .048, .050, 1)], c, 20, 4, ts=1); ellip(p, (0, -.012, 1.66), (.078, .098, .122), c, seg=20, ring=14, m=4, nz=0)
    A = {0: [(.262, 0, 1.12), (.262, -.05, .88)], 1: [(.30, .02, 1.14), (.18, -.07, 1.00)], 2: [(.33, -.08, 1.18), (.42, -.30, 1.30)]}
    for s in (-1, 1):
        limb(p, [(s * .075, 0, .96), (s * .085, -.01, .52), (s * .085, .015, .10)], [.082, .055, .038], c, 4, seg=14, ts=1); ellip(p, (s * .085, -.04, .045), (.036, .105, .042), c, seg=12, ring=8, m=4, nz=0); a = A[(pose + (s > 0)) % 3]; limb(p, [(s * .165, 0, 1.375)] + [(s * x, y, z) for x, y, z in a], [.050, .040, .030], c, 4, seg=12, ts=1); e = Vector((s * a[1][0], a[1][1], a[1][2])); d = (e - Vector((s * a[0][0], a[0][1], a[0][2]))).normalized(); hand(p, Matrix.Translation(e) @ (-d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ (Matrix.Scale(-1, 4, (1, 0, 0)) if s < 0 else Matrix()), c, .95, .1); p.M = [4 if k == 0 else k for k in p.M]
    lathe(p, [(.001, 0), (.19, 0), (.19, .012), (.18, .02), (.001, .02)], (.35, .35, .36), 0, 28)
    if pose != 1: k = L_(['#6d2230', '#2d4a5f', '#8f7a3a'][pose]); loft(p, [((0, 0, .46), .235, .185, .95), ((0, 0, .70), .195, .150, .95), ((0, 0, .98), .150, .108, .95), ((0, 0, 1.12), .128, .096, 1), ((0, -.012, 1.29), .172, .116, .95), ((0, 0, 1.385), .150, .085, .92)], k, 26, folds=.07, fk=7, cap=False)
    else: k = L_('#39404a'); loft(p, [((0, 0, .80), .205, .150, .92), ((0, 0, 1.02), .160, .115, .92), ((0, -.01, 1.28), .195, .125, .9), ((0, 0, 1.39), .180, .095, .85), ((0, 0, 1.45), .090, .075, 1)], k, 24, folds=.03)
    return p
WH = L_('#e6e0d2')
def sonya(part):
    p = P(); dr = L_('#ece6da')
    if part == 'body':
        loft(p, [((0, 0, .30), .235, .215, 1), ((0, 0, .36), .205, .185, 1), ((0, 0, .50), .140, .125, 1), ((0, 0, .60), .098, .082, .95), ((0, 0, .72), .108, .084, .95), ((0, 0, .82), .098, .070, .92), ((0, 0, .865), .050, .046, 1), ((0, 0, .92), .038, .040, 1)], dr, 34, folds=.13, fk=9)
        for zz, rr, rn in ((.30, .235, 70), (.655, .102, 34)):                    # мишура
            for i in range(rn * 3): a = rng.uniform(0, 6.28); d = np.array((math.cos(a), math.sin(a) * .9, 0)); o = d * rr + (0, 0, zz + rng.uniform(-.012, .012)); e = o + (d + rng.normal(size=3) * .8) * .026; V, F, U = tube([o, (o + e) / 2, e], [.0016, .0016, .0004], 3, cap=False); p.add(V, F, U, (.75, .77, .82) if i % 4 else (.75, .2, .2), 0)
        for s in (-1, 1): limb(p, [(s * .052, 0, .40), (s * .055, -.006, .22), (s * .055, .004, .05)], [.050, .038, .031], WH, seg=12); shoes(p, s * .056, .0, L_('#a3231f'), .62); 
        for k in range(3): ellip(p, (0, -.088, .66 + k * .055), (.018, .012, .018), L_('#e9b4bd'), seg=10, ring=6)
    if part in ('armL', 'armR'):
        s = 1 if part == 'armL' else -1; limb(p, [(0, 0, .01), (s * .018, .004, -.05), (s * .034, .006, -.17), (s * .036, -.022, -.31)], [.044, .042, .033, .029], dr, wr=.06, seg=12); hand(p, Matrix.Translation((s * .036, -.024, -.305)) @ (Matrix.Scale(-1, 4, (1, 0, 0)) if s < 0 else Matrix()), L_('#dcb39a'), .62); tub(p, [(s * .036 + .03 * math.cos(a), -.022 + .03 * math.sin(a), -.30) for a in np.linspace(0, 6.28, 9)], .007, (.75, .77, .82), 0, 5, 20)
    if part == 'bag':
        bag(p, Matrix.Translation((0, 0, -.05)), 4, .29, .23, .37, 77, dens=2)
        for s in (-1, 1):                                                        # бумажные уши, приклеенные скотчем
            q = P(); n = 12; V = []; U = []; F = []
            for sd in (0, 1):
                for i in range(n + 1): t = i / n; w = .045 * math.sin(math.pi * (.12 + .88 * t) ** .8) ** .7 if t < 1 else .002; [(V.append((k * w, -.0015 * (1 - 2 * sd) - .02 * t * t + .012 * (1 - k * k), .27 * t)), U.append(((2 + .5 + k * .3) / 3, (.1 + t * .8) / 2))) for k in (-1, 0, 1)]
            for sd in (0, 1):
                b = sd * 3 * (n + 1)
                for i in range(n):
                    for k in range(2): a = b + i * 3 + k; f = (a, a + 1, a + 4, a + 3); F.append(f if sd == 0 else f[::-1])
            q.add(V, F, U, (1, 1, 1), 1); V2 = [(x * .55, y - .003, .03 + z * .78) for x, y, z in V[:3 * (n + 1)]]; q.add(V2, [f for f in F[:2 * n]], U[:3 * (n + 1)], L_('#d98a98'), 1); p.merge(q, Matrix.Translation((s * .075, -.02, .295)) @ Rm(.05 if s > 0 else -.25, s * .16 + (.35 if s < 0 else 0), 0))
    if part == 'head':                                                         # живая Соня в маске (для кассеты)
        ellip(p, (0, 0, .12), (.078, .090, .105), L_('#dcb39a'), seg=22, ring=16, nz=0); ellip(p, (0, .016, .145), (.090, .096, .100), L_('#5a3a22'), seg=26, ring=18, nz=.03)
        for s in (-1, 1): V, F, U = twist_rope(bez([(s * .082, .03, .13), (s * .115, .02, .06), (s * .12, -.015, -.06), (s * .115, -.03, -.13)], 30), .022, 3, .07, 7); p.add(V, F, U, L_('#5a3a22'), 0); [ellip(p, (s * .090 + k * .045, .035, .165), (.050, .020, .034), (.92, .92, .95), (0, k * .5, 0), 12, 8) for k in (-1, 1)]
        n = 18; V = []; U = []; F = []
        for j in range(n + 1):
            for i in range(n + 1): a = (i / n - .5) * 2; b = (j / n - .5) * 2; x = a * .100; z = .118 + b * .105; rr = math.sqrt(max(0, 1 - .52 * a * a * b * b)); V.append((x * rr, -.098 + .055 * a * a - .012 * (1 - a * a) * (1 - b * b), z)); U.append((i / n, j / n))
        for j in range(n):
            for i in range(n): a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
        p.add(V, F, U, (1, 1, 1), 2)
        for s in (-1, 1): n = 10; V = []; F = []; [V.append((s * .045 + k * .030 * math.sin(math.pi * min(1, .15 + .85 * i / n)) ** .6 * (1 if i < n else .1) + s * .02 * i / n, -.095 - .01 * i / n, .205 + .17 * i / n)) for i in range(n + 1) for k in (-1, 0, 1)]; [F.append((i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3)) for i in range(n) for k in range(2)]; p.add(V, F, [(0.5, .97)] * len(V), (1, 1, 1), 2); p.add([(x * .55 + s * .024, y - .002, .03 + z * .87) for x, y, z in V], F, [(.03, .97)] * len(V), L_('#e79aa8'), 2)
    return p
def bunny():
    """плюшевый заяц с номерком № 5"""
    import importlib; hv = importlib.import_module('hvataika'); p = hv.toy('bunny', L_('#e2dccf'), L_('#d99aa8')); lathe(p, [(.001, -.003), (.026, -.003), (.0275, 0), (.026, .003), (.001, .003)], (1, 1, 1), 3, 28, Matrix.Translation((.0, -.088, .028)) @ Rm(math.pi / 2 - .1)); tub(p, [(-.045, -.045, .085), (-.02, -.075, .062), (0, -.086, .052), (.02, -.075, .062), (.045, -.045, .085), (0, .06, .09), (-.045, -.045, .085)], .0022, L_('#b8302a'), 0, 5, 36); return p
if __name__ == '__main__':
    what = sys.argv[-1]; reset(); T = A + '/tex/'; h = 512
    wv = np.sin(np.arange(h) / h * 2 * math.pi * 64)[None, :] * .5 + np.sin(np.arange(h) / h * 2 * math.pi * 64)[:, None] * .5; f = fnoise(h, h, 1.1, 1, lo=10); g = fnoise(h, h, 2, 2, lo=2); c = .84 + .05 * wv + .06 * f + .06 * g; save_img(np.repeat(np.clip(c, 0, 1)[..., None], 3, 2), T + 'cloth_c.webp', 85); save_img(normal_map(wv * .00035 + f * .0005 + g * .0025, .25 / h), T + 'cloth_n.webp', 85)
    ms = [img_mat('cloth', T + 'cloth_c.webp', T + 'cloth_n.webp', rough=.92), img_mat('bagface', T + 'bagface.webp', rough=.85), img_mat('mask', T + 'mask.webp', rough=.7), mat('tag', L_('#c9a24a'), .35), mat('plastic', (1, 1, 1), .45)]
    for m in ms: t = m.node_tree; b = bsdf(m); vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; q = NT(t); old = b.inputs[0].links[0].from_socket if b.inputs[0].links else tuple(b.inputs[0].default_value); t.links.new(q.mix(1, old, vc.outputs[0], 'MULTIPLY'), b.inputs[0])
    def out(name, obs, **kw): export_glb(A + '/models/%s.glb' % name, obs, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True, **kw)
    if what in ('crowd', 'all'):
        kinds = [('man', 1), ('woman', 2), ('worker', 3), ('young', 4), ('man', 5), ('woman', 6), ('child', 7), ('guard', 8)]; hi = [person(k, s).obj('p%d_%s' % (i, k), ms) for i, (k, s) in enumerate(kinds)]; lo = []
        for o in hi: ao([o], .25, 16)
        for o in hi: d = o.copy(); d.data = o.data.copy(); d.name = o.name + '_lo'; link(d); lo.append(decimate(d, 1100))
        mq = [mannequin(i).obj('mannequin%d' % i, ms) for i in range(3)]; [ao([o], .25, 14) for o in mq]; log({o.name: tris(o) for o in hi + mq}); out('crowd', hi + lo + mq)
        if what == 'crowd':
            for o in lo: o.hide_render = True
            for i, o in enumerate(hi + mq): o.location = ((i - 5) * .72, 0, 0)
            light('AREA', (-3, -5, 4), 420, (1, .95, .88), (0, 0, 1), 2); light('AREA', (3, 3, 3), 200, (.5, .6, 1), (0, 0, 1), 2); world((.05, .05, .06)); mesh('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], None, [mat('fl', (.1, .1, .1))]); camera((0, -7.6, 1.35), (0, 0, .92), 36); render(OUT + '/crowd.png', (1500, 520), 40)
    if what in ('sonya', 'all'):
        J = {'body': (0, 0, 0), 'armL': (.098, 0, .825), 'armR': (-.098, 0, .825), 'bag': (0, 0, .87), 'head': (0, 0, .88)}; ob = {k: sonya(k).obj('sonya_' + k, ms) for k in J}
        for k, o in ob.items(): o.location = J[k]
        b = bunny(); bo = b.obj('bunny', [ms[0], mat('button', rough=.3), ms[2], ms[3]]); bo.location = (.7, 0, .11); bpy.context.view_layer.update(); ao([ob['body'], ob['armL'], ob['armR'], ob['bag']], .2, 20); ao([ob['head']], .15, 16); ao([bo], .1, 20); log({o.name: tris(o) for o in list(ob.values()) + [bo]}); out('sonya', list(ob.values()) + [bo]); save_blend('Соня.blend')
        if what == 'sonya':
            ob['head'].location.x = -.75; o2 = [ob[k].copy() for k in ('body', 'armL', 'armR')]
            for o in o2: link(o); o.location.x -= .75
            ob['armR'].rotation_euler = (-1.1, 0, .2); light('AREA', (-2, -3, 3), 170, (1, .95, .88), (0, 0, .8), 1.5); light('AREA', (2, 2, 2), 80, (.5, .6, 1), (0, 0, .8), 1.5); world((.05, .05, .06)); mesh('fl', [(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], None, [mat('fl', (.1, .1, .1))]); camera((.0, -3.2, .95), (0, 0, .68), 44); render(OUT + '/sonya.png', (1000, 720), 48)
