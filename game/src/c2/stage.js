// Глава 2. Общее для всех этажей: время, реплики, точки взаимодействия, сценки, смерть, сохранения, смена этажей.
import { THREE, V3, B3, G, input, key, pressed, store, clamp, lerp, damp, ease, angDiff, noise1, rr, pick, warmTex } from '../core.js';
import { W, ZN, Actor, addColB, floorAt, los, ray, updateVis, blockedAt, loadZone, unloadZone, loadModel, captureEnv, dropCols } from '../world.js';
import { A, play, say, talking, channel, chan, stopAll, now, get, REV } from '../audio.js';
import { P, eyePos, lookDir, teleport, shake, emitNoise, updatePlayer, SURF } from '../player.js';
import { D, actor, prop, tween, Panel, F, lcdText, updateProps } from '../props.js';
import { Biped } from '../body.js';
import { TVX, Glow } from '../tv.js';
import { Motes } from '../fx.js';
import { gore, initGore, resetGore, updateGore, skip } from '../gore.js';
import * as U from '../ui.js';
import { MAT } from '../data.js';
import { CPS, NOTES, WHERE, GOODS } from './data2.js';
import { shutterMesh, Gate, Door } from '../props.js';
export { shutterMesh, Gate, Door, THREE, V3, B3, G, key, pressed, store, clamp, lerp, damp, ease, angDiff, noise1, rr, pick, W, ZN, Actor, addColB, floorAt, los, ray, blockedAt, updateVis, A, play, say, talking, channel, chan, stopAll, now, get, P, eyePos, lookDir, teleport, shake, emitNoise, D, actor, prop, tween, Panel, F, U };
// часть модели злодея отдельной группой: центр вращения — как в Blender
export const piece = (a, mdl, n, over = {}) => { const o = W.models[mdl].scene.getObjectByName(n); if (!o) { console.error('нет детали', mdl, n); return new THREE.Group(); } const m = o.clone(true); m.position.set(0, 0, 0); const g = new THREE.Group(); g.add(m); a.dress(g, over); return g; };
export const glowM = (c = 0xffffff, k = 1) => { const m = new THREE.MeshBasicMaterial({ color: c, fog: false }); m.userData.c = new THREE.Color(c); m.userData.k = k; X.glows.push(m); return m; }; // светящийся материал: яркость не зависит от выдержки
const DN = V3(0, -1, 0), TV_ = V3(); // цифра на найденной кнопке лифта
export const btnFace = (o, ch) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(.046, .046), new THREE.MeshStandardMaterial({ map: canvasTex(96, 96, (x, w, h) => { x.clearRect(0, 0, w, h); x.fillStyle = '#1c1a18'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = F.sans(66, 800); x.fillText(ch, w / 2, h / 2 + 4); }, true), transparent: true, roughness: .6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); m.position.z = .0345; m.renderOrder = 2; o.add(m); return o; };
export const aimDown = (g, dir) => g.quaternion.setFromUnitVectors(DN, TV_.copy(dir).normalize());
// рука из двух звеньев: S — плечо, T — цель (в координатах тела), out — куда смотрит локоть; если далеко — вытягивается
export function arm2(u, f, S_, T_, L1, L2, out) { const d = T_.clone().sub(S_), l0 = Math.max(.05, d.length()), k = Math.max(1, l0 / (L1 + L2) * 1.01), a = L1 * k, b = L2 * k, l = Math.min(l0, a + b - .002); d.divideScalar(l0); const c = clamp((a * a + l * l - b * b) / (2 * a * l), -1, 1), h = a * Math.sqrt(1 - c * c), o = out.clone().addScaledVector(d, -out.dot(d)).normalize(), el = S_.clone().addScaledVector(d, a * c).addScaledVector(o, h); u.position.copy(S_); aimDown(u, el.clone().sub(S_)); u.scale.y = k; f.position.copy(el); aimDown(f, T_.clone().sub(el)); f.scale.y = k; return el; }
export const rad = d => d * Math.PI / 180, E = '<kbd>E</kbd>', L = t => E + t, SAFE = p => p && p.catch ? p.catch(e => console.error(e)) : p;
export const S = { cp: 'p0', t: 0, gen: 0, mode: 'menu', f: {}, mus: null, lv: null, near: 0 };
export const X = {}, LV = {}, KILL = {}; // X — общее (лифт, рация), LV — этажи, KILL — как хватает каждый злодей
// ---------- ожидания в игровом времени; после смерти или загрузки старые сцены просто не просыпаются
export const waits = []; const push = o => { const g = S.gen; return new Promise(r => { waits.push({ ...o, r: v => { if (g === S.gen) r(v); } }); }); };
export const wait = s => push({ t: S.t + s }), until = f => push({ f });
const tick = () => { for (let i = 0; i < waits.length; i++) { const w = waits[i]; if (w.f ? w.f() : S.t >= w.t) { waits.splice(i--, 1); w.r(); } } };
export const alive = g => g === S.gen;
export const sayw = (id, o) => { const h = say(id, o); return until(() => h.done); }, quiet = () => until(() => !talking());
export const talk = async (...ids) => { for (const i of ids) { await quiet(); typeof i === 'number' ? await wait(i) : await sayw(...[i].flat()); } };
export const music = (n, vol = .7, fade = .8, rate) => { S.mus = n === undefined ? null : { n, vol, fade, rate }; };
export const at = m => typeof m === 'function' ? m() : m;
// ---------- точки взаимодействия, зоны-триггеры, сканер
export const I = new Map(), T = [], SC = [];
export const it = (id, o) => { const e = { id, r: .30, d: 2.1, on: () => true, hold: 0, ...o }; I.set(id, e); return e; };
export const trig = (id, x0, y0, x1, y1, on, f, z = 0) => T.push({ id, x0, y0, x1, y1, z, on, f, done: false });
export const scn = (p, r, txt, o = {}) => SC.push({ p, r, txt, ...o });
export const bx = () => P.pos.x, by = () => -P.pos.z, dB = (x, y) => Math.hypot(P.pos.x - x, -P.pos.z - y), dP = p => Math.hypot(P.pos.x - p.x, P.pos.z - p.z);
export function seen(p, ang = .82) { if (P.cine) return true; const e = P.cam.position, d = p.clone().sub(e), l = d.length(); if (l < .5) return true; d.divideScalar(l); if (d.dot(lookDir()) < Math.cos(ang)) return false; return los(e, p); }
export const obj = (t, s) => { U.objective(t, s); S.objAt = 0; S.objN = 0; };
export const where = U.U.where = () => { const w = WHERE[U.U.objT] || WHERE[U.U.objT.split(':')[0]]; return w ? typeof w === 'function' ? w(S.f) : w : ''; };
export const act = (n, x, y, h = 1.2, o = {}) => { if (S.act) return S.act(); const a = actor(n, { zone: S.lv ? LV[S.lv].zone : 'lift', ...o }); a.at = B3(x, y, h); return a; };
export function readNote(k, fl) { const n = NOTES[k]; P.frozen = true; if (fl) S.f[fl] = 1; U.note(n[0], n[1], () => { P.frozen = false; }); }
export const noteAt = (id, k, p, o = {}) => it(id, { p, r: .32, d: 2.2, label: () => L(o.t || 'прочитать'), ...o, use: () => { readNote(k, 'n_' + k); o.use && o.use(); } });
export const mk = n => { const z = S.lv && W.z[LV[S.lv].zone]; const m = z && z.mk[n] || W.z.lift.mk[n]; if (!m) console.error('нет метки', n); return m; };
// ---------- сохранения
export const cpi = cp => CPS.findIndex(c => c[0] === cp), lvOf = cp => CPS[cpi(cp)][1];
export const saveAt = (cp, loud = true) => { S.cp = cp; S.i = cpi(cp); store.set('save2', { cp, f: S.f }); if (loud) { U.saved(); play('checkpoint', { vol: .22 }); } };
export const keep = () => store.set('save2', { cp: S.cp, f: S.f });
// ---------- камера сценок
export function cineTo(p, l, dur = 1.5, fov, o = {}) { const c = P.cam, p0 = c.position.clone(), q0 = c.quaternion.clone(), m = new THREE.PerspectiveCamera(), st = { p: p.clone(), l: l.clone(), k: 0, hand: o.hand ?? 1 }; P.cineFov = fov || P.cineFov || 60; if (dur <= 0) { P.cut = true; st.k = 1; c.fov = P.fov = P.cineFov; c.updateProjectionMatrix(); c.position.copy(st.p); m.position.copy(st.p); m.lookAt(at(st.l)); c.quaternion.copy(m.quaternion); } let t = 0; P.cine = (dt, cam) => { t += dt; st.k = Math.min(1, st.k + dt / Math.max(dur, .001)); st.tick && st.tick(dt, t); m.position.copy(st.p); m.lookAt(at(st.l)); const e = ease(st.k); cam.position.lerpVectors(p0, st.p, e); cam.quaternion.slerpQuaternions(q0, m.quaternion, e); cam.position.y += noise1(t * .6) * .008 * st.hand; cam.rotateZ(noise1(t * .4 + 3) * .008 * st.hand); cam.rotateX(noise1(t * .5 + 8) * .006 * st.hand); }; return st; }
export function cineOff() { const d = lookDir(); P.yaw = Math.atan2(-d.x, -d.z); P.pitch = Math.asin(clamp(d.y, -1, 1)); P.cine = null; P.cineFov = 0; }
export const cineBack = async (dur = .8) => { const m = new THREE.PerspectiveCamera(); m.rotation.order = 'YXZ'; m.rotation.set(P.pitch, P.yaw, 0); const e = eyePos(), l = e.clone().add(V3(0, 0, -3).applyQuaternion(m.quaternion)); cineTo(e, l, dur, 72); await wait(dur); cineOff(); };
// сценка: игрок стоит, фонарь и руки спрятаны; f получает функцию-камеру
export async function scene(f, o = {}) { const fr = P.frozen; P.frozen = true; P.hideHands = true; P.vel.set(0, 0, 0); S.scene = true; await f(cineTo); if (!o.stay) await cineBack(o.back ?? .7); S.scene = false; P.hideHands = false; P.frozen = fr; }
export const fadeTo = (v, s = 1) => { const a = G.fx.fade; return tween(s, k => { G.fx.fade = lerp(a, v, k); }, x => x); };
export const fear = (k = 1, s = 1) => { G.fx.fear = Math.max(G.fx.fear, k); shake(s); };
// ---------- холсты
export const canvasTex = (w, h, f, srgb) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 4; return t; };
const labT = {}; export const label = t => labT[t] ||= canvasTex(320, 40, (x, w, h) => { x.fillStyle = '#efe8d2'; x.fillRect(0, 0, w, h); x.fillStyle = '#1c2a66'; x.font = '600 30px "Marker Felt","Segoe Print","Bradley Hand",cursive'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(t, w / 2, h / 2 + 2, w - 16); }, true);
export const cassette = (a, p, yaw, t, o = {}) => { const g = prop(a, ['cassette', 'cassette_lbl'], p, yaw, o); g.traverse(q => { if (q.isMesh && q.material.name === 'dyn') q.material = a.mat('plastic', { map: label(t), roughness: .7, vertexColors: false }, 'l' + t); }); return g; };
export const decal = (a, p, yaw, w, h, map, o = {}) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), a.mat('plastic', { map, roughness: .85, vertexColors: false, transparent: !!o.alpha, depthWrite: !o.alpha, polygonOffset: true, polygonOffsetFactor: -2, ...o.mat }, 'd' + (map.uuid || ''))); m.position.copy(p); m.rotation.set(o.pitch || 0, rad(yaw), o.roll || 0, 'YXZ'); m.receiveShadow = true; a.obj.add(m); return m; };
export const chalk = (w, h, f, seed = 1) => canvasTex(w, h, (x) => { x.clearRect(0, 0, w, h); x.strokeStyle = x.fillStyle = '#e8e6dc'; x.lineCap = x.lineJoin = 'round'; x.textAlign = 'center'; x.textBaseline = 'middle'; f(x, w, h); const im = x.getImageData(0, 0, w, h), d = im.data; let s = seed * 7919; for (let i = 3; i < d.length; i += 4) { s = (s * 16807) % 2147483647; d[i] *= .35 + .65 * (s / 2147483647); } x.putImageData(im, 0, 0); }, true);
export const chalkText = (lines, w = 512, size = 60) => chalk(w, Math.round(lines.length * size * 1.25 + 30), (x, W_, H) => { x.font = `700 ${size}px "Marker Felt","Chalkboard SE",cursive`; lines.forEach((l, i) => { x.save(); x.translate(W_ / 2, 15 + (i + .5) * size * 1.25); x.rotate(Math.sin(i * 3.7) * .02); x.fillText(l, 0, 0, W_ - 20); x.restore(); }); }, lines.length + size);
export const arrowTex = () => labT.arr ||= chalk(256, 128, (x) => { x.lineWidth = 15; x.beginPath(); x.moveTo(22, 70); x.lineTo(210, 60); x.moveTo(160, 22); x.lineTo(226, 60); x.lineTo(166, 108); x.stroke(); }, 5);
// ---------- находки: предмет, который можно поднять (лежит в сцене, пока нет флага)
export function find(id, g, o) { g.visible = !S.f[id]; X.finds.push([id, g, o]); return it(id, { p: () => g.getWorldPosition(V3()), r: .32, d: 2.2, on: () => !S.f[id] && g.visible && (!o.on || o.on()), label: L(o.t), use: () => { S.f[id] = 1; g.visible = false; play(o.snd || 'pick', { vol: .9 }); o.use && o.use(); keep(); }, ...(o.it || {}) }); }
X.finds = []; X.glows = []; X.pads = [];
// ---------- кодовый замок: навестись на кнопку (E или клик) либо набирать цифрами на клавиатуре
const PK = '123456789C0V';
export function keypad(a, p, yaw, code, ok, o = {}) {
  const g = prop(a, ['keypad', 'keypad_face', 'keypad_lcd'], p, yaw, { s: o.s || 1.7 }); let fc, lc; g.traverse(q => { if (q.isMesh && /face/.test(q.name)) fc = q; if (q.isMesh && /lcd/.test(q.name)) lc = q; });
  new Panel(null, 0, 0, 0, 196, 266, { mesh: fc, k: .62 }).draw((x, w, h) => { x.fillStyle = '#2a2c2e'; x.fillRect(0, 0, w, h); x.textAlign = 'center'; x.textBaseline = 'middle'; '123456789С0✓'.split('').forEach((k, i) => { const u = 28 + (i % 3) * 70, b = 33 + Math.floor(i / 3) * 70; x.fillStyle = '#d8d4c6'; x.fillRect(u - 26, b - 26, 52, 52); x.fillStyle = k === 'С' ? '#b8281c' : k === '✓' ? '#1f7a3a' : '#1a1a1a'; x.font = F.sans(34, 750); x.fillText(k, u, b + 2); }); });
  const L1 = new Panel(null, 0, 0, 0, 196, 60, { mesh: lc, k: .8 }), cur = new THREE.Mesh(new THREE.RingGeometry(.0165, .019, 28), new THREE.MeshBasicMaterial({ color: 0xffc070, depthTest: false, transparent: true })); cur.visible = false; cur.renderOrder = 20; W.scene.add(cur); const n = code.length;
  const K = { g, buf: '', t: 0, bad: 0, on: o.on || (() => true), show: (t, c) => lcdText(L1, [t], { fg: c || '#8dffb0', size: 44 }), blank: () => '_'.repeat(n).split('').join(' '),
    aim() { cur.visible = false; const e = P.cam.position; if (!K.on() || P.cine || e.distanceTo(g.position) > 1.9) return null; const q = g.worldToLocal(e.clone()), d = g.worldToLocal(e.clone().add(lookDir())).sub(q); if (d.z >= 0) return null; const t = (.026 - q.z) / d.z, x = q.x + d.x * t, y = q.y + d.y * t; if (Math.abs(x) > .085 || Math.abs(y) > .12) return null; let b = -1, bd = .024; for (let i = 0; i < 12; i++) { const r = Math.hypot(x - (-.035 + .035 * (i % 3)), y - (.030 - .035 * Math.floor(i / 3))); if (r < bd) { bd = r; b = i; } } if (b >= 0) { cur.visible = true; cur.position.copy(g.localToWorld(V3(-.035 + .035 * (b % 3), .030 - .035 * Math.floor(b / 3), .030))); cur.quaternion.copy(g.quaternion); cur.scale.setScalar(g.scale.x * .95); } return b; },
    key(c) { if (K.t > S.t) return; play('key', { pos: g.position, vol: 1 }); if (c === 'C') { K.buf = ''; K.show(K.blank()); return; } if (c === 'V') { if (K.buf.length < n) return; } else K.buf += c; K.show(K.buf.padEnd(n, '_').split('').join(' ')); if (K.buf.length >= n) { const y = K.buf === code; K.buf = ''; K.t = S.t + 1; wait(.25).then(() => { play(y ? 'key_ok' : 'key_err', { pos: g.position, vol: 1 }); K.show(y ? 'ОТКРЫТО' : 'ОШИБКА', y ? '#8dffb0' : '#ff6a50'); if (y) { wait(.5).then(ok); } else { K.bad++; o.bad && o.bad(K.bad); wait(1).then(() => K.show(K.blank())); } }); } } };
  K.show(K.blank()); X.pads.push(K); return K;
}
const pads = () => { for (const K of X.pads) { const b = K.aim(); if (b === null) continue; input.digits = true; for (let i = 0; i < 10; i++) if (pressed('Digit' + i) || pressed('Numpad' + i)) K.key(String(i)); if (pressed('Backspace')) K.key('C'); U.prompt(input.touch ? 'набери код справа' : b >= 0 ? L('нажать · или цифры на клавиатуре') : 'кодовый замок'); if ((pressed('KeyE') || pressed('Mouse0')) && b >= 0) K.key(PK[b]); return true; } return false; };
// ---------- руки злодея, который не ходит ногами: тянутся к точке мира тем же способом, что у двуногих
export class Arms { constructor(g, b) { this.g = g; this.b = b; this.L = {}; for (const s of ['L', 'R']) { const fo = b['fore' + s].userData.p0, ha = b['hand' + s].userData.p0; this.L[s] = { fo, ha, a1: fo.length(), a2: ha.length() }; } } }
Arms.prototype.reach = Biped.prototype.reach;

