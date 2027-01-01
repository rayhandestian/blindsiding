"""Check, with the reference solver only, that no sorter with the given
lookahead sorts every train in a file (one train per line)."""
import sys, time
sys.setrecursionlimit(1000000)
sys.path.insert(0, 'reference')
from ref_c import promise_sorter_wins

if __name__ == '__main__':
    k, ell, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    F = {tuple(map(int, l.split())) for l in open(path) if l.strip()}
    n = len(next(iter(F)))
    assert all(sorted(t) == list(range(1, n + 1)) for t in F)
    t0 = time.time()
    r = promise_sorter_wins(n, k, ell, F)
    print('%d trains of length %d, k=%d, lookahead %d: %s  (%.1fs)' % (
        len(F), n, k, ell, 'SOME SORTER SORTS THEM ALL' if r else 'no sorter sorts them all', time.time() - t0))
    sys.exit(1 if r else 0)
