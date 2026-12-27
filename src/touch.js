// Управление пальцами. Слева джойстик, справа взгляд и кнопки; всё превращается в те же key, mouse и pressed, что и клавиатура,
// поэтому остальная игра про телефон ничего не знает
import { el, input, key, mouse, tap, clamp, opt } from './core.js';
const svg = d => `<svg viewBox="0 0 24 24" aria-hidden="true">${d}</svg>`, line = d => svg(`<path d="${d}"/>`);
export const ICON = {
  hand: line('M8.2 13V6a1.5 1.5 0 0 1 3 0v5.2M11.2 11V4.4a1.5 1.5 0 0 1 3 0V11M14.2 11V5.8a1.5 1.5 0 0 1 3 0V13.5c0 4-2.4 6.9-6 6.9-2.9 0-4.4-1.5-5.8-4l-2-3.6a1.45 1.45 0 0 1 2.5-1.5l2.3 3'),
  scan: line('M3.5 8V4.5H7M17 4.5h3.5V8M20.5 16v3.5H17M7 19.5H3.5V16M7.5 8.5v7M10.5 8.5v7M13 8.5v7M16.5 8.5v7'),
  sit: line('M12 4v10.5M7 10l5 5 5-5M4.5 19.5h15'), stand: line('M12 15V4.5M7 9l5-5 5 5M4.5 19.5h15'),
  lamp: line('M8.5 20.5h7V11l2.5-3.5v-4H6v4L8.5 11zM6 7.5h12M12 12.5v2.5'),
  run: line('M5 6l6 6-6 6M13 6l6 6-6 6'), pause: line('M8.5 5.5v13M15.5 5.5v13'), task: line('M8.5 7H19M8.5 12H19M8.5 17H19M4.8 7h.1M4.8 12h.1M4.8 17h.1'),
  back: line('M6.5 6.5l11 11M17.5 6.5l-11 11'), stick: svg('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3" fill="currentColor"/>'), skip: line('M5 6l6 6-6 6M13 6l6 6-6 6'),
};
// названия клавиш в подсказках превращаем в значки кнопок
const chip = (i, t = '') => `<kbd class="ic">${ICON[i]}</kbd>${t}`;
const SUB = [[/<kbd>Пробел<\/kbd> пропустить/g, 'Коснись экрана, чтобы пропустить'], [/<kbd>1<\/kbd>–<kbd>4<\/kbd>/g, 'касайся их пальцем'], [/<kbd>A<\/kbd> <kbd>D<\/kbd>/g, chip('stick')], [/<kbd>W A S D<\/kbd>/g, chip('stick')], [/<kbd>E<\/kbd>/g, chip('hand')], [/<kbd>Пробел<\/kbd>/g, chip('hand')], [/<kbd>F<\/kbd>/g, chip('lamp')], [/<kbd>(C|Ctrl)<\/kbd>/g, chip('sit')], [/<kbd>Shift<\/kbd>/g, chip('run')], [/<kbd>ЛКМ<\/kbd>/g, chip('scan')], [/<kbd>Tab<\/kbd>/g, chip('task')], [/<kbd>Q<\/kbd>/g, chip('back')], [/<kbd>Esc<\/kbd>/g, chip('pause')], [/ · или цифры на клавиатуре/g, ''], [/или набери цифры/g, 'или набери код справа']];
export const words = s => { if (!input.touch || !s || !(s.includes('<kbd>') || s.includes('цифры'))) return s; for (const [a, b] of SUB) s = s.replace(a, b); return s; };