// ---------- кассеты: лежат на этажах, смотреть их можно только в лифте
export const TAPE2 = { t_chuh: 'Чух', t_nyura: 'Баба Нюра', t_nii: 'Фильм № 5', t_cam: 'Камера 23:54', t_home: 'Тёма, альбом', t_irma: 'Ирма', t_hares: 'Утренник', t_vera: 'Вера. Последняя' };
export function tapeAt(id, a, p, yaw, o = {}) { const g = cassette(a, p, yaw, TAPE2[id]); if (o.rot) g.rotation.set(...o.rot); return find('g_' + id, g, { t: 'взять кассету «' + TAPE2[id] + '»', use: () => { play('vhs_out', { vol: .4 }); U.hint('Кассету можно посмотреть в лифте', 5); X.lift.shelf(); o.use && o.use(); }, it: { r: .36, d: 2.4 }, ...o }); }

// ---------- смерть
export function die(k) {
  if (P.dead || S.mode !== 'play') return; const K = KILL[k]; P.dead = true; S.mode = 'dead'; S.dn = S.dnCp === S.cp ? (S.dn || 0) + 1 : 1; S.dnCp = S.cp; const g = S.gen; music(); channel('music', null, { fade: .1 }); X.lift.stopTape(true); S.prog = null; U.prompt(''); play('gasp', { vol: .9 }); play(K.sting || 'sting1', { vol: 1 }); shake(1); if (K.voice) play(pick([K.voice].flat()), { bus: 'voice', vol: 1.1 });
  const c0 = P.cam.position.clone(), q0 = P.cam.quaternion.clone(), m = new THREE.PerspectiveCamera(); let t = 0, hit = false; const T1 = K.t1 || 1.05; skip(); resetGore();
  if (K.cine) { const C = K.cine(c0, q0); let out = 0, tip = 0; P.cine = (dt, cam) => { t += dt; if (!P.gone) C.run(t, dt, cam); updateGore(dt); gore.blood.update(dt); if (t > C.skip && !out && skip()) out = t; if (t > C.skip && !tip && S.deaths > 0) { tip = 1; U.hint('<kbd>Пробел</kbd> пропустить', 1.8); } if (out) G.fx.fade = Math.min(G.fx.fade, Math.max(0, 1 - (t - out) / .2)); if (!P.gone && (t > C.dur || (out && t > out + .28))) { P.gone = true; G.fx.fade = 0; if (g === S.gen) { gore.gul.off(); S.dead = k; S.onDeath && S.onDeath(k); } } }; return; }
  K.start && K.start(c0);
  P.cine = (dt, cam) => { t += dt; K.pose && K.pose(t, dt, c0, clamp(t / T1)); const f = K.face(); m.position.copy(c0); if (K.lift) m.position.y += K.lift * ease(clamp(t / T1)); if (m.position.distanceToSquared(f) < .01) m.position.y += .1; P.beamD = clamp(m.position.distanceTo(f) * .9, .5, 9); m.lookAt(f); cam.position.copy(m.position); cam.quaternion.copy(q0).slerp(m.quaternion, ease(clamp(t * 5))); const s = .012 + .02 * clamp(t); cam.position.x += noise1(t * 26) * s; cam.position.y += noise1(t * 24 + 5) * s; cam.rotateZ(noise1(t * 9) * .05); P.cineFov = lerp(66, K.fov || 48, ease(clamp(t / T1))); G.fx.fear = 1; if (t > T1 && !hit) { hit = true; play(K.hit || 'slam', { vol: .9 }); shake(1); } if (t > T1 + .12) G.fx.fade = Math.max(0, 1 - (t - T1 - .12) / .25); if (t > T1 + .9 && !P.gone) { P.gone = true; if (g === S.gen) { S.dead = k; S.onDeath && S.onDeath(k); } } };
}
export const easier = () => S.dnCp === S.cp ? clamp((S.dn || 0) - 1, 0, 3) : 0; // после двух смертей на одном месте злодей чуть медленнее

