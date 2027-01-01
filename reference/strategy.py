"""Write out a winning sorter strategy as a plain table of moves.

For small cases that the sorter wins, this produces a JSON file that says, for
every situation the sorter can meet, which moves to make before the next take
(and, when the input is empty, which moves finish the job). The table is then
checked by `tools/verify_strategy.py`, which knows nothing about game search: it
just runs the table on every train.

A situation is what the sorter can see: the stacks, how many values are already
on the output, and the window. It is written as a string

    "s1|s2|...;out;window"

with each stack listed bottom first and items separated by commas.
Moves: "t" = take, "1".."k-1" = shift from that stack to the next, "o" = out.
"""
import json
import sys
from itertools import permutations

sys.path.insert(0, 'reference')
from ref import make_solver, unloadable


def key(stacks, j, window):
    return '|'.join(','.join(map(str, s)) for s in stacks) + ';%d;' % j + ','.join(map(str, window))


def options_with_moves(stacks, j):
    """All positions reachable without a take, each with one move list leading to it.
    Unlike ref.closure, out moves are explicit and nothing is done eagerly."""
    k = len(stacks)
    start = (stacks, j)
    seen = {start: []}
    todo = [start]
    while todo:
        st, jj = todo.pop(0)
        moves = seen[(st, jj)]
        for i in range(k - 1):
            if st[i]:
                t = list(st)
                t[i + 1] = t[i + 1] + (t[i][-1],)
                t[i] = t[i][:-1]
                nxt = (tuple(t), jj)
                if nxt not in seen and unloadable(nxt[0]):
                    seen[nxt] = moves + [str(i + 1)]
                    todo.append(nxt)
        if st[k - 1] and st[k - 1][-1] == jj + 1:
            t = list(st)
            t[k - 1] = t[k - 1][:-1]
            nxt = (tuple(t), jj + 1)
            if nxt not in seen:
                seen[nxt] = moves + ['o']
                todo.append(nxt)
    return seen


def finishing_moves(stacks, j):
    """Moves that empty the stacks in order (input exhausted)."""
    for (st, jj), moves in options_with_moves(stacks, j).items():
        if not any(st):
            return moves
    return None


def build(n, k, ell):
    win = make_solver(n, k, ell)
    table = {}
    values = frozenset(range(1, n + 1))
    empty = tuple(() for _ in range(k))

    def visit(stacks, j, window, remaining):
        kk = key(stacks, j, window)
        if kk in table:
            return
        if not window and not remaining:
            mv = finishing_moves(stacks, j)
            assert mv is not None
            table[kk] = mv
            return
        opts = options_with_moves(stacks, j)
        # fewest moves first
        for (st, jj), moves in sorted(opts.items(), key=lambda kv: len(kv[1])):
            if ell == 0:
                nxt = [((st[0] + (x,),) + st[1:], jj, (), remaining - {x}) for x in remaining]
            else:
                x, rest = window[0], window[1:]
                pushed = (st[0] + (x,),) + st[1:]
                if remaining:
                    nxt = [(pushed, jj, rest + (r,), remaining - {r}) for r in remaining]
                else:
                    nxt = [(pushed, jj, rest, remaining)]
            if all(win(*a) for a in nxt):
                table[kk] = moves + ['t']
                for a in nxt:
                    visit(*a)
                return
        raise AssertionError('no winning option at ' + kk)

    if ell == 0:
        assert win(empty, 0, (), values)
        visit(empty, 0, (), values)
    else:
        w = min(ell, n)
        for first in permutations(range(1, n + 1), w):
            assert win(empty, 0, first, values - set(first))
            visit(empty, 0, first, values - set(first))
    return table


if __name__ == '__main__':
    k, ell, n, path = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    table = build(n, k, ell)
    with open(path, 'w') as f:
        json.dump({'k': k, 'lookahead': ell, 'n': n, 'table': table}, f, indent=0, sort_keys=True)
    print('k=%d lookahead=%d n=%d: strategy with %d situations written to %s' % (k, ell, n, len(table), path))
