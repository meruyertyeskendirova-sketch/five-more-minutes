"""Речь для машин и игрушек: чужие записи размечаются по звукам, новые фразы собираются из этих звуков и проходят через вокодер.
Ударение в тексте — заглавная гласная. db('vera'|'ladov') — база звуков, speak(текст, база, …) — новая фраза, morph(звук, …) — другой голос из готовой записи."""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from au import *
FS = 22050; H = 110; HS = H / FS; NF = 1024; K = NF // 2 + 1; FQ = np.arange(K) * FS / NF
def dn(x): n = len(x) // 4 * 4; X = np.fft.rfft(x[:n]); return np.fft.irfft(X[:n // 4 + 1], n // 2) * .5
def up(x): n = len(x) // 2 * 2; X = np.fft.rfft(x[:n]); Y = np.zeros(n + 1, complex); Y[:len(X)] = X; return np.fft.irfft(Y, 2 * n) * 2
# ---------- разбор звука: высота, огибающая, доля шума
def pitch(x, lo=75, hi=430, uv=.46):
    W_ = 882; L1, L2 = int(FS / hi), int(FS / lo); M = len(x) // H + 1; y = np.concatenate([np.zeros(W_), x, np.zeros(W_ + L2 + H)]); y = y - conv(y, np.hanning(1101) / np.hanning(1101).sum())[550:550 + len(y)]; cs = np.concatenate([[0], np.cumsum(y * y)]); C = []; top = 0
    for a in range(0, M, 1500):
        i = np.arange(a, min(M, a + 1500)); s = i * H + W_ - W_ // 2 - L2 // 4; A = y[s[:, None] + np.arange(W_ + L2)]; F1 = np.fft.rfft(A[:, :W_], 2048); F2 = np.fft.rfft(A, 2048); r = np.fft.irfft(np.conj(F1) * F2, 2048)[:, L1:L2]; e0 = cs[s + W_] - cs[s]; l = np.arange(L1, L2); e1 = cs[s[:, None] + l + W_] - cs[s[:, None] + l]; C.append(r / np.sqrt(e0[:, None] * e1 + 1e-5))
    r = np.concatenate(C); l = np.arange(L1, L2); pk = np.zeros_like(r); pk[:, 1:-1] = np.where((r[:, 1:-1] > r[:, :-2]) & (r[:, 1:-1] >= r[:, 2:]), r[:, 1:-1], 0); pk *= 1 - .10 * (l - L1) / (L2 - L1); I_ = np.argsort(-pk, 1)[:, :6]; S_ = np.take_along_axis(pk, I_, 1); f = FS / l[I_]
    nc = 7; cost = np.concatenate([1 - S_, np.full((M, 1), 1 - uv)], 1); lf = np.log2(np.concatenate([f, np.ones((M, 1))], 1)); D_ = cost[0].copy(); B = np.zeros((M, nc), int)
    for t in range(1, M):
        tr = np.abs(lf[t][:, None] - lf[t - 1][None]) * 1.6; tr[-1, :] = .10; tr[:, -1] = .10; tr[-1, -1] = 0; q = tr + D_[None]; B[t] = q.argmin(1); D_ = q[np.arange(nc), B[t]] + cost[t]
    p = np.zeros(M, int); p[-1] = D_.argmin()
    for t in range(M - 1, 0, -1): p[t - 1] = B[t, p[t]]
    f0 = np.where(p == nc - 1, 0, np.take_along_axis(np.concatenate([f, np.zeros((M, 1))], 1), p[:, None], 1)[:, 0]); return f0, S_.max(1)
def envel(x, f0, dflt=200.):
    M = len(f0); y = np.concatenate([np.zeros(600), x, np.zeros(1200)]); E = np.zeros((M, K), np.float32); fx = np.arange(K) * FS / NF; q = np.arange(NF) / FS; q = np.minimum(q, NF / FS - q)
    for i in range(M):
        f = f0[i] or dflt; h = int(1.5 * FS / f + .5); t = np.arange(-h, h + 1) / FS; w = .5 + .5 * np.cos(math.pi * t * f / 1.5); w /= np.sqrt((w * w).sum()); c = 600 + i * H; s = y[c - h:c + h + 1] * w; s = s - w * s.sum() / w.sum(); P = np.abs(np.fft.rfft(s, NF)) ** 2 + 1e-9; k = int(f * NF / FS) + 1; P[:k] += np.interp(f - fx[:k], fx[:2 * k + 2], P[:2 * k + 2]) * (fx[:k] < f / 2 + 1)
        b = f / 3 * NF / FS; cs = np.concatenate([[0], np.cumsum(np.concatenate([P[40:0:-1], P, P[-2:-42:-1]]))]); g = np.arange(K) + 40.5; P = (np.interp(g + b, np.arange(len(cs)), cs) - np.interp(g - b, np.arange(len(cs)), cs)) / (2 * b)
        c_ = np.fft.irfft(np.log(P + 1e-9), NF); E[i] = np.fft.rfft(c_ * np.sinc(f * q) * (1.18 - .18 * np.cos(2 * math.pi * f * q)), NF).real
    return E
