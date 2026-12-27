"""Дикторша с экранов «Телемира»: лепная голова, снимки состояний (взгляд, речь, крик) складываются в атлас tex/dikt.webp."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chars import *
import chars
S = begin('dikt'); K = 1.0; O = A3((0, 0, 1.60)); T = lambda x, y, z: O + A3((x, y, z)) * K
S.bone('hips', (0, 0, 1.0), (0, 0, 1.1)); S.bone('chest', (0, 0, 1.24), (0, 0, 1.40), 'hips'); S.bone('neck', (0, .02, 1.45), (0, .01, 1.53), 'chest'); S.bone('head', (0, .01, 1.53), (0, 0, 1.70), 'neck'); S.bone('jaw', (0, .012, 1.585), (0, -.08, 1.53), 'head')
MZ, MY, W, CV = -.0492, -.0905, .0268, 9.
v = Vol((-.105, -.135, 1.40), (.105, .135, 1.72), .0014); hi = head(v, O, K, age=.10, male=0., nose=.84, jaw=.90, brow=.12, cheek=1.12, lip=1.18, smile=1.5, neck=.15, eye=1.10)
yq = lambda x: MY + 12. * x * x
[v.sub(path([T(x, yq(x) + dy + .014 * (abs(x) / W) ** 3, MZ + CV * x * x) for x in np.linspace(-W, W, 9)], [.0012, .0022, .0030, .0032, .0032, .0032, .0030, .0022, .0012], 22), k=0) for dy in (-.0050, -.0020, .0015)]; v.sub(path([T(x, yq(x) - .0085 + .018 * (abs(x) / W) ** 3, MZ + CV * x * x) for x in np.linspace(-W, W, 9)], [.0010, .0019, .0024, .0025, .0025, .0025, .0024, .0019, .0010], 22), k=.0010); v.sub(path([T(x, yq(x) + .0045, MZ + CV * x * x) for x in np.linspace(-W * .90, W * .90, 9)], [.0022, .0040, .0052, .0058, .0058, .0058, .0052, .0040, .0022], 22), k=.0010); v.sub(ell(T(0, -.055, MZ - .001), (.0275, .036, .0125)), k=.002)
def ps(P, N, a):
    q = (P - O) / K; c, r = skin(P, N, a, O, K, '#dcb7a2', .10, .15, 0, 5, '#b01828'); x, y, z = q.T; m = z - (MZ + CV * x * x)
    lip = np.exp(-((m + .0004) / .0072) ** 4) * sst(.0272, .0232, np.abs(x)) * sst(-.070, -.082, y); c = mixc(c, base(P, '#a30f1e'), np.clip(lip, 0, 1) * .94); inn = (y > yq(x) + .0040) & (np.abs(m) < .0125) & (np.abs(x) < .0265) & (y > -.090) & (y < -.018); c = np.where(inn[:, None], base(P, '#2b0507'), c)
    for k in (1, -1):
        ex_, ez = x - k * .0310, z - .0125; c = mixc(c, base(P, '#4f7fa8'), np.clip(np.exp(-(ex_ / .0155) ** 2 - ((ez - .0085) / .0052) ** 2) * sst(-.055, -.072, y) * .62, 0, .8)); ln_ = np.abs(np.hypot(ex_ / 1.02, (ez + .0004) / .62) - .0128); c = mixc(c, base(P, '#140c0c'), np.exp(-(ln_ / .0011) ** 2) * np.where(ez > -.001, .95, .45) * sst(-.055, -.070, y))
        t = np.clip((np.abs(x) - .011) / .040, 0, 1); bz = .0315 + .0075 * np.sin(t * 2.4); br = np.exp(-((z - bz) / (.0021 * (1.15 - .7 * t))) ** 2) * sst(.010, .014, np.abs(x)) * sst(.054, .047, np.abs(x)) * (y < -.05); c = mixc(c, base(P, '#2c1a12'), br * .85)
    bl = sum(np.exp(-((x - k * .046) / .017) ** 2 - ((z + .016) / .015) ** 2) for k in (1, -1)) * (y < -.03); c = mixc(c, base(P, '#d8707a'), np.clip(bl * .50, 0, .6)); return c, np.where(lip > .4, .28, r - .06), 0
jw = lambda P: {'jaw': (lambda q: sst(.0012, -.0012, q[:, 2] - (MZ + CV * q[:, 0] ** 2)) * sst(.022, -.030, q[:, 1]) * sst(-.128, -.098, q[:, 2]) * sst(.066, .036, np.abs(q[:, 0])))((P - O) / K)}
S.part('skin', v, 15000, ps, ['head', ('neck', .014)], .02, 1.7, pores(5, .6), jw)
# волосы: начёс с волной, пряди от макушки
def strand(x, y, z):
    x, y, z = x - O[0], y - O[1], z - O[2]; n = n3(x, y, z, .035, 21, 2); k = sst(-.01, .045, z); return np.sin(np.arctan2(x, z + .045) * 74 + 4.5 * n) * k + np.sin(x * 330 + y * 240 + 4.5 * n + 1.2 * np.sin(z * 60)) * (1 - k)
v = Vol((-.16, -.15, 1.42), (.16, .19, 1.80), .0024); v.add(ell(T(0, .034, .058), (.108, .116, .098))).add(mir(lambda k: ell(T(k * .070, .020, -.010), (.036, .064, .076))), k=.03).add(mir(lambda k: ell(T(k * .080, -.010, -.070), (.030, .042, .030))), k=.018).add(path([T(-.074, -.062, .046), T(-.034, -.092, .084), T(.022, -.095, .088), T(.070, -.066, .052)], [.016, .022, .022, .016], 16), k=.02)
v.sub(ell(T(0, -.076, -.010), (.0665, .092, .085)), k=.010); v.sub(ell(T(0, .006, .0), (.070, .085, .090)), k=.004); v.disp(lambda x, y, z: strand(x, y, z) * .0011 + n3(x, y, z, .05, 11, 2) * .003)
S.part('hair', v, 11000, lambda P, N, a: (shade(mixc(base(P, '#2e170e'), base(P, '#7a4a2c'), np.clip(.45 + .40 * strand(*P.T) + .25 * n3(P[:, 0], P[:, 1], P[:, 2], .004, 13, 2, an=(1.6, 1, 4)), 0, 1)), a, .8), .40, 0), ['head'], .03, 1.1, lambda x, y, z: strand(x, y, z) * .0003 + n3(x, y, z, .0024, 14, 2, .6, (2, 1, 5)) * .0002)
# блузка с бантом
v = Vol((-.30, -.20, 1.14), (.30, .18, 1.55), .0046); v.add(ell(T(0, .02, -.330), (.190, .115, .150))).add(mir(lambda k: ell(T(k * .150, .02, -.250), (.080, .080, .070))), k=.05).add(cap(T(0, .024, -.20), T(0, .030, -.128), .066, .0600), k=.03); v.disp(lambda x, y, z: (1 - np.abs(n3(x, y, z, .06, 15, 2, an=(1, 1, .8)))) * .0035)
S.part('blouse', v, 4000, lambda P, N, a: (shade(base(P, '#2a5fa8') * (1 + .05 * n3(P[:, 0], P[:, 1], P[:, 2], .01, 16, 2))[:, None], a, .85), .5, 0), ['chest', ('neck', .02)], .05, .9)
v = Vol((-.13, -.17, 1.36), (.13, -.01, 1.52), .0024); v.add(mir(lambda k: ell(T(k * .052, -.090, -.158), (.042, .015, .022), (0, k * -.25, k * .15)))).add(ell(T(0, -.100, -.158), (.015, .015, .016)), k=.006).add(mir(lambda k: path([T(k * .006, -.098, -.165), T(k * .020, -.106, -.200), T(k * .030, -.100, -.235)], [.010, .014, .017], 10)), k=.006); v.disp(lambda x, y, z: n3(x, y, z, .030, 17, 2, an=(1, 1, 3)) * .0012)
S.part('bow', v, 2600, lambda P, N, a: (shade(base(P, '#e9e4d8'), a, .85), .42, 0), ['chest'], .03, 1.)
# глаза, веки, зубы
for i, (e, s) in enumerate(zip(hi['eyes'], (1, -1))): ex(eyeballs([e], hi['er'] * 1.0, '#3f6a86'), 'eye%d' % i, e); ex(eyeballs([e], hi['er'] * 1.16, '#8fb4c4'), 'mad%d' % i, e); p = P(); la(p, Matrix.Translation(Vector([float(q) for q in e])), [(hi['er'] * 1.05 * math.sin(t), hi['er'] * 1.05 * math.cos(t)) for t in np.linspace(.001, math.pi - .001, 18)], (.62, .43, .36), 4, 28) if False else p.merge(eyeballs([e], hi['er'] * 1.07, '#c9a08c'), Matrix()); o = ex(p, 'lid%d' % i, e); [setattr(d, 'color', (*L_('#9db0bd' if o.data.vertices[o.data.loops[j].vertex_index].co.z > .0 else '#d3a893'), 1)) for j, d in enumerate(o.data.color_attributes[0].data)] if o.data.color_attributes else None
def teeth(n, up):
    p = P()
    for i in range(10):
        x = (i - 4.5) / 4.5 * .0200; y = yq(x) + .0085 + .004 * (abs(x) / .02) ** 2; h = (.0098 if abs(i - 4.5) < 1 else .0088) * (1 if up else .85); z = MZ + CV * x * x * .6 + (h * .5 - .0012 if up else -h * .5 - .0022); box(p, (0, 0, 0), (.0042, .0040, h), L_('#ded6c0'), 4, .0010, Matrix.Translation(Vector([float(q) for q in T(x, y, z)])) @ Rm(0, 0, x * 26))
    ex(p, n, T(0, 0, 0))
teeth('tu', True); teeth('tl', False)
p = P(); box(p, tuple(T(0, -.050, MZ - .002)), (.050, .010, .060), L_('#1a0305'), 4, .002); ex(p, 'thr', T(0, 0, 0))
fin(S, 2048); chars.EG[0].node_tree.nodes; b0 = bsdf(chars.EG[0]); b0.inputs['Roughness'].default_value = .08
[bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name == 'thr']]
att(S, dict(eye0='head', eye1='head', mad0='head', mad1='head', lid0='head', lid1='head', tu='head', tl='jaw')); OBJ = bpy.data.objects
def look(n, yaw, pitch):
    for i in (0, 1): o = OBJ[n + str(i)]; m0 = o.get('m0'); o['m0'] = m0 or [x for r in o.matrix_world for x in r]; M = Matrix([list(o['m0'])[j * 4:j * 4 + 4] for j in range(4)]); o.matrix_world = M @ Rm(pitch, 0, yaw)
def state(eyes, yaw, pitch, jaw, blink=False):
    for n in ('eye', 'mad', 'lid'):
        for i in (0, 1): OBJ[n + str(i)].hide_render = not ((n == eyes and not blink) or (n == 'lid' and blink))
    pose(S, {'jaw': (jaw, 0, 0), 'head': (.02, 0, 0)}); look(eyes if not blink else 'lid', yaw, pitch) if eyes else None
D_ = 'draft' in sys.argv; SZ = (320, 240) if D_ else (640, 480); LK = .42; PT = -.10
ST = [('eye', 0, PT, 0), ('eye', LK, PT, 0), ('eye', -LK, PT, 0), ('eye', 0, 0, 0, True), ('eye', 0, PT, .10), ('eye', 0, PT, .24), ('mad', 0, PT, 0), ('mad', LK, PT, .06), ('mad', -LK, PT, .06), ('mad', 0, PT, .34), ('mad', 0, PT, .80), ('', 0, 0, .50)]
if D_: ST = [ST[i] for i in (0, 1, 3, 5, 6, 10)]
import numpy as np, OpenImageIO as oiio
cells = []; bpy.context.scene.render.film_transparent = True
for i, s in enumerate(ST): state(*s); studio((0, -1.45, 1.590), (0, 0, 1.586), 104, (-.55, -1.3, 1.95), 26, rim=16, bg=(.10, .11, .13)); render(OUT + '/dikt_%d.png' % i, SZ, 16 if D_ else 40, transparent=True, exposure=.9); b = oiio.ImageBuf(OUT + '/dikt_%d.png' % i); cells.append(np.asarray(b.get_pixels(oiio.FLOAT)).reshape(SZ[1], SZ[0], -1))
C4 = 3 if D_ else 4; A_ = np.concatenate([np.concatenate(cells[i:i + C4], 1) for i in range(0, len(cells), C4)], 0); A_ = np.ascontiguousarray((np.clip(A_, 0, 1) * 255).astype(np.uint8)); fn = OUT + '/s_dikt.png' if D_ else W_ + '/game/assets/tex/dikt.webp' if 'W_' in globals() else os.path.join(OUT, '..', '..', 'game', 'assets', 'tex', 'dikt.webp'); o = oiio.ImageOutput.create(fn); sp = oiio.ImageSpec(A_.shape[1], A_.shape[0], A_.shape[2], 'uint8'); sp.attribute('Compression', 'webp:84'); o.open(fn, sp); o.write_image(A_); o.close(); log('dikt атлас', A_.shape, os.path.getsize(fn) // 1024, 'KB')
