import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mob import *; import hvataika as hv
M_b = Mob('chuh'); Mb = M_b; I = Matrix(); R90 = Rm(math.pi / 2)  # локальная Z -> -Y (вперёд)
RED, DRED, YEL, BLK, CRM = '#b8241c', '#6e120e', '#d9a020', '#1b1b1d', '#e4d6b4'
# ---- корпус паровоза: котёл вдоль Y, перед смотрит в -Y; ноль — середина, верх рельса
z = Mb.z()
la(z, TM(0, .55, 1.06) @ R90, [(.001, -.02), (.60, -.02), (.62, .02), (.62, 1.78), (.645, 1.80), (.645, 1.88), (.60, 1.90), (.56, 1.90)], RED, 'plastic', 40)
for y in (.30, -.25, -.80): la(z, TM(0, y, 1.06) @ R90, [(.622, 0), (.636, .012), (.636, .055), (.622, .067)], YEL, 'chrome', 40)
bx(z, I, (0, -.15, .43), (1.16, 2.7, .20), DRED, 'metal', .02); bx(z, I, (0, -1.50, .42), (1.40, .10, .30), RED, 'metal', .02); [la(z, TM(s * .48, -1.56, .42) @ R90, [(.001, 0), (.055, 0), (.055, .12), (.11, .125), (.115, .15), (.001, .16)], '#3a3c3e', 'metal', 18) for s in (-1, 1)]
# скотосбрасыватель — вторые зубы
for i in range(9): x = (i - 4) * .145; tb(z, I, [(x, -1.52, .42), (x * 1.06, -1.74, .22), (x * 1.10, -1.92, .045)], .030, CRM, 'plastic', 7, 5)
tb(z, I, [(-.66, -1.90, .05), (0, -1.96, .05), (.66, -1.90, .05)], .035, '#77797c', 'metal', 8, 10)
# будка
bx(z, I, (0, 1.02, 1.02), (1.30, .92, 1.08), YEL, 'plastic', .03); [bx(z, I, (sx * .60, sy, 1.88), (.09, .09, .72), YEL, 'plastic', .015) for sx in (-1, 1) for sy in (.61, 1.43)]; bx(z, I, (0, .60, 1.86), (1.28, .05, .70), YEL, 'plastic', .01); [bx(z, I, (s * .32, .57, 1.88), (.40, .02, .44), '#0b0c10', 'chrome', .01) for s in (-1, 1)]
q = P(); rp = [(-.80, 2.20), (-.60, 2.34), (-.25, 2.43), (.25, 2.43), (.60, 2.34), (.80, 2.20)]; V = [(x, y, zz + d) for y in (.44, 1.60) for d in (0, -.05) for x, zz in rp]; n = 6; F = [(i, i + 1, 2 * n + i + 1, 2 * n + i) for i in range(5)] + [(n + i + 1, n + i, 3 * n + i, 3 * n + i + 1) for i in range(5)] + [(i + 1, i, n + i, n + i + 1) for i in range(5)] + [(2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i) for i in range(5)] + [(0, 2 * n, 3 * n, n), (2 * n + 5, 5, n + 5, 3 * n + 5)]; z.vl.add(V, F, [(v[0], v[1]) for v in V], C(RED), M_['plastic'])
# труба, купола, свисток
la(z, TM(0, -.98, 1.64), [(.17, 0), (.13, .04), (.13, .30), (.20, .50), (.23, .52), (.23, .58), (.19, .60), (.17, .56), (.10, .30), (.001, .28)], BLK, 'metal', 24); la(z, TM(0, -.98, 1.64), [(.205, .475), (.236, .50), (.236, .535), (.205, .54)], YEL, 'chrome', 24)
la(z, TM(0, -.30, 1.64), [(.20, 0), (.17, .05), (.17, .16), (.13, .25), (.001, .29)], YEL, 'chrome', 24); la(z, TM(.18, .28, 1.62), [(.03, 0), (.03, .12), (.05, .14), (.05, .20), (.02, .24), (.001, .24)], YEL, 'chrome', 14); la(z, TM(-.12, .28, 1.62), [(.10, 0), (.12, .10), (.02, .16), (.001, .16)], YEL, 'chrome', 16)
[tb(z, I, [(s * .64, .55, 1.30), (s * .66, -.4, 1.32), (s * .62, -1.25, 1.24)], .018, '#c9ccd0', 'chrome', 6, 12) for s in (-1, 1)]; [bx(z, I, (s * .60, -.35, .60), (.26, .9, .05), '#5a1410', 'metal', .01) for s in (-1, 1)]; [la(z, TM(s * .56, -1.12, .52) @ R90, [(.001, 0), (.16, 0), (.17, .02), (.17, .40), (.16, .42), (.001, .42)], YEL, 'metal', 20) for s in (-1, 1)]
# сколы, грязь
rg = np.random.default_rng(5)
for i in range(46): a = rg.uniform(-2.6, 2.6); y = rg.uniform(-1.2, .5); el(z, I, (.622 * math.sin(a), y, 1.06 + .622 * math.cos(a)), (.018 * rg.uniform(.6, 2.2), .022 * rg.uniform(.6, 2.6), .012), '#3a0d0a' if i % 3 else '#8a8d90', 'metal', 7, 5, .3)
body = Mb.done('ch_body', z)
# ---- лицо: выпуклая тарелка, скулы, глазницы, рот-пасть
z = Mb.z(); N, K = 40, 16; V = []; U = []; Cl = []
def fz(u, v): # рельеф лица по (x, z) в единицах радиуса
    r = math.hypot(u, v); b = .20 * max(0, 1 - r ** 2.4)
    for s in (-1, 1): d = math.hypot((u - s * .36) / .34, (v - .30) / .32); b -= .13 * math.exp(-d ** 4 * 1.2); d = math.hypot((u - s * .62) / .22, (v + .16) / .18); b += .075 * math.exp(-d * d * 1.5); d = math.hypot((u - s * .36) / .42, (v - .70) / .10); b += .05 * math.exp(-d * d)
    m = ((v + .36 - .30 * u * u) / .20) ; b -= .16 * math.exp(-m ** 4) * (1 if abs(u) < .62 else math.exp(-((abs(u) - .62) / .07) ** 2)); m = ((v + .62 - .30 * u * u) / .10); b += .05 * math.exp(-m * m) * (abs(u) < .7)
    return b
