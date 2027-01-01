#!/usr/bin/env python3
"""Referee test of Theorem C for r = 0..RMAX, using offline2 (no pruning) and
offline2_f1 (same search with the 'B decreasing' prune), and comparing them."""
import subprocess, sys, os

here = os.path.dirname(os.path.abspath(__file__))
RMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 6


def trains(r):
    n = r + 8
    a, b, c, d, e = n - 4, n - 3, n - 2, n - 1, n
    R = list(range(4, r + 4))
    P = [2] + R + [b, 3, c, e, 1, d, a]
    Q = [2] + R + [b, 3, c, e, a, 1, d]
    assert sorted(P) == list(range(1, n + 1)) and sorted(Q) == list(range(1, n + 1))
    assert len(P) == n and len(Q) == n
    # common prefix length
    cp = 0
    while P[cp] == Q[cp]:
        cp += 1
    assert cp == n - 3, (cp, n)
    return P, Q


def run(exe, mode, t):
    out = subprocess.run([os.path.join(here, exe), "train", str(mode)] + [str(x) for x in t],
                         capture_output=True, text=True, check=True).stdout.split()
    return int(out[0]), int(out[1])


ok = True
print("r  n  train  any  shift2-first  leave-2   (states visited: any/shift/leave)   F1-pruned agrees")
for r in range(RMAX + 1):
    P, Q = trains(r)
    for name, t, expect in (("P", P, (1, 1, 0)), ("Q", Q, (1, 0, 1))):
        res = [run("offline2", m, t) for m in (0, 1, 2)]
        res_f1 = [run("offline2_f1", m, t) for m in (0, 1, 2)]
        got = tuple(x[0] for x in res)
        agree = got == tuple(x[0] for x in res_f1)
        good = got == expect and agree
        ok &= good
        print(f"{r}  {len(t):2d}  {name}  {got[0]}    {got[1]}             {got[2]}        "
              f"({res[0][1]}/{res[1][1]}/{res[2][1]})   {agree}   {'OK' if good else 'MISMATCH'}   {' '.join(map(str, t))}")
print("ALL AS THEOREM C SAYS" if ok else "SOME MISMATCH")
