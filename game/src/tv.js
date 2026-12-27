import { THREE, V3, B3, G, tex, clamp, lerp, damp } from './core.js';
import { W } from './world.js';
import { D } from './props.js';
import { play, A } from './audio.js';
const FS = `varying vec2 vUv; uniform sampler2D a, b; uniform float mixk, on, mode, time, gain, noise, roll, ex; uniform vec2 asp;
float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
void main(){ vec2 c=vUv*2.-1.; float r=dot(c,c); vec2 uv=c*(1.+.045*r)*.5+.5; float edge=smoothstep(0.,.02,uv.x)*smoothstep(0.,.02,1.-uv.x)*smoothstep(0.,.025,uv.y)*smoothstep(0.,.025,1.-uv.y);
 float ln=floor(uv.y*240.), tf=floor(time*24.); vec3 st=vec3(h(vec2(floor(uv.x*320.)+tf*7.,ln+tf*3.))); st=st*st*.85+.03; float bar=.5+.5*sin(uv.y*7.+time*3.); st*=.65+.5*bar;
 vec2 q=uv; q.x+=(h(vec2(ln,tf))-.5)*(.003+.03*noise); float w=smoothstep(.0,.07,abs(uv.y-fract(time*.11+.3))); q.x+=(1.-w)*.03*(.3+noise)*(h(vec2(ln,tf+3.))-.3); q.y=fract(q.y+roll);
 vec3 A=vec3(texture2D(a,q+vec2(.004,0)).r,texture2D(a,q).g,texture2D(a,q-vec2(.004,0)).b), B=vec3(texture2D(b,q+vec2(.004,0)).r,texture2D(b,q).g,texture2D(b,q-vec2(.004,0)).b); vec3 p=mix(A,B,mixk); p+=(h(vec2(uv.x*900.+tf,uv.y*700.))-.5)*.10; p=mix(p,st,clamp(noise+(1.-w)*.35,0.,1.));
 vec3 col=mode<.5?vec3(0.):mode<1.5?st:mode<2.5?p:vec3(.02,.05,.55)*(1.+.1*h(uv*300.+tf)); col*=.86+.14*sin(uv.y*240.*3.1416*2.); 
 float o=clamp(on,0.,1.); float sq=smoothstep(o*1.02,o*1.02-.02,abs(c.y))*smoothstep(sqrt(o)*1.02,sqrt(o)*1.02-.02,abs(c.x)); col=col*sq+(1.-o)*o*4.*sq; col*=edge*gain; vec3 glass=vec3(.012,.015,.017)*(1.-r*.3)+vec3(.02)*smoothstep(.35,.0,length(uv-vec2(.28,.76))); gl_FragColor=vec4(pow(max(col,vec3(0.)),vec3(2.1))*2.6/ex+glass*.20,1.); }`;
