"""Новые звуки: трость, ветер из двери, толпа, которая оборачивается."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from au import *
what = sys.argv[-1]
def click(d, lo, hi): return noise(d, lo, hi) * np.exp(-T(d) / (d * .28))
def thump(f0, f1, d, tau): f = np.geomspace(f0, f1, int(d * SR)); return sine(f, d) * dec(d, tau)
def grains(d, n, lo, hi, w=(.0008, .004), shape=lambda q: 1.):
    o = np.zeros(int(d * SR)); r = np.random.default_rng(int(d * 1000) + n)
    for _ in range(n): L = int(r.uniform(*w) * SR) + 8; i = r.integers(0, max(1, len(o) - L)); o[i:i + L] += r.normal(size=L) * np.exp(-np.linspace(0, 5, L)) * r.random() ** 2 * shape(i / len(o))
    return filt(o, lo, hi)
def step(k, r, soft_=1.): return mix((click(.018, 500, 3200 + r.uniform(0, 1500)), 0, .55 * soft_), (thump(135 + r.uniform(-15, 25), 58, .10, .030), 0, .8), (noise(.16, 500, 3200) * env(.16, .02, .12), .02, .30 + .25 * r.random()))
if what in ('all', 'ch1'):
    for i in range(3): save('cane%d' % (i + 1), verb(mix((click(.010, 1400, 7000 + i * 500), 0, 1), (sine(860 + i * 70, .10) * dec(.10, .016), 0, .55), (sine(2140 + i * 120, .06) * dec(.06, .008), 0, .3), (thump(240, 120, .07, .018), 0, .8)), .7, .22), 80, p=.75)
    d = 9.; t = T(d); g = np.clip(np.interp(t, [0, .5, 1.6, 4, 7, 9], [0, 1, .62, .5, .32, 0]), 0, 1); lfo = 1 + .35 * np.interp(t, np.linspace(0, d, 24), np.random.default_rng(3).normal(size=24)); w = noise(d, 140, 900, 1.5) * 1.0 + peak(noise(d, 200, 2600, 1.2), 620, 6, 5) * .35 + noise(d, 2500, 8000) * .12; save('wind_in', w * g * np.clip(lfo, .3, 2), 96, p=.8)
    r = np.random.default_rng(12); d = 12.; L = []                                                            # 214 пар ног
    for i in range(520):
        t0 = 2.5 + abs(r.normal()) * 1.0 + r.uniform(0, 5.2); far = r.random(); x = step(i, r); L.append((filt(x, 80, 5200 - 3800 * far), min(t0, d - .4), (.95 - .75 * far) * r.uniform(.4, 1)))
    for i in range(4): L.append((step(i, r), .75 + i * .55, .85))
    ru = noise(d, 1600, 7500) * np.interp(T(d), [0, .4, 2.4, 4.2, 7.5, 9.6, 12], [0, .05, .06, .5, 1, .25, 0]) * (1 + .5 * np.interp(T(d), np.linspace(0, d, 90), r.normal(size=90))); lo = noise(d, 30, 110) * np.interp(T(d), [0, 2.4, 6.5, 9.5, 12], [0, .1, 1, .7, 0])
    save('crowd_turn', verb(mix(*L, (ru, 0, .22), (lo, 0, .9)), 3.0, .55, 3000)[:int(d * SR)], 112, p=.9)
    r = np.random.default_rng(5); save('crowd_tilt', verb(mix((grains(.6, 900, 1500, 9000, (.0006, .004), lambda q: math.sin(q * 3.1)), 0, 1), (noise(.5, 1800, 8000) * env(.5, .10, .3), 0, .35), (thump(70, 36, .5, .18), .05, 1.2)), 2.6, .5, 3000), 96, p=.85)
json.dump(META, open(W + '/tools/out/m_sfx2_%s.json' % what, 'w')); print('[sfx2', len(META), sum(os.path.getsize(AU + '/%s.mp3' % k) for k in META) // 1024, 'KB')
