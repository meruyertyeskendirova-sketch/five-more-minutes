import { THREE, V3, B3, G, tex, freeTex, load, getJSON, getBin, clamp, lerp, damp } from './core.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
// имя: [цвет, нормали, orm, шероховатость, металл]
export const M = { terrazzo: 1, lino: 1, plaster: 1, ceiling: 1, concrete: 1, tilew: 1, wood: 1, metal: 1, shutter: 1, carpet: 1, brick: 1, snow: 1, asphalt: 1, cardb: 1, puzzle: 1, wallpaper: 1, fabric: 1, plush: [.95, 0], cloth: [.92, 0], chrome: [.3, 1], plastic: [.42, 0], rubber: [.9, 0], products: [.5, 0], posters: [.8, 0], signs: [.5, 0], bagface: [.85, 0], needles: [.9, 0], extra: [.7, 0], extra2: [.75, 0], mask: [.7, 0], button: [.35, 0], tag: [.35, .6], velvet: [.9, 0] };
export const SINGLE = new Set(['products', 'posters', 'signs', 'bagface', 'needles', 'extra', 'extra2', 'mask']);
export function matParams(n) {
  const e = M[n], p = { name: n };
  if (e === 1) { p.map = tex(n + '_c'); p.normalMap = tex(n + '_n', { lin: 1 }); p.roughnessMap = p.metalnessMap = tex(n + '_o', { lin: 1 }); p.roughness = 1; p.metalness = 1; }
  else if (SINGLE.has(n)) { p.map = tex(n, { clamp: n !== 'bagface' }); p.roughness = e[0]; p.metalness = 0; }
  else if (n === 'plush' || n === 'cloth') { p.map = tex(n + '_c'); p.normalMap = tex(n + '_n', { lin: 1 }); p.roughness = e[0]; p.metalness = 0; }
  else if (n === 'chrome') { p.map = tex('chrome_c'); p.roughnessMap = p.metalnessMap = tex('chrome_orm', { lin: 1 }); p.roughness = 1; p.metalness = 1; }
  else { p.roughness = e ? e[0] : .5; p.metalness = e ? e[1] : 0; }
  if (n === 'needles' || n === 'extra') { p.alphaTest = .42; p.alphaToCoverage = false; } if (n === 'needles') p.side = THREE.DoubleSide; return p;
}
const VS0 = `#include <common>
varying vec3 vWP;
#ifdef Z_PR
varying vec3 vOP;
#endif
#ifdef Z_LM
attribute vec2 lmuv; varying vec2 vLM;
#endif
#ifdef Z_VL
attribute vec4 LB; uniform vec3 uA, uB; varying vec3 vBL;
#ifdef Z_A
attribute vec4 LA;
#endif
#endif
`, VS1 = `#include <project_vertex>
{ vec4 wp_=vec4(transformed,1.);
#ifdef USE_INSTANCING
wp_=instanceMatrix*wp_;
#endif
vWP=(modelMatrix*wp_).xyz; }
#ifdef Z_PR
vOP=position;
#endif
#ifdef Z_LM
vLM=lmuv;
#endif
#ifdef Z_VL
vBL=LB.rgb*LB.rgb*uB;
#ifdef Z_A
vBL+=LA.rgb*LA.rgb*uA;
#endif
#endif
`, FS0 = `#include <common>
varying vec3 vWP; uniform vec3 uBox0, uBox1, uBoxC, uEnvT; uniform float uSO;
#ifdef Z_LM
varying vec2 vLM; uniform sampler2D tB; uniform vec3 uA, uB;
#ifdef Z_A
uniform sampler2D tA;
#endif
#endif
#ifdef Z_VL
varying vec3 vBL;
#endif
#ifdef Z_PR
uniform vec3 uPr[6]; uniform vec4 uGo, uCl; uniform float uGk; varying vec3 vOP; float gB=0.;
#endif
#ifdef Z_ROW
uniform float uRow; uniform float uRowK;
#endif
`, FS1 = `vec3 bk=vec3(0.);
#ifdef Z_LM
{ vec3 q=texture2D(tB,vLM).rgb; bk+=q*q*uB; }
#ifdef Z_A
{ vec3 q=texture2D(tA,vLM).rgb; bk+=q*q*uA; }
#endif
#endif
#ifdef Z_VL
bk+=vBL;
#endif
#ifdef Z_PR
{ vec3 wn=inverseTransformDirection(geometryNormal,viewMatrix), n2=wn*wn; ivec3 ng=ivec3(lessThan(wn,vec3(0.))); bk+=n2.x*uPr[ng.x]+n2.y*uPr[ng.y+2]+n2.z*uPr[ng.z+4]; }
#endif
#if defined(USE_NORMALMAP_TANGENTSPACE) && !defined(Z_PR) && defined(ENVMAP_TYPE_PMREM)
{ float a=dot(getIBLIrradiance(normal),vec3(.333)), b=dot(getIBLIrradiance(nonPerturbedNormal),vec3(.333)); bk*=mix(1.,clamp((a+.004)/(b+.004),.4,2.),.85); }
#endif
float rowM=1.;
#ifdef Z_ROW
{ float yy=-vWP.z; rowM=uRowK*(1.-smoothstep(uRow-1.1,uRow+1.6,yy)); bk*=rowM; }
#endif
irradiance+=bk;
#ifdef Z_GL
float gOcc=1.;
#else
float gOcc=clamp(dot(bk,vec3(.2126,.7152,.0722))*uSO,0.,1.);
#endif
#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*uEnvT*gOcc*rowM;
#endif
`;
const ENVP = THREE.ShaderChunk.envmap_physical_pars_fragment.replace('vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );', `
#ifdef Z_BOX
{ vec3 r1=(uBox1-vWP)/reflectVec, r2=(uBox0-vWP)/reflectVec, rm=max(r1,r2); float fa=min(min(rm.x,rm.y),rm.z); reflectVec=normalize(vWP+reflectVec*max(fa,.01)-uBoxC); }
#endif
vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );`);
if (!ENVP.includes('Z_BOX')) console.error('envmap patch failed');
// кровь на том, что двигается: пятно вокруг точки uGo, рваное по краю
const FS2 = `#include <color_fragment>
#ifdef Z_PR
if(dot(vWP,uCl.xyz)<uCl.w) discard; // срез плоскостью: из экрана видно только то, что уже вылезло
if(uGk>0.){ vec3 q=vOP*11.; float n=sin(q.x*1.7+sin(q.y*2.3)*1.5)*sin(q.y*1.9+sin(q.z*2.1)*1.4)*sin(q.z*1.6+sin(q.x*2.7)*1.3); n+=.6*sin(q.x*5.1+sin(q.z*6.)*1.2)*sin(q.y*2.7+1.)*sin(q.z*5.3+2.); float d=1.-distance(vWP,uGo.xyz)/max(uGo.w,.01); gB=smoothstep(.22,.36,d+n*.55)*uGk*smoothstep(-.7,-.3,d); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.085,.003,.002),gB*.95); }
#endif
`;
export function patch(m, defs, u, vtx) {
  m.defines = Object.assign(m.defines || {}, defs); m.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, u); sh.vertexShader = sh.vertexShader.replace('#include <common>', VS0 + (vtx ? vtx.pars : '')).replace('#include <project_vertex>', VS1).replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef Z_SRGB\nvColor.rgb=pow(vColor.rgb,vec3(2.2));\n#endif');
    if (vtx && vtx.begin) sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n' + vtx.begin); if (vtx && vtx.norm) sh.vertexShader = sh.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\n' + vtx.norm); if (vtx && vtx.col) sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n' + vtx.col); if (vtx && vtx.u) Object.assign(sh.uniforms, vtx.u); if (vtx && vtx.frag) sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n' + vtx.frag);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', FS0 + (vtx && vtx.fpars || '')).replace('#include <envmap_physical_pars_fragment>', ENVP).replace('#include <lights_fragment_maps>', FS1).replace('#include <color_fragment>', FS2).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n#ifdef Z_PR\nroughnessFactor=mix(roughnessFactor,.13,gB); metalnessFactor*=1.-gB;\n#endif');
  }; const ck = Object.keys(defs).join() + (vtx ? vtx.key : ''); m.customProgramCacheKey = () => ck; return m;
}
const dispE = s => s <= 3 ? s : 3 + Math.sqrt(s - 3) * 1.05;
const black = () => { const d = new Uint16Array(4 * 6); return d; };

