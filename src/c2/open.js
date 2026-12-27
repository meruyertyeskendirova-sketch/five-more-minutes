// Пролог: детская «Островок». Гаснет свет — люди за стеклом ближе. А там, где был выход, стоит лифт.
import { THREE, V3, B3, G, W, P, D, S, X, U, LV, KILL, clamp, lerp, damp, ease, noise1, rr, rad, wait, until, talk, sayw, say, play, channel, music, obj, act, prop, tween, scene, cineTo, cineBack, cineOff, fadeTo, fear, shake, saveAt, scn, tool, canvasTex, decal, easier, die, stopAll, Panel, F } from './stage.js';
import { crushCrowd } from './deaths.js';
import { Crowd } from '../crowd.js';
import { lift } from './lift.js';
import { WHERE } from './data2.js';
WHERE['Бежать в лифт'] = 'Лифт стоит там, где раньше был выход из детской. Двери открыты.';
let cr, crack = [], frame, sh = 0, on = 1; const Z = () => W.z, SH = [0, .95, 1.75, 2.42];
const rows = v => { const z = W.z.hall; z.u.uRow.value = 1e3; z.u.uRowK.value = 1; z.kT = z.k = v; };
const crackTex = s => canvasTex(512, 512, (x, w, h) => { x.clearRect(0, 0, w, h); x.strokeStyle = 'rgba(235,245,255,.9)'; let q = s * 7919; const R = () => (q = q * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 15; i++) { let a = i / 15 * 6.28 + R() * .3, r = 6, X_ = 256, Y_ = 256; x.beginPath(); x.moveTo(X_, Y_); while (r < 230 * (.4 + R() * .7)) { a += (R() - .5) * .5; const d = 14 + R() * 26; X_ += Math.cos(a) * d; Y_ += Math.sin(a) * d; r += d; x.lineTo(X_, Y_); } x.lineWidth = .8 + R() * 2.4; x.stroke(); } for (const r of [34, 78, 140]) { x.lineWidth = 1.2; x.beginPath(); for (let i = 0; i <= 15; i++) { const a = i / 15 * 6.28, k = r * (.8 + R() * .4); x.lineTo(256 + Math.cos(a) * k, 256 + Math.sin(a) * k); } x.stroke(); } }, true);
LV.open = {
  zone: 'kids', zones: ['kids', 'hall'], off: [0, -20, 0], models: ['crowd'], exp: 5.6, amb: ['amb_hall', .5], rev: [1, .24], surf: 'carpet',
  build() {
    W.portals.push({ a: 'kids', b: 'hall', open: () => true }); cr = this.cr = new Crowd({ ...W.z.hall.mk.crowd }, -20); const a = act('open', 0, 9, 1.4), M = a.mat('metal', { color: 0x9a9c98, vertexColors: false }), box = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), M); m.position.copy(B3(x, y, z)); m.receiveShadow = m.castShadow = true; a.obj.add(m); };
    // проём детской шире лифта: закрываем стальной рамой
    box(1.3, 3.3, .12, -1.65, .02, 1.65); box(1.3, 3.3, .12, 1.65, .02, 1.65); box(2.1, .9, .12, 0, .02, 2.85); for (const s of [-1, 1]) box(.09, 2.46, .2, s * 1.04, .06, 1.2); box(2.17, .1, .2, 0, .06, 2.44);
    crack = [[-3.2, 1.7, 1.5], [1.6, 1.4, 1.9], [4.6, 1.9, 1.3], [-.8, 1.55, 2.3]].map(([x, z, s], i) => { const m = decal(a, B3(x, 17.84, z), 0, s, s, crackTex(i + 3), { alpha: true }); m.visible = false; return m; });
    scn(() => V3(P.pos.x, 1.5, -20.5), 6, ['ПОСЕТИТЕЛЬ', '', 'Всего 231. Оплачено временем'], { d: 14, nolos: true, on: () => cr.obj.visible });
  },
  gone() { cr = null; crack = []; },
  reset(cp) { sh = 0; on = 1; cr.reset(); cr.pose(100); cr.obj.position.z = 0; cr.obj.visible = true; rows(1); W.z.kids.k = W.z.kids.kT = 1; crack.forEach(m => { m.visible = false; }); lift.shut(1); },
  update(dt, t) { if (this.nr) S.near = this.nr; },
};
const light = v => { on = v; W.z.hall.kT = W.z.hall.k = v; W.z.kids.kT = W.z.kids.k = v ? .8 : .03; if (v) play('light_on', { vol: .7, rev: .6 }); else play('light_flick', { vol: .9 }); };
const step = i => { sh = i; cr.obj.position.z = SH[Math.min(i, 3)] * 1; crack.forEach((m, k) => { m.visible = k < (i - 1) * 2; }); };
const dark = async (s = .7) => { light(0); play('crowd_turn', { vol: .8, rev: .4 }); await wait(s); };
LV.open.RUN = { async p0() {
  const so = lift.so, kp = B3(2.15, 15.7, 0); S.expK = 1; G.fx.fade = 0; obj(''); lift.kidOn = false; so.obj.visible = true; so.wear('bag'); so.place(kp, 0); so.hp = -.05; so.arm = 0; so.follow = 1; music('tension', .32, 2);
  await scene(async cam => {
    cam(V3(.35, 1.66, -14.4), V3(1.6, 1.42, -22), 0, 50, { hand: 1 }); const s1 = cam(V3(.75, 1.58, -15.4), V3(1.7, 1.45, -22), 7.5, 50); await wait(.6); fadeTo(1, 2.2); await wait(2.6); play('crowd_tilt', { vol: 1, rev: .6 }); tween(3.4, k => { cr.u.uPt.value = k; }); await wait(3.6);
    // показывают не на него — за него
    play('lift_ding', { pos: B3(0, 0, 2.2), vol: 1, rev: .6 }); tween(1.2, k => { so.obj.rotation.y = lerp(0, Math.PI, k); }, ease); await wait(.9); so.yaw = Math.PI; cam(V3(1.1, 1.62, -16.6), V3(0, 1.3, 0), 0, 46); cam(V3(.7, 1.6, -14.2), V3(0, 1.25, 0), 5.5, 40); SAFE_(lift.open(false)); lift.call(() => {}); lift.ringF = null; await wait(1.6); await sayw('m0'); await wait(.3); await sayw('s0', { pos: V3(kp.x, 1.05, kp.z), ref: 4 }); await wait(.4);
    cam(V3(.9, 1.5, -15.2), V3(1.4, 1.5, -22), 0, 52); await dark(.9); step(1); light(1); play('sting1', { vol: .6 }); shake(.6); await wait(.8); await sayw('m1');
  }, { back: .35 });
  obj('Бежать в лифт', 9); U.hint('<kbd>Shift</kbd> бежать', 4); music('chase2', .75, .3); so.follow = 2; this_.go = 1; let T = 0; const inL = () => W.cur === 'lift' && P.pos.z > .75;
  for (let i = 2; !inL(); i++) { await until(() => inL() || (T += 1 / 60) > (i === 2 ? 2.2 : 3.4) + easier() * 1.5); T = 0; if (inL()) break; await dark(.75); if (i > 6) { die('crowd'); return; } if (i <= 3) step(i); else if (i === 4) { play('glass_break', { vol: 1, pos: B3(0, 17.9, 1.4), rev: .6 }); cr.obj.position.z = 6.5; crack.forEach(m => { m.visible = false; }); } else cr.obj.position.z = i === 5 ? 11 : 15.5; light(1); play(i === 3 ? 'glass_tap' : 'hit_low', { vol: .8 }); shake(.5); }
  // двери закрываются
  S.cur = 'lift'; W.force = ['kids', 'hall']; obj(''); await scene(async cam => { so.place(B3(-.85, -2.9, 0), rad(180)); cam(B3(.25, -2.75, 1.6), B3(0, 4, 1.35), .35, 62); if (cr.obj.position.z < 5) { await dark(.45); play('glass_break', { vol: 1, pos: B3(0, 9, 1.4), rev: .5 }); } else await dark(.35); cr.obj.position.z = 11.2; light(1); play('hit_low', { vol: .8 }); await wait(.42); const cl = lift.close(1.5); await dark(.38); cr.obj.position.z = 15.6; light(1); play('sting2', { vol: .8 }); shake(.6); await wait(.45); await dark(.3); cr.obj.position.z = 18.3; light(1); play('sting3', { vol: .9 }); shake(1); await cl; light(0); cr.obj.visible = false; for (const d of [0, .22, .37, .8, 1.3]) play('glass_tap', { pos: B3(rr(-.7, .7), -.1, 1.5), vol: 1, delay: d, rate: rr(.6, .8) }); music(); await wait(1.7); }, { back: .8 });
  W.force = null; S.cur = null; this_.go = 0; lift.kidOn = true; so.follow = null; lift.kid(true); S.f.p0 = 1; SAFE_(lift.ride('−1', 'depo', 'd1', { dir: -1, min: 1.5, voice: 'l_m1', during: async () => {
    lift.hang(); await wait(1.2); let ans = 0; lift.call(() => { ans = 1; }); obj('Ответить на звонок', 6); await until(() => ans); obj(''); await wait(.5); await talk('w_call1', .3, 'w_call2', .3, 'w_call3'); S.f.call1 = 1; await wait(.7); U.card('<small>глава 2</small><b>ЕЩЁ ЧЕТЫРЕ МИНУТЫ</b><small>лишние этажи</small>'); play('stinger2', { bus: 'music', vol: .9 }); await wait(3.6); U.card(''); await wait(.6); await sayw('s1', { pos: () => V3(so.obj.position.x, 1, so.obj.position.z), ref: 3 });
  } }));
} };
const SAFE_ = p => p && p.catch ? p.catch(e => console.error(e)) : p; const this_ = {};
// ребёнок бежит следом
LV.open.update = dt => { const so = lift.so; if (so.follow === 2 && !S.scene) { const p = so.obj.position, tx = clamp(P.pos.x * .3 - .7, -.8, 1.6), tz = Math.min(2.6, Math.max(p.z, P.pos.z + 1.3)), dx = tx - p.x, dz = tz - p.z, d = Math.hypot(dx, dz), v = Math.min(5.2 * dt, d); if (d > .02) { p.x += dx / d * v; p.z += dz / d * v; so.yaw = Math.atan2(dx, dz); so.obj.rotation.y = so.yaw; so.run = (so.run || 0) + dt * 11; p.y = Math.abs(Math.sin(so.run)) * .055; so.obj.rotation.z = Math.sin(so.run) * .05; } else { p.y = 0; so.obj.rotation.z = 0; } } if (this_.go) S.near = Math.max(S.near, clamp(.35 + sh * .12)); };
KILL.crowd = { cine: (c0, q0) => { cr.obj.position.z = -c0.z > 2 ? 20.9 + c0.z - 1.0 : 19; cr.obj.position.x = 0; cr.obj.visible = true; return crushCrowd(cr, light, c0, q0); }, sting: 'sting3', t1: .9, start(c0) { cr.obj.position.z = 0; const v = c0.clone(); cr.obj.position.z = -c0.z > 2 ? 20.9 + c0.z + -1.0 : 19; cr.obj.position.x = 0; light(1); }, face: () => V3(P.pos.x + .2, 1.55, P.pos.z - 1.2), check: { item: '1 × ПОСЕТИТЕЛЬ № 232', pack: 'ВИТРИНА', stamp: 'В ОЧЕРЕДЬ', who: 'все сразу' }, tips: ['Когда гаснет свет, они подходят ближе. Беги к лифту сразу.', 'Лифт стоит там, где раньше был выход из детской.'] };
