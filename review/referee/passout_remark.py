#!/usr/bin/env python3
"""Is the remark after shortcut (b) needed?  ("Passing the next number out can take
an item off S1 as well, and the solver counts that as touching S1.")

Shortcut solver (Lemma 2 forced + (b)) in two variants:
  variant T: a forced pass-out from S1 counts as touching S1   (as PROOFS.md says)
  variant F: it does not count (only voluntary 'shift 1' counts)
Variant T explores every eligible option from every position it reaches (no early
exit); variant F is then evaluated on the same positions and the values compared.
Full game, F = all permutations.
"""
import sys
from itertools import permutations

sys.setrecursionlimit(100000)


def build(k, L, n, count_passout, exhaustive):
    ext = {}
    for t in permutations(range(1, n + 1)):
        for i in range(n):
            ext.setdefault(t[:i], set()).add(t[i])
    ext = {p: sorted(v) for p, v in ext.items()}
    sm = {}

    def normalize(st, out):
        st = list(st)
        touched = False
        changed = True
        while changed:
            changed = False
            for i in range(k):
                if st[i] and st[i][-1] == out + 1:
                    st[i] = st[i][:-1]
                    out += 1
                    touched |= (i == 0)
                    changed = True
                    break
        return tuple(st), out, touched

    def reveal(st, t, seen, out):
        if len(seen) >= min(n, t + L):
            return sorter(st, t, seen, out)
        res = True
        for x in ext[seen]:
            if not reveal(st, t, seen + (x,), out):
                res = False
                if not exhaustive:
                    break
        return res

    def sorter(st, t, seen, out):
        st, out, _ = normalize(st, out)
        if out == n:
            return True
        key = (st, t, seen)
        if key in sm:
            return sm[key]
        seenpos = {}
        stack = [((st, out), True)]
        while stack:
            pos, elig = stack.pop()
            if pos in seenpos and (seenpos[pos] or not elig):
                continue
            seenpos[pos] = elig
            cst, cout = pos
            for i in range(k - 1):
                if cst[i]:
                    ns = list(cst)
                    ns[i] = cst[i][:-1]
                    ns[i + 1] = cst[i + 1] + (cst[i][-1],)
                    nst, nout, touched = normalize(tuple(ns), cout)
                    stack.append(((nst, nout), (i == 0) or (touched and count_passout)))
        r = False
        for (cst, cout), elig in seenpos.items():
            if cout == n:
                r = True
                continue
            if t == n or not elig:
                continue
            if len(seen) > t:
                ok = reveal((cst[0] + (seen[t],),) + cst[1:], t + 1, seen, cout)
            else:
                ok = True
                for x in ext[seen]:
                    if not reveal((cst[0] + (x,),) + cst[1:], t + 1, seen + (x,), cout):
                        ok = False
                        if not exhaustive:
                            break
            if ok:
                r = True
                if not exhaustive:
                    break
        sm[key] = r
        return r

    return reveal, sorter, sm


for arg in sys.argv[1:]:
    k, L, n = map(int, arg.split(","))
    revT, sortT, smT = build(k, L, n, True, True)
    root = revT(tuple(() for _ in range(k)), 0, (), 0)
    revF, sortF, smF = build(k, L, n, False, False)
    bad = 0
    ex = None
    lose = 0
    for (st, t, seen), v in list(smT.items()):
        out = t - sum(len(s) for s in st)
        w = sortF(st, t, seen, out)
        lose += (not v)
        if v != w:
            bad += 1
            if ex is None or sum(len(s) for s in st) < sum(len(s) for s in ex[0]):
                ex = (st, t, seen, v, w)
    print(f"k={k} L={L} n={n}: W={root}; positions={len(smT)} (losing {lose}); "
          f"variant F differs from variant T on {bad}" + (f"; e.g. {ex}" if ex else ""), flush=True)
