"""Reference for the promise version: the adversary must present a train that
is sortable offline by the same k stacks. Clarity over speed.

c(k, ell) = least n such that no sorter with lookahead ell sorts every
k-stack-sortable permutation of length n.
"""
import sys
from functools import lru_cache
from itertools import permutations
sys.path.insert(0, 'reference')
from ref import normalize, unloadable, closure, offline_sortable


def sortable_set(n, k):
    return {p for p in permutations(range(1, n + 1)) if offline_sortable(p, k)}


def promise_sorter_wins(n, k, ell, trains=None):
    if trains is None:
        trains = sortable_set(n, k)
    prefixes = set()
    for p in trains:
        for i in range(n + 1):
            prefixes.add(p[:i])
    nexts = {}
    for p in prefixes:
        if p:
            nexts.setdefault(p[:-1], []).append(p[-1])

    @lru_cache(maxsize=None)
    def win(stacks, j, taken, window):
        """taken: tuple of items already taken; window: items visible, not taken."""
        stacks, j = normalize(stacks, j)
        if not unloadable(stacks):
            return False
        revealed = taken + window
        if not window and len(taken) == n:
            return True
        for st, jj in closure(stacks, j):
            if ell == 0:
                ok = all(win((st[0] + (x,),) + st[1:], jj, taken + (x,), ())
                         for x in nexts.get(revealed, []))
            else:
                x, rest = window[0], window[1:]
                pushed = (st[0] + (x,),) + st[1:]
                t2 = taken + (x,)
                more = nexts.get(revealed, [])
                if more:
                    ok = all(win(pushed, jj, t2, rest + (r,)) for r in more)
                else:
                    ok = win(pushed, jj, t2, rest)
            if ok:
                return True
        return False

    empty = tuple(() for _ in range(k))
    if ell == 0:
        return win(empty, 0, (), ())
    w = min(ell, n)
    firsts = {p[:w] for p in trains}
    return all(win(empty, 0, (), f) for f in firsts)


if __name__ == '__main__':
    import time
    k = int(sys.argv[1]); nmax = int(sys.argv[2]); lmax = int(sys.argv[3])
    sets = {}
    for n in range(1, nmax + 1):
        t = time.time(); sets[n] = sortable_set(n, k)
        print('n=%d sortable=%d (%.1fs)' % (n, len(sets[n]), time.time() - t), flush=True)
    for ell in range(0, lmax + 1):
        row = []
        for n in range(1, nmax + 1):
            t = time.time()
            r = promise_sorter_wins(n, k, ell, sets[n])
            row.append('W' if r else 'L')
            print('  k=%d l=%d n=%d %s %.1fs' % (k, ell, n, row[-1], time.time() - t), flush=True)
            if not r: break
        print('k=%d l=%d:' % (k, ell), ' '.join(row), flush=True)