BE = [0, 900, 1900, 3300, 5200, 8000]
def aper(x, f0):
    M = len(f0); A = np.ones((M, K), np.float32); R_ = []; W_ = 551
    for a, b in zip(BE, BE[1:] + [FS / 2]):
        n = len(x); m = 1 << int(np.ceil(np.log2(n + 1))); f = np.fft.rfftfreq(m, 1 / FS); g = 1 / (1 + (max(a, 60) / np.maximum(f, 1)) ** 8) ** .5 / (1 + (f / min(b, 10900)) ** 8) ** .5; y = np.fft.irfft(np.fft.rfft(x, m) * g, m)[:n]; y = np.concatenate([np.zeros(W_), y, np.zeros(W_ * 2)]); r = np.zeros(M)
        for i in np.nonzero(f0)[0]: L = FS / f0[i]; c = W_ + i * H; u = y[c - W_ // 2 - int(L / 2):][:W_]; r[i] = max((u * v).sum() / np.sqrt((u * u).sum() * (v * v).sum() + 1e-9) for d in (-1, 0, 1) for v in (y[c - W_ // 2 - int(L / 2) + int(round(L)) + d:][:W_],))
        R_.append(r)
    r = np.clip(np.array(R_).T, 0, 1); ap = np.clip(1.15 * (1 - r) - .03, .004, 1) ** 1.25; ap = np.maximum.accumulate(ap * np.linspace(.9, 1.0, len(BE)), 1); cx = [450, 1400, 2600, 4250, 6600, 9500]
    for i in np.nonzero(f0)[0]: A[i] = np.interp(FQ, cx, ap[i])
    return A
def anal(x): f0, v = pitch(x); return f0, v, envel(x, f0), aper(x, f0)
def anal_(f):  # с памятью: разбор записи не меняется
    fn = WV + 'an_%s.npz' % f
    if not os.path.exists(fn): f0, v, E, A = anal(dn(raw(f))); np.savez(fn, f0=f0, v=v, E=E.astype(np.float32), A=A[:, ::16].astype(np.float32))
    z = np.load(fn); return z['f0'], z['v'], z['E'], np.repeat(z['A'], 16, 1)[:, :K]
# ---------- вокодер
def synth(f0, E, A, warp=1., breath=0., jit=.0, seed=1, tilt=0.):
    """f0 (0 = глухо), E — логарифм спектра мощности, A — доля шума; warp > 1 — голос меньше (детский)"""
    r = np.random.default_rng(seed); M = len(f0); n = M * H; out = np.zeros(n + NF * 2)
    if warp != 1: q = np.clip(np.arange(K) / warp, 0, K - 1); j = q.astype(int); j1 = np.minimum(j + 1, K - 1); u = (q - j).astype(np.float32); E = E[:, j] * (1 - u) + E[:, j1] * u; A = A[:, j] * (1 - u) + A[:, j1] * u
    if tilt: E = E + (tilt * np.log(np.maximum(FQ, 200) / 1000)).astype(np.float32)
    t = 0.; T_ = []
    while t < n - 1: i = min(M - 1, int(t / H)); f = f0[i]; L = FS / (f * (1 + jit * r.normal())) if f > 0 else H * 1.0; T_.append((t, L, f > 0)); t += L
    ts = np.array([a[0] for a in T_]); Ls = np.array([a[1] for a in T_]); vo = np.array([a[2] for a in T_]); fr = ts / H; i0 = np.minimum(fr.astype(int), M - 1); i1 = np.minimum(i0 + 1, M - 1); u = (fr - i0)[:, None]; e = E[i0] * (1 - u) + E[i1] * u; a = A[i0] * (1 - u) + A[i1] * u; a = np.where(vo[:, None], np.clip(a + breath * (1 - a), 0, 1), 1)
    def mp(L_): c = np.fft.irfft(L_ / 2, NF); c[:, 1:NF // 2] *= 2; c[:, NF // 2 + 1:] = 0; return np.exp(np.fft.rfft(c, NF))
    for b in range(0, len(ts), 800):
        s = slice(b, b + 800); Hn = mp(e[s] + np.log(a[s] + 1e-9)); Hv = mp(e[s] + np.log(1 - a[s] + 1e-9)); m = Hn.shape[0]; nz = np.zeros((m, NF)); LL = np.maximum(2, np.round(Ls[s]).astype(int))
        for k in range(m): z = r.normal(size=LL[k]); nz[k, :LL[k]] = z - z.mean()
        fr_ = (ts[s] - np.floor(ts[s]))[:, None]; ph = np.exp(-2j * math.pi * np.arange(K) * fr_ / NF); y = np.fft.irfft(Hn * np.fft.rfft(nz, NF), NF) + np.fft.irfft(Hv * ph * (np.sqrt(Ls[s]) * vo[s])[:, None], NF); p = np.floor(ts[s]).astype(int)
        for k in range(m): out[p[k]:p[k] + NF] += y[k]
    return out[:n]
# ---------- буквы в звуки
CN = dict(zip('бвгджзйклмнпрстфхцчшщ', 'b v g d zh z j k l m n p r s t f h c ch sh sch'.split())); HARD = {'zh', 'sh', 'c'}; SOFT = {'ch', 'sch', 'j'}
VO = {'b': 'p', 'v': 'f', 'g': 'k', 'd': 't', 'zh': 'sh', 'z': 's'}; UV = {b: a for a, b in VO.items()}
def base_(p): return p.rstrip("'")
def isv(p): return p[0] in 'aeiouyx' and p not in ('sil',)
def word(w):
    w = re.sub(r'ть?ся$', 'ца', w); w = re.sub(r'[сз]ч', 'щ', w); w = w.replace('стн', 'сн').replace('здн', 'зн').replace('стл', 'сл').replace('вств', 'ств').replace('лнц', 'нц')
    if len(w) > 2 and w.lower() not in ('много', 'строго', 'дорого'): w = re.sub(r'([оОеЕ])г([оО])$', r'\1в\2', w)
    o = []; n = len(w); st = [i for i, c in enumerate(w) if c in 'АЕИОУЫЭЮЯ' or c in 'ёЁ']; L = w.lower(); vw = [i for i, c in enumerate(L) if c in 'аеёиоуыэюя']
    for i, c in enumerate(L):
        if c in 'ьъ-': continue
        if c in CN:
            p = CN[c]; nx = L[i + 1] if i + 1 < n else ''
            if p not in HARD and p not in SOFT and nx and nx in 'еёиюяь': p += "'"
            if o and o[-1] == p: continue
            o.append(p); continue
        s = i in st; pv = L[i - 1] if i else ''; prev = o[-1] if o else ''; hard = prev in HARD
        if c in 'еёюя' and (not pv or pv in 'аеёиоуыэюяьъ-'): o.append('j'); hard = False
        if c == 'и' and pv == 'ь': o.append('j')
        soft = bool(o) and (o[-1].endswith("'") or o[-1] in SOFT) and not isv(o[-1])
        if s: v = {'а': 'a1', 'я': 'a1', 'о': 'o1', 'ё': 'o1', 'у': 'u1', 'ю': 'u1', 'э': 'e1', 'е': 'e1', 'и': 'y1' if hard else 'i1', 'ы': 'y1'}[c]
        elif c in 'ую': v = 'u'
        elif c == 'ы' or (c in 'ие' and hard): v = 'y'
        elif c in 'иеэ': v = 'i'
        elif soft: v = 'x' if i == vw[-1] and c == 'я' else 'i'
        else: pre = any(j for j in st if vw.index(i) + 1 < len(vw) and vw[vw.index(i) + 1] == j); v = 'a' if pre or not i else 'x'
        o.append(v)
    return o
PA = {',': .10, '.': .34, '!': .34, '?': .38, '…': .55, '—': .16, ':': .20, ';': .2}
def g2p(text):
    """→ [(звук | 'pau', сведения)]; pau несёт знак препинания"""
    o = []
    for w in re.findall(r"[а-яА-ЯёЁ\-]+|[,.!?…—:;]", text):
        if w in PA:
            if o and o[-1][0] == 'pau': continue
            o.append(['pau', w]); continue
        if w == '-': continue
        o += [[p, k == 0] for k, p in enumerate(word(w))]
    if o[-1][0] != 'pau': o.append(['pau', '.'])
    for i in range(len(o) - 2, -1, -1):  # озвончение и оглушение справа налево
        p, nx = o[i][0], o[i + 1][0]; b = base_(p); q = base_(nx); s = p[len(b):]
        if b in VO and (nx == 'pau' or q in UV or q in ('c', 'ch', 'sch', 'h') ): o[i][0] = VO[b] + s
        elif b in UV and q in VO and q != 'v': o[i][0] = UV[b] + s
    r = []
    for p in o:
        if r and p[0] != 'pau' and r[-1][0] == p[0] and not isv(p[0]): continue
        if r and p[0] == 'c' and r[-1][0] in ('t', 'd', "t'"): r.pop()
        if r and p[0] == 'ch' and r[-1][0] in ('t', "t'", 'd'): r.pop()
        r.append(p)
    return r
# ---------- записи с текстом
C_ = {'vera': [('vera_full', a, b, t) for a, b, t in ((.1, 2.2, 'менЯ зовУт вЕра клИмова.'), (2.48, 4.1, 'мелОдию написАла Я.'), (4.52, 7.8, 'в тУ нОчь лАдов пустИл её на пОлную мОщность.'), (8.18, 11.9, 'всЕ, ктО бЫл в здАнии, зАмерли. и взрОслые, и дЕти.'), (12.16, 14.9, 'Я дёрнула рубИльник, хотЕла остановИть.'), (15.46, 16.9, 'а онА не остановИлась.'), (17.18, 19.7, 'онА застрЯла. на послЕдней нОте.'), (20.22, 22., 'врЕмя никудА не девАется.'), (22.32, 26.8, 'Отняли его у людЕй — и онО достАлось вещАм. картОну. игрУшкам.'), (27.18, 29.6, 'тепЕрь вЕщи хОдят, а лЮди стоЯт.'), (30., 31.1, 'шуршИк не злОй.'), (31.38, 35.4, 'Он дЕлает тО, што обещАла реклАма: нахОдит и упакОвывает.'), (35.86, 37.8, 'а кассЕты рассылАет лАдов.'), (38.02, 40.4, 'емУ нУжен человЕк, котОрый вклЮчит свЕт.'), (40.72, 44.2, 'семнАдцать человЕк ужЕ приходИли. не вЫшел ни одИн.'), (44.58, 47.6, 'поЭтому, ктО бы тЫ нИ был, слУшай внимАтельно.'), (47.86, 50.1, 'ни в кОем слУчае нЕ включАй рубИльник!'), (50.3, 52., 'слЫшишь? нЕ включАй!'), (52.32, 54.4, 'покА нЕт тОка — часЫ стоЯт.'), (54.56, 58.5, 'покА часЫ стоЯт — онИ жИвы, всЕ двЕсти четЫрнадцать.'), (59., 61.3, 'а Если мелОдия доигрАет до концА…'), (61.66, 63.9, 'всё пропУщенное врЕмя догОнит Их.'), (64.08, 65.3, 'за однУ секУнду.'))]
      + [('vera_2', a, b, t) for a, b, t in ((0, 2.2, 'рабОчая зАпись. клИмова.'), (2.5, 4.6, 'мелОдия нОмер пЯть дЕйствует.'), (4.88, 9.5, 'человЕк слУшает её шЕсть часОв, а емУ кАжется, што прошлО пЯть минУт.'), (9.88, 13.2, 'лАдов счАстлив: вЫручка вЫросла втрОе.'), (14.3, 19.1, 'а севОдня Я свЕрила часЫ. своИ — и тЕ, што висЯт в дЕтской кОмнате.'), (19.54, 22.5, 'дЕтские отстАли. на сОрок минУт.'), (23.46, 27.3, 'часЫ, понимАете? часЫ не умЕют слУшать мУзыку.'), (27.54, 29.5, 'знАчит, отстаёт нЕ человЕк.'), (29.96, 31.5, 'отстаёт самО врЕмя.'))]
      + [('vera_dlg', .1, 5.8, 'вИктор андрЕевич, для такОго пОля нужнА пОлная мОщность. на всё здАние.'), ('vera_dlg', 6.1, 9.1, 'а зАвтра нОвый гОд, здЕсь бУдет полнО людЕй.')]
      + [('r2_vera_a', (0, k), 0, t) for k, t in enumerate(('мАрк?', 'не кладИте трУбку!', 'Это вЕра.', 'вЕра клИмова.', 'Я живА.'))] + [('r2_vera_a', (1, k), 0, t) for k, t in enumerate(('слУшайте.', 'в эдЕме бЫло двА этажА.', 'остальнЫе вЫросли сАми — из укрАденного врЕмени.'))] + [('r2_vera_a', (2, k), 0, t) for k, t in enumerate(('тАм спрЯтаны четЫре камертОна.', 'принесИте Их мнЕ, и я остановлЮ часЫ.'))] + [('r2_vera_a', (3, k), 0, t) for k, t in enumerate(('камертОн проглотИл паровОз.', 'загонИте его в тупИк — сАм отдАст.'))] + [('r2_vera_a', (4, k), 0, t) for k, t in enumerate(('и не вЕрьте стрЕлкам на стЕнах.', 'Их рисУет лАдов.'))] + [('r2_vera_a', (5, k), 0, t) for k, t in enumerate(('онО хОдит по включённым экрАнам.', 'погасИте всЕ, крОме одногО.', 'и запишИте его на кассЕту, как передАчу.'))] + [('r2_vera_a', (6, k), 0, t) for k, t in enumerate(('ужЕ трИ!', 'вЫ молодЕц, мАрк.', 'ещё одИн — и всЕ пойдУт домОй.'))] + [('r2_vera_a', (7, k), 0, t) for k, t in enumerate(('спускАйтесь.', 'глАвный зАл.', 'скорЕе.', 'Я тАк давнО вас ждУ.'))]
      + [('r2_vera_b', (0, k), 0, t) for k, t in enumerate(('спасИбо, мАрк.', 'настоЯщая вЕра молчИт двАдцать сЕмь лЕт.', 'а Я говорЮ за всЕх, ктО не положИл трУбку.'))] + [('r2_vera_b', (1, k), 0, t) for k, t in enumerate(('тЫ вЕдь тОже нАш.', 'прОсто забЫл, гдЕ тебЯ вЫдали.'))] + [('r2_vera_b', (2, k), 0, t) for k, t in enumerate(('послЕдняя зАпись.', 'онО Учится.', 'сначАла гудЕло.', 'потОм повторЯло словА.', 'вчерА онО позвонИло мнЕ моИм же гОлосом.'))] + [('r2_vera_b', (3, k), 0, t) for k, t in enumerate(('бОльше Я не скажУ ни слОва:', 'чегО онО не слЫшало, тогО не украдёт.'))] + [('r2_vera_b', (4, k), 0, t) for k, t in enumerate(('Если вам позвонИт вЕра клИмова —', 'положИте трУбку.'))],
      'ladov': [('ad_ladov', a, b, t) for a, b, t in ((0, 1.6, 'устАли? замёрзли?'), (1.7, 3.1, 'заходИте в эдЕм!'), (3.2, 7.7, 'тёплый свЕт, приЯтная мУзыка, двЕсти магазИнов — и ни одногО окнА.'), (7.9, 10.8, 'потерЯли счёт врЕмени? знАчит, вАм у нАс хорошО!'), (10.9, 12.3, 'потерЯли ребёнка?'), (12.4, 16., 'не бедА! шуршИк найдёт, упакУет и достАвит.'), (17.1, 21.1, 'торгОвый цЕнтр эдЕм. отсЮда не хОчется уходИть.'))]
      + [('ladov_1', a, b, t) for a, b, t in ((.08, 2.98, 'двенАдцать врачЕй, вЕра. двенАдцать.'), (3.08, 5.08, 'тёме остАлось полгОда.'), (5.48, 10.28, 'а тепЕрь предстАвьте: Он засыпАет под вАшу мелОдию — и для негО прохОдит пЯть минУт.'), (10.38, 13.28, 'а снарУжи — дЕсять лЕт. двАдцать.'), (13.38, 16.5, 'скОлько понАдобится, штобы придУмали лекАрство.'), (17.8, 19.25, 'лЮди подождУт.'), (19.35, 20.6, 'пЯть минУт.'))]
      + [('ladov_end', a, b, t) for a, b, t in ((.12, 1.85, 'восемнАдцатый.'), (1.9, 3.7, 'наконЕц-то.'), (4.6, 6.4, 'спасИбо за свЕт, мАрк.'), (7.3, 8.4, 'тёма…'), (8.45, 9.85, 'просыпАйся, сынОк.'), (9.9, 11.3, 'пАпа принёс лекАрство.'))]
      + [('r2_ladov', (0, k), 0, t) for k, t in enumerate(('мАрк.', 'Это лАдов.', 'вернИ камертОн на мЕсто.', 'тЫ не знАешь, с кЕм говорИшь по телефОну.'))] + [('r2_ladov', (1, k), 0, t) for k, t in enumerate(('Я укрАл у нИх пЯть минУт.', 'а онО хОчет укрАсть пОлночь.', 'не носИ емУ камертОны.'))] + [('r2_ladov', (2, k), 0, t) for k, t in enumerate(('стОй!', 'камертОны его не остАновят!'))] + [('r2_ladov', (3, k), 0, t) for k, t in enumerate(('вОт тАк, сынОк.', 'до кАпли.', 'тепЕрь тЫ дОма.'))] + [('r2_ladov', (4, 1), 0, 'гдЕ мОй сЫн?'), ('r2_ladov', (5, 1), 0, 'а Это ктО у тебЯ?')]}
# ---------- признаки для разметки
MB = 26; _m = lambda f: 2595 * np.log10(1 + f / 700); _c = np.linspace(_m(80), _m(10500), MB + 2); MF = np.array([np.clip(np.minimum((_m(FQ) - _c[i]) / (_c[i + 1] - _c[i]), (_c[i + 2] - _m(FQ)) / (_c[i + 2] - _c[i + 1])), 0, 1) for i in range(MB)]); MF /= MF.sum(1)[:, None]; DC = np.cos(math.pi * np.arange(14)[:, None] * (np.arange(MB) + .5) / MB)
def mfcc(E): return (E @ MF.T) @ DC.T * (2 / MB)
def feats(E, v): c = mfcc(E); q = np.pad(c, ((3, 3), (0, 0)), 'edge'); d = (q[6:] - q[:-6]) * .35 + (q[5:-1] - q[1:-5]) * .25; return c, np.concatenate([c, d * 2.2, np.convolve(v, np.ones(3) / 3, 'same')[:, None] * 3], 1)
ST = 3
def viterbi(LL, nxt_skip):
    """LL [T,N] логарифмы; nxt_skip[s] — можно ли перескочить состояние s−1"""
    T_, N = LL.shape; D_ = np.full(N, -1e18); D_[0] = LL[0, 0]
    if nxt_skip[1]: D_[1] = LL[0, 1]
    B = np.zeros((T_, N), np.int8)
    for t in range(1, T_): a = D_; b = np.concatenate([[-1e18], D_[:-1]]); c = np.where(nxt_skip, np.concatenate([[-1e18, -1e18], D_[:-2]]), -1e18); q = np.stack([a, b, c]); B[t] = q.argmax(0); D_ = q.max(0) + LL[t]
    s = N - 1 if D_[N - 1] > D_[N - 2] else N - 2; sc = D_[s]; p = np.zeros(T_, int); p[-1] = s
    for t in range(T_ - 1, 0, -1): s -= int(B[t, s]); p[t - 1] = s
    return p, sc / T_
DUR0 = lambda p: .30 if p == 'pau' else .115 if p.endswith('1') else .065 if isv(p) else .085 if base_(p) in ('s', 'sh', 'sch', 'c', 'ch', 't', 'k', 'p') else .06
def align(U, iters=16):
    """U: [{ph:[…], X:признаки}] → границы звуков; плоский старт, потом разметка Витерби"""
    lab = sorted({p for u in U for p in u['ph']}); id_ = {p: i for i, p in enumerate(lab)}; nS = len(lab) * ST; dim = U[0]['X'].shape[1]
    for u in U:  # начальная разметка
        ph = u['ph']; s = []; [s.extend([id_[p] * ST + k for k in range(ST)] if p != 'pau' else [id_[p] * ST]) for p in ph]; u['s'] = np.array(s); w = []; [w.extend([DUR0(p) / ST] * ST if p != 'pau' else [.05]) for p in ph]; w = np.array(w); e = np.cumsum(w) / w.sum() * len(u['X']); u['a'] = np.minimum(np.searchsorted(e, np.arange(len(u['X'])) + .5), len(s) - 1); u['sk'] = np.array([False] + [False if i < 1 else s[i - 1] == id_['pau'] * ST for i in range(1, len(s))])
    for it in range(iters):
        G = [[] for _ in range(nS)]; [G[s].append(u['X'][u['a'] == j]) for u in U for j, s in enumerate(u['s'])]; al = np.concatenate([u['X'] for u in U]); gv = al.var(0); mu = np.zeros((nS, dim)); va = np.tile(gv, (nS, 1))
        for s in range(nS):
            g = [q for q in G[s] if len(q)]
            if g: g = np.concatenate(g); k = len(g); mu[s] = g.mean(0); va[s] = (g.var(0) * k + gv * 12 * (.6 if it > 5 else 1)) / (k + 12) + gv * .02
        tot = 0; lv = np.log(va).sum(1)
        for u in U:
            q = u['s']; X = u['X']; LL = -.5 * (((X[:, None] - mu[q][None]) ** 2 / va[q][None]).sum(2) + lv[q][None]) / dim * 6; p, sc = viterbi(LL, np.concatenate([[False], u['sk'][1:]])); u['a'] = p; tot += sc * len(X)
        if it in (0, 5, iters - 1): print('[align', it, round(tot / len(al), 3))
    for u in U:
        b = []; j = 0
        for p in u['ph']: n = 1 if p == 'pau' else ST; i = np.nonzero((u['a'] >= j) & (u['a'] < j + n))[0]; b.append((i[0], i[-1] + 1) if len(i) else None); j += n
        u['b'] = b
    return lab
def db(who, cache=True):
    fn = WV + 'db_%s.npz' % who
    if cache and os.path.exists(fn) and os.path.getmtime(fn) > os.path.getmtime(os.path.abspath(__file__)) - (0 if os.environ.get('ROB_NEW') else 1e9): return load_(fn)
    TT = json.load(open(W + '/tools/voice_times2.json')); AN = {}; ALL = []
    for w_ in C_: ALL += units(w_, TT, AN, w_ == who)
    align(ALL); U = [u for u in ALL if u['w'] == who]; N = []; o = 0; EE = []; FF = []; AA = []; CC = []
    return pack_(fn, U, N, o, EE, FF, AA, CC)
def units(who, TT, AN, say_):
    U = []
    for f in dict.fromkeys(c[0] for c in C_[who]): AN[f] = anal_(f); say_ and print('[анализ', f, len(AN[f][0]), 'звонких', round(float((AN[f][0] > 0).mean()), 2), 'F0', int(np.median(AN[f][0][AN[f][0] > 0])))
    for f, a, b, t in C_[who]:
        if isinstance(a, tuple): a, b = TT[f[3:]][a[0]][a[1]]
        i, j = max(0, int((a - .07) / HS)), min(len(AN[f][0]), int((b + .09) / HS)); ph = ['pau'] + [p[0] for p in g2p(t)]; U.append(dict(f=f, i=i, j=j, ph=ph, t=t, w=who))
    al = np.concatenate([AN[u['f']][2][u['i']:u['j']] for u in U]); c = mfcc(al); m, s = c.mean(0), c.std(0) + 1e-6
    for u in U: f0, v, E, A = [q[u['i']:u['j']] for q in AN[u['f']]]; v = np.where(f0 > 0, v, v * .4); c = (mfcc(E) - m) / s; u['X'] = feats_(c, v); u.update(f0=f0, E=E, A=A, c=c)
    return U
def pack_(fn, U, N, o, EE, FF, AA, CC):
    for ui, u in enumerate(U):
        n = len(u['ph'])
        for k, (p, b) in enumerate(zip(u['ph'], u['b'])):
            if p == 'pau' or b is None: continue
            N.append((p, u['ph'][k - 1], u['ph'][k + 1], o + b[0], o + b[1], ui, k, k >= n - 5))
        EE.append(u['E']); FF.append(u['f0']); AA.append(u['A'][:, ::16]); CC.append(u['c']); o += len(u['f0'])
    np.savez(fn, E=np.concatenate(EE).astype(np.float32), f0=np.concatenate(FF).astype(np.float32), A=np.concatenate(AA).astype(np.float32), c=np.concatenate(CC).astype(np.float32), n=json.dumps([[*map(lambda q: int(q) if isinstance(q, (np.integer, bool, np.bool_)) else q, x)] for x in N]), t=json.dumps([u['t'] for u in U], ensure_ascii=False)); return load_(fn)
def feats_(c, v): q = np.pad(c, ((3, 3), (0, 0)), 'edge'); d = (q[6:] - q[:-6]) * .35 + (q[5:-1] - q[1:-5]) * .25; return np.concatenate([c, d * 1.6, (np.convolve(v, np.ones(3) / 3, 'same')[:, None] - .5) * 3], 1)
def load_(fn):
    z = np.load(fn); d = dict(E=z['E'], f0=z['f0'], A=np.repeat(z['A'], 16, 1)[:, :K], c=z['c'], N=json.loads(str(z['n'])), t=json.loads(str(z['t']))); d['by'] = {}
    for i, u in enumerate(d['N']): d['by'].setdefault(u[0], []).append(i)
    d['len'] = {p: float(np.median([d['N'][i][4] - d['N'][i][3] for i in q])) for p, q in d['by'].items()}; d['mc'] = {p: np.mean([d['c'][d['N'][i][3]:d['N'][i][4]].mean(0) for i in q], 0) for p, q in d['by'].items()}; d['me'] = {p: float(np.median([d['E'][d['N'][i][3]:d['N'][i][4]].mean() for i in q])) for p, q in d['by'].items()}
    return d
# ---------- подбор звуков
CLS = {}; [CLS.__setitem__(p, i) for i, g in enumerate((('p', 'b', 'm', 'f', 'v'), ('t', 'd', 'n', 's', 'z', 'c', 'l', 'r'), ('sh', 'zh'), ('k', 'g', 'h'), ("p'", "b'", "m'", "f'", "v'"), ("t'", "d'", "n'", "s'", "z'", "l'", "r'", 'ch', 'sch', 'j'), ("k'", "g'", "h'"), ('a1', 'a', 'x'), ('o1',), ('u1', 'u'), ('i1', 'i', 'e1'), ('y1', 'y'), ('pau',))) for p in g]
def ctx(a, b): return 0 if a == b else .35 if base_(a) == base_(b) or a.rstrip('1') == b.rstrip('1') else .55 if CLS.get(a) == CLS.get(b) else 1.0
ALT = {"f'": 'f', "h'": 'h', "g'": "k'", "b'": "p'", "z'": 'z', 'zh': 'sh', 'sch': 'ch', "p'": "b'", 'a': 'x', 'x': 'a', 'y': 'y1', 'u': 'u1', 'u1': 'u', 'i': 'i1', 'e1': 'i1', "k'": 'k', 'g': 'k', 'h': 'k', "m'": 'm', "v'": 'v', "d'": 't\'', 'j': 'i', 'f': 'v', 'c': 's', "l'": 'l', "r'": 'r', "s'": 's', "t'": 't'}
def select(D, ph, ban=(), kj=1.0):
    n = len(ph); C = []; TC = []
    for k, p in enumerate(ph):
        if p == 'pau': C.append([-1]); TC.append(np.zeros(1)); continue
        q = p; g = [i for i in D['by'].get(q, []) if D['N'][i][5] not in ban]; pen = 0
        while len(g) < 1: q = ALT[q]; pen += 1.5; g = [i for i in D['by'].get(q, []) if D['N'][i][5] not in ban]
        tc = []
        for i in g:
            u = D['N'][i]; L = u[4] - u[3]; m = D['len'][q]; v = isv(p); w = 1.0 if v else .8; e = float(np.abs(D['c'][u[3]:u[4]].mean(0) - D['mc'][q])[1:8].mean()); lr = abs(math.log(L / m)); tc.append(pen + w * (ctx(u[1], ph[k - 1] if k else 'pau') + ctx(u[2], ph[k + 1] if k + 1 < n else 'pau')) + .55 * max(0, e - .5) + .8 * max(0, lr - .45) + (.6 if L < 5 and v else 0) + (.25 if u[7] != (k >= n - 4) else 0))
        tc = np.array(tc); j = np.argsort(tc)[:70]; C.append([g[a] for a in j]); TC.append(tc[j])
    D_ = TC[0]; B = []
    for k in range(1, n):
        a, b = C[k - 1], C[k]
        if a[0] < 0 or b[0] < 0: J = np.zeros((len(b), len(a)))
        else:
            ea = np.array([D['c'][D['N'][i][4] - 1] for i in a]); sb = np.array([D['c'][D['N'][i][3]] for i in b]); J = .35 + .42 * np.sqrt(((sb[:, None] - ea[None]) ** 2)[:, :, :10].mean(2)); ia, ib = np.array(a), np.array(b); J[(ib[:, None] == ia[None] + 1)] = 0
            for x, i in enumerate(b):
                for y, j in enumerate(a):
                    if i == j + 1 and D['N'][i][5] != D['N'][j][5]: J[x, y] = .8
        q = D_[None] + J * kj; B.append(q.argmin(1)); D_ = q.min(1) + TC[k]
    r = [int(D_.argmin())]
    for b in B[::-1]: r.append(int(b[r[-1]]))
    r = r[::-1]; return [C[k][r[k]] for k in range(n)], float(D_.min() / n)
def speak(text, D, f0=200., rng=1.0, rate=1.0, warp=1.0, breath=0., mono=0., jit=.006, ban=(), pau=1.0, seed=1, raw=False, end=None, tilt=0.):
    """новая фраза чужими звуками. f0 — средняя высота, rng — живость, mono 0..1 — роботом"""
    P_ = g2p(text); ph = ['pau'] + [p[0] for p in P_]; sel, cost = select(D, ph, ban); E = []; A = []; V = []; SEG = []; o = 0; prev = -9
    for k, (p, i) in enumerate(zip(ph, sel)):
        if p == 'pau': m = int((.05 if k == 0 else PA[P_[k - 1][1]] * pau if k < len(ph) - 1 else .12) / HS); E.append(np.full((m, K), -17., np.float32)); A.append(np.ones((m, K), np.float32)); V.append(np.zeros(m)); SEG.append((p, o, o + m, P_[k - 1][1] if k else '')); o += m; prev = -9; continue
        u = D['N'][i]; a, b = u[3], u[4]; L = b - a; md = D['len'].get(p, L); fin = any(q == 'pau' for q in ph[k + 1:k + 4]) and isv(p); t = np.clip(L, .72 * md, 1.35 * md) * (1.28 if fin and p.endswith('1') else 1.12 if fin else 1) / rate; m = max(3, int(round(t))); x = np.linspace(a, b - 1, m); j = x.astype(int); w = (x - j)[:, None].astype(np.float32); j1 = np.minimum(j + 1, b - 1); e = D['E'][j] * (1 - w) + D['E'][j1] * w; e = e + np.float32(.7 * np.clip(D['me'].get(p, e.mean()) - e.mean(), -2.5, 2.5)); a_ = D['A'][j]; vv = (D['f0'][j] > 0).astype(float)
        if isv(p) or base_(p) in ('m', 'n', 'l', 'j', 'r', 'v'): vv[:] = 1; a_ = np.minimum(a_, np.interp(FQ, [0, 1500, 4000, 7000], [.05, .12, .45, .8]).astype(np.float32))
        elif base_(p) in ('s', 'sh', 'sch', 'f', 'h', 'c', 'ch', 'p', 't', 'k'): vv[:] = 0
        elif p != 'pau': vv[:] = 1; a_ = np.where(vv[:, None] > 0, np.minimum(a_, .6), a_)
        if E and prev >= 0 and not (i == prev + 1 and D['N'][prev][5] == u[5]):  # стык: разница спектров растекается на 30 мс
            q = E[-1]; d = q[-1] - e[0]; n1, n2 = min(6, len(q)), min(6, len(e)); E[-1][-n1:] -= .5 * d * np.linspace(0, 1, n1 + 1, dtype=np.float32)[1:, None]; e[:n2] += .5 * d * np.linspace(1, 0, n2 + 1, dtype=np.float32)[:-1, None]
        E.append(e.astype(np.float32)); A.append(a_); V.append(vv); SEG.append((p, o, o + m, '')); o += m; prev = i
    E = np.concatenate(E); A = np.concatenate(A); V = np.concatenate(V) > .5; M = len(V); g = np.zeros(M); a = 0; ps = [s for s in SEG if s[0] == 'pau'][1:]
    for s in ps:  # мелодика по синтагмам
        seg = [q for q in SEG if a <= q[1] < s[1] and q[0] != 'pau']
        if not seg: a = s[2]; continue
        t0, t1 = seg[0][1], s[1]; acc = [q for q in seg if q[0].endswith('1')]; x = np.arange(t0, t1); u = (x - t0) / max(1, t1 - t0); z = .10 - .26 * u if s[3] in '.!:' else .10 - .14 * u; c = s[3]
        for k, q in enumerate(acc):
            m = (q[1] + q[2]) / 2; w = max(9, (q[2] - q[1]) * .8); last = k == len(acc) - 1; h = .17 if not last else {'.': -.14, '!': .26, '?': .55, ',': .26, '—': .24, '…': -.05, ':': .18}.get(c, 0); pos = m - (3 if h > 0 else -4); z = z + h * np.exp(-((x - pos) / w) ** 2)
            if last and c in '.!?…': z = z - (.20 if c != '?' else .16) * np.clip((x - q[2]) / 24, 0, 1)
        g[t0:t1] = z; a = s[2]
    r = np.random.default_rng(seed); g = g * rng * (1 - mono); n_ = np.convolve(r.normal(size=M + 40), np.hanning(41) / np.hanning(41).sum(), 'same')[:M] * .10 * (1 - mono); f = f0 * 2 ** (g + n_); f = np.where(V, f, 0)
    if raw: return f, E, A, SEG, cost
    y = synth(f, E, A, warp, breath, jit, seed, tilt); return up(y), SEG, cost
def morph(x, pf=1.0, warp=1.0, breath=0., jit=.0, seed=1, rate=1.0, f0=None, tilt=0.):
    """та же речь другим голосом: высота ×pf, размер горла ×1/warp"""
    f, v, E, A = anal(dn(x))
    if rate != 1: M = int(len(f) / rate); i = np.minimum((np.arange(M) * rate).astype(int), len(f) - 1); f, E, A = f[i], E[i], A[i]
    g = np.where(f > 0, f * pf if f0 is None else f0 * (np.maximum(f, 1) / np.median(f[f > 0])) ** pf, 0); return up(synth(g, E, A, warp, breath, jit, seed, tilt))