NR = 22
for i in range(NR + 1):
    r = i / NR
    for k in range(N): a = 2 * math.pi * k / N; u, v = r * math.cos(a), r * math.sin(a); d = fz(u, v); V.append((u * .60, -d * .60, v * .60)); U.append((u, v)); mth = abs((v + .36 - .30 * u * u) / .20) < .92 and abs(u) < .66; c = C(CRM) * (1 - .25 * max(0, r - .75) / .25); chk = max(math.exp(-(((u - s * .62) / .20) ** 2 + ((v + .16) / .17) ** 2)) for s in (-1, 1)); c = c * (1 - .55 * chk) + C('#c0392b') * .55 * chk; sk = max(math.exp(-(((u - s * .36) / .33) ** 4 + ((v - .30) / .31) ** 4)) for s in (-1, 1)); c = c * (1 - .72 * sk) + C('#1a1210') * .72 * sk; Cl.append(C('#1c0605') if mth else c)
F = [(i * N + k, (i + 1) * N + k, (i + 1) * N + (k + 1) % N, i * N + (k + 1) % N) for i in range(NR) for k in range(N)]; z.vl.add(V, F, U, np.array(Cl), M_['plastic'])
la(z, R90, [(.59, -.03), (.655, -.03), (.665, .02), (.64, .05), (.59, .04)], YEL, 'chrome', 44); [la(z, TM(.625 * math.cos(a), -.045, .625 * math.sin(a)) @ R90, [(.001, .016), (.014, .012), (.018, 0)], '#8a7a4a', 'chrome', 8) for a in np.arange(0, 6.28, .449)]
for i in range(11): # верхние зубы
    u = (i - 5) * .115; v = -.36 + .30 * u * u + .155; w = .062; bx(z, TM(u * .60, -.055 - .03 * (1 - abs(u)), v * .60 - .035) @ Rm(.12, u * .5, 0), (0, 0, 0), (w, .045, .085 * (1.35 if i in (1, 4, 6, 9) else 1)), '#d8c89a' if i % 4 else '#b8a468', 'plastic', .012)