// ==================================================================== этажи: одновременно в памяти лифт и один этаж
let mark = null; const setOf = () => ({ ch: new Set(W.scene.children), ac: new Set(W.actors), col: new Set(W.cols), po: W.portals.length, I: new Set(I.keys()), T: T.length, SC: SC.length, act: new Set(Object.keys(D.act)), doors: new Set(Object.keys(D.doors)), pan: D.panels.length, tv: D.tvs.length, fi: X.finds.length, gl: X.glows.length, pd: X.pads.length });
function purge() { const m = mark; mark = null; if (!m) return; for (const o of [...W.scene.children]) if (!m.ch.has(o) && !o.userData.keep) { W.scene.remove(o); o.traverse(q => { if (q.isMesh) { q.geometry.dispose(); for (const a of [q.material].flat()) a.dispose(); } if (q.isLight && q.shadow && q.shadow.map) q.shadow.map.dispose(); }); } for (const a of [...W.actors]) if (!m.ac.has(a) && !a.keep) W.actors.delete(a); dropCols(c => !m.col.has(c)); W.portals.length = m.po; for (const k of [...I.keys()]) if (!m.I.has(k)) I.delete(k); T.length = m.T; SC.length = m.SC; for (const k in D.act) if (!m.act.has(k)) delete D.act[k]; for (const k in D.doors) if (!m.doors.has(k)) delete D.doors[k]; for (const p of D.panels.splice(m.pan)) p.t.dispose(); D.tvs.length = m.tv; X.finds.length = m.fi; X.glows.length = m.gl; X.pads.length = m.pd; }
const drop = n => { const g = W.models[n]; if (!g) return; g.scene.traverse(o => { if (o.isMesh) o.geometry.dispose(); }); delete W.models[n]; };
export async function goLevel(id) { // убрать прежний этаж и собрать новый
  if (S.lv === id) return; if (S.f && id) delete S.f.seen1; /* «первая встреча» у каждого этажа своя */ const old = S.lv && LV[S.lv]; if (old) { old.gone && old.gone(); purge(); for (const z of old.zones || [old.zone]) unloadZone(z); for (const n of old.models || []) if (!(id && (LV[id].models || []).includes(n))) drop(n); S.lv = null; } if (!id) return; const V = LV[id]; if (V.lazy) await V.lazy();
  await Promise.all([...(V.zones || [V.zone]).map(z => loadZone(z, true, V.off || null)), ...(V.models || []).filter(n => !W.models[n]).map(loadModel)]); const pause = () => new Promise(r => setTimeout(r, 0)); await pause(); mark = setOf(); S.lv = id; for (const z of V.zones || [V.zone]) { SURF[z] = V.surf || 'tile'; REV[z] = V.rev || [1, .28]; } W.portals.push({ a: 'lift', b: V.door || V.zone, open: () => X.lift.v > .01 }); V.build(); await pause(); await warmTex(); for (const z of V.zones || [V.zone]) { W.z[z].setMix(W.z[z].AB ? 0 : 1); captureEnv(z); await pause(); }
}
// ---------- загрузка чекпоинта
export function loadCP(cp, flags) {
  resetGore(); X.spark.intensity = 0;
  S.gen++; waits.length = 0; D.anim.clear(); stopAll(.15); A.q.length = 0; S.i = cpi(cp); S.cp = cp; const f = S.f = { ...(flags || {}) }; for (let i = 0; i <= S.i; i++) for (const k of (CPS[i][3] || '').split(' ')) if (k) f[k] = 1;
  Object.assign(S, { t: 0, near: 0, mus: null, scene: false, credits: false, full: false, skip: false, dead: null, lamp: null, scT: 0, expK: 1, tool: null, aim: null, hold: 0, prog: null, bh: null, fearK: 0, ambO: null, vis: null }); W.force = null; for (const q of T) q.done = false; for (const t of D.tvs) { t.hs = null; t.nz = 0; t.off(false); t.u.on.value = 0; }
  Object.assign(P, { dead: false, gone: false, frozen: false, hold: false, sitC: false, forceC: false, lookFree: true, cine: null, cineFov: 0, noFlash: false, flick: null, slow: 0, loud: 1, adr: 1, stam: 1, tired: false, shakeA: 0, hideHands: false, br: null, hasFlash: true, hasScan: true, flashOn: true, under: false, surfAt: null, onNoise: null, onStep: null, beamD: 9, ride: null, eyeT: null }); Object.assign(G.fx, { fade: 0, fear: 0, hurt: 0, blur: 0, sat: 1, white: 0, vhs: 0 }); U.card(''); U.prompt(''); U.hint('', 0); U.closeNote(); tool('ГОТОВ'); U.inv([]);
  for (const [id, g, o] of X.finds) g.visible = !f[id] && (!o.at0 || !!o.at0(f)); const V = LV[S.lv]; for (const z of V ? V.zones || [V.zone] : []) { W.z[z].k = W.z[z].kT = 1; W.z[z].fl = null; W.z[z].gk = {}; } X.lift.reset(cp, f); if (V && V.reset) V.reset(cp, f); X.common && X.common(cp, f);
  const [x, y, z, yaw] = CPS[S.i][4]; teleport(B3(x, y, z), yaw); P.cam.position.copy(eyePos()); P.camY = null; floorAt(x, -y, z + .3); P.zone = floorAt.zone || 'lift'; W.cur = P.zone; for (const a of W.actors) a.first = true; G.exposure = expo(); updateVis(); S.mode = 'play'; return (V && V.RUN[cp]) || X.lift.RUN[cp];
}
export async function resume(cp, flags) { S.gen++; waits.length = 0; const g = S.gen; S.mode = 'load'; stopAll(.2); G.fx.fade = 0; U.showHud(false); U.card('<small>лифт едет…</small>'); await new Promise(r => setTimeout(r, 30)); await goLevel(lvOf(cp)); if (g !== S.gen) return; const r = loadCP(cp, flags); U.showHud(true); fadeTo(1, 1.0); SAFE(r(true)); }

