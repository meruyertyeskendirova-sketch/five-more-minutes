import { THREE, V3, G, $, MAC, el, input, opt, store, initInput, initGfx, renderFrame, adapt, load, lock, unlock, full, isFull, fsBusy, calm, flushKeys, tickKeys, resize, clamp, pressed, tap, tex } from './core.js';
import { W, ZN, initWorld, loadZones, loadModel, captureEnv, updateVis } from './world.js';
import { A, loadIndex, initAudio, updateAudio, stopAll, pauseAudio, hushAll, play, warm, get } from './audio.js';
import { P, initPlayer } from './player.js';
import * as U from './ui.js';
import { initTouch, updateTouch } from './touch.js';
import * as Data from './data.js';
// глава выбирается адресом (#ch2) или последним выбором в меню; в памяти всегда только одна
const DEV = /[?&]dev/.test(location.search), OPEN2 = true;
const CH = !OPEN2 ? 1 : location.hash === '#ch2' ? 2 : location.hash === '#ch1' ? 1 : store.get('ch', 1) === 2 ? 2 : 1; let gm; try { gm = await import(CH === 2 ? './c2/game2.js' : './game.js'); } catch (e) { console.error(e); U.loadText('Не получилось загрузить игру: ' + e.message); throw e; }
const Game = gm, { TIPS } = Data, CPN = Game.CPN || Data.CPN, CP = Game.CP || Data.CP, SAVE = Game.SAVE || 'save', FIRST = Game.FIRST || 'start';
const { S } = Game; const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(72, 1, .04, 140); scene.add(cam); G.cam = cam; let time = 0, last = 0, paused = false, ready = false, gone = false, leave = false;
async function boot() {
  U.initUI(); initTouch({ pause: () => { if (live()) { unlock(); pause(true); } }, touch: () => { if (live() && A.ctx && A.ctx.state !== 'running') A.ctx.resume(); } });
  if (!document.createElement('canvas').getContext('webgl2')) { U.loadText('Браузер не показывает 3D (нет WebGL 2). Попробуй свежий Chrome, Edge, Firefox или Safari.'); return; }
  const cv = $('#view'); initInput(cv); try { initGfx(cv); } catch (e) { console.error(e); U.loadText('Видеокарта не отдала 3D. Закрой другие вкладки и открой игру ещё раз.'); return; } cv.addEventListener('webglcontextlost', e => { e.preventDefault(); if (gone) return; gone = paused = true; pauseAudio(true); unlock(); U.menu(null); U.stopCard('Телефон забрал у игры видеопамять. Сохранение цело.', 'Открыть заново', () => location.reload()); }); load.on = (a, b) => U.loading(a, b); initWorld(scene); const names = Game.MODELS || ['shurshik', 'hvataika', 'crowd', 'sonya', 'props', 'ladov', 'gore']; if (Game.ZONES) ZN.splice(0, ZN.length, ...Game.ZONES);
  await Promise.all([loadIndex(), loadZones(), ...names.map(loadModel), ...['800 20px Inter', '700 20px Check'].map(f => document.fonts.load(f).catch(() => { }))]); U.loadText('расставляю мебель'); await pause_(); initPlayer(scene, cam); Game.build(); for (const n of ['bag_c', 'receipt', 'standee']) tex(n); while (load.done < load.total) await pause_(30);
  U.loadText('зажигаю свет'); await pause_(); for (const n of ZN) { captureEnv(n); await pause_(); } resize(); await Game.toMenu(); U.loadText('включаю кассеты'); await pause_(); if (G.R.compileAsync && !DEV) { for (const n of ZN) W.z[n].group.visible = true; try { await Promise.race([G.R.compileAsync(scene, cam), pause_(9000)]); } catch (e) { console.warn(e); } } ready = true; if (!DEV) U.loadDone(); else U.loadDone(); showMenu(); requestAnimationFrame(frame);
}
const pause_ = (ms = 0) => new Promise(r => setTimeout(r, ms));
function toChapter(n) { leave = true; store.set('ch', n); history.replaceState(null, '', location.pathname + location.search + '#ch' + n); location.reload(); }
function showMenu() { const s = store.get(SAVE, null), has = s && CP.includes(s.cp); U.mainMenu({ ch: CH, chapter: OPEN2 ? toChapter : null, cont: () => { initAudio(); begin(() => Game.resume(s.cp, s.f)); }, fresh: () => { initAudio(); U.startCard(() => begin(() => { store.del(SAVE); if (CH === 1) Game.loadCP('start'); Game.intro(); })); } }, has ? CPN[s.cp] : null); }
function begin(f) { paused = false; U.menu(null); initAudio(); stopAll(.3); flushKeys(); lock(); full(); U.showHud(true); f(); }
function pause(v) { if (paused === v || S.mode === 'menu') return; paused = v; if (v) { unlock(); pauseAudio(true); U.showHud(false); U.pauseMenu({ resume: unpause, reload: () => { const s = store.get(SAVE, null) || { cp: FIRST }; pauseAudio(false); begin(() => Game.resume(s.cp, s.f)); }, quit: () => { pauseAudio(false); quit(); } }); } }
function unpause() { U.menu(null); U.showHud(true); paused = false; pauseAudio(false); flushKeys(); lock(); if (opt.fs) full(); }
function quit() { paused = false; unlock(); Game.toMenu(); showMenu(); }
addEventListener('pointerdown', () => { if (ready && S.mode === 'menu' && !A.fake) initAudio(); }); // музыка меню после первого щелчка
const live = () => ready && !paused && ['play', 'film'].includes(S.mode);
input.onLock = l => {
  if (l || !live() || input.fake || input.touch) return; if (!fsBusy()) { pause(true); return; } calm();
  setTimeout(() => { if (!live() || input.locked) return; if (isFull()) lock(); else pause(true); }, 700); // переход во весь экран может отпустить мышь: это не Esc, просим её обратно
};
input.onFree = () => { const w = setInterval(() => { if (S.mode === 'play' && !paused) { clearInterval(w); U.hint('Браузер не отдал мышь игре. Веди курсор к краю экрана, чтобы повернуться &nbsp; <kbd>W A S D</kbd> идти', 11); } }, 700); };
// на ноутбуке с сенсорным экраном: палец показывает кнопки, мышь и клавиши возвращают обычное управление
input.onMode = v => { if (v) { input.free = false; document.body.classList.remove('free'); try { document.exitPointerLock(); } catch { } if (live()) lock(); } else if (live()) { input.locked = false; lock(); } };
// экран телефона не гаснет, пока идёт игра
let wake = null; const awake = async () => { if (!input.touch || !navigator.wakeLock) return; const on = live() && !document.hidden; if (on && !wake) { wake = 1; try { wake = await navigator.wakeLock.request('screen'); wake.addEventListener('release', () => { wake = null; }); } catch { wake = null; clearInterval(wakeT); } } else if (!on && wake && wake.release) { wake.release(); wake = null; } }, wakeT = setInterval(awake, 3000);
input.onMiss = () => { if (live()) U.hint('Щёлкни по экрану, чтобы снова управлять взглядом', 5); };
if (!MAC) addEventListener('beforeunload', e => { if (live() && !leave) { e.preventDefault(); e.returnValue = ''; } }); // Ctrl+W во время игры
input.onKey = e => { if (e.code === 'Escape' && !input.locked && paused) { unpause(); return true; } if (e.code === 'Escape' && input.free && live()) { unlock(); pause(true); return true; } if ((e.code === 'KeyP') && ['play', 'film'].includes(S.mode) && !paused) { unlock(); pause(true); return true; } return false; };
// свернули или ушли на другую вкладку: игра на паузу, звук молчит и в меню
const sleep = h => { if (!ready || input.fake) return; if (h && live()) { unlock(); pause(true); } if (h) hushAll(true); else if (!paused && !turned) hushAll(false); };
addEventListener('visibilitychange', () => sleep(document.hidden)); window.gameSleep = sleep;
window.gameInsets = (...a) => ['il', 'it', 'ir', 'ib'].forEach((k, i) => document.documentElement.style.setProperty('--' + k, (a[i] || 0) + 'px'));
$('#view').addEventListener('click', () => { if (ready && !paused && ['play', 'film'].includes(S.mode) && !input.locked) lock(); });
S.onDeath = k => { unlock(); U.showHud(false); if (CH === 2) { S.deaths = (S.deaths || 0) + 1; U.deathMenu(Game.death(k, S.dn || 1), { retry: () => { const s = store.get(SAVE, null) || { cp: S.cp }; begin(() => Game.resume(s.cp, s.f)); }, quit }); return; } const chase = ['chase'].includes(S.cp), T = k === 'hv' ? (S.cp === 'bunny' ? TIPS.esc : TIPS.hv) : S.cp === 'dock' ? TIPS.dock : chase ? TIPS.chase : TIPS.sh, n = S.deaths = (S.deaths || 0) + 1; const tip = T[(n - 1) % T.length]; U.deathMenu(k === 'hv' ? { item: '1 × ПРИЗ', pack: 'УПАКОВКА ПОДАРОЧНАЯ', stamp: 'ВЫИГРАНО', who: 'Хватайка', tip } : { tip }, { retry: () => { const s = store.get('save', null) || { cp: S.cp }; begin(() => Game.resume(s.cp, s.f)); }, quit }); };
S.onEnd = next => { unlock(); if (next === 2 && OPEN2) { toChapter(2); return; } Game.toMenu(); showMenu(); };
const blackS = new THREE.Scene(); { const p = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.MeshBasicMaterial({ color: 0 })); blackS.add(p); }
export function draw() { if (S.full) { const o = Game.X.over, a = innerWidth / innerHeight, m = Game.X.ftv.mesh; m.scale.set(Math.min(1, (4 / 3) / a), Math.min(1, a / (4 / 3)), 1); renderFrame(o.scene, o.cam, time); } else renderFrame(scene, cam, time); }
export function sim(dt) { time += dt; if (S.mode === 'menu') Game.menuScene(dt, time); else Game.update(dt, time); updateAudio(dt, cam); tickKeys(); }
// телефон: что сейчас показать из кнопок; в портрете игра ждёт, пока его повернут
let turned = false; const fingers = dt => { const film = ready && !paused && (S.mode === 'film' || S.mode === 'dead' || !!S.credits), t = input.touch && innerHeight > innerWidth * 1.1 && live(); if (t !== turned) { turned = t; if (!paused) pauseAudio(t); document.body.classList.toggle('turn', t); } updateTouch(dt, { on: !turned && live() && S.mode === 'play', film: film && !turned, note: U.noteOpen(), act: U.canAct() || input.back, scan: P.hasScan && !input.back, lamp: P.hasFlash && !P.noFlash, lampOn: P.flashOn, crouch: P.crouch, back: !!input.back, digits: input.digits }); };
function frame(ts) { if (gone) return; requestAnimationFrame(frame); if (window.GAME && window.GAME.manual) return; const ms = ts - last; last = ts; if (ms > 0 && ms < 400) adapt(ms); const dt = clamp(ms / 1000, .001, .05); if (input.touch) fingers(dt); if (!paused && !turned) sim(dt); draw(); }
// кнопка «назад» на Android: в игре — пауза, на паузе — обратно в игру, в меню — шаг назад; false — можно закрывать
window.gameBack = () => { if (!ready || gone) return false; if (U.noteOpen()) { tap('KeyE'); return true; } if (live()) { unlock(); pause(true); return true; } if (paused) { unpause(); return true; } const m = document.querySelector('#menu.on h1'); if (m) return false; if (S.mode === 'menu') { showMenu(); return true; } if (S.mode === 'dead') { quit(); return true; } return true; };
if (DEV) window.GAME = Object.assign(Game.dev, { sim, draw, fingers, input, scene, cam, boot, begin, U, THREE, CH, st: () => ({ ready, paused, time, mode: S.mode, cp: S.cp, zone: W.cur }), unpause, pause, quit, step(n = 1, dt = 1 / 60, d = true) { for (let i = 0; i < n; i++) sim(dt); if (d) draw(); } });
boot().catch(e => { console.error(e); U.loadText('Не получилось загрузить игру: ' + e.message); });
