#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает готовую версию игры: копия папки game, где уровни и модели (.bin, .glb) сжаты gzip без потерь.
  python3 tools/pack.py КУДА        страница на claude.ai: сжатые файлы лежат текстом (base64 в .json), потому что двоичные файлы она отдаёт не всем гостям
  python3 tools/pack.py КУДА web    обычный сайт и GitHub Pages: те же имена файлов, внутри gzip; плюс значки и манифест из папки web
  python3 tools/pack.py КУДА app    то же без значков: начинка приложения для Android (tools/apk.py)
Папка КУДА должна быть новой. Игра сама узнаёт сжатый файл по первым двум байтам (src/core.js, getBin)."""
import base64, collections, glob, gzip, json, os, re, shutil, sys

src = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'game')
dst = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) == 3 else 'page'
assert len(sys.argv) in (2, 3) and mode in ('page', 'web', 'app'), __doc__
web = mode != 'page'  # файлы как есть
shutil.copytree(src, dst, ignore=shutil.ignore_patterns('.DS_Store'))
os.rename(dst + '/vendor/three/LICENSE', dst + '/vendor/three/LICENSE.txt')

STEP = 48 * 1024  # кратно трём, чтобы куски base64 склеивались без хвостов
for d in ('level', 'models'):
    d = os.path.join(dst, 'assets', d)
    for f in sorted(os.listdir(d)):
        if f.endswith(('.bin', '.glb')):
            p = os.path.join(d, f)
            b = gzip.compress(open(p, 'rb').read(), 9, mtime=0)
            if web:
                open(p, 'wb').write(b)
                continue
            with open(p + '.json', 'w') as o:
                o.write('[' + ',\n'.join('"%s"' % base64.b64encode(b[i:i + STEP]).decode() for i in range(0, len(b), STEP)) + ']\n')
            os.remove(p)

def bundle(limit=70000, size=1600000):
    """На странице не больше 512 файлов, поэтому мелкие звуки складываем в пачки: по главам и этажам, где они звучат."""
    a = dst + '/assets/audio/'
    where = {'game': 'one', 'shur': 'one', 'hvat': 'one', 'mini': 'one', 'death1': 'one', 'ui': 'one', 'open': 'lift', 'hubs': 'lift', 'lift': 'lift', 'depo': 'depo', 'food': 'food', 'tech': 'tech',
             'tele': 'tele', 'pool': 'pool', 'atel': 'atel', 'mirror': 'atel', 'conc': 'stage', 'frost': 'stage', 'nii': 'nii', 'abon': 'nii', 'truth': 'nii', 'y99': 'y99', 'end': 'y99', 'deaths': 'die'}
    words = collections.defaultdict(set)
    for p in glob.glob(dst + '/src/*.js') + glob.glob(dst + '/src/c2/*.js'):
        g = where.get(os.path.basename(p)[:-3], 'all')
        for q in re.findall(r"'[^'\n]*'|`[^`\n]*`", open(p, encoding='utf-8').read()):
            for w in re.findall(r'\w+', q):
                words[w].add(g)
    group = collections.defaultdict(list)
    for f in sorted(os.listdir(a)):
        n, e = os.path.splitext(f)
        if e != '.mp3' or os.path.getsize(a + f) > limit:
            continue
        g = words[n] or words[n.rstrip('0123456789')]
        if len(g) > 1:
            g = g - {'die'}
        group[g.pop() if len(g) == 1 else 'one' if n.startswith('v_') else 'all'].append(n)
    where = {}
    for g, l in group.items():
        i, k, part = 1, 0, {}
        for n in l + [None]:
            b = open(a + n + '.mp3', 'rb').read() if n else b''
            if part and (n is None or k + len(b) > size):
                json.dump(part, open(a + 'pack_%s%d.json' % (g, i), 'w'), separators=(',', ':'))
                where.update({q: '%s%d' % (g, i) for q in part})
                i, k, part = i + 1, 0, {}
            if n:
                part[n] = base64.b64encode(b).decode()
                k += len(b)
    for n in where:
        os.remove(a + n + '.mp3')
    j = json.load(open(a + 'index.json', encoding='utf-8'))
    j['p'] = where
    json.dump(j, open(a + 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('звуков в пачках', len(where), collections.Counter(where.values()))


def head(line):
    p = dst + '/index.html'
    s = open(p, encoding='utf-8').read()
    a = '<meta name="viewport"'
    assert s.count(a) == 1
    open(p, 'w', encoding='utf-8').write(s.replace(a, line + '\n' + a))


if mode == 'page':
    bundle()
    head('<meta name="packed" content="json">')
if mode == 'web':
    for f in glob.glob(os.path.dirname(src) + '/web/*'):
        shutil.copy(f, dst)
    open(dst + '/.nojekyll', 'w').close()
    head('<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-180.png">')
n = [os.path.join(r, f) for r, _, fs in os.walk(dst) for f in fs]
print(len(n), 'файлов,', round(sum(map(os.path.getsize, n)) / 1e6, 1), 'МБ')
