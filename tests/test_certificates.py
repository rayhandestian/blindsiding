"""Small certificates, checked without the fast solver."""
import glob
import subprocess
import sys

sys.path.insert(0, 'reference')
sys.path.insert(0, 'tools')
from ref import offline_sortable
from ref_c import promise_sorter_wins
import family_pq
import verify_strategy


def read(path):
    return {tuple(map(int, l.split())) for l in open(path) if l.strip()}


def test_strategy_tables_sort_every_train():
    paths = sorted(glob.glob('data/strategies/*.json'))
    assert len(paths) >= 5
    assert verify_strategy.main(paths) == 0


def test_strategy_tables_cover_the_claimed_cases():
    names = {p.split('/')[-1] for p in glob.glob('data/strategies/*.json')}
    # sorter wins with 2 stacks: blind at 4, one ahead at 5, two ahead at 6
    assert {'k2_l0_n4.json', 'k2_l1_n5.json', 'k2_l2_n6.json'} <= names


def test_small_families_defeat_every_sorter():
    cases = [('data/families/k2_l0_n5.txt', 2, 0), ('data/families/k2_l1_n6.txt', 2, 1),
             ('data/families/k2_unsortable_n7.txt', 2, 7),
             ('data/families/promise_k2_l2_n7.txt', 2, 2), ('data/families/promise_k2_l3_n7.txt', 2, 3),
             ('data/families/pq_n8.txt', 2, 4), ('data/families/pq_n9.txt', 2, 5)]
    for path, k, L in cases:
        F = read(path)
        n = len(next(iter(F)))
        assert not promise_sorter_wins(n, k, L, F), path


def test_small_families_are_minimal():
    for path, k, L in [('data/families/k2_l0_n5.txt', 2, 0), ('data/families/k2_l1_n6.txt', 2, 1),
                       ('data/families/pq_n9.txt', 2, 5)]:
        F = read(path)
        n = len(next(iter(F)))
        for t in F:
            assert promise_sorter_wins(n, k, L, F - {t}), (path, t)


def test_promise_families_are_sortable_trains():
    for path in ['data/families/promise_k2_l2_n7.txt', 'data/families/promise_k2_l3_n7.txt',
                 'data/families/pq_n8.txt', 'data/families/pq_n9.txt']:
        for t in read(path):
            assert offline_sortable(t, 2), (path, t)


def test_one_more_item_of_lookahead_beats_pq():
    F = read('data/families/pq_n9.txt')
    assert promise_sorter_wins(9, 2, 6, F)


def test_pq_family_needs_opposite_first_moves():
    for r in range(0, 7):
        P, Q = family_pq.trains(r)
        assert family_pq.decisions(P) == {'move'}
        assert family_pq.decisions(Q) == {'stay'}
        assert P[:len(P) - 3] == Q[:len(Q) - 3]
