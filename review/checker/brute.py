#!/usr/bin/env python3
"""Plain brute-force version of the game in SPEC.md.  No shortcuts.

The position is the literal machine: the list of revealed items, how many of
them have been taken, the k stacks, and the output list.  The sorter may make
ANY legal move, including an "out" of a wrong item; the result is judged only
at the end (queue and all stacks empty): the sorter has won iff the output is
1, 2, ..., n.

  F is None      -> unrestricted game (adversary may reveal any unseen number)
  F is a list    -> restricted game (revealed prefix must begin some train of F)

memo=False gives a pure recursion with no table at all.
memo=True caches on the complete literal position (prefix, taken, stacks, output).

Usage:
  brute.py W k L n [memo]
  brute.py R k L file [memo]
  brute.py count k n [memo]
"""
import sys
from itertools import permutations

sys.setrecursionlimit(100000)


def make_solver(k, L, n, F, memo):
    Fset = None
    if F is not None:
        Fset = [tuple(p) for p in F]

    def allowed_next(prefix):
        """Numbers the adversary may reveal next."""
        if Fset is None:
            return [x for x in range(1, n + 1) if x not in prefix]
        d = len(prefix)
        out = []
        for p in Fset:
            if p[:d] == prefix and p[d] not in out:
                out.append(p[d])
        return out

    cache = {}

    def sorter_wins(prefix, taken, stacks, output):
        # prefix: tuple of revealed items; prefix[:taken] have been taken;
        # prefix[taken:] is the visible window.
        key = (prefix, taken, stacks, output)
        if memo and key in cache:
            return cache[key]
        res = False
        queue_empty = taken == n
        if queue_empty and all(len(s) == 0 for s in stacks):
            res = output == tuple(range(1, n + 1))
        else:
            # move: take
            if not queue_empty and not res:
                res = take(prefix, taken, stacks, output)
            # moves: shift i
            for i in range(k - 1):
                if res:
                    break
                if stacks[i]:
                    x = stacks[i][-1]
                    ns = list(stacks)
                    ns[i] = stacks[i][:-1]
                    ns[i + 1] = stacks[i + 1] + (x,)
                    res = sorter_wins(prefix, taken, tuple(ns), output)
            # move: out
            if not res and stacks[k - 1]:
                x = stacks[k - 1][-1]
                ns = list(stacks)
                ns[k - 1] = stacks[k - 1][:-1]
                res = sorter_wins(prefix, taken, tuple(ns), output + (x,))
        if memo:
            cache[key] = res
        return res

    def take(prefix, taken, stacks, output):
        """Sorter plays take.  True iff sorter wins whatever is revealed."""
        need = min(n, taken + 1 + L)  # items that must be revealed after this take
        if len(prefix) >= need:
            prefixes = [prefix]
        else:
            prefixes = [prefix + (x,) for x in allowed_next(prefix)]
            assert prefixes
        for p in prefixes:
            x = p[taken]
            ns = (stacks[0] + (x,),) + stacks[1:]
            if not sorter_wins(p, taken + 1, ns, output):
                return False
        return True

    def start(prefix):
        if len(prefix) >= min(L, n):
            return sorter_wins(prefix, 0, tuple(() for _ in range(k)), ())
        for x in allowed_next(prefix):
            if not start(prefix + (x,)):
                return False
        return True

    def run():
        return start(())
    run.sorter_wins = sorter_wins   # for looking at single positions (see example_check.py)
    return run


def W(k, L, n, memo=False):
    return make_solver(k, L, n, None, memo)()


def R(k, L, F, memo=False):
    n = len(F[0])
    return make_solver(k, L, n, F, memo)()


def sortable(k, p, memo=False):
    # offline: one fixed train, sorter sees everything.
    return R(k, len(p), [tuple(p)], memo)


def count(k, n, memo=False):
    return sum(1 for p in permutations(range(1, n + 1)) if sortable(k, p, memo))


def read_family(fn):
    F = []
    for line in open(fn):
        v = tuple(int(x) for x in line.split())
        if v:
            F.append(v)
    return F


if __name__ == "__main__":
    a = sys.argv[1:]
    memo = len(a) > 4 and a[4] == "memo" or (a[0] == "count" and len(a) > 3 and a[3] == "memo")
    if a[0] == "W":
        k, L, n = int(a[1]), int(a[2]), int(a[3])
        print("W(%d,%d,%d) = %s" % (k, L, n, "TRUE" if W(k, L, n, memo) else "FALSE"))
    elif a[0] == "R":
        k, L = int(a[1]), int(a[2])
        F = read_family(a[3])
        print("R(k=%d,L=%d,%s) = %s" % (k, L, a[3], "SOME SORTER SORTS ALL OF F" if R(k, L, F, memo) else "NO SORTER SORTS ALL OF F"))
    elif a[0] == "count":
        k, n = int(a[1]), int(a[2])
        print("sortable(k=%d,n=%d) = %d" % (k, n, count(k, n, memo)))
