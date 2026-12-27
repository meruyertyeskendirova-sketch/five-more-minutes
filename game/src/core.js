import * as THREE from 'three';
export { THREE };
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const B3 = (x, y, z = 0) => new THREE.Vector3(x, z, -y);          // координаты Blender -> three
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const damp = (a, b, l, dt) => a + (b - a) * (1 - Math.exp(-l * dt));
export const sstep = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export const ease = x => { x = clamp(x); return x * x * (3 - 2 * x); };
export const angDiff = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return d; };
let _s = 1234567; export const rand = () => { _s = (_s * 1664525 + 1013904223) >>> 0; return _s / 4294967296; };
export const rr = (a, b) => a + (b - a) * rand();
export const pick = a => a[Math.floor(rand() * a.length)];
export const $ = s => document.querySelector(s);
export const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
export const noise1 = t => { const i = Math.floor(t), f = t - i, h = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); }; return lerp(h(i), h(i + 1), f * f * (3 - 2 * f)) * 2 - 1; };

// ---------- настройки
export const store = { get(k, d) { try { const v = localStorage.getItem('5min.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } }, set(k, v) { try { localStorage.setItem('5min.' + k, JSON.stringify(v)); } catch { } }, del(k) { try { localStorage.removeItem('5min.' + k); } catch { } } };
// телефон или планшет: главный указатель — палец (?touch в адресе включает то же самое на компьютере)
export const APP = /[?&]app\b/.test(location.search); // приложение для Android: экран и так полный, «назад» и вырез камеры приходят снаружи
export const PHONE = /[?&]touch/.test(location.search) || matchMedia('(pointer: coarse)').matches;
export const opt = Object.assign({ sens: 1, vol: .85, music: .8, bright: PHONE ? 1.1 : 1, quality: PHONE ? 0 : 2, subs: true, bob: true, invert: false, buzz: true, fs: PHONE }, store.get('opt', {}));
export const LIGHT = PHONE ? (opt.quality < 2 ? 2 - opt.quality : 0) : 0; // лёгкие текстуры: 2 — вдвое меньше все крупные, 1 — только огромные; меняется после перезапуска
export const saveOpt = () => store.set('opt', opt);

// ---------- ввод
export const key = {}; export const mouse = { dx: 0, dy: 0, down: false };
const onceK = new Map(); let tickN = 0; // нажатие живёт несколько кадров: старый пробел не должен закрыть записку, открытую через минуту
export const pressed = k => { if (onceK.has(k)) { onceK.delete(k); return true; } return false; }, tap = k => { onceK.set(k, tickN); }, tickKeys = () => { tickN++; for (const [k, n] of onceK) if (tickN - n > 14) onceK.delete(k); };
export const MAC = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent), CK = MAC ? 'Ctrl' : 'C'; // на Windows Ctrl+W закрывает вкладку, поэтому там подсказываем C
export const input = { touch: PHONE, ax: 0, ay: 0, digits: false, aim: PHONE ? 1.4 : 1, menu: false, locked: false, want: false, ever: false, free: false, mx: .5, my: .5, onLock: null, onKey: null, onFree: null, onMiss: null, canvas: null, fake: false };
export function initInput(cv) {
  input.canvas = cv;
  addEventListener('keydown', e => {
    if (input.onKey && input.onKey(e)) { e.preventDefault(); return; }
    if (input.menu) { const d = e.code === 'ArrowDown' ? 1 : e.code === 'ArrowUp' ? -1 : 0; if (d) { e.preventDefault(); const l = [...document.querySelectorAll('#menu button:not(:disabled), #menu input')], i = l.indexOf(document.activeElement); l[(i + d + l.length) % l.length]?.focus(); } return; } // в меню работают стрелки, Tab, Enter и пробел
    if (['Space', 'Tab', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ControlLeft'].includes(e.code)) e.preventDefault(); if (!e.repeat) { key[e.code] = true; tap(e.code); }
  });
  addEventListener('keyup', e => { key[e.code] = false; });
  addEventListener('blur', () => { for (const k in key) key[k] = false; });
  addEventListener('mousemove', e => { if (input.touch) return; input.mx = e.clientX / innerWidth; input.my = e.clientY / innerHeight; if (input.locked) { mouse.dx += clamp(e.movementX, -160, 160); mouse.dy += clamp(e.movementY, -160, 160); } });
  addEventListener('mousedown', e => { if (!input.touch && (input.locked || input.fake)) { if (e.button === 0 || (e.button === 2 && e.ctrlKey)) { mouse.down = true; tap('Mouse0'); } else if (e.button === 2) tap('Mouse2'); } });
  addEventListener('mouseup', () => { if (!input.touch) mouse.down = false; }); document.documentElement.addEventListener('mouseleave', () => { input.mx = input.my = .5; });
  addEventListener('contextmenu', e => e.preventDefault());
  document.addEventListener('pointerlockchange', () => { const l = document.pointerLockElement === cv; const was = input.locked; if (input.touch || (input.free && !l)) return; if (l) { input.ever = true; input.free = false; document.body.classList.remove('free'); } input.locked = l; if (was !== l && input.onLock) input.onLock(l); });
}
let lt = 0; const ask = o => { try { const p = o ? input.canvas.requestPointerLock(o) : input.canvas.requestPointerLock(); return p && p.catch ? p : Promise.resolve(); } catch (e) { return Promise.reject(e); } }, got = () => input.locked || document.pointerLockElement === input.canvas;
// Мышь захватываем; если браузер или рамка страницы не дают, смотрим обычным движением мыши, а у края экрана камера поворачивается сама
export function lock() {
  if (input.fake || input.touch) { input.locked = input.want = true; return; } input.want = true; if (input.free) { input.locked = true; document.body.classList.add('free'); return; }
  ask({ unadjustedMovement: true }).catch(() => ask()).catch(() => { }); clearTimeout(lt);
  lt = setTimeout(() => { if (!input.want || got() || input.touch) return; if (!input.ever) { input.free = input.locked = true; document.body.classList.add('free'); input.onFree && input.onFree(); return; } ask().catch(() => { }); lt = setTimeout(() => { if (input.want && !got() && input.onMiss) input.onMiss(); }, 700); }, 900);
}
export const calm = () => clearTimeout(lt); // не просить мышь повторно
export function unlock() { if (input.fake || input.touch) { input.locked = input.want = false; return; } input.want = false; clearTimeout(lt); if (input.free) { input.locked = false; document.body.classList.remove('free'); return; } try { document.exitPointerLock(); } catch { } }
// во весь экран: только из щелчка по кнопке; если страница этого не разрешает, играем в окне
export const CANFS = !APP && !!(document.fullscreenEnabled || document.webkitFullscreenEnabled); // на iPhone полного экрана для страниц нет: пустую кнопку не показываем
export const isFull = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
let fsT = -1e9; export const fsBusy = () => performance.now() - fsT < 2500; // только что просили полный экран
export function full(v = opt.fs) { if (APP) return; const d = document, r = d.documentElement; try { const f = v ? (isFull() ? null : r.requestFullscreen || r.webkitRequestFullscreen) : (isFull() ? d.exitFullscreen || d.webkitExitFullscreen : null); if (f) fsT = performance.now(); const p = f && f.call(v ? r : d, v ? { navigationUI: 'hide' } : undefined); if (p && p.then) p.then(() => { if (v && input.touch && screen.orientation && screen.orientation.lock) return screen.orientation.lock('landscape'); }).catch(() => { }); } catch { } }
export function edgeLook(dt) { if (!input.free || !input.locked || input.touch) return; const e = (v, z) => v < z ? -(1 - v / z) : v > 1 - z ? 1 - (1 - v) / z : 0; mouse.dx += e(clamp(input.mx), .14) * 1050 * dt; mouse.dy += e(clamp(input.my), .10) * 420 * dt; }
export const flushKeys = () => { onceK.clear(); mouse.dx = mouse.dy = 0; };

// ---------- графика
const FS = `varying vec2 vUv; void main(){ vUv = position.xy*.5+.5; gl_Position = vec4(position.xy,0.,1.); }`;
const tri = new THREE.BufferGeometry(); tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); tri.boundingSphere = new THREE.Sphere(V3(), 9);
const ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qs = new THREE.Scene(), quad = new THREE.Mesh(tri); quad.frustumCulled = false; qs.add(quad);
export const pass = (frag, uniforms, extra = {}) => new THREE.ShaderMaterial({ vertexShader: FS, fragmentShader: frag, uniforms, depthTest: false, depthWrite: false, ...extra });
export const G = { exposure: 1, fx: { fade: 1, fadeCol: new THREE.Color(0, 0, 0), vhs: 0, fear: 0, hurt: 0, blur: 0, sat: 1, white: 0, gore: 0 }, alt: null, scale: 1, ms: 16, calls: 0 };
const DOWN = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float first;
vec3 s(vec2 o){ return texture2D(t, vUv+o*px).rgb; }
void main(){ vec3 a=s(vec2(-1,-1)),b=s(vec2(1,-1)),c=s(vec2(-1,1)),d=s(vec2(1,1)),e=s(vec2(0.)); vec3 g=s(vec2(-2,-2)),h=s(vec2(0,-2)),i=s(vec2(2,-2)),j=s(vec2(-2,0)),k=s(vec2(2,0)),l=s(vec2(-2,2)),m=s(vec2(0,2)),n=s(vec2(2,2));
 vec3 r=(a+b+c+d)*.125+e*.125+(g+i+l+n)*.03125+(h+j+k+m)*.0625; if(first>.5){ float q=max(r.r,max(r.g,r.b)); r*= smoothstep(.55,2.2,q); r=min(r,vec3(14.)); if(!(q>=0.)) r=vec3(0.); } gl_FragColor=vec4(r,1.); }`;
const UP = `varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float k;
void main(){ vec3 r=texture2D(t,vUv).rgb*4.; r+=(texture2D(t,vUv+px*vec2(-1,0)).rgb+texture2D(t,vUv+px*vec2(1,0)).rgb+texture2D(t,vUv+px*vec2(0,1)).rgb+texture2D(t,vUv+px*vec2(0,-1)).rgb)*2.; r+=texture2D(t,vUv+px*vec2(-1,-1)).rgb+texture2D(t,vUv+px*vec2(1,-1)).rgb+texture2D(t,vUv+px*vec2(-1,1)).rgb+texture2D(t,vUv+px*vec2(1,1)).rgb; gl_FragColor=vec4(r/16.*k,1.); }`;
const FINAL = `varying vec2 vUv; uniform sampler2D t, tb; uniform vec2 res; uniform float time, expo, bright, fade, vhs, fear, hurt, blur, sat, white, gore; uniform vec3 fadeCol; uniform sampler2D tg; uniform vec2 gpx;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec3 aces(vec3 v){ v=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*v; vec3 a=v*(v+.0245786)-.000090537, b=v*(.983729*v+.4329510)+.238081; v=a/b; return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.); }
void main(){ vec2 uv=vUv; vec2 c=uv-.5; float r2=dot(c,c); float gm=0., ga=0.; vec2 gd=vec2(0.);
 if(gore>0.){ ga=texture2D(tg,uv).r; gd=vec2(texture2D(tg,uv+vec2(gpx.x,0.)).r-texture2D(tg,uv-vec2(gpx.x,0.)).r, texture2D(tg,uv+vec2(0.,gpx.y)).r-texture2D(tg,uv-vec2(0.,gpx.y)).r); gm=smoothstep(.34,.42,ga)*gore; uv-=gd*.085*gm; }
 if(fear>0.) uv+=c*r2*.10*fear*sin(time*5.)*.5;
 if(vhs>0.){ float l=floor(uv.y*240.); uv.x+=(h(vec2(l,floor(time*24.)))-.5)*.004*vhs; float w=smoothstep(.0,.05,abs(uv.y-fract(time*.13))); uv.x+=(1.-w)*.02*vhs*(h(vec2(l,time))-.3); }
 float ca=(.0012+.010*fear+.012*hurt+.004*vhs)*r2*3.; vec3 col; 
 col.r=texture2D(t,uv+c*ca).r; col.g=texture2D(t,uv).g; col.b=texture2D(t,uv-c*ca).b;
 if(blur>0.){ vec3 q=vec3(0.); for(int i=0;i<10;i++){ float a=float(i)*.6283; q+=texture2D(t,uv+vec2(cos(a),sin(a)*res.x/res.y)*.006*blur*(1.+mod(float(i),2.))).rgb; } col=mix(col,q*.1,clamp(blur,0.,1.)); }
 col+=texture2D(tb,uv).rgb*(.085+.05*vhs);
 col*=expo*(1.-r2*(.95+1.1*fear)); 
 float l=dot(col,vec3(.2126,.7152,.0722)); col=mix(vec3(l),col,sat*(1.-.35*fear)); col=mix(col,vec3(l*1.5,l*.10,l*.06)+vec3(.05,0.,0.),hurt*(.35+r2*1.6));
 col=aces(col); col=pow(col,vec3(1./2.2)); col=mix(col,col*col*(3.-2.*col),.18); col=pow(col,vec3(1./bright)); 
 if(gm>0.){ float q=dot(col,vec3(.3,.5,.2)), k=smoothstep(.36,.95,ga); vec3 n=normalize(vec3(-gd*vec2(1.,1.)*3.4+vec2(sin(vUv.x*61.+vUv.y*23.),sin(vUv.y*47.-vUv.x*31.))*.05*k,.55)); vec3 tn=vec3(.30+.95*q,.012+.10*q,.010+.07*q), tk=vec3(.155+.30*q,.004,.004); vec3 b=mix(tn,tk,k); float s1=pow(max(dot(n,normalize(vec3(-.42,.62,.66))),0.),34.), s2=pow(max(dot(n,normalize(vec3(.55,-.30,.78))),0.),20.); b*=.62+.38*smoothstep(.36,.60,ga); b+=vec3(1.,.80,.76)*(s1*.55+s2*.10)*(.30+.9*clamp(q*1.6+.12,0.,1.)); col=mix(col,b,gm); }
 float g=h(uv*res+fract(time)*61.)-.5; col+=g*(.030+.09*vhs)*(1.-.5*l);
 if(vhs>0.) col*=1.-.10*vhs*step(.5,fract(uv.y*240.*.5));
 col=mix(col,vec3(1.),white); col=mix(fadeCol,col,fade); gl_FragColor=vec4(col,1.); }`;
export function initGfx(cv) {
  const R = G.R = new THREE.WebGLRenderer({ canvas: cv, antialias: false, powerPreference: 'high-performance', stencil: false, depth: true });
  R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.info.autoReset = false; R.setClearColor(0, 1);
  G.maxAniso = Math.min(LIGHT ? 2 : 8, R.capabilities.getMaxAnisotropy()); if (PHONE) G.scale = .85;
  const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, ...o });
  G.rt = rt(4, 4, { depthBuffer: true, samples: 4 }); G.mips = [0, 1, 2, 3, 4, 5].map(() => rt(4, 4));
  G.down = pass(DOWN, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } }); G.up = pass(UP, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 1 } }, { blending: THREE.AdditiveBlending, transparent: true });
  G.final = pass(FINAL, { t: { value: null }, tb: { value: null }, res: { value: new THREE.Vector2() }, time: { value: 0 }, expo: { value: 1 }, bright: { value: 1 }, fade: { value: 1 }, vhs: { value: 0 }, fear: { value: 0 }, hurt: { value: 0 }, blur: { value: 0 }, sat: { value: 1 }, white: { value: 0 }, gore: { value: 0 }, tg: { value: null }, gpx: { value: new THREE.Vector2(1 / 360, 1 / 225) }, fadeCol: { value: G.fx.fadeCol } });
  addEventListener('resize', resize); resize();
}
export const QUAL = [{ px: .9e6, aa: 0, sh: 512 }, { px: 1.6e6, aa: 2, sh: 1024 }, { px: 2.6e6, aa: 4, sh: 1024 }, { px: 4.2e6, aa: 4, sh: 2048 }];
export function resize() {
  const w = Math.max(2, innerWidth), h = Math.max(2, innerHeight), q = QUAL[opt.quality] || QUAL[2]; const dpr = Math.min(devicePixelRatio || 1, LIGHT > 1 ? 1.5 : 2), k = Math.min(1, Math.sqrt(q.px / (w * h * dpr * dpr))) * G.scale;
  G.R.setPixelRatio(1); G.R.setSize(Math.round(w * dpr), Math.round(h * dpr), false); const W = Math.max(2, Math.round(w * dpr * k)), H = Math.max(2, Math.round(h * dpr * k)); G.W = W; G.H = H;
  if (G.rt.samples !== q.aa) { G.rt.dispose(); G.rt.samples = q.aa; } G.rt.setSize(W, H); let a = W >> 1, b = H >> 1; for (const m of G.mips) { m.setSize(Math.max(2, a), Math.max(2, b)); a >>= 1; b >>= 1; }
  if (G.cam) { G.cam.aspect = w / h; G.cam.updateProjectionMatrix(); } if (G.onResize) G.onResize();
}
export function blit(m, target) { quad.material = m; G.R.setRenderTarget(target); G.R.render(qs, ortho); }
export function renderFrame(scene, cam, time) {
  if (G.alt) { scene = G.alt.scene; const c = G.alt.cam; if (c.aspect !== cam.aspect) { c.aspect = cam.aspect; c.updateProjectionMatrix(); } cam = c; } // другая сцена вместо мира: глотка, нутро
  const R = G.R, f = G.fx, u = G.final.uniforms; R.info.reset(); R.setRenderTarget(G.rt); R.clear(); R.render(scene, cam); if (G.over) { R.autoClear = false; R.clearDepth(); R.render(G.over.scene, G.over.cam); R.autoClear = true; } G.calls = R.info.render.calls; G.tris = R.info.render.triangles;
  let src = G.rt; const ac = R.autoClear; R.autoClear = false; if (!G.low) G.mips.forEach((m, i) => { const d = G.down.uniforms; d.t.value = src.texture; d.px.value.set(1 / src.width, 1 / src.height); d.first.value = i ? 0 : 1; blit(G.down, m); src = m; });
  if (!G.low) for (let i = G.mips.length - 2; i >= 0; i--) { const s = G.mips[i + 1], d = G.up.uniforms; d.t.value = s.texture; d.px.value.set(1 / s.width, 1 / s.height); d.k.value = 1.0; blit(G.up, G.mips[i]); } R.autoClear = ac;
  u.t.value = G.rt.texture; u.tb.value = G.mips[0].texture; u.res.value.set(G.W, G.H); u.time.value = time % 1000; u.expo.value = G.alt ? G.alt.expo : G.exposure; u.bright.value = opt.bright; for (const k of ['fade', 'vhs', 'fear', 'hurt', 'blur', 'sat', 'white', 'gore']) u[k].value = f[k]; blit(G.final, null);
}
// подстройка разрешения под скорость видеокарты
let slow = 0, fast = 0; export function adapt(ms) { G.ms = lerp(G.ms, ms, .05); if (document.hidden) return; if (G.ms > 24) { slow++; fast = 0; } else if (G.ms < 17.5) { fast++; slow = 0; } else slow = fast = 0; if (slow > 90 && G.scale > .55) { G.scale = Math.max(.55, G.scale - .12); slow = 0; resize(); } else if (slow > 150 && G.ms > 34 && !G.low) { G.low = 1; slow = 0; } /* совсем тяжело: G.low убирает тень фонаря и сияние */ if (fast > 900 && G.scale < 1) { G.scale = Math.min(1, G.scale + .08); fast = 0; resize(); } }

// ---------- загрузка
export const load = { done: 0, total: 0, on: null, tick(n = 1) { load.done += n; if (load.on) load.on(load.done, load.total); } };
// связь на телефоне рвётся, поэтому каждый файл пробуем взять до пяти раз
const HANG = 25000; // молчит дольше — спрашиваем заново
export async function grab(u, as) { for (let i = 0; ; i++) { const c = new AbortController(), w = setTimeout(() => c.abort(), HANG); try { const r = await fetch(u, { signal: c.signal }); clearTimeout(w); if (!r.ok) { const e = new Error(u + ' ' + r.status); e.no = r.status === 404; throw e; } return await r[as](); } catch (e) { clearTimeout(w); if (e.no || i > 3) throw e; await new Promise(r => setTimeout(r, 400 * 2 ** i)); } } }
const IL = new THREE.ImageLoader(), texCache = {}, pull = (t, u, ok, bad, i = 0, st = {}) => { let gone = false; const again = ms => { if (gone || st.ok) return; gone = true; clearTimeout(w); if (i < 4) setTimeout(() => pull(t, u, ok, bad, i + 1, st), ms); else bad(); }, w = setTimeout(again, HANG, 0); IL.load(i ? u + '?r=' + i : u, im => { clearTimeout(w); if (st.ok) return; st.ok = 1; t.image = im; t.needsUpdate = true; ok(); }, undefined, () => again(400 * 2 ** i)); };
// телефону хватает картинок вдвое меньше: памяти уходит вчетверо меньше
async function shrink(t) { const i = t.image, lim = LIGHT > 1 ? 1000 : 1500; if (!i || Math.max(i.width, i.height) < lim) return; const w = i.width >> 1, h = i.height >> 1; try { const b = await createImageBitmap(i, { resizeWidth: w, resizeHeight: h, resizeQuality: 'medium', premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: t.flipY ? 'flipY' : 'from-image' }); if (b.width === w) { t.dispose(); t.image = b; t.flipY = false; t.needsUpdate = true; } } catch (e) { console.warn('картинка осталась большой', e); } }
export function tex(name, o = {}) {
  const k = name + JSON.stringify(o); if (texCache[k]) return texCache[k]; load.total++;
  const t = new THREE.Texture(); pull(t, `assets/${o.dir || 'tex'}/${name}.webp`, () => { if (LIGHT && !o.dir) shrink(t).then(() => load.tick()); else load.tick(); }, () => { console.error('нет текстуры', name); load.tick(); }); t.colorSpace = o.lin ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.wrapS = t.wrapT = o.clamp ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.anisotropy = o.aniso || G.maxAniso; if (o.nomip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } if (o.noflip) t.flipY = false; return texCache[k] = t;
}
// дождаться текстур и заранее отправить их в видеопамять, чтобы никто не выходил чёрным силуэтом
export async function warmTex(ms = 20000) { const nap = q => new Promise(r => setTimeout(r, q)), t0 = performance.now(); while (load.done < load.total && performance.now() - t0 < ms) await nap(16); let t = performance.now(); for (const k in texCache) { const q = texCache[k]; if (q.userData.up || !q.image || !q.image.width) continue; q.userData.up = 1; G.R.initTexture(q); if (performance.now() - t > 9) { await nap(0); t = performance.now(); } } }
export function freeTex(name) { for (const k in texCache) if (k === name || k.startsWith(name + '{')) { texCache[k].dispose(); delete texCache[k]; } }
export const getJSON = u => grab(u, 'json');
const PACKED = !!document.querySelector('meta[name="packed"]'); // в версии для ссылки .bin и .glb лежат текстом (base64 в .json), её собирает tools/pack.py
const unzip = async b => { const a = new Uint8Array(b, 0, 2); return a[0] === 31 && a[1] === 139 ? new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer() : b; }; // собранная версия хранит .bin и .glb сжатыми
export async function getBin(u) {
  if (!PACKED) return unzip(await grab(u, 'arrayBuffer'));
  const L = await getJSON(u + '.json'), parts = []; let t = performance.now(), k = 0; for (const q of L) { const s = atob(q), a = new Uint8Array(s.length); for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); parts.push(a); k += a.length; if (performance.now() - t > 9) { await new Promise(r => setTimeout(r)); t = performance.now(); } } const b = new Uint8Array(k); k = 0; for (const a of parts) { b.set(a, k); k += a.length; } return unzip(b.buffer); // с передышками, чтобы игра не замирала
}
