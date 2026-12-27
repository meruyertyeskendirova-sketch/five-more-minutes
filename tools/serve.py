#!/usr/bin/env python3
"""Локальный сервер для разработки: раздаёт game/ и tools/, умеет сохранять картинки из tools/*.html (только с этого компьютера)."""
import http.server, os, sys, urllib.parse, mimetypes
ROOT = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
GAME = os.path.realpath(os.environ.get('GAME_DIR') or os.path.join(ROOT, 'game'))  # можно проверить упакованную копию
WRITABLE = [os.path.join(ROOT, 'game', 'assets'), os.path.join(ROOT, 'blender', 'src2d'), os.path.join(ROOT, 'tools', 'out')]
for ext, t in {'.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.webp': 'image/webp', '.woff2': 'font/woff2', '.json': 'application/json', '.mp4': 'video/mp4', '.mp3': 'audio/mpeg'}.items():
    mimetypes.add_type(t, ext)

def same_case(full, base):
    """На Mac «A.webp» и «a.webp» — один файл, а на GitHub и в Android разные. Здесь имена тоже должны совпадать точно."""
    while len(full) > len(base):
        d, n = os.path.split(full)
        if n not in os.listdir(d): return False
        full = d
    return True

class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def translate_path(self, path):
        p = urllib.parse.unquote(urllib.parse.urlsplit(path).path)
        base = ROOT if p.startswith(('/tools/', '/blender/')) else GAME
        full = os.path.realpath(os.path.join(base, p.lstrip('/')))
        no = os.path.join(GAME, '__no__')
        if not full.startswith((ROOT, GAME)): return no
        if base == GAME and os.path.exists(full) and not same_case(full, GAME): sys.stderr.write('РЕГИСТР ' + p + '\n'); return no
        return full
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def do_POST(self):
        u = urllib.parse.urlsplit(self.path); q = urllib.parse.parse_qs(u.query)
        rel = (q.get('path') or [''])[0]; full = os.path.realpath(os.path.join(ROOT, rel))
        ok = u.path == '/save' and any(full.startswith(w + os.sep) for w in WRITABLE) and self.client_address[0] == '127.0.0.1'
        data = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if ok:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'wb') as f: f.write(data)
        body = b'ok' if ok else b'refused'
        self.send_response(200 if ok else 403); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, fmt, *a):
        if len(a) > 1 and str(a[1]).startswith(('4', '5')): sys.stderr.write((fmt % a) + '\n')

if __name__ == '__main__':
    port = int(sys.argv[sys.argv.index('--port') + 1]) if '--port' in sys.argv else 8123
    print('http://localhost:%d' % port, flush=True)
    http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
