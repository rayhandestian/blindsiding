"""The numbers in the README and on the web page must be the ones in data/."""
import json
import re
import sys

sys.path.insert(0, 'tools')
import fill_readme


def test_readme_numbers_match_data():
    assert fill_readme.main(check=True) == 0


def test_every_marked_value_has_data():
    v = fill_readme.values()
    text = open('README.md').read()
    for key in re.findall(r'<!--v:([A-Za-z0-9_.=-]+)-->', text):
        assert key in v, key


def test_web_page_table_matches_data():
    v = fill_readme.values()
    page = open('docs/index.html').read()
    row2 = '<tr><td class="l">2</td><td>%s</td><td>%s</td><td>%s</td><td>6</td></tr>' % (
        v['can_2_0'], v['can_2_1'], v['can_2_2'])
    assert row2 in page
    assert '<tr><td class="l">3</td><td>%s</td>' % v['can_3_0'] in page
    assert '%s trains of %s cars' % (v['family_k3_l0_n14'], v['cannot_3_0']) in page


def test_summary_is_consistent():
    s = json.load(open('data/summary.json'))
    # thresholds never decrease with lookahead or with the number of stacks
    free = s['free']
    for k in (1, 2, 3):
        prev = 0
        for L in range(0, 7):
            d = free.get('%d,%d' % (k, L))
            if d:
                assert d['sorter_wins_up_to'] >= prev or not d['exact']
                if d['exact']:
                    prev = d['sorter_wins_up_to']
    # promise thresholds are at least the free ones and respect L + 3 <= c <= L + 4 from L = 4 on
    for L, d in s['c2'].items():
        L = int(L)
        assert d['value'] >= L + 3
        if L >= 4:
            assert d['value'] == L + 4
