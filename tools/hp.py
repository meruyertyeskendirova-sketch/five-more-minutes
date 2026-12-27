#!/usr/bin/env python3
"""Запуск модуля в невидимом Chrome на пустой странице: python3 tools/hp.py файл.js [--time 60]
В модуле есть save(путь, blob), note(...). Путь сохранения — от корня проекта."""
import sys, os, subprocess, time, json, socket, tempfile, shutil
R = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); OUT = os.path.join(R, 'tools', 'out')
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
T = float(sys.argv[sys.argv.index('--time') + 1]) if '--time' in sys.argv else 60; tag = 'hp%d' % os.getpid()
src = open(sys.argv[1], encoding='utf-8').read(); im = '\n'.join(l for l in src.split('\n') if l.startswith('import ')); body = '\n'.join(l for l in src.split('\n') if not l.startswith('import '))
page = """<!doctype html><meta charset="utf-8"><body><script type="importmap">{"imports":{"three":"/vendor/three/three.module.js","three/addons/":"/vendor/three/addons/"}}</script><script>const L=[];window.note=(...a)=>L.push(a.map(x=>typeof x==='string'?x:JSON.stringify(x)).join(' '));window.save=(p,b)=>fetch('/save?path='+encodeURIComponent(p),{method:'POST',body:b});window.fin=()=>save('tools/out/%s.log',L.join('\\n')||'готово');addEventListener('error',e=>{note('ОШИБКА',e.message,(e.filename||'').split('/').pop()+':'+e.lineno);fin();});</script>
<script type="module">%s
try{%s
}catch(e){note('ОШИБКА',String(e&&e.stack||e));}fin();</script>""" % (tag, im, body)
pg = os.path.join(OUT, tag + '.html'); lg = os.path.join(OUT, tag + '.log'); open(pg, 'w', encoding='utf-8').write(page); prof = tempfile.mkdtemp(prefix='hp')
sv = subprocess.Popen([sys.executable, os.path.join(R, 'tools', 'serve.py'), '--port', str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(.4)
ch = subprocess.Popen(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check', '--mute-audio', '--disable-extensions', '--disable-sync', '--disable-background-networking', '--disable-component-update', '--window-size=1200,900', '--use-angle=metal', '--ignore-gpu-blocklist', 'http://localhost:%d/tools/out/%s.html' % (port, tag)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
t0 = time.time(); ok = False
try:
    while time.time() - t0 < T:
        if os.path.exists(lg): time.sleep(.2); ok = True; break
        time.sleep(.2)
finally:
    ch.terminate(); sv.terminate()
    try: ch.wait(8)
    except Exception: ch.kill()
    print(open(lg, encoding='utf-8').read() if ok else 'НЕТ ОТВЕТА'); print('%.1f с' % (time.time() - t0))
    for p in (pg, lg):
        if os.path.exists(p): os.remove(p)
    shutil.rmtree(prof, ignore_errors=True)
