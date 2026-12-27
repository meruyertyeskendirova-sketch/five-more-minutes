// Глава 2 «Лишние этажи»: собирает этажи, меню, пролог. Имена наружу те же, что у главы 1 (game.js).
import * as Q from './stage.js';
import { initGore, resetGore } from '../gore.js';
import { THREE, V3, B3, G, W, P, D, S, X, I, T, A, U, LV, KILL, clamp, lerp, damp, ease, noise1, rr, wait, until, play, say, sayw, stopAll, channel, Panel, tween, fadeTo, goLevel, loadCP, resume, initStage, tool, updateVis, waits } from './stage.js';
import { CPS, NOTES, WHERE, TAPES2 } from './data2.js';
import { lift } from './lift.js';
import { TVX } from '../tv.js';
import { input, mouse } from '../core.js';
import { updateProps } from '../props.js';
import { loadZone, loadModel, captureEnv, Nav, los } from '../world.js';
import './hubs.js';
import './tapes.js';
import './open.js';
import './depo.js';
import './food.js';
import './tech.js';
import './tele.js';
import './pool.js';
import './atel.js';
import './conc.js';
import './nii.js';
import './y99.js';
export { S, X, loadCP, resume };
export const CP = CPS.map(c => c[0]), CPN = Object.fromEntries(CPS.map(c => [c[0], c[2]])), SAVE = 'save2', FIRST = 'p0';
export const MODELS = ['props', 'props2', 'sonya', 'gore'], ZONES = ['lift'];
export function build() { U.setTapes(TAPES2); P.lcdM.map = null; X.gunP = new Panel(null, 0, 0, 0, 200, 264, { mesh: { material: null }, k: .9 }); P.vScan.traverse(o => { if (o.isMesh && o.material === P.lcdM) { o.material = X.gunP.m; const g = o.geometry = o.geometry.clone(), u = g.attributes.uv = g.attributes.uv.clone(); for (let i = 0; i < u.count; i++) u.setXY(i, 1 - u.getX(i), 1 - u.getY(i)); } }); tool('ГОТОВ'); initGore(); initStage(); lift.build(); }
export function update(dt, t) { Q.update(dt, t); }
// живой фон меню: лифт едет, ребёнок рисует
export function menuScene(dt, t) { S.t += dt; G.time = t; W.cur = 'lift'; const c = P.cam, m = menuScene.m ||= new THREE.PerspectiveCamera(), k = t * .12; c.position.set(.55 + Math.sin(k) * .18, 1.52 + Math.sin(k * 1.7) * .05, 1.35 + Math.cos(k * .8) * .12); m.position.copy(c.position); m.lookAt(-1.1 + Math.sin(k * 1.3) * .25, 1.02, 3.1); c.quaternion.copy(m.quaternion); if (c.fov !== 62) { c.fov = 62; c.updateProjectionMatrix(); } c.updateMatrixWorld(); lift.moving = 1; lift.update(dt, t); updateProps(dt, c.position); G.exposure = damp(G.exposure, 5.4, 3, dt); TVX.value = G.exposure; updateVis(); for (const n of W.vis) W.z[n].update(dt, t); for (const q of D.tvs) q.update(dt, t); X.glow.update(c.position, dt); X.dust.p.visible = false; if ((S.mb = (S.mb ?? 8) - dt) < 0) { S.mb = rr(6, 14); const z = W.z.lift; tween(.6, q => { z.k = q >= 1 ? 1 : .25 + .75 * Math.random(); }); play('light_flick', { vol: .2 }); } if (A.ctx || A.fake) channel('music', 'menu2', { vol: .75, fade: 2 }); }
export async function toMenu() { S.gen++; waits.length = 0; S.mode = 'menu'; stopAll(.6); G.fx.fade = 0; U.showHud(false); U.card(''); await goLevel(null); if (S.mode !== 'menu') return; loadCP('h2', {}); S.gen++; waits.length = 0; stopAll(.1); S.mode = 'menu'; lift.tv.snow(0); P.flashOn = false; P.flash.intensity = 0; P.hasFlash = P.hasScan = false; P.vFlash.visible = P.vScan.visible = false; fadeTo(1, 1.2); U.showHud(false); }
export async function intro() { await resume('p0', {}); }
// что написать на чеке после смерти
export const death = (k, n) => { const K = KILL[k], tip = K.tips[(n - 1) % K.tips.length]; return { ...K.check, tip }; };
export const dev = { Nav, los, seen: Q.seen, S, X, I, T, P, W, D, G, A, LV, KILL, loadCP, resume, goLevel, die: Q.die, doScan: Q.doScan, waits, key: Q.key, input, mouse, B3, V3, lookDir: Q.lookDir, eyePos: Q.eyePos, lift, SC: Q.SC, CPS };
