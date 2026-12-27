// Этаж 1999: «Эдем» за три минуты до полуночи. Все застыли, двигается только тот, кто вышел из лифта. И мальчик у автомата.
import { THREE, V3, B3, W, P, D, S, X, LV, G, clamp, lerp, damp, ease, angDiff, noise1, rr, rad, SAFE, wait, until, say, sayw, play, music, act, tween, F, U, trig, scn, obj, bx, by, mk, decal, canvasTex, noteAt, addColB, scene, shake, lookDir, piece } from './stage.js';
import { NOTES, WHERE, GOODS } from './data2.js';
import { Mirror, drawMirrors, dropMirrors, only } from './mirror.js';
import { pieceOf } from './frost.js';
import { faceOf } from './abon.js';
import { ending } from './end.js';
const PI = Math.PI, CLK = B3(0, 24.9, 5.62), HEAD = V3(0, .095, .012), va = V3(), vb = V3(), ROWS = [2.6, 6.8, 11.0, 15.2, 19.4];
let men = [], clk = null, conf = null, claw = null, boy = null, ref = null, mir = null, muz = null, roll = 0, turn = 0, gone_ = false;
// ==================================================================== глаза: пару шаров делим пополам, каждый вращается в своей глазнице
const half = (m, s) => { const g = m.geometry, p = g.attributes.position, ix = g.index.array, l = [], b = new THREE.Box3(), c = V3(); for (let i = 0; i < ix.length; i += 3) if (p.getX(ix[i]) * s > 0) l.push(ix[i], ix[i + 1], ix[i + 2]); for (const i of l) b.expandByPoint(va.fromBufferAttribute(p, i)); b.getCenter(c); const n = new THREE.BufferGeometry(); for (const k in g.attributes) n.setAttribute(k, g.attributes[k]); n.setIndex(l); const o = new THREE.Mesh(n, m.material), q = new THREE.Group(); o.position.copy(c).negate(); q.position.copy(c); q.rotation.order = 'YXZ'; q.add(o); return q; };
const balls = root => { let m = null; root.traverse(o => { if (o.isMesh && (!m || o.geometry.index.count > m.geometry.index.count)) m = o; }); const L_ = [half(m, 1), half(m, -1)], par = m.parent; for (const q of L_) { q.position.add(m.position); par.add(q); } par.remove(m); return { x: 0, y: 0, to(hd, p, dt, k = 6, lx = .30, ly = .44) { va.copy(p); hd.worldToLocal(va); va.y -= .097; const z = Math.max(.02, va.z), y = clamp(Math.atan2(va.x, z), -ly, ly), x = clamp(-Math.atan2(va.y, Math.hypot(va.x, z)), -lx, lx); this.x = damp(this.x, x, k, dt); this.y = damp(this.y, y, k, dt); for (const q of L_) q.rotation.set(this.x, this.y, 0); } }; };
// ==================================================================== люди: [x, y, тело, голова, цвет, поворот от часов, тон лица]
const PPL = [
  [-1.65, 3.5, 0, 1, '#9fb0cc', 5], [1.55, 4.3, 1, 0, '#ffffff', -4], [3.2, 3.2, 4, 4, '#d8c0a0', 6], [-3.35, 4.7, 2, 2, '#c8d0ff', -8], [.10, 6.5, 7, 3, '#e0b890', 0], [.62, 6.42, 8, 7, '#ffffff', 0], [-2.3, 7.1, 5, 5, '#ffffff', 4], [3.45, 7.0, 6, 6, '#d8d4c4', 12],
  [1.75, 9.1, 3, 3, '#ffffff', -3], [-.95, 9.9, 9, 5, '#ffffff', 5], [-3.3, 9.5, 0, 6, '#b89a80', 3], [4.0, 10.1, 4, 2, '#a8b4c8', -6], [.70, 11.2, 1, 5, '#8fb0a0', 6], [-2.35, 12.3, 6, 1, '#b8a890', -5], [2.65, 12.6, 5, 0, '#a8d0d8', -2], [4.6, 13.7, 2, 4, '#e8c8b0', 8], [-.05, 13.9, 3, 3, '#e0a070', 2], [-1.75, 15.2, 4, 4, '#c0a0b8', -7], [1.85, 15.5, 0, 1, '#a8a49a', 5],
  [-3.7, 16.6, 1, 2, '#d8c078', 3], [3.6, 16.9, 7, 6, '#90a0b0', -4], [4.12, 16.82, 9, 7, '#ffc080', -4], [-.55, 17.7, 8, 5, '#90c8a0', 4], [-2.5, 18.9, 3, 3, '#a0a8c8', 6], [2.45, 18.9, 5, 5, '#ffb0c0', -6], [-4.7, 19.7, 6, 6, '#c8c0b0', 9], [4.75, 19.6, 0, 1, '#88a890', -9], [-3.0, 21.4, 2, 2, '#c8a8a0', 10], [3.1, 21.5, 4, 0, '#b8c8b0', -12],
];
const SAY = ['Ждёт полночь. Осталось три минуты', 'Моргнёт в двухтысячном', 'Улыбается с 23:55', 'Дома остыл оливье', 'Загадывает желание. Уже 27 лет', 'Снимает. Плёнка кончилась', 'Не дышит. Не жалуется', 'Обещал вернуться к полуночи'];
class Man {
  constructor(i, [x, y, k, h, col, dy, tone]) {
    const kid = this.kid = k > 7, a = this.a = act('fk' + i, x, y, kid ? .8 : 1.2, { min: .012 }), g = this.g = new THREE.Group(), hd = this.h = new THREE.Group(); this.i = i; this.p = B3(x, y, 0); this.hy = kid ? 1.075 : 1.56; this.o = [x, y, rad(dy)]; this.y0 = Math.atan2(CLK.x - this.p.x, CLK.z - this.p.z) + rad(dy); g.position.copy(this.p); g.rotation.y = this.y0; if (!kid) g.scale.setScalar(.965 + (i * 37 % 10) * .007); a.obj.add(g);
    g.add(piece(a, 'folk', 'fk_b' + k, { cloth: ['cloth', { color: new THREE.Color(col).multiplyScalar(1.7), vertexColors: true }, 't' + col] })); hd.rotation.order = 'YXZ'; hd.position.set(0, this.hy, -.010); g.add(hd); hd.add(pieceOf(a, 'folk', ['h' + h], ['#ffffff', '#fff0e4', '#f0e2d8'][i % 3])); const e = piece(a, 'folk', 'fk_e' + h); e.position.copy(HEAD); hd.add(e); this.ey = balls(e); g.updateMatrixWorld(true); this.q = this.to(CLK); this.q.y += rr(-.06, .06); this.q.z = rr(-.05, .05); this.set(); this.un = 0; this.tw = 0;
    addColB(x - .19, y - .16, 0, x + .19, y + .16, kid ? 1.2 : 1.8, 'folk'); scn(() => this.eye(vb), .30, kid ? ['РЕБЁНОК', 'не продаётся', SAY[(i * 3) % 8]] : [['ПОКУПАТЕЛЬНИЦА', 'ПОКУПАТЕЛЬ', 'ПОКУПАТЕЛЬНИЦА', 'ПОКУПАТЕЛЬ', 'ПОКУПАТЕЛЬНИЦА', 'ПОКУПАТЕЛЬНИЦА', 'ПОКУПАТЕЛЬ'][h], '0,00 ₽', SAY[(i * 3) % 8]], { d: 3.4 });
  }
  eye(o = V3()) { return o.copy(this.p).setY((this.hy + .10) * this.g.scale.y); }
  // повороты головы, чтобы смотреть в точку
  to(p, ly = 1.38) { const e = this.eye(), dx = p.x - e.x, dz = p.z - e.z; return { y: clamp(angDiff(this.y0, Math.atan2(dx, dz)), -ly, ly), x: clamp(-Math.atan2(p.y - e.y, Math.hypot(dx, dz)), -.56, .42), z: 0 }; }
  set() { this.h.rotation.set(this.q.x, this.q.y, this.q.z); }
  update(dt, cam, look) {
    const e = this.eye(va), d = e.distanceTo(cam), v = va.sub(cam).divideScalar(Math.max(.01, d)).dot(look), near = d < 5.2 || turn > 0;
    if (turn > 0) { if (this.t1 == null) { this.a0 = { ...this.q }; this.a1 = this.to(cam); this.a1.z = rr(-.16, .16); this.t1 = 0; this.dl = d * .012 + rr(0, .06); } this.t1 += dt; const k = ease(clamp((this.t1 - this.dl) / .34)); for (const c of ['x', 'y', 'z']) this.q[c] = lerp(this.a0[c], this.a1[c], k); this.set(); }
    else if (v > .50 || d < .5) this.un = 0; else if ((this.un += dt) > .20 && by() > -this.p.z - .4) { this.q = this.to(cam); this.q.z = Math.sin(this.i * 7.3) * .10; this.set(); }
    if (d < 9 || turn > 0) this.ey.to(this.h, near ? cam : CLK, dt, near ? 7 : 3);
  }
  // переставить: тело лицом к точке T
  move(x, y, T, d = 0) { this.p = B3(x, y, 0); this.y0 = Math.atan2(T.x - this.p.x, T.z - this.p.z) + d; this.g.position.copy(this.p); this.g.rotation.y = this.y0; }
  reset() { this.move(this.o[0], this.o[1], CLK, this.o[2]); this.a.gain = 1; this.t1 = null; this.un = 0; this.q = this.to(CLK); this.q.z = 0; this.set(); }
}
// пока вы смотрели в стекло, все подошли: дети впереди, взрослые рядами
const crowdUp = C => { const L_ = [...men].sort((a, b) => b.kid - a.kid), RW = [[4, 1.30, 27], [5, 1.85, 35], [6, 2.45, 39], [7, 3.10, 40], [9, 3.85, 42]]; let i = 0; for (const [n, d, w] of RW) for (let j = 0; j < n && i < L_.length; j++, i++) { const m = L_[i], q = rad(n > 1 ? lerp(-w, w, j / (n - 1)) : 0) + rr(-.03, .03), e = d + rr(-.10, .10); m.move(C.x + Math.sin(q) * e, -C.z - Math.cos(q) * e, C, rr(-.12, .12)); m.t1 = null; m.q = { x: -.42 + rr(-.10, .06), y: clamp(rr(-.8, .8), -.7, .7), z: rr(-.10, .10) }; m.set(); m.a.gain = 2.6; } };
// ==================================================================== часы: секундная стрелка бьётся на одном месте
class Clock {
  constructor() {
    const a = act('clk', 0, 24.6, 5.4, { min: .1 }), g = this.g = new THREE.Group(); g.position.copy(mk('clk').pos).add(V3(0, 0, .03)); a.obj.add(g);
    const t = canvasTex(640, 640, (x, w) => { const c = w / 2; x.fillStyle = '#f4ead0'; x.beginPath(); x.arc(c, c, c - 2, 0, 7); x.fill(); const r = x.createRadialGradient(c, c, 60, c, c, c); r.addColorStop(0, 'rgba(255,255,255,.4)'); r.addColorStop(.8, 'rgba(210,170,110,.10)'); r.addColorStop(1, 'rgba(120,70,20,.42)'); x.fillStyle = r; x.beginPath(); x.arc(c, c, c - 2, 0, 7); x.fill(); x.fillStyle = '#2a1a10'; for (let i = 0; i < 60; i++) { x.save(); x.translate(c, c); x.rotate(i * PI / 30); const b = i % 5 === 0; x.fillRect(b ? -6 : -2, -c + 16, b ? 12 : 4, b ? 34 : 16); x.restore(); } x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = F.sans(66, 700); for (let i = 1; i <= 12; i++) { const q = i * PI / 6; x.fillText(i, c + Math.sin(q) * c * .70, c - Math.cos(q) * c * .70 + 4); } x.font = F.sans(30, 700); x.fillStyle = '#8a2a20'; x.fillText('ЭДЕМ', c, c + 96); }, true);
    this.m = new THREE.MeshBasicMaterial({ map: t }); g.add(new THREE.Mesh(new THREE.CircleGeometry(.665, 56), this.m)); this.dk = new THREE.MeshBasicMaterial({ color: 0x20130b }); this.rd = new THREE.MeshBasicMaterial({ color: 0xa8281c }); const H = (m, w, l, z, b) => { const q = new THREE.BoxGeometry(w, l + b, .008); q.translate(0, (l - b) / 2, z); const o = new THREE.Mesh(q, m); g.add(o); return o; }; this.h = H(this.dk, .046, .33, .012, .07); this.mi = H(this.dk, .032, .50, .024, .09); this.s = H(this.rd, .012, .54, .036, .13); const c = new THREE.Mesh(new THREE.CylinderGeometry(.030, .030, .05, 20), this.dk); c.rotation.x = PI / 2; c.position.z = .02; g.add(c); this.lum = 1; this.set(23, 57); this.sc = 58; this.go = true; this.tk = 0;
  }
  set(h, m) { this.hh = h; this.mm = m; this.h.rotation.z = -((h % 12) + m / 60) * PI / 6; this.mi.rotation.z = -m * PI / 30; }
  update(dt) { this.tk += dt; if (this.tk > 1) { this.tk -= 1; if (this.go && W.cur !== 'lift') play('tick', { pos: this.g.position, vol: .5, ref: 5, rate: .8 }); } const j = this.go ? Math.exp(-this.tk * 9) * .9 + (this.tk < .05 ? this.tk * 6 : 0) : 0; this.s.rotation.z = -(this.sc + j) * PI / 30; const k = this.lum; this.m.color.setScalar(.72 * k); this.dk.color.setRGB(.012 * k, .007 * k, .004 * k); }
}
// ==================================================================== конфетти висит в воздухе; что задел, то падает
class Confetti {
  constructor(n = 760) {
    this.n = n; const c = this.m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, toneMapped: false }), im = this.im = new THREE.InstancedMesh(new THREE.PlaneGeometry(.021, .034), c, n), C_ = ['#ffcf3a', '#e8423a', '#3a8cf0', '#4ac46a', '#f07ac0', '#f4f0e6', '#ff9a30'].map(q => new THREE.Color(q)); im.frustumCulled = false; this.L = []; this.o = new THREE.Object3D(); let i = 0; while (i < n) { const x = rr(-5.4, 5.4), y = rr(1.6, 21.9), z = .25 + 4.3 * Math.pow(Math.random(), .8); if (x < -3.7 && y > 11 && y < 13.8) continue; this.L.push({ p: B3(x, y, z), r: [rr(0, 6), rr(0, 6), rr(0, 6)], s: 0, v: 0, y0: z }); im.setColorAt(i, C_[i % 7]); i++; } W.scene.add(im); this.reset();
  }
  put(i) { const q = this.L[i], o = this.o; o.position.copy(q.p); o.rotation.set(...q.r); o.updateMatrix(); this.im.setMatrixAt(i, o.matrix); }
  reset() { this.L.forEach((q, i) => { q.s = 0; q.v = 0; q.p.y = q.y0; this.put(i); }); this.im.instanceMatrix.needsUpdate = true; this.act = []; }
  update(dt, t, k) {
    this.m.color.setScalar(.55 * k); this.im.visible = W.cur !== 'lift' || X.lift.v > .02; const p = P.pos; if (P.vel.lengthSq() > .05) for (let i = 0; i < this.n; i++) { const q = this.L[i]; if (q.s) continue; const dx = q.p.x - p.x, dz = q.p.z - p.z; if (dx * dx + dz * dz < .24 && q.p.y < 1.95) { q.s = 1; q.v = .1; q.f = i; this.act.push(i); } }
    if (!this.act.length) return; for (let j = this.act.length - 1; j >= 0; j--) { const i = this.act[j], q = this.L[i]; q.v = Math.min(.85, q.v + dt * 1.6); q.p.y -= q.v * dt; q.p.x += Math.sin(t * 5 + i) * .22 * dt; q.p.z += Math.cos(t * 4.3 + i * 2) * .22 * dt; q.r[0] += dt * 5; q.r[1] += dt * 3; if (q.p.y < .012) { q.p.y = .008 + (i % 9) * .0005; q.r = [PI / 2, 0, q.r[2]]; q.s = 2; this.act.splice(j, 1); } this.put(i); } this.im.instanceMatrix.needsUpdate = true;
  }
}
// ==================================================================== клешня: мальчик ловит, клешня роняет
class Grab {
  constructor() {
    const a = this.a = act('claw', 0, 23.2, 1.6, { gain: 1.2, min: .02 }), r = this.r = new THREE.Group(); r.position.copy(B3(0, 23.2, 0)); a.obj.add(r); this.hub = piece(a, 'props', 'cl_hub'); r.add(this.hub); this.pr = [0, 1, 2].map(i => { const h = new THREE.Group(); h.rotation.y = i * 2.0944 + .5; const p = piece(a, 'props', 'cl_prong'); p.position.set(.03, -.02, 0); h.add(p); this.hub.add(h); return p; });
    const cg = new THREE.CylinderGeometry(.006, .006, 1, 6); cg.translate(0, .5, 0); const m = a.mat('metal', { vertexColors: false, color: 0x888888 }); this.cab = new THREE.Mesh(cg, m); r.add(this.cab); this.rail = new THREE.Mesh(new THREE.BoxGeometry(1.24, .03, .05), m); r.add(this.rail); this.reset();
  }
  reset() { this.x = -.1; this.z = .1; this.y = 2.12; this.op = 1; this.st = 'go'; this.t = 0; this.tx = .3; this.tz = -.1; this.n = 0; this.man = false; this.vx = 0; }
  pos() { return this.r.localToWorld(V3(this.x, this.y - .1, this.z)); }
  update(dt, t) {
    const px = this.x, pz = this.z, snd = (n, v, r_) => W.cur !== 'lift' && play(n, { pos: this.r.position.clone().setY(1.6), vol: v, ref: 4, rate: r_ }); this.t += dt; if (!this.man) {
      if (this.st === 'go') { const dx = this.tx - this.x, dz = this.tz - this.z, l = Math.hypot(dx, dz), s = .36 * dt; if (l > s) { this.x += dx / l * s; this.z += dz / l * s; } else if (this.n < 2) { this.n++; this.tx = rr(-.42, .42); this.tz = rr(-.36, .36); } else if (this.t > .5) { this.st = 'down'; this.t = 0; this.n = 0; snd('ui', .6); } }
      else if (this.st === 'down') { this.y = Math.max(1.36, this.y - dt * .9); if (this.y <= 1.36) { this.st = 'grip'; this.t = 0; snd('hv_squeak2', .5); } }
      else if (this.st === 'grip') { this.op = damp(this.op, .18, 8, dt); if (this.t > .7) { this.st = 'up'; this.t = 0; } }
      else if (this.st === 'up') { this.y = Math.min(2.12, this.y + dt * .55); if (this.y > 1.7) this.op = damp(this.op, .75, 5, dt); if (this.y >= 2.12) { this.st = 'sad'; this.t = 0; snd('lose', .5); } }
      else if (this.t > 1.5) { this.st = 'go'; this.t = 0; this.op = 1; this.tx = rr(-.42, .42); this.tz = rr(-.36, .36); } }
    const v = Math.hypot(this.x - px, this.z - pz) / Math.max(dt, .001); this.vx = damp(this.vx, clamp(v / .36), 9, dt); if (!this.mv && W.cur !== 'lift') this.mv = play('claw_move', { pos: this.r.position.clone().setY(1.8), vol: 0, loop: true, ref: 4 }); if (this.mv) this.mv.fade(.02 + .5 * Math.max(this.vx, this.st === 'down' || this.st === 'up' ? .7 : 0), .1);
    const sw = Math.sin(t * 5.2) * .016 * (.3 + this.vx); this.hub.position.set(this.x + sw, this.y, this.z); this.hub.rotation.set(0, 0, -sw * 2.4); for (const p of this.pr) p.rotation.z = lerp(-.22, .55, this.op); const top = V3(this.x, 2.33, this.z), d = top.clone().sub(this.hub.position).add(V3(0, -.08, 0)); this.cab.position.set(this.x + sw, this.y + .08, this.z); this.cab.scale.y = Math.max(.01, d.length()); this.cab.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); this.rail.position.set(0, 2.33, this.z);
  }
}
// ==================================================================== мальчик и тот, кого видно в стекле
const patch = () => canvasTex(256, 96, (x, w, h) => { x.fillStyle = '#efe8d2'; x.fillRect(0, 0, w, h); x.strokeStyle = '#3a4a8a'; x.lineWidth = 5; x.strokeRect(6, 6, w - 12, h - 12); x.fillStyle = '#1c2a66'; x.textAlign = 'center'; x.font = '700 40px "Marker Felt","Segoe Print","Bradley Hand",cursive'; x.fillText('Марк К.', w / 2, 44); x.font = '600 28px "Marker Felt","Segoe Print","Bradley Hand",cursive'; x.fillText('8 «Б» класс', w / 2, 78); }, true);
class Boy {
  constructor() {
    const a = this.a = act('boy', .11, 21.76, 1.2, { min: .012 }), g = this.g = new THREE.Group(); g.position.copy(B3(.11, 21.76, 0)); g.rotation.y = PI; a.obj.add(g); g.add(piece(a, 'folk', 'fk_bm')); const f = this.F = faceOf(a, 'M'); f.root.position.set(0, .4725, 0); g.add(f.root); f.h.rotation.order = 'YXZ'; this.ey = balls(f.eyes); const l = new THREE.Mesh(new THREE.PlaneGeometry(.125, .047), a.mat('plastic', { map: patch(), roughness: .8, vertexColors: false }, 'lb')); l.position.set(0, .965, -.2375); l.rotation.set(-.10, PI, 0, 'YXZ'); g.add(l); this.hx = this.hy = this.hz = 0; this.tg = null; this.ro = 0; addColB(-.24, 21.4, 0, .46, 22.1, 1.6, 'folk');
    scn(() => this.eye(), .32, ['МАЛЬЧИК, 14 ЛЕТ', 'без цены', 'В наличии: 2 шт.'], { d: 4.6 });
  }
  eye() { return this.g.localToWorld(V3(0, 1.485, .02)); }
  update(dt, t) {
    const f = this.F, h = f.h, p = this.tg ? this.tg() : claw.pos(), e = this.eye(), l = this.g.worldToLocal(p.clone()).sub(V3(0, 1.485, .02)), y = clamp(Math.atan2(l.x, Math.max(.05, l.z)), -.75, .75), x = clamp(-Math.atan2(l.y, Math.hypot(l.x, l.z)), -.5, .3), k = this.tg ? 2.2 : 5; this.hy = damp(this.hy, y * (this.hk ?? .55), k, dt); this.hx = damp(this.hx, x * .6 + .04, k, dt); this.hz = damp(this.hz, this.ro, 2.5, dt); h.rotation.set(this.hx, this.hy, this.hz); const s = this.sp; f.jaw = s && !s.done ? .02 + .17 * Math.abs(noise1(t * 8.3)) : damp(f.jaw, 0, 12, dt); f.update(dt); this.ey.to(h, p, dt, 8, .26, .38); this.g.rotation.x = -.02 + .008 * Math.sin(t * 1.3); this.g.rotation.z = .010 * Math.sin(t * 1.9);
  }
  say(id) { return this.sp = say(id, { pos: this.eye(), ref: 3.4, vol: 1.1 }); }
  reset() { this.a.gain = 1; this.tg = null; this.ro = 0; this.sp = null; this.hk = undefined; this.F.lidT = 1; }
}
class Ref { // виден только в стекле и повторяет за камерой
  constructor() { const a = act('ref', -.5, 21, 1.4, { min: .010 }), g = this.g = new THREE.Group(), h = this.h = new THREE.Group(); a.obj.add(g); g.add(piece(a, 'folk', 'fk_bz')); h.rotation.order = 'YXZ'; h.position.set(0, 1.52, -.008); h.add(pieceOf(a, 'folk', ['h8'], '#ffffff')); h.add(piece(a, 'folk', 'fk_hz')); g.add(h); only(g); g.visible = false; this.y = PI; }
  sync(cam) { const d = va.set(0, 0, -1).applyQuaternion(cam.quaternion); this.g.position.set(cam.position.x, cam.position.y - 1.635, cam.position.z + .05); this.g.rotation.y = PI + .06; this.h.rotation.set(clamp(-d.y * .6, -.3, .3), clamp(angDiff(PI, Math.atan2(d.x, d.z)), -.6, .6), -roll); }
  eye() { return this.g.localToWorld(V3(0, 1.655, .05)); }
}
// ==================================================================== этаж
LV.y99 = {
  zone: 'y99', models: ['folk', 'kids'], exp: 5.0, amb: ['amb_y99', .6], rev: [2, .30], surf: 'tile',
  get men() { return men; }, get boy() { return boy; }, get claw() { return claw; }, get clk() { return clk; }, get ref() { return ref; }, get mir() { return mir; }, get conf() { return conf; }, set turn(v) { turn = v; }, fin,
  build() {
    gone_ = false; const a = act('y99', 0, 12, 1.6); men = PPL.map((q, i) => new Man(i, q)); clk = new Clock(); conf = new Confetti(); claw = new Grab(); boy = new Boy(); ref = new Ref();
    const pn = mk('pane'); mir = new Mirror(a.obj, 1.33, 1.36, { tag: 'pane', max: 7.5, res: 640, k: .30 }); mir.m.position.copy(pn.pos).add(V3(0, 0, .004)); Object.assign(mir.m.material, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }); mir.m.renderOrder = 6; mir.u.tint.value.set(.92, .95, 1);
    const bn = mk('ban'); decal(a, bn.pos.clone().add(V3(0, 0, -.01)), 180, 5.4, .80, canvasTex(1380, 204, (x, w, h) => { const g = x.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#b3202a'); g.addColorStop(1, '#8a1420'); x.fillStyle = g; x.fillRect(0, 0, w, h); x.strokeStyle = '#f0c85a'; x.lineWidth = 8; x.strokeRect(12, 12, w - 24, h - 24); x.fillStyle = '#ffe08a'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.font = F.sans(104, 800); x.fillText('С НОВЫМ 2000 ГОДОМ!', w / 2, h / 2 + 6, w - 90); }, true));
    // листовка на прилавке и конверт на скамейке
    const lf = decal(a, B3(4.42, 5.95, 1.058), 270, .21, .29, canvasTex(210, 290, (x, w, h) => { x.fillStyle = '#f6eed8'; x.fillRect(0, 0, w, h); x.fillStyle = '#b3202a'; x.fillRect(0, 0, w, 74); x.fillStyle = '#ffe9a8'; x.textAlign = 'center'; x.font = F.sans(27, 800); x.fillText('ПОДАРОК', w / 2, 32); x.fillText('КАЖДОМУ', w / 2, 62); x.fillStyle = '#3a2a20'; x.font = F.sans(62, 800); x.fillText('5', w / 2, 142); x.font = F.sans(24, 700); x.fillText('минут', w / 2, 172); for (let i = 0; i < 5; i++) x.fillRect(26, 196 + i * 15, 158 - (i % 3) * 22, 5); }, true), { pitch: -PI / 2, roll: 0 }); lf.rotation.set(-PI / 2, 0, rad(82));
    const en = new THREE.Mesh(new THREE.BoxGeometry(.24, .006, .16), a.mat('plastic', { color: 0xd8b98a, vertexColors: false, roughness: .9 }, 'env')); en.position.copy(B3(6.12, 11.55, .478)); en.rotation.y = .35; en.castShadow = true; a.obj.add(en); const el = decal(a, en.position.clone().add(V3(0, .0045, 0)), 0, .20, .12, canvasTex(300, 180, (x, w, h) => { x.fillStyle = '#e4caa0'; x.fillRect(0, 0, w, h); x.fillStyle = '#3a2a1a'; x.font = F.sans(30, 800); x.fillText('ФОТО ЗА 5 МИНУТ', 16, 44, w - 30); x.font = F.sans(26, 600); x.fillText('Заказ № 232', 16, 88); x.fillStyle = '#b3202a'; x.font = F.sans(44, 800); x.save(); x.translate(170, 150); x.rotate(-.12); x.fillText('БРАК', 0, 0); x.restore(); }, true)); el.rotation.set(-PI / 2, 0, .35);
    noteAt('leaf', 'y_leaf', lf.position.clone(), { d: 1.9, r: .30 }); noteAt('foto', 'y_foto', en.position.clone(), { t: 'открыть конверт', d: 2.0, r: .32 });
    trig('shut', -8, 4.4, 8, 7, () => X.lift.v > .5, () => SAFE(X.lift.close(1.6))); trig('boy', -2.0, 19.35, 2.2, 21.9, () => !S.scene, () => SAFE(fin()));
  },
  heads: () => boy ? [boy.eye()] : [],
  gone() { gone_ = true; dropMirrors(); if (muz) muz.stop(.3); muz = null; if (claw.mv) claw.mv.stop(.1); X.spark.intensity = 0; X.spark.color.set(0xffe8c8); men = []; mir = boy = ref = claw = clk = conf = null; },
  reset() { const z = W.z.y99; z.setMix(1); z.kT = z.k = 1; z.gk = {}; z.fl = null; turn = 0; roll = 0; for (const m of men) m.reset(); claw.a.gain = 1.2; clk.set(23, 57); clk.go = true; clk.lum = 1; conf.reset(); claw.reset(); boy.reset(); ref.g.visible = false; mir.u.k.value = .30; P.noFlash = true; X.spark.intensity = 0; X.spark.color.set(0xffe8c8); },
  update(dt, t) {
    const z = W.z.y99, cam = P.cam.position, look = lookDir(); clk.update(dt); if (W.cur === 'lift' && X.lift.v < .01) return; for (const m of men) m.update(dt, cam, look); conf.update(dt, t, z.kNow); claw.update(dt, t); if (ref.g.visible) ref.sync(P.cam); boy.update(dt, t);
    if (muz && !S.scene) { const k = clamp((by() - 2) / 19); muz.rate(lerp(.56, .80, k)); } drawMirrors(P.cam);
  },
  RUN: {
    async y1(re) {
      U.card(re ? '' : '<small>31 декабря</small><b>1999</b>'); setTimeout(() => S.cp === 'y1' && U.card(''), 3800); music(); P.noFlash = true; muz = play('muzak', { loop: true, vol: 0, rate: .56, pos: B3(0, 12, 5), ref: 12, rev: .7 }); muz.fade(.36, 4); obj('Осмотреться', 5); await until(() => by() > 5.2 || S.t > 14); await wait(1.0); play('lose', { pos: B3(0, 23.2, 1.6), vol: .9, ref: 9 }); await wait(1.2); obj('Подойти к мальчику у автомата', 7);
    },
  },
};
// ==================================================================== последняя сцена
const vo = async (h, min) => { const t0 = S.t; await until(() => (!h || h.done) && S.t - t0 > min); };
async function fin() {
  const z = W.z.y99, g = S.gen, sp = X.spark, RC = [['r0', 'vit'], ['r1', 'big'], ['r2', 'neo1', 'g1', 'mar0', 'mar1'], ['r3', 'neo2', 'g2', 'mar2', 'arcl', 'cvl', 'cvr'], ['r4', 'g3', 'tr', 'tg', 'tb', 'ty', 'star']], off = (n, v = 0) => { z.gk[n] = v; }, LOW = B3(-.40, 21.68, 1.02), img = () => V3(P.cam.position.x, P.cam.position.y, -44.99 - P.cam.position.z); obj(''); P.noFlash = true; if (muz) muz.fade(.14, 2);
  await scene(async cam => {
    // «Сейчас, Сонь!»: спина, рюкзак, ярлычок
    let s = cam(B3(-.66, 19.95, 1.44), B3(.12, 21.9, 1.26), 1.5, 48); s.hand = .5; await wait(1.3); let q = 0; s.tick = dt => { q += dt; s.p.lerp(V3(-.44, 1.40, -20.45), Math.min(1, dt * .5)); }; await vo(boy.say('b0'), 2.4); await wait(.7);
    s = cam(B3(-.05, 21.02, 1.13), B3(.11, 21.5, .965), 0, 32); s.hand = .4; s.tick = dt => { s.p.z -= .035 * dt; }; await wait(2.3);
    // лицо
    s = cam(B3(1.20, 22.12, 1.42), B3(.10, 21.80, 1.44), 0, 32); s.hand = .4; sp.color.set(0xffe2c0); sp.position.copy(B3(.35, 22.2, 1.25)); sp.intensity = .5; s.tick = dt => { s.p.x -= .05 * dt; s.p.z -= .02 * dt; }; await wait(1.1); await vo(say('m9', { vol: 1 }), 2.8); await wait(.4);
    // стекло: за спиной мальчика кто-то стоит
    const gl = B3(-.17, 22.495, 1.585), c0 = B3(-.50, 20.62, 1.63), c1 = B3(-.50, 21.05, 1.625); s = cam(c0, gl, 0, 41); s.hand = .55; sp.intensity = 0; ref.g.visible = true; q = 0; s.tick = dt => { q += dt; s.p.lerpVectors(c0, c1, ease(clamp(q / 6))); }; { const f = P.cine; P.cine = (dt, c) => { f(dt, c); c.rotateZ(roll); }; } tween(2.2, k => { mir.u.k.value = lerp(.30, .62, k); }); music('tension', .20, 2); await wait(2.3);
    // ряды ламп гаснут от лифта к нам
    for (let i = 0; i < 5; i++) { for (const n of RC[i]) off(n); z.kT = [.80, .60, .42, .25, .10][i]; play('relay' + (1 + i % 3), { pos: B3(0, ROWS[i], 5), vol: 1.1, ref: 9, rate: .8 }); play('hit_low', { vol: .30 + i * .10, rate: 1 - i * .05 }); shake(.10 + i * .05); if (muz) muz.rate(.56 - i * .07); mir.u.k.value = lerp(.62, 1.0, (i + 1) / 5); await wait(lerp(1.05, .62, i / 4)); }
    if (muz) { muz.stop(.8); muz = null; } music(); z.fl = tt => .55 + .45 * (noise1(tt * 17) > 0); await wait(.7); z.fl = null; off('clawl'); off('clawm'); off('scr0'); for (let i = 0; i < 8; i++) off('scr' + i); z.kT = z.k = .014; play('hit_low', { vol: .9, rate: .7 }); sp.color.set(0xcfe0ff); sp.position.copy(LOW); sp.intensity = 0; await wait(.5); tween(1.6, k => { sp.intensity = 1.0 * k; }); mir.u.k.value = 1.6; boy.a.gain = 9; claw.man = true; await wait(1.9);
    // наклоняем голову — и он наклоняет
    play('heart', { vol: .7 }); await tween(1.3, k => { roll = .20 * ease(k); }, x => x); await wait(.55); play('heart', { vol: .8 }); await tween(1.5, k => { roll = lerp(.20, -.16, ease(k)); }, x => x); await wait(.35); play('gasp', { vol: .9 }); await tween(.8, k => { roll = lerp(-.16, .03, ease(k)); }, x => x); boy.tg = img; boy.hk = .35; await wait(1.7); boy.ro = .14; await wait(1.0);
    // 23:58
    sp.intensity = 0; clk.go = false; roll = 0; clk.lum = .42; s = cam(B3(.9, 19.0, 5.35), CLK, 0, 19); s.hand = .4; await wait(1.1); clk.set(23, 58); clk.sc = 0; play('tock', { vol: 1.2, rev: 1.6 }); shake(.4); await wait(1.1); const pa = say('pa2', { vol: .95, rev: 1.2 }); await vo(pa, 2.6);
    // все стоят вплотную; головы разом поворачиваются
    const C = B3(-.32, 21.40, 1.62); crowdUp(C); z.kT = z.k = .15; z.tint.set(.72, .84, 1.12); sp.color.set(0xffe6cc); sp.position.copy(B3(-.32, 21.10, .95)); sp.intensity = .55; boy.g.visible = false; s = cam(C, B3(-.32, 18.6, 1.44), 0, 47); s.hand = .7; q = 0; s.tick = dt => { q += dt; s.p.z += .04 * dt; }; await wait(1.7); turn = 1; play('sting3', { vol: .9 }); play('sh_fold', { vol: 1, rate: .7 }); shake(.8); await wait(2.3);
    // клешня останавливается над отражением
    boy.g.visible = true; z.tint.set(1, 1, 1); z.kT = z.k = .014; for (const m of men) m.a.gain = 9; claw.a.gain = 40; s = cam(c1, gl, 0, 40); s.hand = .5; { const f = P.cine; P.cine = (dt, c) => { f(dt, c); c.rotateZ(roll); }; } sp.color.set(0xcfe0ff); sp.position.copy(LOW); sp.intensity = 1.0; claw.x = .40; claw.z = .34; claw.y = 2.12; claw.op = 1; play('claw_move', { vol: .7 }).stop(2.4); await tween(2.3, k => { claw.x = lerp(.40, -.50, k); }, x => x); await wait(.75); boy.tg = img; await vo(boy.say('b1'), 1.1); await wait(.25); play('ui', { vol: 1 }); play('hv_squeak3', { vol: .9 }); await tween(.52, k => { claw.y = lerp(2.12, 1.78, k * k); }, x => x); claw.op = .1; play('slam', { vol: 1.2 }); G.fx.fade = 0;
  }, { stay: true });
  if (g !== S.gen) return; sp.intensity = 0; X.spark.color.set(0xffe8c8); await ending();
}
// ==================================================================== тексты
NOTES.y_leaf = ['<h3>ПОДАРОК КАЖДОМУ: ПЯТЬ МИНУТ!</h3><p>Дорогие гости! Сегодня в 23:55 «Эдем» подарит вам то, чего всегда не хватает.</p><p>Просто остановитесь и посмотрите на часы. Всё остальное сделаем мы.</p><p>Подарок обмену и возврату не подлежит.</p><p>Директор <b>В. Ладов</b></p>', 'print'];
NOTES.y_foto = ['<h3>ФОТО ЗА 5 МИНУТ</h3><p>Заказ № 232. Снимок на документы, 1 шт.</p><p>Клиент: Марк К., 14 лет.</p><p><b>БРАК.</b> У клиента на снимке нет лица. Переснять.</p><p class="hw">Переснимали четыре раза. Куртка есть, руки есть. Лица нет. Деньги вернуть?</p>', 'print'];
WHERE['Осмотреться'] = 'Галерея одна, от лифта до «Хватай-Сити». Никто не помешает.'; WHERE['Подойти к мальчику у автомата'] = 'Прямо по галерее, в самом конце, под большими часами. Он стоит спиной.';
GOODS.y99 = [['МАНДАРИНЫ', '9,90 ₽/кг', 'Свежие. Урожай 1999 года'], ['ШАМПАНСКОЕ', '39,00 ₽', 'Пробка вылетит через три минуты'], ['СЕРПАНТИН', '4,50 ₽', 'Висит. Не на чем'], ['ГИРЛЯНДА', '27,00 ₽', 'Мигает раз в 27 лет'], ['ХЛОПУШКА', '6,00 ₽', 'Уже хлопнула. Звук ещё летит']];
