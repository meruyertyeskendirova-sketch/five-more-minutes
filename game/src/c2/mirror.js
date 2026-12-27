// Настоящие зеркала. Мнимый глаз стоит за стеклом и смотрит в комнату через раму: кадр ровно с само стекло, лишнего не рисуется.
// Слой 5 — то, что видно только в зеркале. Сам Марк в зеркалах не отражается: тела у камеры нет, и по сюжету так и надо.
import { THREE, V3, G, LIGHT, clamp } from '../core.js';
import { W } from '../world.js';
export const ONLY = 5, MIR = [];
const VS = 'varying vec2 vU; void main(){ vU=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';
const FS = `uniform sampler2D t; uniform float cr, miss, k, wob, tm; uniform vec2 sz, c0, c1, c2; uniform vec3 tint, back; varying vec2 vU;
vec2 h2(vec2 p){ return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453); }
// осколки: ячейки в полярных координатах вокруг места удара, поэтому трещины идут лучами
void shard(vec2 q, vec2 c, float R, float s, inout float line, inout vec2 off, inout float gone){ vec2 d=q-c; float r=length(d); if(r>R) return; float N=13.; vec2 g=vec2(log(r*7.+1.)*2.1, (atan(d.y,d.x)/6.2831853+.5)*N); vec2 id=vec2(0.); float a=9., b=9.; for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ vec2 e=floor(g)+vec2(float(i),float(j)); vec2 w=vec2(e.x+s*7.,mod(e.y+N,N)); vec2 o=e+.5+.44*(h2(w)*2.-1.)-g; float l=dot(o,o); if(l<a){ b=a; a=l; id=w; } else if(l<b) b=l; } float ed=sqrt(b)-sqrt(a), w=.030+.030/(r*8.+.4); float f=1.-smoothstep(R*.82,R,r); line=max(line,(1.-smoothstep(0.,w,ed))*f); vec2 z=h2(id+3.1); off+=(z-.5)*.13*f; if(h2(id+9.7).x<miss*1.05) gone=1.; }
void main(){ vec2 u=vec2(1.-vU.x,vU.y), q=(vU-.5)*sz; float line=0., gone=0.; vec2 off=vec2(0.); if(cr>0.){ shard(q,c0,cr,1.,line,off,gone); if(cr>.5) shard(q,c1,(cr-.5)*1.2,2.,line,off,gone); if(cr>1.) shard(q,c2,(cr-1.)*1.4,3.,line,off,gone); }
 u+=off; u+=wob*vec2(sin(vU.y*17.+tm*3.),sin(vU.x*13.+tm*2.3))*.012; vec3 c=texture2D(t,clamp(u,.002,.998)).rgb*tint*k; vec2 b=min(vU,1.-vU)*sz; c*=mix(.72,1.,smoothstep(.0,.022,min(b.x,b.y))); c=mix(c, c*.35+vec3(.010,.011,.012), line); c=mix(c,back,gone); gl_FragColor=vec4(c,1.); }`;
