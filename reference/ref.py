"""Reference solver for the lookahead stack-sorting game.

Written for clarity, not speed. It is the specification the fast solver is
tested against. Nothing here is shared with the Rust code.

Machine: k stacks in series. A stack is a tuple, bottom first, top last.
Moves: take (next input onto stack 1), stack i -> stack i+1, stack k -> output.
The output has to be 1, 2, ..., n.

Game: the sorter sees the stacks and the next `ell` input items. Each time it
takes an item the adversary reveals one more. sorter_wins(n, k, ell) is True
when some sorter sorts every permutation of length n.
"""
from functools import lru_cache
from itertools import permutations


def normalize(stacks, j):
    """Pass the next needed value (j+1) to the output while it is on top of a stack."""
    stacks = list(stacks)
    changed = True
    while changed:
        changed = False
        for i, s in enumerate(stacks):
            if s and s[-1] == j + 1:
                stacks[i] = s[:-1]
                j += 1
                changed = True
    return tuple(stacks), j


@lru_cache(maxsize=None)
def unloadable(stacks):
    """Can the stacks be emptied in increasing order, with no more input?"""
    items = [v for s in stacks for v in s]
    if not items:
        return True
    m = min(items)
    for i, s in enumerate(stacks):
        if s and s[-1] == m:
            t = list(stacks)
            t[i] = s[:-1]
            return unloadable(tuple(t))
    k = len(stacks)
    for i in range(k - 1):
        if stacks[i]:
            t = list(stacks)
            t[i + 1] = t[i + 1] + (t[i][-1],)
            t[i] = t[i][:-1]
            if unloadable(tuple(t)):
                return True
    return False


def closure(stacks, j):
    """All (stacks, j) reachable by moves other than take, eager output applied,
    restricted to positions that are not already lost."""
    start = normalize(stacks, j)
    seen = {start}
    todo = [start]
    k = len(stacks)
    while todo:
        st, jj = todo.pop()
        for i in range(k - 1):
            if st[i]:
                t = list(st)
                t[i + 1] = t[i + 1] + (t[i][-1],)
                t[i] = t[i][:-1]
                nxt = normalize(tuple(t), jj)
                if nxt not in seen and unloadable(nxt[0]):
                    seen.add(nxt)
                    todo.append(nxt)
    return seen


def make_solver(n, k, ell):
    @lru_cache(maxsize=None)
    def win(stacks, j, window, remaining):
        stacks, j = normalize(stacks, j)
        if not unloadable(stacks):
            return False
        if not window and not remaining:
            return True  # unloadable, nothing left to come
        for st, jj in closure(stacks, j):
            if ell == 0:
                ok = all(
                    win((st[0] + (x,),) + st[1:], jj, (), remaining - {x})
                    for x in remaining
                )
            else:
                x, rest = window[0], window[1:]
                pushed = (st[0] + (x,),) + st[1:]
                if remaining:
                    ok = all(
                        win(pushed, jj, rest + (r,), remaining - {r})
                        for r in remaining
                    )
                else:
                    ok = win(pushed, jj, rest, remaining)
            if ok:
                return True
        return False

    return win


def sorter_wins(n, k, ell):
    win = make_solver(n, k, ell)
    empty = tuple(() for _ in range(k))
    values = frozenset(range(1, n + 1))
    if ell == 0:
        return win(empty, 0, (), values)
    w = min(ell, n)
    return all(
        win(empty, 0, first, values - set(first))
        for first in permutations(range(1, n + 1), w)
    )


def threshold(k, ell, nmax):
    """Least n <= nmax at which the adversary wins, or None."""
    for n in range(1, nmax + 1):
        if not sorter_wins(n, k, ell):
            return n
    return None


def offline_sortable(perm, k):
    """Plain offline test, by the game with full lookahead."""
    n = len(perm)
    win = make_solver(n, k, n)
    empty = tuple(() for _ in range(k))
    return win(empty, 0, tuple(perm), frozenset())


if __name__ == "__main__":
    import sys
    k = int(sys.argv[1])
    nmax = int(sys.argv[2])
    for ell in range(0, nmax + 1):
        print(k, ell, threshold(k, ell, nmax), flush=True)
