// Рисует печать, вывески и плакаты на canvas и сохраняет их через локальный сервер.
export const ART = {};
export const reg = (path, w, h, fn, o = {}) => { ART[path] = { w, h, fn, q: 0.9, ...o }; };
const RED = '#c5281c', INK = '#2a1a12', CREAM = '#f4e8cc', GREEN = '#3f7d3a';
export const C = { RED, INK, CREAM, GREEN };
export function rng(s) { let a = s >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function text(c, s, x, y, size, o = {}) {
  c.save(); c.translate(x, y); if (o.rot) c.rotate(o.rot); c.font = `${o.style || ''} ${o.w || 'bold'} 100px ${o.f || '"Arial Black"'}`; c.textAlign = o.a || 'center'; c.textBaseline = o.b || 'middle';
  if (o.ls) c.letterSpacing = o.ls * 100 + 'px'; let k = size / 100; const m = c.measureText(s).width * k; let kx = k; if (o.max && m > o.max) { if (o.squeeze) kx = k * o.max / m; else { k *= o.max / m; kx = k; } }
  c.scale(kx * (o.sx || 1), k * (o.flip ? -1 : 1)); if (o.stroke) { c.lineWidth = o.sw * 100 / size * (size / 100) / k || 6; c.strokeStyle = o.stroke; c.lineJoin = 'round'; c.strokeText(s, 0, 0); }
  if (o.c !== null) { c.fillStyle = o.c || INK; c.fillText(s, 0, 0); } c.restore(); return m;
}
export function wrap(c, s, x, y, size, lh, max, o = {}) { // простой перенос строк
  c.font = `${o.style || ''} ${o.w || 'bold'} ${size}px ${o.f || '"PT Sans"'}`; const out = []; for (const par of s.split('\n')) { let l = ''; for (const w of par.split(' ')) { const t = l ? l + ' ' + w : w; if (c.measureText(t).width > max && l) { out.push(l); l = w; } else l = t; } out.push(l); }
  c.textAlign = o.a || 'left'; c.textBaseline = 'alphabetic'; c.fillStyle = o.c || INK; out.forEach((l, i) => c.fillText(l, x, y + i * lh)); return y + out.length * lh;
}
export function apple(c, x, y, s, o = {}) { // яблоко «Эдема»: s — ширина; y вниз
  c.save(); c.translate(x, y); c.scale(s / 100, s / 100 * (o.flip ? -1 : 1)); c.beginPath(); c.moveTo(0, -30);
  c.bezierCurveTo(-18, -48, -52, -38, -50, 0); c.bezierCurveTo(-48, 34, -26, 54, -10, 48); c.bezierCurveTo(-4, 46, 4, 46, 10, 48); c.bezierCurveTo(26, 54, 48, 34, 50, 0); c.bezierCurveTo(52, -38, 18, -48, 0, -30); c.closePath();
  if (o.line) { c.lineWidth = o.line; c.strokeStyle = o.c || RED; c.stroke(); } else { c.fillStyle = o.c || RED; c.fill(); }
  c.beginPath(); c.moveTo(0, -30); c.quadraticCurveTo(2, -48, 12, -58); c.lineWidth = 6; c.strokeStyle = o.stem || INK; c.lineCap = 'round'; c.stroke();
  c.beginPath(); c.moveTo(6, -44); c.bezierCurveTo(14, -66, 34, -68, 46, -60); c.bezierCurveTo(38, -44, 22, -38, 6, -44); c.fillStyle = o.leaf || GREEN; c.fill();
  if (o.face !== false && !o.line) { c.strokeStyle = o.fc || CREAM; c.lineWidth = 6; c.beginPath(); c.arc(0, 2, 24, 0.35, Math.PI - 0.35); c.stroke(); c.fillStyle = o.fc || CREAM; c.beginPath(); c.arc(-15, -6, 5, 0, 7); c.arc(15, -6, 5, 0, 7); c.fill(); }
  c.restore();
}
export function logo(c, x, y, h, o = {}) { // «ЭДЕМ» + яблоко, h — высота букв
  text(c, 'ЭДЕМ', x, y, h * 1.38, { f: '"Arial Black"', c: o.c || RED, ls: 0.02, stroke: o.stroke, sw: o.sw }); if (o.apple !== false) apple(c, x + h * 2.42, y - h * 0.42, h * 0.62, { c: o.c || RED, stem: o.c || INK, leaf: o.leaf || o.c || GREEN, fc: o.fc || CREAM });
}
export function barcode(c, x, y, w, h, digits, o = {}) {
  const r = rng(digits.split('').reduce((a, b) => a * 7 + +b || 3, 11)); c.fillStyle = o.c || '#15100c'; let px = 0; const total = 95, bars = [];
  while (px < total) { const g = 1 + Math.floor(r() * 3), b = 1 + Math.floor(r() * 3); bars.push([px, b]); px += b + g; }
  const k = w / px; bars.forEach(([p, b], i) => c.fillRect(x + p * k, y, b * k * 0.96, i % 12 === 0 ? h * 1.0 : h * 0.86)); if (o.text !== false) text(c, digits, x + w / 2, y + h * 0.98, h * 0.2, { f: '"PT Mono"', c: o.c || '#15100c', ls: 0.12 });
}
export function halftone(c, x, y, r, col, n = 9) { c.fillStyle = col; const s = r / n; for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const a = (i + (j & 1) * 0.5) * s, b = j * s * 0.87, d = Math.hypot(a, b) / r; if (d < 1) { c.beginPath(); c.arc(x + a, y + b, s * 0.62 * Math.sqrt(1 - d * d * 0.92), 0, 7); c.fill(); } } }
export async function save(path, cv, q) {
  const type = path.endsWith('.png') ? 'image/png' : path.endsWith('.jpg') ? 'image/jpeg' : 'image/webp'; const b = await new Promise(r => cv.toBlob(r, type, q)); const x = await fetch('/save?path=' + encodeURIComponent(path), { method: 'POST', body: b }); if (!x.ok) throw new Error('save ' + path); return b.size;
}
export async function run(filter = '', show = true) {
  await document.fonts.ready; const out = []; for (const [p, a] of Object.entries(ART)) { if (filter && !p.match(filter)) continue; const cv = document.createElement('canvas'); cv.width = a.w; cv.height = a.h; const c = cv.getContext('2d'); c.save(); await a.fn(c, a.w, a.h, cv); c.restore(); const n = await save(p, cv, a.q); out.push(p.split('/').pop() + ' ' + (n >> 10) + 'K'); if (show) { document.body.append(p, cv); } } return out.join(', ');
}
window.ART = ART; window.run = run;