const MC = new THREE.PerspectiveCamera(), Q = new THREE.Quaternion(), HALF = new THREE.Quaternion().setFromAxisAngle(V3(0, 1, 0), Math.PI), wp = V3(), nr = V3(), e = V3();
MC.layers.enable(ONLY); MC.matrixAutoUpdate = true;
export class Mirror {
  constructor(par, w, h, o = {}) {
    Object.assign(this, { w, h, res: 560, max: 13, on: true, hide: null, pre: null, fresh: false, tag: '', ...o }); if (LIGHT) this.res *= .55; const s = this.res / Math.max(w, h); this.rt = new THREE.WebGLRenderTarget(Math.max(8, Math.round(w * s)), Math.max(8, Math.round(h * s)), { type: THREE.HalfFloatType, samples: LIGHT ? 0 : 2, generateMipmaps: false });
    const v2 = (x, y) => new THREE.Vector2(x, y); this.u = { t: { value: this.rt.texture }, sz: { value: v2(w, h) }, cr: { value: 0 }, miss: { value: 0 }, k: { value: this.k || 1 }, wob: { value: 0 }, tm: { value: 0 }, c0: { value: v2(.12 * w, .16 * h) }, c1: { value: v2(-.24 * w, -.12 * h) }, c2: { value: v2(.20 * w, -.30 * h) }, tint: { value: V3(.80, .85, .83) }, back: { value: V3(.004, .0035, .003) } };
    this.m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.ShaderMaterial({ uniforms: this.u, vertexShader: VS, fragmentShader: FS })); par.add(this.m); MIR.push(this);
  }
  // насколько заметно зеркало с этой точки: 0 — не видно
  score(cam) { const m = this.m; if (!this.on || !m.visible) return 0; m.updateWorldMatrix(true, false); wp.setFromMatrixPosition(m.matrixWorld); nr.set(0, 0, 1).transformDirection(m.matrixWorld); e.copy(cam.position).sub(wp); const d = e.length(), f = e.dot(nr); if (f < .02 || d > this.max) return 0; let vis = false; const R = Math.hypot(this.w, this.h) / 2; Q.copy(cam.quaternion).invert(); e.copy(wp).sub(cam.position).applyQuaternion(Q); const th = Math.tan(cam.fov * Math.PI / 360), tw = th * cam.aspect; if (e.z < R && Math.abs(e.x) < -e.z * tw + R * 1.6 && Math.abs(e.y) < -e.z * th + R * 1.6) vis = true; return vis ? (f / d) * this.w * this.h / (d * d + .3) : 0; }
  draw(cam) {
    const m = this.m, R = G.R, l = m.worldToLocal(V3().copy(cam.position)), z = Math.max(.02, l.z); MC.position.set(l.x, l.y, -z).applyMatrix4(m.matrixWorld); m.getWorldQuaternion(Q); MC.quaternion.copy(Q).multiply(HALF); MC.updateMatrixWorld(true); MC.near = z; MC.far = z + 34; const P = MC.projectionMatrix; P.makePerspective(l.x - this.w / 2, l.x + this.w / 2, this.h / 2 - l.y, -this.h / 2 - l.y, z, MC.far); MC.projectionMatrixInverse.copy(P).invert();
    const undo = this.pre && this.pre(), off = [m, ...(this.hide ? this.hide() : [])].filter(o => o && o.visible); for (const o of off) o.visible = false; const sh = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; R.setRenderTarget(this.rt); R.clear(); R.render(W.scene, MC); R.setRenderTarget(null); R.shadowMap.autoUpdate = sh; for (const o of off) o.visible = true; undo && undo(); this.fresh = true;
  }
}
let fr = 0; // самое заметное зеркало — каждый кадр, второе — через кадр
export function drawMirrors(cam) { fr++; const L = []; for (const m of MIR) { const s = m.score(cam); if (s > .004) L.push([s, m]); } L.sort((a, b) => b[0] - a[0]); if (L[0] && (!LIGHT || fr % 2 || !L[0][1].fresh)) L[0][1].draw(cam); let n = 0; for (let i = 1; i < L.length && n < 1; i++) if (!L[i][1].fresh || (fr + i) % (LIGHT ? 6 : 2) === 0) { L[i][1].draw(cam); n++; } return L.length; }
export function dropMirrors() { for (const m of MIR) { m.rt.dispose(); m.m.geometry.dispose(); m.m.material.dispose(); m.m.removeFromParent(); } MIR.length = 0; }
// что-то, видимое только в зеркале
export const only = o => { o.traverse(q => q.layers.set(ONLY)); return o; };
export const crackTo = (m, v, tw, d = .35) => { const a = m.u.cr.value; return tw(d, k => { m.u.cr.value = a + (v - a) * clamp(k); }, x => 1 - (1 - x) * (1 - x)); };
