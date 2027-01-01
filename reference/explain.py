"""Print an adversary's winning tree for small cases (blind game), to read by eye."""
import sys
sys.path.insert(0, 'reference')
from ref import make_solver, closure, normalize, unloadable

def show(st):
    return ' | '.join(''.join(map(str, s)) or '-' for s in st)

def adversary_tree(n, k, stacks, j, remaining, win, depth=0, maxdepth=3):
    """Sorter to move, position lost for the sorter. For each option print the refuting item."""
    stacks, j = normalize(stacks, j)
    ind = '  ' * depth
    if not unloadable(stacks):
        print(ind + 'dead:', show(stacks)); return
    opts = sorted(closure(stacks, j), key=lambda t: sum(len(s) for s in t[0][1:]))
    for st, jj in opts:
        bad = [x for x in sorted(remaining) if not win((st[0] + (x,),) + st[1:], jj, (), remaining - {x})]
        assert bad
        x = bad[0]
        print(ind + 'sorter: %s (out %d)  -> adversary sends %d   [all refuting: %s]' % (show(st), jj, x, bad))
        if depth + 1 < maxdepth:
            adversary_tree(n, k, (st[0] + (x,),) + st[1:], jj, remaining - {x}, win, depth + 1, maxdepth)

if __name__ == '__main__':
    n, k = int(sys.argv[1]), int(sys.argv[2])
    md = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    win = make_solver(n, k, 0)
    empty = tuple(() for _ in range(k))
    vals = frozenset(range(1, n + 1))
    assert not win(empty, 0, (), vals)
    adversary_tree(n, k, empty, 0, vals, win, 0, md)
