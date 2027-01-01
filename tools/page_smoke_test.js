// Smoke test of docs/index.html in a headless DOM: load, click through games.
// Needs jsdom (npm install jsdom). Not part of `make test`.
//   NODE_PATH=/path/to/node_modules node tools/page_smoke_test.js
const { JSDOM } = require('jsdom');
const fs = require('fs');
const path = require('path').join(__dirname, '..', 'docs') + '/';
let html = fs.readFileSync(path + 'index.html', 'utf8');
html = html.replace('<script src="game.js"></script>', '<script>' + fs.readFileSync(path + 'game.js', 'utf8') + '</script>');
const errors = [];
const dom = new JSDOM(html, { runScripts: 'dangerously', pretendToBeVisual: true });
dom.window.addEventListener('error', e => errors.push(e.message));
const doc = dom.window.document;
const $ = id => doc.getElementById(id);
const tick = () => new Promise(r => dom.window.setTimeout(r, 0));
const buttons = () => Array.from(doc.querySelectorAll('#controls button'));
const msg = () => $('message').textContent;
async function click(b) { b.click(); await tick(); await tick(); }

async function playRandom(presetIdx, seed) {
  await click(doc.querySelectorAll('.preset')[presetIdx]);
  let r = seed;
  const rnd = () => (r = (r * 1103515245 + 12345) % 2147483648) / 2147483648;
  for (let step = 0; step < 200; step++) {
    const bs = buttons().filter(b => !b.disabled);
    if (bs.length === 0) break;
    await click(bs[Math.floor(rnd() * bs.length)]);
  }
  return msg();
}
async function playWithHint(presetIdx) {
  await click(doc.querySelectorAll('.preset')[presetIdx]);
  for (let step = 0; step < 300; step++) {
    const n = buttons().length;
    let moved = false;
    for (let i = 0; i < n && !moved; i++) {
      const b = buttons()[i];
      if (!b || b.disabled) continue;
      await click(b);
      if (/Sorted/.test(msg())) return msg();
      if (/Stuck/.test(msg())) { await click($('undo')); continue; }
      await click($('hint'));
      if (/^Yes/.test(msg())) moved = true; else await click($('undo'));
    }
    if (!moved) return 'no winning move found: ' + msg();
  }
  return 'too long';
}
(async () => {
  let fail = 0;
  for (const idx of [1, 3]) {      // the two games that cannot be won
    let sorted = 0, stuck = 0;
    for (let s = 1; s <= 100; s++) { const m = await playRandom(idx, s); if (/Sorted/.test(m)) sorted++; if (/Stuck/.test(m)) stuck++; }
    console.log(doc.querySelectorAll('.preset')[idx].textContent, ': 100 random games, sorted', sorted, 'stuck', stuck);
    if (sorted !== 0 || stuck !== 100) fail++;
  }
  for (const idx of [0, 2, 4, 5]) { // the games that can
    const m = await playWithHint(idx);
    console.log(doc.querySelectorAll('.preset')[idx].textContent, ': following the hints ->', m);
    if (!/Sorted/.test(m)) fail++;
  }
  console.log('script errors:', errors.length, errors.slice(0, 3));
  process.exit(fail || errors.length ? 1 : 0);
})();
