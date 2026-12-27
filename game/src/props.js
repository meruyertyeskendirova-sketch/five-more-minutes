import { THREE, V3, B3, G, tex, clamp, lerp, damp, ease, rr } from './core.js';
import { W, Actor, addColB, matParams, patch } from './world.js';
import { play } from './audio.js';
export const D = { doors: {}, panels: [], tvs: [], anim: new Set(), act: {} };
const rad = d => d * Math.PI / 180;
export function actor(name, o) { const a = new Actor(o); D.act[name] = a; W.scene.add(a.obj); a.slow = true; return a; }
export function prop(a, n, p, yaw = 0, o = {}) { const q = new THREE.Group(); for (const k of [n].flat()) { const m = (W.models.props.scene.getObjectByName(k) || W.models.props2.scene.getObjectByName(k)).clone(true); m.position.set(0, 0, 0); q.add(m); } const g = new THREE.Group(); g.add(q); a.dress(g, o.over || {}); g.position.copy(p); g.rotation.y = rad(yaw); if (o.s) g.scale.setScalar(o.s); g.userData.m = q; a.obj.add(g); return g; }
const Lerp = (dur, f, e = ease) => new Promise(r => { let t = 0; const q = dt => { t += dt / dur; f(e(clamp(t))); if (t >= 1) { D.anim.delete(q); r(); } }; q.kill = () => D.anim.delete(q); D.anim.add(q); }); export const tween = Lerp;
// створка на петле: closed/open — углы, коллайдер убирается при открытии
export class Door {
  constructor(id, leaves, col, o = {}) { this.id = id; this.l = leaves; this.o = o; this.v = 0; this.open_ = false; this.col = col ? addColB(...col, o.tag || 'door', '') : null; if (this.col) this.col.door = id; D.doors[id] = this; this.set(0); }
  set(v) { this.v = v; for (const [g, a, b] of this.l) g.rotation.y = rad(lerp(a, b, v)); }
  open(dur = 1.1, snd = 'door_open') { if (this.open_) return; this.open_ = true; const v0 = this.v; if (snd) play(snd, { pos: this.l[0][0].getWorldPosition(V3()).add(V3(0, 1.2, 0)), vol: .9 }); if (this.col) this.col.on = false; if (this.tw) this.tw.kill?.(); return Lerp(dur, k => this.open_ && this.set(lerp(v0, 1, k))); }
  close(dur = .5, snd = 'door_close') { if (!this.open_) return; this.open_ = false; const v0 = this.v; if (snd) play(snd, { pos: this.l[0][0].getWorldPosition(V3()).add(V3(0, 1.2, 0)), vol: 1 }); if (this.col) this.col.on = true; return Lerp(dur, k => !this.open_ && this.set(lerp(v0, 0, k)), t => t * t); }
  snap(o) { this.open_ = !!o; this.set(o ? 1 : 0); if (this.col) this.col.on = !o; }
}
export class Gate { // решётка-гармошка (сдвигается) или ставня (вверх)
  constructor(id, f, col, o = {}) { this.id = id; this.f = f; this.gate = true; this.v = 0; this.open_ = false; this.o = o; this.cols = col.map(c => addColB(...c)); D.doors[id] = this; f(0); }
  to(v, dur = 2.2, snd = 'shutter', p) { const v0 = this.v; this.open_ = v > .5; if (snd) play(snd, { pos: p || this.o.p, vol: 1, ref: 4 }); if (v < .5) for (const c of this.cols) c.on = true; else if (this.o.early) for (const c of this.cols) c.on = false; return Lerp(dur, k => { this.v = lerp(v0, v, k); this.f(this.v); if (k >= 1) for (const c of this.cols) c.on = v < .5; }); }
  open(d, s) { return this.open_ ? null : this.to(1, d, s); } close(d, s) { return this.open_ ? this.to(0, d, s) : null; }
  snap(o) { this.v = o ? 1 : 0; this.open_ = !!o; this.f(this.v); for (const c of this.cols) c.on = !o; }
}
export function shutterMesh(a, w, h, p, yaw) { // ставня, уходящая вверх
  const g = new THREE.PlaneGeometry(w, h), m = new THREE.Mesh(g, a.mat('shutter', { vertexColors: false, side: THREE.DoubleSide })); m.position.copy(p); m.rotation.y = rad(yaw); m.castShadow = m.receiveShadow = true; a.obj.add(m); const P_ = g.attributes.position, U = g.attributes.uv, f = v => { const b = h * v * .96; for (let i = 0; i < 4; i++) { const top = i < 2, x = i % 2 ? w / 2 : -w / 2; P_.setXYZ(i, x, top ? h : b, 0); U.setXY(i, (x + w / 2) / .64, (top ? h - b : 0) / .64); } P_.needsUpdate = U.needsUpdate = true; g.computeBoundingSphere(); }; f(0);
  const bar = new THREE.Mesh(new THREE.BoxGeometry(w, .09, .07), a.mat('metal', { vertexColors: false, color: 0x8a8d90 })); m.add(bar); return v => { f(v); bar.position.y = h * v * .96 + .045; };
}
// светящаяся табличка-холст
export class Panel {
  constructor(p, yaw, w, h, cw, ch, o = {}) { const c = this.c = document.createElement('canvas'); c.width = cw; c.height = ch; this.x = c.getContext('2d'); this.t = new THREE.CanvasTexture(c); this.t.colorSpace = THREE.SRGBColorSpace; this.t.anisotropy = 4; this.k = o.k ?? 1; this.m = new THREE.MeshBasicMaterial({ map: this.t, fog: false, transparent: !!o.alpha, side: o.side || THREE.FrontSide }); this.m.color.setScalar(this.k); if (o.mesh) { this.mesh = o.mesh; this.mesh.material = this.m; if (p) { this.mesh.position.copy(p); this.mesh.rotation.y = rad(yaw); W.scene.add(this.mesh); } } else { this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(w, h), this.m); this.mesh.position.copy(p); this.mesh.rotation.y = rad(yaw); (o.parent || W.scene).add(this.mesh); } this.w = cw; this.h = ch; D.panels.push(this); }
  draw(f) { this.f = f; const x = this.x; x.save(); f(x, this.w, this.h); x.restore(); this.t.needsUpdate = true; return this; } bright(k) { this.k = k; }
}
export const F = { mono: (s, b = 700) => `${b} ${s}px Check, monospace`, sans: (s, b = 800) => `${b} ${s}px Inter, sans-serif` };
export function lcdText(p, lines, o = {}) { p.draw((x, w, h) => { x.fillStyle = o.bg || '#07130c'; x.fillRect(0, 0, w, h); x.fillStyle = o.fg || '#7dffa8'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.shadowColor = o.fg || '#7dffa8'; x.shadowBlur = o.glow ?? 10; lines.forEach((l, i) => { let s = o.size || h / (lines.length + .7); x.font = F.mono(s); while (x.measureText(l).width > w * .93 && s > 8) { s -= 2; x.font = F.mono(s); } x.fillText(l, w / 2, h * (i + .5 + .2 * (1 - 1 / lines.length)) / (lines.length + .4 * (1 - 1 / lines.length))); }); }); }
// семисегментные цифры
const SG = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', '-': 'g', ' ': '' };
export function seg7(x, s, x0, y0, w, h, col, dim) { const t = h * .11, S = { a: [t, 0, w - 2 * t, t], g: [t, h / 2 - t / 2, w - 2 * t, t], d: [t, h - t, w - 2 * t, t], f: [0, t, t, h / 2 - 1.5 * t], b: [w - t, t, t, h / 2 - 1.5 * t], e: [0, h / 2 + t / 2, t, h / 2 - 1.5 * t], c: [w - t, h / 2 + t / 2, t, h / 2 - 1.5 * t] }; [...s].forEach((c, i) => { for (const k in S) { const on = (SG[c] || '').includes(k); x.fillStyle = on ? col : dim; x.shadowColor = col; x.shadowBlur = on ? h * .12 : 0; const r = S[k]; x.fillRect(x0 + i * w * 1.32 + r[0], y0 + r[1], r[2], r[3]); } }); x.shadowBlur = 0; }
export function updateProps(dt, eye) { const pe = 1.5 / G.exposure; for (const p of D.panels) p.m.color.setScalar(p.k * pe); for (const q of [...D.anim]) q(dt); updateProps.n = (updateProps.n || 0) + 1; let i = 0; for (const a of W.actors) { if (!a.slow) continue; if ((i++ + updateProps.n) % 6 === 0) a.update(dt * 6, a.at); } }
