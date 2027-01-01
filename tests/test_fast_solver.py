"""The fast solver (Rust) against the reference solver. Needs `make build`."""
import os
import subprocess
import sys

import pytest

sys.path.insert(0, 'reference')
BIN = 'solver/target/release'
pytestmark = pytest.mark.skipif(not os.path.exists(BIN + '/solver'), reason='run make build first')


def test_crosscheck_whole_games():
    out = subprocess.run([sys.executable, 'reference/crosscheck.py'], capture_output=True, text=True).stdout
    assert 'mismatches: 0' in out


def test_random_positions():
    import random_positions
    assert random_positions.main(seed=7, count=150) == 0


def test_proof_number_search_agrees():
    for k, L, n, want in [(1, 0, 3, 'L'), (2, 0, 4, 'W'), (2, 0, 5, 'L'), (2, 1, 5, 'W'), (2, 1, 6, 'L'),
                          (2, 2, 6, 'W'), (2, 2, 7, 'L'), (3, 0, 8, 'W')]:
        out = subprocess.run([BIN + '/pns', str(k), str(L), str(n), '5000000'], capture_output=True, text=True).stdout
        assert (' %s pn=' % want) in out, out


def test_promise_solver_agrees_with_reference():
    from ref_c import promise_sorter_wins, sortable_set
    for L in range(0, 4):
        out = subprocess.run([BIN + '/promise', '2', str(L), '7'], capture_output=True, text=True).stdout
        fast = {}
        for line in out.splitlines():
            f = line.split()
            fast[int(f[3][2:])] = f[4]
        for n, r in fast.items():
            assert ('W' if promise_sorter_wins(n, 2, L, sortable_set(n, 2)) else 'L') == r, (L, n)


def test_big_family_with_fast_restricted_solver():
    out = subprocess.run([BIN + '/family', '3', '0', 'data/families/k3_l0_n14.txt'], capture_output=True, text=True).stdout
    assert 'no sorter sorts them all' in out


def test_shrunk_family():
    import json
    big = [l.strip() for l in open('data/families/k3_l0_n14.txt') if l.strip()]
    small = [l.strip() for l in open('data/families/k3_l0_n14_min.txt') if l.strip()]
    rec = json.load(open('data/shrink_k3_l0_n14.json'))
    gone = set(rec['removed_greedily_lines'])
    assert small == [t for i, t in enumerate(big, 1) if i not in gone]
    assert len(small) == rec['kept'] and gone <= set(rec['removable_alone_lines'])
    out = subprocess.run([BIN + '/family', '3', '0', 'data/families/k3_l0_n14_min.txt'], capture_output=True, text=True).stdout
    assert 'no sorter sorts them all' in out
    # dropping one more train lets a sorter win (spot check; `make shrink` checks all)
    for i in (0, 400, 864):
        p = '/tmp/_one_less.txt'
        open(p, 'w').write('\n'.join(small[:i] + small[i + 1:]) + '\n')
        out = subprocess.run([BIN + '/family', '3', '0', p], capture_output=True, text=True).stdout
        assert 'SOME SORTER SORTS THEM ALL' in out


def test_external_verifier_carries_the_published_list():
    src = open('review/external-verifier/check-blindsiding.cpp').read()
    start = src.index('R"TRAINS(\n') + len('R"TRAINS(\n')
    assert src[start:src.index(')TRAINS"')] == open('data/families/k3_l0_n14.txt').read()
    import hashlib
    digest = hashlib.sha256(src.encode()).hexdigest()
    assert digest in open('review/external-verifier/README.md').read()