// ---------- печать на Шуршике: развёртка пакета 2.96 x 1.34 м ----------
const BW = 0.98, BD = 0.5, BH = 1.34, BP = 2 * (BW + BD);
export const grin = { cx: BW / 2, hw: 0.36, up: [0.63, 0.07], lo: [0.42, 0.28], cut: [0.525, 0.175] };
export function bagFace(c) { // метры, y вниз от верха пакета: Y = BH - y
  const Y = y => BH - y, g = grin, cx = g.cx, cur = (k, t) => Y(k[0] + k[1] * t * t); c.lineJoin = c.lineCap = 'round';
  halftone(c, 0.115, Y(0.80), 0.085, RED, 8); halftone(c, BW - 0.115, Y(0.80), 0.085, RED, 8);
  c.strokeStyle = INK; c.lineWidth = 0.024; for (const s of [-1, 1]) { c.beginPath(); c.ellipse(cx + s * 0.205, Y(1.13), 0.115, 0.06, 0, Math.PI * 1.12, Math.PI * 1.88); c.stroke(); }
  apple(c, cx, Y(0.83), 0.115, { face: false });
  const gp = new Path2D(), cp = new Path2D(); for (let i = 0; i <= 40; i++) { const t = -1 + i / 20; gp[i ? 'lineTo' : 'moveTo'](cx + t * g.hw, cur(g.up, t)); cp[i ? 'lineTo' : 'moveTo'](cx + t * g.hw, cur(g.cut, t)); } for (let i = 40; i >= 0; i--) { const t = -1 + i / 20; gp.lineTo(cx + t * g.hw, cur(g.lo, t)); } gp.closePath();
  c.fillStyle = CREAM; c.fill(gp); c.save(); c.clip(gp); c.strokeStyle = '#7a2a1c'; c.lineWidth = 0.007; for (let i = -5; i <= 5; i++) { const x = cx + i * 0.068; c.beginPath(); c.moveTo(x, Y(0.75)); c.quadraticCurveTo(x + i * 0.003, Y(0.55), x * 0.97 + cx * 0.03, Y(0.36)); c.stroke(); } c.lineWidth = 0.009; c.stroke(cp); c.restore();
  c.strokeStyle = RED; c.lineWidth = 0.036; c.stroke(gp); c.strokeStyle = INK; c.lineWidth = 0.006; c.stroke(gp);
  c.lineWidth = 0.02; for (const s of [-1, 1]) { c.beginPath(); c.arc(cx + s * (g.hw + 0.012), Y(0.715), 0.05, s > 0 ? -1.1 : Math.PI - 0.5 + 0.3, s > 0 ? 0.9 : Math.PI + 1.3); c.stroke(); }
}
reg('blender/src2d/bag_print.png', 4096, 2048, (c, w, h) => {
  c.scale(w / BP, h / BH); const Y = y => BH - y; bagFace(c);
  logo(c, BW / 2 - 0.05, Y(0.225), 0.125); text(c, 'Отсюда не хочется уходить!', BW / 2, Y(0.105), 0.05, { f: '"PT Sans"', style: 'italic', max: 0.8 });
  // бок
  for (const [x0, r] of [[BW, 1], [BW * 2 + BD, -1]]) { c.save(); c.translate(x0 + BD * 0.27, Y(0.67)); c.rotate(-Math.PI / 2 * r); text(c, 'ТЦ «ЭДЕМ» · ул. Садовая, 5 · без выходных', 0, 0, 0.055, { f: '"PT Sans"', c: RED }); c.restore(); c.save(); c.translate(x0 + BD * 0.74, Y(0.67)); c.rotate(-Math.PI / 2 * r); text(c, 'ШУРШИК НАЙДЁТ · УПАКУЕТ · ДОСТАВИТ', 0, 0, 0.055, { f: '"Arial Black"', c: INK }); c.restore(); }
  // спина
  const bx = BW + BD; text(c, 'ДОСТАВКА', bx + BW / 2, Y(1.14), 0.15, { c: RED, max: 0.84 }); c.fillStyle = '#efe6d2'; c.fillRect(bx + 0.17, Y(0.98), 0.64, 0.46); c.strokeStyle = INK; c.lineWidth = 0.006; c.strokeRect(bx + 0.185, Y(0.965), 0.61, 0.43);
  barcode(c, bx + 0.24, Y(0.935), 0.5, 0.24, '4607123231200'); text(c, 'ШУРШИК, пакет-помощник', bx + BW / 2, Y(0.645), 0.034, { f: '"PT Sans"' }); text(c, 'Отдел доставки. Доступ: ВСЕ ДВЕРИ', bx + BW / 2, Y(0.595), 0.029, { f: '"PT Mono"', max: 0.56 });
  c.strokeStyle = INK; c.lineWidth = 0.014; for (const dx of [0.2, 0.36]) { c.beginPath(); c.moveTo(bx + dx, Y(0.2)); c.lineTo(bx + dx, Y(0.38)); c.moveTo(bx + dx - 0.05, Y(0.32)); c.lineTo(bx + dx, Y(0.385)); c.lineTo(bx + dx + 0.05, Y(0.32)); c.stroke(); } c.fillStyle = INK; c.fillRect(bx + 0.12, Y(0.175), 0.32, 0.012);
  text(c, 'НЕ СГИБАТЬ', bx + 0.69, Y(0.33), 0.06, { max: 0.42 }); text(c, 'НЕ МОЧИТЬ', bx + 0.69, Y(0.25), 0.06, { max: 0.42 }); text(c, 'НЕ БУДИТЬ', bx + 0.69, Y(0.17), 0.06, { max: 0.42, c: RED });
});

