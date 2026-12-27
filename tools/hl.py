#!/usr/bin/env python3
"""Скрытая проверка игры: поднимает сервер, открывает игру в невидимом Chrome, выполняет сценарий, складывает кадры в tools/out.
python3 tools/hl.py сценарий.js [--url '/?dev'] [--size 1400x900] [--dpr 1] [--time 180] [--safari: движок Safari вместо Chrome, без shoot; --ua ИМЯ: назваться другим браузером]
В сценарии доступны GAME, BOT, snap(имя) — только 3D-картинка, shoot(имя) — весь экран вместе с кнопками и надписями, note(...), wait(мс)."""
import sys, os, subprocess, time, json, socket, tempfile, shutil, signal, base64, struct, urllib.request
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); OUT = os.path.join(R, 'tools', 'out')
def arg(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
def free():
    # несколько прогонов сразу: порт берётся от номера процесса, иначе два прогона могут выбрать один и тот же
    for i in range(200):
        p = 20000 + (os.getpid() * 7 + i * 131) % 28000; s = socket.socket()
        try: s.bind(('127.0.0.1', p)); s.close(); return p
        except OSError: s.close()
    raise SystemExit('нет свободного порта')
def cdp(prof, method, params, wait=20):
    """Один вопрос странице через отладочный порт Chrome (WebSocket без посторонних библиотек)."""
    port = open(os.path.join(prof, 'DevToolsActivePort')).read().split()[0]
    page = [t for t in json.load(urllib.request.urlopen('http://127.0.0.1:%s/json/list' % port, timeout=5)) if t['type'] == 'page'][0]['webSocketDebuggerUrl']
    s = socket.create_connection(('127.0.0.1', int(port)), wait); f = s.makefile('rb')
    s.sendall(('GET %s HTTP/1.1\r\nHost: 127.0.0.1:%s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n' % (page.split(port, 1)[1], port, base64.b64encode(os.urandom(16)).decode())).encode())
    while f.readline().strip(): pass
    m = json.dumps({'id': 1, 'method': method, 'params': params}).encode(); k = os.urandom(4)
    s.sendall((bytes([0x81, 0x80 | len(m)]) if len(m) < 126 else bytes([0x81, 0xfe]) + struct.pack('>H', len(m))) + k + bytes(c ^ k[i % 4] for i, c in enumerate(m))); got = b''
    while True:
        a, n = f.read(2); n &= 127; n = struct.unpack('>H', f.read(2))[0] if n == 126 else struct.unpack('>Q', f.read(8))[0] if n == 127 else n; got += f.read(n)
        if a & 128:
            r = json.loads(got); got = b''
            if r.get('id') == 1: break
    s.close(); return r.get('result', r)
def shot(prof, dst): open(dst, 'wb').write(base64.b64decode(cdp(prof, 'Page.captureScreenshot', {'format': 'png'})['data']))
# что происходило, если сценарий не ответил: состояние игры и последние записи проверочного игрока
WHY = "(()=>{const w=document.getElementById('g').contentWindow,o={notes:L.slice(-12)};try{const G=w.GAME;o.st=G.st();o.p=[G.P.pos.x,-G.P.pos.z,G.P.pos.y].map(v=>+v.toFixed(2));o.obj=G.S.obj;o.sc=G.S.scene;}catch(e){o.e=String(e);}try{o.log=(w.BOT.log||[]).slice(-6);o.simT=w.BOT.simT;}catch(e){}try{o.r2=w.RUN2.L.slice(-5);}catch(e){}return JSON.stringify(o);})()"
src = open(sys.argv[1], encoding='utf-8').read(); url = arg('--url', '/?dev'); w, h = arg('--size', '1400x900').split('x'); T = float(arg('--time', '180')); tag = 'hl%d' % os.getpid(); port = free()
page = """<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#000}iframe{border:0;width:100vw;height:100vh;display:block}</style><iframe id="g" src="%s"></iframe><script>
const save=(p,b)=>fetch('/save?path=tools/out/'+p,{method:'POST',body:b}),wait=ms=>new Promise(r=>setTimeout(r,ms)),L=[];const note=(...a)=>{L.push(a.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '));};
(async()=>{try{const f=document.getElementById('g');let w;f.contentWindow.addEventListener&&0;for(let i=0;i<1200;i++){w=f.contentWindow;if(!w.__h&&w.document&&w.document.body){w.__h=1;w.addEventListener('error',e=>note('ОШИБКА СТРАНИЦЫ',e.message,(e.filename||'').split('/').pop()+':'+e.lineno+':'+e.colno));w.addEventListener('unhandledrejection',e=>note('ОШИБКА ПРОМИСА',String(e.reason&&e.reason.stack||e.reason)));for(const k of ['error','warn']){const o=w.console[k];w.console[k]=(...a)=>{note('консоль '+k,...a.map(x=>x&&x.stack?x.stack:String(x).slice(0,600)));o.apply(w.console,a);};}}if(w.GAME&&w.GAME.st().ready)break;await wait(100);}
if(!(w.GAME&&w.GAME.st().ready))throw new Error('игра не загрузилась: '+(w.document.querySelector('#load')||{}).innerText);
await new Promise((r,j)=>{const s=w.document.createElement('script');s.src='/tools/bot.js';s.onload=r;s.onerror=j;w.document.body.append(s);});
w.snap=async(n,o={})=>{if(!o.keep)w.GAME.draw();const v=w.document.querySelector('#view'),c=w.document.createElement('canvas'),k=o.k||1;c.width=v.width*k;c.height=v.height*k;c.getContext('2d').drawImage(v,0,0,c.width,c.height);const b=await new Promise(r=>c.toBlob(r,'image/png'));await save(n+'.png',b);};
w.shoot=async n=>{await save('%s.shot',n);for(let i=0;i<100;i++){await wait(100);if((await fetch('/tools/out/%s.ok?'+i,{method:'HEAD'})).ok){await save('%s.got','1');return;}}note('снимок не вышел',n);};
w.note=note;w.wait=wait;w.saveFile=save;await w.eval('(async()=>{'+%s+'\\n})()');}catch(e){note('ОШИБКА СЦЕНАРИЯ '+(e&&e.stack||e));}await save('%s.log',L.join('\\n'));})();
</script>""" % (url, tag, tag, tag, json.dumps(src), tag)
os.makedirs(OUT, exist_ok=True); pg = os.path.join(OUT, tag + '.html'); lg = os.path.join(OUT, tag + '.log'); open(pg, 'w', encoding='utf-8').write(page); prof = tempfile.mkdtemp(prefix='hl')
sv = subprocess.Popen(([sys.executable, os.environ['BAD'], os.path.join(R, 'tools'), str(port)] if os.environ.get('BAD') else [sys.executable, os.path.join(R, 'tools', 'serve.py'), '--port', str(port)]), stdout=subprocess.DEVNULL, stderr=open(os.environ['BAD'] + '.log', 'w') if os.environ.get('BAD') else open(os.path.join(OUT, tag + '.srv'), 'w'))
for i in range(150):  # сервер поднимается не мгновенно, особенно когда прогонов несколько: Chrome открывать только после него
    try: socket.create_connection(('127.0.0.1', port), .2).close(); break
    except OSError: time.sleep(.05)
addr = 'http://localhost:%d/tools/out/%s.html' % (port, tag); WK = '--safari' in sys.argv
ch = subprocess.Popen(['osascript', '-l', 'JavaScript', os.path.join(R, 'tools', 'wk.js'), addr, str(T), w, h, lg, arg('--ua', '')] if WK else ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check', '--mute-audio', '--disable-extensions', '--disable-sync', '--disable-background-networking', '--disable-component-update', '--disable-background-timer-throttling', '--autoplay-policy=no-user-gesture-required', '--window-size=%s,%s' % (w, h), '--force-device-scale-factor=' + arg('--dpr', '1'), '--use-angle=metal', '--ignore-gpu-blocklist', addr], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
t0 = time.time(); ok = False
try:
    while time.time() - t0 < T:
        if os.path.exists(lg): time.sleep(.2); ok = True; break
        if ch.poll() is not None: break
        q = os.path.join(OUT, tag + '.shot')
        if os.path.exists(q):
            time.sleep(.05); n = open(q, encoding='utf-8').read(); os.remove(q)
            try: shot(prof, os.path.join(OUT, n + '.png')); open(os.path.join(OUT, tag + '.ok'), 'w').close()
            except Exception as e: print('снимок', n, repr(e))
        if os.path.exists(os.path.join(OUT, tag + '.got')): os.remove(os.path.join(OUT, tag + '.got')); os.remove(os.path.join(OUT, tag + '.ok'))
        time.sleep(.1)
finally:
    if not ok and ch.poll() is None and not WK:
        try: print('ГДЕ СТОИТ:', cdp(prof, 'Runtime.evaluate', {'expression': WHY}, 6)['result'].get('value'))
        except Exception as e: print('страница не отвечает: похоже на бесконечный цикл', repr(e))
    ch.terminate(); sv.terminate()
    try: ch.wait(8)
    except Exception: ch.kill()
    print(open(lg, encoding='utf-8').read() if ok else 'НЕТ ОТВЕТА за %d с' % (time.time() - t0)); print('время %.1f с' % (time.time() - t0))
    q = os.path.join(OUT, tag + '.srv'); no = sorted({l.strip() for l in open(q, encoding='utf-8') if ' 404 ' in l and tag not in l and 'favicon' not in l}) if os.path.exists(q) else []
    if no: print('НЕТ ФАЙЛОВ:', len(no), *no[:20], sep='\n  ')
    for p in (q, pg, lg, os.path.join(OUT, tag + '.ok'), os.path.join(OUT, tag + '.got'), os.path.join(OUT, tag + '.shot')):
        if os.path.exists(p): os.remove(p)
    shutil.rmtree(prof, ignore_errors=True)
