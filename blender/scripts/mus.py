import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from au import *
import json as _j
HZ = lambda n: 440 * 2 ** ((n - 69) / 12); MOT = [64, 71, 77, 67, 74]
def ep(n, d, v=1.0): f = HZ(n); t = T(d); return v * np.sin(2 * math.pi * f * t + 1.1 * v * np.exp(-t * 3) * np.sin(2 * math.pi * f * t) + .25 * np.exp(-t * 9) * np.sin(2 * math.pi * 14 * f * t)) * np.exp(-t * 1.3) * env(d, .004, .08) * (1 + .12 * np.sin(2 * math.pi * 5.2 * t))
def vib(n, d, v=1.0): t = T(d); return v * (np.sin(2 * math.pi * HZ(n) * t) + .22 * np.sin(2 * math.pi * HZ(n) * 4 * t) * np.exp(-t * 7)) * np.exp(-t * 1.5) * (1 + .3 * np.sin(2 * math.pi * 5.5 * t)) * env(d, .003, .1)
def spad(ns, d, a=1.0, r=1.0, br=1400, det=.006, seed=3): rr = np.random.default_rng(seed); return filt(sum(saw(HZ(n) * (1 + det * q), d, 14) * .5 for n in ns for q in (-1, .3, 1.1)), 60, br, 1) * env(d, a, r, 1) / len(ns)
def bass(n, d, v=1.0): t = T(d); f = HZ(n); return v * np.tanh(1.6 * (np.sin(2 * math.pi * f * t) + .3 * np.sin(4 * math.pi * f * t))) * np.exp(-t * 1.6) * env(d, .006, .05)
def piano(n, d, v=1.0): t = T(d); f = HZ(n); B = .00035; return v * sum(np.sin(2 * math.pi * f * k * math.sqrt(1 + B * k * k) * t) / k ** 1.25 * np.exp(-t * (.7 + .42 * k * (f / 260) ** .5)) for k in range(1, 12) if f * k < 15000) * env(d, .002, .12) * .6 + v * .05 * noise(d, 200, 2500) * np.exp(-t * 90)
def toyp(n, d=1.2, v=1.0): t = T(d); f = HZ(n); return v * sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3.4), (2.76, .5, 6), (5.4, .3, 11), (8.9, .12, 18))) + v * .08 * noise(d, 1500, 7000) * np.exp(-t * 120)
kick = lambda: (lambda t: np.sin(2 * math.pi * np.cumsum(44 + 130 * np.exp(-t * 34)) / SR) * np.exp(-t / .11))(T(.4)) * 1.3
hat = lambda d=.05: noise(d, 6500, 14000) * dec(d, d / 4) * .5
clap = lambda: mix((noise(.02, 900, 5000) * dec(.02, .005), 0, 1), (noise(.02, 900, 5000) * dec(.02, .005), .012, 1), (noise(.18, 900, 5000) * dec(.18, .035), .024, 1)) * .7
def crk(d=.2): return noise(d, 1500, 9000) * dec(d, d / 5) * (R.random(int(d * SR)) > .7)
def wow(x, dep=.0016, rate=.55): n = len(x); i = np.arange(n) + dep * SR * np.sin(2 * math.pi * rate * np.arange(n) / SR) + dep * .25 * SR * np.sin(2 * math.pi * 6.1 * np.arange(n) / SR); return np.interp(i, np.arange(n), x)
def fit(x, d): n = int(round(d * SR)); y = np.zeros(n); k = 0  # хвост петли заворачиваем в начало
def wrap(x, d):
    n = int(round(d * SR)); y = np.zeros(n)
    for i in range(0, len(x), n): s = x[i:i + n]; y[:len(s)] += s
    return y
def st(a, b): return np.stack([a, b], 1)
def wide(x, d, wet=.3, hi=5000, loop=0):
    y = [conv(x, ir(d, 160, hi, s)) for s in (11, 12)]; n = len(y[0]); o = np.stack([np.pad(x, (0, n - len(x))) + wet * k for k in y], 1); return np.stack([wrap(o[:, 0], loop), wrap(o[:, 1], loop)], 1) if loop else o
