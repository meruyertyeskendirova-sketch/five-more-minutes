import { THREE, V3, clamp, noise1, rr } from './core.js';
import { W } from './world.js';
import { rig, skinMat, Biped, Cane } from './body.js';
import { play } from './audio.js';
// Ладов: старик с тростью и ящиком лекарства. Ходит сам, говорит, наклоняется.
export class Ladov {
  constructor(a, quiet) {
    this.a = a; const root = this.root = new THREE.Group(); a.obj.add(root); const o = { vertexColors: true }, over = { ladov: skinMat(a, 'ladov'), e: a.mat('plastic', { ...o, roughness: .07 }, 'eye'), chrome: a.mat('chrome'), glass: a.mat('plastic', { vertexColors: false, color: 0xdfe8ee, transparent: true, opacity: .16, roughness: .03, depthWrite: false, gl: 1 }, 'lens'), metal: a.mat('metal'), plastic: a.mat('plastic') };
    const r = rig(W.models.ladov, a, over); root.add(r.g); this.g = r.g; const b = this.b = r.b, N = n => r.g.getObjectByName(n); r.g.updateMatrixWorld(true); for (const n of ['ladov_eyes', 'ladov_glasses']) b.head.attach(N(n)); this.box = N('ladov_case'); b.handL.attach(this.box); this.bq = this.box.quaternion.clone(); this.bp0 = this.box.position.clone(); this.held = true; N('ladov_glasses').traverse(m => { if (m.isMesh) m.castShadow = false; });
    this.bp = new Biped(r.g, b, { step: .40, lift: .050, stoop: .17, sway: .030, elbow: .10, armSw: .13, turn: 1.5, crouch: .030, bob: .014, toe: .16 }); this.cane = new Cane(this.bp, N('ladov_cane')); this.say = null; this.sw = 0; this.sv = 0; this.fl = 0;
    if (!quiet) { this.bp.onStep = (s, p) => play((p.z > 28.2 ? 'st_snow' : 'st_tile') + (1 + Math.floor(rr(0, 3.99))), { vol: .50, rate: .80, rev: 1, pos: p.clone() }); this.cane.onTap = p => play('cane' + (1 + Math.floor(rr(0, 2.99))), { vol: .7, rev: 1.1, pos: p.clone() }); }
  }
  get pos() { return this.bp.pos; } place(p, yaw) { this.bp.place(p, yaw); this.bp.yawT = null; this.bp.yawEnd = null; this.cane.first = true; return this; }
  walk(...a) { this.bp.walk(...a); return this; }
  update(dt) { // рот двигается, пока звучит реплика; ящик висит отвесно и чуть раскачивается
    const p = this.bp, h = this.say; if (h && h.done) this.say = null; const on = h && !h.done && h.at != null && h.sub.some(l => { const x = this.clock() - h.at; return x >= l[0] && x < l[1] - .15; }); p.jawT = on ? clamp(.12 + .20 * noise1(p.t * 11) + .10 * noise1(p.t * 27), 0, .30) : 0; p.update(dt); this.cane.update(dt);
    const acc = (p.v - this.fl) / Math.max(dt, .001); this.fl = p.v; this.sv += (-this.sw * 22 - this.sv * 2.2 - acc * .35 + Math.sin(p.f.R.sw ? p.f.R.k * 3.1 : 0) * p.v * .9) * dt; this.sw += this.sv * dt; p.g.updateMatrixWorld(true); const q = this._q ||= new THREE.Quaternion(), e = this._e ||= new THREE.Euler(); this.b.handL.getWorldQuaternion(q).invert(); e.set(-this.sw, p.yaw, 0, 'YXZ'); if (this.held) this.box.quaternion.copy(q).multiply((this._t ||= new THREE.Quaternion()).setFromEuler(e)); this.a.at ||= V3(); this.a.at.copy(p.pos).y += 1.2;
  }
  dropCase(p) { this.root.add(this.box); this.box.position.copy(p).y += .355; this.box.rotation.set(0, .5, 0); this.box.scale.setScalar(1); this.held = false; } takeCase() { this.b.handL.add(this.box); this.box.position.copy(this.bp0); this.box.quaternion.copy(this.bq); this.held = true; }
  clock() { return 0; }
}
