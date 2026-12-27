"""Библиотека предметов обстановки (освещение хранится в вершинах)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lv import *
def TM(x, y, z=0, yaw=0, s=1): return Matrix.Translation((x, y, z)) @ Rm(0, 0, math.radians(yaw)) @ Matrix.Scale(s, 4)
def C(c):
    if isinstance(c, str): c = '#' + ''.join(k * 2 for k in c[1:]) if len(c) == 4 else c; return L_(c)
    return np.array(c, float)
def bx(z, M, c, s, col, m='plastic', b=.008): box(z.vl, c, s, C(col), M_[m], b, M)
def sbx(z, M, c, s, col, m='plastic', f='xXyYZ'):
    """простая коробка без фасок: только названные стороны (экономия вершин)"""
    x, y, w = np.array(s) / 2; Q = {'Z': ((-x, -y, w), (x, -y, w), (x, y, w), (-x, y, w)), 'z': ((-x, y, -w), (x, y, -w), (x, -y, -w), (-x, -y, -w)), 'y': ((-x, -y, -w), (x, -y, -w), (x, -y, w), (-x, -y, w)), 'Y': ((x, y, -w), (-x, y, -w), (-x, y, w), (x, y, w)), 'X': ((x, -y, -w), (x, y, -w), (x, y, w), (x, -y, w)), 'x': ((-x, y, -w), (-x, -y, -w), (-x, -y, w), (-x, y, w))}; V = []; U = []; F = []; c = np.array(c, float)
    for k in f:
        i = len(V); a = 'xX'.find(k) >= 0; b = 'yY'.find(k) >= 0
        for v in Q[k]: V.append(c + v); U.append(((v[1] if a else v[0]) * 3, (v[2] if (a or b) else v[1]) * 3))
        F.append((i, i + 1, i + 2, i + 3))
    z.vl.add(V, F, U, C(col), M_[m], M)
def la(z, M, prof, col, m='plastic', seg=18): lathe(z.vl, prof, C(col), M_[m], seg, M)
def tb(z, M, pts, r, col, m='plastic', sides=6, n=12): q = P(); V, F, U = tube(bez(pts, n), r, sides, uvs=(1, 4)); z.vl.add(V, F, U, C(col), M_[m], M)
def el(z, M, c, r, col, m='plush', seg=12, ring=8, nz=.03, rot=(0, 0, 0)): q = P(); ellip(q, c, r, C(col), rot, seg, ring, M_[m], nz); z.vl.add(np.concatenate(q.V), q.F, np.concatenate(q.U), np.concatenate(q.C), M_[m], M)
def cbx(z, M, x0, y0, z0, x1, y1, z1, tag=''):
    """коллайдер из локальной коробки (с учётом поворота — по габаритам)"""
    P_ = [M @ Vector((x, y, w)) for x in (x0, x1) for y in (y0, y1) for w in (z0, z1)]; z.colb(min(p.x for p in P_), min(p.y for p in P_), min(p.z for p in P_), max(p.x for p in P_), max(p.y for p in P_), max(p.z for p in P_), tag)
DK, GR, WHT = '#232426', '#77797a', '#d9d6cc'
def crt(z, name, x, y, h, yaw, w=.56, col=DK, col2=None, stand=0):
    """телевизор с кинескопом; экран рисует игра по метке"""
    M = TM(x, y, h, yaw); H = w * .80; D = w * .30; bx(z, M, (0, D * .5 + .04, H / 2), (w, D, H), col, b=.012); bx(z, M, (0, D + w * .22, H * .48), (w * .70, w * .36, H * .66), col, b=.05); sw, sh = w * .78, w * .60; cz = H * .55
    for c, s in (((0, .02, cz + sh / 2 + (H - cz - sh / 2) / 2), (w, .05, H - cz - sh / 2)), ((0, .02, (cz - sh / 2) / 2), (w, .05, cz - sh / 2)), ((-(w + sw) / 4, .02, H / 2), ((w - sw) / 2, .05, H)), (((w + sw) / 4, .02, H / 2), ((w - sw) / 2, .05, H))): bx(z, M, c, s, col2 or col, b=.006)
    for i in range(3): la(z, M @ TM(w * (.22 + i * .08), -.004, .035) @ Rm(math.pi / 2), [(.001, .012), (.010, .012), (.011, 0)], GR, seg=10)
    q = M @ Vector((0, .018, cz)); z.mark(name, q.x, q.y, q.z, yaw, w=round(sw, 3), h=round(sh, 3)); cbx(z, M, -w / 2, 0, 0, w / 2, w * .62, H)
def vcr(z, x, y, h, yaw, w=.40): M = TM(x, y, h, yaw); bx(z, M, (0, .14, .045), (w, .28, .085), '#1c1d1f', b=.006); bx(z, M, (-.05, -.002, .055), (.21, .012, .035), '#0a0a0b', b=.002); bx(z, M, (.13, -.002, .05), (.08, .008, .03), '#0c2a18', b=.002); [bx(z, M, (-.16 + i * .03, -.002, .018), (.02, .01, .010), GR, b=.002) for i in range(5)]
def table(z, x, y, yaw, w=1.4, d=.7, h=.75, top='wood', tint='#a98a6a', leg='#4a4c4e', skirt=False, col=True):
    M = TM(x, y, z.z0, yaw); bx(z, M, (0, 0, h - .018), (w, d, .036), tint, top, .006)
    for sx in (-1, 1):
        for sy in (-1, 1): bx(z, M, (sx * (w / 2 - .05), sy * (d / 2 - .05), (h - .036) / 2), (.045, .045, h - .036), leg, 'metal', .004)
    if skirt: bx(z, M, (0, d / 2 - .06, h * .62), (w - .1, .018, h * .5), tint, top, .003)
    if col: cbx(z, M, -w / 2, -d / 2, h - .06, w / 2, d / 2, h, 'top')
def chair(z, x, y, yaw, col='#5b2f2a', fallen=False, h=0):
    M = TM(x, y, z.z0 + h, yaw); M = M @ Matrix.Translation((0, 0, .22)) @ Rm(math.pi / 2 * .97, 0, .3) if fallen else M; bx(z, M, (0, 0, .45), (.42, .42, .05), col, 'fabric', .02); bx(z, M, (0, .20, .74), (.42, .045, .34), col, 'fabric', .02)
    for sx in (-1, 1): tb(z, M, [(sx * .19, -.19, 0), (sx * .19, -.18, .42)], .011, '#303234', n=2); tb(z, M, [(sx * .19, .22, 0), (sx * .19, .19, .45), (sx * .19, .22, .86)], .011, '#303234', n=4)
    if not fallen: cbx(z, M, -.2, -.2, 0, .2, .2, .5)
def ochair(z, x, y, yaw, col='#2d3a4a'):
    M = TM(x, y, z.z0, yaw); bx(z, M, (0, 0, .48), (.48, .46, .08), col, 'fabric', .03); bx(z, M, (0, .24, .82), (.42, .06, .46), col, 'fabric', .03); la(z, M, [(.025, .10), (.025, .45)], DK, seg=8); tb(z, M, [(0, .22, .46), (0, .30, .55), (0, .27, .75)], .018, DK, n=6)
    for i in range(5): a = i * 1.2566; tb(z, M, [(0, 0, .13), (.26 * math.cos(a), .26 * math.sin(a), .07)], .018, DK, n=2); el(z, M, (.27 * math.cos(a), .27 * math.sin(a), .035), .035, '#111', 'rubber', 8, 6, 0)
    cbx(z, M, -.22, -.2, 0, .22, .28, .5)
def bench(z, x, y, yaw, w=1.7, col='#8a5a34'):
    M = TM(x, y, z.z0, yaw); [bx(z, M, (0, -.17 + i * .115, .45), (w, .095, .035), col, 'wood', .008) for i in range(4)]; [bx(z, M, (0, .26, .62 + i * .12), (w, .03, .095), col, 'wood', .008) for i in range(3)]
    for s in (-1, 1): bx(z, M, (s * (w / 2 - .2), 0, .215), (.05, .44, .43), '#2c2d30', 'metal', .008); bx(z, M, (s * (w / 2 - .2), .25, .64), (.05, .03, .44), '#2c2d30', 'metal', .006)
    cbx(z, M, -w / 2, -.23, 0, w / 2, .28, .5)
def bin_(z, x, y, col='#3d4245'): M = TM(x, y, z.z0); la(z, M, [(.001, 0), (.17, 0), (.20, .62), (.215, .64), (.19, .66), (.17, .60), (.15, .1), (.001, .1)], col, 'metal', 16); [el(z, M, (rng.uniform(-.08, .08), rng.uniform(-.08, .08), .60 + i * .02), .06, '#cfc8b8', 'cloth', 7, 5, .2) for i in range(4)]; z.colb(x - .17, y - .17, z.z0, x + .17, y + .17, z.z0 + .66)
def palm(z, x, y, s=1.0, dead=True):
    M = TM(x, y, z.z0, rng.uniform(0, 360), s); la(z, M, [(.001, 0), (.24, 0), (.30, .42), (.33, .44), (.33, .48), (.27, .48), (.26, .40), (.001, .40)], '#8a3a28', 'plastic', 18); tb(z, M, [(0, 0, .38), (.03, .02, .9), (-.02, .03, 1.45)], .035, '#4a3826', 'wood', 7, 8)
    for i in range(13):
        a = i * 2.4; r = rng.uniform(.5, .85); q = bez([(0, 0, 1.40), (.35 * r * math.cos(a), .35 * r * math.sin(a), 1.62), (.8 * r * math.cos(a), .8 * r * math.sin(a), 1.42 if not dead else 1.15), (.95 * r * math.cos(a), .95 * r * math.sin(a), 1.05 if not dead else .75)], 9); T_, N, B = frames(q); V = []; F = []; U = []
        for k, p in enumerate(q): w = .075 * math.sin(math.pi * min(.98, .08 + k / (len(q) - 1) * .92)); sd = np.array((-math.sin(a), math.cos(a), 0)); V += [p - sd * w - (0, 0, w * .5), p, p + sd * w - (0, 0, w * .5)]; U += [(0, k)] * 3
        for k in range(len(q) - 1):
            for j in (0, 1): b = k * 3 + j; F += [(b, b + 1, b + 4, b + 3), (b + 3, b + 4, b + 1, b)]
        z.vl.add(V, F, U, C('#6b5a34' if dead else '#3f6b3a') * rng.uniform(.6, 1.1), M_['fabric'], M)
    z.colb(x - .26 * s, y - .26 * s, z.z0, x + .26 * s, y + .26 * s, z.z0 + 1.2)
def radiator(z, x, y, yaw, w=1.0): M = TM(x, y, z.z0 + .12, yaw); n = int(w / .08); [bx(z, M, (-w / 2 + (i + .5) * w / n, -.06, .27), (.062, .09, .54), '#c9c4b4', 'metal', .018) for i in range(n)]
def carton(z, x, y, h=0, yaw=0, s=(.5, .4, .35), open_=False, col=True, tint=(1, 1, 1)):
    M = TM(x, y, z.z0 + h, yaw); a, b, c = s; bx(z, M, (0, 0, c / 2), s, tint, 'cardb', .004); bx(z, M, (0, 0, c + .001), (a * .99, .05, .003), '#b89a6a', 'plastic', .001)
    if open_:
        for sg in (-1, 1): bx(z, M @ TM(0, sg * b / 2, c) @ Rm(sg * .7), (0, sg * b * .22, .0), (a, b * .44, .006), tint, 'cardb', .001)
    if col: cbx(z, M, -a / 2, -b / 2, 0, a / 2, b / 2, c)
def pallet(z, x, y, yaw=0, n=0):
    M = TM(x, y, z.z0, yaw); [bx(z, M, (0, -.36 + i * .18, .13), (1.2, .12, .022), '#9a7a52', 'wood', .003) for i in range(5)]; [bx(z, M, (sx * .52, sy * .36, .06), (.12, .1, .11), '#8a6a44', 'wood', .003) for sx in (-1, 0, 1) for sy in (-1, 0, 1)]
    for k in range(n): [carton(z, *(M @ Vector((-.3 + i * .6, -.2 + j * .4, 0)))[:2], .145 + k * .36, yaw + rng.uniform(-3, 3), (.57, .38, .35), col=False) for i in (0, 1) for j in (0, 1) if rng.random() > .1 * k]
    cbx(z, M, -.6, -.4, 0, .6, .4, .14 + n * .36)
def cart(z, x, y, yaw, h=0, col=True):
    """тележка магазинная"""
    M = TM(x, y, z.z0 + h, yaw); k = '#b8babd'; R = .0055
    def rect(zz, w0, w1, l0, l1): return [(-w0, l0, zz), (w0, l0, zz), (w1, l1, zz), (-w1, l1, zz), (-w0, l0, zz)]
    A_ = [(-.27, .40, .98), (.27, .40, .98), (.20, -.48, .86), (-.20, -.48, .86)]; B_ = [(-.22, .32, .52), (.22, .32, .52), (.16, -.40, .56), (-.16, -.40, .56)]
    for i in range(4):
        a, b, c, d = np.array(A_[i]), np.array(A_[(i + 1) % 4]), np.array(B_[(i + 1) % 4]), np.array(B_[i]); tb(z, M, [a, b], .008, k, 'chrome', 5, 2); n = 9 if i % 2 else 6
        for t in np.linspace(0, 1, n): tb(z, M, [a + (b - a) * t, d + (c - d) * t], R * .7, k, 'chrome', 3, 2)
        for t in (.33, .66, 1): tb(z, M, [a + (d - a) * t, b + (c - b) * t], R * .7, k, 'chrome', 3, 2)
    for t in np.linspace(0, 1, 7): a, b, c, d = [np.array(q) for q in B_]; tb(z, M, [a + (b - a) * t, d + (c - d) * t], R * .7, k, 'chrome', 3, 2)
    tb(z, M, [(-.28, .47, 1.02), (.28, .47, 1.02)], .016, '#b3241d', 'plastic', 8, 2)
    for s in (-1, 1): tb(z, M, [(s * .27, .46, 1.02), (s * .25, .38, .55), (s * .24, .36, .16), (s * .16, -.44, .14)], .011, k, 'chrome', 5, 8); [la(z, M @ TM(s * a, b, .055) @ Rm(0, math.pi / 2), [(.001, -.014), (.05, -.014), (.05, .014), (.001, .014)], '#1b1b1c', 'rubber', 12) for a, b in ((.24, .36), (.16, -.42))]
    if col: cbx(z, M, -.26, -.46, 0, .26, .46, 1.0)
def locker(z, x, y, yaw, n=3, h=1.8, col='#7f8d94'):
    M = TM(x, y, z.z0, yaw); w = .36; bx(z, M, (0, .24, h / 2), (n * w, .46, h), col, 'metal', .01)
    for i in range(n): cx = (i - (n - 1) / 2) * w; bx(z, M, (cx, -.002, h / 2), (w - .02, .02, h - .06), C(col) * rng.uniform(.8, 1.05), 'metal', .005); [bx(z, M, (cx, -.014, h - .22 - k * .035), (.2, .006, .010), '#2b2f31', b=.001) for k in range(4)]; bx(z, M, (cx + .12, -.02, h / 2), (.02, .02, .08), GR, 'chrome', .003)
    cbx(z, M, -n * w / 2, 0, 0, n * w / 2, .48, h)
def ext(z, x, y, h, yaw): M = TM(x, y, h, yaw); la(z, M @ TM(0, -.09, 0), [(.001, 0), (.07, 0), (.075, .02), (.075, .38), (.05, .44), (.02, .46), (.02, .50), (.001, .50)], '#b3201a', 'plastic', 14); bx(z, M, (0, -.09, .52), (.05, .10, .03), DK); tb(z, M, [(0, -.12, .50), (.06, -.15, .35), (.04, -.17, .12)], .010, '#151515', 'rubber', 5, 8)
def papers(z, x0, y0, x1, y1, n, k=(1, 1, 1)):
    for i in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); M = TM(x, y, z.z0 + .004 + i * .0002, rng.uniform(0, 360)); w, h = rng.choice([.21, .148, .10]), rng.choice([.297, .21, .14]); c = rng.uniform(.6, .95); a = rng.uniform(0, .02); z.vl.add([(-w / 2, -h / 2, a), (w / 2, -h / 2, .0), (w / 2, h / 2, a * .7), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], [(0, 0)] * 4, np.array((c, c * .95, c * .84)) * k, M_['plastic'], M)
def debris(z, x, y, r, n):
    """упавшие плитки потолка и крошка"""
    for i in range(n): a, q = rng.uniform(0, 6.28), rng.uniform(0, r) ** .8; s = rng.uniform(.05, .42); M = TM(x + q * math.cos(a), y + q * math.sin(a), z.z0 + .015 + rng.uniform(0, .05), rng.uniform(0, 360)) @ Rm(rng.uniform(-.25, .25), rng.uniform(-.25, .25)); bx(z, M, (0, 0, 0), (s, s * rng.uniform(.5, 1), .018), (.55, .53, .48), 'plastic', .003)
def wire(z, p0, p1, sag=.4, r=.008, col='#161616', n=10): a, b = np.array(p0, float), np.array(p1, float); tb(z, Matrix(), [a, (a * .7 + b * .3) - (0, 0, sag * .84), (a + b) / 2 - (0, 0, sag), (a * .3 + b * .7) - (0, 0, sag * .84), b], r, col, 'rubber', 4, n)
def pipe(z, pts, r=.05, col='#8c8f8a', m='metal'):
    for a, b in zip(pts[:-1], pts[1:]): tb(z, Matrix(), [a, b], r, col, m, 9, 2)
def tinsel(z, pts, col=('#c9ccd6', '#b3261d'), r=.045, n=30, step=.016):
    Q = bez(pts, n); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); V = []; F = []; U = []; K = []
    for i, t in enumerate(np.arange(0, s[-1], step)): p = np.array([np.interp(t, s, Q[:, k]) for k in range(3)]); d = rng.normal(size=3); d /= np.linalg.norm(d); e = np.cross(d, rng.normal(size=3)); e /= np.linalg.norm(e) + 1e-9; b = len(V); V += [p - d * r, p + e * r * .16, p + d * r, p - e * r * .16]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 1, b)]; U += [(0, 0)] * 4; K += [C(col[(i // 9) % len(col)])] * 4
    z.vl.add(V, F, U, np.array(K), M_['chrome'])
def drape(z, a, b, sag, **kw): a, b = np.array(a, float), np.array(b, float); tinsel(z, [a, a * .75 + b * .25 - (0, 0, sag * .75), (a + b) / 2 - (0, 0, sag), a * .25 + b * .75 - (0, 0, sag * .75), b], **kw)
def frame(z, axis, c, a, b, z0, z1, th=.3, w=.10, col='#b5b2a8', m='metal', sill=False):
    """обрамление проёма толщиной th. axis 'X' — проём в стене X=c (вдоль Y a..b), 'Y' — в стене Y=c"""
    R = [(a - w, a, z0, z1 + w), (b, b + w, z0, z1 + w), (a, b, z1, z1 + w)]
    for p, q, u, v in R:
        if axis == 'X': z.lbox(c - th / 2, p, u, c + th / 2, q, v, m, 'xXyYzZ', C(col))
        else: z.lbox(p, c - th / 2, u, q, c + th / 2, v, m, 'xXyYzZ', C(col))
def glass(z, p, du, dv, tint=(.55, .65, .66)): p, du, dv = (np.array(q, float) for q in (p, du, dv)); z.gl.add([p, p + du, p + du + dv, p + dv], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], tint, M_['plastic'])
def vitrine(z, side, c, a, b, z0, h, sign, depth=1.0, kind='', shutter=.0, back='#6a6258', lampB=5, signB=2.4, mull=2):
    """магазинное окно с нишей. side: 'W','E','S','N' — в какой стене; c — координата стены; a..b вдоль стены. Возвращает функцию (s,t,h)->мир"""
    sg = {'W': (-1, 0), 'E': (1, 0), 'S': (0, -1), 'N': (0, 1)}[side]; yaw = {'W': 90, 'E': 270, 'S': 180, 'N': 0}[side]; ht = h - .55
    def W_(s, t, zz=0):
        """s — вдоль стены от a, t — вглубь"""
        return (c + sg[0] * t, a + s, z0 + zz) if side in 'WE' else (a + s, c + sg[1] * t, z0 + zz)
    L = b - a
    def Q(p0, p1, p2, m, tint, d=1.0): p0, p1, p2 = map(np.array, (p0, p1, p2)); n = np.cross(p1 - p0, p2 - p0); return p0, p1 - p0, p2 - p0
    def face(p, u, v, want, m, tint):
        p, u, v = (np.array(q, float) for q in (p, u, v)); 
        if np.dot(np.cross(u, v), want) < 0: p, u = p + u, -u
        z.quad(p, u, v, m, C(tint))
    out = np.array((-sg[0], -sg[1], 0.0)); al = np.array(W_(1, 0)) - np.array(W_(0, 0)); inn = -out
    face(W_(0, depth, .3), al * L, (0, 0, ht - .3), out, 'plaster', back); face(W_(0, 0, .3), inn * depth, (0, 0, ht - .3), al, 'plaster', back); face(W_(L, 0, .3), inn * depth, (0, 0, ht - .3), -al, 'plaster', back); face(W_(0, 0, .3), al * L, inn * depth, (0, 0, 1), 'wood', '#9a8a78'); face(W_(0, 0, ht), al * L, inn * depth, (0, 0, -1), 'plaster', back); face(W_(0, 0, 0), al * L, (0, 0, .3), out, 'metal', '#5a5c5e')
    glass(z, np.array(W_(0, .03, .3)), al * L, (0, 0, ht - .3))
    def bar(s0, s1, h0, h1): p, q = np.array(W_(s0, -.03, h0)), np.array(W_(s1, .07, h1)); lo, hi = np.minimum(p, q), np.maximum(p, q); z.lbox(*lo, *hi, 'metal', 'xXyYzZ', C('#8d8f90'))
    bar(-.05, .03, 0, ht); bar(L - .03, L + .05, 0, ht); bar(0, L, .28, .34); bar(0, L, ht - .03, ht + .04); [bar(L * i / mull - .025, L * i / mull + .025, .3, ht) for i in range(1, mull)]
    if shutter > 0: p = np.array(W_(0, -.05, ht - (ht - .02) * shutter)); face(p, al * L, (0, 0, (ht - .02) * shutter), out, 'shutter', (.8, .8, .8)); q0, q1 = np.array(W_(0, -.08, ht - (ht - .02) * shutter - .04)), np.array(W_(L, -.02, ht - (ht - .02) * shutter + .04)); z.lbox(*np.minimum(q0, q1), *np.maximum(q0, q1), 'metal', 'xXyYzZ', C('#6b6d6e'))
    if sign is not None: s = W_(L / 2, 0, h - .22); z.sign(sign, s[0], s[1], s[2], yaw, min(L * .8, 3.4), B=signB)
    if lampB: q = z.emit('vit', (1, .90, .74), 0, lampB); p = np.array(W_(.2, depth * .35, ht - .02)); u = al * (L - .4); v = inn * .12; pts = [p, p + v, p + u + v, p + u]; n = np.cross(pts[1] - pts[0], pts[2] - pts[0]); q.add(pts if n[2] < 0 else pts[::-1], [(0, 1, 2, 3)], [(0, 0)] * 4, (1, 1, 1), M_['plastic'])
    return W_, yaw
def products(z, W_, yaw, s0, s1, t, h, d=.30, fill=.6, rows=(0, 8), hmax=.30, big=False):
    """ряд товаров вдоль полки: W_(s,t,h) -> мир; лицом к yaw"""
    s = s0 + rng.uniform(0, .2)
    while s < s1 - .12:
        i, r = int(rng.integers(8)), int(rng.integers(*rows)); w = rng.uniform(.10, .20) * (1.5 if big else 1); hh = min(hmax, w * rng.uniform(1.1, 1.7)); dd = min(d - .04, w * rng.uniform(.4, .9)); n = int(rng.integers(1, 5))
        if rng.random() > fill: s += w * n * .8; continue
        for k in range(n):
            if s + w > s1: break
            if rng.random() < .88: item(z, *W_(s + w / 2, t + rng.uniform(0, .06), h + .003), yaw + rng.uniform(-9, 9), w * .96, dd, hh, i, r, fall=rng.random() < .05)
            s += w
        s += rng.uniform(.0, .12)
def item(z, x, y, h, yaw, w, d, hh, i, r, fall=False, tint=1.0):
    u0, v1 = i / 8, 1 - r / 8; u1, v0 = u0 + .125, v1 - .125; e = .004; M = TM(x, y, h, yaw); 
    if fall: M = M @ Matrix.Translation((0, 0, d / 2)) @ Rm(-math.pi / 2) @ Matrix.Translation((0, 0, -hh / 2))
    a, b = w / 2, d; V = [(-a, 0, 0), (a, 0, 0), (a, 0, hh), (-a, 0, hh), (a, 0, 0), (a, b, 0), (a, b, hh), (a, 0, hh), (-a, b, 0), (-a, 0, 0), (-a, 0, hh), (-a, b, hh), (-a, 0, hh), (a, 0, hh), (a, b, hh), (-a, b, hh)]; U = [(u0 + e, v0 + e), (u1 - e, v0 + e), (u1 - e, v1 - e), (u0 + e, v1 - e)] + [(u1 - .012, v0 + e), (u1 - .006, v0 + e), (u1 - .006, v1 - e), (u1 - .012, v1 - e)] + [(u0 + .006, v0 + e), (u0 + .012, v0 + e), (u0 + .012, v1 - e), (u0 + .006, v1 - e)] + [(u0 + e, v1 - .012), (u1 - e, v1 - .012), (u1 - e, v1 - .006), (u0 + e, v1 - .006)]
    z.vl.add(V, [(0, 1, 2, 3), (4, 5, 6, 7), (8, 9, 10, 11), (12, 13, 14, 15)], U, np.array((.92, .89, .82)) * tint * rng.uniform(.75, 1), M_['products'], M)
def shelf(z, x0, x1, y, yaw, h=1.9, d=.45, n=5, fill=.6, back=True, tint='#c9c7bd', rows=(0, 8), col=True, ends=True):
    """секция стеллажа вдоль X, лицом к yaw (0: -Y, 180: +Y); y — плоскость задней стенки"""
    sg = -1 if yaw == 0 else 1; f0, f1 = sorted((y, y + sg * d)); t = C(tint)
    if back: z.quad((x0, y, z.z0 + .1), (x1 - x0, 0, 0), (0, 0, h - .1), 'metal', t * .9) if sg < 0 else z.quad((x1, y, z.z0 + .1), (x0 - x1, 0, 0), (0, 0, h - .1), 'metal', t * .9)
    z.lbox(x0, f0, z.z0, x1, f1, z.z0 + .12, 'metal', 'yYZ' + ('xX' if ends else ''), t * .7)
    for k in range(n):
        zz = z.z0 + .12 + k * (h - .15) / n; dd = d * (1 if k == 0 else .86); g0, g1 = sorted((y, y + sg * dd))
        if k: z.lbox(x0, g0, zz - .03, x1, g1, zz, 'metal', ('y' if sg < 0 else 'Y') + 'Zz', t); 
        for q in range(int((x1 - x0) / .5)):                                       # ценники
            if rng.random() < .5: a = x0 + .25 + q * .5; bx(z, TM(a, y + sg * (dd + .004), zz - .014), (0, 0, 0), (.055, .004, .032), rng.choice(['#e8e2c8', '#d9b73a', '#e8e2c8', '#c8423a']), b=.001)
        def W_(s, tt, hh): return (x0 + s if sg < 0 else x1 - s, y + sg * (dd - .02 - tt), zz + hh)
        products(z, W_, yaw, .05, x1 - x0 - .05, 0, 0, dd, fill, rows, (h - .15) / n - .06)
    if col: z.colb(x0, f0, z.z0, x1, f1, z.z0 + h)
def toyrow(z, W_, yaw, L, t, h, n, s=1.0):
    import hvataika as hv
    for i in range(n): k = hv.toy(['bear', 'bunny', 'cat', 'elephant', 'duck'][int(rng.integers(5))], L_(hv.PAL[int(rng.integers(10))]) * rng.uniform(.7, 1), L_('#d8cbb2')); q = P(); q.merge(k, Matrix.Identity(4)); x, y, zz = W_((i + .5) * L / n + rng.uniform(-.05, .05), t, h + .115 * s); toyput(z, k, TM(x, y, zz, yaw + rng.uniform(-30, 30), s) @ Rm(rng.uniform(-.1, .1), rng.uniform(-.15, .15)))
def toyput(z, k, M): z.vl.merge(k, M); n = len(k.F); z.vl.M[-n:] = [M_['plush'] if a == 0 else M_['plastic'] for a in k.M]
def fluor(z, x, y, h, L=1.2, axis='Y', g='lamp', color=(.95, 1, .92), B=12, A=0, hang=.0):
    """люминесцентный светильник с двумя трубками"""
    w, l = (.18, L) if axis == 'Y' else (L, .18); bx(z, TM(x, y, h - hang), (0, 0, -.025), (w, l, .05), '#c8c8c0', 'metal', .01); p = z.emit(g, color, A, B); a, b = (w * .8, l * .96) if axis == 'Y' else (w * .96, l * .8); zz = h - hang - .052; p.add([(x - a / 2, y + b / 2, zz), (x + a / 2, y + b / 2, zz), (x + a / 2, y - b / 2, zz), (x - a / 2, y - b / 2, zz)], [(0, 1, 2, 3)], [(0, 0)] * 4, (1, 1, 1), M_['plastic'])
    if hang: [tb(z, Matrix(), [(x + dx, y + dy, h), (x + dx, y + dy, h - hang)], .004, '#333', n=2, sides=3) for dx, dy in (((0, -l * .4), (0, l * .4)) if axis == 'Y' else ((-w * .4, 0), (w * .4, 0)))]
def ex(z, x, y, h, w, hh, yaw, cell, em=None, tint=(1, 1, 1), tilt=0, off=.006, em_=(0, 2.0)):
    """наклейка из атласа extra; cell = (x,y,w,h) в пикселях 2048"""
    if em: z.emit(em, (1, 1, 1), em_[0], em_[1], 'extra')
    a, b, c, d = cell; e = 1.5; z.pq(x, y, h, w, hh, yaw, ((a + e) / 2048, 1 - (b + d - e) / 2048, (a + c - e) / 2048, 1 - (b + e) / 2048), 'extra', tint, em, tilt, off)
def eq(z, M, w, hh, cell, em=None, em_=(0, 2.0), tint=(1, 1, 1)):
    """то же, но в локальных координатах матрицы (лицом к -Y)"""
    a, b, c, d = cell; e = 1.5; u0, v0, u1, v1 = (a + e) / 2048, 1 - (b + d - e) / 2048, (a + c - e) / 2048, 1 - (b + e) / 2048
    if em: z.emit(em, (1, 1, 1), em_[0], em_[1], 'extra')
    (z.em[em] if em else z.vl).add([(-w / 2, 0, -hh / 2), (w / 2, 0, -hh / 2), (w / 2, 0, hh / 2), (-w / 2, 0, hh / 2)], [(0, 1, 2, 3)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint, M_['extra'], M)
def clock(z, M, r, rim='#c9a24a', face='#efe8d6', h=23, m=55, num=True):
    la(z, M @ Rm(math.pi / 2), [(.001, .0), (r, .0), (r * 1.08, .01), (r * 1.10, .04), (r * 1.02, .055), (r * .97, .04), (.001, .04)], rim, 'chrome', 20); la(z, M @ Rm(math.pi / 2), [(r * .97, .042), (.001, .042)], face, 'plastic', 20)
    for a, l, w in ((((h % 12) + m / 60) * 30, .55, .06), (m * 6, .82, .04)): t = math.radians(a); bx(z, M @ Rm(0, t, 0), (0, -.05, r * l * .42), (r * w, .004, r * l), '#1a1a1a', b=.001)
    if num: [bx(z, M @ Rm(0, i * math.pi / 6, 0), (0, -.047, r * .84), (r * (.05 if i % 3 else .08), .003, r * .13), '#222', b=.001) for i in range(12)]
def firtree(z, x, y, h, r0, decor=True, seed=3):
    M = TM(x, y, z.z0); la(z, M, [(.10 * h / 9 + .03, 0), (.03, h * .95)], '#4a3626', 'wood', 9); n = int(15 * h / 9 + 6); rg = np.random.default_rng(seed)
    for j in range(n):
        t = j / (n - 1); zz = h * (.10 + .86 * t); R = r0 * (1 - t) ** .85 + .12; k = max(5, int(17 * (1 - t) + 5))
        for i in range(k):
            a = i / k * 6.283 + j * 2.4 + rg.uniform(-.12, .12); L = R * rg.uniform(.85, 1.08); w = L * .50 + .12; dr = .30 + .25 * (1 - t); N = 3; V = []; U = []
            for q in range(N + 1):
                s = q / N; c = np.array((math.cos(a) * L * s, math.sin(a) * L * s, zz - dr * L * s * s * .8 + .10 * L * math.sin(s * 3.1))); sd = np.array((-math.sin(a), math.cos(a), 0)) * w / 2; V += [c - sd - (0, 0, w * .14), c, c + sd - (0, 0, w * .14)]; U += [(0, s), (.5, s), (1, s)]
            F = [f for q in range(N) for f in ((q * 3, q * 3 + 1, q * 3 + 4, q * 3 + 3), (q * 3 + 1, q * 3 + 2, q * 3 + 5, q * 3 + 4))]; z.vl.add(V, F, U, np.array((1, 1, 1)) * rg.uniform(.65, 1.15), M_['needles'], M)
    if not decor: return
    cs = ['#b8231c', '#c9a24a', '#2f5fae', '#c9ccd6', '#2f8a5a']; N = int(110 * h / 9)
    for i in range(N): t = (i + .5) / N; a = i * 2.39996; R = (r0 * (1 - t) ** .85 + .12) * .93; el(z, M, (R * math.cos(a), R * math.sin(a), h * (.09 + .84 * t) - .25 * R), rg.uniform(.05, .095) * (.6 + h / 22), cs[i % 5], 'chrome', 10, 7, 0)
    T = np.linspace(0, 1, 90); tinsel(z, [((r0 * (1 - t) ** .85 + .10) * .97 * math.cos(t * 44), (r0 * (1 - t) ** .85 + .10) * .97 * math.sin(t * 44), h * (.10 + .84 * t) - .2) + np.array((x, y, z.z0)) for t in T], ('#d9b24a', '#c9ccd6'), .05, 420, .03)
    for gi, (g, c) in enumerate((('tr', (1, .12, .08)), ('tg', (.15, 1, .3)), ('tb', (.2, .4, 1)), ('ty', (1, .7, .2)))):
        p = z.emit(g, c, 0, 30)
        for i in range(int(46 * h / 9)): t = ((i * 4 + gi) + .5) / (184 * h / 9); a = (i * 4 + gi) * 2.6; R = (r0 * (1 - t) ** .85 + .12) * 1.0; b = .022 * (h / 9 + .5); bulb(p, (x + R * math.cos(a), y + R * math.sin(a), z.z0 + h * (.09 + .84 * t) - .2 * R), b)
    p = z.emit('star', (1, .1, .06), 0, 9); S = .055 * h; V = [(x + 0, y - S * .3, z.z0 + h * 1.02), (x, y + S * .3, z.z0 + h * 1.02)] + [(x + S * (1 if i % 2 == 0 else .42) * math.sin(i * math.pi / 5), y, z.z0 + h * 1.02 + S * (1 if i % 2 == 0 else .42) * math.cos(i * math.pi / 5)) for i in range(10)]; p.add(V, [(0, 2 + (i + 1) % 10, 2 + i) for i in range(10)] + [(1, 2 + i, 2 + (i + 1) % 10) for i in range(10)], [(0, 0)] * 12, (1, 1, 1), M_['plastic'])
def bulb(p, c, r): c = np.array(c); p.add([c + np.array(d) * r for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(4, 0, 2), (4, 2, 1), (4, 1, 3), (4, 3, 0), (5, 2, 0), (5, 1, 2), (5, 3, 1), (5, 0, 3)], [(0, 0)] * 6, (1, 1, 1), M_['plastic'])
def lights(z, pts, n=24, groups=('g1', 'g2', 'g3'), cols=((1, .25, .12), (1, .72, .3), (.25, .5, 1)), r=.016, B=26, wirec='#12211a'):
    """гирлянда лампочек по кривой"""
    Q = bez(pts, n * 3); z.vl.add(*tube(Q, .006, 3, uvs=(1, 1))[:2], [(0, 0)] * len(tube(Q, .006, 3)[0]), C(wirec), M_['rubber'])
    for i in range(n): k = i % len(groups); bulb(z.emit(groups[k], cols[k], 0, B), Q[min(len(Q) - 1, i * 3 + 1)] - (0, 0, .02), r)
def rail(z, x0, y0, x1, y1, h=1.08, gl=True, tins=True):
    L = math.hypot(x1 - x0, y1 - y0); n = max(1, round(L / 1.6)); ux, uy = (x1 - x0) / L, (y1 - y0) / L; yaw = math.degrees(math.atan2(uy, ux))
    for i in range(n + 1): t = L * i / n; bx(z, TM(x0 + ux * t, y0 + uy * t, z.z0, yaw), (0, 0, h / 2), (.05, .05, h), '#8f9294', 'chrome', .006)
    tb(z, TM(0, 0, z.z0), [(x0, y0, h), (x1, y1, h)], .032, '#6b3f26', 'wood', 8, 2); bx(z, TM((x0 + x1) / 2, (y0 + y1) / 2, z.z0, yaw), (0, 0, .10), (L, .03, .03), '#8f9294', 'chrome', .004)
    if gl: glass(z, (x0, y0, z.z0 + .13), (x1 - x0, y1 - y0, 0), (0, 0, h - .20))
    if tins:
        for i in range(n): a, b = L * i / n, L * (i + 1) / n; drape(z, (x0 + ux * a, y0 + uy * a, z.z0 + h - .02), (x0 + ux * b, y0 + uy * b, z.z0 + h - .02), .26, step=.03, r=.05)
    w = .06; z.colb(min(x0, x1) - w, min(y0, y1) - w, z.z0, max(x0, x1) + w, max(y0, y1) + w, z.z0 + h + .25)
def column(z, x, y, z0, z1, r=.36, m='tilew', tint=(.92, .86, .74), cap=True):
    z.lcyl(x, y, r, z0, z1, m, tint, 22)
    if cap: [la(z, TM(x, y, a), [(r, 0), (r + .06, .0), (r + .06, .10), (r, .14)], '#7a6a4c', 'metal', 22) for a in (z0,)]; la(z, TM(x, y, z1 - .16), [(r, 0), (r + .07, .06), (r + .07, .16)], '#7a6a4c', 'metal', 22)
def escal(z, x0, x1, ylow, yhigh, z0, z1, broken=False, up=-1):
    """эскалатор вдоль Y: от ylow (z0) к yhigh (z1)"""
    n = 25; L = abs(yhigh - ylow); s = 1 if yhigh > ylow else -1; run = L / n; rise = (z1 - z0) / n; w = x1 - x0; cx = (x0 + x1) / 2
    for i in range(n):
        y = ylow + s * run * (i + .5); zz = z0 + rise * (i + 1); dz = 0
        if broken and 9 <= i <= 13: dz = -.5 - .3 * rng.random()
        bx(z, TM(cx, y, zz + dz), (0, 0, -.015), (w - .24, run * .98, .03), '#55585a', 'metal', .004); bx(z, TM(cx, y - s * run * .5, zz + dz), (0, 0, -rise / 2 - .02), (w - .24, .012, rise), '#3e4143', 'metal', .002); [bx(z, TM(x0 + .16 + k * (w - .32) / 7, y, zz + dz), (0, 0, .002), (.02, run * .96, .006), '#2f3234', 'metal', .001) for k in range(8)]; bx(z, TM(cx, y - s * run * .48, zz + dz), (0, 0, .003), (w - .26, .02, .006), '#c9a21f', 'plastic', .001)
    for sx, X in ((-1, x0), (1, x1)):
        m = 12; P0 = [np.array((X, ylow + s * L * i / m, z0 + (z1 - z0) * i / m)) for i in range(m + 1)]
        V = []; F = []; U = []
        for i, p in enumerate(P0): V += [(p[0], p[1], z0), (p[0], p[1], p[2] + .30)]; U += [(p[1], z0), (p[1], p[2] + .3)]
        for i in range(m): b = i * 2; f = (b, b + 2, b + 3, b + 1); F += [f, f[::-1]]
        z.vl.add(V, F, U, C('#8a8c8a'), M_['metal']); 
        for i in range(m): a, b = P0[i], P0[i + 1]; z.colb(X - .06, min(a[1], b[1]), z0, X + .06, max(a[1], b[1]), max(a[2], b[2]) + 1.0)
        for off in (0,):
            a, b = P0[0], P0[-1]; tb(z, Matrix(), [a + (0, -s * .9, .55), a + (0, -s * .85, .98), a + (0, -s * .2, 1.0), a + (0, s * .3, 1.12), b + (0, -s * .3, .92), b + (0, s * .3, 1.0), b + (0, s * 1.5, 1.0)], .045, '#141416', 'rubber', 8, 26); glass(z, a + (0, 0, .30), b - a, (0, 0, .68))
    z.ramp(x0, min(ylow, yhigh), x1, max(ylow, yhigh), z0 if s > 0 else z1, z1 if s > 0 else z0, 2)
def puddle(z, x, y, r): V = [(x, y, z.z0 + .003)]; n = 22; R = [r * (1 + .3 * math.sin(i * 2.1) + .15 * math.cos(i * 5.3)) for i in range(n)]; V += [(x + R[i] * math.cos(i / n * 6.283), y + R[i] * math.sin(i / n * 6.283) * .7, z.z0 + .003) for i in range(n)]; z.gl.add(V, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], [(0, 0)] * (n + 1), (.05, .055, .06), M_['chrome'])
def monster_hint(z): pass
def e2(z, i, x, y, h, yaw, w, half=None, em=None, em_=(0, 2.0), tint=(1, 1, 1), tilt=0, off=.006):
    """картинка из атласа extra2: клетка i (4x4); half 0/1 — верхняя или нижняя половина (вывеска 2:1)"""
    if em: z.emit(em, (1, 1, 1), em_[0], em_[1], 'extra2')
    c, r = i % 4, i // 4; e = .0012; u0, u1 = c / 4 + e, (c + 1) / 4 - e; v1 = 1 - r / 4 - e; v0 = 1 - (r + 1) / 4 + e; hh = w
    if half is not None: vm = 1 - r / 4 - .125; v0, v1 = (vm + e, v1) if half == 0 else (v0, vm - e); hh = w / 2
    z.pq(x, y, h, w, hh, yaw, (u0, v0, u1, v1), 'extra2', tint, em, tilt, off)
def sbox(z, i, half, x, y, h, yaw, w, g, B=2.2, A=0, back=(.08, .08, .09), dep=.16):
    """световой короб с вывеской из extra2"""
    box(z.vl, (0, -dep / 2, 0), (w + .06, dep, w / 2 + .06), back, M_['plastic'], .01, TM(x, y, h, yaw)); e2(z, i, x, y, h, yaw, w, half, g, (A, B), off=dep + .004)
def arm_chair(z, x, y, yaw, col='#6a3a2c'):
    M = TM(x, y, z.z0, yaw); bx(z, M, (0, .02, .22), (.80, .74, .26), col, 'fabric', .05); bx(z, M, (0, -.04, .40), (.54, .56, .14), C(col) * 1.25, 'fabric', .05); bx(z, M, (0, .34, .62), (.78, .20, .72), col, 'fabric', .07); [bx(z, M, (s * .36, -.02, .42), (.15, .70, .34), C(col) * .9, 'fabric', .06) for s in (-1, 1)]; [bx(z, M, (sx * .32, sy * .30, .05), (.05, .05, .10), '#2a1c12', 'wood', .004) for sx in (-1, 1) for sy in (-1, 1)]; cbx(z, M, -.42, -.36, 0, .42, .44, .62)
def fan_(z, M, r, col='#5a5d60', n=5):
    """вентилятор в решётке (ось вдоль -Y)"""
    la(z, M @ Rm(math.pi / 2), [(.001, .05), (r * .18, .05), (r * .2, 0), (.001, 0)], col, 'metal', 12)
    for i in range(n): a = i / n * 6.283; bx(z, M @ Rm(0, a, 0) @ TM(0, -.02, r * .55) @ Rm(0, 0, .5), (0, 0, 0), (r * .34, .012, r * .76), col, 'metal', .004)