def seq(notes, inst, dt, **k): return mix(*[(inst(n, *a), i * dt, 1) for i, (n, *a) in enumerate(notes)])
JOB = sys.argv[-1]
def do_mel():
    dt = .62; ev = []
    for rep in range(2): ev += [(mbox(HZ(n + 12), 2.6), rep * dt * 8 + i * dt, .8) for i, n in enumerate(MOT)] + [(mbox(HZ(n + 24), 1.8), rep * dt * 8 + i * dt + dt / 2, .16) for i, n in enumerate(MOT[::-1])]
    ev += [(mbox(HZ(86), 1.6), dt * 14 + i * .31, .5 * .82 ** i) for i in range(9)]; save('mel', wide(wow(mix(*ev), .001), 2.2, .35), 112, p=.6)
    save('mel_stuck', wide(wrap(mix(*[(mbox(HZ(86), 1.2), i * .31, .6 + .1 * (i % 2)) for i in range(8)]), 8 * .31), 1.6, .4, loop=8 * .31), 80, loop=True, p=.5)
    save('chime', wide(mix(*[(vib(n, 1.8), i * .42, .8) for i, n in enumerate((76, 83, 79, 86))]), 2.4, .5), 88, p=.5)
def do_muzak():
    b = 60 / 92; bar = 4 * b; ch = [([60, 64, 67, 71, 74], 36), ([65, 67, 72, 74, 77], 43), ([57, 64, 67, 71, 72], 45), ([62, 65, 69, 72, 76], 38), ([60, 64, 67, 71, 74], 36), ([65, 67, 72, 74, 77], 43), ([64, 67, 71, 74], 40), ([65, 69, 71, 76], 43), ([60, 64, 67, 71, 74], 36), ([65, 67, 72, 74, 77], 43), ([57, 64, 67, 71, 72], 45), ([62, 65, 69, 71], 43)]; ev = []
    for i, (c, r) in enumerate(ch):
        t0 = i * bar; ev += [(sum(ep(n, b * 1.3, .5) for n in c), t0 + q * b, .22) for q in (0, 1.5, 2.5)]; ev += [(bass(r + (0 if q < 2 else 7), b * 1.4), t0 + q * b, .42) for q in (0, 1.5, 2, 3.5)]; ev += [(hat(.06), t0 + q * b / 2, .20 if q % 2 else .32) for q in range(8)] + [(crk(.05), t0 + q * b, .22) for q in (1, 2.5, 3.5)]
        if i % 2 == 0: ev += [(vib(MOT[0] + 12, b * 2.4), t0, .5), (vib(MOT[1] + 12, b * 2), t0 + 2 * b, .5)]
        else: ev += [(vib(MOT[2] + 12, b * 1.6), t0, .5), (vib(MOT[3] + 12, b * 1.2), t0 + 1.5 * b, .5), (vib(MOT[4] + 12, b * 2.4), t0 + 2.5 * b, .5)]
    x = wow(wrap(mix(*ev), 12 * bar), .0022, 6 / (12 * bar)); save('muzak', wide(filt(x, 180, 4200), 1.6, .30, 3500, loop=12 * bar), 96, loop=True, p=.6)
def do_jingle():
    b = .5; ev = []; pr = [([60, 64, 67], 36), ([59, 62, 67], 43), ([57, 60, 64], 45), ([60, 65, 69], 41)]
    for i in range(8):
        c, r = pr[i % 4]; t0 = i * 2; ev += [(sum(ep(n, .5, .6) for n in c), t0 + q * b, .25) for q in (0, .5, 1.5, 2.5, 3)]; ev += [(bass(r, .5), t0 + q * b, .45) for q in (0, 1, 2, 3)] + [(clap(), t0 + q * b, .35) for q in (1, 3)] + [(kick(), t0 + q * b, .4) for q in (0, 2)] + [(hat(), t0 + q * b / 2, .3) for q in range(8)]
        ev += [(bell(HZ(n + 12), 1.2, .7), t0 + q * b, .22) for n, q in (((64, 0), (71, 1.5)) if i % 2 == 0 else ((77 - 1 + 1, 0), (67, 1), (74, 2)))]
    ev = [e for e in ev if e[1] < 15.8]; ev += [(sum(ep(n, 3.4, .6) for n in (60, 64, 67, 72)), 17.1, .35), (bell(HZ(84), 3, .8), 17.1, .3)] + [(bell(HZ(n + 12), 1.8, .8), 17.6 + i * .42, .3) for i, n in enumerate(MOT)] + [(bass(36, 2.5), 17.1, .5)]; save('jingle', wide(filt(mix(*ev), 90, 7000), 1.0, .15), 96, p=.55)
