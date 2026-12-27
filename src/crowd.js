import { THREE, V3, tex, angDiff, clamp } from './core.js';
import { W, Actor } from './world.js';
import { B3 } from './core.js';
// 214 человек. Тело поделено на части (номер части лежит в прозрачности цвета вершин), поворот считает видеокарта:
// первой идёт голова, за ней плечи, таз; ступни переставляются четырьмя шагами, пальто и руки запаздывают.
const PARS = `
attribute vec4 iA; attribute vec4 iB; uniform float uT, uTilt, uPt, uFace; uniform vec3 uTo; vec3 cP_, cN_;
mat3 rY(float a){ float s=sin(a),c=cos(a); return mat3(c,0.,-s, 0.,1.,0., s,0.,c); }
mat3 rX(float a){ float s=sin(a),c=cos(a); return mat3(1.,0.,0., 0.,c,s, 0.,-s,c); }
mat3 rZ(float a){ float s=sin(a),c=cos(a); return mat3(c,s,0., -s,c,0., 0.,0.,1.); }
float s5(float a,float b,float x){ x=clamp((x-a)/(b-a),0.,1.); return x*x*x*(x*(x*6.-15.)+10.); }
float pelv(float t){ return s5(.13,.93,t); }
void people(vec3 p, vec3 n){
  float part=color.a, hs=iB.x, A=iA.z, sg=A<0.?-1.:1., sd=iA.w, t=(uT-iA.x)/iA.y; vec3 q=p/hs; float h=q.y;
  float pv=pelv(t), om=(pelv(t+.03)-pelv(t-.03))/.06, ch=s5(.06,.84,t), he=s5(0.,.60,t), live=smoothstep(.2,1.2,t), id=uT*(.7+sd*.5)+sd*40.;
  float a1=clamp((t-.10)/.20,0.,1.), a3=clamp((t-.52)/.20,0.,1.), b2=clamp((t-.30)/.22,0.,1.), b4=clamp((t-.74)/.18,0.,1.);
  float lead=.42*s5(0.,1.,a1)+.58*s5(0.,1.,a3), trail=.72*s5(0.,1.,b2)+.28*s5(0.,1.,b4), lL=sin(3.1416*a1)+sin(3.1416*a3)*.8, lT=sin(3.1416*b2)+sin(3.1416*b4)*.7;
  float sway=(lT-lL)*sg*.030, back=.02*(lL+lT), yaw; vec2 sh=vec2(sway+sin(id)*.006*live, sin(id*.7+2.)*.005*live-back*.3);
  if(part<.25){ // ноги
    bool L=part<.15; bool isLead=(L&&sg>0.)||(!L&&sg<0.); float f=isLead?lead:trail, l=(isLead?lL:lT)*(.7+sd*.5), w=smoothstep(.10,.84,h), k=clamp(h/.86,0.,1.);
    if(h<.16){ vec3 c=vec3(q.x,.09,-.03); mat3 m=rX(.38*l); q=c+m*(q-c); n=m*n; } q.y+=l*.070*(1.-smoothstep(.30,.86,k)); q.z+=l*.085*sin(3.1416*k); yaw=A*mix(f,pv,w); mat3 m=rY(yaw); q=m*q; n=m*n; q.xz+=(rY(A*pv)*vec3(sh.x,0.,sh.y)).xz*w;
  } else {
    float w=smoothstep(.88,1.34,h); yaw=A*mix(pv,ch,w);
    if(part<.45){ // руки: отстают и доходят по инерции
      float s=part<.35?1.:-1.; vec3 S=vec3(s*.160,1.345,0.); vec3 r=q-S; float dn=smoothstep(0.,-.50,r.y), aft=t>.84?exp(-(t-.84)*7.)*sin((t-.84)*17.)*.16:0.; float ab=s*(.05*om*(.7+sd*.6)+.02*sin(id*1.1+s)*live), lag=-sg*s*(.10*om)+aft*sg*s;
      float pt=s<0.?smoothstep(0.,1.,clamp(uPt*1.9-sd*.9,0.,1.)):0.; ab*=1.-pt; lag=lag*(1.-pt)-1.50*pt*(1.+.05*sin(id)*0.); mat3 m=rX(lag)*rZ(ab); vec3 r2=m*r; q=S+r2; n=m*n; yaw=A*ch;
    } else if(part<.55){ // туловище и пальто
      if(h<.86){ float d=.86-h, lg=pelv(t-.045)+(t>.9?exp(-(t-.9)*8.)*sin((t-.9)*20.)*.05:0.); yaw=A*mix(pv,lg,clamp(d*3.,0.,1.)); q.xz*=1.+.30*om*d*d*2.4; } float br=sin(id*1.6)*.004*live*smoothstep(1.,1.3,h); q.z+=br;
    } else { // пакет с головой
      vec3 N=vec3(0.,1.405,0.); float hy=A*(he-ch), tl=uTilt*(.30+.10*sd); mat3 m=rY(hy+.05*sin(id*.6)*live)*rX(-.02+.06*(s5(.5,.9,t)-s5(.05,.3,t))-iB.y*smoothstep(.3,.9,t))*rZ(tl); q=N+m*(q-N); n=m*n; yaw=A*ch;
    }
    mat3 m=rY(yaw); q=m*q; n=m*n; float up=smoothstep(.70,1.,h); vec3 o=rY(A*pv)*vec3(sh.x,0.,sh.y); q.xz+=o.xz*mix(1.,1.6,up); q.y-=back*.35;
  }
  cP_=q*hs; cN_=n;
}
`;
export class Crowd {
  constructor(m, dy = 0) {
    const a = this.a = new Actor({ zone: 'hall' }); a.slow = true; a.at = B3(0, 46 + dy, 1.3); W.scene.add(a.obj); this.obj = a.obj; const N = ['p0_man', 'p1_woman', 'p2_worker', 'p3_young', 'p4_man', 'p5_woman', 'p6_child', 'p7_guard'], C = W.models.crowd.scene, L = this.L = [];
    this.u = { uT: { value: -10 }, uTilt: { value: 0 }, uPt: { value: 0 }, uFace: { value: 1 }, uTo: { value: V3() } }; const vtx = this.vtx = { key: 'crowd', pars: PARS, norm: 'people(position,objectNormal); objectNormal=cN_;', begin: 'transformed=cP_;', col: 'vColor.a=1.;', u: this.u };
    for (let r = 0; r < 11; r++) for (let c = 0; c < 21; c++) { const h = Math.sin(r * 91.7 + c * 37.3) * 43758.5, f = h - Math.floor(h); L.push({ x: (c - 10) * m.dx + (f - .5) * .3, y: m.p[1] + r * m.dy + ((f * 7) % 1 - .5) * .4, k: f < .03 ? 7 : f < .16 ? 6 : Math.floor((f * 97) % 6), r, d: (f * 13) % 1, e: (f * 29) % 1, near: r < 3 }); }
    this.order(B3(1.9, 40.8 + dy, 0), B3(1.9, 37.2 + dy, 1.62)); const dm = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, vertexColors: true }); dm.onBeforeCompile = sh => { Object.assign(sh.uniforms, this.u); sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\n' + PARS).replace('#include <begin_vertex>', '#include <begin_vertex>\npeople(position,vec3(0.,1.,0.)); transformed=cP_;'); }; dm.customProgramCacheKey = () => 'crowdD';
    const cM = new THREE.Matrix4(), cQ = new THREE.Quaternion(), cE = new THREE.Euler(), cS = V3(), cT = V3(); this.inst = [];
    for (let k = 0; k < 8; k++) for (const near of [true, false]) { const w = L.filter(q => q.k === k && q.near === near); if (!w.length) continue; const src = C.getObjectByName(N[k] + (near ? '' : '_lo')), iA = new THREE.InstancedBufferAttribute(new Float32Array(w.length * 4), 4), iB = new THREE.InstancedBufferAttribute(new Float32Array(w.length * 4), 4); src.updateMatrixWorld(true); w.forEach((q, i) => { iA.setXYZW(i, q.t0, q.dur, q.A, q.d); iB.setXYZW(i, k === 6 ? .62 : 1, q.pitch, 0, 0); });
      src.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone(); g.setAttribute('iA', iA); g.setAttribute('iB', iB); const im = new THREE.InstancedMesh(g, a.mat(o.material.name, { row: 1, vertexColors: true }, 'crowd', vtx), w.length); w.forEach((q, i) => { cQ.setFromEuler(cE.set(0, q.y0, 0)); const s = .97 + q.d * .07; cM.compose(cT.set(q.x, 0, -q.y), cQ, cS.set(s, s, s)); im.setMatrixAt(i, cM); }); im.frustumCulled = false; im.castShadow = near; im.receiveShadow = true; im.customDepthMaterial = dm; a.obj.add(im); this.inst.push({ im, w }); }); }
    // мягкие тени под ногами
