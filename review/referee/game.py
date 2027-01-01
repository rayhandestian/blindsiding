#!/usr/bin/env python3
"""Referee's own game solver, written from SPEC.md only.

wins(k, L, n, F) decides whether the sorter has a winning strategy against the
adaptive adversary, where F is the set of trains the adversary must stay inside
(F = all permutations gives W(k, L, n)).

No shortcut is used: every take / shift / out is tried, except that an "out" is
only tried when the item is the next number the output needs (SPEC says any
other out has lost).  Optional prune_f1=True additionally forbids putting an
item on top of a smaller one in the LAST stack (used only for the larger
Theorem-C corollary runs, and cross-checked against the unpruned solver).
"""
import sys
from itertools import permutations
from functools import lru_cache

sys.setrecursionlimit(100000)


def make_solver(k, L, n, F, prune_f1=False):
    F = [tuple(t) for t in F]
    prefixes = set()
    for t in F:
        for i in range(n + 1):
            prefixes.add(t[:i])
    ext = {}
    for pfx in prefixes:
        if len(pfx) < n:
            ext[pfx] = sorted({t[len(pfx)] for t in F if t[:len(pfx)] == pfx}) if len(F) < 50 else None
    if len(F) >= 50:
        # build extension table faster
        ext = {}
        for pfx in prefixes:
            if pfx:
                ext.setdefault(pfx[:-1], set()).add(pfx[-1])
        ext = {p: sorted(v) for p, v in ext.items()}

    memo = {}

    def reveal(stacks, t, seen, out):
        """Adversary extends 'seen' to length min(n, t+L); sorter must win for all."""
        need = min(n, t + L)
        if len(seen) >= need:
            return sorter(stacks, t, seen, out)
        return all(reveal(stacks, t, seen + (x,), out) for x in ext[seen])

    def sorter(stacks, t, seen, out):
        if out == n:
            return True
        key = (stacks, t, seen)
        r = memo.get(key)
        if r is not None:
            return r
        r = False
        # out
        if stacks[k - 1] and stacks[k - 1][-1] == out + 1:
            ns = stacks[:k - 1] + (stacks[k - 1][:-1],)
            r = sorter(ns, t, seen, out + 1)
        # shifts
        if not r:
            for i in range(k - 1):
                if stacks[i]:
                    x = stacks[i][-1]
                    if prune_f1 and i + 1 == k - 1 and stacks[k - 1] and stacks[k - 1][-1] < x:
                        continue
                    ns = list(stacks)
                    ns[i] = stacks[i][:-1]
                    ns[i + 1] = stacks[i + 1] + (x,)
                    if sorter(tuple(ns), t, seen, out):
                        r = True
                        break
        # take
        if not r and t < n:
            if len(seen) > t:
                x = seen[t]
                ns = (stacks[0] + (x,),) + stacks[1:]
                r = reveal(ns, t + 1, seen, out)
            else:  # blind: adversary chooses what the take delivers
                r = all(reveal((stacks[0] + (x,),) + stacks[1:], t + 1, seen + (x,), out)
                        for x in ext[seen])
        memo[key] = r
        return r

    def start():
        return reveal(tuple(() for _ in range(k)), 0, (), 0)

    return start, memo


def wins(k, L, n, F=None, prune_f1=False):
    if F is None:
        F = list(permutations(range(1, n + 1)))
    start, memo = make_solver(k, L, n, F, prune_f1)
    r = start()
    return r, len(memo)


if __name__ == "__main__":
    print("== sanity: one stack ==")
    for n in (1, 2, 3):
        for L in (0, 1, 2):
            print(f"W(1,{L},{n}) =", wins(1, L, n))
    print("SPEC example k=1: F={231}:", wins(1, 3, 3, [(2, 3, 1)]))

    print("== W(2,0,n) ==")
    for n in (1, 2, 3, 4, 5):
        print(f"W(2,0,{n}) =", wins(2, 0, n))

    print("== Proposition D: three trains, two stacks, blind ==")
    T1, T2, T3 = (2, 3, 5, 4, 1), (2, 4, 3, 5, 1), (2, 4, 5, 1, 3)
    print("F={T1,T2,T3}, L=0:", wins(2, 0, 5, [T1, T2, T3]))
    for sub in ([T1, T2], [T1, T3], [T2, T3], [T1], [T2], [T3]):
        print("  subset", sub, "L=0:", wins(2, 0, 5, sub))
    print("  F={T1,T2,T3}, L=1:", wins(2, 1, 5, [T1, T2, T3]))

    print("== Proposition E: two trains, two stacks, lookahead 1 ==")
    U1, U2 = (3, 2, 4, 6, 5, 1), (3, 2, 5, 4, 6, 1)
    print("F={U1,U2}, L=1:", wins(2, 1, 6, [U1, U2]))
    print("  F={U1}, L=1:", wins(2, 1, 6, [U1]), " F={U2}, L=1:", wins(2, 1, 6, [U2]))
    print("  F={U1,U2}, L=2:", wins(2, 2, 6, [U1, U2]))
    print("  F={U1,U2}, L=0:", wins(2, 0, 6, [U1, U2]))

    print("== W(2,1,n) ==")
    for n in (1, 2, 3, 4, 5, 6):
        print(f"W(2,1,{n}) =", wins(2, 1, n))