// ==================================================================== каждый кадр
export const tool = (a, b, c) => { X.gunP && X.gunP.draw((x, w, h) => { x.fillStyle = c ? '#2a0806' : '#06180d'; x.fillRect(0, 0, w, h); x.fillStyle = c || '#8dffb0'; x.textAlign = 'center'; x.shadowColor = x.fillStyle; x.shadowBlur = 8; const big = b || a; let s = 58; x.font = F.mono(s); while (x.measureText(big).width > w - 20) { s -= 2; x.font = F.mono(s); } x.fillText(big, w / 2, h * .58); if (b) { s = 26; x.font = F.mono(s); while (x.measureText(a).width > w - 16 && s > 9) { s--; x.font = F.mono(s); } x.fillText(a, w / 2, h * .28); } x.fillRect(w * .2, h * .80, w * .6, 5); }); };
const RC = new THREE.Raycaster();
export function doScan() {
  if (S.scT > S.t) return; S.scT = S.t + .5; P.kick = 1; const e = P.cam.position.clone(), d = lookDir(); emitNoise(1.2); let best = null, bs = 1e9; for (const q of SC) { if (q.on && !q.on()) continue; const p = at(q.p), v = p.clone().sub(e), t = v.dot(d), l = v.length(); if (t < 0 || l > (q.d || 4.6)) continue; const o = Math.sqrt(Math.max(0, l * l - t * t)); if (o > q.r * input.aim) continue; if (!q.nolos && ray(e, e.clone().add(v.multiplyScalar(Math.max(0, 1 - .75 / l))), c => c.tag) < .999) continue; const s = o / q.r + l * .08; if (s < bs) { bs = s; best = q; } }
  if (best) { const t = at(best.txt); play(best.err ? 'scan_err' : 'scan', { vol: .95 }); U.scanOut(t, best.err); tool(t[0], t[1] || '— ₽', best.err ? '#ff5a3a' : null); best.use && best.use(); return; }
  RC.set(e, d); RC.near = .05; RC.far = 7; const list = []; for (const n of W.vis) for (const o of W.z[n].group.children) if (o.isMesh && RC.ray.intersectsBox(o.geometry.boundingBox)) list.push(o); const h = RC.intersectObjects(list, false)[0]; if (!h) { play('scan_err', { vol: .5 }); U.scanOut(['ПУСТОТА', '', 'Слишком далеко']); tool('?', '— ₽'); return; }
  play('scan', { vol: .9 }); const m = h.object.name.split(':')[2]; let t = MAT[m] || ['ПРЕДМЕТ', '', 'Штрихкод не читается']; const K = GOODS[S.lv]; if (K && m !== 'extra2' && m !== 'extra') { const p = h.point; t = K[Math.abs(Math.floor(p.x * 1.3) * 7 + Math.floor(p.y * 1.7) * 3 + Math.floor(p.z * 1.3) * 5) % K.length]; } U.scanOut(t); tool(t[0], t[1] || '— ₽');
}
function interact(dt) {
  input.digits = false;
  if (U.noteOpen()) { if ((pressed('KeyE') || pressed('Space') || pressed('Mouse0') || pressed('Escape')) && U.noteReady()) U.closeNote(); pressed('KeyE'); U.prompt(''); return; } if (S.mode !== 'play' || P.dead || P.cine || P.frozen) { U.prompt(''); if (S.mode === 'film' && (pressed('Space') || pressed('Enter'))) S.skip = true; return; } if (S.keys && S.keys(dt)) return; if (X.pads.length && pads()) return;
  const e = P.cam.position, d = lookDir(); let best = null, bs = 1e9; for (const o of I.values()) { if (!o.on()) continue; const p = at(o.p); if (!p) continue; const vx = p.x - e.x, vy = p.y - e.y, vz = p.z - e.z, l = Math.hypot(vx, vy, vz), tt = vx * d.x + vy * d.y + vz * d.z; if (tt < 0 || l > o.d) continue; const off = Math.sqrt(Math.max(0, l * l - tt * tt)); if (off > o.r * input.aim) continue; const s = off / o.r + l * .12 + (o.low ? 5 : 0); if (s >= bs) continue; if (!o.nolos && l > .8 && ray(e, V3(e.x + vx * (1 - .5 / l), e.y + vy * (1 - .5 / l), e.z + vz * (1 - .5 / l)), c => c.tag || c === o.col) < .999) continue; bs = s; best = o; }
  if (best !== S.aim) { S.aim = best; S.hold = 0; } if (best) { const l = at(best.label), ok = l.startsWith(E); if (best.hold && ok) { if (key.KeyE) { S.hold = (S.hold || 0) + dt / best.hold; best.tick && best.tick(dt); if (S.hold >= 1) { S.hold = 0; key.KeyE = false; best.use(); } } else S.hold = Math.max(0, (S.hold || 0) - dt * 3); pressed('KeyE'); } else if (pressed('KeyE')) best.use(); U.prompt(l, best.hold && ok ? S.hold : 0); } else { U.prompt(''); pressed('KeyE'); }
  if (pressed('Mouse0')) S.tool ? S.tool() : doScan(); if (pressed('Tab')) { U.flashObj(9, where()); S.tabs = (S.tabs || 0) + 1; S.objN = 9; }
  if (!talking() && S.near < .3) { S.objAt += dt; if (S.objAt > 95 && !S.objN && where()) { S.objN = 1; if ((S.tabs || 0) < 4) U.hint('<kbd>Tab</kbd> задача и где искать', 6); } }
}
export const flick = (t, s = 0) => { const n = noise1(t * 11 + s) + noise1(t * 3.1 + s * 2); return n > .55 ? .12 : n > .35 ? .55 : 1; };
const expo = () => (W.cur === 'lift' ? 5.2 : (S.lv && LV[S.lv].exp) || 5.4) * (S.expK || 1);
let mL = null, hbT = 0, glow, dust;
function audioMix(dt) {
  const m = S.mus, k = m ? m.n + Math.round(m.vol * 20) : ''; if (k !== mL || (m && !chan('music'))) { mL = k; if (m) channel('music', m.n, { vol: m.vol, fade: m.fade ?? .8, rate: m.rate }); else channel('music', null, { fade: 1.0 }); }
  if (!S.credits) { const a = S.ambO || (W.cur === 'lift' ? (X.lift.v < .2 ? ['amb_lift', .5] : [(S.lv && LV[S.lv].amb || ['amb_dark'])[0], .3]) : S.lv && LV[S.lv].amb || ['amb_dark', .6]), v = S.full ? 0 : a[1], kk = a[0] + v; if (S.ambK !== kk || !chan('amb')) { S.ambK = kk; channel('amb', a[0], { vol: v, fade: 1.4 }); } }
}
// S.near (0..1) — насколько близко злодей: дыхание экрана, сердце, дрожь фонаря
function dread(dt) { const k = S.mode === 'play' ? S.near : 0; if (S.mode === 'play') G.fx.fear = damp(G.fx.fear, Math.max(k * .75, S.fearK || 0), 4, dt); hbT -= dt; if (k > .32 && hbT < 0) { hbT = lerp(1.05, .48, k); play('heart', { vol: .25 + k * .6 }); } P.flick = S.lamp != null ? () => S.lamp : k > .45 ? q => flick(q * 1.3, 4) : null; if (P.under && k > .2) { if (!S.bh) S.bh = play('breath_hide', { vol: .35, loop: true, fadeIn: .4 }); } else if (S.bh) { S.bh.stop(.5); S.bh = null; } }
SURF.lift = 'carpet'; REV.lift = [0, .10];
export function initStage() { glow = new Glow(2); X.glow = glow; dust = new Motes(700, [9, 6, 9], { amb: .012, size: 1.0, fall: .03 }); dust.p.visible = false; W.scene.add(dust.p); X.dust = dust; X.spark = new THREE.PointLight(0xffe8c8, 0, 3.5, 1.6); W.scene.add(X.spark); }
export function update(dt, t) {
  G.time = t; if (S.mode === 'load') { P.cam.updateMatrixWorld(); U.updateUI(dt, P); return; } S.t += dt; tick(); updatePlayer(dt, t); if (!S.full && S.mode === 'play' && P.zone) W.cur = P.zone; if (S.cur) W.cur = S.cur; interact(dt); const V = S.lv && LV[S.lv]; S.near = 0;
  const p = P.pos; if (!P.cine && S.mode === 'play') for (const q of T) if (!q.done && q.on() && p.x > q.x0 && p.x < q.x1 && by() > q.y0 && by() < q.y1 && Math.abs(p.y - q.z) < 1.6) { q.done = true; q.f(); }
  if (V && V.update) V.update(dt, t); if (S.mode === 'play') { let bd = 9; if (V && V.heads) { const e = P.cam.position, ld = lookDir(); for (const h of V.heads()) { const v = h.clone().sub(e), l = v.length(); if (l < 8 && v.dot(ld) > .86 * l) bd = Math.min(bd, l); } } P.beamD = damp(P.beamD ?? 9, bd, bd < P.beamD ? 14 : 5, dt); } X.lift.update(dt, t); X.upd && X.upd(dt, t); if (!P.dead && S.t < (X.gore || 0)) { updateGore(dt); gore.blood.update(dt); } updateProps(dt, P.cam.position); G.exposure = damp(G.exposure, expo(), S.scene ? 6 : 2.2, dt); TVX.value = G.exposure; for (const m of X.glows) m.color.copy(m.userData.c).multiplyScalar(m.userData.k * 1.5 / G.exposure); updateVis(W.force); for (const n of W.vis) W.z[n].update(dt, t); for (const q of D.tvs) q.update(dt, t); glow.update(P.cam.position, dt); dust.update(P.cam, t, P.flashOn && !P.cine); dread(dt); audioMix(dt); U.updateUI(dt, P);
}
// ---------- общее поведение злодеев: ходьба по сетке, зрение, слух
export class Mon {
  constructor(o = {}) { Object.assign(this, { r: .4, v: 0, vT: 0, turn: 5, eyeH: 1.5, view: 13, ang: 1.05 }, o); this.pos = V3(); this.yaw = 0; this.st = 'off'; this.path = null; this.t = 0; this.st_t = 0; }
  set(st) { if (this.st !== st) { this.st = st; this.st_t = 0; } return this; }
  place(p, yaw = this.yaw) { this.pos.copy(p); this.yaw = yaw; this.path = null; this.v = 0; return this; }
  eye() { return V3(this.pos.x, this.pos.y + this.eyeH, this.pos.z); }
  dist() { return Math.hypot(P.pos.x - this.pos.x, P.pos.z - this.pos.z); }
  sees(k = 1) { if (P.dead || W.cur === 'lift') return false; const d = this.dist(); if (d > this.view * k) return false; const a = Math.atan2(P.pos.x - this.pos.x, P.pos.z - this.pos.z); if (d > 1.6 && Math.abs(angDiff(this.yaw, a)) > this.ang) return false; return los(this.eye(), eyePos()); }
  go(p, v) { this.goal = p.clone(); this.vT = v; this.path = this.nav ? this.nav.path(this.pos, p) : [p.clone()]; this.rp = .4; return !!this.path; }
  stop() { this.path = null; this.vT = 0; }
  get done() { return !this.path; }
  chase(p, v, dt) { this.rp = (this.rp || 0) - dt; this.vT = v; if (this.rp <= 0 || !this.path) { this.rp = .25; const d = this.dist(); if (d < 2.2 && los(this.eye(), eyePos())) this.path = [p.clone()]; else this.path = this.nav ? this.nav.path(this.pos, p) : [p.clone()]; } }
  move(dt) { this.t += dt; this.st_t += dt; let on = false; if (this.path && this.path.length) { const q = this.path[0], dx = q.x - this.pos.x, dz = q.z - this.pos.z, d = Math.hypot(dx, dz); if (d < (this.path.length > 1 ? .35 : .08)) { this.path.shift(); if (!this.path.length) this.path = null; on = !!this.path; } else { on = true; const a = Math.atan2(dx, dz), df = angDiff(this.yaw, a); this.yaw += clamp(df * 6, -this.turn, this.turn) * dt; const al = lerp(.12, 1, Math.max(0, Math.cos(df))); this.v = damp(this.v, this.vT * al, this.acc || 4, dt); const m = Math.min(d, this.v * dt); this.pos.x += dx / d * m; this.pos.z += dz / d * m; } } if (!on) this.v = damp(this.v, 0, 8, dt); }
  face(p, dt, k = 6) { this.yaw += angDiff(this.yaw, Math.atan2(p.x - this.pos.x, p.z - this.pos.z)) * (1 - Math.exp(-k * dt)); }
}