la(z, TM(0, -.10, -.02) @ R90, [(.001, .13), (.05, .125), (.085, .09), (.095, .04), (.085, 0), (.06, -.02)], YEL, 'plastic', 22)
crack = [(.10, .92), (.02, .80), (.09, .70), (.0, .60), (.05, .50), (-.01, .40)]; tb(z, I, [(a * .60, -fz(a, b) * .60 - .001, b * .60) for a, b in crack], .006, '#1a1210', 'rubber', 5, 30)
Mb.done('ch_face', z, (0, -1.36, 1.06))
# нижняя челюсть (ось сзади, под скулами)
z = Mb.z(); V = []; n = 20
for j, (yy, zz, sc) in enumerate(((0, .015, 1), (-.055, -.015, 1.0), (-.075, -.085, .97), (-.05, -.15, .86), (0, -.16, .80))):
    for i in range(n + 1): u = (i / n * 2 - 1); V.append((u * .40 * sc, yy * (1 - .5 * u * u) - .06, zz + .17 * u * u))
F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)[::-1] for j in range(4) for i in range(n)]; z.vl.add(V, F, [(v[0], v[2]) for v in V], C(CRM) * .92, M_['plastic'])
for i in range(10): u = (i - 4.5) * .20; bx(z, TM(u * .40, -.075, .045 + .17 * u * u) @ Rm(-.1, u * .3, 0), (0, 0, 0), (.058, .04, .075 * (1.3 if i in (2, 7) else 1)), '#cdbb88', 'plastic', .012)
el(z, I, (0, .00, .02), (.20, .10, .03), '#7a1a22', 'plush', 14, 8, .05); Mb.done('ch_jaw', z, (0, -1.40, .80))
# глаз и веко
z = Mb.z(); el(z, I, (0, 0, 0), .135, '#efe9da', 'plastic', 24, 16, 0); la(z, TM(0, 0, 0) @ R90, [(.036, .1332), (.001, .1372)], '#050505', 'chrome', 20); la(z, TM(0, 0, 0) @ R90, [(.064, .1205), (.058, .1250), (.034, .1340)], '#7a4a10', 'plastic', 20); [tb(z, I, [(.135 * math.sin(a) * .35, -.135 * math.cos(.35), .135 * math.cos(a) * .35), (.137 * math.sin(a + .2) * .75, -.137 * .66, .137 * math.cos(a + .2) * .75)], .0022, '#a02018', 'plastic', 4, 5) for a in np.arange(0, 6.28, .7)]; Mb.done('ch_eye', z)
z = Mb.z(); q = P(); V = []; n = 20; m_ = 7
for j in range(m_ + 1):
    for i in range(n + 1): a = math.pi * (i / n); b = (math.pi / 2) * (j / m_); V.append((.146 * math.cos(a) , -.146 * math.sin(a) * math.cos(b), .146 * math.sin(a) * math.sin(b)))
