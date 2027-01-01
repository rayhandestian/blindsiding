// The game of docs/SPEC.md, small enough to solve in a browser.
// A third implementation, written separately from the Python reference and
// the Rust solver. tests/test_js.py compares it with the tables in data/.
//
// A position is { stacks: [[..],[..]], out: j, window: [..], hidden: [..] }.
// Stacks are listed bottom first. `out` values (1..out) have left.
// `window` is what the sorter sees of the input; `hidden` is the rest, a set
// whose order the adversary has not fixed yet.

'use strict';

function Game(k, L) {
  this.k = k;
  this.L = L;
  this.memoWin = new Map();
  this.memoUnload = new Map();
}

Game.prototype.start = function (n, firstWindow) {
  var stacks = [];
  for (var i = 0; i < this.k; i++) stacks.push([]);
  var hidden = [];
  for (var v = 1; v <= n; v++) if (firstWindow.indexOf(v) < 0) hidden.push(v);
  return { stacks: stacks, out: 0, window: firstWindow.slice(), hidden: hidden };
};

function copy(p) {
  return { stacks: p.stacks.map(function (s) { return s.slice(); }), out: p.out,
           window: p.window.slice(), hidden: p.hidden.slice() };
}

function stacksKey(stacks) {
  return stacks.map(function (s) { return s.join(','); }).join('|');
}

function key(p) {
  return stacksKey(p.stacks) + ';' + p.out + ';' + p.window.join(',') + ';' + p.hidden.join(',');
}

// Moves. Each returns a new position or null if the move is not legal.
Game.prototype.shift = function (p, i) {           // i = 0 .. k-2
  if (i < 0 || i >= this.k - 1 || p.stacks[i].length === 0) return null;
  var q = copy(p);
  q.stacks[i + 1].push(q.stacks[i].pop());
  return q;
};
Game.prototype.outMove = function (p) {
  var last = p.stacks[this.k - 1];
  if (last.length === 0 || last[last.length - 1] !== p.out + 1) return null;
  var q = copy(p);
  q.stacks[this.k - 1].pop();
  q.out += 1;
  return q;
};
// take: `reveal` is the hidden value the adversary shows next (or, when the
// sorter is blind, the value the take delivers). Pass undefined if nothing is hidden.
Game.prototype.take = function (p, reveal) {
  var q = copy(p);
  if (this.L === 0) {
    if (q.hidden.length === 0) return null;
    var idx = q.hidden.indexOf(reveal);
    if (idx < 0) return null;
    q.hidden.splice(idx, 1);
    q.stacks[0].push(reveal);
    return q;
  }
  if (q.window.length === 0) return null;
  q.stacks[0].push(q.window.shift());
  if (q.hidden.length > 0) {
    var j = q.hidden.indexOf(reveal);
    if (j < 0) return null;
    q.hidden.splice(j, 1);
    q.window.push(reveal);
  }
  return q;
};
Game.prototype.inputLeft = function (p) { return p.window.length + p.hidden.length; };
Game.prototype.finished = function (p) {
  return this.inputLeft(p) === 0 && p.stacks.every(function (s) { return s.length === 0; });
};

// Could the items now in the stacks leave in increasing order if nothing else arrived?
Game.prototype.canUnload = function (stacks) {
  var kk = stacksKey(stacks);
  var c = this.memoUnload.get(kk);
  if (c !== undefined) return c;
  var k = this.k, m = Infinity, i, res;
  for (i = 0; i < k; i++) for (var b = 0; b < stacks[i].length; b++) m = Math.min(m, stacks[i][b]);
  if (m === Infinity) res = true;
  else {
    res = null;
    for (i = 0; i < k && res === null; i++) {
      var s = stacks[i];
      if (s.length && s[s.length - 1] === m) {
        var t = stacks.map(function (x) { return x.slice(); });
        t[i].pop();
        res = this.canUnload(t);
      }
    }
    if (res === null) {
      res = false;
      for (i = 0; i < k - 1 && !res; i++) {
        if (stacks[i].length) {
          var u = stacks.map(function (x) { return x.slice(); });
          u[i + 1].push(u[i].pop());
          res = this.canUnload(u);
        }
      }
    }
  }
  this.memoUnload.set(kk, res);
  return res;
};

