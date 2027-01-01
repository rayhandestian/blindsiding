"""The reference solver against facts known from the literature, and against
itself in two formulations. Nothing here touches the fast solver."""
import sys
from itertools import permutations

sys.path.insert(0, 'reference')
from ref import offline_sortable, sorter_wins, threshold
from ref_c import promise_sorter_wins, sortable_set


def has231(p):
    n = len(p)
    return any(p[c] < p[a] < p[b] for a in range(n) for b in range(a + 1, n) for c in range(b + 1, n))


def test_one_stack_is_av231():
    # Knuth: one stack sorts exactly the permutations avoiding 231
    for n in range(1, 7):
        for p in permutations(range(1, n + 1)):
            assert offline_sortable(p, 1) == (not has231(p))


def test_two_stack_counts():
    # OEIS A263929 (Elvey Price and Guttmann): 1, 2, 6, 24, 120, 720, 5018, 39374
    want = [1, 2, 6, 24, 120, 720, 5018]
    got = [sum(offline_sortable(p, 2) for p in permutations(range(1, n + 1))) for n in range(1, 8)]
    assert got == want


def test_tarjan_example():
    assert not offline_sortable((2, 4, 3, 5, 7, 6, 1), 2)
    assert offline_sortable((2, 4, 3, 5, 7, 6, 1), 3)


def test_full_lookahead_is_offline():
    # seeing the whole train is the offline problem: thresholds 3 and 7
    assert threshold(1, 3, 4) == 3
    assert threshold(2, 7, 7) == 7


def test_thresholds_one_and_two_stacks():
    assert [threshold(1, L, 4) for L in range(3)] == [3, 3, 3]
    assert [threshold(2, L, 7) for L in range(5)] == [5, 6, 7, 7, 7]


def test_monotone():
    # P7: more lookahead never hurts, longer trains never help
    for k in (1, 2):
        for L in range(0, 4):
            wins = [sorter_wins(n, k, L) for n in range(1, 8)]
            assert wins == sorted(wins, reverse=True)
            if L:
                prev = [sorter_wins(n, k, L - 1) for n in range(1, 8)]
                assert all(w or not p for w, p in zip(wins, prev))


def test_promise_equals_free_when_everything_is_sortable():
    for n in range(1, 7):
        s = sortable_set(n, 2)
        for L in range(0, 3):
            assert promise_sorter_wins(n, 2, L, s) == sorter_wins(n, 2, L)


def test_promise_thresholds_two_stacks():
    # c(2, L) for L = 0..3 is 5, 6, 7, 7
    want = {0: 5, 1: 6, 2: 7, 3: 7}
    sets = {n: sortable_set(n, 2) for n in range(1, 8)}
    for L, c in want.items():
        for n in range(1, 8):
            assert promise_sorter_wins(n, 2, L, sets[n]) == (n < c), (L, n)