z.vl.add(V, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i)[::-1] for j in range(m_) for i in range(n)], [(0, 0)] * len(V), C(RED), M_['plastic']); Mb.done('ch_lid', z)
# колесо, дышло, фара
z = Mb.z(); W = TM(0, 0, 0) @ Rm(0, math.pi / 2, 0); la(z, W, [(.20, -.06), (.265, -.06), (.265, .05), (.30, .055), (.30, .075), (.20, .075), (.20, -.06)], '#8a1a14', 'metal', 26); la(z, W, [(.001, -.05), (.06, -.05), (.07, .08), (.001, .09)], YEL, 'metal', 14); [bx(z, Rm(a, 0, 0), (0, 0, .13), (.05, .05, .17), '#b8241c', 'metal', .008) for a in np.arange(0, 6.28, 1.0472)]; Mb.done('ch_wheel', z)
z = Mb.z(); bx(z, I, (0, 0, 0), (.05, 1.25, .08), '#c9ccd0', 'chrome', .01); [la(z, TM(0, y, 0) @ Rm(0, math.pi / 2, 0), [(.001, -.04), (.07, -.04), (.07, .04), (.001, .04)], '#8a8d90', 'chrome', 14) for y in (-.6, 0, .6)]; Mb.done('ch_rod', z)
z = Mb.z(); la(z, TM(0, 0, 0) @ R90, [(.001, 0), (.11, 0), (.13, .10), (.115, .11)], YEL, 'chrome', 22); Mb.done('ch_lampcase', z); z = Mb.z(); la(z, TM(0, 0, 0) @ R90, [(.001, .10), (.11, .095)], '#ffffff', 'plastic', 22); Mb.m(z, M_['plastic'], 'lamp'); Mb.done('ch_lamp', z)
# рука-шатун: плечо, предплечье, перчатка
z = Mb.z(); tb(z, I, [(0, 0, 0), (0, 0, -.62)], .045, '#4a4c50', 'metal', 10, 2); [la(z, TM(0, 0, -h), [(.046, 0), (.062, .01), (.062, .05), (.046, .06)], YEL, 'chrome', 14) for h in (.12, .30, .48)]; el(z, I, (0, 0, 0), .085, RED, 'plastic', 14, 10, 0); el(z, I, (0, 0, -.64), .075, YEL, 'chrome', 14, 10, 0); Mb.done('ch_arm1', z)
z = Mb.z(); tb(z, I, [(0, 0, 0), (0, 0, -.60)], .038, '#4a4c50', 'metal', 10, 2); la(z, TM(0, 0, -.66), [(.05, .10), (.075, .10), (.085, .06), (.075, .02), (.05, .02)], '#e9e4d6', 'cloth', 16); el(z, I, (0, -.01, -.74), (.085, .06, .10), '#e9e4d6', 'cloth', 16, 12, .05)
for i in range(4): x = (i - 1.5) * .042; tb(z, I, [(x, -.02, -.80), (x * 1.3, -.05, -.90), (x * 1.4, -.10, -.97)], .022, '#e9e4d6', 'cloth', 9, 7); el(z, I, (x * 1.4, -.10, -.97), .023, '#e9e4d6', 'cloth', 9, 7, 0)
tb(z, I, [(.07, -.02, -.72), (.12, -.05, -.78), (.12, -.10, -.83)], .023, '#e9e4d6', 'cloth', 9, 7); el(z, I, (.12, -.10, -.83), .024, '#e9e4d6', 'cloth', 9, 7, 0); Mb.done('ch_arm2', z)
# ---- вагончик
z = Mb.z(); bx(z, I, (0, 0, .46), (1.24, 2.0, .10), '#4a2a1a', 'wood', .01)
for i, (c, s) in enumerate((((-.60, 0, .82), (.06, 1.96, .66)), ((.60, 0, .82), (.06, 1.96, .66)), ((0, -.97, .82), (1.2, .06, .66)), ((0, .97, .82), (1.2, .06, .66)))): bx(z, I, c, s, '#ffffff', 'plastic', .02)
[bx(z, I, (0, y, .74), (1.12, .34, .05), '#7a5232', 'wood', .01) for y in (-.50, .50)]; [bx(z, I, (0, y + .16, .98), (1.12, .05, .40), '#7a5232', 'wood', .01) for y in (-.50, .50)]; [tb(z, I, [(sx * .62, -.95, 1.17), (sx * .62, .95, 1.17)], .028, YEL, 'chrome', 8, 2) for sx in (-1, 1)]; [tb(z, I, [(-.62, sy * .98, 1.17), (.62, sy * .98, 1.17)], .028, YEL, 'chrome', 8, 2) for sy in (-1, 1)]; bx(z, I, (0, -1.10, .42), (.10, .28, .08), '#2a2b2d', 'metal', .01); bx(z, I, (0, 0, .36), (.90, 1.7, .10), '#2a2b2d', 'metal', .01); Mb.done('ch_wagon', z)
for i, (k, ca, cb) in enumerate((('bear', '#8a5a34', '#d8b98a'), ('bunny', '#c9c4b4', '#e6a0a8'), ('cat', '#5a6a7a', '#c9c9c9'), ('elephant', '#7a8a9a', '#c9a0b0'))): t = hv.toy(k, L_(ca), L_(cb)); z = Mb.z(); z.vl.merge(t, Matrix.Scale(1.9, 4)); z.vl.M = [M_['plush'] if a == 0 else M_['plastic'] for a in t.M]; Mb.done('ch_toy%d' % i, z)
bpy.data.objects['ch_eye'].location = (0, -9, 1); Mb.ao([[bpy.data.objects[n] for n in ('ch_body', 'ch_face')], [bpy.data.objects['ch_jaw']], [bpy.data.objects['ch_wagon']], [bpy.data.objects['ch_wheel']]] + [[bpy.data.objects['ch_toy%d' % i]] for i in range(4)], .35, 18); bpy.data.objects['ch_eye'].location = (0, 0, 0)
Mb.save()
if 'pic' in sys.argv:
    g = bpy.data.objects
    def put(n, loc, rot=(0, 0, 0), s=1): o = g[n].copy(); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; o.scale = (s, s, s); return o
    for n in ('ch_eye', 'ch_lid', 'ch_wheel', 'ch_rod', 'ch_lampcase', 'ch_lamp', 'ch_arm1', 'ch_arm2', 'ch_wagon', 'ch_toy0', 'ch_toy1', 'ch_toy2', 'ch_toy3'): g[n].hide_render = True
    def vis(o): o.hide_render = False; return o
    for s in (-1, 1): vis(put('ch_eye', (s * .216, -1.40, 1.245), (.05, 0, s * -.06))); vis(put('ch_lid', (s * .216, -1.40, 1.245), (-.25, s * .22, 0)))
    for s in (-1, 1):
        for y in (-.95, -.35, .25): vis(put('ch_wheel', (s * .52, y, .30), (0, 0, 0 if s > 0 else math.pi)))
        vis(put('ch_rod', (s * .64, -.35, .22))); vis(put('ch_arm1', (s * .72, -.95, 1.30), (-.9, 0, s * .1))); vis(put('ch_arm2', (s * .76, -1.45, .91), (-1.45, 0, 0)))
    vis(put('ch_lampcase', (0, -1.22, 1.78))); vis(put('ch_lamp', (0, -1.22, 1.78))); w = vis(put('ch_wagon', (0, 2.85, 0))); [vis(put('ch_toy%d' % i, ((-.3 if i % 2 else .3), 2.35 + (i // 2) * 1.0, 1.0), (0, 0, 0))) for i in range(4)]
    g['ch_jaw'].rotation_euler = (.22, 0, 0)
    Mb.pic('chuh', [((-2.3, -4.6, 1.75), (0, -.8, 1.15), 40), ((3.6, -3.4, 2.0), (0, .6, 1.0), 35), ((.25, -3.3, 1.35), (0, -1.3, 1.12), 50)], (760, 620), 24)
