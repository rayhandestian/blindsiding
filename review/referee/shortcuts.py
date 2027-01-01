#!/usr/bin/env python3
"""Referee test of PROOFS.md section 2 (shortcuts a, b, c) and Lemma 2.

Two solvers for the full game W(k, L, n), F = all permutations:
  plain(...)    : SPEC only, explores EVERY move from every position (no short cut),
                  so that many losing positions get a value.
  short(...)    : Lemma 2 forced (pass the next number out at once),
                  (a) static test, (b) only options whose last S1-removal is the
                  last move (a forced pass-out from S1 counts), (c) forget the
                  largest remaining number at the bottom of the last stack.
They are compared on EVERY sorter-to-move position the plain solver reaches.
Variant short(..., count_passout=False) does NOT count a forced pass-out from S1
as touching S1, to see whether the remark in (b) is needed.
"""
import sys
from itertools import permutations

sys.setrecursionlimit(100000)


def run(k, L, n, count_passout=True, use_a=True, use_b=True, use_c=True):
    allp = list(permutations(range(1, n + 1)))
    ext = {}
    for t in allp:
        for i in range(n):
            ext.setdefault(t[:i], set()).add(t[i])
    ext = {p: sorted(v) for p, v in ext.items()}

    # ---------------- plain solver ----------------
    pm = {}

    def p_reveal(st, t, seen, out):
        need = min(n, t + L)
        if len(seen) >= need:
            return p_sorter(st, t, seen, out)
        res = True
        for x in ext[seen]:
            if not p_reveal(st, t, seen + (x,), out):
                res = False
        return res

    def p_sorter(st, t, seen, out):
        if out == n:
            return True
        key = (st, t, seen)
        if key in pm:
            return pm[key]
        r = False
        if st[k - 1] and st[k - 1][-1] == out + 1:
            if p_sorter(st[:k - 1] + (st[k - 1][:-1],), t, seen, out + 1):
                r = True
        for i in range(k - 1):
            if st[i]:
                ns = list(st)
                ns[i] = st[i][:-1]
                ns[i + 1] = st[i + 1] + (st[i][-1],)
                if p_sorter(tuple(ns), t, seen, out):
                    r = True
        if t < n:
            if len(seen) > t:
                if p_reveal((st[0] + (seen[t],),) + st[1:], t + 1, seen, out):
                    r = True
            else:
                ok = True
                for x in ext[seen]:
                    if not p_reveal((st[0] + (x,),) + st[1:], t + 1, seen + (x,), out):
                        ok = False
                if ok:
                    r = True
        pm[key] = r
        return r

    # ---------------- shortcut solver ----------------
    # a position also carries 'top' = largest number not yet forgotten (shortcut c)
    sm = {}
    static_memo = {}

    def normalize(st, out, top):
        """Lemma 2 + (c). Returns (st, out, top, touched_S1)."""
        st = list(st)
        touched = False
        changed = True
        while changed:
            changed = False
            for i in range(k):
                if st[i] and st[i][-1] == out + 1:
                    st[i] = st[i][:-1]
                    out += 1
                    if i == 0:
                        touched = True
                    changed = True
                    break
            if use_c and st[k - 1] and st[k - 1][0] == top and top > out:
                st[k - 1] = st[k - 1][1:]
                top -= 1
                changed = True
        return tuple(st), out, top, touched

    def static_ok(st, out):
        """(a): can the items now in the stacks be output in increasing order
        with nothing more arriving?  Plain search."""
        key = st
        if key in static_memo:
            return static_memo[key]
        items = sorted(x for s in st for x in s)
        if not items:
            static_memo[key] = True
            return True
        r = False
        nxt = items[0]
        if st[k - 1] and st[k - 1][-1] == nxt:
            r = static_ok(st[:k - 1] + (st[k - 1][:-1],), out)
        if not r:
            for i in range(k - 1):
                if st[i]:
                    ns = list(st)
                    ns[i] = st[i][:-1]
                    ns[i + 1] = st[i + 1] + (st[i][-1],)
                    if static_ok(tuple(ns), out):
                        r = True
                        break
        static_memo[key] = r
        return r

    def s_reveal(st, t, seen, out, top):
        need = min(n, t + L)
        if len(seen) >= need:
            return s_sorter(st, t, seen, out, top)
        return all(s_reveal(st, t, seen + (x,), out, top) for x in ext[seen])

    def s_sorter(st, t, seen, out, top):
        st, out, top, _ = normalize(st, out, top)
        if out == top:
            return True
        key = (st, t, seen, top)
        if key in sm:
            return sm[key]
        if use_a and not static_ok(st, out):
            sm[key] = False
            return False
        # enumerate positions reachable by voluntary shifts (+ normalization),
        # remembering whether the last S1-removal was the last thing that happened
        seenpos = {}
        stack = [((st, out, top), True)]
        while stack:
            (pos, elig) = stack.pop()
            if pos in seenpos and (seenpos[pos] or not elig):
                continue
            seenpos[pos] = elig or seenpos.get(pos, False)
            cst, cout, ctop = pos
            for i in range(k - 1):
                if cst[i]:
                    ns = list(cst)
                    ns[i] = cst[i][:-1]
                    ns[i + 1] = cst[i + 1] + (cst[i][-1],)
                    nst, nout, ntop, touched = normalize(tuple(ns), cout, ctop)
                    e = (i == 0) or (touched and count_passout)
                    stack.append(((nst, nout, ntop), e))
        r = False
        for (cst, cout, ctop), elig in seenpos.items():
            if cout == ctop:
                r = True
                break
            if t == n:
                continue
            if use_b and not elig:
                continue
            # take from this option
            if len(seen) > t:
                ok = s_reveal((cst[0] + (seen[t],),) + cst[1:], t + 1, seen, cout, ctop)
            else:
                ok = all(s_reveal((cst[0] + (x,),) + cst[1:], t + 1, seen + (x,), cout, ctop)
                         for x in ext[seen])
            if ok:
                r = True
                break
        sm[key] = r
        return r

    root = p_reveal(tuple(() for _ in range(k)), 0, (), 0)
    bad = 0
    nlose = 0
    example = None
    for (st, t, seen), v in pm.items():
        out = t - sum(len(s) for s in st)
        w = s_sorter(st, t, seen, out, n)
        if not v:
            nlose += 1
        if v != w:
            bad += 1
            if example is None:
                example = (st, t, seen, v, w)
    return root, len(pm), nlose, bad, example


if __name__ == "__main__":
    cases = [(2, 0, 5), (2, 1, 5), (2, 1, 6), (2, 2, 6), (3, 0, 5), (3, 1, 5), (3, 2, 5)]
    if len(sys.argv) > 1:
        cases = [tuple(map(int, a.split(","))) for a in sys.argv[1:]]
    for (k, L, n) in cases:
        for cp in (True, False):
            root, npos, nlose, bad, ex = run(k, L, n, count_passout=cp)
            print(f"k={k} L={L} n={n} count_passout_as_touching_S1={cp}: W={root}, "
                  f"positions compared={npos} (losing: {nlose}), disagreements={bad}"
                  + (f", first: {ex}" if ex else ""), flush=True)