reg('blender/src2d/bag_clean_print.png', 4096, 2048, (c, w, h) => ART['blender/src2d/bag_print.png'].fn(c, w, h));
// язык-чек
reg('game/assets/tex/receipt.webp', 256, 2048, (c, w, h) => {
  c.fillStyle = '#efe9da'; c.fillRect(0, 0, w, h); const m = { f: '"PT Mono"', c: '#2b2622', w: 'bold' }; let y = 40; const L = (s, z = 22, d = 34, o = {}) => { text(c, s, w / 2, y, z, { ...m, max: w - 20, ...o }); y += d; };
  const R = (a, b) => { text(c, a, 12, y, 19, { ...m, a: 'left', w: 'normal', max: 160 }); text(c, b, w - 12, y, 19, { ...m, a: 'right', w: 'normal' }); y += 29; };
  L('ТЦ «ЭДЕМ»', 36, 44); L('КАССОВЫЙ ЧЕК'); L('31.12.1999  23:55', 19); L('- - - - - - - - - - -', 20);
  const it = ['ПОСЕТИТЕЛЬ', 'ПАКЕТ', 'ПОСЕТИТЕЛЬ', 'ПАКЕТ', 'РЕБЁНОК', 'ПАКЕТ МАЛ.', 'ПОСЕТИТЕЛЬ', 'ПАКЕТ', 'ОХРАННИК', 'ПАКЕТ БОЛ.']; for (let i = 0; y < h - 260; i++) { R(it[i % it.length], '1 ШТ'); if (i % 10 == 9) { L('ПОДЫТОГ ' + (i + 1), 22, 34); } } L('СПАСИБО', 34, 46); L('ЗА ПОКУПКУ!', 28, 46); barcode(c, 28, y, w - 56, 90, '4607123231200');
});
// пакеты на головах: атлас 3x2 (0..3 — лица, 4 — Сонин зайка, 5 — чистая бумага)
function kraft(c, x, y, w, h, seed) { const r = rng(seed); c.fillStyle = '#b48a58'; c.fillRect(x, y, w, h); for (let i = 0; i < 2600; i++) { c.fillStyle = r() < .5 ? 'rgba(70,45,20,.10)' : 'rgba(235,205,155,.10)'; c.fillRect(x + r() * w, y + r() * h, 1 + r() * 14, 1 + r() * 1.4); } for (let i = 0; i < 26; i++) { c.strokeStyle = r() < .5 ? 'rgba(60,38,18,.20)' : 'rgba(240,215,170,.20)'; c.lineWidth = 1 + r() * 2; c.beginPath(); let a = x + r() * w, b = y + r() * h; c.moveTo(a, b); for (let k = 0; k < 4; k++) { a += (r() - .5) * 170; b += (r() - .5) * 170; c.lineTo(a, b); } c.stroke(); } }
function marker(c, r, pts, w, col) { c.strokeStyle = col; c.lineCap = c.lineJoin = 'round'; for (let k = 0; k < 2; k++) { c.lineWidth = w * (k ? .55 : 1); c.beginPath(); pts.forEach(([a, b], i) => c[i ? 'lineTo' : 'moveTo'](a + (r() - .5) * 3, b + (r() - .5) * 3)); c.stroke(); } }
const arcp = (x, y, rx, ry, a, b, n = 22) => Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return [x + rx * Math.cos(t), y + ry * Math.sin(t)]; });
reg('game/assets/tex/bagface.webp', 1536, 1024, (c) => {
  const K = '#1d1512', R = '#b3241b'; for (let i = 0; i < 6; i++) { const x = (i % 3) * 512, y = (i / 3 | 0) * 512, r = rng(i + 5); c.save(); c.beginPath(); c.rect(x, y, 512, 512); c.clip(); kraft(c, x, y, 512, 512, i + 40); c.translate(x, y);
    const dot = (a, b, s) => { c.fillStyle = K; c.beginPath(); c.ellipse(a, b, s, s * 1.25, 0, 0, 7); c.fill(); };
    if (i < 4) { const e = [[155, 200], [357, 200]]; if (i == 0) { e.forEach(p => dot(...p, 26)); marker(c, r, arcp(256, 260, 130, 110, .25, Math.PI - .25), 17, R); } if (i == 1) { e.forEach(p => marker(c, r, arcp(p[0], p[1] + 14, 36, 34, Math.PI + .2, 2 * Math.PI - .2), 14, K)); marker(c, r, arcp(256, 250, 150, 130, .15, Math.PI - .15), 17, R); marker(c, r, [[110, 268], [402, 268]], 11, R); } if (i == 2) { e.forEach(p => { marker(c, r, arcp(...p, 40, 44, 0, 6.3), 12, K); dot(p[0] + 8, p[1] + 10, 14); }); marker(c, r, arcp(256, 270, 95, 80, .1, Math.PI - .1), 16, R); marker(c, r, [[196, 240], [196, 420], [190, 470]], 7, '#3a6ea8'); } if (i == 3) { e.forEach(p => { marker(c, r, [[p[0] - 28, p[1] - 28], [p[0] + 28, p[1] + 28]], 14, K); marker(c, r, [[p[0] + 28, p[1] - 28], [p[0] - 28, p[1] + 28]], 14, K); }); marker(c, r, arcp(256, 255, 140, 115, .2, Math.PI - .2), 17, R); for (let k = -3; k < 4; k++) marker(c, r, [[256 + k * 36, 330 - Math.abs(k) * 10], [256 + k * 36, 380 - Math.abs(k) * 14]], 8, R); }
      halftone(c, 90, 290, 38, 'rgba(190,50,40,.75)', 6); halftone(c, 422, 290, 38, 'rgba(190,50,40,.75)', 6); text(c, 'ЭДЕМ', 256, 470, 40, { c: 'rgba(170,40,30,.85)' }); }
    if (i == 4) { const cr = (pts, w, col) => { for (let k = 0; k < 3; k++) { c.globalAlpha = .75; marker(c, r, pts.map(([a, b]) => [a + (r() - .5) * 5, b + (r() - .5) * 5]), w * .6, col); } c.globalAlpha = 1; }; cr(arcp(165, 205, 44, 52, 0, 6.3), 12, '#23303f'); cr(arcp(347, 205, 44, 52, 0, 6.3), 12, '#23303f'); for (const x of [165, 347]) for (let k = 0; k < 26; k++) cr([[x - 22 + r() * 44, 180 + r() * 52], [x - 22 + r() * 44, 180 + r() * 52]], 6, '#2a57a5'); cr([[236, 262], [276, 262], [256, 286], [236, 262]], 14, '#d4568a'); cr([[256, 286], [256, 318]], 8, '#23303f'); cr(arcp(212, 312, 44, 34, .1, Math.PI - .2), 11, '#c22f28'); cr(arcp(300, 312, 44, 34, .2, Math.PI - .1), 11, '#c22f28'); for (const s of [-1, 1]) for (let k = 0; k < 3; k++) cr([[256 + s * 62, 272 + k * 16], [256 + s * 190, 250 + k * 34]], 5, '#444'); for (const x of [92, 420]) for (let k = 0; k < 16; k++) cr([[x - 26 + r() * 52, 290 + r() * 40], [x - 26 + r() * 52, 290 + r() * 40]], 6, '#ea8aa4'); c.save(); c.translate(256, 440); c.rotate(-.03); text(c, 'СОНЯ', 0, 0, 58, { f: '"Chalkboard SE"', c: '#2a57a5' }); c.restore(); }
    c.restore(); }
});
reg('game/assets/tex/mask.webp', 512, 512, (c, w, h) => { c.fillStyle = '#eae5da'; c.fillRect(0, 0, w, h); const r = rng(9); for (let i = 0; i < 900; i++) { c.fillStyle = 'rgba(120,100,80,.05)'; c.fillRect(r() * w, r() * h, 20 * r(), 2); } c.fillStyle = '#e79aa8'; for (const x of [92, 420]) { c.beginPath(); c.arc(x, 330, 46, 0, 7); c.fill(); } c.fillStyle = '#0a0808'; for (const x of [160, 352]) { c.beginPath(); c.ellipse(x, 215, 42, 54, 0, 0, 7); c.fill(); } c.strokeStyle = '#2a2a33'; c.lineWidth = 7; for (const x of [160, 352]) { c.beginPath(); c.ellipse(x, 215, 48, 60, 0, 0, 7); c.stroke(); } c.fillStyle = '#d3607c'; c.beginPath(); c.moveTo(226, 300); c.lineTo(286, 300); c.lineTo(256, 334); c.fill(); c.beginPath(); c.moveTo(256, 334); c.lineTo(256, 362); c.arc(226, 362, 30, 0, Math.PI * .8); c.moveTo(286 + 30, 362); c.arc(286, 362, 30, 0, Math.PI); c.stroke(); c.fillStyle = '#fff'; c.fillRect(238, 372, 17, 34); c.fillRect(257, 372, 17, 34); c.strokeRect(238, 372, 17, 34); c.strokeRect(257, 372, 17, 34); for (const s of [-1, 1]) for (let k = -1; k < 2; k++) { c.lineWidth = 4; c.beginPath(); c.moveTo(256 + s * 60, 332 + k * 10); c.lineTo(256 + s * 190, 326 + k * 34); c.stroke(); } });