const T = { root: null, b: {}, ptr: new Map(), stick: null, run: false, vis: '', skipT: 0, last: null };
const HOLD = { act: 'KeyE', scan: 'Mouse0' }, TAP = { sit: 'KeyC', lamp: 'KeyF', task: 'Tab', back: 'KeyQ' };
export function initTouch(o) { // o.pause — кнопка паузы
  const r = T.root = el('div'); r.id = 'pad'; r.hidden = true; const b = (n, i, t) => { const q = el('button', 'tb ' + n, ICON[i] + (t ? `<span>${t}</span>` : '')); q.type = 'button'; q.tabIndex = -1; q.dataset.b = n; q.setAttribute('aria-label', t || n); r.append(q); T.b[n] = q; };
  const st = T.st = el('div', 'stick', '<i></i>'); r.append(st); b('act', 'hand', ''); b('scan', 'scan', 'скан'); b('sit', 'sit', 'сесть'); b('lamp', 'lamp', 'фонарь'); b('run', 'run', 'бег'); b('back', 'back', 'отойти'); b('pause', 'pause', ''); b('task', 'task', ''); b('skip', 'skip', 'пропустить');
  const n = T.num = el('div', 'num'); for (const c of ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'С', '0']) { const q = el('button', 'tb', c); q.type = 'button'; q.tabIndex = -1; q.dataset.d = c; n.append(q); } r.append(n); document.querySelector('#hud').after(r);
  r.addEventListener('pointerdown', down); r.addEventListener('pointermove', move); for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) r.addEventListener(k, up); r.addEventListener('contextmenu', e => e.preventDefault());
  document.querySelector('#note').addEventListener('click', () => { if (input.touch) tap('KeyE'); }); T.pause = o.pause; T.touch = o.touch; addEventListener('blur', drop);
  // палец на компьютере с сенсорным экраном включает кнопки, мышь или клавиатура — убирает
  if (!/[?&]touch/.test(location.search)) { addEventListener('pointerdown', e => { if (e.pointerType === 'touch' && !input.touch) mode(true); }, true); addEventListener('keydown', e => { if (input.touch && /^(Key[WASD]|Arrow)/.test(e.code)) mode(false); }, true); addEventListener('mousemove', e => { if (input.touch && !matchMedia('(pointer: coarse)').matches && Math.hypot(e.movementX, e.movementY) > 6 && performance.now() - (T.tt || -1e9) > 1500) mode(false); }); addEventListener('touchstart', () => { T.tt = performance.now(); }, { passive: true, capture: true }); }
  mode(input.touch, true);
}
export function mode(v, first) { if (input.touch === v && !first) return; input.touch = v; input.aim = v ? 1.4 : 1; document.body.classList.toggle('touch', v); drop(); if (!v) T.root.hidden = true; if (!first && input.onMode) input.onMode(v); }
function drop() { for (const id of [...T.ptr.keys()]) end(id); T.run = false; input.ax = input.ay = 0; mouse.down = false; }
const U_ = () => clamp(Math.min(innerWidth, innerHeight) / 390, .8, 1.5), stop = e => { e.preventDefault(); e.stopPropagation(); };
function down(e, again) { // again — палец лежал на экране, пока панель была спрятана
  stop(e); const q = again === true ? null : e.target.closest('.tb'), p = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, t: performance.now(), t0: performance.now(), k: 'look', far: 0 }; try { T.root.setPointerCapture(e.pointerId); } catch { } T.ptr.set(e.pointerId, p);
  if (q && q.dataset.d) { p.k = 'num'; p.q = q; q.classList.add('on'); tap(q.dataset.d === 'С' ? 'Backspace' : 'Digit' + q.dataset.d); buzz(8); return; }
  T.touch && T.touch(); if (q) { const n = q.dataset.b; p.k = 'btn'; p.n = n; p.q = q; q.classList.add('on'); buzz(8); if (n === 'pause') { end(e.pointerId); T.pause && T.pause(); return; } if (n === 'skip') { tap('Space'); T.skipT = 0; return; } if (n === 'run') { T.run = !T.run; if (T.run) { tap('ShiftLeft'); key.KeyC = false; } return; } const h = HOLD[n]; if (h) { key[h] = true; tap(h); if (n === 'scan') mouse.down = true; } if (TAP[n]) tap(TAP[n]); return; }
  if (T.film) { p.k = 'film'; mouse.down = true; T.skipT = 2.6; return; } // касание в сценке показывает кнопку «пропустить»
  if (!T.stick && e.clientX < innerWidth * .44 && e.clientY > innerHeight * .18) { p.k = 'stick'; const R = 54 * U_(); p.cx = clamp(e.clientX, R * 1.15, innerWidth); p.cy = clamp(e.clientY, 0, innerHeight - R * 1.15); T.stick = p; T.st.classList.add('on'); T.st.style.left = p.cx + 'px'; T.st.style.top = p.cy + 'px'; drag(p, e.clientX, e.clientY); }
}
function move(e) {
  let p = T.ptr.get(e.pointerId); if (!p) { if (!(e.buttons & 1) || T.film || e.pointerType === 'mouse') return; down(e, true); p = T.ptr.get(e.pointerId); if (!p) return; } stop(e); const L = e.getCoalescedEvents && e.getCoalescedEvents().length > 1 ? e.getCoalescedEvents() : [e]; for (const q of L) step(p, q.clientX, q.clientY);
}
function step(p, x, y) {
  const now = performance.now(), dx = x - p.x, dy = y - p.y; p.x = x; p.y = y; p.far = Math.max(p.far, Math.hypot(x - p.x0, y - p.y0)); if (p.k === 'stick') { drag(p, x, y); return; }
  if (p.k === 'look' || (p.k === 'btn' && (p.n === 'act' || p.n === 'scan') && p.far > 9)) { if (!input.locked) return; const v = Math.hypot(dx, dy) / Math.max(1, now - p.t), k = 2.05 * (1 + clamp(v - .35, 0, 1.4) * .75) * 780 / Math.max(640, Math.min(1100, innerWidth)); mouse.dx += clamp(dx * k, -190, 190); mouse.dy += clamp(dy * k * .85, -150, 150); } p.t = now;
}
function drag(p, x, y) { // край кольца — шаг, далеко за кольцом — бег
  const R = 54 * U_(), dx = (x - p.cx) / R, dy = (y - p.cy) / R, l = Math.hypot(dx, dy), m = l < .14 ? 0 : clamp((l - .14) / .72), a = l || 1; input.ax = dx / a * m; input.ay = -dy / a * m; const far = l > (p.fast ? 1.35 : 1.7) && -dy / a > .1; if (far && !p.fast) { tap('ShiftLeft'); buzz(10); } p.fast = far; const s = Math.min(1, l) / a; T.st.firstChild.style.transform = `translate(${dx * s * R}px,${dy * s * R}px)`; T.st.classList.toggle('fast', far || T.run);
}
function up(e) { if (e.type !== 'lostpointercapture') stop(e); end(e.pointerId); }
function end(id) {
  const p = T.ptr.get(id); if (!p) return; T.ptr.delete(id); if (p.q) p.q.classList.remove('on'); if (p.k === 'btn') { const h = HOLD[p.n]; if (h) { key[h] = false; if (p.n === 'scan') mouse.down = false; } } if (p.k === 'film') mouse.down = false;
  if (p.k === 'stick') { T.stick = null; T.run = false; input.ax = input.ay = 0; T.st.classList.remove('on', 'fast'); T.st.style.left = T.st.style.top = ''; T.st.firstChild.style.transform = ''; }
  else if (p.k === 'look' && p.far < 10 && performance.now() - p.t0 < 260) { const q = document.querySelector('#prompt.on'); if (q && T.o && T.o.act) { const r = q.getBoundingClientRect(); if (p.x > r.left - 24 && p.x < r.right + 24 && p.y > r.top - 40 && p.y < r.bottom + 18) tap('KeyE'); } } // короткое касание самой надписи — то же действие
}
const buzz = ms => { try { navigator.vibrate && opt.buzz !== false && navigator.vibrate(ms); } catch { } };
export const shiver = a => { if (input.touch && a > .55) buzz(Math.round(70 * clamp(a))); };
// раз в кадр: что показать и какие клавиши держит джойстик. o: {on, film, note, act, scan, lamp, lampOn, crouch, back, digits, sit}
export function updateTouch(dt, o) {
  if (!input.touch || !T.root) return; T.o = o; const show = o.on || o.film; if (T.root.hidden === show) { T.root.hidden = !show; if (!show) drop(); } if (!show) return; if (T.film !== o.film) { T.film = o.film; drop(); T.skipT = 0; } T.skipT -= dt;
  const c = [o.film ? 'film' : 'play', o.act && 'can', o.scan && 'has-scan', o.lamp && 'has-lamp', o.lampOn && 'lit', o.crouch && 'low', o.back && 'has-back', o.digits && 'has-num', (T.run || (T.stick && T.stick.fast)) && 'fast', o.note && 'reading', o.film && T.skipT > 0 && 'can-skip'].filter(Boolean).join(' '); if (c !== T.vis) { T.vis = c; T.root.className = c; const s = T.b.sit; const w = o.crouch ? 'stand' : 'sit'; if (s.dataset.i !== w) { s.dataset.i = w; s.innerHTML = ICON[w] + `<span>${o.crouch ? 'встать' : 'сесть'}</span>`; } }
  const x = input.ax, y = input.ay; key.KeyW = y > .38; key.KeyS = y < -.38; key.KeyD = x > .38; key.KeyA = x < -.38; key.ShiftLeft = !!(T.stick && (T.run || T.stick.fast));
}