// переставить этаж целиком: смещение в координатах Blender
function shiftZone(J, x, y, z = 0) { for (const m of J.meshes) { m.min[0] += x; m.min[1] += z; m.min[2] -= y; } for (const f of J.floors) { f[0] += x; f[2] += x; f[1] += y; f[3] += y; f[4] += z; f[5] += z; } for (const c of J.colliders) { c[0] += x; c[3] += x; c[1] += y; c[4] += y; c[2] += z; c[5] += z; } for (const k in J.markers) { const p = J.markers[k].p; p[0] += x; p[1] += y; p[2] += z; } for (const q of J.probes) { q.x0 += x; q.x1 += x; q.y0 += y; q.y1 += y; q.z += z; } if (J.box) { const b = J.box; b[0] += x; b[2] += x; b[1] -= y; b[3] -= y; b[4] += z; b[5] += z; } if (J.envc) { J.envc[0] += x; J.envc[1] += z; J.envc[2] -= y; } }
export class Zone {
  constructor(name, off) { this.name = name; this.off = off;  this.group = new THREE.Group(); this.group.name = name; this.group.visible = false; this.mix = 0; this.k = 1; this.kT = 1; this.tint = new THREE.Color(1, 1, 1); this.fl = null; this.kNow = 1; this.gk = {}; this.em = {}; this.mats = []; this.env = {}; this.u = { uA: { value: V3() }, uB: { value: V3() }, uEnvT: { value: V3(1, 1, 1) }, uSO: { value: 1 }, uBox0: { value: V3() }, uBox1: { value: V3() }, uBoxC: { value: V3() }, tA: { value: null }, tB: { value: null }, uRow: { value: 1e3 }, uRowK: { value: 1 } }; }
  async load() {
    const [J, buf] = await Promise.all([getJSON(`assets/level/${this.name}.json`), getBin(`assets/level/${this.name}.bin`)]); this.J = J; if (BOX[this.name]) { J.box ||= BOX[this.name].slice(); if (ENVC[this.name]) J.envc ||= ENVC[this.name].slice(); } if (this.off) shiftZone(J, ...this.off); this.AB = J.states === 'AB'; this.B = J.states; if (!this.AB) this.mix = 1;
    if (this.AB) this.u.tA.value = tex(this.name + '_A', { dir: 'level', lin: 1, clamp: 1 }); this.u.tB.value = tex(this.name + '_B', { dir: 'level', lin: 1, clamp: 1 });
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const e of J.meshes) {
      const n = e.n, g = new THREE.BufferGeometry(), P = new Uint16Array(buf, e.p, n * 4), pos = new Float32Array(n * 3), U = new Uint16Array(buf, e.uv, n * 2), uv = new Float32Array(n * 2), kx = e.ext[0] / 65535, ky = e.ext[1] / 65535, kz = e.ext[2] / 65535, ku = e.uext[0] / 65535, kv = e.uext[1] / 65535;
      for (let i = 0, a = 0, b = 0; i < n; i++, a += 3, b += 4) { pos[a] = e.min[0] + P[b] * kx; pos[a + 1] = e.min[1] + P[b + 1] * ky; pos[a + 2] = e.min[2] + P[b + 2] * kz; uv[i * 2] = e.umin[0] + U[i * 2] * ku; uv[i * 2 + 1] = e.umin[1] + U[i * 2 + 1] * kv; }
      g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, e.nr, n * 4), 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(buf, e.c, n * 4), 4, true));
      if (e.kind === 'lm') g.setAttribute('lmuv', new THREE.BufferAttribute(new Uint16Array(buf, e.uv1, n * 2), 2, true)); if (e.kind === 'vl') { g.setAttribute('LB', new THREE.BufferAttribute(new Uint8Array(buf, e.LB, n * 4), 4, true)); if (this.AB) g.setAttribute('LA', new THREE.BufferAttribute(new Uint8Array(buf, e.LA, n * 4), 4, true)); }
      g.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(buf, e.idx, e.i) : new Uint16Array(buf, e.idx, e.i), 1)); const c = [0, 1, 2].map(i => e.min[i] + e.ext[i] / 2); g.boundingSphere = new THREE.Sphere(V3(...c), Math.hypot(...e.ext) / 2 + .01); g.boundingBox = new THREE.Box3(V3(...e.min), V3(e.min[0] + e.ext[0], e.min[1] + e.ext[1], e.min[2] + e.ext[2]));
      let m; if (e.kind === 'em') { const E = J.emis[e.group]; m = new THREE.MeshBasicMaterial({ vertexColors: true, map: SINGLE.has(e.mat) ? tex(e.mat, { clamp: 1 }) : null, fog: false }); if (e.mat === 'extra') { m.alphaTest = .4; } (this.em[e.group] ||= { E, mats: [], c: new THREE.Color(...E.color), k: 1 }).mats.push(m); m.onBeforeCompile = sh => { sh.vertexShader = sh.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\nvColor.rgb=pow(vColor.rgb,vec3(2.2));'); if (this.name === 'hall') { } }; m.customProgramCacheKey = () => 'em'; }
      else {
        const p = matParams(e.mat); p.vertexColors = true; const d = { Z_SRGB: 1, Z_BOX: 1 }; if (e.kind === 'lm') d.Z_LM = 1; if (e.kind === 'vl') d.Z_VL = 1; if (this.AB && e.kind !== 'gl') d.Z_A = 1; if (this.name === 'hall') d.Z_ROW = 1; if (e.kind === 'gl') { d.Z_GL = 1; p.transparent = true; p.depthWrite = false; if (e.mat === 'chrome') { p.map = p.roughnessMap = p.metalnessMap = null; p.roughness = .04; p.metalness = 0; p.opacity = .62; } else { p.roughness = .05; p.opacity = .16; } }
        m = new THREE.MeshStandardMaterial(p); m.envMap = W.nullEnv; patch(m, d, this.u); this.mats.push(m);
      }
      const o = new THREE.Mesh(g, m); o.matrixAutoUpdate = false; o.name = this.name + ':' + e.kind + ':' + e.mat + (e.group ? ':' + e.group : ''); const sh = e.kind === 'vl' || (e.kind === 'lm' && !['terrazzo', 'lino', 'ceiling', 'carpet', 'puzzle', 'asphalt'].includes(e.mat)); o.castShadow = sh; o.receiveShadow = e.kind === 'lm' || e.kind === 'vl'; if (e.kind === 'gl') o.renderOrder = 5; this.group.add(o); for (let i = 0; i < 3; i++) { lo[i] = Math.min(lo[i], e.min[i]); hi[i] = Math.max(hi[i], e.min[i] + e.ext[i]); }
    }
    this.lo = lo; this.hi = hi; this.mk = {}; for (const [k, v] of Object.entries(J.markers)) this.mk[k] = { ...v, pos: B3(...v.p), ry: (v.yaw || 0) * Math.PI / 180 };
    const bx = J.box || [lo[0], lo[2], hi[0], hi[2], lo[1], hi[1]]; this.u.uBox0.value.set(bx[0], bx[4], bx[1]); this.u.uBox1.value.set(bx[2], bx[5], bx[3]); const cc = J.envc || [(bx[0] + bx[2]) / 2, bx[4] + 1.7, (bx[1] + bx[3]) / 2]; this.u.uBoxC.value.set(...cc); load.tick(); return this;
  }
  setMix(m) { this.mix = m; const e = this.AB && m < .5 ? this.env.A : this.env.B; if (e && this.envNow !== e) { this.envNow = e; for (const q of this.mats) q.envMap = e; } }
  update(dt, t) {
    this.k = damp(this.k, this.kT, 9, dt); let k = this.k; if (this.fl) k *= this.fl(t); this.kNow = k; const s = this.J.scale, PI = Math.PI, a = (1 - this.mix) * (s.A || 0) * PI * this.kA(), b = this.mix * s.B * PI * k; this.u.uA.value.set(a, a, a); this.u.uB.value.set(b * this.tint.r, b * this.tint.g, b * this.tint.b); const ek = this.AB && this.mix < .5 ? 1 : k; this.u.uEnvT.value.set(ek * this.tint.r, ek * this.tint.g, ek * this.tint.b); this.u.uSO.value = 1 / Math.max(.02, .5 * lerp(s.A || 0, s.B, this.mix) * Math.max(k, .05));
    for (const g in this.em) { const q = this.em[g], E = q.E; let v = lerp(E.A || 0, (E.B || 0) * k, this.mix) * (this.gk[g] ?? 1); v = dispE(v) * .30; for (const m of q.mats) m.color.copy(q.c).multiplyScalar(v); }
  }
  kA() { return this.aK ?? 1; }
  probe(p, out) { // p — three
    const x = p.x, y = -p.z, z = p.y; let best = null, bd = 1e9; for (const q of this.J.probes) { const d = Math.max(q.x0 - x, 0, x - q.x1) + Math.max(q.y0 - y, 0, y - q.y1) + Math.abs(q.z - z) * .6; if (d < bd) { bd = d; best = q; } } if (!best) return out;
    const q = best, fx = q.nx > 1 ? clamp((x - q.x0) / Math.max(.01, q.x1 - q.x0)) * (q.nx - 1) : 0, fy = q.ny > 1 ? clamp((y - q.y0) / Math.max(.01, q.y1 - q.y0)) * (q.ny - 1) : 0, ix = Math.min(q.nx - 1, Math.floor(fx)), iy = Math.min(q.ny - 1, Math.floor(fy)), jx = Math.min(q.nx - 1, ix + 1), jy = Math.min(q.ny - 1, iy + 1), tx = fx - ix, ty = fy - iy, wA = this.AB ? (1 - this.mix) * this.kA() : 0, wB = this.mix * this.kNow, T = [this.tint.r, this.tint.g, this.tint.b];
    const at = (L, a, b, i) => L[((b * q.nx + a) * 6 * 3) + i]; for (let i = 0; i < 18; i++) { let v = 0; if (wB > 0) v += wB * T[i % 3] * lerp(lerp(at(q.LB, ix, iy, i), at(q.LB, jx, iy, i), tx), lerp(at(q.LB, ix, jy, i), at(q.LB, jx, jy, i), tx), ty); if (wA > 0) v += wA * lerp(lerp(at(q.LA, ix, iy, i), at(q.LA, jx, iy, i), tx), lerp(at(q.LA, ix, jy, i), at(q.LA, jx, jy, i), tx), ty); out[i] = v * Math.PI; } return out;
  }
}
// коробки отражений (three: x0,z0,x1,z1,y0,y1) и точки съёмки
const BOX = { street: [-30, 28, 30, 56, 0, 30], vest: [-6, 18, 6, 28, 0, 4.2], sec: [16, 6, 24, 14, 0, 3], atrium: [-16, -20, 16, 18, 0, 12.6], market: [-46, -14, -16, 14, 0, 4.4], corr: [27.4, -22, 58, -7.2, 0, 4], radio: [-6, 18, 6, 28, 5, 8], siluet: [-32, -8, -16, 10, 5, 8.4], kids: [-10, -38, 10, -20, 0, 3.8], arcade: [16, -20, 40, 6, 5, 10.4], hall: [-20, -66, 20, -38, 0, 7] };
const ENVC = { street: [0, 3, 40], atrium: [1, 2.6, -2], market: [-30, 2, 0], corr: [44, 2.2, -18], arcade: [28.3, 7, -6.3], kids: [0, 1.7, -29], hall: [0, 3, -50], siluet: [-24, 6.7, 1] };

