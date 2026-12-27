// Плёнки: телевизоры показывают то, что снимает второй «оператор» прямо в игровом мире
import { THREE, V3, B3, G, tex, pass, blit, clamp, lerp, ease, noise1 } from './core.js';
import { W, ZN, Actor } from './world.js';
import { F, D } from './props.js';
import { Shur } from './shur.js';
import { Hvat } from './hvat.js';
import { P } from './player.js';
import { Ladov } from './ladov.js';
const FW = 440, FH = 330;
const GAIN = {v_intro:[3.93,3.3,4.37,5.82,6,3.22,3.48,3.92],v_ad:[1.79,1.38,1.7,1.36,1.79,3.29,1,1,2.1],v_guard1:[1.76,1,1,1,1,1.04],v_ladov:[2.68,5.98,3.67,3.69,1.58,2.17],v_vera2:[5.83,1.27,1.99,5.98,5.98],v_guard2:[1.87,1.89,2.35,1,3.34],v_blog:[2.87,1.14,2.07,1.01,1.32,1],v_mech:[5.66,5.41,6,3.37,1],v_vera:[5.83,3.79,1.56,3.0,4.39,2.1,1.21,6,2.92,2.44,4.27,1.79,1,1,1.59,2.22,1]}; // выдержка по планам: камера сама тянет тёмные кадры
export class Sonya { // кукла Сони: пакет на голове (игра) или заячья маска
  constructor(film) { const a = this.a = new Actor({ min: .004, off: V3(0, .8, 0) }), S = W.models.sonya.scene, grab = n => { const m = S.getObjectByName(n).clone(true), g = new THREE.Group(); g.position.copy(m.position); m.position.set(0, 0, 0); g.add(m); return g; }; this.film = film; this.obj = a.obj; this.root = new THREE.Group(); this.obj.add(this.root); this.body = grab('sonya_body'); this.aL = grab('sonya_armL'); this.aR = grab('sonya_armR'); this.bag = grab('sonya_bag'); this.head = grab('sonya_head'); this.bun = grab('bunny'); this.bun.position.set(0, .60, .24); this.bun.scale.setScalar(.95); this.root.add(this.body, this.aL, this.aR, this.bag, this.head, this.bun); a.dress(this.root); W.scene.add(this.obj); this.obj.visible = false; this.wear('bag'); this.bun.visible = false; this.yaw = 0; this.hy = 0; this.hp = 0; this.hr = 0; this.arm = 0; this.wave = 0; this.t = 0; }
  wear(w) { this.bag.visible = w === 'bag'; this.head.visible = w === 'mask'; }
  place(p, yaw) { this.obj.position.copy(p); this.obj.rotation.y = this.yaw = yaw; this.a.first = true; }
  update(dt) { this.t += dt; const t = this.t, b = Math.sin(t * 1.9) * .006; this.root.scale.set(1, 1 + b * .5, 1); for (const h of [this.bag, this.head]) h.rotation.set(this.hp, this.hy, this.hr + Math.sin(t * .7) * .015); const w = this.wave; this.aL.rotation.set(-this.arm * 1.25, 0, w * (2.45 + Math.sin(t * 9) * .28) + .03); this.aR.rotation.set(-this.arm * 1.25, 0, -.03); this.a.update(dt); }
}
export class Film {
  constructor() {
    const o = { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }; this.rt = new THREE.WebGLRenderTarget(FW, FH, o); this.out = new THREE.WebGLRenderTarget(FW, FH, { depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.cam = new THREE.PerspectiveCamera(60, FW / FH, .06, 90); this.cam.rotation.order = 'YXZ';
    const c = this.cv = document.createElement('canvas'); c.width = 640; c.height = 480; this.x = c.getContext('2d'); this.ov = new THREE.CanvasTexture(c); this.ov.colorSpace = THREE.NoColorSpace; this.ov.generateMipmaps = false; this.ov.minFilter = THREE.LinearFilter;
    this.m = pass(`varying vec2 vUv; uniform sampler2D t, ov; uniform float k, mono, sat, blk; uniform vec3 tint; void main(){ vec3 c=max(texture2D(t,vUv).rgb,0.)*k; vec2 q=vUv-.5; c*=1.-dot(q,q)*.9; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); c=pow(clamp(c,0.,1.),vec3(1./2.1)); float l=dot(c,vec3(.3,.59,.11)); c=mix(vec3(l),c,sat); c=mix(c,l*vec3(.80,1.04,.86),mono)*tint; c=mix(c,vec3(.02),blk); vec4 o=texture2D(ov,vUv); c=mix(c,o.rgb,o.a); gl_FragColor=vec4(c,1.); }`, { t: { value: this.rt.texture }, ov: { value: this.ov }, k: { value: 4 }, mono: { value: 0 }, sat: { value: 1 }, blk: { value: 0 }, tint: { value: V3(1, 1, 1) } }); this.on = false; this.acc = 0; this.act = {};
  }
  init(mk) { this.sh = new Shur(true); this.so = new Sonya(true); this.so.wear('mask'); this.hv = new Hvat(mk, true); this.crew = [this.sh.obj, this.so.obj, this.hv.obj]; for (const o of this.crew) o.visible = false; const C = W.models.crowd.scene; this.ppl = ['p0_man', 'p1_woman', 'p2_worker', 'p3_young', 'p4_man', 'p5_woman', 'p6_child', 'p7_guard'].map((n, i) => { const a = new Actor({ off: V3(0, 1, 0) }), m = C.getObjectByName(n).clone(true); m.position.set(0, 0, 0); a.dress(m); a.obj.add(m); a.obj.visible = false; W.scene.add(a.obj); this.crew.push(a.obj); return a; }); const l = this.la = new Actor(); this.ld = new Ladov(l, true); l.obj.visible = false; W.scene.add(l.obj); this.crew.push(l.obj); }
  play(id, clock) { this.id = id; this.def = FILMS[id]; this.clock = clock; this.on = !!this.def; this.si = -1; this.ft = 0; this.acc = 9; this.cap(null); this.dead = false; return this.out.texture; }
  stop() { this.on = false; for (const o of this.crew) o.visible = o.userData.v = false; this.sh.mode('off'); this.hv.st = 'off'; }
  cap(f) { const x = this.x; x.clearRect(0, 0, 640, 480); if (f) { x.save(); f(x); x.restore(); } this.ov.needsUpdate = true; }
  put(i, x, y, yaw, z = 0) { const a = this.ppl[i]; a.obj.position.copy(B3(x, y, z)); a.obj.rotation.y = yaw * Math.PI / 180; a.obj.visible = true; a.first = true; }
  update(dt) { // перед основным кадром
    if (!this.on) return false; this.unhide(); const r = this.frame(dt); this.hide(); return r;
  }
  frame(dt) {
    this.ft = this.clock ? this.clock() : this.ft + dt; this.acc += dt; if (this.acc < 1 / 16) return false; const sd = Math.min(.12, this.acc); this.acc = 0; const L = this.def; let i = 0; while (i < L.length - 1 && this.ft >= L[i + 1].t) i++; const s = L[i], lt = this.ft - s.t, end = i < L.length - 1 ? L[i + 1].t : s.t + (s.d || 6);
    if (i !== this.si) { this.si = i; for (const o of this.crew) o.visible = false; this.sh.mode('off'); this.sh.fold = 0; this.sh.v = 0; this.sh.obj.scale.set(1, 1, 1); this.hv.st = 'off'; this.cap(null); this.lastCap = null; s.on && s.on(this); this.capT = s.cap; if (s.cap) this.cap(s.cap); } const k = clamp(lt / (end - s.t)); s.go && s.go(this, sd, lt, k); if (s.tcap) { const v = s.tcap(this, lt); if (v !== this.lastCap) { this.lastCap = v; this.cap(x => cctvText(x, v)); } }
    const p = s.p, q = s.q, e = s.lin ? k : ease(k), c = this.cam, P1 = s.p2 || p, Q1 = s.q2 || q, hh = s.hand ?? .5; c.position.copy(B3(lerp(p[0], P1[0], e), lerp(p[1], P1[1], e), lerp(p[2], P1[2], e))); c.lookAt(B3(lerp(q[0], Q1[0], e), lerp(q[1], Q1[1], e), lerp(q[2], Q1[2], e))); const t = this.ft; c.rotation.x += noise1(t * 1.3) * .018 * hh + noise1(t * 7) * .004 * hh; c.rotation.y += noise1(t * 1.1 + 7) * .020 * hh; c.rotation.z += (s.roll || 0) + noise1(t * .9 + 3) * .02 * hh; c.fov = lerp(s.fov || 55, s.fov2 || s.fov || 55, e); c.updateProjectionMatrix(); c.updateMatrixWorld(); const u = this.m.uniforms; u.k.value = (s.k || 4) * (GAIN[this.id]?.[i] ?? 1); u.mono.value = s.mono || 0; u.sat.value = s.sat ?? .9; u.blk.value = s.black || 0; u.tint.value.set(...(s.tint || [1, 1, 1])); if (s.black !== 1) this.shoot(s); blit(this.m, this.out); return true;
  }
  shoot(s) {
    const S = W.scene, R = G.R, vis = [], li = [], zs = []; for (const o of S.children) { if (o.isLight) { li.push([o, o.intensity]); o.intensity = 0; continue; } if (o.isSpotLight) continue; vis.push([o, o.visible]); if (this.crew.includes(o)) continue; o.visible = !!(s.show && s.show.some(n => D.act[n] && D.act[n].obj === o)); }
    for (const n of s.z) { const z = W.z[n], v = { z, mix: z.mix, k: z.k, kT: z.kT, fl: z.fl, tint: z.tint.clone(), gk: z.gk, aK: z.aK, row: z.u.uRow.value, rk: z.u.uRowK.value }; zs.push(v); z.group.visible = true; z.fl = null; z.k = z.kT = s.zk ?? 1; z.aK = 1; z.gk = s.gk || {}; z.tint.set(1, 1, 1); z.u.uRow.value = 1e3; z.u.uRowK.value = 1; z.setMix(z.AB ? (s.mix ?? 1) : 1); z.update(0, this.ft); }
    for (const a of [this.sh.a, this.so.a, this.la, ...this.ppl]) if (a.obj.visible) { a.first = true; a.update(1, a === this.la ? a.at : undefined); } if (this.hv.obj.visible) { this.hv.a.first = true; this.hv.a.update(1, this.hv.p3()); }
    const f = P.flash; let fs = null; if (s.light) { fs = [f.position.clone(), f.target.position.clone(), f.color.clone(), f.shadow.intensity]; f.shadow.intensity = 0; f.position.copy(this.cam.position).add(V3(.1, -.05, 0)); f.target.position.copy(this.cam.position).add(V3(0, 0, -5).applyQuaternion(this.cam.quaternion)); f.target.updateMatrixWorld(); f.intensity = s.light; }
    R.shadowMap.autoUpdate = false; R.setRenderTarget(this.rt); R.clear(); R.render(S, this.cam); R.shadowMap.autoUpdate = true; if (fs) { f.position.copy(fs[0]); f.target.position.copy(fs[1]); f.target.updateMatrixWorld(); f.shadow.intensity = fs[3]; }
    for (const v of zs) { const z = v.z; Object.assign(z, { k: v.k, kT: v.kT, fl: v.fl, gk: v.gk, aK: v.aK }); z.tint.copy(v.tint); z.u.uRow.value = v.row; z.u.uRowK.value = v.rk; z.setMix(v.mix); z.update(0, G.time || 0); } for (const [o, v] of vis) o.visible = v; for (const [o, v] of li) o.intensity = v;
  }
  hide() { for (const o of this.crew) { o.userData.v = o.visible; o.visible = false; } } unhide() { for (const o of this.crew) o.visible = !!o.userData.v; }
}
// ---------- подписи на экране
const big = (x, t, y, s, col = '#fff', o = {}) => { x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = F.sans(s, 850); x.lineJoin = 'round'; let q = s; while (x.measureText(t).width > 600 && q > 12) { q -= 2; x.font = F.sans(q, 850); } if (o.box) { const w = x.measureText(t).width + 40; x.fillStyle = o.box; x.fillRect(320 - w / 2, y - q * .68, w, q * 1.36); } else { x.strokeStyle = o.st || '#7a1210'; x.lineWidth = q * .16; x.strokeText(t, 320, y); } x.fillStyle = col; x.fillText(t, 320, y); };
const cctvText = (x, v) => { x.fillStyle = '#e8ffe8'; x.font = F.mono(24); x.textBaseline = 'top'; x.shadowColor = '#000'; x.shadowBlur = 6; const [a, b] = v.split('|'); x.fillText(a, 26, 24); x.textAlign = 'right'; x.fillText(b || '', 614, 24); x.textAlign = 'left'; x.beginPath(); if (Math.floor(performance.now() / 600) % 2) { x.arc(38, 446, 8, 0, 7); x.fill(); } x.fillText('REC', 54, 434); };
const vhs = (a, b) => x => { x.fillStyle = '#fff'; x.font = F.mono(28); x.shadowColor = '#000'; x.shadowBlur = 5; x.textBaseline = 'top'; x.fillText(a, 30, 26); if (b) { x.textBaseline = 'bottom'; x.fillText(b, 30, 454); } };
const pad = n => String(n).padStart(2, '0'), tc = (h, m, s0) => (f, t) => { const s = Math.floor(s0 + t); return `КАМ ${f.camN || 2}  30.12.99|${pad(h)}:${pad(m)}:${pad(s % 60)}`; };
const ST3 = ['stand0', 'stand1', 'stand2'], S1 = [2.1, 35.2];
const shAt = (f, x, y, yaw, m = 'act', z = 0) => { const s = f.sh; s.mode(m); s.place(B3(x, y, z), yaw * Math.PI / 180); s.fold = 0; s.v = 0; s.arms('hang'); s.mouthT = s.mouth = 0; s.tlT = s.tl = 0; s.leanT = 0; s.w = { hang: 1 }; s.obj.visible = true; };
const soAt = (f, x, y, yaw) => { const s = f.so; s.obj.visible = true; s.place(B3(x, y, 0), yaw * Math.PI / 180); s.hy = s.hp = s.hr = s.arm = s.wave = 0; s.bun.visible = false; };
const eyeCam = f => { f.sh.gaze.copy(f.cam.position); };
const K9 = { z: ['kids'], k: 5.2, tint: [1.06, 1, .92], sat: .95 };
export const FILMS = {
  v_intro: [
    { t: 0, ...K9, p: [.55, 29.85, .80], q: [.35, 31, 1.05], q2: [.35, 31, 1.0], fov: 50, hand: 3.2, cap: vhs('PLAY ►', '31.12.1999  23:41'), on: f => { soAt(f, .35, 31, 0); f.so.arm = .9; }, go: (f, dt, t) => { f.so.hr = Math.sin(t * 2.2) * .16; f.so.hp = .12; f.so.update(dt); } },
    { t: 2.7, ...K9, p: [.8, 28.3, 1.15], p2: [.5, 28.6, 1.1], q: [.35, 31, .78], fov: 52, hand: 1, cap: vhs('PLAY ►', '31.12.1999  23:41'), on: f => soAt(f, .35, 31, 8), go: (f, dt, t) => { f.so.wave = clamp(Math.min(t * 3, (3.4 - t) * 2)); f.so.hr = Math.sin(t * 1.6) * .1; f.so.update(dt); } },
    { t: 7.5, ...K9, p: [-9.0, 32.7, 1.4], p2: [-9.3, 33, 1.36], q: [-9.97, 33, 1.35], fov: 50, hand: 1.2, cap: vhs('PLAY ►', '31.12.1999  23:43') },
    { t: 10.4, ...K9, p: [-8.3, 29.5, 2.2], p2: [-8.9, 29.9, 2.7], q: [-9.95, 30, 2.9], fov: 42, hand: 1, cap: vhs('PLAY ►') },
    { t: 12.4, ...K9, k: 4.4, p: [3.6, 32.2, 1.3], p2: [3.2, 32.9, 1.2], q: [2.1, 36, .9], fov: 56, hand: .8, cap: vhs('PLAY ►', '31.12.1999  23:52'), on: f => soAt(f, 2.1, 35.5, 180), go: (f, dt, t) => { f.so.hr = Math.sin(t * 1.1) * .22; f.so.hp = .18 + Math.sin(t * .9) * .1; f.so.update(dt); } },
    { t: 15.3, ...K9, k: 3.8, p: [1.2, 32.4, 1.2], q: [-3, 30, 1], q2: [.1, 21.8, 1.25], fov: 56, fov2: 30, hand: 1.6, lin: 0, cap: vhs('PLAY ►', '31.12.1999  23:54'), on: f => { shAt(f, .1, 22.0, 180, 'act'); f.sh.arms('wave'); f.sh.w = { wave: 1 }; }, go: (f, dt) => { eyeCam(f); f.sh.update(dt); } },
    { t: 17.65, ...K9, p: [.75, 29.2, 1.02], p2: [.7, 29.4, 1.02], q: [.35, 31, 1.04], fov: 52, hand: 1, cap: vhs('PLAY ►', '31.12.1999  23:55'), on: f => { soAt(f, .35, 30.8, 6); shAt(f, -.35, 34.4, 0, 'act'); }, go: (f, dt, t) => { f.so.hp = .1; f.so.hr = Math.sin(t) * .07; f.so.update(dt); eyeCam(f); const y = lerp(35.2, 32.2, clamp((t - .4) / 3.2)); f.sh.v = 1.0; f.sh.pos.copy(B3(-.45, y, 0)); f.sh.update(dt); } },
    { t: 21.8, ...K9, k: 4.4, p: [.72, 29.45, 1.02], q: [.3, 31, 1.25], q2: [.2, 31, 1.5], fov: 52, hand: 1.6, cap: vhs('PLAY ►', '31.12.1999  23:55'), on: f => { soAt(f, .35, 30.8, 6); shAt(f, -.1, 31.75, 0, 'act'); f.sh.arms('reach'); }, go: (f, dt, t) => { f.so.hy = clamp(t * 1.5) * 1.1; f.so.hp = -.35 * clamp(t * 1.5); f.so.update(dt); f.sh.gaze.copy(f.cam.position); f.sh.leanT = .28; f.sh.mouthT = t > .8 ? .5 : 0; f.sh.update(dt); } },
  ],
  v_ad: [
    { t: 0, z: ['street'], k: 3.2, sat: 1.15, p: [6, -45, 2], p2: [4, -42, 2.2], q: [0, -28, 6], fov: 62, cap: x => { big(x, 'УСТАЛИ?', 190, 84); big(x, 'ЗАМЁРЗЛИ?', 290, 84); } },
    { t: 1.7, z: ['street'], k: 3.2, sat: 1.15, p: [0, -40, 1.9], p2: [0, -32, 1.9], q: [0, -28, 3.4], fov: 60, cap: x => big(x, 'ЗАХОДИТЕ!', 380, 92, '#ffe14a') },
    { t: 3.2, z: ['atrium', 'siluet'], k: 5.2, sat: 1.3, tint: [1.08, 1, .94], p: [6, -14, 2.2], p2: [1.5, -9, 5.5], q: [-5, 8, 4], q2: [-4, 8, 5.5], fov: 68, hand: .1, cap: x => big(x, '200 МАГАЗИНОВ', 400, 66, '#fff', { box: '#c22a1c' }) },
    { t: 5.7, z: ['market'], k: 5, sat: 1.35, tint: [1.08, 1, .94], p: [-24, 1.2, 1.7], p2: [-33, 1.2, 1.7], q: [-40, 1.2, 1.4], q2: [-45, 0, 1.4], fov: 62, hand: .1, cap: x => big(x, 'И НИ ОДНОГО ОКНА', 400, 60, '#fff', { box: '#c22a1c' }) },
    { t: 7.9, z: ['atrium'], k: 5.2, sat: 1.3, tint: [1.08, 1, .94], p: [2.6, 4, 7.5], p2: [1.2, 8, 9.2], q: [0, 15, 10.6], fov: 50, hand: .1, show: ['clock'], cap: x => big(x, 'КОТОРЫЙ ЧАС? ДА КАКАЯ РАЗНИЦА!', 410, 44, '#ffe14a') },
    { t: 10.9, z: ['kids'], k: 5.2, sat: 1.25, p: [-1, 22.4, 1.7], p2: [0, 24.5, 1.6], q: [3, 32, .8], fov: 66, hand: .1, cap: x => { big(x, 'ПОТЕРЯЛИ', 190, 84); big(x, 'РЕБЁНКА?', 285, 84); } },
    { t: 12.4, z: ['atrium'], k: 5.4, sat: 1.3, tint: [1.08, 1, .94], p: [1.2, 1.2, 1.5], p2: [.9, 2.2, 1.5], q: [-.4, 7, 1.35], fov: 56, hand: .1, cap: x => { big(x, 'НАЙДЁТ! УПАКУЕТ!', 372, 54, '#ffe14a'); big(x, 'ДОСТАВИТ!', 436, 54, '#ffe14a'); }, on: f => { shAt(f, -.4, 7, 0); f.sh.arms('wave'); f.sh.w = { wave: 1 }; }, go: (f, dt, t) => { const s = f.sh; s.yaw = Math.sin(t * 5.2) * .35; s.crT = .12 + .12 * Math.sin(t * 10.4); eyeCam(f); s.googly = .7; s.update(dt); } },
    { t: 16.0, z: ['atrium'], k: 5.4, sat: 1.3, tint: [1.08, 1, .94], p: [-.3, 5.35, 1.75], p2: [-.35, 5.6, 1.78], q: [-.4, 7, 1.72], fov: 58, hand: .1, on: f => shAt(f, -.4, 7, 0), go: (f, dt, t) => { f.sh.mouthT = Math.abs(Math.sin(t * 13)) * .55 * (t < 1 ? 1 : 0); eyeCam(f); f.sh.update(dt); } },
    { t: 17.0, d: 5, z: ['atrium', 'siluet'], k: 4.6, sat: 1.25, tint: [1.08, 1, .94], p: [5, -9, 3], p2: [4, -8, 3.4], q: [-4, 8, 5], fov: 66, hand: .1, cap: x => { x.fillStyle = '#c22a1cd8'; x.fillRect(0, 120, 640, 210); x.fillStyle = '#fff'; x.textAlign = 'center'; x.font = F.sans(128, 900); x.fillText('ЭДЕМ', 320, 245); x.font = F.sans(30, 600); x.fillText('Отсюда не хочется уходить', 320, 300); } },
  ],
  v_guard1: [
    { t: 0, z: ['sec'], mono: 1, k: 5, p: [16.6, -13.6, 2.75], q: [22, -9, .8], fov: 74, hand: 0, tcap: (f, t) => (f.camN = 1, tc(23, 58, 4)(f, t)) },
    { t: 9.2, z: ['atrium'], mono: 1, k: 5, p: [1.2, 1.2, 4.0], q: [6.2, 10, .9], fov: 52, hand: 0, show: ST3, tcap: (f, t) => (f.camN = 2, tc(22, 0, 11)(f, t)) },
    { t: 17.8, z: ['atrium'], mono: 1, k: 4.2, p: [1.2, 1.2, 4.0], q: [6.2, 10, .9], fov: 52, hand: 0, show: ST3, tcap: (f, t) => (f.camN = 2, tc(0, 0, 3)(f, t)), on: f => { shAt(f, 9, 6.2, 305, 'standee'); f.sh.gzOn = 0; }, go: (f, dt, t) => { f.sh.gzOn = t > 1.6 ? 1 : 0; eyeCam(f); f.sh.update(dt); } },
    { t: 20.9, z: ['atrium'], mono: 1, k: 3.4, p: [1.2, 1.2, 4.0], q: [6.2, 10, .9], fov: 52, hand: 0, show: ST3, tcap: (f, t) => (f.camN = 2, tc(3, 0, 40)(f, t)), on: f => shAt(f, 11, 13.2, 270), go: (f, dt, t) => { const s = f.sh; s.v = 1.5; s.pos.copy(B3(11 - Math.max(0, t - .4) * 1.5, 13.2 - Math.max(0, t - .4) * .35, 0)); s.yaw = -Math.PI / 2 + .2; s.gaze.copy(B3(-5, 8, 1.5)); s.update(dt); } },
    { t: 27.1, z: ['atrium'], mono: 1, k: 3.4, p: [1.2, 1.2, 4.0], q: [6.2, 10, .9], fov: 52, hand: 0, show: ST3, tcap: (f, t) => (f.camN = 2, tc(3, 4, 9)(f, t)) },
    { t: 30.9, d: 3, z: ['atrium'], mono: 1, k: 3.4, p: [1.2, 1.2, 4.0], q: [6.2, 10, .9], fov: 52, hand: .3, show: ST3, tcap: (f, t) => (f.camN = 2, tc(3, 4, 13)(f, t)), on: f => { shAt(f, 2.05, 2.75, 28); f.sh.arms('wave'); f.sh.w = { wave: 1 }; }, go: (f, dt, t) => { f.sh.pos.y = 1.75; eyeCam(f); f.sh.hp = -.1; f.sh.update(dt); } },
  ],
  v_ladov: [
    { t: 0, z: ['radio'], k: 5, p: [4.6, -23.8, 6.9], p2: [5.0, -23.9, 6.95], q: [5.95, -24, 6.95], fov: 46, sat: .5, hand: .6 },
    { t: 3.0, z: ['radio'], k: 5, p: [2.7, -21.9, 6.5], p2: [3.2, -21.6, 6.2], q: [4.9, -20.4, 5.7], fov: 50, sat: .5, hand: .6 },
    { t: 10.3, z: ['radio'], k: 5, p: [4.9, -21.6, 6.7], p2: [5.1, -21.3, 6.75], q: [5.94, -21, 6.75], fov: 44, sat: .5, hand: .6 },
    { t: 17.1, z: ['radio'], k: 5, p: [2.2, -24.9, 6.6], p2: [2.9, -25.6, 6.5], q: [3.4, -27.2, 6.3], fov: 50, sat: .5, hand: .6 },
    { t: 23.1, z: ['atrium'], k: 4.6, p: [6, -15, 2.4], p2: [4.5, -13, 2.4], q: [-3, 6, 2], fov: 60, sat: .5, hand: .5, on: f => { [[0, 1, -4, 200], [1, 3.2, -1, 150], [2, -3, -2, 80], [4, -1.5, 1.5, 300], [5, 4, 2.4, 20], [6, 2, 2.2, 340]].forEach(([i, x, y, a]) => f.put(i, x, y, a)); for (const a of f.ppl) a.obj.visible = false; } },
    { t: 27.2, d: 4, z: ['atrium'], k: 4.4, p: [1.4, 6, 8.6], p2: [.6, 9, 10], q: [0, 15, 10.8], fov: 44, sat: .4, hand: .3, show: ['clock'] },
  ],
  v_vera2: [
    { t: 0, z: ['radio'], k: 5, p: [-.4, -24.8, 6.8], p2: [-1.1, -25.6, 6.75], q: [-1.7, -27.2, 6.7], fov: 48, sat: .6, hand: .5, show: ['reels'] },
    { t: 4.9, z: ['atrium'], k: 4.8, p: [-9, -12, 3.2], p2: [-7, -13, 3.2], q: [3, 4, 1.5], fov: 62, sat: .7, hand: .1 },
    { t: 9.9, z: ['market'], k: 4.8, p: [-17.8, 6.4, 1.8], p2: [-18.4, 7.2, 1.7], q: [-20.4, 9.1, 1.1], fov: 50, sat: .7, hand: .4 },
    { t: 14.3, z: ['kids'], k: 5, p: [-5.5, 27, 1.7], p2: [-7.2, 28.6, 2.2], q: [-9.9, 30, 2.9], fov: 46, sat: .7, hand: .7 },
    { t: 23.4, d: 9, z: ['kids'], k: 5, p: [-8.9, 29.8, 2.75], p2: [-9.35, 29.95, 2.87], q: [-9.95, 30, 2.9], fov: 44, sat: .5, hand: .4, tcap: (f, t) => 'РАЗНИЦА|−00:40:' + pad(Math.floor(t * 3) % 60) },
  ],
  v_guard2: [
    { t: 0, z: ['sec'], mono: 1, k: 4.6, p: [16.6, -13.6, 2.75], q: [22, -9, .8], fov: 74, hand: 0, tcap: (f, t) => (f.camN = 1, tc(2, 11, 0)(f, t)) },
    { t: 6.8, z: ['market'], mono: 1, k: 4, p: [-20.5, 9.0, .36], q: [-19.6, 11.5, .42], fov: 66, hand: .8, tcap: () => 'РУЧНАЯ СЪЁМКА|', on: f => shAt(f, -17, 10.4, 270), go: (f, dt, t) => { const s = f.sh, x = t < 2.2 ? lerp(-16.9, -19.7, t / 2.2) : t < 3.6 ? -19.7 : lerp(-19.7, -22.6, (t - 3.6) / 1.6); s.v = t < 2.2 || t > 3.6 ? 1.3 : 0; s.pos.copy(B3(x, 10.35, 0)); s.yaw = -Math.PI / 2; s.update(dt); } },
    { t: 12.9, z: ['corr'], mono: 1, k: 4.4, p: [29.4, 18.8, 1.5], p2: [29.2, 18.2, 1.2], q: [28.7, 15, .5], fov: 56, hand: .8, tcap: (f, t) => (f.camN = 7, tc(2, 40, 6)(f, t)), on: f => shAt(f, 28.7, 13.4, 180), go: (f, dt, t) => { const s = f.sh, k = clamp((t - 1.2) / .8) * (1 - clamp((t - 4.2) / .7)); s.flatY = k; s.v = t > 1.4 ? 1 : .8; s.pos.copy(B3(28.7, lerp(12.8, 17.0, clamp(t / 5)), 0)); s.yaw = Math.PI; eyeCam(f); s.update(dt); } },
    { t: 18.4, z: ['atrium'], mono: 1, k: 4.4, p: [.4, 14.2, 1.7], p2: [.1, 15.6, 1.65], q: [0, 18.4, 1.5], fov: 50, hand: .7, tcap: (f, t) => (f.camN = 4, tc(3, 2, 30)(f, t)), on: f => { f.sh.flatY = 0; shAt(f, 0, 18.3, 180); }, go: (f, dt, t) => { f.sh.flatY = 0; f.sh.yaw = Math.PI + Math.sin(t * .8) * .12; f.sh.update(dt); } },
    { t: 26.9, d: 3, z: ['sec'], mono: 1, k: 3.6, p: [19.6, -7.6, 1.5], p2: [19.2, -8.2, 1.5], q: [16.6, -10, 1.5], fov: 54, hand: 1.2, tcap: (f, t) => (f.camN = 1, tc(3, 20, 1)(f, t)), on: f => shAt(f, 17.1, -10, 75), go: (f, dt, t) => { eyeCam(f); f.sh.mouthT = t > 1 ? .5 : 0; f.sh.update(dt); } },
  ],
  v_blog: [
    { t: 0, z: ['atrium'], mix: 0, k: 6, light: 60, p: [2, -14, 1.6], p2: [3, -8, 1.6], q: [0, 4, 1.4], q2: [6, 10, 1.3], fov: 62, hand: 2.5, sat: .7 },
    { t: 10.2, z: ['atrium'], mix: 0, k: 6, light: 15, p: [4.6, 5.6, 1.6], p2: [4.9, 6.1, 1.6], q: [5.6, 9.4, 1.3], fov: 56, hand: 2, sat: .7, show: ['stand1', 'stand2'], on: f => { shAt(f, 5.4, 10.4, 188, 'standee'); f.sh.yaw = .12; f.sh.gzOn = 0; }, go: (f, dt) => { f.sh.gzOn = 0; f.sh.update(dt); } },
    { t: 13.7, z: ['atrium'], mix: 0, k: 6, light: 20, p: [4.9, 6.1, 1.6], q: [1.5, 7, 1.5], fov: 56, hand: 2.4, sat: .7 },
    { t: 15.0, z: ['atrium'], mix: 0, k: 6, light: 6, p: [4.9, 6.1, 1.6], q: [5.3, 8.4, 1.4], fov: 56, hand: 2.2, sat: .7, on: f => { shAt(f, 5.25, 8.35, 188, 'standee'); f.sh.yaw = .10; }, go: (f, dt, t) => { f.sh.gzOn = t > 1.4 ? 1 : 0; eyeCam(f); f.sh.update(dt); } },
    { t: 17.7, z: ['atrium'], mix: 0, k: 6, light: 3.4, p: [4.9, 6.1, 1.6], q: [5.2, 7.7, 1.7], fov: 60, hand: 3, sat: .7, on: f => { shAt(f, 5.15, 7.75, 188, 'act'); f.sh.yaw = .10; f.sh.fold = .6; }, go: (f, dt, t) => { const s = f.sh; s.fold = Math.max(0, .6 - t * .25); s.twitch = t < 3 ? .6 : 0; s.mouthT = clamp((t - 2.2) * .7); s.leanT = clamp(t * .1, 0, .3); if (t > 3) s.arms('reach'); eyeCam(f); s.update(dt); } },
    { t: 22.0, d: 2, z: ['atrium'], black: 1, p: [0, 0, 1], q: [0, 1, 1], cap: x => { x.fillStyle = '#fff'; x.font = F.mono(26); x.textAlign = 'center'; x.fillText('ЗАПИСЬ ПОВРЕЖДЕНА', 320, 240); } },
  ],
  v_mech: [
    { t: 0, z: ['arcade'], k: 5.4, p: [36.4, -3.4, 6.7], p2: [37.4, -4.2, 6.7], q: [39.2, -4.7, 6.5], fov: 54, sat: .9, hand: .6, show: ['claw'] },
    { t: 7.2, z: ['arcade'], k: 5.4, p: [19, 4, 6.7], p2: [21, 6, 6.8], q: [34, 9, 6.4], fov: 64, sat: .9, hand: .6 },
    { t: 10.4, z: ['arcade'], k: 3.4, zk: .35, p: [28.3, 2.6, 6.5], q: [27, 9, 9.4], q2: [31, 8, 9.2], fov: 58, sat: .6, hand: 1.4, on: f => { const h = f.hv; h.noCone = false; h.start(22, 8.55); h.obj.visible = true; h.lamp = .3; }, go: (f, dt, t) => { const h = f.hv; h.st = 'hold'; h.x = lerp(21, 33, clamp(t / 6.5)); h.y = 8.55; h.hT = 8.5; h.li.x = h.x; h.li.y = h.y; h.update(dt); } },
    { t: 17.2, z: ['arcade'], k: 4.2, zk: .5, light: 5, p: [29.6, 6.2, 6.9], p2: [29.4, 6.6, 7.1], q: [29.2, 8.55, 7.7], fov: 52, sat: .8, hand: 1.6, on: f => { const h = f.hv; h.start(29.2, 8.55); h.obj.visible = true; h.lamp = 1; h.h = h.hT = 7.8; h.yaw = 0; }, go: (f, dt, t) => { const h = f.hv; h.st = 'hold'; h.hT = 7.8; h.yaw = Math.sin(t * .7) * .4; h.mT = t > 4.5 ? .6 : .15; h.li.x = 29.2 + Math.sin(t) * 1.2; h.li.y = 7.6 + Math.cos(t * .8); h.update(dt); } },
    { t: 25.0, d: 4, z: ['arcade'], k: 4.2, zk: .4, light: 18, p: [29.3, 7.7, 5.4], q: [29.22, 8.6, 8], fov: 78, sat: .8, hand: 2, on: f => { const h = f.hv; h.start(29.2, 8.55); h.obj.visible = true; h.noCone = true; h.lamp = .5; h.h = h.hT = 8.4; h.openT = 1; }, go: (f, dt, t) => { const h = f.hv; h.st = 'hold'; h.openT = 1; h.mT = 1; h.li.x = 29.3; h.li.y = 8.4; if (t > 2.2) h.h = h.hT = Math.max(6.7, 8.4 - (t - 2.2) * (t - 2.2) * 9); h.update(dt); } },
  ],
  v_vera: [
    { t: 0, z: ['radio'], k: 5, p: [-.4, -24.8, 6.8], p2: [-1.1, -25.6, 6.75], q: [-1.7, -27.2, 6.7], fov: 48, sat: .55, hand: .5, show: ['reels'] },
    { t: 4.5, z: ['radio'], k: 5, p: [2.4, -25.2, 6.6], p2: [2.9, -25.9, 6.5], q: [3.4, -27.2, 6.3], fov: 46, sat: .55, hand: .5 },
    { t: 8.2, z: ['atrium'], k: 4.6, p: [6, -13, 1.9], p2: [4.6, -11, 1.8], q: [0, 2, 1.1], fov: 58, sat: .35, hand: .3, on: f => [[0, 2.6, -6.5, 200], [1, 3.9, -4.6, 150], [2, .3, -5.2, 100], [4, -1.5, -2.5, 300], [5, 1.6, -2, 20], [6, 3, -5.2, 340], [3, -3, -4, 60], [7, 4.8, -1.8, 250]].forEach(([i, x, y, a]) => f.put(i, x, y, a)) },
    { t: 12.1, z: ['sec'], k: 4.6, p: [20.5, -11.6, 1.7], p2: [20, -12.2, 1.65], q: [19.6, -13.9, 1.5], fov: 48, sat: .55, hand: .7, show: ['lever'] },
    { t: 15.4, z: ['radio'], k: 4.6, p: [-1.3, -25.9, 6.8], p2: [-1.45, -26.2, 6.78], q: [-1.6, -27.2, 6.75], fov: 40, sat: .4, hand: 1.4, show: ['reels'] },
    { t: 20.2, z: ['atrium'], k: 4.6, p: [1.4, 6, 8.6], p2: [.8, 9, 10], q: [0, 15, 10.8], fov: 40, sat: .4, hand: .2, show: ['clock'] },
    { t: 22.3, z: ['atrium'], k: 4.2, p: [1.6, .2, 1.4], p2: [1.4, .6, 1.4], q: [0, 6, 1.4], fov: 54, sat: .6, hand: .6, on: f => shAt(f, 0, 8, 0), go: (f, dt, t) => { const s = f.sh; s.v = 1.5; s.pos.copy(B3(0, 8 - t * 1.3, 0)); eyeCam(f); s.update(dt); } },
    { t: 24.9, z: ['arcade'], k: 4.2, zk: .5, p: [29.8, 6, 6.8], p2: [29.6, 6.3, 6.9], q: [29.2, 8.55, 7.7], fov: 54, sat: .7, hand: .7, on: f => { const h = f.hv; h.start(29.2, 8.55); h.obj.visible = true; h.lamp = 1; h.h = h.hT = 7.8; h.yaw = 0; }, go: (f, dt, t) => { const h = f.hv; h.st = 'hold'; h.hT = 7.8; h.yaw = Math.sin(t) * .4; h.mT = .4; h.li.x = 29.2; h.li.y = 7.7; h.update(dt); } },
    { t: 27.1, z: ['atrium'], k: 4.2, p: [3.6, -6.8, 1.6], p2: [3.2, -6.4, 1.6], q: [1, -3, 1.3], fov: 56, sat: .5, hand: .5, on: f => { f.put(1, 1.1, -3, 20); f.put(4, 2.6, -2.2, 200); shAt(f, -.8, -2.2, 60); }, go: (f, dt, t) => { const s = f.sh; s.v = 1.2; s.pos.copy(B3(lerp(-3, -.1, clamp(t / 3)), -2.1, 0)); s.yaw = Math.PI / 2; s.gaze.copy(B3(1.1, -3, 1.5)); s.update(dt); } },
    { t: 30.0, z: ['atrium'], k: 4.4, p: [2.5, -5.1, 1.75], p2: [2.2, -4.7, 1.75], q: [1.0, -2.9, 1.55], fov: 54, sat: .5, hand: .5, on: f => { f.put(1, 1.1, -3, 50); shAt(f, .35, -2.1, 25); f.sh.arms('up'); f.sh.w = { up: 1 }; }, go: (f, dt, t) => { const s = f.sh; s.handAt = { p: B3(1.1, -3, lerp(2.35, 1.95, clamp(t / 2.6))), k: .92 }; s.leanT = .22; s.gaze.copy(B3(1.1, -3, 1.6)); s.yaw = 2.5; s.update(dt); } },
    { t: 35.8, z: ['vest'], k: 4.2, p: [-2.6, -24.2, 1.55], p2: [-2.2, -24, 1.55], q: [0, -26.4, 1.35], fov: 48, sat: .5, hand: .5, on: f => { f.sh.handAt = null; f.la.obj.visible = true; f.ld.place(B3(.55, -27.35, 0), Math.PI).walk([B3(.1, -26.1, 0), B3(-.35, -25.0, 0)], .55).bp.look = () => f.cam.position; }, go: (f, dt) => f.ld.update(dt) },
    { t: 40.7, z: ['vest'], k: 4.2, p: [1.8, -20.4, 1.6], p2: [1.2, -20.2, 1.6], q: [-.2, -25, 1.3], fov: 58, sat: .4, hand: .5, on: f => { for (const [i, x, y, a] of [[0, -1, -24.6, 10], [2, .3, -25, 350], [3, 1.4, -24.4, 340], [5, -2.2, -25.2, 25], [7, .8, -26.2, 0]]) f.put(i, x, y, a); } },
    { t: 44.5, z: ['radio'], black: 1, p: [0, -25, 6], q: [0, -26, 6], cap: x => big(x, 'СЛУШАЙ', 240, 92, '#fff', { st: '#000' }) },
    { t: 47.8, z: ['radio'], black: 1, p: [0, -25, 6], q: [0, -26, 6], cap: x => { big(x, 'НЕ', 165, 210, '#ff4030', { st: '#200' }); big(x, 'ВКЛЮЧАЙ РУБИЛЬНИК', 345, 60, '#fff', { st: '#000' }); } },
    { t: 52.2, z: ['atrium'], mix: 0, k: 6, p: [1.4, 6, 8.6], p2: [.8, 9, 10], q: [0, 15, 10.8], fov: 40, sat: .4, hand: .2, light: 24, show: ['clock'] },
    { t: 58.9, z: ['atrium'], k: 4.6, p: [2.6, -4.7, 1.6], p2: [1.7, -3.7, 1.55], q: [1.1, -3, 1.5], q2: [1.1, -3, 1.55], fov: 50, sat: .15, hand: .4, on: f => f.put(1, 1.1, -3, 40) },
    { t: 64.0, d: 2, z: ['radio'], black: 1, p: [0, -25, 6], q: [0, -26, 6], cap: x => big(x, '27 ЛЕТ ЗА 1 СЕКУНДУ', 240, 58, '#fff', { st: '#000' }) },
  ],
};