export const TVX = { value: 4.5 };
const blackT = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blackT.needsUpdate = true; const imgs = {};
export const still = n => { if (imgs[n]) return imgs[n]; const t = tex(n, { dir: 'video', clamp: 1, nomip: 1 }); t.colorSpace = THREE.NoColorSpace; return imgs[n] = t; };
export class TV {
  constructor(id, m, o = {}) { // m — метка
    this.id = id; this.pos = m.pos.clone(); this.u = { a: { value: blackT }, b: { value: blackT }, mixk: { value: 0 }, on: { value: 0 }, mode: { value: 0 }, time: { value: 0 }, gain: { value: o.gain || 1 }, noise: { value: 0 }, roll: { value: 0 }, ex: TVX, asp: { value: new THREE.Vector2(1, 1) } }; const g = new THREE.PlaneGeometry(m.w, m.h, 12, 9), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) / m.w * 2, y = p.getY(i) / m.h * 2; p.setZ(i, .022 * (1 - (x * x + y * y) * .5)); } this.mat = new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: FS }); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.position.copy(m.pos); this.mesh.rotation.y = m.ry; this.n = V3(0, 0, 1).applyAxisAngle(V3(0, 1, 0), m.ry); (o.scene || W.scene).add(this.mesh); this.onT = 0; this.col = new THREE.Color(.6, .7, 1); this.lum = 0; this.zone = o.zone; D.tvs.push(this);
  }
  power(v, snd = true) { if (snd && !!this.onT !== !!v) play(v ? 'tv_on' : 'tv_off', { pos: this.pos, vol: .7 }); this.onT = v ? 1 : 0; }
  off(snd) { this.stopTape(); this.power(0, snd); return this; }
  hiss(v = .12) { if (this.hs) { this.hs.fade(v, .3); if (!v) { this.hs.stop(.3); this.hs = null; } } else if (v) this.hs = play('static', { pos: this.pos, vol: v, loop: true, ref: 1.6 }); }
  snow(snd = .12) { this.stopTape(); this.u.mode.value = 1; this.power(1); this.hiss(snd); return this; }
  blue() { this.stopTape(); this.u.mode.value = 3; this.power(1, false); this.hiss(0); return this; }
  image(t) { this.u.mode.value = 2; this.u.a.value = t; this.u.mixk.value = 0; this.hiss(0); return this; }
  tex(t) { this.stopTape(); this.image(t); this.power(1, false); return this; }
  video(v) { this.stopTape(); this.vid = v; const t = v.tex || (v.tex = new THREE.VideoTexture(v)); t.colorSpace = THREE.NoColorSpace; this.image(t); this.power(1, false); v.currentTime = 0; const p = v.play(); if (p && p.catch) p.catch(() => { }); return this; }
  slides(list) { this.stopTape(); this.list = list; this.lt = 0; this.li = -1; this.u.mode.value = 2; this.power(1, false); this.hiss(0); for (const s of list) still(s[1]); return this; } // [[с, картинка, приближение]]
  stopTape() { this.list = null; if (this.vid) { this.vid.pause(); this.vid = null; } }
  update(dt, t) {
    const u = this.u; this.mesh.visible = !this.zone || (W.vis && W.vis.has(this.zone)); if (!this.mesh.visible) { u.on.value = this.onT; this.lum = 0; return; } u.on.value = damp(u.on.value, this.onT, this.onT ? 9 : 14, dt); if (u.on.value < .004) u.on.value = 0; u.time.value = (t + this.pos.x) % 1000; let nz = this.nz || 0;
    if (this.list) { this.lt = this.sync ? this.sync() ?? this.lt + dt : this.lt + dt; let i = -1; for (let k = 0; k < this.list.length; k++) if (this.lt >= this.list[k][0]) i = k; if (i !== this.li) { this.li = i; if (i >= 0) { u.a.value = i > 0 ? still(this.list[i - 1][1]) : still(this.list[i][1]); u.b.value = still(this.list[i][1]); u.mixk.value = 0; this.cut = 1; } } u.mixk.value = Math.min(1, u.mixk.value + dt * 5); this.cut = damp(this.cut || 0, 0, 5, dt); nz = Math.max(nz, this.cut * .55); } u.noise.value = nz;
    this.lum = u.mode.value < .5 ? 0 : u.on.value * (.75 + .25 * Math.sin(t * 13 + this.pos.z) * Math.sin(t * 7.7)); if (u.mode.value === 3) this.col.setRGB(.2, .35, 1); else this.col.setRGB(.62, .74, 1);
  }
}
// подсветка комнаты от ближайших экранов
export class Glow { constructor(n = 2) { this.l = [...Array(n)].map(() => { const p = new THREE.PointLight(0x99bbff, 0, 9, 1.7); W.scene.add(p); return p; }); this.force = []; } update(eye, dt) { const c = D.tvs.filter(v => v.lum > .02 && v.mesh.visible).map(v => [v.pos.distanceTo(eye), v]).sort((a, b) => a[0] - b[0]); const src = [...this.force.map(f => ({ p: f.p(), c: f.c, i: f.i(), d: f.d || 9 })), ...c.slice(0, 6).map(([, v]) => ({ p: v.pos.clone().addScaledVector(v.n, .45), c: v.col, i: v.lum * .85, d: 7 }))].filter(s => s.i > .001); this.l.forEach((l, i) => { const s = src[i]; if (!s) { l.intensity = damp(l.intensity, 0, 14, dt); return; } l.position.copy(s.p); l.color.copy(s.c); l.intensity = s.i; l.distance = s.d; }); } }
// камеры наблюдения: живая картинка из того же мира
export class CCTV { constructor(w = 320, h = 240) { this.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); this.cam = new THREE.PerspectiveCamera(74, w / h, .1, 60); this.out = new THREE.WebGLRenderTarget(w, h, { depthBuffer: false }); this.n = 0; this.m = new THREE.ShaderMaterial({ vertexShader: 'varying vec2 vUv; void main(){ vUv=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: 'varying vec2 vUv; uniform sampler2D t; uniform float k; void main(){ vec3 c=texture2D(t,vUv).rgb*k; float l=dot(c,vec3(.3,.59,.11)); l=l/(l+.35)*1.25; gl_FragColor=vec4(pow(vec3(l)*vec3(.82,1.,.90),vec3(.55)),1.); }', uniforms: { t: { value: this.rt.texture }, k: { value: 3.4 } }, depthTest: false }); } shoot(scene, p, look, blit, hide) { this.cam.position.copy(p); this.cam.lookAt(look); this.cam.updateMatrixWorld(); const R = G.R, vis = []; for (const o of hide || []) { vis.push([o, o.visible]); o.visible = false; } const s = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; R.setRenderTarget(this.rt); R.clear(); R.render(scene, this.cam); R.shadowMap.autoUpdate = s; for (const [o, v] of vis) o.visible = v; blit(this.m, this.out); } get tex() { return this.out.texture; } }
