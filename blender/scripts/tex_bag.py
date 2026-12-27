"""Текстуры Шуршика: крафт-бумага, складки, печать, грязь, скотч."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from u import *
Wd, Hg = 4096, 2048; BW, BD, BH = 0.98, 0.5, 1.34; BP = 2 * (BW + BD); px = BP / Wd
def make():
    # высоты: крупные складки уйдут и в геометрию, мелкие — только в нормали
    big = facets(Hg // 4, Wd // 4, 70, 5); big = np.repeat(np.repeat(big, 4, 0), 4, 1); big = blur(big, 5)
    mid = facets(Hg // 2, Wd // 2, 420, 6); mid = np.repeat(np.repeat(mid, 2, 0), 2, 1); mid = blur(mid, 1.6)
    sm = facets(Hg, Wd, 3600, 7); sm = blur(sm, 0.8); fib = fnoise(Hg, Wd, 1.0, 8, lo=30, hi=900, aniso=(1, 0.35))
    H = big * 0.0165 + mid * 0.0062 + sm * 0.0011 + fib * 0.00007
    np.save(os.path.join(OUT, 'bag_h.npy'), (big * 0.0165 + mid * 0.0062)[::8, ::8].astype(np.float32))
    nm = normal_map(mid * 0.0020 + sm * 0.0011 + fib * 0.00006, px); save_img(nm[::2, ::2], A + '/tex/bag_n.webp', 86)
    # заломы — где сходятся плоскости
    def crease(h, s): return np.abs(h * 4 - np.roll(h, s, 0) - np.roll(h, -s, 0) - np.roll(h, s, 1) - np.roll(h, -s, 1))
    cr = crease(mid, 3); cr = blur(cr / np.percentile(cr, 99), 1.2); cs = crease(sm, 2); cs = blur(cs / np.percentile(cs, 99), 0.8); cb = crease(big, 6); cb = blur(cb / np.percentile(cb, 99.5), 3)
    wear = np.clip(cr * 1.1 + cs * 0.45 + cb * 1.2, 0, 1)
    base = hexc('#b98b58') * (1 + 0.035 * fnoise(Hg, Wd, 1.2, 11, lo=20)[..., None]) * (1 + 0.05 * fnoise(Hg, Wd, 2.6, 12)[..., None])
    r = np.random.default_rng(3); sp = blur((r.random((Hg, Wd)) > 0.9993).astype(np.float32), 0.9) * 6; base = base * (1 - 0.35 * np.clip(sp, 0, 1)[..., None])
    base = base * (1 - 0.13 * np.clip(cr, 0, 1)[..., None]) + 0.10 * np.clip(cb + cr * 0.6, 0, 1)[..., None] * smooth(0.2, 1.4, fnoise(Hg, Wd, 2, 14))[..., None]
    p = load_img(SRC + '/bag_print.png'); ink, a = p[..., :3], p[..., 3]
    fl = smooth(0.42, 0.75, wear + 0.16 * fnoise(Hg, Wd, 1.3, 15, lo=12)) * 0.85 + 0.10; a2 = np.clip(a * (1 - fl * 0.9) * (0.93 + 0.05 * fnoise(Hg, Wd, 1.0, 16, lo=40)), 0, 1)[..., None]
    ink = ink * 0.93 + 0.02; c = base * (1 - a2) + ink * (0.35 + 0.65 * base / hexc('#b98b58')) * a2
    y = np.linspace(1, 0, Hg)[:, None]; n1 = fnoise(Hg, Wd, 2.4, 20); n2 = fnoise(Hg, Wd, 1.7, 21, lo=4)
    # грязь снизу, жирные пятна, потёки
    dirt = smooth(0.35, -0.02, y + 0.07 * n1) * 0.75 + smooth(1.5, 2.6, n1 + 0.3 * n2) * 0.5; st = fnoise(Hg, Wd, 2.2, 23, aniso=(1.0, 0.16)); drip = smooth(1.2, 2.4, st) * smooth(0.1, 0.8, y) * 0.55
    c = c * (1 - np.clip(dirt * 0.8 + drip, 0, 0.88)[..., None] * (1 - hexc('#2c1d12')))
    oil = smooth(1.15, 1.35, fnoise(Hg, Wd, 3.0, 25)); c = c * (1 - 0.25 * oil[..., None] * (1 - hexc('#8a5a2a')))
    # тёмно-красные засохшие брызги у рта
    U, V = np.meshgrid(np.arange(Wd) * px, (1 - np.arange(Hg) / Hg) * BH); d = np.hypot((U - 0.49) / 0.42, (V - 0.36) / 0.26); mouth = smooth(1.15, 0.1, d) * smooth(0.7, 1.5, fnoise(Hg, Wd, 1.9, 27, lo=6) + 0.6 * st); mouth = np.where(V < 0.60, mouth, 0)
    c = c * (1 - 0.82 * mouth[..., None]) + hexc('#3a0d08') * 0.82 * mouth[..., None]
    rough = 0.80 + 0.05 * n2 - 0.32 * oil - 0.25 * a2[..., 0] - 0.2 * mouth
    # скотч
    def tape(x, yy, w, h, ang):
        nonlocal c, rough
        ca, sa = math.cos(ang), math.sin(ang); u = (U - x) * ca + (V - yy) * sa; v = -(U - x) * sa + (V - yy) * ca; jag = 0.004 * np.sign(np.sin(v * 900)); m = ((np.abs(u) < w / 2 + jag) & (np.abs(v) < h / 2)).astype(np.float32); edge = m * smooth(h / 2 - 0.004, h / 2, np.abs(v)); m = m[..., None]
        c = c * (1 - m) + (c * hexc('#d8a860') * 1.05 + 0.05) * m; c = c * (1 - 0.25 * edge[..., None]); rough = rough * (1 - m[..., 0]) + 0.22 * m[..., 0]
    tape(0.80, 1.20, 0.26, 0.05, -0.6); tape(0.10, 0.47, 0.30, 0.05, 1.1); tape(1.25, 0.9, 0.34, 0.05, 0.3); tape(2.35, 0.5, 0.5, 0.05, 0.05); tape(2.8, 0.8, 0.3, 0.05, -0.8)
    save_img(c, A + '/tex/bag_c.webp', 88); save_img(np.clip(rough, 0.1, 1)[::4, ::4], A + '/tex/bag_r.webp', 80); save_img(c[::4, ::4], OUT + '/bag_c.png')
    log('bag', [os.path.getsize(A + '/tex/bag_%s.webp' % k) // 1024 for k in 'cnr'])
make()
p = load_img(SRC + '/bag_print.png'); base = hexc('#c99a62') * (1 + 0.02 * fnoise(Hg, Wd, 1.2, 11, lo=20)[..., None]); a = p[..., 3:]; save_img((base * (1 - a) + p[..., :3] * a)[::2, ::2], OUT + '/bag_clean.png')
