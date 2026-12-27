"""Этаж 1999: «Эдем» живой. Галерея, витрины, ёлка, часы над «Хватай-Сити», автомат с зайцем, перед которым стоит мальчик."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shop import *
reset(); z = Zone('y99', 2048, 34, 'B'); z.z0 = 0; I = Matrix(); rs = np.random.default_rng(99); H = 6.6; WL = '#e9dcc2'; GO = '#c9a24a'
X0, X1, Y0, Y1 = -8.2, 8.2, 0, 25.0
z.floor(X0, Y0, X1, Y1, 0, 'terrazzo'); z.ceil(X0, Y0, X1, Y1, H, 'plastic', tint=C('#efe6d4'))
SH = [(1.4, 7.6), (9.2, 15.4), (17.0, 23.2)]
holes = lambda: [(a, b, 0, 3.55) for a, b in SH]
z.wall(X0, Y0, X1, Y0, 0, H, 'plastic', [(X1 - 1, X1 + 1, 0, 2.4)], C(WL))                                     # юг: лифт
z.wall(-5.2, Y1, X0, Y1, 0, H, 'plastic', (), C(WL)); z.wall(X1, Y1, 5.2, Y1, 0, H, 'plastic', (), C(WL)); z.wall(5.2, Y1, -5.2, Y1, 3.6, H, 'plastic', (), C(WL), col=False)
KW, KE = [(6, .0), (0, .3), (3, .0)], [(5, .0), (4, .2), (7, .0)]
for side, c, KK, BK in (('W', X0, KW, ('#5a5a86', '#8a6a58', '#6a8a7a')), ('E', X1, KE, ('#8a5a5a', '#4a5a7a', '#8a7a4a'))):
    ys = [Y0] + [q for a in SH for q in a] + [Y1]
    for i in range(0, len(ys), 2): a, b = ys[i], ys[i + 1]; z.wall(c, b, c, a, 0, H, 'plastic', (), C(WL)) if side == 'W' else z.wall(c, a, c, b, 0, H, 'plastic', (), C(WL))
    for (a, b), (sg_, sh_), bk in zip(SH, KK, BK):
        z.wall(c, b, c, a, 3.55, H, 'plastic', (), C(WL), col=False) if side == 'W' else z.wall(c, a, c, b, 3.55, H, 'plastic', (), C(WL), col=False)
        W_, yaw = vitrine(z, side, c, a, b, 0, 4.1, sg_, 1.25, shutter=sh_, back=bk, mull=3, lampB=16, signB=4.2); z.colb(min(c, c + (-1 if side == 'W' else 1) * .3), a, 0, max(c, c + (-1 if side == 'W' else 1) * .3), b, 3.5)
        for hh in (.62, 1.25, 1.88): q0, q1 = np.array(W_(.15, .72, hh)), np.array(W_(b - a - .15, 1.12, hh + .025)); z.lbox(*np.minimum(q0, q1), *np.maximum(q0, q1), 'wood', 'xXyYzZ', C('#c9b48a')); products(z, W_, yaw, .2, b - a - .2, .74, hh + .03, .34, .92, (0, 8), .40, big=True)
        toyrow(z, lambda s, t, h, W_=W_: W_(s, .35, h + .31), yaw, b - a, .3, 0, 7, 1.7); q0, q1 = W_(.1, .03, 3.42), W_(b - a - .1, .03, 3.42); drape(z, q0, tuple(np.array(q0) * .5 + np.array(q1) * .5), .28, r=.05); drape(z, tuple(np.array(q0) * .5 + np.array(q1) * .5), q1, .28, r=.05)
frame(z, 'Y', 0, -1, 1, 0, 2.4, .3, .10, '#b9bcc0'); bx(z, I, (0, .05, 2.86), (2.3, .06, .42), '#7a1a16', 'plastic', .01); z.plate(2, 2.35, .03, 1.65, 180, .5) if 0 else None
[z.lbox(a, Y0, H - .32, b, Y1, H, 'plaster', 'xXZ' if 0 else 'xXz', C('#e2d6be')) for a, b in ((X0, X0 + .9), (X1 - .9, X1))]
for g, x in (('cvl', X0 + .92), ('cvr', X1 - .92)): p = z.emit(g, (1, .78, .48), 0, 7); s = 1 if x > 0 else -1; p.add([(x, Y0 + .1, H - .30), (x, Y1 - .1, H - .30), (x, Y1 - .1, H - .22), (x, Y0 + .1, H - .22)], [(0, 1, 2, 3) if s > 0 else (3, 2, 1, 0)], [(0, 0)] * 4, (1, 1, 1), M_['plastic'])
for i, y in enumerate((2.6, 6.8, 11.0, 15.2, 19.4)):   # потолочные светильники: круглые, рядами; гаснут по одному ряду
    for x in (-4.4, 0, 4.4): la(z, TM(x, y, H - .10), [(.60, .10), (.62, .02), (.56, .0), (.54, .05)], GO, 'chrome', 26); p = z.emit('r%d' % i, (1, .87, .66), 0, 17); n = 24; p.add([(x + .55 * math.cos(a), y + .55 * math.sin(a), H - .075) for a in np.linspace(0, 6.283, n, False)], [tuple(range(n))[::-1]], [(0, 0)] * n, (1, 1, 1), M_['plastic'])
# плинтус и золотая полоса
for a, b, ax in ((Y0, SH[0][0], 'x'), (SH[0][1], SH[1][0], 'x'), (SH[1][1], SH[2][0], 'x'), (SH[2][1], Y1, 'x')):
    for x, s in ((X0, 1), (X1, -1)): z.lbox(min(x, x + s * .03), a, 0, max(x, x + s * .03), b, .20, 'wood', 'xXZ', C('#5a3a22'))
for a, b in ((X0, -1.1), (1.1, X1)): z.lbox(a, 0, 0, b, .03, .20, 'wood', 'YZ', C('#5a3a22'))
for a, b in ((X0, -5.36), (5.36, X1)): z.lbox(a, Y1 - .03, 0, b, Y1, .20, 'wood', 'yZ', C('#5a3a22'))
[z.lbox(min(x, x + s * .05), Y0, 4.26, max(x, x + s * .05), Y1, 4.34, 'chrome', 'xXzZ', C(GO)) for x, s in ((X0, 1), (X1, -1))]
# пилястры с мишурой
for x in (X0, X1):
    s = 1 if x < 0 else -1
    for y in (.7, 8.4, 16.2, 24.1): z.lbox(min(x, x + s * .22), y - .40, 0, max(x, x + s * .22), y + .40, H - .32, 'plaster', 'xXyY', C('#d8c49c')); bx(z, I, (x + s * .13, y, .16), (.30, .92, .32), '#6a4a2c', 'wood', .02); bx(z, I, (x + s * .13, y, H - .42), (.34, .96, .20), GO, 'chrome', .02); [tinsel(z, [(x + s * .25, y - .42, 1.1 + k * .75), (x + s * .27, y, 1.42 + k * .75), (x + s * .25, y + .42, 1.75 + k * .75)], ('#d9b24a', '#c9ccd6', '#b3261d'), .05, 24, .013) for k in range(5)]
# ёлка сбоку, подарки
firtree(z, -4.9, 12.4, 5.5, 1.75, seed=5); z.colb(-6.0, 11.3, 0, -3.8, 13.5, 3); la(z, TM(-4.9, 12.4), [(.001, 0), (.8, 0), (.9, .10), (.7, .2), (.2, .22)], '#7a1a16', 'fabric', 24)
for x, y, w, h_, c, r in ((-3.75, 11.7, .5, .36, '#2f5fae', 20), (-3.9, 13.0, .6, .5, '#b3261d', -15), (-5.9, 11.0, .45, .6, '#2f8a5a', 30), (-3.4, 12.4, .32, .26, '#c9a24a', 5), (-6.1, 13.4, .55, .4, '#8a5a9a', 12)): M = TM(x, y, 0, r); bx(z, M, (0, 0, h_ / 2), (w, w * .8, h_), c, 'plastic', .01); bx(z, M, (0, 0, h_ / 2), (.06, w * .8 + .012, h_ + .012), '#efe6cc', 'cloth', .002); bx(z, M, (0, 0, h_ / 2), (w + .012, .06, h_ + .012), '#efe6cc', 'cloth', .002)
# киоск с мандаринами и шампанским, лавки, касса лотереи
M = TM(4.7, 6.6, 0, 270); bx(z, M, (0, 0, .5), (2.2, .8, 1.0), '#a03028', 'wood', .02); bx(z, M, (0, 0, 1.03), (2.3, .92, .05), '#d8c49c', 'wood', .01); cbx(z, M, -1.15, -.46, 0, 1.15, .46, 1.05); [el(z, M, (-.85 + (i % 7) * .10 + .05 * (i // 7 % 2), -.22 + (i // 7 % 4) * .10, 1.095 + (i // 28) * .075), (.045, .045, .040), '#e0791c', 'plastic', 10, 7, .01) for i in range(48)]
for i in range(9): la(z, M @ TM(.15 + (i % 5) * .13, -.2 + (i // 5) * .2, 1.055), [(.001, 0), (.040, 0), (.042, .15), (.016, .22), (.015, .29), (.018, .30), (.001, .31)], '#1d3a22', 'plastic', 12); la(z, M @ TM(.15 + (i % 5) * .13, -.2 + (i // 5) * .2, 1.055), [(.0165, .225), (.0175, .23), (.0185, .305), (.001, .315)], '#d9b24a', 'chrome', 10)
[tb(z, M, [(s * 1.05, .35, 1.05), (s * 1.05, .35, 2.35)], .03, GO, 'chrome', 8, 2) for s in (-1, 1)]; bx(z, M, (0, .1, 2.42), (2.5, 1.2, .10), '#b3261d', 'cloth', .02); [bx(z, M, (-1.0 + i * .5, .1, 2.425), (.25, 1.22, .105), '#efe6cc', 'cloth', .02) for i in range(5)]
bench(z, -5.6, 4.0, 90, 1.7); bench(z, 6.2, 11.8, 270, 1.7); bin_(z, 6.9, 3.4, '#8a6a34'); bin_(z, -7.2, 15.9, '#8a6a34'); palm(z, 6.9, 15.9, 1.15, False); palm(z, -7.0, 1.6, 1.0, False)
# портал «Хватай-Сити»: неон, внутри ряды автоматов
frame(z, 'Y', Y1, -5.2, 5.2, 0, 3.6, .3, .16, '#c0386a'); z.sign(1, 0, Y1 - .10, 4.32, 0, 5.4, 'big', B=5.0); NE = [(-5.45, Y1 - .10, .1), (-5.45, Y1 - .10, 3.86), (5.45, Y1 - .10, 3.86), (5.45, Y1 - .10, .1)]; neon(z, 'neo1', (1, .16, .55), NE, .022, 15); neon(z, 'neo2', (.12, .75, 1), [(a * 1.035, b, c + (.12 if c > 1 else 0)) for a, b, c in NE], .022, 15)
AY = 30.6; z.floor(-5.2, Y1, 5.2, AY, 0, 'carpet'); z.ceil(-5.2, Y1, 5.2, AY, 3.6, 'plaster', tint=C('#3a2a58')); z.wall(-5.2, AY, -5.2, Y1, 0, 3.6, 'plaster', (), C('#4a3470')); z.wall(5.2, Y1, 5.2, AY, 0, 3.6, 'plaster', (), C('#4a3470')); z.wall(5.2, AY, -5.2, AY, 0, 3.6, 'plaster', (), C('#4a3470')); z.colb(-5.2, Y1 + .6, 0, 5.2, Y1 + .8, 3)
_a = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'z_arcade.py')).read(); G = 0; exec(_a[_a.index('PF = [('):_a.index('k = 0; HOLES')])
for i in range(11): cab(-4.5 + i * .90, AY - .55, 0 + rs.uniform(-2, 2), (i * 5) % 8, True, col=False)
for i in range(4): cab(-4.65, 26.3 + i * .92, 90, (i * 3 + 1) % 8, True, col=False); cab(4.65, 26.3 + i * .92, 270, (i * 3 + 2) % 8, True, col=False)
[emitbox(z, 'arcl', (.72, .45, 1), (x, y, 3.57), (.5, .5, .03), 26) for x in (-2.6, 2.6) for y in (26.6, 29.2)]
# автомат с зайцем: лицом к югу
CX, CY = 0, 23.2; M = TM(CX, CY, 0, 0); bx(z, M, (0, 0, .45), (1.5, 1.5, .90), '#c0386a', 'plastic', .03); bx(z, M, (0, 0, .93), (1.46, 1.46, .05), '#e9c23f', b=.01); [bx(z, M, (sx * .70, sy * .70, 1.65), (.07, .07, 1.45), '#e9c23f', 'metal', .01) for sx in (-1, 1) for sy in (-1, 1)]; bx(z, M, (0, 0, 2.55), (1.5, 1.5, .40), '#c0386a', 'plastic', .03); eq(z, M @ TM(0, -.765, 2.55), 1.4, .38, (1024, 1792, 512, 256), 'clawm', (0, 3.4)); bx(z, M, (0, -.86, .84), (1.0, .26, .08), '#26282c', b=.02); bx(z, M, (-.45, -.755, .40), (.40, .02, .45), '#141416', b=.01); bx(z, M, (0, .70, 1.65), (1.36, .02, 1.36), '#4a1a30', 'plastic', .002)
for a, b in (((-.7, .7), (-.7, -.7)), ((.7, -.7), (.7, .7))): p, q = M @ Vector((*a, .97)), M @ Vector((*b, .97)); glass(z, tuple(p), tuple(q - p), (0, 0, 1.36))
tb(z, M, [(-.165, -.89, .87), (-.165, -.89, 1.005)], .008, '#8a8d90', 'chrome', n=2, sides=6); el(z, M, (-.165, -.89, 1.02), .024, '#b3201a', 'plastic', 10, 7, 0); la(z, M @ TM(.165, -.88, .88), [(.030, 0), (.028, .016), (.001, .018)], '#d9b03a', 'plastic', 14)
p = z.emit('clawl', (1, .87, .72), 0, 34); W2 = [M @ Vector(v) for v in ((-.6, -.62, 2.34), (.6, -.62, 2.34), (.6, -.54, 2.34), (-.6, -.54, 2.34))]; p.add([tuple(v) for v in W2], [(3, 2, 1, 0)], [(0, 0)] * 4, (1, 1, 1), M_['plastic'])
for i in range(70):
    a, b = rng.uniform(-.56, .60), rng.uniform(-.56, .58)
    if a < -.18 and b < -.10: continue
    toyrow(z, lambda s, t, h: tuple(M @ Vector((a, b, 1.03 + rng.uniform(-.03, .10)))), rng.uniform(0, 360), .1, 0, 0, 1, .92)
bx(z, M, (-.42, -.38, .965), (.50, .62, .01), '#0a0a0b', b=.001); z.colb(CX - .78, CY - .92, 0, CX + .78, CY + .82, 2.7); z.mark('claw', CX, CY, .95, 0); z.mark('pane', CX, CY - .705, 1.65, 0, w=1.33, h=1.36)
z.mark('clk', 0, Y1 - .06, 5.62, 0); z.mark('ban', 0, Y0 + .04, 3.9, 180); z.mark('note', 0, 0, 0, 0)
la(z, TM(0, Y1 - .02, 5.62) @ Rm(math.pi / 2), [(.001, .0), (.70, .0), (.76, .015), (.775, .05), (.72, .07), (.69, .05), (.001, .05)], GO, 'chrome', 40)
# гирлянды поперёк и растяжки
for i, y in enumerate((3.2, 7.6, 12.0, 16.4, 20.8)): lights(z, [(X0 + .3, y, H - .7), (-2.6, y + .3, H - 1.55), (2.6, y - .3, H - 1.55), (X1 - .3, y, H - .7)], 30, B=34); tinsel(z, [(X0 + .3, y + .5, H - .6), (-2.6, y + .8, H - 1.35), (2.6, y + .2, H - 1.35), (X1 - .3, y + .5, H - .6)], ('#d9b24a', '#c9ccd6'), .06, 40, .02)
for i in range(26): x, y, L = rs.uniform(X0 + 1.2, X1 - 1.2), rs.uniform(1.5, 23), rs.uniform(.5, 1.5); tb(z, I, [(x, y, H - .02), (x, y, H - L)], .0015, '#dfe3ea', 'chrome', 3, 2); M = TM(x, y, H - L - .12, rs.uniform(0, 180)); [bx(z, M @ Rm(0, k * math.pi / 3), (0, 0, 0), (.012, .004, .26), '#eef2fa', 'plastic', .001) for k in range(3)]; bx(z, M, (0, 0, 0), (.07, .005, .07), '#eef2fa', 'plastic', .001)
z.poster(9, X0 + .235, 8.4 if 0 else .72, 1.9, 90, .55) if 0 else None; z.poster(5, -6.6, Y1 - .02, 1.75, 0, 1.25); z.poster(9, 6.6, Y1 - .02, 1.75, 0, 1.25); z.poster(6 if 0 else 1, 2.6, .02, 1.7, 180, 1.15); z.poster(7, -2.6, .02, 1.7, 180, 1.15); z.poster(8, -4.0, .02, 1.7, 180, .9); z.poster(4, 4.1, .02, 1.7, 180, 1.0)
for x, y in ((0, 5.0), (0, 13.0), (0, 21.0), (-5.5, 8.4), (5.5, 16.2)): z.light('POINT', (x, y, 4.6), 95, (1, .86, .68), 'B')
z.light('POINT', (0, 27.6, 2.4), 60, (.75, .35, 1), 'B'); z.world['B'] = ((1, .92, .82), .10); z.probes(X0 + .8, .8, X1 - .8, 24.2, 1.4, 2.2); z.probes(-4, 25.8, 4, 29, 1.4, 2.2); z.envc = (0, 11, 2.2)
if 'draft' in sys.argv: z.S = 1024
z.go([((.6, -1.6, 1.62), (0, 20, 2.1), 20), ((0, 9, 1.62), (0, 25, 2.7), 20), ((5.8, 21, 1.8), (-6, 3, 1.8), 18), ((1.6, 20.6, 1.6), (0, 23.4, 1.5), 26)], 64, exp=1.0, pspp=20)