const cv = document.createElement('canvas'); cv.width = cv.height = 64; const x = cv.getContext('2d'), gr = x.createRadialGradient(32, 32, 2, 32, 32, 31); gr.addColorStop(0, '#f4f4f4'); gr.addColorStop(.25, '#d8d8d8'); gr.addColorStop(.55, '#6a6a6a'); gr.addColorStop(1, '#000'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64); const sm = this.shM = new THREE.MeshBasicMaterial({ color: 0, alphaMap: new THREE.CanvasTexture(cv), transparent: true, depthWrite: false, fog: false }), si = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), sm, L.length); L.forEach((q, i) => { const s = q.k === 6 ? .70 : 1.05; cM.makeScale(s, 1, s * .86); cM.setPosition(q.x, .012, -q.y); si.setMatrixAt(i, cM); }); si.frustumCulled = false; si.renderOrder = 1; a.obj.add(si);
  }
  // кто когда обернётся: первый — тот, кто прямо перед тобой, дальше волной
  order(first, eye) { let b = null, bd = 1e9; for (const q of this.L) { const d = Math.hypot(q.x - first.x, -q.y - first.z); q.fd = d; if (d < bd) { bd = d; b = q; } } this.first = b; for (const q of this.L) { q.y0 = Math.PI + (q.e - .5) * .30; const y = Math.atan2(eye.x - q.x, eye.z + q.y); let A = angDiff(q.y0, y); if (Math.abs(A) > 2.5 && q.d < .5) A -= Math.sign(A) * Math.PI * 2; q.A = A; q.t0 = q === b ? 0 : 2.3 + Math.hypot(q.x - b.x, q.y - b.y) * .165 + q.e * .9; q.dur = (q === b ? 3.1 : 1.75 + q.d * .95) * (Math.abs(A) / Math.PI * .5 + .5); q.pitch = q.k === 6 ? .16 : (q.d - .5) * .06; } }
  pose(t) { this.u.uT.value = t; } reset() { this.u.uT.value = -10; this.u.uTilt.value = 0; this.u.uPt.value = 0; }
}
