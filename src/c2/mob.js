// Общее для злодеев на костях: модель, крепление деталей, юбка-колокол на пружине, болтающая челюсть.
import { THREE, V3, W, S, X, P, clamp, lerp, damp, noise1, act, Arms, Mon, glowM, floorAt, angDiff } from './stage.js';
import { rig, skinMat } from '../body.js';
const ax = V3(), tv = V3();
export class Mob extends Mon {
  constructor(file, o = {}, over = {}) {
    super(o); const a = this.a = act(file + (o.id || ''), 0, 0, 1.2, { min: o.min ?? .012, ...(o.zone ? { zone: o.zone } : {}) }); a.at = V3(0, 1.2, 0); const r = rig(W.models[file], a, { [file]: skinMat(a, file), ...over }); this.g = r.g; this.b = r.b; this.meshes = r.meshes; a.obj.add(r.g); r.g.updateMatrixWorld(true); this.talk = null; this.jaw = 0; this.jawT = 0; this.T = Math.random() * 9; this.y = 0;
    if (this.b.foreL && this.b.handL) this.arms = new Arms(r.g, r.b); this.aw = { L: 0, R: 0 }; this.at_ = { L: null, R: null }; this.ap = { L: V3(), R: V3() };
  }
  att(bone, ...names) { for (const n of names) { const o = this.g.getObjectByName(n); if (o) this.b[bone].attach(o); else console.error('нет детали', n); } }
  get vis() { return this.a.obj.visible; } set vis(v) { this.a.obj.visible = v; if (this.light) this.light.visible = v; }
  bone(n, out = V3()) { return this.b[n].getWorldPosition(out); }
  local(x, y, z) { return this.g.localToWorld(V3(x, y, z)); }
  hand(s, p) { this.at_[s] = p; } // p — точка мира, функция или null
  doArms(dt, k = 6) { for (const s of ['L', 'R']) { const p = this.at_[s]; this.aw[s] = damp(this.aw[s], p ? 1 : 0, 5, dt); if (p) { tv.copy(typeof p === 'function' ? p() : p); if (this.aw[s] < .05) this.ap[s].copy(tv); else this.ap[s].lerp(tv, 1 - Math.exp(-k * dt)); } if (this.aw[s] > .01) this.arms.reach(s, { p: this.ap[s], pole: this.pole && this.pole[s] }, this.aw[s]); } }
  doJaw(dt, open = .32) { const h = this.talk; if (h && h.done) this.talk = null; const on = h && !h.done && h.at != null; this.jaw = damp(this.jaw, on ? clamp(.10 + .24 * noise1(this.T * 9) + .14 * noise1(this.T * 23), 0, .42) * open / .32 : this.jawT, 20, dt); if (this.b.jaw) this.b.jaw.rotation.x = this.jaw; }
  ground(dt, k = 10) { const f = floorAt(this.pos.x, this.pos.z, this.pos.y + .4, .5); if (f > -50) this.pos.y = damp(this.pos.y, f, k, dt); }
  root() { this.g.position.copy(this.pos); this.g.position.y += this.y; this.g.rotation.set(0, this.yaw, 0); this.a.at.copy(this.pos).y += 1.2; }
}
// n костей по кругу, 0 — спереди: s — куда отстаёт подол, flare — раскрытие зонтом
export class Skirt { constructor(b, n, pre = 'sk') { this.b = []; for (let i = 0; i < n; i++) this.b.push([b[pre + i], 2 * Math.PI * i / n]); this.s = V3(); this.v = V3(); this.pv = V3(); this.pp = null; this.flare = 0; this.fT = 0; this.k = 34; this.c = 4.2; this.gain = .085; this.wob = .02; }
  update(dt, pos, yaw, t) { if (dt <= 0) return; if (!this.pp) { this.pp = pos.clone(); this.py = yaw; } const vx = (pos.x - this.pp.x) / dt, vz = (pos.z - this.pp.z) / dt; this.pp.copy(pos); if (Math.hypot(vx, vz) < 12) { const ax_ = (vx - this.pv.x), az_ = (vz - this.pv.z); this.pv.set(vx, 0, vz); this.v.x -= ax_ * this.gain * 9; this.v.z -= az_ * this.gain * 9; this.s.x = damp(this.s.x, -vx * this.gain, .0, dt); this.tx = -vx * this.gain; this.tz = -vz * this.gain; }
    this.v.x += (((this.tx || 0) - this.s.x) * this.k - this.v.x * this.c) * dt; this.v.z += (((this.tz || 0) - this.s.z) * this.k - this.v.z * this.c) * dt; this.s.x = clamp(this.s.x + this.v.x * dt, -.6, .6); this.s.z = clamp(this.s.z + this.v.z * dt, -.6, .6); this.flare = damp(this.flare, this.fT, 7, dt); const w = angDiff(this.py, yaw) / dt; this.py = yaw; this.tw = damp(this.tw || 0, clamp(w * .05, -.25, .25), 6, dt);
    const c = Math.cos(yaw), n = Math.sin(yaw), lx = this.s.x * c - this.s.z * n, lz = this.s.x * n + this.s.z * c; for (const [b, a] of this.b) { const f = this.flare + Math.abs(this.tw) * .5 + Math.sin(t * 1.7 + a * 2) * this.wob, dx = lx + Math.sin(a) * f - Math.cos(a) * this.tw, dz = lz + Math.cos(a) * f + Math.sin(a) * this.tw, l = Math.hypot(dx, dz); if (l < 1e-4) { b.quaternion.identity(); continue; } b.quaternion.setFromAxisAngle(ax.set(-dz / l, 0, dx / l), l); } }
}
export const lookAng = (m, p, h) => { const dx = p.x - m.pos.x, dz = p.z - m.pos.z; return [angDiff(m.yaw, Math.atan2(dx, dz)), Math.atan2(p.y - (m.pos.y + h), Math.hypot(dx, dz))]; };
