"""Two stacks. For train length n, look for 'twins': two sortable trains that
agree except for the order of their last two items, and that need different
things done with the first item before the second is taken (leave it on stack 1,
or move it to stack 2). If twins exist at length n, a sorter that sees n-3 items
ahead cannot sort every sortable train of length n: c(2, n-3) <= n.
"""
import sys
from itertools import permutations
sys.path.insert(0, 'reference')
from ref import make_solver

def decisions(p, win):
    """Which first decisions can still lead to a sorted output (offline)?"""
    n = len(p)
    if p[0] == 1:
        return frozenset(['stay', 'move'])
    d = set()
    rest = tuple(p[2:])
    if win(((p[0], p[1]), ()), 0, rest, frozenset()):
        d.add('stay')
    if win(((p[1],), (p[0],)), 0, rest, frozenset()):
        d.add('move')
    return frozenset(d)

def twins(n):
    win = make_solver(n, 2, n)
    dec = {}
    for p in permutations(range(1, n + 1)):
        d = decisions(p, win)
        if d:
            dec[p] = d
    out = []
    for p, d in dec.items():
        if p[-2] < p[-1]:
            q = p[:-2] + (p[-1], p[-2])
            if q in dec and not (d & dec[q]):
                out.append((p, q, sorted(d), sorted(dec[q])))
    return len(dec), out

if __name__ == '__main__':
    for n in range(4, int(sys.argv[1]) + 1):
        ns, tw = twins(n)
        print('n=%d sortable=%d twin pairs=%d' % (n, ns, len(tw)), flush=True)
        for t in tw[:12]:
            print('   ', ''.join(map(str, t[0])), t[2], ' / ', ''.join(map(str, t[1])), t[3])