// ---------- мир
export const ZN = ['street', 'vest', 'sec', 'atrium', 'market', 'corr', 'radio', 'siluet', 'kids', 'arcade', 'hall'];
export const W = { z: {}, scene: null, cols: [], grid: new Map(), portals: [], models: {}, cur: 'street', actors: new Set() };
const ck = (i, j) => i * 4096 + j;
export function addCol(x0, y0, z0, x1, y1, z1, tag = '', zone = '') { const b = { x0, y0, z0, x1, y1, z1, tag, zone, on: true }; W.cols.push(b); for (let i = Math.floor(x0 / 2); i <= Math.floor(x1 / 2); i++) for (let j = Math.floor(z0 / 2); j <= Math.floor(z1 / 2); j++) { const k = ck(i + 2048, j + 2048); let a = W.grid.get(k); if (!a) W.grid.set(k, a = []); a.push(b); } return b; }
export const addColB = (x0, y0, z0, x1, y1, z1, tag, zone) => addCol(Math.min(x0, x1), z0, -Math.max(y0, y1), Math.max(x0, x1), z1, -Math.min(y0, y1), tag, zone);
export function near(x, z, r, cb) { const seen = near.s; seen.clear(); for (let i = Math.floor((x - r) / 2); i <= Math.floor((x + r) / 2); i++) for (let j = Math.floor((z - r) / 2); j <= Math.floor((z + r) / 2); j++) { const a = W.grid.get(ck(i + 2048, j + 2048)); if (a) for (const b of a) if (b.on && !seen.has(b)) { seen.add(b); cb(b); } } } near.s = new Set();
export function moveCyl(p, r, h, dx, dz, step = .3) {
  const L = Math.hypot(dx, dz), n = Math.max(1, Math.ceil(L / .12)); let hit = false; for (let s = 0; s < n; s++) { p.x += dx / n; p.z += dz / n; for (let it = 0; it < 3; it++) { let any = false; near(p.x, p.z, r, b => { if (b.y1 <= p.y + step || b.y0 >= p.y + h) return; const cx = clamp(p.x, b.x0, b.x1), cz = clamp(p.z, b.z0, b.z1), ex = p.x - cx, ez = p.z - cz, d2 = ex * ex + ez * ez; if (d2 >= r * r) return; any = hit = true; if (d2 > 1e-9) { const d = Math.sqrt(d2), k = (r - d) / d; p.x += ex * k; p.z += ez * k; } else { const a = p.x - b.x0, c = b.x1 - p.x, e = p.z - b.z0, f = b.z1 - p.z, m = Math.min(a, c, e, f); if (m === a) p.x = b.x0 - r; else if (m === c) p.x = b.x1 + r; else if (m === e) p.z = b.z0 - r; else p.z = b.z1 + r; } }); if (!any) break; } } return hit;
}
export function blockedAt(x, z, y0, y1, r) { let q = false; near(x, z, r, b => { if (q || b.y1 <= y0 || b.y0 >= y1) return; const ex = x - clamp(x, b.x0, b.x1), ez = z - clamp(z, b.z0, b.z1); if (ex * ex + ez * ez < r * r) q = b; }); return q; }
export function floorAt(x, z, y, up = .45) { const by = -z; let best = -1e9, zn = null; for (const n of ZN) { const Z = W.z[n]; if (!Z) continue; for (const f of Z.J.floors) { if (x < f[0] || x > f[2] || by < f[1] || by > f[3]) continue; const h = f[6] === 1 ? lerp(f[4], f[5], (x - f[0]) / (f[2] - f[0])) : f[6] === 2 ? lerp(f[4], f[5], (by - f[1]) / (f[3] - f[1])) : f[4]; if (h <= y + up && h > best + 1e-4) { best = h; zn = n; } } } floorAt.zone = zn; return best; }
function segBox(ax, ay, az, dx, dy, dz, b) { let t0 = 0, t1 = 1; for (const [o, d, lo, hi] of [[ax, dx, b.x0, b.x1], [ay, dy, b.y0, b.y1], [az, dz, b.z0, b.z1]]) { if (Math.abs(d) < 1e-9) { if (o < lo || o > hi) return -1; } else { let a = (lo - o) / d, c = (hi - o) / d; if (a > c) [a, c] = [c, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, c); if (t0 > t1) return -1; } } return t0; }
export function ray(a, b, skip) { let best = 1, hit = null; const dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, seen = near.s; seen.clear(); const L = Math.hypot(dx, dz), n = Math.max(1, Math.ceil(L / 1)); for (let i = 0; i <= n; i++) { const x = a.x + dx * i / n, z = a.z + dz * i / n; for (let p = Math.floor((x - 1) / 2); p <= Math.floor((x + 1) / 2); p++) for (let q = Math.floor((z - 1) / 2); q <= Math.floor((z + 1) / 2); q++) { const arr = W.grid.get(ck(p + 2048, q + 2048)); if (!arr) continue; for (const c of arr) { if (!c.on || seen.has(c) || (skip && skip(c))) continue; seen.add(c); const t = segBox(a.x, a.y, a.z, dx, dy, dz, c); if (t >= 0 && t < best) { best = t; hit = c; } } } } ray.hit = hit; return best; }
export const los = (a, b) => ray(a, b, c => c.tag === 'mesh' || c.tag === 'glass') >= .999;

