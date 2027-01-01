"""Machine check of the two-train family P_r, Q_r for two stacks (r >= 1, n = r + 8).

  P = 2, 4..r+3, b, 3, c, e, 1, d, a
  Q = 2, 4..r+3, b, 3, c, e, a, 1, d        with a=n-4, b=n-3, c=n-2, d=n-1, e=n

Claim: P can be sorted only if 2 has left stack 1 before the second item is
taken; Q only if 2 is still on stack 1 then; both can be sorted.
Uses only the reference solver (offline, whole train visible).
"""
import sys
sys.path.insert(0, 'reference')
from ref import make_solver

def trains(r):
    n = r + 8
    a, b, c, d, e = n - 4, n - 3, n - 2, n - 1, n
    run = list(range(4, r + 4))
    P = [2] + run + [b, 3, c, e, 1, d, a]
    Q = [2] + run + [b, 3, c, e, a, 1, d]
    assert sorted(P) == list(range(1, n + 1)) and sorted(Q) == list(range(1, n + 1))
    return tuple(P), tuple(Q)

def decisions(p):
    n = len(p)
    win = make_solver(n, 2, n)
    rest = tuple(p[2:])
    d = set()
    if win(((p[0], p[1]), ()), 0, rest, frozenset()):
        d.add('stay')
    if win(((p[1],), (p[0],)), 0, rest, frozenset()):
        d.add('move')
    return d

if __name__ == '__main__':
    rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    ok = True
    for r in range(0, rmax + 1):
        P, Q = trains(r)
        dP, dQ = decisions(P), decisions(Q)
        good = (dP == {'move'} and dQ == {'stay'})
        if r >= 1:
            ok = ok and good
        print('r=%d n=%d  P needs %s  Q needs %s  %s' % (r, r + 8, sorted(dP), sorted(dQ),
              'as claimed' if good else ('(r=0 is outside the claim)' if r == 0 else 'CLAIM FAILS')), flush=True)
    print('all r>=1 as claimed:', ok)
    sys.exit(0 if ok else 1)
