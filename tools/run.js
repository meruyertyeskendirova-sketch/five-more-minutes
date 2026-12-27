// Полное прохождение ботом: от меню до меню. В игру не входит.
BOT.rec = () => { // журнал: субтитры, задачи, подсказки, звуки, сохранения
  const B = BOT, G = GAME, R = B.R = []; let sub = '', ob = '', hi = '', cp = '', md = ''; const seen = new WeakSet(), T = () => +B.simT.toFixed(1); B.tickers.length = 0;
  B.tickers.push(() => {
    const s = B.sub().replace(/\n/g, ': '); if (s !== sub) { sub = s; if (s) R.push([T(), 'реплика', s]); }
    if (G.U.U.objT !== ob) { ob = G.U.U.objT; R.push([T(), 'ЗАДАЧА', ob]); }
    const h = document.querySelector('#hint'), ht = h.classList.contains('on') ? h.innerText : ''; if (ht !== hi) { hi = ht; if (ht) R.push([T(), 'подсказка', ht]); }
    if (G.S.cp !== cp) { cp = G.S.cp; R.push([T(), 'СОХРАНЕНИЕ', cp]); } if (G.S.mode !== md) { md = G.S.mode; R.push([T(), 'режим', md]); }
    for (const a of G.A.live) if (!seen.has(a)) { seen.add(a); if (!/^st_|^breath|^sh_step|^ui/.test(a.n)) R.push([T(), 'звук', a.n + (a.loop ? ' (фон)' : '')]); }
  });
};
BOT.press = txt => { const b = [...document.querySelectorAll('#menu button')].find(b => b.textContent.includes(txt)); if (!b) throw new Error('нет кнопки «' + txt + '»: ' + document.querySelector('#menu').innerText.slice(0, 200)); b.click(); };
BOT.reach = async (id, o = {}) => { // подойти к предмету и нажать
  const B = BOT, G = GAME, { P, S, I, B3 } = G, e = I.get(id), p = typeof e.p === 'function' ? e.p() : e.p, tx = p.x, ty = -p.z, z = o.z ?? Math.round(P.pos.y / 5) * 5, c = [];
  const px = P.pos.x, py = -P.pos.z, n = new G.Nav(Math.min(px, tx) - 7, Math.min(py, ty) - 7, Math.max(px, tx) + 7, Math.max(py, ty) + 7, z, .36, .3);
  for (const d of [1.0, 1.25, .8, 1.5]) for (let a = 0; a < 12; a++) { const x = tx + Math.cos(a / 12 * 6.283) * d, y = ty + Math.sin(a / 12 * 6.283) * d; c.push([Math.hypot(x - px, y - py) + d, x, y]); }
  c.sort((a, b) => a[0] - b[0]);
  for (const [, x, y] of c) {
    const q = n.path(P.pos, B3(x, y, z)); if (!q) continue; let ok = true;
    for (const w of q) { const r = await B.go(w.x, -w.z, { tol: .25, max: 12, stuck: .8, ...o }); if (!r.ok || r.until) { ok = !r.dead; break; } }
    if (S.mode === 'dead') return { ok: false, dead: true }; if (o.until && o.until()) return { ok: true, until: true }; if (!ok) continue;
    B.aim(p); await B.tick(1 / 60); B.aim(p); await B.tick(1 / 60); if (S.aim === e) return B.use(id);
  }
  return { ok: false, id, at: B.at() };
};
BOT.run = async (o = {}) => {
  const B = BOT, G = GAME, { S, P, I } = G, L = B.L = []; B.err = null; B.done = false; if (!B.R) B.rec();
  const note = (...a) => { L.push([+B.simT.toFixed(1), ...a]); };
  const must = (r, w) => { if (!r || !r.ok) throw new Error(w + ': ' + JSON.stringify(r) + ' ' + JSON.stringify(B.log.slice(-2)) + ' ' + S.cp); return r; };
  const talk = async (m = 40) => { await B.till(() => !G.A.subs.some(h => !h.done && !h.stopped && h.main), m); };
  const F = () => S.f, bx = () => P.pos.x, till = async (f, m, w) => must(await B.till(f, m), 'ждал: ' + w), dead = () => S.mode === 'dead';
  const tapeEnd = async () => { await till(() => S.tape, 6, 'кассета пошла'); await till(() => !S.tape, 90, 'кассета кончилась'); await B.step(.6); };
  const retry = async () => { note('ПОГИБ', S.cp); await B.till(() => S.dead, 9); for (let i = 0; i < 60 && ![...document.querySelectorAll('#menu button')].some(b => b.textContent.includes('Вернуть товар')); i++) { await B.adv(.1); await new Promise(r => setTimeout(r, 40)); } B.press('Вернуть товар'); await B.adv(1.4); };
  const sec = {
    async menu() {
      B.press(document.querySelector('#menu').innerText.includes('Продолжить') ? 'Новая игра' : 'Начать игру'); await B.adv(.2); B.press('Войти'); await till(() => S.mode === 'film', 3, 'вступление');
      if (o.skipIntro) { await B.adv(3); B.tap('Space'); } await till(() => S.mode === 'play' && !P.frozen, 90, 'начало игры'); await B.adv(1.5);
    },
    async start() { must(await B.go(0, -30.2), 'к дверям'); must(await B.use('sdoor'), 'двери'); await B.step(1.4); must(await B.go(0, -25.5), 'внутрь'); },
    async vest() {
      await B.step(1); await B.look(-5.87, -23, 2.35); await till(() => S.i === 1 && G.U.U.objT.includes('посветить'), 14, 'задача про фонарик');
      must(await B.go(3.6, -24.2), 'к стойке'); must(await B.use('flash'), 'фонарик'); await B.step(1); must(await B.use('gnote'), 'записка'); await B.step(3); B.tap('KeyE'); await B.step(.5); if (G.U.noteOpen()) throw new Error('записка не закрылась');
      await B.look(5.42, -20.6, 2.54); await till(() => S.tape, 12, 'реклама'); await till(() => !S.tape, 60, 'реклама кончилась'); await B.step(1); must(await B.path([[0, -19], [0, -15]]), 'в атриум');
    },
    async atrium() {
      await till(() => F().ring, 14, 'звонок'); must(await B.go(-5.1, -16.4), 'к таксофону'); must(await B.use('payph'), 'трубка'); await till(() => F().phone, 45, 'разговор'); await B.step(1.5);
      must(await B.path([[3, -12], [11.5, -11], [14.9, -9.2]]), 'к посту'); await B.look(15.965, -8.98, 1.42);
      for (const c of ['Digit1', 'Digit2', 'Digit3', 'Digit4']) { B.tap(c); await B.step(.15); } await B.step(1.6); if (F().sec) throw new Error('дверь открылась от неверного кода');
      for (const c of ['Digit2', 'Digit3', 'Digit5', 'Digit5']) { B.tap(c); await B.step(.15); } await B.step(2.2); if (!F().sec) throw new Error('код не сработал');
      must(await B.path([[15, -10], [17.5, -10], [19.6, -12.4]]), 'на пост'); await B.look(19.6, -13.76, 1.52); must(await B.use('lever'), 'рубильник'); await till(() => S.cp === 'power', 12, 'свет');
    },
    async power() {
      await talk(); must(await B.reach('scan'), 'сканер'); await B.step(1); await B.look(23.44, -11.2, 1.02); await B.step(4); must(await B.nav(18.6, -8), 'к телевизору'); must(await B.use('t1'), 'кассета 1'); await tapeEnd();
      must(await B.nav(17.5, -10), 'к двери поста'); must(await B.go(15, -10), 'с поста'); must(await B.nav(2.15, 18.6), 'к Островку'); await B.look(2.15, 19.94, 1.32); must(await B.use('slot'), 'замок');
      await till(() => F().need === 1, 30, 'реплика у замка'); await till(() => F().esc, 8, 'эскалатор'); must(await B.nav(6.6, 1), 'к эскалатору'); await B.step(3.4); must(await B.path([[6.95, -.6], [6.95, -3], [6.95, -11.4], [7, -14]]), 'наверх');
    },
    async gallery() {
      await B.step(1); must(await B.nav(0, -16.6), 'к радиоузлу'); must(await B.use('rdoor'), 'дверь радиоузла'); await B.step(1.4); must(await B.path([[0, -20], [.3, -23.5], [.5, -25.4]]), 'в радиоузел'); must(await B.use('t2'), 'кассета Ладова'); await tapeEnd();
      must(await B.path([[1.5, -24], [2.2, -23.6]]), 'к столу'); for (const n of ['recipe', 'list']) { must(await B.use(n), n); await B.step(2.5); B.tap('KeyE'); await B.step(.4); }
      must(await B.path([[.3, -23.5], [0, -20], [0, -16.5], [-12, -15.6], [-13.5, -9], [-13.6, -7.4], [-17.4, -7.4], [-18.4, -5.4], [-16.75, -4.2], [-16.8, -2.5], [-20.7, -2.2], [-20.7, -.6], [-19.8, 1.2], [-19.65, 2.9], [-18.2, 4.6], [-16.9, 5.5], [-13.6, 5.6]]), 'через «Силуэт»');
      must(await B.nav(-12, 16.8), 'к турникету 1'); must(await B.nav(12, 16.8), 'к турникету 2'); must(await B.nav(13.6, 15.4), 'к турникету 3'); must(await B.go(16.35, 15), 'к турникету'); await till(() => F().turn, 4, 'турникет'); await till(() => F().mk, 20, 'ставня Гастронома');
      must(await B.nav(13.5, 4.1), 'к решётке'); must(await B.use('gal'), 'решётка'); await B.step(2);
      must(await B.nav(13.5, -1), 'за решётку'); must(await B.nav(7.2, -13.8), 'к эскалатору'); must(await B.path([[6.95, -11.6], [6.95, -1], [6.6, 1]]), 'вниз'); must(await B.nav(-14.4, 0), 'к Гастроному'); must(await B.path([[-17.2, 0], [-19.2, 0]]), 'в Гастроном'); await till(() => S.cp === 'market', 5, 'Гастроном');
    },
    async market() {
      const hunted = () => G.sh.chasing || dead();
      for (let k = 0; k < 12 && !F().paid; k++) {
        if (dead()) await retry(); B.key('ControlLeft', false); if (F().paid) break;
        if (!F().s_mand || !F().s_oliv || !F().s_champ) { const r = await B.market(); note('Гастроном', JSON.stringify({ n: r.near, ch: r.chases, t: r.t, m: r.mode })); if (dead()) continue; if (!F().s_mand || !F().s_oliv || !F().s_champ) continue; }
        if (o.extras && !F().t_v_blog) {
          await B.nav(-42.6, -9.9, { crouch: true, until: hunted }); if (!hunted() && (await B.use('blog')).ok) { note('телефон блогера'); await B.till(() => hunted() || (!S.tape && F().t_v_blog), 40); } if (dead()) continue;
          if (!G.sh.chasing) { await B.nav(-42.5, 12.9, { crouch: true, until: hunted }); if (!hunted() && (await B.use('stor')).ok) { await B.adv(1.2); await B.path([[-42.5, 15.2], [-41.2, 17.9]], { crouch: true }); if (!dead() && (await B.use('t4')).ok) { note('кассета в подсобке'); await B.till(() => dead() || (!S.tape && F().t_v_guard2), 45); } await B.path([[-42.4, 16.2], [-42.5, 12.8]], { crouch: true }); } } if (dead()) continue;
        }
        let g = 0; while (G.sh.chasing && g++ < 60 && !dead()) { const f = B.farPoint(G.sh.pos); await B.nav(f[0], f[1], { run: true, until: () => !G.sh.chasing }); await B.step(.3); } if (dead()) continue;
        const q = await B.nav(-20.25, 10.1, { crouch: true, until: hunted }); if (hunted() || !q.ok) continue;
        if (!F().printed && !S.paying) { const u = await B.use('pay'); if (!u.ok) { note('касса не нажалась', JSON.stringify(u)); continue; } note('чек печатается'); }
        await B.go(-20.25, 8.98, { crouch: true, keep: true, tol: .2 }); await B.till(() => F().printed || dead(), 30); await B.till(() => dead() || (G.sh.dist() > 7 && !G.sh.chasing), 40); B.key('ControlLeft', false); if (dead()) continue;
        await B.go(-20.25, 10.1, { crouch: true }); if (dead()) continue; const u = await B.use('tok'); note('жетоны', u.ok, u.ok ? '' : JSON.stringify(u));
      }
      if (!F().paid) throw new Error('Гастроном не пройден');
    },
    async tokens() {
      for (let k = 0; k < 6 && bx() < -14.6; k++) { if (dead()) await retry(); await B.step(4.6); await B.nav(-17.3, 0, { crouch: k < 2, run: k >= 2, until: () => dead() || G.sh.chasing }); if (dead()) continue; await B.path([[-17.2, 0], [-13.4, 0]], { run: true }); }
      await B.step(1.5); must(await B.nav(6.6, 1), 'к эскалатору'); must(await B.path([[6.95, -.6], [6.95, -11.6], [7.2, -13.8]]), 'наверх'); must(await B.nav(13.5, -1), 'по галерее'); must(await B.nav(13.6, 15.2), 'к турникету'); must(await B.go(16.35, 15), 'к щели'); must(await B.use('turn'), 'жетон'); await B.step(1.2); must(await B.go(19.4, 15), 'в зал'); await till(() => S.cp === 'arcade', 3, 'зал');
    },
    async arcade() {
      for (let k = 0; k < 9 && !F().bunny; k++) {
        if (dead()) await retry(); let bad = false;
        for (const id of ['fuse1', 'fuse0']) {
          if (F()[id]) continue; const r = await B.reach(id, { crouch: true, until: dead }); if (dead()) { bad = true; break; } note(id, JSON.stringify(r)); if (!r.ok) throw new Error(id + ' ' + JSON.stringify(r));
          if (id === 'fuse0' && !F().t_v_mech) { const u = await B.reach('t5', { crouch: true, until: dead }); if (u.ok && !dead()) { await B.till(() => dead() || (!S.tape && F().t_v_mech), 45); note('кассета механика'); } }
        }
        if (bad || dead()) continue; await B.nav(37.4, -4.7, { crouch: true, until: dead }); if (dead()) continue; if (!F().put) must(await B.use('fbox'), 'щиток'); await B.step(.6); must(await B.use('claw'), 'автомат'); const c = await B.claw(); note('клешня', c.n, c.t); if (!F().bunny && !dead()) throw new Error('заяц не выигран');
      }
    },
    async bunny() {
      for (let k = 0; k < 8 && S.cp !== 'slot'; k++) { if (dead()) await retry(); await till(() => G.hv.esc || dead(), 20, 'сирена'); const r = await B.path([[38.1, -3.0], [38.1, -.4], [29, -.6], [18.4, -.6], [17.9, -3.2], [16.8, -4], [14.8, -4]], { run: true, tol: .6 }); note('побег', JSON.stringify(r)); await B.step(1.2); }
      if (S.cp !== 'slot') throw new Error('побег');
    },
    async slot() { await talk(); await B.step(1); must(await B.nav(7.2, -13.8), 'к эскалатору'); must(await B.path([[6.95, -11.6], [6.95, -1], [6.6, 1]]), 'вниз'); must(await B.nav(2.15, 18.6), 'к Островку'); await B.look(2.15, 19.94, 1.32); must(await B.use('slot'), 'номерок'); await till(() => G.sh.state === 'chase', 30, 'погоня'); },
    async chase() {
      const R = { run: true, tol: .5 };
      for (let k = 0; k < 9 && !F().crushed; k++) {
        if (dead()) await retry();
        if (S.i < 11) { await B.till(() => G.sh.state === 'chase', 20); for (const [p, m] of [[[[8, 10], [15, 8.5], [17, 8.5]], R], [[[28.4, 8.6], [28.7, 13.4]], R], [[[28.7, 16.6]], { crouch: true, tol: .5 }], [[[28.7, 20.6]], R], [[[41, 20.7]], R]]) { const r = await B.path(p, m); if (!r.ok) break; } if (dead()) continue; }
        await B.path([[42.2, 18], [42.8, 15.6], [48.5, 15.5], [54.4, 15.6], [54.4, 18.6], [53.1, 19.4]], R); await B.look(53, 18.28, 1.24); await B.till(() => S.pq || dead(), 20); if (dead()) continue; const u = await B.use('press'); note('пресс', JSON.stringify(u)); await B.till(() => F().crushed || dead(), 8);
      }
      await B.adv(9);
    },
    async barcode() {
      must(await B.path([[54.5, 19], [54.5, 15.6]]), 'к тюку'); note(await B.scan(52.6, 15.5, .85)); await till(() => F().code, 3, 'штрихкод'); await B.step(3); must(await B.path([[54.5, 19], [51, 23.2], [47, 23.2]]), 'через калитку'); must(await B.nav(41, 20.7), 'обратно');
      must(await B.path([[30, 20.7], [28.7, 18], [28.7, 16.2]]), 'к ставне'); must(await B.path([[28.7, 13.6]], { crouch: true }), 'под ставней'); must(await B.path([[28.6, 8.6], [17, 8.5], [14, 8.5]]), 'в атриум'); must(await B.nav(2.2, 18.4), 'к Островку');
      await B.look(2.15, 19.94, 1.32); must(await B.use('slot'), 'пропуск'); await B.step(3); must(await B.path([[0, 18.6], [0, 22.5]]), 'в Островок'); await till(() => S.cp === 'kids', 3, 'Островок');
    },
    async kids() {
      must(await B.nav(4.9, 22.8), 'к журналу'); await B.look(4.7, 21.36, 1.05); must(await B.use('jour'), 'журнал'); await B.step(3); B.tap('KeyE'); await B.step(.5); must(await B.nav(2.1, 33.2), 'к Соне'); await B.adv(9); must(await B.nav(-4.0, 34.2), 'к телевизору'); await B.path([[-4.3, 34.9]]);
      must(await B.use('t6'), 'кассета Климовой'); await tapeEnd(); await till(() => F().fin, 30, 'реплика'); must(await B.nav(2.1, 33.6), 'к Соне'); await B.path([[2.1, 34.2]]); await B.look(2.1, 35.9, 1.0); must(await B.use('sonya'), 'Соня'); await till(() => S.mode === 'film', 5, 'финал');
      await till(() => S.credits, 90, 'титры'); if (!o.slowCredits) G.key.Space = true; await till(() => !S.credits, 80, 'конец титров'); G.key.Space = false; { const n0 = S.onEnd; let nx = null; S.onEnd = n => { nx = n ?? 0; }; await till(() => nx !== null, 60, 'переход к главе 2'); S.onEnd = n0; note('конец главы, дальше глава', nx); }
    },
  };
  const names = Object.keys(sec);
  if (!B.real) { const a = await import('/src/audio.js'); a.initAudio(); await a.warm(Object.keys(G.A.idx.v)); } // в быстром режиме записи нужны заранее
  try {
    const i0 = o.from ? names.indexOf(o.from) : 0, i1 = o.to ? names.indexOf(o.to) : names.length - 1; if (i0 > 0 && !o.cont) await B.cp(o.from, o.flags);
    for (let i = i0; i <= i1; i++) { const t = B.simT; B.now = names[i]; await sec[names[i]](); note('✓ ' + names[i], +(B.simT - t).toFixed(1) + ' с'); } B.done = true;
  } catch (e) { B.err = e.message; note('СТОП', e.message, B.at().join(' ')); console.error(e); }
  return { L, err: B.err };
};