// Everything the sorter can reach without a take (shifts and outs), itself included.
Game.prototype.options = function (p) {
  var seen = new Map(), todo = [p];
  seen.set(key(p), p);
  while (todo.length) {
    var q = todo.pop();
    var next = [this.outMove(q)];
    for (var i = 0; i < this.k - 1; i++) next.push(this.shift(q, i));
    for (var a = 0; a < next.length; a++) {
      var r = next[a];
      if (r && !seen.has(key(r)) && this.canUnload(r.stacks)) { seen.set(key(r), r); todo.push(r); }
    }
  }
  return Array.from(seen.values());
};

// What the adversary may do at a take from position p (already chosen by the sorter).
Game.prototype.reveals = function (p) {
  if (p.hidden.length === 0) return [undefined];
  return p.hidden.slice();
};

// Sorter to move. Can it always finish?
Game.prototype.sorterWins = function (p) {
  if (!this.canUnload(p.stacks)) return false;
  if (this.inputLeft(p) === 0) return true;
  var kk = key(p);
  var c = this.memoWin.get(kk);
  if (c !== undefined) return c;
  var opts = this.options(p), res = false;
  for (var a = 0; a < opts.length && !res; a++) {
    var o = opts[a], rv = this.reveals(o), all = true;
    for (var b = 0; b < rv.length && all; b++) {
      var q = this.take(o, rv[b]);
      if (!q || !this.sorterWins(q)) all = false;
    }
    if (all) res = true;
  }
  this.memoWin.set(kk, res);
  return res;
};

// The adversary's choice at a take from p: a value that leaves the sorter lost
// if there is one, otherwise the value that leaves it the fewest winning options.
Game.prototype.adversaryReveal = function (p, rng) {
  var rv = this.reveals(p);
  if (rv.length === 1) return rv[0];
  var losing = [], scored = [];
  for (var b = 0; b < rv.length; b++) {
    var q = this.take(p, rv[b]);
    if (!this.sorterWins(q)) losing.push(rv[b]);
    else {
      var good = 0, opts = this.options(q);
      for (var a = 0; a < opts.length; a++) {
        var rr = this.reveals(opts[a]), all = this.inputLeft(opts[a]) > 0;
        for (var c = 0; c < rr.length && all; c++) {
          var q2 = this.take(opts[a], rr[c]);
          if (!q2 || !this.sorterWins(q2)) all = false;
        }
        if (all || this.inputLeft(opts[a]) === 0) good++;
      }
      scored.push([good / Math.max(1, opts.length), rv[b]]);
    }
  }
  var pick = function (arr) { return arr[Math.floor((rng ? rng() : Math.random()) * arr.length)]; };
  if (losing.length) return pick(losing);
  scored.sort(function (x, y) { return x[0] - y[0]; });
  var best = scored.filter(function (x) { return x[0] === scored[0][0]; }).map(function (x) { return x[1]; });
  return pick(best);
};

// Does some sorter sort every train of length n?  (W(k, L, n) of the spec.)
Game.prototype.W = function (n) {
  var self = this, w = Math.min(this.L, n);
  function rec(first) {
    if (first.length === w) return self.sorterWins(self.start(n, first));
    for (var v = 1; v <= n; v++) {
      if (first.indexOf(v) < 0) {
        first.push(v);
        var ok = rec(first);
        first.pop();
        if (!ok) return false;
      }
    }
    return true;
  }
  return rec([]);
};

// The adversary's opening window: one from which the sorter is lost if there is one.
Game.prototype.adversaryOpening = function (n, rng) {
  var self = this, w = Math.min(this.L, n), found = null, any = [];
  function rec(first) {
    if (found) return;
    if (first.length === w) {
      if (any.length < 50) any.push(first.slice());
      if (!self.sorterWins(self.start(n, first))) found = first.slice();
      return;
    }
    for (var v = 1; v <= n; v++) if (first.indexOf(v) < 0) { first.push(v); rec(first); first.pop(); }
  }
  rec([]);
  if (found) return found;
  return any[Math.floor((rng ? rng() : Math.random()) * any.length)];
};

if (typeof module !== 'undefined') module.exports = { Game: Game, key: key };