export function initWorld(scene) { W.scene = scene; const p = W.pmrem = new THREE.PMREMGenerator(G.R); const s = new THREE.Scene(); s.background = new THREE.Color(0, 0, 0); W.nullEnv = p.fromScene(s, 0, .1, 10, { size: 64 }).texture; }
export async function loadZones() {
  load.total += ZN.length; await Promise.all(ZN.map(async n => { const z = new Zone(n); W.z[n] = z; await z.load(); W.scene.add(z.group); for (const c of z.J.colliders) addColB(c[0], c[1], c[2], c[3], c[4], c[5], c[6] || '', n); }));
}
// глава 2: этажи подгружаются и выгружаются по одному; cols = false — только декорация для плёнки
export async function loadZone(n, cols = true, off = null) { const z = new Zone(n, off); await z.load(); W.z[n] = z; W.scene.add(z.group); if (cols) solidZone(n); return z; }
export function solidZone(n) { const z = W.z[n]; if (!z || z.solid) return; z.solid = true; if (!ZN.includes(n)) ZN.push(n); for (const c of z.J.colliders) addColB(c[0], c[1], c[2], c[3], c[4], c[5], c[6] || '', n); }
export function softZone(n) { const z = W.z[n]; if (!z || !z.solid) return; z.solid = false; const i = ZN.indexOf(n); if (i >= 0) ZN.splice(i, 1); dropCols(c => c.zone === n); }
export function unloadZone(n) { const z = W.z[n]; if (!z) return; softZone(n); W.scene.remove(z.group); z.group.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); for (const r of z.envRT || []) r.dispose(); for (const q of ['_A', '_B']) freeTex(n + q); delete W.z[n]; }
export function dropCols(f) { const rm = new Set(W.cols.filter(f)); if (!rm.size) return; W.cols = W.cols.filter(c => !rm.has(c)); for (const [k, a] of W.grid) { const b = a.filter(c => !rm.has(c)); if (b.length !== a.length) b.length ? W.grid.set(k, b) : W.grid.delete(k); } }
export function captureEnv(n) { // отражения комнаты: снимаем саму комнату в обоих состояниях света
  const z = W.z[n], vis = new Map(), was = z.mix; W.scene.traverse(o => { if (o.isLight) { vis.set(o, o.intensity); o.intensity = 0; } }); for (const c of W.scene.children) if (!c.isLight) { vis.set(c, c.visible); c.visible = c === z.group; } z.group.traverse(o => { if (o.name.includes(':gl:')) { vis.set(o, o.visible); o.visible = false; } });
  for (const st of z.AB ? ['A', 'B'] : ['B']) { z.mix = st === 'A' ? 0 : 1; z.k = z.kT = 1; z.fl = null; z.update(1, 0); const rt = W.pmrem.fromScene(W.scene, .01, .1, 120, { size: 128, position: z.u.uBoxC.value }); (z.envRT ||= []).push(rt); z.env[st] = rt.texture; }
  for (const [o, v] of vis) if (o.isLight) o.intensity = v; else o.visible = v; z.mix = was; z.envNow = null; z.setMix(was); z.update(1, 0);
}
export function zoneAt(p) { floorAt(p.x, p.z, p.y + .1, .5); return floorAt.zone || W.cur; }
export function updateVis(force) { // видимость по проёмам
  const seen = new Set([W.cur]), q = [[W.cur, 0]]; while (q.length) { const [n, d] = q.shift(); if (d >= 2) continue; for (const p of W.portals) { const o = p.a === n ? p.b : p.b === n ? p.a : null; if (!o || seen.has(o) || !p.open()) continue; if (d > 0 && p.near) continue; seen.add(o); q.push([o, d + 1]); } } if (force) for (const f of force) seen.add(f); W.vis = seen; for (const n of ZN) W.z[n].group.visible = seen.has(n);
}

