#!/usr/bin/env python3
"""Derive the headline numbers from the result records and write data/summary.json.

Nothing is typed in here: every number comes from data/results-*.jsonl (what the
programs printed) or is a count of lines in a data file. The README is filled
from the summary by tools/fill_readme.py.
"""
import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load():
    recs = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'results-*.jsonl'))):
        tier = os.path.basename(path)[len('results-'):-len('.jsonl')]
        for line in open(path):
            r = json.loads(line)
            r['tier'] = tier
            recs.append(r)
    return recs


def timings():
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'timings-*.jsonl'))):
        for line in open(path):
            out.append(json.loads(line))
    return out


def main():
    recs = load()
    s = {}

    # free game: for each (k, L) the largest n the sorter wins and the least n it loses
    free = {}
    for r in recs:
        if r['game'] == 'free' and r['sorter_wins'] is not None:
            d = free.setdefault((r['k'], r['lookahead']), {'W': set(), 'L': set(), 'Lby': {}})
            d['W' if r['sorter_wins'] else 'L'].add(r['n'])
            if not r['sorter_wins']:
                d['Lby'].setdefault(r['n'], set()).add(r['program'])
    # a family of trains that beats every sorter is also a loss in the free game
    for r in recs:
        if r['game'] == 'family' and not r['sorter_wins'] and 'promise' not in r['file'] and 'pq_' not in r['file']:
            d = free.setdefault((r['k'], r['lookahead']), {'W': set(), 'L': set(), 'Lby': {}})
            d['L'].add(r['n'])
            d['Lby'].setdefault(r['n'], set()).add('family')
    table = {}
    for (k, L), d in sorted(free.items()):
        lo = max(d['W']) if d['W'] else 0          # sorter wins up to here
        hi = min(d['L']) if d['L'] else None       # adversary wins from here
        assert hi is None or hi > lo, (k, L, d)
        # monotone: every recorded win is below every recorded loss
        table['%d,%d' % (k, L)] = {'sorter_wins_up_to': lo, 'adversary_wins_from': hi,
                                    'exact': hi is not None and hi == lo + 1}
    s['free'] = table

    # promise game, two stacks
    prom = {}
    for r in recs:
        if r['game'] == 'promise' and r['k'] == 2:
            d = prom.setdefault(r['lookahead'], {'W': set(), 'L': set()})
            d['W' if r['sorter_wins'] else 'L'].add(r['n'])
    c2 = {}
    for L, d in sorted(prom.items()):
        if d['L']:
            n = min(d['L'])
            assert (n - 1) in d['W'] or n == 1
            c2[str(L)] = {'value': n, 'how': 'exhaustive'}
    # twins: none of length n means the sorter with lookahead n-3 wins at n;
    # Theorem C gives a loss at L+4 for L >= 4. Together: c(2, L) = L + 4.
    twins = {r['n']: r['twin_pairs'] for r in recs if r['game'] == 'twins'}
    s['twins_none_up_to'] = max([n for n in twins if all(twins.get(m) == 0 for m in twins if m <= n)] or [0])
    for n in sorted(twins):
        L = n - 3
        if twins[n] == 0 and L >= 4 and str(L) not in c2 and n <= s['twins_none_up_to']:
            c2[str(L)] = {'value': L + 4, 'how': 'no twins of length %d, plus Theorem C' % n}
    s['c2'] = c2
    s['sortable_counts_k2'] = {str(r['n']): r['sortable_trains'] for r in recs
                               if r['game'] in ('promise', 'twins') and r['k'] == 2}

    # families
    fam = {}
    for r in recs:
        if r['game'] == 'family':
            fam[os.path.basename(r['file'])] = {'trains': r['trains'], 'n': r['n'], 'k': r['k'],
                                                'lookahead': r['lookahead'], 'beats_every_sorter': not r['sorter_wins']}
    s['families'] = fam

    # sizes of the big runs (from timings; informational)
    big = {}
    for t in timings():
        if t.get('game') == 'free' and t['k'] == 3 and t['n'] >= 11:
            key = '%s k=%d L=%d n=%d' % (t['program'], t['k'], t['lookahead'], t['n'])
            big[key] = {x: t[x] for x in ('positions_stored', 'expansions', 'table', 'secs') if x in t}
    s['big_runs'] = big

    sh = os.path.join(ROOT, 'data', 'shrink_k3_l0_n14.json')
    if os.path.exists(sh):
        d = json.load(open(sh))
        s['shrink_k3_l0_n14'] = {'trains': d['trains'], 'removable_alone': d['removable_alone'],
                                 'needed_in_every_sublist': d['trains'] - d['removable_alone'],
                                 'kept': d['kept']}

    cc = os.path.join(ROOT, 'data', 'crosscheck.json')
    if os.path.exists(cc):
        s['crosscheck'] = json.load(open(cc))

    with open(os.path.join(ROOT, 'data', 'summary.json'), 'w') as f:
        json.dump(s, f, indent=1, sort_keys=True)
        f.write('\n')
    return s


if __name__ == '__main__':
    s = main()
    print(json.dumps(s['free'], indent=1, sort_keys=True))
    print(json.dumps(s['c2'], indent=1, sort_keys=True))
