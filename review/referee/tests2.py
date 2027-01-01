#!/usr/bin/env python3
"""More referee tests, using game.py (SPEC-only solver).

1. Corollary of Theorem C as a game: F = {P, Q}, lookahead n-4 (sorter should
   lose), n-3 (sorter should win), n-5 (lose).
2. Lemma 4: W(k,0,n) equals "sorter wins on F = trains ending in 1".
3. c(2, L) for small L directly (restricted game on all offline-sortable trains).
"""
import sys, time
from itertools import permutations
from game import wins

what = sys.argv[1] if len(sys.argv) > 1 else "all"


def trains(r):
    n = r + 8
    a, b, c, d, e = n - 4, n - 3, n - 2, n - 1, n
    R = list(range(4, r + 4))
    return tuple([2] + R + [b, 3, c, e, 1, d, a]), tuple([2] + R + [b, 3, c, e, a, 1, d])


if what in ("all", "cor"):
    print("== Corollary as a game, F={P,Q} ==")
    rmax = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    for r in range(rmax + 1):
        P, Q = trains(r)
        n = r + 8
        t0 = time.time()
        res = {}
        for L in (n - 5, n - 4, n - 3):
            # unpruned solver for small r; for larger r the search is only feasible
            # in Python with the (elementary) 'last stack decreasing' prune
            if r <= 4:
                v, m = wins(2, L, n, [P, Q])
                v2, m2 = wins(2, L, n, [P, Q], prune_f1=True)
                assert v == v2
                res[L] = (v, "unpruned+pruned agree")
            else:
                v, m = wins(2, L, n, [P, Q], prune_f1=True)
                res[L] = (v, "pruned only")
        print(f"r={r} n={n}: " + ", ".join(f"L={L}: sorter wins={v} ({how})" for L, (v, how) in res.items())
              + f"   [{time.time() - t0:.1f}s]", flush=True)

if what in ("all", "lem4"):
    print("== Lemma 4: blind sorter, all trains vs trains ending in 1 ==")
    for k, ns in ((1, (2, 3, 4)), (2, (3, 4, 5, 6)), (3, (4, 5))):
        for n in ns:
            full = wins(k, 0, n)[0]
            F1 = [p for p in permutations(range(1, n + 1)) if p[-1] == 1]
            restr = wins(k, 0, n, F1)[0]
            print(f"k={k} n={n}: W={full}, ends-in-1 game={restr}", "OK" if full == restr else "MISMATCH", flush=True)


def sortable2(t):
    n = len(t)
    return wins(2, n, n, [t])[0]


if what in ("all", "c"):
    print("== c(2, L) directly: restricted game on all offline-sortable trains ==")
    Fs = {}
    for n in range(1, 9):
        t0 = time.time()
        Fs[n] = [p for p in permutations(range(1, n + 1)) if sortable2(p)]
        print(f"n={n}: {len(Fs[n])} sortable trains  [{time.time() - t0:.1f}s]", flush=True)
    for L, nmax in ((0, 6), (1, 7), (2, 8), (3, 8), (4, 8), (5, 8)):
        for n in range(max(1, L + 2), nmax + 1):
            t0 = time.time()
            v, m = wins(2, L, n, Fs[n], prune_f1=True)
            print(f"L={L} n={n}: sorter sorts all sortable trains = {v}  (positions {m}) [{time.time() - t0:.1f}s]", flush=True)
            if not v:
                print(f"  => c(2,{L}) = {n} (given that it wins for all smaller n, checked above or by Lemma 3)")
                break
