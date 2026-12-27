"""Звуковая кухня: синтез на numpy, запись в mp3 через aud."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math, aud, wave, json
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); AU = W + '/game/assets/audio'; os.makedirs(AU, exist_ok=True); SR = 44100; R = np.random.default_rng(7)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, lo=0, hi=None, sl=2.0):
    """полоса через FFT: lo/hi в Гц, sl — крутизна"""
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 1))); f = np.fft.rfftfreq(m, 1 / SR); g = np.ones_like(f)
    if lo: g *= 1 / (1 + (lo / np.maximum(f, 1e-3)) ** (2 * sl)) ** .5
    if hi: g *= 1 / (1 + (f / hi) ** (2 * sl)) ** .5
    return np.fft.irfft(np.fft.rfft(x, m) * g, m)[:n]
def peak(x, fc, q, gain):  # резонанс
    n = len(x); m = 1 << int(np.ceil(np.log2(n + 1))); f = np.fft.rfftfreq(m, 1 / SR); g = 1 + gain / (1 + (q * (f / fc - fc / np.maximum(f, 1e-3))) ** 2); return np.fft.irfft(np.fft.rfft(x, m) * g, m)[:n]
def conv(x, h): n = len(x) + len(h) - 1; m = 1 << int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(x, m) * np.fft.rfft(h, m), m)[:n]
def ir(d, lo=120, hi=5000, seed=1, pre=.012): r = np.random.default_rng(seed); t = T(d); h = filt(r.normal(size=len(t)), lo, hi, 1) * np.exp(-6.9 * t / d); h[:int(pre * SR)] = 0; return h / np.sqrt((h * h).sum())
def verb(x, d=1.8, wet=.35, hi=4500, seed=1, tail=True): y = conv(x, ir(d, 140, hi, seed)); o = np.zeros(len(y) if tail else len(x)); o[:len(x)] += x; o += wet * y[:len(o)]; return o
def noise(d, lo=0, hi=None, sl=2.0): return filt(R.normal(size=int(d * SR)), lo, hi, sl)
def env(d, a, r, p=2.0): t = T(d); e = np.minimum(1, t / max(a, 1e-4)) * np.clip((d - t) / max(r, 1e-4), 0, 1) ** p; return e
def dec(d, tau): return np.exp(-T(d) / tau)
def sine(f, d, ph=0): f = np.broadcast_to(np.asarray(f, float), int(d * SR)); return np.sin(2 * math.pi * np.cumsum(f) / SR + ph)
def saw(f, d, h=24): f = np.broadcast_to(np.asarray(f, float), int(d * SR)); p = 2 * math.pi * np.cumsum(f) / SR; mf = f.max(); return sum(np.sin(k * p) / k for k in range(1, h) if k * mf < SR / 2.2) * .6
def mix(*a):
    """[(звук, время старта, громкость)...]"""
    n = max(int(t * SR) + len(x) for x, t, g in a); o = np.zeros(n)
    for x, t, g in a: i = int(t * SR); o[i:i + len(x)] += x * g
    return o
def norm(x, p=.9): return x * (p / (np.abs(x).max() + 1e-9))
def soft(x, g=1.0): return np.tanh(x * g)
def loopify(x, xf=1.0):
    """бесшовная петля: конец перетекает в начало"""
    k = int(xf * SR); a = np.linspace(0, 1, k) ** .5; y = x[k:].copy(); y[-k:] = y[-k:] * a[::-1] + x[:k] * a; return y
def bell(f, d=2.0, br=1.0): t = T(d); return sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 1.6), (2.01, .45 * br, 2.6), (3.03, .30 * br, 4.2), (4.6, .16 * br, 7), (6.8, .08 * br, 11), (.5, .18, 1.2)))
def mbox(f, d=2.4): t = T(d); return sum(a * np.sin(2 * math.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 2.0), (3.0, .22, 5), (5.4, .13, 9), (8.9, .05, 16))) + .05 * filt(R.normal(size=len(t)), 3000, 9000) * np.exp(-t * 160)
def ks(f, d=2.0, br=.5, seed=0):  # струна
    r = np.random.default_rng(seed); n = int(SR / f); b = filt(r.uniform(-1, 1, n), 0, 9000 * br + 600); N = int(d * SR); reps = N // n + 1; F = np.fft.rfft(b); k = np.arange(len(F)); dmp = np.cos(math.pi * k / n) ** (1.0); out = np.concatenate([np.fft.irfft(F * dmp ** i * .996 ** i, n) for i in range(reps)]); return out[:N]
def save(name, x, br=96, loop=False, p=None, st=None):
    """loop: пишем период с запасом по краям, начало петли = .25 с"""
    x = np.asarray(x, np.float64); x = x if x.ndim == 2 else x[:, None]
    if p: x = x * (p / (np.abs(x).max() + 1e-9))
    if loop: k = int(.25 * SR); x = np.concatenate([x[-k:], x, x[:k]])
    else: k = min(len(x) // 4, 200); x = x.copy(); x[-k:] *= np.linspace(1, 0, k)[:, None]
    x = np.clip(x, -.99, .99).astype(np.float32); ch = x.shape[1]; s = aud.Sound.buffer(x, SR); f = AU + '/' + name + '.mp3'; s.write(f, SR, ch, aud.FORMAT_S16, aud.CONTAINER_MP3, aud.CODEC_MP3, br * 1000, 4096); META[name] = dict(d=round(len(x) / SR - (.5 if loop else 0), 4), loop=int(loop)); return os.path.getsize(f)
META = {}
def rd(path): w = wave.open(path); n = w.getnframes(); a = np.frombuffer(w.readframes(n), np.int16).astype(np.float64) / 32768; a = a.reshape(-1, w.getnchannels()).mean(1); assert w.getframerate() == SR, w.getframerate(); return a
WV = W + '/tools/out/wav/'
def raw(n):
    """Запись голоса по имени: исходные mp3 лежат в tools/voice_raw (вторая порция — voice_raw2, приставка r2_), wav делается один раз."""
    p = WV + n + '.wav'
    if not os.path.exists(p): import subprocess; os.makedirs(WV, exist_ok=True); subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@%d' % SR, '-c', '1', W + ('/tools/voice_raw2/' + n[3:] if n.startswith('r2_') else '/tools/voice_raw/' + n) + '.mp3', p], check=True)
    return rd(p)