def do_chase1():
    b = 60 / 146; L = 32 * b; ev = []
    for i in range(32):
        t0 = i * b; ev += [(kick(), t0, .85), (hat(.04), t0 + b / 2, .5), (crk(.16), t0 + b / 2, .8 if i % 2 else .35)]; root = 38 if (i // 8) % 2 == 0 else 39
        ev += [(filt(saw(HZ(root + (12 if q % 3 == 2 else 0)) , b / 4 * .95, 18), 50, 900 + 500 * (i % 8) / 8) * env(b / 4 * .95, .003, .03), t0 + q * b / 4, .42) for q in range(4)]
        if i % 8 == 7: ev += [(noise(.3, 900, 8000) * dec(.3, .08), t0 + b / 2, .7)]
    for k in range(2): ev += [(sum(saw(HZ(n) * q, b * 1.6, 12) for q in (.994, 1.006)) * env(b * 1.6, .02, .1), (k * 16 + 8 + i * 1.5) * b, .16) for i, n in enumerate(MOT)]
    ev += [(spad([62, 63, 68, 74], L / 2, 1.5, .4, 2600), 0, .5), (spad([63, 64, 69, 75], L / 2, 1.5, .4, 3200), L / 2, .55)]; ev += [(np.tanh(2 * sine(np.linspace(1500, 1720, int(b * 2 * SR)) + 30 * np.sin(T(b * 2) * 60), b * 2)) * env(b * 2, .2, .2), 14 * b, .07), (np.tanh(2 * sine(np.linspace(1720, 1500, int(b * 2 * SR)) + 30 * np.sin(T(b * 2) * 60), b * 2)) * env(b * 2, .2, .2), 30 * b, .07)]; save('chase1', wide(soft(wrap(mix(*ev), L), .9), .9, .14, loop=L), 128, loop=True, p=.85)
def do_chase2():
    b = 60 / 134; L = 32 * b; ev = []; sq = lambda n, d: np.sign(sine(HZ(n), d) + .3) * env(d, .002, d * .5) * .5
    for i in range(32):
        t0 = i * b; ev += [(kick(), t0, .8), (kick(), t0 + b * .75, .4 if i % 4 == 3 else 0)]; tr = [0, 0, 1, -1][(i // 8) % 4]
        ev += [(filt(sq(MOT[(i * 4 + q) % 5] + tr + (12 if (i // 4) % 2 else 0), b / 4), 200, 5200), t0 + q * b / 4, .20) for q in range(4)]; ev += [(np.tanh(3 * saw(HZ(28 + tr), b * .45, 20)) * env(b * .45, .004, .05), t0 + q * b / 2, .36) for q in range(2)]
        if i % 2: ev += [(sum(R.uniform(.5, 1) * np.sin(2 * math.pi * f * T(.35)) * np.exp(-T(.35) / .06) for f in (310, 737, 1290, 2110, 3370)), t0, .28), (noise(.12, 700, 7000) * dec(.12, .03), t0, .6)]
        if i % 8 in (5, 6): ev += [(toyp(MOT[i % 5] + 24, .6), t0 + q * b / 3, .13) for q in range(3)]
    ev += [(spad([52, 58, 64, 65], L, 3, .6, 1800), 0, .35)]; save('chase2', wide(soft(wrap(mix(*ev), L), .95), .8, .12, loop=L), 128, loop=True, p=.85)
def do_tension():
    L = 24.; t = T(L + 2); a = [sum(np.sin(2 * math.pi * HZ(n) * (1 + .0025 * np.sin(2 * math.pi * r * t + p + s)) * t) * (.5 + .5 * np.sin(2 * math.pi * r * .7 * t + p * 2 + s)) * g for n, r, p, g in ((38, .05, 0, 1), (39, .04, 1, .7), (50, .07, 2, .4), (75, .06, 3, .07), (76, .08, 4, .07), (81, .05, 5, .05))) + .25 * noise(L + 2, 60, 300) for s in (0, 1.7)]; k = mix(*[(filt(R.normal(size=900), 1500, 6000) * np.exp(-np.arange(900) / 120), i * 1.0, .18) for i in range(int(L))]); o = []
    for x in a: y = loopify(x, 2.0); y[:len(k)] += conv(k, ir(1.2, 300, 5000, 4))[:len(y)][:len(k)] * .8 + k * .4; o.append(y)
    save('tension', st(*o), 96, loop=True, p=.6)
def do_finale():
    ev = [(mbox(HZ(n + 12), 3.4), 1 + r * 9.2 + i * 1.25, .6) for r in range(3) for i, n in enumerate(MOT)] + [(spad(c, 9.6, 3, 3, 1100, .004), r * 9.2, .8) for r, c in enumerate(([48, 55, 64, 71], [43, 53, 60, 67, 74], [45, 52, 60, 67]))] + [(piano(n, 4), 1 + 9.2 * r + q, .16) for r, nn in enumerate(((60, 64, 71), (55, 65, 74), (57, 64, 72))) for q, n in enumerate(nn)]
    ev += [(mbox(HZ(86), 1.6), 28.5 + i * (.9 - .02 * i), .4 * .95 ** i) for i in range(16)] + [(spad([46, 53, 61, 62, 74], 14, 6, 6, 900, .010), 27.5, .9)]; save('finale', wide(mix(*ev), 3.0, .45, 4200), 128, p=.6)
    d = 22; n = int(d * SR); r = np.linspace(0, 1, n); x = [sum(saw(HZ(q) * (1 + .003 * np.sin(2 * math.pi * (.1 + .03 * i) * T(d) + s * 2 + i)), d, 10) for i, q in enumerate((26, 38, 45, 50, 57, 62, 63, 69, 74, 75))) * r ** 1.6 * .12 + filt(np.random.default_rng(int(s * 10) + 2).normal(size=n), 200, 2600) * r ** 2 * (.5 + .5 * np.sin(2 * math.pi * .28 * T(d))) * .5 for s in (0, 1)]; save('hall_rise', st(*[np.tanh(filt(q, 30, 3600) * 1.2) for q in x]), 112, p=.85)
def do_credits():
    b = 60 / 78; bar = 4 * b; ev = []; pr = [([48, 55, 64, 71], 36), ([43, 55, 65, 74], 43), ([45, 57, 64, 72], 33), ([41, 57, 65, 76], 41), ([48, 55, 64, 71], 36), ([43, 53, 67, 74], 43), ([40, 55, 64, 71], 40), ([45, 52, 61, 67], 33)]
    for i in range(22):
        c, r = pr[i % 8]; t0 = i * bar; pat = [0, 1, 2, 3, 2, 1, 2, 3]; ev += [(piano(c[p], 1.8), t0 + q * b / 2, .20 + .05 * (q == 0)) for q, p in enumerate(pat)]; ev += [(spad(c[1:], bar * 1.15, 1.2, 1.2, 1200 + 40 * i, .004), t0, .5 if i > 3 else .25)]
        if i >= 4: ev += [(bass(r, bar * .9), t0, .5), (bass(r + 7, b), t0 + 2.5 * b, .3)]
        if i >= 6: ev += [(kick(), t0 + q * b, .35) for q in (0, 2, 2.5)] + [(clap(), t0 + q * b, .16) for q in (1, 3)] + [(hat(), t0 + q * b / 2, .16) for q in range(8)]
        ev += [(mbox(HZ(MOT[k] + 12), 3), t0 + q * b, .34) for k, q in (((0, 0), (1, 2)) if i % 2 == 0 else ((2, 0), (3, 1.5), (4, 2.5)))]
    ev += [(mbox(HZ(86), 1.6), 22 * bar + i * .42, .42 * .84 ** i) for i in range(12)] + [(spad([38, 45, 53, 62], 7, 1, 5, 900), 22 * bar, .5)]; save('credits', wide(mix(*ev), 2.2, .28, 5200), 128, p=.75)
def do_menu():
    L = 32.; ev = [(mbox(HZ(n + 12), 4), 2 + i * 2.2, .30) for i, n in enumerate(MOT)] + [(mbox(HZ(86), 3), 14.5 + i * 1.5, .22 * .8 ** i) for i in range(6)] + [(mbox(HZ(n + 12), 4), 23 + i * 1.6, .16) for i, n in enumerate((64, 71, 78))]; x = wide(wow(mix(*ev), .002), 3.2, .8, 3800, loop=L); t = T(L + 3); a = [loopify(sum(np.sin(2 * math.pi * HZ(n) * t * (1 + .001 * np.sin(t * .4 + s))) * (.55 + .45 * np.sin(2 * math.pi * r * t + s)) for n, r in ((28, .05), (40, .07), (47, .03), (52, .04))) * .35 + filt(np.random.default_rng(int(s * 9) + 5).normal(size=len(t)), 120, 700) * .35 * (.6 + .4 * np.sin(2 * math.pi * .06 * t + s)), 3.0) for s in (0, 1.3)]; save('menu', x * .9 + st(*a) * .30, 112, loop=True, p=.6)
    b = .46; m = [64, 67, 71, 77, 76, 71, 67, 74, 72, 67, 64, 71, 69, 65, 62, 67]; ev = [(toyp(n + 12, 1.4), i * b * (1 + .02 * math.sin(i)), .5) for i, n in enumerate(m * 2)] + [(toyp(n, 1.6), i * 4 * b, .4) for i, n in enumerate((48, 53, 57, 55) * 2)]; save('kidsbox', wide(wow(wrap(mix(*ev), 32 * b), .003, 2 / (32 * b)), 1.8, .4, loop=32 * b), 88, loop=True, p=.45)
def do_show():   # дефиле: танцпол 1999 года на пяти нотах Мелодии
    b = 60 / 124; L = 64 * b; ev = []; CH = [([64, 67, 71], 40), ([65, 69, 72], 41), ([62, 65, 69], 38), ([64, 68, 71], 40)]; duck = np.concatenate([1 - .75 * np.exp(-T(b) / .10)] * 66)[:int(L * SR)]; pd = []
    for i in range(16):
        c, r = CH[i % 4]; t0 = i * 4 * b; pd += [(spad([n for n in c] + [c[0] + 12], 4 * b, .05, .1, 2600 + 120 * i), t0, .5)]; ev += [(kick(), t0 + q * b, .95) for q in range(4)] + [(clap(), t0 + q * b, .5) for q in (1, 3)] + [(hat(.05), t0 + (q + .5) * b, .55) for q in range(4)] + [(hat(.03), t0 + (q + .25) * b, .18) for q in range(4)]
        ev += [(filt(saw(HZ(r - 12 + (12 if q % 2 else 0)), b * .45, 20), 40, 900 + 40 * i) * env(b * .45, .003, .08), t0 + q * b / 2, .55) for q in range(8)]
        if i >= 4: ev += [(sum(saw(HZ(n) * q, b * .28, 16) for n in c for q in (.995, 1.005)) * env(b * .28, .003, .12) * .3, t0 + q * b, .24) for q in (0, .75, 1.5, 2.75)]
        if i % 2 == 0 and i >= 2: ev += [((sum(saw(HZ(n + 12) * q, b * w, 18) for q in (.993, 1, 1.007)) * env(b * w, .008, .14)), t0 + o * b + e * .75 * b, .115 * k) for n, o, w in zip(MOT, (0, 1.5, 3, 4.5, 6), (1.4, 1.4, 1.4, 1.4, 1.9)) for e, k in ((0, 1), (1, .4), (2, .18))]
        if i % 8 == 7: ev += [(filt(noise(2 * b, 700, 11000), 700) * np.linspace(0, 1, int(2 * b * SR)) ** 2, t0 + 2 * b, .3)]
    P_ = wrap(mix(*pd), L); x = wrap(mix(*ev), L) + P_ * duck[:len(P_)] * .8; save('show', wide(soft(wow(x, .0016, 8 / L), .8), 1.1, .16, loop=L), 128, loop=True, p=.85)
def do_waltz():   # ёлочный вальс: заводная игрушка, у которой выбиты зубцы
    b = .405; L = 96 * b; A = [([57, 64, 69], 45)] * 2 + [([53, 60, 69], 41)] * 2 + [([50, 62, 65], 38)] * 2 + [([52, 59, 68], 40)] * 2; A2 = A[:4] + [([52, 59, 68], 40)] * 2 + [([57, 64, 69], 45)] * 2; B_ = [([48, 64, 67], 36)] * 2 + [([55, 62, 71], 43)] * 2 + [([57, 64, 69], 45)] * 2 + [([52, 59, 68], 40)] * 2; C_ = [([53, 60, 69], 41)] * 2 + [([50, 62, 65], 38)] * 2 + [([52, 59, 68], 40)] * 2 + [([57, 64, 69], 45)] * 2
    M1 = [(64, 2), (71, 1), (71, 3), (77, 2), (76, 1), (74, 3), (67, 2), (69, 1), (74, 2), (72, 1), (71, 3), (68, 3)]; M2 = [(64, 2), (71, 1), (71, 3), (77, 2), (76, 1), (74, 3), (72, 1), (71, 1), (69, 1), (68, 2), (71, 1), (69, 3), (69, 3)]; M3 = [(76, 1), (79, 1), (76, 1), (72, 3), (74, 1), (79, 1), (74, 1), (71, 3), (72, 1), (76, 1), (72, 1), (69, 3), (71, 2), (68, 1), (64, 3)]; M4 = [(65, 1), (69, 1), (72, 1), (77, 3), (74, 1), (69, 1), (65, 1), (74, 3), (71, 2), (77, 1), (76, 1), (74, 1), (71, 1), (69, 3), (69, 3)]
    ev = []; rd = np.random.default_rng(17); reed = lambda ns, d: filt(sum(np.sign(np.sin(2 * math.pi * HZ(n) * q * T(d))) for n in ns for q in (.996, 1.004)), 180, 1500) * env(d, .03, d * .5) * .16
    for i, (c, r) in enumerate(A + A2 + B_ + C_): t0 = i * 3 * b; ev += [(bass(r, b * 1.5, .8), t0, .42)] + [(reed(c, b * .75), t0 + q * b, .50) for q in (1, 2)] + [(vib(c[-1] + 12, .8, .5), t0 + (1 + i % 2) * b, .10)]
    for j, m in enumerate((M1, M2, M3, M4)):
        t = j * 24 * b
        for n, d in m:
            miss = rd.random() < .10; late = rd.uniform(-.012, .02); ev += [(crk(.05) * .5 if miss else toyp(n + 12, 1.1, .8) + .35 * toyp(n + 24, 1.1, .5), max(0, t + late), .62)]; t += d * b
    x = wrap(mix(*ev), L); save('waltz', wide(soft(wow(x, .0030, 12 / L), .8), 2.2, .34, 5200, loop=L), 112, loop=True, p=.8)
def do_ride():   # ярмарочный орган дяди Чуха: второй куплет тот же, но в миноре и с выбитыми трубами
    b = 60 / 126; e = b / 2; L = 64 * 2 * b; ev = []; rd = np.random.default_rng(5); C, G_, F_, D_ = ([60, 64, 67], 36), ([59, 62, 65, 67], 43), ([60, 65, 69], 41), ([57, 62, 65], 38); c_, g_, f_, a_ = ([60, 63, 67], 36), ([59, 62, 65, 68], 43), ([60, 65, 68], 41), ([56, 60, 63], 44)
    def org(n, d, v=1.0): t = T(d); f = HZ(n) * (1 + .0035 * np.sin(2 * math.pi * 6.3 * t + n)); p_ = 2 * math.pi * np.cumsum(f) / SR; return v * (np.sin(p_) + .55 * np.sin(2 * p_ + .4) + .30 * np.sin(4 * p_) + .12 * np.sin(6 * p_) + .10 * noise(d, 1500, 6000)) * env(d, .012, .05) * .42
    M1 = [(76, 2), (76, 1), (77, 1), (79, 2), (76, 2), (74, 2), (71, 2), (74, 4), (77, 2), (77, 1), (79, 1), (81, 2), (77, 2), (76, 2), (79, 2), (72, 4)]; M2 = [(76, 4), (83, 4), (89, 3), (88, 1), (79, 4), (86, 4), (84, 2), (83, 2), (81, 1), (83, 1), (84, 1), (86, 1), (84, 4)]; mn = {76: 75, 81: 80, 88: 87, 71: 71, 83: 83, 69: 68}
    H1 = [C, C, G_, G_, G_, F_, C, C]; H2 = [C, G_, G_, G_, D_, C, G_, C]; h1 = [c_, c_, g_, g_, g_, f_, c_, c_]; h2 = [c_, g_, g_, a_, f_, c_, g_, c_]
    for k, (M, H, bad) in enumerate(((M1, H1, 0), (M2, H2, 0), (M1, H1, 0), (M2, H2, 0), (M1, h1, 1), (M2, h2, 1), (M1, h1, 1), (M2, h2, 1))):
        t0 = k * 16 * b
        for i, (c, r) in enumerate(H):
            for q in (0, 1): ev += [(bass(r + (0 if q == 0 else 7 if r < 43 else -5), b * .8, .9), t0 + (i * 2 + q) * b, .46), (sum(org(n - 12 if n > 66 else n, e * .7) for n in c), t0 + (i * 2 + q) * b + e, .11), (hat(.04), t0 + (i * 2 + q) * b + e, .32), (kick(), t0 + (i * 2 + q) * b, .34 if q == 0 else 0)]
            if i % 4 == 3: ev += [(crk(.12), t0 + (i * 2 + 1) * b + q_ * e / 2, .30) for q_ in range(4)]
        t = t0
        for n, d in M:
            n2 = mn.get(n, n) if bad else n; off = -.35 if bad and rd.random() < .16 else 0
            if not (bad and rd.random() < .10): ev += [(org(n2 + off, d * e * .94), t, .34), (org(n2 - 12 + off * .5, d * e * .9), t, .13)] + ([(toyp(n2 + 12, 1.0), t, .30)] if k % 2 else [])
            t += d * e
        if bad: ev += [(org(60 - i, 2 * b), t0 + i * 2 * b, .09) for i in range(8)]
    x = wrap(mix(*ev), L); save('ride', wide(soft(wow(filt(x, 70, 7500), .0024, 10 / L), .85), 1.2, .18, 5200, loop=L), 112, loop=True, p=.8)
def do_menu2():   # музыка лифта: та же Мелодия, только медленно и вниз
    b = 60 / 58; bar = 4 * b; ch = [([57, 60, 64, 71], 33), ([53, 60, 64, 69], 41), ([50, 57, 65, 69, 76], 38), ([52, 56, 62, 65, 71], 40)] * 2 + [([48, 55, 64, 71], 36), ([53, 57, 64, 67], 41), ([47, 53, 57, 62, 69], 35), ([52, 56, 62, 65], 40)]; L = len(ch) * bar; ev = []; rd = np.random.default_rng(8)
    for i, (c, r) in enumerate(ch):
        t0 = i * bar; ev += [(ep(n, bar * .95, .55), t0 + .035 * j, .24) for j, n in enumerate(c)] + [(sum(ep(n, b * 1.4, .4) for n in c[1:]), t0 + q * b, .13) for q in (2, 3.5)]; ev += [(bass(r, b * 2.4, .9), t0, .46), (bass(r + 7 if r < 40 else r - 5, b * 1.2, .8), t0 + 2.5 * b, .34)]; ev += [(noise(.16, 3500, 9500) * dec(.16, .05), t0 + q * b, .07) for q in (1, 3)] + [(crk(.05), t0 + rd.uniform(0, bar), .16) for _ in range(5)]
        for n, q, d in (((64, 0, 2), (71, 2, 2)), ((77, 0, 1.5), (76, 1.5, .5), (67, 2, 2)), ((74, .5, 3),), ((71, 0, 1), (68, 1, 1), (65, 2, 2)))[i % 4]: ev += [(vib(n + (12 if 4 <= i < 8 else 0), d * b * 1.5, .9), t0 + q * b, .36)]
        if i % 4 == 2: ev += [(mbox(HZ(n + 12), 2.6), t0 + (2 + k * .5) * b, .10) for k, n in enumerate(MOT)]
        if i in (3, 11): ev += [(bell(HZ(88), 2.6, .8), t0 + 3 * b, .10)]
    t = T(L + 3); a = [loopify(sum(np.sin(2 * math.pi * HZ(n) * t * (1 + .0012 * np.sin(t * .3 + s))) * (.5 + .5 * np.sin(2 * math.pi * r * t + s * 2)) for n, r in ((21, .04), (28, .055), (33, .03))) * .40 + filt(np.random.default_rng(int(s * 7) + 31).normal(size=len(t)), 80, 420) * .22, 3.0) for s in (0, 1.4)]
    y = wide(filt(wow(wrap(mix(*ev), L), .0042, 11 / L), 60, 3600), 2.8, .55, 3600, loop=L); m = min(len(y), len(a[0])); save('menu2', y[:m] * .9 + st(*a)[:m] * .26, 112, loop=True, p=.62)
# --- фоны
def bed(L, xf, f): return st(*[loopify(f(L + xf, np.random.default_rng(50 + s), s), xf) for s in (0, 1)])
def gn(r, d, lo, hi): return filt(r.normal(size=int(d * SR)), lo, hi)
def ev_far(d, r, k, make, wet=1.2, tail=3.2):
    o = np.zeros(int(d * SR)); h = ir(tail, 120, 2600, int(r.integers(99)))
    for _ in range(k): x = make(r); i = int(r.uniform(.05, .85) * len(o)); y = conv(x, h) * wet; y = y[:len(o) - i]; o[i:i + len(y)] += y; x = x[:len(o) - i]; o[i:i + len(x)] += x * .15
    return o
cl = lambda fs, d, tau: (lambda r: sum(r.uniform(.4, 1) * np.sin(2 * math.pi * f * r.uniform(.96, 1.04) * T(d) + r.uniform(0, 6)) for f in fs) * np.exp(-T(d) / tau))
drip = lambda r: np.sin(2 * math.pi * np.cumsum(np.linspace(900, 1900 * r.uniform(.8, 1.2), int(.05 * SR))) / SR) * np.exp(-T(.05) / .012)[:int(.05 * SR)]
def do_amb():
    save('amb_street', bed(20, 3, lambda d, r, s: gn(r, d, 180, 900) * (.55 + .45 * np.sin(2 * math.pi * .11 * T(d) + s) * np.sin(2 * math.pi * .043 * T(d))) + .35 * gn(r, d, 900, 2600) * np.clip(np.sin(2 * math.pi * .09 * T(d) + s * .5), 0, 1) ** 2 + .3 * gn(r, d, 30, 120) + ev_far(d, r, 5, lambda q: q.normal(size=2400) * np.exp(-np.arange(2400) / 260), .10, 2.5)), 80, loop=True, p=.5)
    save('amb_dark', bed(24, 3, lambda d, r, s: gn(r, d, 28, 160) * (.7 + .3 * np.sin(2 * math.pi * .05 * T(d) + s)) + ev_far(d, r, 4, cl([92, 141, 187, 263], 1.6, .5), .10, 4) + ev_far(d, r, 7, drip, .7, 2.4) + ev_far(d, r, 2, cl([410, 633, 1010], .6, .12), .10, 4)), 88, loop=True, p=.5)
    save('amb_mall', bed(20, 3, lambda d, r, s: gn(r, d, 70, 420) * .7 + .25 * sum(np.sin(2 * math.pi * 100 * k * T(d)) / k for k in (1, 2, 3)) + .06 * gn(r, d, 3000, 8000) + ev_far(d, r, 3, cl([210, 330, 507], .8, .2), .08, 4) + ev_far(d, r, 4, drip, .5, 2.6)), 80, loop=True, p=.42)
    save('amb_market', bed(20, 2, lambda d, r, s: .5 * sum(np.sin(2 * math.pi * (50 * k + .23 * s) * T(d) + k) / k ** .8 for k in (1, 2, 3, 4, 6)) * (.8 + .2 * np.sin(2 * math.pi * .31 * T(d))) + gn(r, d, 120, 800) * .5 + .10 * gn(r, d, 2500, 7000) * (1 + np.sin(2 * math.pi * 12 * T(d))) * .5 + ev_far(d, r, 3, cl([700, 1130, 1610], .2, .04), .14, 1.8)), 80, loop=True, p=.42)
    bl = lambda q: np.concatenate([np.sign(np.sin(2 * math.pi * HZ(int(q.choice(MOT)) + 12) * T(.09))) * .4 * np.exp(-T(.09) / .05) for _ in range(int(q.integers(3, 8)))]); save('amb_arcade', bed(22, 2, lambda d, r, s: gn(r, d, 60, 300) * .7 + .25 * np.sin(2 * math.pi * 100 * T(d)) + .1 * np.sin(2 * math.pi * 300 * T(d)) + ev_far(d, r, 9, bl, .10, 1.8) + ev_far(d, r, 2, cl([330, 520, 910], .5, .1), .08, 3)), 88, loop=True, p=.42)
    save('amb_corr', bed(20, 3, lambda d, r, s: peak(peak(gn(r, d, 50, 900), 142, 9, 6), 311, 12, 5) * .5 + ev_far(d, r, 9, drip, .8, 1.6) + ev_far(d, r, 3, cl([133, 201, 377], 1.0, .3), .10, 2.4)), 80, loop=True, p=.42)
    save('amb_radio', bed(16, 2, lambda d, r, s: gn(r, d, 1500, 7000) * .12 + .4 * sum(np.sin(2 * math.pi * 50 * k * T(d)) / k for k in (1, 2, 4)) + gn(r, d, 40, 200) * .5 + .02 * np.sin(2 * math.pi * 587 * T(d)) * (np.sin(2 * math.pi * .2 * T(d)) > .7)), 72, loop=True, p=.35)
    save('amb_sil', bed(20, 3, lambda d, r, s: gn(r, d, 40, 220) * .8 + ev_far(d, r, 4, cl([180, 260, 390], .3, .06), .16, 1.6) + ev_far(d, r, 5, lambda q: gn(q, .5, 1500, 6000) * np.sin(np.linspace(0, math.pi, int(.5 * SR))), .05, 1.0)), 72, loop=True, p=.38)
    save('amb_hall', bed(20, 3, lambda d, r, s: gn(r, d, 25, 110) * .8 + sum(gn(r, d, 300 + 90 * k, 1500 + 220 * k) * np.clip(np.sin(2 * math.pi * (.21 + .013 * k) * T(d) + k * 1.7 + s), 0, 1) ** 1.5 for k in range(7)) * .30), 88, loop=True, p=.45)
JOBS = {'show': [do_show], 'ride': [do_ride], 'menu2': [do_menu2], 'waltz': [do_waltz], 'a': [do_mel, do_jingle, do_muzak], 'b': [do_chase1, do_chase2, do_tension], 'c': [do_finale, do_credits], 'd': [do_menu], 'e': [do_amb]}
for f in JOBS[JOB]: f()
json.dump(META, open(W + '/tools/out/m_mus%s.json' % JOB, 'w')); print('[mus', JOB, list(META), sum(os.path.getsize(AU + '/%s.mp3' % k) for k in META) // 1024, 'KB')
