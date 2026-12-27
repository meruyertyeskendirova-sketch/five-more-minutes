"""Бесшовные текстуры помещений: цвет (_c), нормали (_n), шероховатость/металл (_o: G=rough, B=metal)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from u import *
from concurrent.futures import ProcessPoolExecutor
T = A + '/tex/'
def out(name, c, H, px, rough, metal=0.0, q=84, ns=1.0):
    h, w = H.shape; c = np.clip(c, 0, 1); save_img(c, T + name + '_c.webp', q); save_img(normal_map(H, px, True, ns), T + name + '_n.webp', q - 2)
    o = np.stack([np.ones((h, w)), np.clip(np.broadcast_to(rough, (h, w)), .04, 1), np.broadcast_to(metal, (h, w))], -1); save_img(o[::2, ::2], T + name + '_o.webp', 82); log(name)
def grid(N, n, gap, offs=False):
    """маска швов плитки n×n и номер плитки"""
    y, x = np.mgrid[0:N, 0:N] / N * n
    if offs: x = x + .5 * (np.floor(y) % 2)
    fx, fy = x % 1, y % 1; d = np.minimum(np.minimum(fx, 1 - fx), np.minimum(fy, 1 - fy)); idx = (np.floor(x) % n).astype(int) + n * np.floor(y).astype(int); return smooth(gap * .5, gap, d), idx, d
def tint(idx, n, amt, seed): r = np.random.default_rng(seed); return (1 + r.normal(size=n) * amt)[idx]
def N_(N, b, s, **k): return fnoise(N, N, b, s, **k)
def cracks(N, n, seed, w=1.2):
    h = facets(N, N, n, seed); e = np.abs(h * 4 - np.roll(h, 1, 0) - np.roll(h, -1, 0) - np.roll(h, 1, 1) - np.roll(h, -1, 1)); e = (e > np.percentile(e, 96)).astype(np.float32); Y, X = np.mgrid[0:N, 0:N]; q = lambda k, b, a, lo: fnoise(N, N, b, seed + k, lo=lo) * a; e = e[(Y + q(91, 2.2, 16, 3) + q(92, 1.4, 3, 20)).astype(int) % N, (X + q(93, 2.2, 16, 3) + q(94, 1.4, 3, 20)).astype(int) % N]; return np.clip(blur(e, w) * 2.2, 0, 1)
def terrazzo():
    N = 1024; r = np.random.default_rng(1); c = np.ones((N, N, 3), np.float32) * hexc('#bdb19c'); m, idx, d = grid(N, 2, .008); cols = [hexc(k) for k in ('#8d3a2c', '#5d5347', '#ded4bf', '#8b7f6b', '#e8e0cf', '#3f3a34')]
    for s, (cnt, rad) in enumerate(((900, 5), (4200, 2.6), (12000, 1.4))):
        pts = r.random((cnt, 2)) * N
        for x, y in pts:
            R = rad * r.uniform(.6, 1.6); k = int(R + 2); X = np.arange(int(x) - k, int(x) + k + 1); Y = np.arange(int(y) - k, int(y) + k + 1); gx, gy = np.meshgrid(X, Y); a = r.uniform(0, 3.14); u = (gx - x) * math.cos(a) + (gy - y) * math.sin(a); v = -(gx - x) * math.sin(a) + (gy - y) * math.cos(a); mm = np.abs(u) + np.abs(v) * r.uniform(1, 1.9) + .35 * np.maximum(np.abs(u), np.abs(v)) < R * 1.3; c[gy[mm] % N, gx[mm] % N] = cols[r.integers(6)] * r.uniform(.85, 1.1)
    g = N_(N, 2, 3); cr = cracks(N, 5, 4) * smooth(.5, 1.5, N_(N, 2.4, 60)); c = c * tint(idx, 4, .04, 2)[..., None] * (1 + .05 * g[..., None]); dirt = smooth(.5, 2.2, N_(N, 1.8, 5)); c = c * (1 - .38 * dirt[..., None]) * (1 - .5 * cr[..., None]); c = c * m[..., None] + hexc('#6d6353') * (1 - m[..., None]); out('terrazzo', c, m * .0012 - cr * .0008 + N_(N, 1.2, 6, lo=30) * .00004, 2.4 / N, .22 + .28 * dirt + .5 * (1 - m) + .3 * cr)
def lino():
    N = 1024; m, idx, d = grid(N, 4, .012); x = idx % 4; y = idx // 4; ch = ((x + y) % 2).astype(np.float32); c = hexc('#c9c7b2') * ch[..., None] + hexc('#7f9a86') * (1 - ch[..., None]); c = c * tint(idx, 16, .035, 3)[..., None]; g = N_(N, 1.6, 7, lo=3); s = smooth(1.0, 1.35, N_(N, 1.9, 8, aniso=(.5, 1))) ; sc = smooth(1.6, 2.2, N_(N, .9, 9, aniso=(.04, 1), lo=8)); dirt = smooth(.2, 2.4, g); c = c * (1 - .42 * dirt[..., None]) * (1 - .22 * s[..., None]) * (1 - .25 * sc[..., None]); c = c * (.55 + .45 * m[..., None]); out('lino', c, m * .0008 + N_(N, 1.4, 10, lo=6) * .00006, 1.6 / N, .30 + .35 * dirt + .2 * sc + .3 * (1 - m))
def plaster():
    N = 1024; g = N_(N, 2.2, 11); f = N_(N, 1.0, 12, lo=20); c = hexc('#c8bda3') * (1 + .035 * g[..., None] + .02 * f[..., None]); st = N_(N, 2.0, 13, aniso=(1, .12)); drip = smooth(1.0, 2.6, st) * .5; cr = cracks(N, 7, 14, 1.0) * smooth(.3, 1.2, N_(N, 2.2, 15)); pe = smooth(1.55, 1.62, N_(N, 1.9, 16)); c = c * (1 - drip[..., None] * (1 - hexc('#6b5636'))) * (1 - .55 * cr[..., None]); c = c * (1 - pe[..., None]) + hexc('#8e8a80') * (1 + .1 * f[..., None]) * pe[..., None]; edge = np.clip(pe - blur(pe, 3), 0, 1); c = c + .22 * edge[..., None]; out('plaster', c, f * .00025 + g * .0006 - cr * .001 - pe * .0014, 3.0 / N, .82 + .1 * pe - .2 * drip)
def ceiling():
    N = 1024; m, idx, d = grid(N, 2, .02); f = N_(N, .7, 17, lo=60); r = np.random.default_rng(5); h = np.zeros((N, N), np.float32); p = (r.random((5200, 2)) * N).astype(int); h[p[:, 1], p[:, 0]] = 1; h = np.clip(blur(h, 1.1) * 7, 0, 1); st = N_(N, 2.6, 18); ring = np.exp(-((st - 1.35) / .10) ** 2) * .8 + smooth(1.4, 1.8, st) * .45; c = hexc('#cfcbbd') * tint(idx, 4, .05, 6)[..., None]; c = c * (1 - .5 * h[..., None]) * (1 - ring[..., None] * (1 - hexc('#8b6a3a'))) * (1 + .02 * f[..., None]); fr = smooth(.022, .026, d); c = c * fr[..., None] + hexc('#b9b7ae') * (1 - fr[..., None]) * (.75 + .25 * smooth(.0, .018, d))[..., None]; out('ceiling', c, -h * .0018 + fr * -.004 + f * .0001, 1.2 / N, .9)
def concrete():
    N = 1024; g = N_(N, 2.1, 19); f = N_(N, 1.1, 20, lo=14); c = hexc('#85827b') * (1 + .09 * g[..., None] + .05 * f[..., None]); cr = cracks(N, 6, 21, 1.1) * smooth(-.2, .9, N_(N, 2.2, 22)); oil = smooth(1.2, 1.9, N_(N, 2.4, 23)); r = np.random.default_rng(8); po = np.zeros((N, N), np.float32); p = (r.random((900, 2)) * N).astype(int); po[p[:, 1], p[:, 0]] = 1; po = np.clip(blur(po, 1.8) * 16, 0, 1); c = c * (1 - .6 * cr[..., None]) * (1 - .55 * oil[..., None]) * (1 - .4 * po[..., None]); out('concrete', c, g * .0012 + f * .0004 - cr * .0016 - po * .001, 3.0 / N, .86 - .45 * oil)
def tilew():
    N = 1024; m, idx, d = grid(N, 8, .035); c = hexc('#d9d8cb') * tint(idx, 64, .035, 9)[..., None]; g = N_(N, 2, 24); dr = smooth(.7, 2.4, N_(N, 1.9, 25, aniso=(1, .15))); r = np.random.default_rng(11); br = (r.random(64) > .93)[idx].astype(np.float32) * m; c = c * (1 - .4 * dr[..., None]) * (1 + .03 * g[..., None]); c = c * (1 - br[..., None]) + hexc('#8d877b') * br[..., None]; c = c * m[..., None] + hexc('#6f6656') * (1 - m[..., None]); out('tilew', c, m * .0016 - br * .004 + smooth(.03, .12, d) * .0004, 1.2 / N, .16 + .5 * (1 - m) + .3 * dr + .6 * br)
def wood():
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N; n1 = N_(N, 2.4, 26, aniso=(1, .08)); n2 = N_(N, 1.2, 27, aniso=(1, .03), lo=10); g = .5 + .5 * np.sin((x * 9 + n1 * .32) * 2 * math.pi); c = hexc('#7a5230') * (1 - .28 * g[..., None]) * (1 + .10 * n2[..., None]) + .03 * n1[..., None]; w = smooth(1.2, 2.2, N_(N, 1.7, 28)); c = c * (1 - w[..., None] * .3); out('wood', c, n2 * .00012 + g * .00006, 1.2 / N, .42 + .1 * n2 + .3 * w)
def metal():
    N = 1024; g = N_(N, 2, 29); f = N_(N, 1, 30, lo=25); ru = smooth(1.15, 1.7, N_(N, 1.7, 31, lo=2)); ch = smooth(1.9, 2.0, N_(N, 1.3, 32, lo=10)); sc = smooth(2.0, 2.6, N_(N, .8, 33, aniso=(.05, 1), lo=6)); c = np.ones((N, N, 3)) * .80 * (1 + .03 * g[..., None]); k = np.clip(ru * .85 + ch, 0, 1); c = c * (1 - k[..., None]) + (hexc('#6a3c1e') * (1 + .3 * f[..., None])) * k[..., None]; c = c * (1 - .3 * sc[..., None]); out('metal', c, f * .00003 + k * f * .0004 - k * .0003, 1.0 / N, .38 + .45 * k + .1 * sc + .03 * g, 0)
def shutter():
    N = 512; y = np.mgrid[0:N, 0:N][0] / N * 8; s = y % 1; h = np.sqrt(np.clip(1 - (2 * s - 1) ** 2 * .96, 0, 1)); g = N_(N, 1.9, 34); ru = smooth(1.0, 1.9, N_(N, 1.7, 35, aniso=(1, .3))); c = hexc('#a7a9a6') * (.62 + .38 * h[..., None]) * (1 + .05 * g[..., None]) * (1 - ru[..., None]) + hexc('#6b4428') * ru[..., None] * (.7 + .3 * h[..., None]); out('shutter', c, h * .010, .64 / N, .42 + .4 * ru, .25 * (1 - ru), ns=.8)
def carpet():
    N = 1024; r = np.random.default_rng(12); y, x = np.mgrid[0:N, 0:N]; c = np.ones((N, N, 3)) * hexc('#17142a'); cols = ['#e0457b', '#2fb7c9', '#e9c23f', '#7a4fd0', '#4fcf7a', '#e8703a']
    for i in range(46):
        px_, py_ = r.random(2) * N; k = hexc(cols[i % 6]) * r.uniform(.6, .95); s = r.uniform(28, 62); a = r.uniform(0, 6.28); dx = (x - px_ + N / 2) % N - N / 2; dy = (y - py_ + N / 2) % N - N / 2; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); t = i % 4
        m = (np.abs(np.hypot(u, v) - s * .7) < 5) if t == 0 else (np.abs(v - s * .28 * np.sign(np.sin(u / s * 7))) < 5) & (np.abs(u) < s * 1.3) if t == 1 else (np.abs(v) < 5) & (np.abs(u) < s) if t == 2 else (np.maximum(np.abs(u) * .87 + v * .5, -v) < s * .5) & ~(np.maximum(np.abs(u) * .87 + v * .5, -v) < s * .5 - 7); c[m] = k
    f = N_(N, .5, 36, lo=80); st = smooth(1.0, 1.7, N_(N, 2.2, 37)); c = c * (1 + .16 * f[..., None]) * (1 - .45 * st[..., None]) * .8 + .012; out('carpet', c, f * .0006, 3.2 / N, .96)
def brick():
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N; v = y * 12; u = x * 4 + .5 * (np.floor(v) % 2); fu, fv = u % 1, v % 1; d = np.minimum(np.minimum(fu, 1 - fu) * 3.4, np.minimum(fv, 1 - fv)); m = smooth(.05, .11, d); idx = (np.floor(u) % 4).astype(int) + 4 * np.floor(v).astype(int); g = N_(N, 1.6, 38, lo=4); c = hexc('#8f5a44') * tint(idx, 48, .13, 13)[..., None] * (1 + .08 * g[..., None]); c = c * m[..., None] + hexc('#8d877c') * (1 - m[..., None]) * (1 + .05 * g[..., None]); s = smooth(.7, 2.2, N_(N, 2, 39, aniso=(1, .2))); c = c * (1 - .45 * s[..., None]); out('brick', c, m * .006 + g * .0008, 1.0 / N, .88)
def snow():
    N = 1024; g = N_(N, 2.4, 40); f = N_(N, 1.5, 41, lo=8); t = smooth(.8, 1.9, N_(N, 1.8, 42)); c = hexc('#d5dbe6') * (1 + .03 * g[..., None] + .02 * f[..., None]) * (1 - .30 * t[..., None]); out('snow', c, g * .012 + f * .003, 3.0 / N, .72 + .1 * f)
def asphalt():
    N = 1024; g = N_(N, 2.2, 43); f = N_(N, .5, 44, lo=70); sn = smooth(-.1, .9, N_(N, 1.9, 45) + .3 * f); ice = smooth(.8, 1.4, N_(N, 2.4, 46)); c = hexc('#33343a') * (1 + .14 * f[..., None] + .08 * g[..., None]); c = c * (1 - sn[..., None]) + hexc('#c3c9d6') * sn[..., None]; out('asphalt', c, f * .0008 + sn * .008, 3.0 / N, (.85 - .6 * ice * (1 - sn)))
def cardb():
    N = 512; f = N_(N, 1, 47, lo=20, aniso=(1, .2)); g = N_(N, 2, 48); s = np.sin(np.arange(N) / N * 2 * math.pi * 48)[None, :] * np.ones((N, 1)); c = hexc('#a97f4e') * (1 + .04 * f[..., None] + .05 * g[..., None] + .025 * s[..., None]); st = smooth(1.1, 2, N_(N, 2.2, 49)); c = c * (1 - .35 * st[..., None]); out('cardb', c, s * .00025 + g * .0006, .6 / N, .88)
def mats_():
    N = 1024; y, x = np.mgrid[0:N, 0:N] / N * 4; tx = x + .16 * np.sin(y * 2 * math.pi * 2) * 0; ix, iy = np.floor(x).astype(int) % 4, np.floor(y).astype(int) % 4; fx, fy = x % 1, y % 1
    def tab(f, g): return ((np.abs(((f * 3) % 1) - .5) < .26) & True)
    ox = ((fx < .07) & tab(fy, 0)); oy = ((fy < .07) & tab(fx, 0)); jx = (ix - ox) % 4; jy = (iy - oy) % 4; cols = np.array([hexc(k) for k in ('#c44a3c', '#d8a93a', '#3f78b0', '#5b9a55')]); k = (jx + 2 * jy + jy // 2) % 4; c = cols[k]; e = ((np.roll(k, 2, 0) != k) | (np.roll(k, 2, 1) != k)).astype(np.float32); e = blur(e, 1.2); f = N_(N, .8, 50, lo=50); g = N_(N, 1.9, 51); d = smooth(.4, 2.2, g); c = c * (1 - .6 * e[..., None]) * (1 + .05 * f[..., None]) * (1 - .42 * d[..., None]) * .85; out('puzzle', c, -e * .003 + f * .0003, 2.0 / N, .8)
def wallpaper():
    N = 1024; c = np.ones((N, N, 3)) * hexc('#8fb2c4'); y, x = np.mgrid[0:N, 0:N]; r = np.random.default_rng(14)
    for i in range(14): cx, cy = r.random(2) * N; s = r.uniform(26, 46); w = np.zeros((N, N), bool); [w.__ior__(np.hypot((x - cx - dx * s + N / 2) % N - N / 2, (y - cy - dy * s + N / 2) % N - N / 2) < s * k) for dx, dy, k in ((0, 0, .8), (.9, .15, .6), (-.9, .2, .55), (.35, -.4, .6))]; c[w] = hexc('#dfe6e2')
    g = N_(N, 2, 52); f = N_(N, .9, 53, lo=30); st = smooth(.9, 2.2, N_(N, 2, 54, aniso=(1, .15))); c = c * (1 + .03 * f[..., None] + .04 * g[..., None]) * (1 - st[..., None] * .45 * (1 - hexc('#7a6238'))); out('wallpaper', c, f * .0002 + g * .0005, 2.2 / N, .85)
def fabricred():
    N = 512; w = np.sin(np.arange(N) / N * 2 * math.pi * 90); h = w[None] * .5 + w[:, None] * .5; g = N_(N, 2, 55); c = np.ones((N, N, 3)) * .78 * (1 + .05 * h[..., None] + .08 * g[..., None]); out('fabric', c, h * .0003, .4 / N, .95)
ALL = [terrazzo, lino, plaster, ceiling, concrete, tilew, wood, metal, shutter, carpet, brick, snow, asphalt, cardb, mats_, wallpaper, fabricred]
if __name__ == '__main__':
    k = sys.argv[-2:]; i, n = int(k[0]), int(k[1])
    for f in ALL[i::n]: f()
