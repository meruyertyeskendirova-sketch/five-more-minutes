import { run } from '/tools/art.js';
import '/tools/art3.js';
note(await run('extra2', false));
const im = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = '/assets/tex/extra2.webp?' + Date.now(); }); const c = document.createElement('canvas'); c.width = c.height = 1400; c.getContext('2d').drawImage(im, 0, 0, 1400, 1400); await save('tools/out/ex2.png', await new Promise(r => c.toBlob(r, 'image/png')));
