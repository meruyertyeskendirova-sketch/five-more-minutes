// После главы 2: титры, страница журнала выдачи и звонок в темноте.
import { P, S, D, G, U, X, key, clamp, wait, until, play, say, music, store, obj } from './stage.js';
import { mouse } from '../core.js';
import { stopAll } from '../audio.js';
export const CREDITS2 = `<h1>ЕЩЁ ПЯТЬ МИНУТ</h1><p>Глава 2. «Лишние этажи»</p>
<h4>Марк</h4><p>14 лет. В наличии: 2 шт.</p><h4>Соня</h4><p>7 лет. Лежала не в том пакете</p><h4>Тёма</h4><p>8 лет. Просто не хотел спать</p><h4>Чух</h4><p>следует без остановок. До последней</p><h4>Баба Нюра</h4><p>всех накормила</p><h4>Чистюля</h4><p>уборка окончена</p><h4>Профилактика</h4><p>записана на кассету. Не перематывать</p><h4>Ниппель</h4><p>гусь надувной, 1 шт. Сдулся</p><h4>Ирма</h4><p>наконец одета</p><h4>Дед Мороз</h4><p>подарки розданы</p><h4>Косой</h4><p>верхняя половина. Нижняя ещё где-то ходит</p><h4>Абонент</h4><p>временно недоступен</p><h4>Вера Климова</h4><p>молчит двадцать семь лет</p><h4>Виктор Ладов</h4><p>папа</p>
<h4>Сценарий, код, модели, музыка</h4><p>сделано Claude по идее автора игры</p><h4>Модели и свет</h4><p>Blender 5.3 · three.js</p><h4>Голоса людей</h4><p>ElevenLabs (elevenlabs.io)<br>Некоммерческое использование</p><h4>Голоса машин</h4><p>собраны из тех же записей<br>самодельным синтезатором речи</p>
<h4>В здании находились</h4><p>214 человек</p><h4>С тех пор вошли</h4><p>19</p><h4>Вышли</h4><p>1</p><p style="margin-top:90px">Если в стекле вас двое —<br>посмотрите, кто моргнёт первым.</p>`;
const hold = async s => { const t = S.t; S.skip = false; await until(() => S.skip || S.t - t > s); S.skip = false; };
// ---------- журнал выдачи: строки проступают почерком
const ROWS = [['31.12.1999, 22:10', 'Зонт чёрный, 1 шт.', 'владелец'], ['31.12.1999, 23:41', 'Варежки на резинке, 1 пара.', 'мама'], ['31.12.1999, 23:52', 'Заяц плюшевый. Не выдан: не выиграли.', '—']], LAST = ['31.12.1999, 23:58', 'Мальчик, 14 лет, 1 шт. Говорит, что его зовут Марк.', 'ушёл сам'];
async function journal() {
  U.card(`<div class="jr"><h3>Журнал выдачи<small>ТЦ «Эдем». Бюро находок</small></h3><table><tr><th>Когда</th><th>Что</th><th>Кому</th></tr>${ROWS.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}<tr>${LAST.map((c, i) => `<td class="w" data-i="${i}"></td>`).join('')}</tr></table><p class="rd"></p><b class="st">ВЫДАНО</b></div>`, 'dark'); play('note', { vol: .8 }); const q = s => document.querySelector('#card ' + s);
  await wait(2.6); let skip = false; const write = async (e, t, v) => { let i = 0, sc = 0; const t0 = S.t; S.skip = false; await until(() => { const n = skip || S.skip ? t.length : Math.min(t.length, Math.floor((S.t - t0) * v)); if (S.skip) skip = true; if (n !== i) { i = n; if (e) e.textContent = t.slice(0, i); if (S.t > sc && !skip) { sc = S.t + .17; play('chalk' + (1 + i % 3), { vol: .22, rate: 1.7 }); } } return i >= t.length; }); };
  for (let i = 0; i < 3; i++) { await write(q(`.w[data-i="${i}"]`), LAST[i], 17); await wait(skip ? .05 : .4); } await wait(.8); q('.st')?.classList.add('on'); play('press', { vol: .9 }); await hold(2.6); skip = false; await write(q('.rd'), 'Вернуть до закрытия.', 9); await hold(3.2); U.card(''); await wait(1.4);
}
// ---------- целиком: чёрный экран уже наступил
export async function ending() {
  const g = S.gen; S.mode = 'film'; P.frozen = true; P.noFlash = true; G.fx.fade = 0; obj(''); music(); S.credits = true; stopAll(.05); U.showHud(false); store.del('save2'); store.set('done2', 1); S.cur = 'lift'; X.lift.shut(1); await wait(2.4);
  U.card(`<div class="credits">${CREDITS2}</div>`); const e = document.querySelector('#card .credits'), m = play('credits', { bus: 'music', vol: .9 }), DUR = 74; let t = 0; const f = dt => { t += dt * (key.Space || mouse.down ? 5 : 1); if (e) e.style.transform = `translate(-50%, ${-(e.offsetHeight + innerHeight * 1.05) * clamp(t / DUR)}px)`; if (t >= DUR) D.anim.delete(f); }; D.anim.add(f); await until(() => t >= DUR); U.card(''); m.stop(2); await wait(1.6); if (g !== S.gen) return;
  await journal();
  // звонок: кто-то звонит в «Эдем» голосом Марка
  const r = play('ring', { vol: .8, loop: true, rev: .6 }); await hold(3.6); r.stop(.05); play('pickup', { vol: 1 }); await wait(.9); U.showHud(true); const h = say('tel', { vol: 1 }); await until(() => h.done); await wait(.7); play('pickup', { vol: .8, rate: .9 }); await wait(1.2); U.showHud(false); play('hit_low', { vol: 1 }); U.card('ЕЩЁ ДВЕ МИНУТЫ<small>Глава 3. Продолжение следует</small>', 'big'); play('mel', { bus: 'music', vol: .5, rate: .72 }); await hold(9); U.card(''); await wait(1.4); S.cur = null; S.credits = false; if (g === S.gen && S.onEnd) S.onEnd();
}
