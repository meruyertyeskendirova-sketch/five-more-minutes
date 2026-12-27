#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает приложение для Android: python3 tools/apk.py КУДА.apk [--debug]
Нужен только установленный Android Studio: из него берутся Java, сборщик dex и описания классов Android. Интернет не нужен.
Что происходит: игра (tools/pack.py … app) ложится в assets/www, android/src собирается в classes.dex, манифест и таблица
ресурсов переводятся в двоичный вид, всё складывается в zip и подписывается (APK Signature Scheme v2).
Ключ подписи лежит в android/key. Без него новую версию нельзя поставить поверх старой, поэтому его надо хранить и никому не отдавать."""
import glob, hashlib, os, re, secrets, shutil, struct, subprocess, sys, tempfile, zlib
import xml.etree.ElementTree as ET

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = R + '/android'
STUDIO = os.environ.get('STUDIO', '/Applications/Android Studio.app/Contents')
JAVA = STUDIO + '/jbr/Contents/Home/bin/'; R8 = STUDIO + '/plugins/android/lib/r8.jar'; LIB = STUDIO + '/plugins/design-tools/lib/layoutlib.jar'
NS = 'http://schemas.android.com/apk/res/android'; KEY = os.environ.get('APK_KEY', A + '/key')
DEBUG = '--debug' in sys.argv
u8, u16, u32, u64 = (lambda f: lambda *a: struct.pack('<%d%s' % (len(a), f), *a))('B'), (lambda f: lambda *a: struct.pack('<%d%s' % (len(a), f), *a))('H'), (lambda f: lambda *a: struct.pack('<%d%s' % (len(a), f), *a))('I'), (lambda f: lambda *a: struct.pack('<%d%s' % (len(a), f), *a))('Q')
NO = 0xFFFFFFFF


def run(*a, **k):
    r = subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **k)
    if r.returncode:
        sys.exit('не вышло: %s\n%s\n%s' % (' '.join(a[:4]), r.stdout.decode('utf-8', 'replace'), r.stderr.decode('utf-8', 'replace')))
    return r.stdout


def constants(cls):
    """Числа из классов Android (android.R$attr и другие): их не надо помнить, они лежат в Android Studio."""
    t = run(JAVA + 'javap', '-constants', '-cp', LIB, cls).decode()
    return {m[0]: int(m[1]) for m in re.findall(r'static final int (\w+) = (-?\d+);', t)}


# ---------- двоичный XML и таблица ресурсов
def chunk(kind, head, body=b''):
    return u16(kind, 8 + len(head)) + u32(8 + len(head) + len(body)) + head + body


def pool(strings):
    off, data = [], b''
    for s in strings:
        off.append(len(data)); b = s.encode('utf-16-le'); assert len(b) // 2 < 0x8000
        data += u16(len(b) // 2) + b + u16(0)
    data += b'\0' * (-len(data) % 4)
    return chunk(0x0001, u32(len(strings), 0, 0, 28 + 4 * len(strings), 0), u32(*off) + data) if strings else chunk(0x0001, u32(0, 0, 0, 0, 0))


FLAGS = {'configChanges': 'CONFIG_', 'screenOrientation': 'SCREEN_ORIENTATION_', 'launchMode': 'LAUNCH_'}
ENUM = {('appCategory', 'game'): 0}
snake = lambda s: re.sub(r'([A-Z])', r'_\1', s).upper()


def axml(path, attr, info, ids):
    """Обычный XML → двоичный, как его ждёт Android: имена атрибутов заменены номерами, атрибуты отсортированы по ним."""
    root = ET.parse(path).getroot(); names = []
    for e in root.iter():
        for k in e.attrib:
            if k.startswith('{' + NS + '}') and k.split('}')[1] not in names:
                names.append(k.split('}')[1])
    names.sort(key=lambda n: attr[n]); st = list(names); st_i = {}

    def s(x):  # номера первых строк заняты именами атрибутов: на них смотрит карта ресурсов
        if x not in st_i:
            st_i[x] = len(st); st.append(x)
        return st_i[x]

    def value(n, v):
        if v.startswith('@'):
            return NO, 0x01, ids[v]
        if n in FLAGS:
            r = 0
            for p in v.split('|'):
                r |= info[FLAGS[n] + snake(p)] & NO
            return NO, 0x11 if n == 'configChanges' else 0x10, r
        if (n, v) in ENUM:
            return NO, 0x10, ENUM[n, v]
        if v in ('true', 'false'):
            return NO, 0x12, NO if v == 'true' else 0
        if re.fullmatch(r'0x[0-9a-fA-F]+', v):
            return NO, 0x11, int(v, 16)
        if n != 'versionName' and re.fullmatch(r'\d+', v):
            return NO, 0x10, int(v)
        i = s(v); return i, 0x03, i

    out = []; line = [1]; and_, uri = s('android'), s(NS)

    def node(e):
        L = []
        for k, v in e.attrib.items():
            if k.startswith('{'):
                n = k.split('}')[1]; raw, t, d = value(n, v); L.append((0, attr[n], uri, names.index(n), raw, t, d))
            else:
                i = s(v); L.append((1, 0, NO, s(k), i, 0x03, i))
        if DEBUG and e.tag == 'application' and 'debuggable' in names:
            L.append((0, attr['debuggable'], uri, names.index('debuggable'), NO, 0x12, NO))
        L.sort(key=lambda q: (q[0], q[1])); line[0] += 1; ln = line[0]
        out.append(chunk(0x0102, u32(ln, NO), u32(NO, s(e.tag)) + u16(20, 20, len(L), 0, 0, 0) + b''.join(u32(q[2], q[3], q[4]) + u16(8) + u8(0, q[5]) + u32(q[6] & NO) for q in L)))
        for c in e:
            node(c)
        out.append(chunk(0x0103, u32(ln, NO), u32(NO, s(e.tag))))
    if DEBUG and root.tag == 'manifest':
        names.append('debuggable'); names.sort(key=lambda n: attr[n]); st[:] = names; st_i.clear(); and_, uri = s('android'), s(NS)
    node(root)
    body = b''.join(out)
    return chunk(0x0003, b'', pool(st) + chunk(0x0180, b'', u32(*[attr[n] for n in names])) + chunk(0x0100, u32(1, NO), u32(and_, uri)) + body + chunk(0x0101, u32(1, NO), u32(and_, uri)))


def config(density=0, sdk=0):
    return u32(64) + u32(0, 0) + u8(0, 0) + u16(density) + u32(0, 0) + u16(sdk, 0) + b'\0' * 36


def arsc(package, table):
    """table: [(тип, [(имя, [(плотность, версия Android, файл)])])] → resources.arsc и номера вида @тип/имя."""
    files = []; keys = []; ids = {}; body = b''
    for ti, (tn, entries) in enumerate(table, 1):
        confs = sorted({c[:2] for _, v in entries for c in v}); fl = []
        for ei, (en, v) in enumerate(entries):
            keys.append(en) if en not in keys else 0; ids['@%s/%s' % (tn, en)] = 0x7F000000 | ti << 16 | ei
            fl.append((0x0100 if len({c[0] for c in v}) > 1 else 0) | (0x0400 if len({c[1] for c in v}) > 1 else 0))  # от чего зависит: плотность, версия
        body += chunk(0x0202, u8(ti, 0) + u16(0) + u32(len(entries)), u32(*fl))
        for c in confs:
            off, dat = [], b''
            for en, v in entries:
                f = [x[2] for x in v if x[:2] == c]
                if not f:
                    off.append(NO); continue
                files.append(f[0]) if f[0] not in files else 0
                off.append(len(dat)); dat += u16(8, 0) + u32(keys.index(en)) + u16(8) + u8(0, 3) + u32(files.index(f[0]))
            cf = config(*c); h = 20 + len(cf)
            body += chunk(0x0201, u8(ti, 0) + u16(0) + u32(len(entries), h + 4 * len(entries)) + cf, u32(*off) + dat)
    tp, kp = pool([t for t, _ in table]), pool(keys); nm = package.encode('utf-16-le')
    pk = chunk(0x0200, u32(0x7F) + nm + b'\0' * (256 - len(nm)) + u32(288, len(table), 288 + len(tp), len(keys), 0), tp + kp + body)
    return chunk(0x0002, u32(1), pool(files) + pk), ids


# ---------- zip: сжатое не сжимаем второй раз, несжатое выравниваем по 4 байта (так Android читает его прямо с диска)
STORED = ('.arsc', '.mp3', '.webp', '.png', '.jpg', '.woff2', '.glb', '.bin')


def zipped(items):
    out, cd = bytearray(), b''; T = (2026 - 1980) << 9 | 1 << 5 | 1
    for name, data in items:
        n = name.encode('ascii'); store = name.endswith(STORED); c = data
        if not store:
            z = zlib.compressobj(9, zlib.DEFLATED, -15); c = z.compress(data) + z.flush()
            if len(c) >= len(data):
                store, c = True, data
        x = b''
        if store:  # поле выравнивания из формата Android: 0xD935
            p = -(len(out) + 30 + len(n) + 6) % 4; x = u16(0xD935, 2 + p, 4) + b'\0' * p
        m = u16(0 if store else 8, 0, T); s = u32(zlib.crc32(data), len(c), len(data)); at = len(out)
        out += b'PK\3\4' + u16(20, 0) + m + s + u16(len(n), len(x)) + n + x
        assert not store or len(out) % 4 == 0
        out += c; cd += b'PK\1\2' + u16(20, 20, 0) + m + s + u16(len(n), 0, 0, 0, 0) + u32(0, at) + n
    return bytes(out), cd, len(items)


# ---------- подпись APK Signature Scheme v2
lp = lambda b: u32(len(b)) + b


def digest(parts):
    MB = 1 << 20; d = []
    for p in parts:
        for i in range(0, len(p), MB):
            c = p[i:i + MB]; d.append(hashlib.sha256(b'\xa5' + u32(len(c)) + c).digest())
    return hashlib.sha256(b'\x5a' + u32(len(d)) + b''.join(d)).digest()


def key():
    """Свой ключ: создаётся один раз, срок 30 лет. В сертификате только название игры."""
    os.makedirs(KEY, exist_ok=True); p, w = KEY + '/release.p12', KEY + '/password.txt'
    if not os.path.exists(p):
        with tempfile.TemporaryDirectory() as t:
            open(w, 'w').write(secrets.token_urlsafe(18) + '\n'); os.chmod(w, 0o600)
            run('openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-sha256', '-nodes', '-days', '10950', '-subj', '/CN=Five More Minutes', '-keyout', t + '/k.pem', '-out', t + '/c.pem')
            run('openssl', 'pkcs12', '-export', '-inkey', t + '/k.pem', '-in', t + '/c.pem', '-name', 'game', '-out', p, '-passout', 'file:' + w); os.chmod(p, 0o600)
        print('создан ключ подписи', p)
    return p, w


def signed(body, cd, n):
    p, w = key()
    with tempfile.TemporaryDirectory() as t:
        pem = run('openssl', 'pkcs12', '-in', p, '-nodes', '-passin', 'file:' + w); open(t + '/k.pem', 'wb').write(pem)
        cert = run('openssl', 'x509', '-in', t + '/k.pem', '-outform', 'DER'); pub = run('openssl', 'rsa', '-in', t + '/k.pem', '-pubout', '-outform', 'DER')
        end = lambda at: b'PK\5\6' + u16(0, 0, n, n) + u32(len(cd), at) + u16(0)
        d = digest([body, cd, end(len(body))])  # в подписи считается, что оглавление начинается там, где стоит сама подпись
        data = lp(lp(u32(0x0103) + lp(d))) + lp(lp(cert)) + lp(b'')
        open(t + '/d', 'wb').write(data); sig = run('openssl', 'dgst', '-sha256', '-sign', t + '/k.pem', t + '/d')
    signer = lp(data) + lp(lp(u32(0x0103) + lp(sig))) + lp(pub); v2 = lp(lp(signer))
    pair = u64(4 + len(v2)) + u32(0x7109871A) + v2; size = len(pair) + 8 + 16
    block = u64(size) + pair + u64(size) + b'APK Sig Block 42'
    return body + block + cd + end(len(body) + len(block))


def main(dst):
    assert os.path.exists(JAVA + 'javac') and os.path.exists(R8) and os.path.exists(LIB), 'не найден Android Studio: ' + STUDIO
    t = tempfile.mkdtemp(prefix='apk')
    try:
        src = [os.path.join(r, f) for r, _, fs in os.walk(A + '/src') for f in fs if f.endswith('.java')]
        os.makedirs(t + '/stub'); os.makedirs(t + '/cls'); os.makedirs(t + '/dex')
        J = [JAVA + 'javac', '--release', '8', '-Xlint:-options', '-encoding', 'utf-8']
        run(*J, '-cp', LIB, '-d', t + '/stub', *glob.glob(A + '/stub/**/*.java', recursive=True))
        run(*J, '-cp', t + '/stub:' + LIB, '-d', t + '/cls', *src)
        cls = [os.path.join(r, f) for r, _, fs in os.walk(t + '/cls') for f in fs]
        run(JAVA + 'java', '-cp', R8, 'com.android.tools.r8.D8', '--debug' if DEBUG else '--release', '--min-api', '24', '--lib', LIB, '--output', t + '/dex', *cls)
        attr, info = constants('android.R$attr'), constants('android.content.pm.ActivityInfo'); man = A + '/AndroidManifest.xml'
        res, ids = arsc(ET.parse(man).getroot().get('package'), [('drawable', [('icon_bg', [(640, 0, 'res/icon_bg.png')])]), ('mipmap', [('icon', [(640, 0, 'res/icon.png'), (0xFFFE, 26, 'res/icon26.xml')])])])
        for k, c in (('style', 'android.R$style'), ('color', 'android.R$color')):
            ids.update({'@android:%s/%s' % (k, n if k == 'color' else n.replace('_', '.')): v for n, v in constants(c).items()})
        items = [('AndroidManifest.xml', axml(man, attr, info, ids)), ('classes.dex', open(t + '/dex/classes.dex', 'rb').read()), ('resources.arsc', res),
                 ('res/icon.png', open(A + '/res/icon.png', 'rb').read()), ('res/icon_bg.png', open(A + '/res/icon_bg.png', 'rb').read()), ('res/icon26.xml', axml(A + '/res/icon26.xml', attr, info, ids))]
        www = t + '/www'; print(run(sys.executable, R + '/tools/pack.py', www, 'app').decode().strip().split('\n')[-1])
        for r, ds, fs in os.walk(www):
            ds.sort()
            for f in sorted(fs):
                p = os.path.join(r, f); items.append(('assets/www/' + os.path.relpath(p, www), open(p, 'rb').read()))
        open(dst, 'wb').write(signed(*zipped(items)))
    finally:
        shutil.rmtree(t, ignore_errors=True)
    print('готово:', dst, round(os.path.getsize(dst) / 1e6, 1), 'МБ, файлов', len(items))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) != 1:
        sys.exit(__doc__)
    main(os.path.abspath(a[0]))