// ---------- модели
const GL = new GLTFLoader();
export async function loadModel(n) { load.total++; const g = await GL.parseAsync(await getBin(`assets/models/${n}.glb`), ''); const seen = new Set(); g.scene.traverse(o => { if (o.isMesh) { const a = o.geometry.attributes.uv; if (a && !seen.has(a.data || a)) { seen.add(a.data || a); for (let i = 0; i < a.count; i++) a.setY(i, 1 - a.getY(i)); } } }); W.models[n] = g; load.tick(); return g; }
export class Actor { // всё, что двигается: освещение берётся из световых проб комнаты
  constructor(o = {}) { this.u = { uPr: { value: [0, 1, 2, 3, 4, 5].map(() => V3()) }, uEnvT: { value: V3(1, 1, 1) }, uSO: { value: 1 }, uBox0: { value: V3(-1e3, -1e3, -1e3) }, uBox1: { value: V3(1e3, 1e3, 1e3) }, uBoxC: { value: V3() }, uRow: { value: 1e3 }, uRowK: { value: 1 }, uGo: { value: new THREE.Vector4() }, uGk: { value: 0 }, uCl: { value: new THREE.Vector4(0, 0, 0, -1) } }; this.v = new Float32Array(18); this.m = {}; this.obj = new THREE.Group(); this.min = o.min || 0; this.gain = o.gain || 1; this.zone = null; this.first = true; this.off = o.off || V3(0, 1, 0); this.fixed = o.zone; W.actors.add(this); }
  mat(n, p = {}, key = '', vtx) { const k = n + key; if (this.m[k]) return this.m[k]; const q = { ...matParams(n), vertexColors: p.vertexColors ?? true, ...p }; delete q.gl; delete q.row; const m = new THREE.MeshStandardMaterial(q); m.envMap = W.nullEnv; const d = { Z_PR: 1, Z_BOX: 1 }; if (p.gl) d.Z_GL = 1; if (p.row) d.Z_ROW = 1; patch(m, d, this.u, vtx); return this.m[k] = m; }
  dress(root, over = {}) { root.traverse(o => { if (!o.isMesh) return; const n = o.material.name; o.material = over[n] ? (over[n].isMaterial ? over[n] : this.mat(over[n][0], over[n][1], n + (over[n][2] || ''), over[n][3])) : this.mat(n, { vertexColors: !!o.geometry.attributes.color }); o.castShadow = o.receiveShadow = true; }); return root; }
  update(dt, pos) {
    const p = pos || this.obj.getWorldPosition(Actor.t).add(this.off); const zn = this.fixed || zoneAt(Actor.q.copy(p).setY(p.y - .6)); const z = W.z[zn]; if (!z) return; z.probe(p, Actor.b); const k = this.first ? 1 : 1 - Math.exp(-6 * dt); this.first = false; let s = 0; for (let i = 0; i < 18; i++) { this.v[i] += (Actor.b[i] * this.gain + this.min - this.v[i]) * k; s += this.v[i]; } for (let i = 0; i < 6; i++) this.u.uPr.value[i].set(this.v[i * 3], this.v[i * 3 + 1], this.v[i * 3 + 2]); this.u.uSO.value = 1 / Math.max(.02, s / 18); const e = z.u; this.u.uEnvT.value.copy(e.uEnvT.value); this.u.uBox0.value.copy(e.uBox0.value); this.u.uBox1.value.copy(e.uBox1.value); this.u.uBoxC.value.copy(e.uBoxC.value); this.u.uRow.value = e.uRow.value; this.u.uRowK.value = e.uRowK.value; if (z.envNow && this.env !== z.envNow) { this.env = z.envNow; for (const q in this.m) this.m[q].envMap = z.envNow; }
  }
} Actor.t = V3(); Actor.q = V3(); Actor.b = new Float32Array(18);

