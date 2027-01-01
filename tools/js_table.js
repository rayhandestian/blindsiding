// Print W(k, L, n) from docs/game.js, for tests/test_js.py.
const { Game } = require('../docs/game.js');
const cases = JSON.parse(process.argv[2]);
const out = [];
for (const [k, L, n] of cases) {
  const g = new Game(k, L);
  out.push([k, L, n, g.W(n)]);
}
console.log(JSON.stringify(out));