// ---------- сетка путей для Шуршика
export class Nav {
  constructor(x0, y0, x1, y1, z, r = .36, c = .4) { Object.assign(this, { x0, y0, z, c, nx: Math.floor((x1 - x0) / c), ny: Math.floor((y1 - y0) / c), r }); this.a = new Uint8Array(this.nx * this.ny); this.rebuild(); }
  rebuild() { for (let j = 0; j < this.ny; j++) for (let i = 0; i < this.nx; i++) { const [x, zz] = this.w(i, j), f = floorAt(x, zz, this.z + .1, .4); this.a[j * this.nx + i] = Math.abs(f - this.z) < .35 && !blockedAt(x, zz, this.z + .32, this.z + 1.7, this.r) ? 1 : 0; } }
  w(i, j) { return [this.x0 + (i + .5) * this.c, -(this.y0 + (j + .5) * this.c)]; }
  cell(x, z) { return [Math.floor((x - this.x0) / this.c), Math.floor((-z - this.y0) / this.c)]; }
  free(i, j) { return i >= 0 && j >= 0 && i < this.nx && j < this.ny && this.a[j * this.nx + i] === 1; }
  snap(x, z, R = 8) { const [i, j] = this.cell(x, z); if (this.free(i, j)) return [i, j]; for (let r = 1; r <= R; r++) { let b = null, bd = 1e9; for (let a = -r; a <= r; a++) for (const [p, q] of [[i + a, j - r], [i + a, j + r], [i - r, j + a], [i + r, j + a]]) if (this.free(p, q)) { const [wx, wz] = this.w(p, q), d = Math.hypot(wx - x, wz - z); if (d < bd) { bd = d; b = [p, q]; } } if (b) return b; } return null; }
  line(a, b) { const d = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(d * 3); for (let k = 1; k < n; k++) if (!this.free(Math.round(lerp(a[0], b[0], k / n)), Math.round(lerp(a[1], b[1], k / n)))) return false; return true; }
  path(p, q) {
    const s = this.snap(p.x, p.z), e = this.snap(q.x, q.z, 14); if (!s || !e) return null; const N = this.nx, id = (a) => a[1] * N + a[0], S = id(s), E = id(e); if (S === E) return [q.clone()]; const g = new Map([[S, 0]]), from = new Map(), H = i => { const dx = Math.abs(i % N - e[0]), dy = Math.abs(Math.floor(i / N) - e[1]); return Math.max(dx, dy) + .414 * Math.min(dx, dy); }, heap = [[H(S), S]], done = new Set(); let it = 0;
    const push = v => { heap.push(v); let i = heap.length - 1; while (i) { const u = (i - 1) >> 1; if (heap[u][0] <= heap[i][0]) break;[heap[u], heap[i]] = [heap[i], heap[u]]; i = u; } }, pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (; ;) { let a = 2 * i + 1; if (a >= heap.length) break; if (a + 1 < heap.length && heap[a + 1][0] < heap[a][0]) a++; if (heap[i][0] <= heap[a][0]) break;[heap[a], heap[i]] = [heap[i], heap[a]]; i = a; } } return t; };
    while (heap.length && it++ < 9000) { const [, c] = pop(); if (c === E) break; if (done.has(c)) continue; done.add(c); const x = c % N, y = Math.floor(c / N); for (let dx = -1; dx <= 1; dx++) for (let dy = -1; dy <= 1; dy++) { if (!dx && !dy) continue; if (!this.free(x + dx, y + dy) || (dx && dy && (!this.free(x + dx, y) || !this.free(x, y + dy)))) continue; const n = (y + dy) * N + x + dx, v = g.get(c) + (dx && dy ? 1.414 : 1); if (v < (g.get(n) ?? 1e9)) { g.set(n, v); from.set(n, c); push([v + H(n), n]); } } }
    if (!from.has(E)) return null; const cells = []; for (let c = E; c !== undefined; c = from.get(c)) cells.push([c % N, Math.floor(c / N)]); cells.reverse(); const out = []; let i = 0; while (i < cells.length - 1) { let j = Math.min(cells.length - 1, i + 24); while (j > i + 1 && !this.line(cells[i], cells[j])) j--; out.push(cells[j]); i = j; } this.len = g.get(E) * this.c; return out.map(c => { const [x, z] = this.w(...c); return V3(x, this.z, z); });
  }
  random(p, dmin = 0, dmax = 1e9) { for (let k = 0; k < 60; k++) { const i = Math.floor(Math.random() * this.nx), j = Math.floor(Math.random() * this.ny); if (!this.free(i, j)) continue; const [x, z] = this.w(i, j), d = p ? Math.hypot(x - p.x, z - p.z) : 1; if (d >= dmin && d <= dmax) return V3(x, this.z, z); } return null; }
}
